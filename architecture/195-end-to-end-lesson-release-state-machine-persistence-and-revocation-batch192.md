# End-to-End Lesson Release State Machine, Persistence & Revocation

**Document ID:** MINDLOOM-ARCH-VERIFY-195  
**Research batch:** 192  
**Status:** IN_RESEARCH / DRAFT — lifecycle, transaction and security design; no migration/API changes  
**Current baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 00-architecture-plan, 189–194  
**Scope:** Define end-to-end lifecycle states and atomic persistence/revocation for lesson revisions, claims, evidence, verification, rights, board, voice, guest lessons and saved learner sessions.

## 1. Executive decision

The current API:
- generates the lesson;
- if authenticated, inserts learning_sessions with lesson_content and then separately inserts activity_events;
- if guest, returns the generated lesson without persistent session storage;
- does not persist claim/evidence/release sidecars;
- stores voice job state in voice_generation_jobs, with user ownership and 10-minute expiry;
- processes voice jobs with FastAPI BackgroundTasks in the same API process;
- stores voice audio_base64 in the JSONB result (up to 10 MiB raw audio before base64 expansion);
- prunes expired voice jobs only when a new voice job is created.

The learning_sessions.lesson_content constraint is pg_column_size <= 262144 bytes. Keep provenance metadata and large audio/source payloads out of lesson_content.

**Decision:** separate lesson content, learner progress, provenance, rights and voice rendering into distinct lifecycles. Use immutable lesson revisions and receipts. Use one database transaction for each state transition that must be atomic. Use read-time revocation checks so an expired/revoked source or rights decision cannot continue to authorize cached content.

## 2. Separate lifecycles — never conflate states

### 2.1 LessonRevision state machine

- draft_generated;
- claims_extracted;
- evidence_linked;
- verifying;
- ready_verified;
- ready_partial;
- released;
- released_with_unverified_explanation;
- blocked;
- superseded;
- revoked;
- expired;
- deleted/tombstoned.

Allowed high-level path:
- draft_generated → claims_extracted → evidence_linked → verifying;
- verifying → ready_verified or ready_partial or blocked;
- ready_verified → released;
- ready_partial → released only if the omitted/blocked claims are removed or clearly disclosed and the lesson remains pedagogically coherent;
- released → superseded when a new revision is created;
- released → revoked when a source, oracle, rights or policy receipt is invalidated;
- any nonterminal state → expired/deleted according to retention policy.

A revision's content digest is immutable after release. Edits create a new revision.

### 2.2 Claim state machine

- candidate;
- extracted;
- evidence_linked;
- verified_for_scope;
- source_supported;
- unverified_general;
- illustrative_only;
- needs_human_review;
- disputed;
- blocked;
- released;
- revoked.

A claim can be source_supported without being mathematically verified, or mathematically verified without needing a web citation. The state must preserve the verification method.

### 2.3 RightsDecision state machine

- allowed;
- conditional;
- denied;
- expired;
- revoked.

A decision is scoped to an operation: internal retrieval, external model prompt, embedding, learner display, TTS, save, export, cache or retention. A decision for one operation never implies permission for another.

### 2.4 VoiceRender state machine

- not_requested;
- queued;
- processing;
- completed_exact;
- completed_partial;
- completed_coarse;
- failed;
- stale;
- revoked;
- expired.

A completed voice render must reference the exact lesson revision and narration digest. A voice render cannot make a blocked claim releasable.

### 2.5 LearningSession state machine

- started;
- active;
- paused;
- completed;
- abandoned;
- deleted.

Session progress (current step, quiz attempts, mastery) is separate from lesson revision state. Completing a session does not verify the lesson; revoking a source does not erase the learner's progress record unless deletion/retention policy requires it.

## 3. End-to-end transition sequence

1. Generate draft lesson and route/capability execution metadata.
2. Compute immutable lesson content digest.
3. Extract final lesson claims and assign server IDs.
4. Link exact source evidence and/or capability oracle records.
5. Evaluate rights for every required operation.
6. Run independent verification and high-risk review.
7. Remove, rewrite or mark unsupported claims; regenerate if needed.
8. Re-extract claims from the repaired final lesson.
9. Issue release receipt for the exact content digest and permitted channels.
10. Persist revision, claims, links, receipts and session association atomically.
11. Render board only from the released revision/claim map.
12. Generate voice only from the released narration digest and AUDIO_TTS rights decision.
13. Attach voice object and word/claim alignment metadata atomically.
14. Save learner progress independently.
15. On edit, create a new revision; on source/rights revocation, revoke affected releases and future outputs.

No transition may skip verification/rights checks simply because the lesson was generated successfully.

## 4. Atomic database transaction boundaries

### 4.1 Current write gap

The current authenticated lesson path performs:
1. POST learning_sessions with lesson_content;
2. separate POST activity_events.

These are separate REST requests, not one transaction. If the second request fails, the first insert may already exist while the API reports a failure. A future provenance graph would multiply this partial-write risk if every table were written independently.

### 4.2 Required atomic operations

Use a single Postgres database function/RPC for each logically atomic transition:
- create_lesson_revision: insert revision metadata, claim candidates, initial provenance state and session link;
- finalize_lesson_release: verify required claim/rights/receipt states, create immutable release receipt and update revision state;
- attach_voice_render: verify revision digest/rights, attach audio object reference, word boundaries digest and voice metadata;
- save_session_progress: update progress only, never mutate released lesson content;
- revoke_lesson_release: create a revocation receipt and mark affected release projections revoked;
- delete_lesson_data: enforce retention/deletion across revision, claims, links, receipts and voice objects.

Database functions can be called through Supabase RPC. Keep the operation within one Postgres transaction; on failure, roll back the complete state transition.

Do not make one function perform long TTS, OCR, model inference or web retrieval. External work occurs outside the transaction, then a short atomic attach/finalize operation commits the result.

### 4.3 Idempotency

Each operation accepts an idempotency key:
- revision: user/session + normalized question digest + generation attempt ID;
- release: lesson_revision_id + content_digest + policy_version;
- voice: lesson_revision_id + narration_digest + voice_profile_version;
- revocation: source/rights event ID + affected revision ID;
- progress: session_id + client event ID.

Repeated retries return the same committed result rather than duplicate rows or audio objects.

## 5. Persistence model

Normalized sidecar records:
- lesson_revisions;
- lesson_claims;
- evidence_items or references to a canonical evidence registry;
- claim_evidence_links;
- verification_receipts;
- rights_decision_receipts;
- lesson_release_receipts;
- lesson_revocation_receipts;
- lesson_step_claims;
- teaching_beats;
- voice_render_records;
- voice_segment_claims;
- lesson_lifecycle_events.

Existing learning_sessions remains the learner progress/session record and references lesson_revision_id. Keep lesson_content under the existing 262,144-byte guard.

Store large audio in a private object bucket only if the $0 storage budget and retention policy permit it. Otherwise use a bounded ephemeral response and explicitly report that the audio is not durably stored. Do not store 10 MiB audio payloads as JSONB rows.

## 6. RLS, service-role and ownership rules

- learning_sessions remains user-owned; the learner can read only their own session rows.
- lesson_revisions inherit ownership from learning_session or an explicit owner_id.
- claims and claim-evidence links are readable only when the parent revision is readable.
- clients cannot insert/update verification receipts, rights decisions or release receipts.
- only trusted server/database functions can create immutable receipts.
- voice render records are readable only by the revision owner.
- voice_generation_jobs must keep immutable user_id and owner-filtered reads.
- guest lessons are not written to user-owned tables unless the learner explicitly saves them after authentication.
- service_role/secret keys remain server-only; they bypass RLS, so server-side ownership checks must be correct.
- If a SECURITY DEFINER function is necessary, pin search_path to empty, schema-qualify every object, revoke broad EXECUTE grants and grant only the intended role. Prefer ordinary RLS-protected functions where possible.
- Index owner_id/student_id, lesson_revision_id, claim_id, source_id, status and expiry columns used by RLS and lookup queries.

Supabase guidance:
- RLS and grants both apply; enabling RLS alone does not remove existing grants.
- Private Storage buckets require RLS or time-limited signed URLs.
- A signed URL cannot be individually revoked; deleting/moving/renaming the underlying object invalidates it. Use short expiry and object deletion for revocation.

## 7. Source and rights revocation

Revocation must be enforceable at read time, not only through a background cleanup job.

On source or rights revocation:
1. create an immutable revocation event/receipt;
2. mark the canonical evidence item or rights decision revoked;
3. compute affected claim IDs and lesson revision IDs;
4. set affected release projections to revoked or partially_revoked;
5. block future board/voice/export requests for affected claims;
6. prevent new TTS synthesis and invalidate queued voice jobs;
7. delete or move affected private audio objects where required;
8. invalidate local/cache entries by source/content/rights digest;
9. preserve the original release receipt and link the revocation receipt;
10. create a new lesson revision if a corrected source or replacement claim is available.

Do not mutate an old immutable receipt to pretend it was never issued. A revocation is a new event that supersedes its permission.

For large fan-out revocations, enqueue an event and process asynchronously, but every read path checks the current revocation state immediately. This avoids a window where stale cached audio or board content remains accessible while the queue catches up.

## 8. Voice object lifecycle and signed URLs

Preferred audio lifecycle:
- private bucket/object path scoped to owner and lesson revision;
- audio object digest and content type stored in voice_render_records;
- signed URL issued only after owner/revision/release/rights checks;
- short signed URL lifetime;
- revocation deletes/moves the object and blocks future URL creation;
- cached audio key includes lesson digest, narration digest, provider/model/voice version, normalization version and rights decision.

Supabase Storage private buckets are subject to RLS and signed URLs are time-limited. Because individual signed URLs cannot be revoked independently, do not issue long-lived links for sensitive lesson audio. If immediate revocation is required, delete/move the object and stop serving new signed URLs.

## 9. Guest and authenticated behavior

### Guest
- /api/lesson currently allows guest generation.
- Guest output is ephemeral and has no learning_sessions row.
- Current LessonPlayer requires a signed-in session for voice; text/board remain usable.
- Guest provenance may be held in a bounded ephemeral response/cache with no persistent user identity.
- Do not silently attach guest content to an account after sign-in. Require an explicit save/claim action and create a new owned revision.

### Authenticated learner
- Current API auto-inserts learning_sessions with lesson_content during lesson generation.
- Future flow should create a draft/revision and persist it only after the release policy allows the intended channels, or persist it with an explicit draft/blocked status.
- Save lesson means persist an immutable lesson revision and provenance sidecar.
- Save progress means update current step/quiz/session state only.
- Export/share is a separate rights operation.

Guest access, Supabase Auth and session persistence must remain unchanged during the first provenance rollout.

## 10. Retention, deletion and audit

Define separate retention periods for:
- lesson content;
- progress/session metadata;
- claim/evidence locators;
- raw source excerpts;
- verification/release/revocation receipts;
- audio files and word-boundary metadata;
- failed/expired voice jobs;
- operational audit events.

Deletion policy:
- delete learner-owned content and audio where legally/policy required;
- remove or anonymize user identifiers from retained aggregate metrics;
- preserve only minimal non-identifying audit facts when retention is required;
- cascade or tombstone sidecar references consistently;
- do not keep raw source excerpts merely because a claim references them;
- expired voice job rows and audio objects must be cleaned independently.

No retention period is approved in this document; it requires a product/legal/privacy decision.

## 11. State-machine invariants

1. A released revision's content digest never changes.
2. An edit always creates a new revision.
3. A release receipt references exactly one revision/content digest and policy version.
4. No claim is marked verified by the lesson generator or capability handler itself.
5. Rights for board display do not imply rights for external TTS or export.
6. A voice render cannot outlive its source revision/rights state.
7. A session's progress state does not imply lesson correctness.
8. A guest lesson is not persisted to a user account without explicit action.
9. A failed transaction leaves no partial revision/claim/release graph.
10. Every external job is idempotent and bound to immutable content digests.
11. Revocation blocks reads immediately, even if cleanup is pending.
12. Old receipts remain immutable; revocation is represented by a new receipt.
13. Clients cannot forge claim, verification, rights or release states.
14. Large audio and source text are not stored in lesson_content.
15. No service-role key is exposed to the browser.

## 12. Required tests

- transaction rollback when any sidecar insert fails;
- duplicate idempotency key returns the original revision/job;
- user A cannot read user B's revision, claims, evidence links, receipts or voice;
- guest lesson is not persisted;
- guest-to-auth save requires explicit action and creates an owned revision;
- source revocation blocks board/voice/export immediately;
- signed URL invalidation after object deletion/move;
- expired/revoked TTS rights prevent new audio and invalidate affected render;
- voice job expiry and interrupted BackgroundTasks state recovery;
- audio object digest matches lesson revision/narration digest;
- lesson edit invalidates old voice and claim maps;
- lesson_content remains below 262,144-byte constraint;
- progress update cannot mutate lesson_content or release receipts;
- service-role function grants and RLS are tested with anon/authenticated/service_role;
- SECURITY DEFINER search_path and EXECUTE grants are checked;
- cleanup removes expired job rows/audio without deleting current session progress.

## 13. References

- Supabase Database Functions/RPC: https://supabase.com/docs/guides/database/functions
- Supabase Row Level Security: https://supabase.com/docs/guides/database/postgres/row-level-security
- Supabase secure data/service keys: https://supabase.com/docs/guides/database/secure-data
- Supabase private Storage and signed URLs: https://supabase.com/docs/guides/storage/serving/downloads
- Supabase Storage access control: https://supabase.com/docs/guides/storage/security/access-control

## 14. Final status

**IN_RESEARCH / DRAFT.** The current lesson flow persists authenticated lesson_content and activity events through separate REST requests, while guest lessons remain ephemeral. The proposed state machine introduces immutable revisions, atomic release/persistence transitions, operation-specific rights and immediate read-time revocation. Voice job rows are persisted, but the worker is process-local and audio is currently stored as large base64 JSONB results.

No code, database table, RPC, migration, RLS policy, storage bucket, API, account, worker, service, merge or deployment changed.

**Next:** Batch 193 — system-level end-to-end test and observability matrix for all 25 engines, claims, evidence, board/voice and lifecycle failures.
