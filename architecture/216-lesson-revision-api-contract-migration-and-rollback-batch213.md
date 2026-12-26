# Lesson Revision API Contract, Database Migration Sequence & Rollback Plan

**Document ID:** MINDLOOM-ARCH-MIGRATION-216  
**Research batch:** 213  
**Status:** IN_RESEARCH / DRAFT — migration/API design only; no migration authored or applied  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive decision

Do not replace learning_sessions.lesson_content in one destructive migration. Introduce immutable revision and provenance tables additively, preserve current API response fields, dual-write during transition, and only remove legacy fields after every active client and recovery path is proven compatible.

Migration and API changes must be a separate approved implementation phase. Supabase migrations are version-controlled and applied through local/staging/production promotion with approval; no ad-hoc production Dashboard edits.

## 2. Target API contract

### 2.1 Lesson generation response (additive)
Current response fields remain during compatibility:
- ok;
- route;
- plan;
- engine_execution;
- lesson;
- session;
- saved.

Add:
- lesson_revision_id;
- content_sha256;
- lesson_schema_version;
- capability_manifest_hash;
- claim_status_summary;
- channel_release_status;
- provenance_status (complete, incomplete_legacy, unverified).

Old clients can ignore additive fields. New clients use revision_id + digest for all downstream operations.

### 2.2 Revision read
GET /api/lesson/revisions/{revision_id}
- authenticate owner;
- check owner_id;
- check active release for requested channel;
- check source/claim revocation;
- return immutable revision plus permitted evidence summary;
- do not return internal verifier notes or private source content unless rights permit.

### 2.3 Voice creation
POST /api/lesson/revisions/{revision_id}/voice
- request: revision_id, content_sha256, beat_ids (optional subset), language, voice profile, idempotency_key;
- server loads text from immutable revision; client does not supply replacement text;
- check active BOARD + AUDIO_TTS release receipts;
- create job + outbox atomically;
- response includes voice_job_id/status/revision_id/digest.

Legacy POST /api/lesson/voice remains only as a separate arbitrary user-text TTS path during migration. It must not be represented as verified lesson narration and must have separate rights, length, quota and privacy policy. Deprecate only after client migration.

### 2.4 Assessment generation
POST /api/lesson/revisions/{revision_id}/assessment
- request: revision_id, content_sha256, claim/skill scope, idempotency_key;
- owner and release checks;
- use only claims allowed for assessment;
- answer key must pass independent validation before item status=active;
- store revision_id, content digest, claim IDs and answer-key receipt.

### 2.5 Progress
Progress remains a separate session-level record:
- current lesson revision pointer;
- current beat/step;
- completion state;
- learner concept evidence.

Progress updates must never mutate LessonRevision content.

## 3. Additive schema sequence

### Migration 0 — baseline and compatibility inventory
Before any schema change:
- snapshot current schema, grants, RLS policies, indexes, constraints and migration history;
- record main commit and frontend/API compatibility baseline;
- backup and verify restore path;
- capture row counts and storage footprint;
- test migration on a disposable Supabase project.

Exit: reproducible schema snapshot and restore rehearsal.

### Migration 1 — immutable lesson revision core
Create:
- lesson_revisions;
- unique owner/session/revision sequence;
- content_sha256 and schema version;
- lifecycle status;
- parent_revision_id;
- idempotency key uniqueness by owner+operation;
- immutable update/delete policy (server-only; owner read).

Add nullable learning_sessions.current_revision_id and current_revision_digest.

Do not drop lesson_content or change existing API behavior.

### Migration 2 — claim/evidence/release sidecars
Create:
- lesson_claims;
- evidence_items;
- claim_evidence_links;
- verification_receipts;
- rights_decision_receipts;
- lesson_release_receipts;
- lesson_revocation_events.

Every table:
- RLS enabled;
- no client writes to receipts or release state;
- owner-scoped reads only where intended;
- service-role writes through narrow RPCs;
- server-assigned IDs/digests;
- indexes for revision, owner, source and status lookups.

### Migration 3 — voice revision binding
Create/extend:
- voice_render_records;
- voice_alignment_records;
- voice job revision_id, content_sha256, lease/status fields;
- private audio object key/digest/size metadata.

Do not store large base64 audio in JSONB in the target design. Store audio in private object storage or bounded streaming path; DB stores metadata.

### Migration 4 — assessment revision binding
Add:
- assessment_questions.lesson_revision_id;
- assessment_questions.content_sha256;
- claim_ids or join table;
- answer_key_verification_receipt_id;
- active/invalidated status;
- unique idempotency key and active question-set scope.

Preserve old question rows as legacy/provenance_incomplete. Do not invent validation receipts for them.

### Migration 5 — retention and deletion
Add:
- data_deletion_jobs;
- retention metadata/expiry fields;
- source revocation and derived-artifact cleanup queue/outbox;
- idempotent delete RPCs.

Do not add retention periods until product/privacy owner approves them.

## 4. Backfill policy

Backfill must be a bounded application/job operation, not a long-running DDL migration.

For each existing learning_sessions row with lesson_content:
- create one immutable LessonRevision;
- compute canonical JSON digest;
- mark provenance_status=incomplete_legacy;
- do not infer source IDs, claim IDs, rights receipts, oracle results or verified status;
- set current_revision_id only after insert succeeds;
- preserve original lesson_content until dual-read period ends;
- record backfill counts, failures and retry cursor.

Backfill is idempotent by (session_id, legacy_content_digest). Re-running must not create duplicate revisions.

## 5. RPC and transaction contracts

Recommended narrow RPCs:
- create_lesson_revision;
- attach_claim_evidence;
- finalize_channel_release;
- create_voice_job;
- claim_voice_job;
- complete_voice_job;
- submit_validated_assessment;
- revoke_source_and_dependents;
- request_data_deletion;
- complete_data_deletion.

Security:
- SECURITY INVOKER where service-role execution is sufficient;
- explicit search_path and fully qualified objects;
- revoke PUBLIC/anon/authenticated execute;
- grant only service_role or a narrowly defined server role;
- check owner IDs against authenticated identity in trusted server/RPC context;
- no client-supplied reviewer/verifier/release status;
- no external LLM/TTS call inside transaction.

Each RPC must:
- use expected_revision_id/digest/version;
- be idempotent;
- enforce state transitions;
- return explicit status;
- avoid returning secret or private data.

## 6. Dual-read/dual-write compatibility

Phase A:
- API reads legacy lesson_content;
- API writes legacy lesson_content as today;
- new revision tables exist but are not authoritative.

Phase B:
- API creates immutable revision and legacy mirror atomically;
- API response includes revision ID/digest;
- frontend may still render lesson field.

Phase C:
- new frontend reads revision endpoint;
- voice/assessment use revision IDs;
- old endpoints remain compatibility wrappers and clearly mark legacy content.

Phase D:
- monitor legacy reads/writes;
- disable legacy write behind feature flag;
- preserve legacy read fallback for rollback window.

Phase E:
- remove lesson_content only in a later migration after explicit approval, backup verification and zero legacy usage.

## 7. Rollback strategy

- All schema changes are additive first.
- Feature flags control revision read/write, voice binding and assessment binding.
- Rollback code to previous API while keeping additive tables/columns.
- Continue writing legacy lesson_content during the compatibility window.
- Never drop a table/column in the same release that introduces its replacement.
- If dual-write partially fails, return failure and do not claim saved; use one DB transaction for revision + mirror + session pointer.
- If a downstream voice/assessment release fails, keep the lesson revision and board text but do not create a voice/assessment success receipt.
- If source revocation occurs, rollback must not re-enable revoked content.
- Database rollback scripts must not delete newly written user data; prefer forward-fix migrations for additive schema.

## 8. API status/error compatibility

Use stable machine codes:
- revision_not_found;
- revision_owner_mismatch;
- revision_digest_mismatch;
- revision_not_released;
- claim_evidence_pending;
- rights_denied;
- source_revoked;
- voice_job_queued;
- voice_job_busy;
- voice_job_cancelled;
- assessment_key_unverified;
- legacy_provenance_incomplete;
- idempotency_conflict;
- migration_feature_disabled.

Do not leak whether another user's revision exists; owner mismatch should be indistinguishable from not found.

## 9. Migration validation and deployment gates

Before staging:
- migration lint and schema diff;
- fresh database apply;
- existing database upgrade;
- RLS/grant negative tests;
- idempotency and concurrent transition tests;
- backfill dry-run on copy;
- rollback code test;
- response compatibility tests for old frontend;
- API smoke with feature flags off.

Before production:
- owner approval;
- backup and restore verified;
- staging data migration success;
- zero high-severity RLS findings;
- canary with feature flags;
- read/write metrics and rollback trigger;
- no destructive cleanup until compatibility window closes.

## 10. Current-vs-target matrix

| Capability | Current | Target |
|---|---|---|
| Lesson persistence | JSONB in learning_sessions | Immutable revision + legacy mirror |
| Claim provenance | Step-level optional quote | Claim/evidence sidecars |
| Release state | No channel receipt | Channel-specific release receipt |
| Voice binding | Raw text request | Revision ID + digest + beat IDs |
| Voice storage | Base64 result JSONB / local cache | Private object + metadata |
| Assessment binding | Session/skill + lesson snapshot | Revision/claim IDs + answer-key receipt |
| Revocation | No unified graph | Immediate read-time deny + async cleanup |
| Deletion | No learner API | Owner export/delete + verified cascade |
| Idempotency | Partial | Owner/operation/key + request digest |
| Rollback | Existing API only | Additive schema + feature flags + legacy mirror |

## 11. Status

**IN_RESEARCH / DRAFT.** No SQL migration, RPC, API endpoint, feature flag or backfill has been created. This document does not authorize database or production changes.

No source code, tests, dependency, database, migration, API, storage bucket, worker, merge or deployment changed.

**Next:** Batch 214 — assessment integrity and BKT/FSRS migration design, including validated answer keys, subject taxonomy constraints, mastery calibration and deletion.
