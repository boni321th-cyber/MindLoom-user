# Immutable Lesson Revision, Claim Release & Revocation State Machine

**Document ID:** MINDLOOM-ARCH-LIFECYCLE-215  
**Research batch:** 212  
**Status:** IN_RESEARCH / DRAFT — lifecycle design only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive finding

Current authenticated lessons are persisted directly into learning_sessions.lesson_content. Voice requests accept free text and language only; they do not bind to a saved lesson revision or content digest. Voice job rows do not carry a revision ID, source claim IDs, rights receipt or revocation state. Assessment questions are generated from a serialized lesson snapshot and likewise do not reference a versioned revision. There is no integrated source-revocation path.

The architecture must separate:
- immutable lesson content revision;
- learner session/progress state;
- claim/evidence/verification;
- channel-specific release permissions;
- voice render and alignment;
- assessment item generation/validation;
- source revocation and derived-artifact invalidation.

A single mutable lesson_content JSONB field cannot provide this lifecycle by itself.

## 2. Core records

### 2.1 LessonRevision
- lesson_revision_id (server UUID);
- session_id and owner_id;
- subject_id, taxonomy_version, capability_manifest_hash;
- lesson_schema_version;
- content JSON and content_sha256;
- created_at, created_by (server/provider metadata);
- parent_revision_id (optional);
- lifecycle_status;
- idempotency_key;
- no client mutation after creation.

### 2.2 Claim/evidence sidecars
- LessonClaim: claim_id, revision_id, claim_text, claim_type, claim_digest, step/beat IDs.
- EvidenceItem: evidence_id, source_id/oracle_receipt_id, exact locator, span digest, source/authority/freshness metadata.
- ClaimEvidenceLink: claim_id, evidence_id, relation (supports, contradicts, context_only, derived_from), span offsets.
- VerificationReceipt: verifier, version, method, input/output digests, tolerance, result, assurance class.
- RightsDecisionReceipt: operation, provider/channel, subject scope, rights basis, expiry, decision.
- All IDs and statuses are server-assigned. The model may suggest candidate claim/quote mappings but cannot issue receipts.

### 2.3 ReleaseReceipt
- release_receipt_id;
- lesson_revision_id + content_sha256;
- channel (board, voice, assessment, save, export, share);
- permitted claim IDs;
- rights/verification receipt references;
- release status and expiry;
- created_at/revoked_at/revocation_reason.

A lesson may be releasable to the text board but not to external TTS, export or assessment. Release is channel-specific.

### 2.4 VoiceRender
- voice_render_id;
- lesson_revision_id + content_sha256;
- narration_text_digest;
- provider/model/voice/locale;
- audio object key + SHA + byte size + format;
- alignment status (exact_word, mapped_phrase, phrase, segment, none);
- word/phrase source-span map;
- rights receipt and release receipt;
- status, created_at, expires_at.

Voice request must reference an immutable revision/beat selection, not accept arbitrary text as if it were verified lesson narration. Arbitrary user text can be a separate user-content TTS operation with its own rights/status.

### 2.5 AssessmentItem
- assessment_item_id;
- lesson_revision_id + content_sha256;
- claim IDs assessed;
- question/options/answer-key digest;
- answer_key_verification_receipt;
- rubric/version;
- owner/session and expiry;
- status (draft, validated, active, submitted, invalidated, expired).

An answer key must be validated before it can update learner state. If a source/claim is revoked, dependent items are invalidated.

## 3. Lesson revision state machine

States:
- DRAFT: generation is incomplete; not user-released.
- GENERATED: content passes shape/schema validation.
- CLAIM_AUDIT_PENDING: claim extraction and source mapping required.
- EVIDENCE_REVIEW: claims have candidate evidence but unresolved support/rights.
- RELEASE_READY: all release gates for one or more channels pass.
- RELEASED: at least one channel-specific receipt is active.
- DISPUTED: conflicting evidence or oracle mismatch.
- REVOKED: release withdrawn; read access denied.
- EXPIRED: time-bound source/rights/release validity ended.
- DELETED: owner deletion completed; only minimal non-content audit tombstone remains if legally permitted.

Transitions must be explicit and compare-and-swap protected. No LLM or client can move a revision to RELEASE_READY/RELEASED/VERIFIED.

## 4. Claim state machine

- PROPOSED;
- MAPPED_TO_EVIDENCE;
- STRUCTURE_CHECKED;
- SUPPORTED_FOR_SCOPE;
- VERIFIED_FOR_SCOPE;
- DISPUTED;
- STALE;
- REVOKED;
- UNVERIFIED.

A claim can be VERIFIED_FOR_SCOPE only for the exact wording/scope, evidence digest, oracle/verifier version and validity interval in its receipt. Editing the wording, number, unit, date, subject or context creates a new claim digest and requires re-audit.

A lesson can contain a mixture of verified, unverified and illustrative claims. Do not assign one blanket "verified" badge to the whole lesson unless every claim in the displayed scope passes its required policy.

## 5. Channel release policy

| Channel | Required gate |
|---|---|
| Board text | Lesson schema valid; safety checks pass; claims have explicit verified/unverified status; source rights permit display |
| Voice/TTS | Board release + AUDIO_TTS rights + exact revision digest + permitted narration text |
| Assessment | Active revision + answer-key verification + claim linkage + assessment policy |
| Save | Owner authorization + immutable revision ID/digest; progress remains separate |
| Export | Explicit EXPORT rights and source/license checks; include provenance where required |
| Share | Explicit share scope/recipient authorization; private source material excluded unless permitted |

No channel inherits permission merely because another channel was allowed.

## 6. Revocation state machine and dependency graph

Revocation triggers:
- source owner withdraws content;
- reviewer/admin rejects or revokes prior approval;
- license/rights expires or is withdrawn;
- source becomes stale or materially corrected;
- oracle mismatch or factual correction;
- learner deletes their content/account;
- security incident or unauthorized disclosure.

Immediate transactional effects:
1. mark source/evidence/release receipt revoked;
2. mark linked claims revoked/disputed;
3. mark dependent lesson revisions not releasable;
4. mark voice renders invalidated and jobs cancel_requested;
5. mark dependent assessment items invalidated;
6. block all reads at the API/database release check.

Asynchronous cleanup:
- delete audio objects/cache;
- purge embeddings/FTS/cache copies;
- delete exported files where controlled;
- invalidate signed URLs;
- retry cleanup until complete and record a deletion receipt.

Read-time checks must deny access immediately, even if cache/object deletion is still pending.

## 7. Transaction boundaries

External LLM/TTS/parser work must not run inside a Postgres transaction.

Recommended short transactions/RPCs:
- create_lesson_revision: owner + content digest + idempotency key; immutable insert.
- attach_claim_evidence: insert candidate links with expected revision digest.
- finalize_channel_release: lock revision, check content digest/claim/rights/verification state, insert release receipt.
- create_voice_job: check active TTS receipt and exact revision digest, insert queued job and outbox event.
- claim_voice_job: atomic lease acquisition with attempt number and lease expiry.
- complete_voice_job: re-check release/rights/revocation, attach audio metadata once.
- submit_assessment: lock item, verify active status and answer-key receipt, insert attempt exactly once, update learner state atomically.
- revoke_source: atomically revoke source and mark dependent records invalid; cleanup runs asynchronously.
- delete_learner_data: create deletion job and cascade/queue dependent data deletion.

All external work occurs between short transactions. Each transaction is idempotent and checks expected version/digest.

## 8. Concurrency and race handling

- Every transition carries expected_state and expected_version.
- Only one worker may hold an unexpired job lease.
- Voice completion must fail if release was revoked while synthesis was running.
- Assessment submission must atomically claim/submit an active item and reject duplicates without double-counting.
- Lesson finalization must fail if content digest differs from claim audit digest.
- Source revocation and release finalization must serialize on source/revision dependencies; whichever commits first determines whether release can proceed.
- Use transaction-scoped row locks/unique constraints for state transitions; never rely on read-then-write API checks alone.

## 9. Compatibility migration from current schema

Keep learning_sessions.lesson_content during a compatibility period:
1. add lesson_revision_id and content_sha256 columns;
2. create immutable revision from current lesson_content on first migration/controlled backfill;
3. mark legacy revisions as provenance_incomplete/unverified;
4. make new API responses include revision ID/digest;
5. update voice request to bind revision/beat IDs;
6. update assessment generation to bind revision/claim IDs;
7. dual-read legacy sessions but do not upgrade their evidence state automatically;
8. stop writing mutable lesson_content only after all clients support revision references;
9. remove old field only in a later approved migration after backup/rollback test.

No backfill should fabricate claim/evidence receipts for old lessons.

## 10. Deletion and retention

- LessonRevision content and its sidecars follow the owner retention policy.
- Progress state is separate and may be retained/deleted under a separate learner-control policy.
- Voice audio and alignment must be deleted together; retain only minimal non-content job metadata if needed.
- Assessment item/answer key and attempt records have separate retention; deleting lesson content must not silently leave answer-key data without an approved policy.
- Revocation events may retain minimal digests/reason/actor metadata without retaining source text.
- Account deletion must cascade owner records and trigger cleanup for external object storage/caches.
- Exact retention durations require owner approval and privacy/legal review.

## 11. Required invariants

1. Immutable revision digest never changes.
2. Board/voice/assessment/save/export reference the same revision ID/digest.
3. Voice is never generated from a different revision than the one the learner is viewing.
4. Revoked source blocks dependent claims and channels at read time.
5. New lesson text requires a new revision and fresh claim audit.
6. LLM output never writes verification/rights/release receipts.
7. User progress is not stored as lesson content and vice versa.
8. Guest content remains ephemeral unless explicit authenticated save.
9. Assessment answer keys cannot update mastery without verification receipt.
10. A job cannot complete after cancellation, expiry or revocation.
11. Cache hits re-check current rights/release state.
12. No old revision is silently overwritten.

## 12. Acceptance tests

- two revisions of same session have different immutable digests;
- content mutation after release is rejected;
- voice request with wrong revision digest is rejected;
- TTS rights denied prevents provider call;
- revocation during voice generation prevents completion/release;
- source revocation blocks board and assessment reads immediately;
- stale signed URL/cache does not bypass revocation;
- duplicate create/submit/revoke calls are idempotent;
- concurrent finalization and revocation produce one valid serialized outcome;
- guest revision cannot be persisted without authentication;
- legacy lesson backfill is marked provenance_incomplete;
- deletion removes source text/audio/sidecars while retaining only approved audit tombstones.

## 13. Status

**IN_RESEARCH / DRAFT.** This is a target lifecycle design; no schema migration or RPC has been created. Current code does not yet bind voice/assessment to immutable revisions.

No source code, tests, dependency, database, migration, API, storage bucket, worker, merge or deployment changed.

**Next:** Batch 213 — API contract and migration sequencing for revision, claim, rights, release, voice and assessment tables, including backward compatibility and rollback.
