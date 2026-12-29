# D-01 Worker Lifecycle, Job Admission, Heartbeat Expiry and Safe Shutdown Contract — Batch 411

**Document ID:** MINDLOOM-ARCH-416  
**Research batch:** 411  
**Status:** IN_RESEARCH / DRAFT — worker/job lifecycle contract; no queue or worker implementation  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 403, 407, 410, 413 and 415  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

MindLoom needs a durable, bounded job lifecycle for work that can outlive an HTTP request: voice generation, document ingestion, scientific computation, retrieval/embedding and future isolated model tasks.

The inspected voice endpoint currently:
- authenticates the user and applies a user-scoped rate limit;
- inserts a Supabase `voice_generation_jobs` row with status `queued`;
- schedules `_run_voice_job` through FastAPI `BackgroundTasks` in the same API process;
- updates the row to `processing`, then `completed` or `failed`;
- polls status/results only for the authenticated owner;
- deletes expired rows through `_prune_voice_jobs`.

This is useful asynchronous HTTP behavior, but it is not a durable worker queue: the payload is passed to an in-process callable, and the inspected flow has no worker claim/lease, heartbeat, fencing token, cancellation endpoint, attempt counter or restart recovery protocol. If the process exits after the database row is inserted, the persisted row alone does not contain enough information in the inspected flow to resume the task.

The proposed V1 default is a **database-backed queue using the existing Postgres/Supabase foundation**, with atomic claims and bounded workers. Do not add Redis or a paid queue service unless measured throughput/locking contention proves the database queue inadequate.

## 2. Job lifecycle state machine

| State | Meaning | Terminal |
|---|---|---:|
| CREATED | request validated; job record allocated | no |
| QUEUED | payload reference and admission reservation persisted | no |
| CLAIMED | worker atomically claimed job and received lease/fencing token | no |
| RUNNING | worker started the operation | no |
| CANCEL_REQUESTED | cancellation requested; worker must stop safely | no |
| RETRY_WAIT | retryable failure; next_attempt_at is in future | no |
| SUCCEEDED | output reference and receipt persisted | yes |
| FAILED_FINAL | non-retryable or attempt limit reached | yes |
| CANCELLED | cancellation completed and output withheld | yes |
| EXPIRED | retention deadline reached; payload/result no longer available | yes |
| DEAD_LETTER | exhausted/ambiguous work requiring operator review | yes |

Allowed transitions:
- CREATED → QUEUED or FAILED_FINAL;
- QUEUED → CLAIMED, CANCELLED, EXPIRED;
- CLAIMED → RUNNING, RETRY_WAIT, CANCEL_REQUESTED, DEAD_LETTER;
- RUNNING → SUCCEEDED, RETRY_WAIT, FAILED_FINAL, CANCEL_REQUESTED, DEAD_LETTER;
- CANCEL_REQUESTED → CANCELLED or DEAD_LETTER;
- RETRY_WAIT → CLAIMED, CANCELLED, EXPIRED, DEAD_LETTER.

Terminal states never return to active. A retry creates a new attempt under the same job identity only when the operation is idempotent and the retry policy allows it; a terminal job is not reopened by editing status.

## 3. Durable job record

| Field | Required | Purpose |
|---|---:|---|
| job_id | yes | opaque stable job identity |
| owner_id | yes | authenticated user/tenant owner |
| job_type | yes | allowlisted operation class |
| contract_id/version | conditional | exact capability contract |
| registry_snapshot_digest | conditional | immutable registry version |
| payload_ref | yes | encrypted/protected payload reference |
| payload_digest | yes | integrity binding; not a substitute for access control |
| output_ref | no | protected output reference |
| output_digest | no | output integrity |
| status | yes | lifecycle state |
| priority_class | yes | bounded priority class, not arbitrary user priority |
| idempotency_key | yes | duplicate request protection |
| request_fingerprint | yes | privacy-reviewed request identity |
| created_at / updated_at | yes | UTC timestamps |
| next_attempt_at | conditional | retry schedule |
| attempt_count / max_attempts | yes | bounded retry |
| lease_owner | conditional | worker identity |
| lease_token | conditional | unguessable/fencing token or monotonic generation |
| lease_expires_at | conditional | lease deadline |
| heartbeat_at | conditional | last worker progress |
| cancellation_requested_at | no | cancellation signal |
| started_at / finished_at | no | execution timing |
| resource_budget_ref | yes | approved CPU/memory/time/output budget |
| execution_receipt_ref | no | contract/runtime/worker evidence |
| error_code | no | stable sanitized failure reason |
| expires_at | yes | payload/result/job retention deadline |
| schema_version | yes | job record schema |

Do not store secrets or raw provider credentials in job records. Payloads/results require owner-scoped access, encryption at rest, short retention and explicit deletion policy. A digest is not anonymization for low-entropy text.

## 4. Queue architecture

### 4.1 V1 database-backed queue

Use Postgres as the durable source of truth:
- API validates/authenticates request;
- admission controller checks per-user and global capacity;
- payload is persisted to a protected location;
- job row is inserted transactionally as QUEUED;
- worker claims jobs through one atomic database operation/RPC;
- lease/fencing token prevents stale worker updates;
- worker stores result and terminal state;
- API polling reads only owner-authorized status/result.

The claim operation should use transactional row locking or an atomic conditional update so two workers cannot claim the same active attempt. The implementation must be verified against actual Supabase/Postgres transaction and RPC behavior; a sequence of separate REST reads/writes is not an atomic claim.

### 4.2 Why not add Redis immediately

- The current project already uses Supabase/Postgres.
- A second queue service introduces another credential, network dependency, operational failure mode and free-tier constraint.
- A database queue is sufficient for low/medium throughput when claims are indexed, bounded and measured.
- If lock contention or polling cost becomes material, evaluate a dedicated broker after load evidence; do not pre-emptively add infrastructure.

### 4.3 Queue separation

Separate queues or concurrency pools by execution class:
- short deterministic CPU tasks;
- long scientific/native tasks;
- network/provider-bound voice tasks;
- document/OCR parsing;
- embedding/model inference.

Do not let one slow native task pool starve latency-sensitive API requests. Isolation may initially be process-level rather than a fleet of paid services; only deploy separate workers where the dependency/resource profile requires it.

## 5. Atomic claim, lease and fencing

Claim protocol:
1. worker authenticates using a workload identity;
2. worker requests the next eligible job for its allowlisted job types;
3. database atomically selects and claims one row;
4. claim sets worker ID, fresh lease token, lease expiry and attempt number;
5. worker verifies payload, contract, registry, dependency and budget digests;
6. worker starts only if all pinned digests match;
7. worker periodically renews the lease while making progress;
8. worker commits output/status only if its lease token is still current.

Fencing:
- every claim has a token/generation;
- an expired worker cannot overwrite a newer attempt's status/result;
- completion update must compare job ID + current lease token + active state;
- if the token no longer matches, discard the stale completion and preserve diagnostic metadata;
- no worker may change owner_id, job_type, contract identity or immutable request metadata.

A lease without fencing is insufficient: a paused worker can resume after its lease expires and overwrite a newer worker's result.

## 6. Heartbeat and lease expiry

Heartbeat fields:
- worker_id;
- worker build/lock digest;
- job_id;
- lease token;
- heartbeat timestamp;
- progress stage;
- resource counters;
- cancellation acknowledgement.

Heartbeat policy:
- renew only while the worker is actually progressing and within budget;
- never extend indefinitely without a maximum job deadline;
- heartbeat expiry marks the attempt LOST/STALE and triggers recovery evaluation;
- worker digest mismatch immediately prevents new claims;
- heartbeat endpoint must be authenticated and rate-limited.

Do not invent heartbeat/lease durations in this architecture batch. Derive them from measured task duration, worker scheduling jitter, database latency and cancellation requirements, then store them in a versioned JobPolicy.

## 7. Admission control

Before a job is queued, validate:
- authenticated owner and permission;
- job type allowlist and contract status;
- payload byte size and schema;
- per-user rate/concurrency quota;
- global queue capacity;
- per-class queue capacity;
- estimated resource class;
- dependency/worker availability;
- idempotency key and duplicate request behavior;
- retention policy and storage availability.

Admission outcomes:
- ACCEPTED;
- DUPLICATE_EXISTING;
- RATE_LIMITED;
- QUEUE_FULL;
- CAPABILITY_UNAVAILABLE;
- CAPABILITY_BLOCKED;
- RESOURCE_LIMIT;
- INVALID_PAYLOAD;
- STORAGE_UNAVAILABLE.

Queue admission must be atomic with job creation/reservation. If capacity cannot be reserved, do not create a misleading queued job.

## 8. Retry and idempotency policy

Retry classes:
- **R0 never retry:** invalid input, authorization failure, policy/security block, unsupported contract.
- **R1 safe bounded retry:** transient network/worker interruption for idempotent operations with intact payload and unchanged pinned contract.
- **R2 manual review:** ambiguous provider completion, external side effect, lost acknowledgement, possible duplicate charge/write or non-idempotent task.

Rules:
- bounded attempt count;
- exponential backoff with jitter;
- retry-after honored for provider rate limits;
- no retry storm when dependency is unavailable;
- same idempotency key returns the existing job/result rather than creating duplicate work;
- every attempt has its own attempt ID/receipt;
- do not retry with a different model/contract/registry snapshot silently;
- output from a stale attempt is discarded;
- a retry must preserve the original payload and semantic contract.

For voice generation, retry may be safe only if generation is side-effect-free and cache/result writes are idempotent. Provider billing/rate effects and cache behavior must be measured; do not assume retries are free.

## 9. Cancellation

Cancellation states:
- queued job: mark CANCELLED immediately and release reserved capacity;
- claimed/running job: mark CANCEL_REQUESTED and notify worker;
- cooperative cancellation: worker checks at bounded checkpoints and stops;
- blocking native/provider call: use an execution boundary that can enforce a deadline/terminate a child process where safe;
- after cancellation acknowledgement: mark CANCELLED and discard output;
- if worker cannot be stopped: mark cancellation pending/DEAD_LETTER and prevent display; never claim cancellation succeeded.

Cancellation must be idempotent and owner-authorized. A cancellation request cannot revoke a different user's job. The job's final display gate must check cancellation and revocation even if output generation completed concurrently.

## 10. Safe shutdown and worker drain

Worker lifecycle:
1. STARTING — verify build/lock/assets and registry compatibility.
2. READY — accept claims within configured concurrency.
3. DRAINING — stop claiming new jobs.
4. FINISHING — allow active jobs to finish within deadline.
5. CANCELLING — request cooperative cancellation for remaining jobs.
6. RELEASED — release safe-to-retry leases or move ambiguous work to review.
7. STOPPED — process exits after state persistence.

Shutdown invariants:
- do not accept new jobs after DRAINING begins;
- never delete queued jobs because a worker is shutting down;
- persist progress/attempt state before process exit;
- release lease only if the worker has stopped using the resource;
- do not release lease while a stale process can still produce a side effect;
- in-flight jobs remain bound to their original contract/registry/runtime digests;
- no forced retry for non-idempotent operations;
- worker termination must be confirmed, not inferred from a timeout alone.

## 11. Current voice job path: source findings

The inspected `api/index.py` voice job path:
- authenticates the user and applies voice rate limiting;
- creates a Supabase row with `id`, `user_id`, `status=queued`;
- calls `background_tasks.add_task(_run_voice_job, job_id, text, language)`;
- _run_voice_job changes status to processing and then completed/failed;
- _get_voice_job filters by job_id, owner_id and expiry;
- _update_voice_job prevents worker code from changing user_id;
- _prune_voice_jobs deletes expired rows.

Missing from the inspected path:
- durable payload reference for restart recovery;
- atomic worker claim;
- worker identity/lease/heartbeat/fencing;
- attempt count/backoff/idempotency;
- cancellation request and acknowledgement;
- queue capacity/global concurrency admission;
- drain/shutdown protocol;
- job-specific contract/runtime/dependency receipt;
- explicit maximum result byte policy in the job record.

The voice engine has timeouts and temporary-file/cache logic, but thread timeouts do not by themselves prove the underlying synthesis thread/provider call has stopped. A timed-out thread may continue consuming resources unless its underlying operation supports cancellation.

This is a source-level audit of the inspected path, not a claim about all external Supabase schema policies or uninspected runtime infrastructure.

## 12. Output and retention

- Large audio/result payloads should use protected object storage or bounded database fields, not unbounded base64 in a job row.
- Job metadata and output payload have separate retention periods.
- Owner-only result retrieval must be enforced at the database/API boundary.
- Expired result access returns a stable EXPIRED status; it must not expose stale cached content.
- Cancellation/revocation invalidates display eligibility even if the object remains stored for incident review.
- Raw prompt/audio text is not copied into telemetry; use a protected payload reference and minimal metadata.
- Deletion must cover payload object, cached artifacts and derived output where policy requires.

## 13. Failure and recovery matrix

| Failure | Required behavior |
|---|---|
| API dies after job row creation | worker discovers durable QUEUED job only if payload_ref exists |
| worker dies after claim before start | lease expires; safe re-claim with new token |
| worker dies during idempotent task | retry only after fencing old attempt and verifying no side effect |
| worker dies during non-idempotent task | DEAD_LETTER/manual review; no blind retry |
| heartbeat stops but process may still run | quarantine attempt; do not reassign until fencing/process isolation prevents stale side effect |
| database unavailable | reject new jobs; do not claim queue acceptance |
| worker build/lock mismatch | refuse claim and mark worker STALE |
| payload digest mismatch | fail closed; security/integrity incident |
| cancellation during provider call | request cancellation; withhold result unless worker confirms safe termination |
| result write fails after computation | retry idempotent result commit with same attempt token; do not recompute blindly |
| registry changes mid-job | job remains pinned; reject if policy forbids old snapshot execution |
| output exceeds budget | withhold or explicit partial result per contract; never silently truncate |

## 14. Acceptance gates

- [ ] Every queued job has a durable payload reference and digest.
- [ ] Atomic claim prevents two active workers from owning one attempt.
- [ ] Lease token/fencing prevents stale workers overwriting new attempts.
- [ ] Heartbeat expiry and worker-loss recovery are bounded.
- [ ] Admission reserves per-user/global/class capacity atomically.
- [ ] Retry policy is idempotency-aware and bounded.
- [ ] Cancellation is owner-authorized, acknowledged and reflected in display eligibility.
- [ ] Worker drain stops new claims and safely handles in-flight jobs.
- [ ] Every attempt binds contract/registry/runtime/dependency/resource digests.
- [ ] Worker shutdown does not lose or duplicate durable jobs.
- [ ] Current voice BackgroundTasks path is not described as a durable distributed queue.
- [ ] No queue, worker, schema, code, test or deployment implementation is created.

## 15. Findings

| ID | Severity | Finding |
|---|---|---|
| JOB411-01 | HIGH | current voice BackgroundTasks executes in the API process and has no durable claim/lease protocol |
| JOB411-02 | HIGH | current voice flow passes text in process memory; inspected job row cannot resume after process loss |
| JOB411-03 | HIGH | no heartbeat, fencing token, attempt counter, cancellation endpoint or safe drain in inspected path |
| JOB411-04 | HIGH | no proven atomic queue admission/claim semantics in inspected REST flow |
| JOB411-05 | HIGH | thread timeout does not prove underlying provider/native work stopped |
| JOB411-06 | MEDIUM | Postgres-backed queue is the lowest-infrastructure candidate; measure contention before adding Redis/broker |

## 16. Status and next batch

D-01 remains PENDING. The worker/job lifecycle, durable claim/lease, fencing, heartbeat, admission, retries, cancellation and shutdown protocol are specified. The current voice job flow is documented as same-process BackgroundTasks with persisted status, not as a durable worker queue.

No queue, worker, schema, source, test, dependency, API, database, migration, PR, merge, activation or deployment changed.

**Next Batch 412 — D-01 Job Payload Privacy, Retention, Idempotency and Result-Storage Threat Model.**

- Define payload/result data classes, encryption/access controls and deletion.
- Specify idempotency key scope, deduplication windows and safe retry semantics.
- Assess voice/audio/document/model job storage and output amplification.
- Define privacy-safe observability and retention for jobs/attempts.
- Documentation-only; no database or storage changes.
