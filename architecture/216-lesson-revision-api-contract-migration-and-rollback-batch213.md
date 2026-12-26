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


## 12. Repository migration-chain audit addendum — 25-subject persistence parity

A source audit of the committed migration chain found a compatibility gap that must be reconciled before the revision/provenance migration is designed against production:

### 12.1 Existing lesson_content storage
- The committed migration 20261216043500_mindloom_persist_lesson_content.sql adds learning_sessions.lesson_content as JSONB NOT NULL DEFAULT {}.
- It requires an object and caps pg_column_size(lesson_content) at 262,144 bytes.
- It grants authenticated INSERT on lesson_content as a column-level privilege.
- The API writes learning_sessions using the learner JWT and relies on RLS ownership checks; preserve this model.

### 12.2 Subject constraint mismatch
- 20261216043000_mindloom_general_subject_sessions.sql allows 13 subject engines plus general on learning_sessions.
- 20261216050000_mindloom_assessment_mastery_pipeline.sql applies the same subject set to assessment_attempts, skill_mastery, error_patterns and learning_recommendations.
- 20261216050500_mindloom_adaptive_recommendations.sql applies the same set to assessment_questions.
- The other inspected migrations do not expand these constraints to all 25 canonical engines.

The API LessonRequest and _create_lesson persistence allowlist include all 25 canonical subject IDs. The 12 IDs absent from the inspected migration constraints are:
computer_science, business_management, accounting_finance, psychology, sociology_anthropology, political_science, philosophy_ethics, law, engineering, health_sports_science, arts_design and history.

If the committed migrations represent the deployed schema, authenticated lesson persistence and related assessment/mastery writes for these 12 subjects can fail their database CHECK constraints. This is a repository migration-chain finding, not a confirmed live Supabase incident. The live schema and applied migration history were not queried.

### 12.3 Provenance storage direction
The target design in this document already introduces immutable LessonRevision and claim/evidence/verification/release sidecars. Prefer that single revision graph as the long-term source of truth. Do not create a second parallel provenance store merely to duplicate the same data. A compact lesson_provenance JSONB column may be used only as an explicitly approved transitional compatibility bridge; if used, it must be bounded, versioned, server-authored, and treated as a mirror rather than an independent source of truth.

### 12.4 Assessment assurance dependency
The current /api/assessment/generate path reads lesson_content and does not load route, execution, evidence or assurance receipts. Before revision-bound assessment is enabled, assessment generation must read the immutable revision and only use claims allowed for assessment. Legacy lessons without receipts remain provenance_incomplete; do not invent past verification.

## 13. Read-only live-schema verification protocol

Before any repair migration, an authorized operator must inspect the actual target Supabase project using a read-only role/transaction. This research batch did not connect to the live database.

Inspect and record only sanitized metadata:
1. expected project reference, database name/version, current role and inspection time;
2. applied Supabase migration version IDs vs repository timestamped migration files;
3. pg_constraint/pg_get_constraintdef for learning_sessions, assessment_questions, assessment_attempts, skill_mastery, error_patterns and learning_recommendations;
4. information_schema.columns for lesson_content and any existing revision/provenance columns;
5. pg_class RLS flags and pg_policies for owner-scoped policies;
6. information_schema table/column grants for anon, authenticated and service_role;
7. aggregate row counts by subject and counts of legacy/unknown subject values only; no student IDs, emails, question text or lesson JSON;
8. lesson_content pg_column_size aggregates and orphan counts without selecting raw content;
9. a sanitized expected-vs-actual schema diff and explicit no-mutation attestation.

Use BEGIN READ ONLY and ROLLBACK or a dedicated read-only connection. Do not execute DDL, DML, GRANT, migration commands or Dashboard edits during inspection. Never expose credentials, service-role keys or learner data in the report.

Decision after inspection:
- if live schema already supports all 25, do not apply a duplicate repair migration;
- if live schema has the 13-subject constraints and no legacy incompatible values, prepare an additive migration expanding all six tables and test it in staging;
- if aliases/unknown values exist in stored rows, design a reconciliation plan before adding new CHECK constraints;
- if migration history diverges from repository, reconcile source of truth before applying any file.

## 14. Migration CI coverage addendum

The inspected .github/workflows/mindloom-tests.yml migration-validation job runs only 20261223160045_mindloom_voice_job_ownership.sql against a minimal PostgreSQL 17 fixture. It does not apply the entire committed migration chain or assert all 25 subject constraints, lesson_content grants/RLS or revision/provenance schema. The engine dependency audit is not a database migration test.

Before Phase 1 migration readiness, CI must apply every committed migration in timestamp order to a disposable Supabase-compatible database and assert schema, subject constraints, RLS, column grants, legacy lesson compatibility, assessment writes, provenance size constraints and rollback/forward-fix behavior. Keep the focused voice ownership test as a targeted test, not as a substitute for full-chain validation.

No live database query or migration was performed. No source code, test, API, database, migration, merge or deployment changed.
