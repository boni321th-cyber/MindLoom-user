# 165 — Upload Intent State Machine & Storage/Database Reconciliation Contract (Batch 162)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 162 — durable upload intent and cross-system consistency design  
**Document ID:** MINDLOOM-UPLOAD-STATE-165  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — protocol and provider documentation research; no implementation  
**Parent documents:** 153–164  
**Scope:** upload intent, TUS session lifecycle, cross-service failure windows, idempotency, object-completion detection, webhook reliability, quarantine, verification, promotion, cleanup and reconciliation.  
**Change type:** Documentation only. No schema, SQL, Storage bucket, policy, object, API, code, dependency, test, account, merge or deployment changed.

---

## 0. Executive conclusion

A production upload workflow cannot be modelled as a single HTTP request or a single database transaction. MindLoom must coordinate:
- a Postgres upload-intent record;
- Supabase Storage object creation;
- a TUS resumable upload session (for larger files);
- content verification and isolated parsing;
- final object promotion;
- application retrieval/review state.

These operations do not form one atomic transaction. The browser can lose the final response after Storage has committed the object; the database can fail after the object is written; a webhook can be duplicated or arrive out of order; a TUS URL can expire while the upload intent remains pending.

**Core rule:** Postgres is the source of truth for workflow state, while Storage is the source of truth for binary object existence and bytes. Neither one alone is sufficient. Every transition must be idempotent and recoverable by reconciliation.

The Supabase Upload FAQ explicitly says:
- a client can lose its connection after sending all bytes while the upload completes without the client receiving the final response;
- in-progress resumable uploads are not queryable as a Storage record;
- a custom upload system is required to track them;
- Storage object triggers can be used to know when an upload has completed;
- abandoned partial uploads are cleaned automatically, but there is no manual cleanup trigger.

This confirms that the application needs its own intent ledger and recovery process.

## 1. Authoritative state ownership

| Concern | Authoritative system | Why |
|---|---|---|
| User identity | Supabase Auth JWT / verified server identity | Client-supplied user ID is untrusted |
| Tenant/class membership | MindLoom application database | Storage path does not prove membership |
| Upload intent and allowed purpose | MindLoom Postgres registry | Durable workflow state |
| Upload authorization | Storage RLS + verified app admission | RLS controls object operations; app checks quota/purpose |
| Bytes and object metadata | Supabase Storage | Object store is authoritative for file bytes |
| Final content hash | Trusted verifier over downloaded object bytes | Client hash is not proof of stored content |
| Content classification/MIME | Trusted verifier | Extension/Content-Type are claims |
| Review/rights state | MindLoom registry and reviewer workflow | Storage owner is not a reviewer |
| Retrieval eligibility | Governance/release policy | Uploaded does not mean trusted or indexed |
| Event delivery | Persistent outbox/inbox | Webhook is at-least-once and may reorder |

Never infer a workflow state from object path alone, a client callback, a TUS upload URL, or a Storage webhook payload without reading authoritative state.

## 2. Proposed upload-intent state machine

States are application-level states; they are not Supabase Storage states.

1. `requested` — authenticated principal requests an upload.
2. `admitted` — server verifies principal, tenant, purpose, quota, declared size and policy.
3. `upload_authorized` — server creates a unique immutable staging path and records the chosen upload mode.
4. `uploading` — TUS or standard upload is in progress; the TUS URL itself is treated as a secret bearer capability.
5. `uploaded_unconfirmed` — client or trigger indicates completion, but server has not verified the object.
6. `uploaded_quarantined` — server independently confirms object exists at the exact intent path and records object size/ETag/version metadata.
7. `verifying` — checksum, signature, MIME, file structure, decompressed size and parser budget checks run.
8. `verified_pending_review` — technical validation passed; source authority, copyright/rights and curriculum review are not yet approved.
9. `approved` — authorized reviewer/policy approves the source for a specified use.
10. `promoting` — trusted worker writes/copies the approved immutable object to a final namespace and records the result.
11. `ready` — registry and final object are reconciled; retrieval may use the object under approved scope.
12. `rejected` — invalid, unsupported, unauthorized, rights-ineligible or policy-rejected.
13. `expired` — upload intent/TUS session expired before completion.
14. `cancelled` — user or system cancels before finalization.
15. `cleanup_pending` — staging object/partial session cleanup is required.
16. `cleanup_complete` — object cleanup confirmed and registry retained as an audit tombstone.
17. `recovery_required` — DB/object state mismatch or an unrecoverable transition requires operator attention.

Do not collapse `uploaded`, `verified`, `approved` and `ready` into one boolean.

## 3. Transition guards

| From → To | Actor | Mandatory guard |
|---|---|---|
| requested → admitted | API | Valid JWT, active user, tenant membership, upload purpose allowlist, quota |
| admitted → upload_authorized | API | Server-generated intent ID/path, immutable path, byte cap, private bucket |
| upload_authorized → uploading | Client/Storage | TUS/standard session created; no upsert |
| uploading → uploaded_unconfirmed | Storage callback/client | Completion signal only; not yet trusted |
| uploaded_unconfirmed → uploaded_quarantined | Verifier/API | Object exists at exact key, exact bucket, expected owner/purpose, actual byte count |
| uploaded_quarantined → verifying | Worker | Durable job/outbox row claimed idempotently |
| verifying → verified_pending_review | Worker | Hash, signature, MIME, parser and resource checks pass |
| verifying → rejected | Worker | Validation fails or limit exceeded |
| verified_pending_review → approved | Reviewer/policy engine | Reviewer identity, rights, source provenance, curriculum scope and audit record |
| approved → promoting | Worker | Promotion intent persisted; destination key unique |
| promoting → ready | Worker/reconciler | Final object confirmed, registry final key/hash/size match |
| any pre-ready state → recovery_required | Reconciler | Mismatch, timeout or ambiguous external outcome |
| eligible state → cleanup_pending | Cleanup service | Retention/cancel/reject policy authorizes deletion |
| cleanup_pending → cleanup_complete | Cleanup service | Storage API confirms removal or object absent after verification |

A client cannot transition a record to verified, approved or ready.

## 4. Idempotency contract

### 4.1 Intent idempotency

The API should accept an idempotency key for intent creation. A unique constraint should bind:
- authenticated principal;
- tenant;
- idempotency key;
- request fingerprint (purpose, declared byte size, declared content category).

If the same key and same fingerprint are repeated, return the same intent. If the same key is reused with a different fingerprint, reject with a conflict. Do not create a second path or consume quota twice.

### 4.2 Object path idempotency

- Generate a random, non-guessable object ID on the server.
- Never use the user filename as the authoritative object key.
- Never let the browser choose owner, tenant, bucket, prefix or final path.
- Never reuse a final path for a different source revision.
- Disable upsert.
- A TUS resume uses the same TUS upload resource; a new expired session gets a new upload session and only reuses the intent's reserved object path if the previous attempt is proven absent/abandoned and no final object exists.
- If Storage returns 409, do not blindly retry with upsert. Reconcile the existing object and intent first.

### 4.3 Worker idempotency

Every verifier/finalizer/cleanup job needs:
- stable job ID;
- intent ID and source object identity;
- explicit attempt counter;
- lease/claim timeout;
- idempotent state transition;
- deterministic outcome record;
- bounded retries;
- dead-letter/recovery state after exhaustion.

A worker that crashes after writing the final object but before updating Postgres must be able to discover the final object and complete the registry transition without duplicating content.

## 5. Cross-system crash matrix

| Failure point | Possible observed state | Required recovery |
|---|---|---|
| Intent DB commit fails | No intent | Client retries same idempotency key |
| Intent committed, upload URL not created | Intent exists, no session | API retries session creation safely |
| TUS session created, response lost | Session exists but client may not know URL | Create new intent/session only after checking known state; do not assume no session |
| Client disconnects mid-chunk | Partial TUS upload | Resume same URL while valid; otherwise expire intent and create a new session |
| All bytes sent, final response lost | Object may exist; client thinks failed | Reconciler checks exact object; do not create duplicate or overwrite |
| Object committed, DB status update fails | Object exists, intent says uploading | Object trigger/outbox or reconciliation marks uploaded_unconfirmed |
| Duplicate trigger/webhook | Same event delivered again | Inbox dedupe by provider event ID; state transition idempotent |
| Event arrives out of order | Old event arrives after finalization | Read current object + intent state; event is a wake-up signal only |
| Verifier crashes before result | Quarantined object, job leased | Lease expiry permits retry |
| Verifier crashes after result write | Result may exist, job not acknowledged | Idempotent result key prevents duplicate result |
| Promotion object copy succeeds, DB update fails | Final object exists, state promoting | Reconciler verifies hash and commits ready state |
| DB marks ready before final object exists | False-ready record | Prohibit this ordering; final object check precedes ready |
| Cleanup delete succeeds, DB update fails | Object absent, cleanup_pending | Reconcile absence and mark cleanup_complete |
| Cleanup DB state updates first, delete fails | Object remains but record says deleted | Prohibit this ordering; keep cleanup_pending until Storage confirms |
| User loses access mid-TUS | Subsequent request denied by RLS | Session stops; intent is cancelled/expired according to policy |
| TUS URL expires | Session cannot resume | New session only after reconciliation; no blind path reuse |

## 6. Completion detection: client response is not authoritative

Supabase's Upload FAQ describes a real ambiguous outcome: the client may lose its connection after sending all bytes while the upload completes without the client receiving the final response.

Therefore:
- the client completion callback is a notification, not proof;
- a Storage object trigger can wake the verifier;
- the trigger must not directly mark the object approved/ready;
- the verifier must read the object through a trusted path and compare its metadata to the intent;
- a periodic reconciler must find objects with intents stuck in uploading/uploaded_unconfirmed and intents whose object is missing;
- the database record must be idempotent under duplicate trigger delivery.

Source: https://supabase.com/docs/guides/storage/uploads/faq

## 7. Webhook/event reliability

Supabase Platform Webhooks documentation states that deliveries are at-least-once, can be duplicated and can arrive out of order. It recommends:
- verifying the signature;
- deduplicating with the event ID;
- responding quickly and processing asynchronously;
- persisting processed event IDs;
- not relying on event order;
- treating the event as a trigger, not as the current state of the resource;
- checking delivery history because repeated failures may become permanently failed without a separate notification.

For MindLoom, apply these rules to any Storage/object event integration:
- persist event ID in an inbox table with a unique constraint;
- enqueue a job in the same DB transaction as inbox insertion;
- respond quickly after durable enqueue;
- read current object state before acting;
- periodically reconcile missed events;
- monitor permanently failed delivery history;
- never let event payload directly set approved/ready.

Source: https://supabase.com/docs/guides/platform/webhooks

## 8. TUS-specific contract

Supabase Storage:
- creates a unique upload URL for each upload;
- uses PATCH for chunks;
- upload URL is valid up to 24 hours;
- concurrent use of the same upload URL returns 409 for competing clients;
- different upload URLs targeting the same path: first successful completion wins by default; x-upsert changes to last completion wins.

The TUS protocol specification describes capability discovery via OPTIONS and extension negotiation. Expiration and checksum behavior must be discovered from the server's Tus-Extension response; do not assume every optional TUS extension is enabled.

MindLoom client should:
- negotiate supported extensions rather than assume them;
- persist the upload intent ID and client resume URL only in a protected session context;
- never put the TUS URL into analytics, logs, telemetry or public error reports;
- check expiry before resume;
- on 404/410 or expired URL, reconcile before creating a replacement session;
- use server-verified whole-object SHA-256 after upload, even if chunk checksums are supported;
- distinguish TUS chunk integrity from full-object content identity.

The TUS checksum extension is optional in the protocol. The server advertises support through OPTIONS/Tus-Extension; only then may a client rely on it. A per-chunk checksum does not replace a trusted full-object hash.

Sources:
- https://supabase.com/docs/guides/storage/uploads/resumable-uploads
- https://tus.io/protocols/resumable-upload.html

## 9. Storage event and reconciliation design

### 9.1 Event inbox

Persist:
- provider event ID;
- event type/version;
- bucket/object key;
- provider event timestamp;
- received timestamp;
- payload hash;
- signature verification result;
- processing status;
- dedupe result;
- correlation/upload intent ID when resolved.

Do not store signed URLs or secret-bearing upload URLs in event payload logs.

### 9.2 Reconciliation queries (conceptual)

A scheduled reconciler should compare:
1. intents in uploading/uploaded_unconfirmed whose deadline elapsed;
2. Storage objects in the reserved staging namespace without an active intent;
3. intents marked uploaded_quarantined with missing objects;
4. intents marked promoting with a final object already present;
5. intents marked ready whose final object is missing or hash mismatched;
6. cleanup_pending records whose object is already absent;
7. expired TUS intents that still have a completed object.

Because in-progress TUS sessions are not queryable as ordinary completed Storage objects, the app cannot rely on a simple bucket listing to see every upload in progress.

### 9.3 Retention and cleanup

- Store intent tombstones and audit metadata after object deletion.
- Delete bytes through the Storage API, not direct SQL on storage.objects.
- Never delete an object based only on a stale event.
- Cleanup only after verifying tenant, state, retention, legal/rights hold and object identity.
- Keep staging retention short but long enough to recover transient worker failures.
- Keep approved source retention independent from learner cancellation policy.
- Do not let lifecycle expiry silently delete a source still referenced by a ready lesson or evidence record.

## 10. Required observability

Every upload lifecycle event should be correlated by:
- upload_intent_id;
- tenant_id;
- principal_id;
- object_id;
- bucket and opaque key;
- source revision;
- worker/job ID;
- trace ID;
- idempotency key hash (not raw secret);
- provider event ID.

Metrics:
- intent admission/rejection rate;
- bytes requested vs bytes stored;
- upload completion rate;
- TUS resume success/expiry rate;
- 409 conflict rate;
- client disconnect ambiguity rate;
- orphan object count/bytes;
- missing object count;
- checksum mismatch rate;
- verifier queue age;
- promotion failure rate;
- cleanup backlog;
- webhook retry/dead-letter count;
- ready records with failed integrity checks (must be zero).

Never log JWTs, service-role keys, signed URLs, TUS upload URLs or file contents.

## 11. Acceptance criteria before implementation

1. Repeated intent creation with same idempotency key returns same intent.
2. Reusing idempotency key with different request fingerprint is rejected.
3. User cannot select another user's tenant or object path.
4. Unique object key is generated server-side.
5. Upsert is disabled for learner upload.
6. Upload completion response loss is recoverable.
7. Duplicate/out-of-order object events do not duplicate state transitions.
8. Event signature is verified and event ID deduped.
9. Worker crash after object write but before DB update is recoverable.
10. Worker crash after DB job claim can be retried after lease expiry.
11. Promotion crash after object copy but before DB update is recoverable.
12. Ready state is impossible without verified final object.
13. TUS URL expiry triggers reconciliation before a new upload attempt.
14. Abandoned partial uploads do not permanently consume application quota.
15. Quota reservation is released exactly once after rejection/cancel/expiry.
16. User access revocation stops subsequent non-signed TUS requests.
17. Client cannot mark source verified, approved or ready.
18. Storage events are triggers, not state authority.
19. Periodic reconciliation detects missed events and orphan/missing objects.
20. Backup restore reproduces registry and object manifest consistency.

No implementation or test was performed.

## 12. Next sequence

1. Inspect actual repository upload/API call graph and determine whether any upload intent, object trigger or webhook exists beyond the audited files.
2. If none exists, keep this state machine as the design baseline; do not build the pipeline before schema and provider selection.
3. Connect the correct Supabase project and inspect current buckets, policies, triggers and webhook configuration read-only.
4. Decide whether Storage object triggers or platform webhooks are available/appropriate for the actual project; retain periodic reconciliation regardless.
5. Define the registry schema and unique constraints from this state machine.
6. Benchmark parser workers separately from upload transport.
7. Obtain separate approval before any SQL, bucket, trigger, webhook, upload or deployment change.

**Final status:** IN_RESEARCH / DRAFT. The upload-intent and reconciliation contract is defined at the design level. No implementation, project configuration, account inspection, upload or test occurred.
