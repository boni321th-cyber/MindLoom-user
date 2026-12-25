# 104 — Durable Voice Job Queue & Free-Tier Execution Architecture

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 101  
**Document ID:** MINDLOOM-VOICE-QUEUE-104  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — architecture research only; no queue, worker or migration implemented  
**Parent documents:** 15, 35, 36, 37, 38, 102  
**Repository:** boni321th-cyber/MindLoom-user  
**Current main source:** 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** voice job durability, queue delivery, worker execution, visibility leases, retries, idempotency, poll quotas, owner isolation, and $0/free-tier constraints.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

The current main branch has improved voice job ownership, but the job lifecycle is still not durable:
- API inserts a voice_generation_jobs row;
- FastAPI BackgroundTasks schedules _run_voice_job in the web process;
- the worker runs in the same process lifecycle and service resource envelope;
- a process restart can interrupt execution;
- there is no durable claim/lease/recovery queue;
- timeout does not prove a running thread/native operation has terminated;
- audio is accumulated in memory and base64-encoded before the final 10 MiB check.

Current voice job ownership is source-level improved, but durability, resource isolation and delivery guarantees remain open.

**Research conclusion:** Supabase Queues (pgmq) is a credible durable queue-storage candidate under the existing Supabase/Postgres architecture. It does not supply compute or run a worker by itself. Render Background Workers are a separate service type and are not available on the free compute tier according to current Render documentation. A strict $0 prototype could use one low-concurrency consumer process within the existing web service, but that still shares the web service's memory/CPU and is not equivalent to an isolated production worker.

Do not describe PGMQ's "exactly once delivery within a visibility window" as exactly-once TTS side effects. A worker can call a provider, crash before acknowledging the queue message, and cause a retry. External synthesis must be idempotent or duplicate output must be safely discarded.

---

## 1. Current main voice lifecycle

### 1.1 Current source behavior

Current main:
- POST /api/lesson/voice/jobs authenticates the user.
- It inserts a voice_generation_jobs row with user_id derived from the verified principal.
- It schedules work with FastAPI BackgroundTasks.
- The background function performs TTS and updates the job row.
- GET /api/lesson/voice/jobs/{job_id} requires auth and filters by job_id + user_id.
- Expired/legacy ownerless jobs are hidden as 404.
- A migration adds nullable user_id referencing auth.users(id), plus an owner/expiry index.

Positive:
- job UUID is no longer sufficient by itself to retrieve a new user's job;
- owner is not accepted from the request body;
- cross-user retrieval returns not-found;
- guest lessons remain available without audio.

Unresolved:
- BackgroundTasks is not a durable queue;
- no worker lease/heartbeat/recovery exists;
- no retry/idempotency key is established;
- no hard process cancellation exists;
- no pre-synthesis output budget exists;
- result is stored as base64 JSON rather than a bounded artifact reference;
- GET polling consumes the same voice rate-limit bucket as synthesis creation.

### 1.2 Rate-limit coupling

Current helper voice_limits(True) returns:
- default 30 requests per 60 seconds;
- default 300 requests per 24 hours.

The same authenticated helper is called by:
- synchronous voice generation;
- asynchronous voice-job creation;
- voice-job polling.

Therefore polling can consume the synthesis quota. A client that polls frequently can exhaust the daily voice-generation allowance without generating any additional audio.

Required separation:
- voice_generate bucket: provider-cost/concurrency quota;
- voice_poll bucket: cheap read/poll throttle;
- voice_job_create bucket: optional creation-specific idempotency/abuse control.

Do not pick final poll numbers without observing client polling interval and API capacity. Use server-directed retry_after/backoff and avoid one-second aggressive polling.

---

## 2. Durable queue research

### 2.1 Supabase Queues / pgmq

Supabase documents Queues as a Postgres-native durable message queue built on pgmq:
- messages persist in Postgres;
- queues are pull-based;
- messages remain until acknowledged/deleted or archived;
- messages are hidden for a configurable visibility timeout after read;
- if not acknowledged before the visibility timeout, they become visible again;
- logged Basic Queues are durable with the database;
- Unlogged Queues trade durability for performance and are not appropriate for paid TTS work.

References:
- https://supabase.com/docs/guides/queues
- https://supabase.com/docs/guides/queues/pgmq
- https://supabase.com/docs/guides/queues/quickstart
- https://supabase.com/kb/faqs/database/postgres-as-message-queue

The docs describe exactly-once delivery within the visibility window. This is not an exactly-once external side-effect guarantee. If a worker completes provider synthesis and crashes before queue acknowledgement, the message can reappear and synthesis may be repeated.

### 2.2 Queue security

Supabase says queues are not exposed through the Data API by default. Exposing the pgmq_public wrappers requires explicit configuration and RLS policy on queue tables.

Recommendation:
- keep queue producer/consumer server-side only;
- never expose pgmq schema or service-role credentials to the browser;
- do not let learners read or acknowledge queue messages;
- poll only the owner-scoped voice_generation_jobs status endpoint;
- queue payload should contain opaque job_id and schema/version metadata, not audio bytes, access tokens or full lesson content.

### 2.3 Queue transaction

Preferred enqueue sequence:
1. create owner-scoped voice_generation_jobs row;
2. enqueue a pgmq message referencing that row;
3. commit both in one database transaction/RPC;
4. return job_id and QUEUED state.

If the row insert succeeds but enqueue fails, the job must not remain indefinitely pending without a queue message. A single transactional RPC or outbox pattern is required to prevent split-brain state.

The original voice_generation_jobs CREATE TABLE migration is not present in the inspected repository migration history; the exact live schema, constraints, RLS and extension status must be introspected before designing the migration.

---

## 3. Worker delivery state machine

Proposed states:

- QUEUED
- CLAIMED
- SYNTHESIZING
- AUDIO_STORED
- SUCCEEDED
- RETRY_WAIT
- FAILED_FINAL
- CANCEL_REQUESTED
- CANCELLED
- EXPIRED

Transitions:
- enqueue → QUEUED;
- read message → CLAIMED with lease/visibility timeout;
- worker starts provider → SYNTHESIZING;
- output artifact stored and verified → AUDIO_STORED;
- job row committed and message acknowledged → SUCCEEDED;
- transient failure → RETRY_WAIT then QUEUED;
- max attempts/permanent failure → FAILED_FINAL and archive message;
- owner cancellation → CANCEL_REQUESTED; worker stops and confirms child process exit → CANCELLED;
- retention deadline → EXPIRED, with artifact deletion policy.

The queue message and job row must not be treated as two independent sources of truth. The job row is the learner-facing status; pgmq is the durable work-delivery mechanism.

---

## 4. Lease and visibility-timeout rules

A queue consumer reads a message with visibility timeout. If synthesis may outlast the timeout:
- either set a conservative visibility timeout above the bounded job wall time;
- or periodically extend/renew visibility while the worker is demonstrably alive.

A worker must not keep extending a lease after its child process has died or stalled.

Required fields in job/evidence record:
- job_id;
- owner_id;
- idempotency_key;
- request_fingerprint;
- attempt_count;
- worker_id;
- claimed_at;
- lease_expires_at;
- heartbeat_at;
- provider_request_id if available;
- started_at/completed_at;
- terminal_error_code;
- audio_artifact_id;
- result_digest.

Do not store bearer tokens or raw provider secrets in queue messages.

---

## 5. Idempotency and duplicate provider calls

Queue redelivery is expected after crash/visibility expiry. The worker must be idempotent.

Rules:
1. Each user synthesis request has one idempotency key and stable request fingerprint.
2. Worker checks job status before provider invocation.
3. If a valid artifact already exists and its digest matches, acknowledge the message without re-synthesizing.
4. If provider supports idempotency/request IDs, use them.
5. If provider does not support idempotency, duplicate synthesis may be unavoidable after an ambiguous network failure; store attempt/provenance and discard duplicate artifacts safely.
6. Only one active lease may own a job at a time.
7. Job completion and queue acknowledgement should be coordinated so the job cannot be SUCCEEDED while the queue message remains indefinitely live.

Do not claim exactly-once TTS billing unless the provider itself supports idempotency or reconciliation.

---

## 6. Execution topology options under $0 constraints

### Option A — Render Background Worker service

Pros:
- clean API/worker separation;
- independent process lifecycle;
- worker can use a smaller concurrency pool and different dependency image.

Cons:
- Render documentation currently lists no free plan for Background Worker services;
- the current documented smallest Background Worker plan is paid;
- violates strict $0 unless user approves compute spend.

Current Render references:
- https://render.com/docs/service-types
- https://render.com/docs/compute-plans
- https://render.com/pricing

### Option B — one bounded consumer process inside the existing Render web service

Pros:
- no additional Render service;
- can consume a durable Supabase queue;
- process restart does not lose queued messages;
- can limit active TTS jobs to one and avoid unbounded in-memory queue.

Cons:
- worker still shares the web service CPU/RAM;
- free web service may spin down when idle;
- no independent autoscaling or memory budget;
- API latency and TTS contend for the same resource;
- a worker crash restarts with the API service.

This is a possible $0 transitional topology, not equivalent to an isolated production worker. It requires strict admission, subprocess hard-kill, one bounded active job, and a queue that can recover after restart.

### Option C — Supabase Edge Function as consumer

Potentially useful for short bounded tasks, but must be checked against current Edge Function CPU/memory/wall-time limits and provider behavior. Do not assume a long TTS job fits. A timeout must not leave provider work or billed synthesis running without reconciliation.

### Recommendation

For the current free-tier goal:
- use a logged Supabase Queue for durability;
- start with one bounded consumer process in the existing web service only if target resource measurements prove it safe;
- keep native Piper work in a supervised child process;
- do not run multiple concurrent synthesis jobs in a 512 MiB free web service without measured headroom;
- keep the architecture ready to move the consumer to a paid/isolated worker later;
- if no safe CPU/RAM envelope exists, disable async TTS rather than pretending BackgroundTasks is durable.

---

## 7. Audio artifact storage

Do not put large base64 audio in the queue message.

Recommended flow:
1. worker streams provider chunks to a bounded temporary file/object upload;
2. enforce output byte/duration cap while streaming, not after synthesis;
3. verify codec/container, duration and digest;
4. upload to private object storage;
5. store only artifact ID, bytes, duration, codec, digest and expiry in job row;
6. return short-lived signed URL or authenticated streaming endpoint;
7. delete expired artifacts and terminal job metadata under a retention policy.

The current API's 10 MiB raw audio cap is applied after audio generation. Base64 expansion is approximately 4/3 before JSON/framework copies. This is not a pre-generation resource budget.

Storage provider and retention period require owner approval; do not assume Supabase Storage quota is available or sufficient without checking the connected project plan.

---

## 8. Retry and failure taxonomy

Retry only transient failures:
- provider 429 with retry-after;
- provider 5xx;
- network reset/timeout where provider side effect can be reconciled;
- temporary object-storage failure;
- worker crash/lease expiry.

Do not retry automatically:
- invalid voice/text input;
- unsupported language/voice;
- authorization failure;
- permanent provider rejection;
- output exceeds approved byte/duration limit;
- user cancellation;
- dependency unavailable when no fallback exists.

Use bounded attempts, exponential backoff with jitter, max job age, dead-letter/archive state and a manual replay path. Exact attempt counts and retry intervals require provider SLA and budget evidence.

---

## 9. Supabase Free plan constraints

Current Supabase pricing documentation lists:
- Free plan: 500 MB database, shared CPU / 500 MB RAM;
- 5 GB egress and 1 GB file storage;
- free projects pause after one week of inactivity;
- no automatic backups on the Free plan.

References:
- https://supabase.com/pricing
- https://supabase.com/kb/faqs/platform/database-only-cost

Consequences:
- pgmq shares the same database storage/compute budget as user data;
- queue payloads must remain tiny;
- completed/failed messages need retention/archival policy;
- voice artifacts should not be stored as base64 JSONB;
- a paused project delays queue consumption until the project resumes;
- free-tier queue durability is bounded by the platform's database lifecycle and lack of automatic backups.

Do not use Unlogged Queues for TTS jobs that users expect to complete reliably.

---

## 10. Polling API contract

GET polling should:
- be owner-scoped;
- return job state, progress phase, retry_after_ms, created/updated/expiry timestamps;
- never return queue internals, provider secrets or base64 audio;
- use a separate voice_poll rate-limit bucket;
- support ETag/If-None-Match or conditional polling if useful;
- use server-directed backoff;
- return 404 for another user's job without revealing its existence;
- avoid updating the job row on every poll unless necessary.

The poll bucket must not decrement the generation daily quota.

---

## 11. Required tests

### Queue behavior
- enqueue row + message transaction is atomic;
- worker crash before claim leaves message available;
- worker crash after claim causes visibility expiry and redelivery;
- lease extension stops when worker dies;
- message is acknowledged only after artifact and job state are durable;
- duplicate delivery does not create duplicate successful artifact;
- max attempts moves message to terminal archive/dead-letter;
- stale/expired jobs are cleaned safely.

### Ownership/security
- authenticated owner can read job;
- different user receives 404;
- guest cannot create or poll authenticated voice job;
- queue tables/functions are not exposed to browser;
- user cannot choose owner_id or provider credentials;
- expired signed artifact URL is denied.

### Resource/cancellation
- one active synthesis job per approved worker slot;
- output cap stops streaming during generation;
- hard child-process termination is confirmed;
- process restart recovers queued jobs;
- queue backlog is bounded and admission rejects/defers new jobs when capacity is exhausted.

### Rate limits
- synthesis creation consumes generation quota;
- polling consumes poll quota only;
- 100 polls do not decrement generation daily quota;
- server-directed backoff is respected;
- owner-scoped status lookup is not a write.

---

## 12. Open decisions

1. Is guest voice permanently disabled, or should there be a small capped guest allowance?
2. Is Supabase Queues enabled/available on the actual connected project and PostgreSQL version?
3. Is a one-process consumer inside the existing Render web service acceptable as a $0 transitional topology?
4. Which TTS provider supports request idempotency and cancellation?
5. Which private object storage provider and retention policy are approved?
6. What maximum audio duration/output bytes fit the measured 512 MiB/0.1 CPU target?
7. What job status retention is needed for learner history and support?
8. Can a free Render web service safely stay available within the workspace's free instance-hour allowance when it also consumes jobs?

No answer is inferred.

---

## 13. Readiness and next batch

| Area | Status |
|---|---|
| Voice job owner binding | Improved in current main; live migration not verified |
| Durable message queue | Not implemented |
| Supabase pgmq availability on actual project | Unknown |
| Worker consumer | FastAPI BackgroundTasks only |
| Hard cancellation | Not verified |
| Queue lease/retry/idempotency | Not implemented |
| Poll/generation quota separation | Not implemented |
| Audio output streaming/object storage | Not implemented |
| Free-tier resource profile | Not measured |
| Guest voice policy | Owner decision required |

**Next batch:** inspect the actual connected Supabase project's PostgreSQL version, extension availability, current voice_generation_jobs schema/RLS/grants, and storage quota before selecting pgmq. This requires read-only metadata evidence; do not create the extension or queue without explicit approval.

**Final status:** IN_RESEARCH / DRAFT. Durable queue storage can improve crash recovery, but it does not replace a worker. Under a strict $0 constraint, the only plausible transitional option is a tightly bounded consumer sharing the existing web service, and that remains conditional on resource benchmarks.
