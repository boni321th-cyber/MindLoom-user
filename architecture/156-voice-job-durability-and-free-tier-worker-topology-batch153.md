# 156 — Voice Job Durability, Queue Topology & Free-Tier Worker Feasibility (Batch 153)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 153 — durable voice-job execution topology and free-tier feasibility  
**Document ID:** MINDLOOM-VOICE-JOB-TOPOLOGY-156  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source, connected-platform and official-documentation audit; no infrastructure or runtime change  
**Parents:** 07 Capability Runtime Architecture; 12 Subsystem Runtime Audit; 37 Lesson Persistence Failure & Idempotency; 147–153; 154–155  
**Repository:** boni321th-cyber/MindLoom-user  
**Application baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No SQL, Render resource, Supabase project, Edge Function, cron job, code, dependency, merge or deployment changed.

> This document answers a narrow question: what is the safest recoverable voice-job topology that does not silently introduce a paid always-on worker? It does not assume the live Supabase project is available or that any free-tier platform provides production SLA.

---

## 0. Executive decision

**Do not adopt Supabase Queues + Cron + Edge Functions as the default production worker today. Do not add a Render Background Worker under the $0 constraint.**

The current repository already has a private, owner-filtered voice job table. The lowest-infrastructure next design to prototype is:

**Postgres job row + atomic lease claim + bounded in-process execution triggered by create/poll requests + lease-expiry recovery on the next poll.**

This is not an always-on worker and must not be marketed as one. It is a request-triggered, resumable best-effort execution model:
- the database row is the durable job state;
- the first create request may start an in-process attempt;
- each subsequent owner-authenticated status poll may attempt to claim a queued or expired-lease job;
- only one attempt can own a valid lease;
- the worker can complete only while holding the current fencing token;
- if the API process exits, the lease expires and a later poll can safely reclaim;
- if the learner stops polling, the system does not promise autonomous completion.

This avoids a new queue service, Redis, Celery, paid Render worker, pgmq extension or Edge Function TTS port. It is the best first prototype under the present constraints, not yet a production approval.

**PGMQ remains a future candidate** if the system later needs independent consumers, multiple worker types, queue-level archival or higher job throughput. It must use logged queues, read/visibility-timeout semantics, post-success acknowledgement and idempotent side effects. Do not use pop() for voice work that must not be lost.

**Supabase Cron + pg_net + Edge Function is an experimental alternative, not a current recommendation:** Cron is Beta, pg_net is Beta, Queues is Public Alpha, Edge Functions on Free have 150-second wall-clock, 2-second CPU and 256 MB memory limits, and Free projects can pause after a week of low database activity. This combination has too many operational constraints to be treated as a guaranteed worker.

---

## 1. Current repository and connected Render evidence

### 1.1 Repository deployment blueprint

The inspected render.yaml describes one web service:
- name: mindloom-api;
- type: web;
- plan: free;
- Python 3.12;
- Uvicorn API start command;
- no background_worker resource;
- no Render Postgres or Key Value resource in the blueprint.

The repository's voice job migration creates public.voice_generation_jobs with job status/result/error and expiry. A later migration adds owner user_id. The API inserts a queued row and schedules _run_voice_job through FastAPI BackgroundTasks.

### 1.2 Read-only connected Render workspace inventory

The connected Render workspace was inspected read-only:
- 3 services were listed;
- all 3 were web services;
- none was linked to the MindLoom-user repository;
- no background_worker service was listed;
- no Render Postgres instance was listed;
- no Render Key Value instance was listed.

This is evidence about the connected workspace only. It does **not** prove that no MindLoom service exists in another Render account/workspace or an unconnected account. The actual MindLoom production service identity remains unverified.

### 1.3 Current account evidence classification

| Evidence | Status |
|---|---|
| Repository blueprint has one free API web service | CONFIRMED in render.yaml |
| Blueprint declares a separate worker | NOT PRESENT |
| Connected workspace lists a MindLoom-linked service | NOT FOUND |
| Connected workspace lists a background worker | NOT FOUND |
| Connected workspace lists Render Postgres/Key Value | NOT FOUND |
| Actual MindLoom live Render service | UNKNOWN |
| Actual live service plan/environment variables | UNKNOWN |
| Live Supabase project identity and Postgres version | UNKNOWN |

Do not deploy or change a Render service based only on this inventory.

---

## 2. Free-tier platform constraints

### 2.1 Render Free

Current Render documentation states:
- Free instances support web services, Postgres and Key Value, but other service types do not support Free instances.
- Free web services spin down after 15 minutes without inbound traffic.
- A spun-down service takes about one minute to start after the next request.
- Free service filesystems are ephemeral; changes are lost on restart/redeploy/spin-down.
- Persistent disks are available for paid web/private/background services and are not a way to turn a Free worker into durable compute.

The Render pricing page lists Background Workers among service types, but the Free-instance documentation explicitly says other service types beyond web services/datastores do not support Free. Therefore, do not assume a $0 Background Worker is available.

### 2.2 Supabase Free

Current official Supabase material states:
- Free project database quota is 500 MB on shared CPU / 500 MB RAM.
- Free projects can pause after a week of insufficient database activity.
- Free plan does not include automatic backups or point-in-time recovery.
- The project remains the durable store only while the managed database is available; pause/restore behavior can interrupt job processing and status reads.

A small Postgres queue can be cheap in infrastructure count, but it does not create compute capacity or an uptime guarantee.

### 2.3 Supabase Queues / PGMQ

Current platform evidence:
- Supabase Queues is marked Public Alpha.
- PGMQ is a Postgres extension.
- Supabase quickstart states pgmq is available on supported Postgres versions 15.6.1.143 or later.
- Basic queues use logged tables; unlogged queues trade durability for performance and can lose messages after a crash.
- PGMQ read() hides a message for a visibility timeout; if not deleted/archived before timeout, it becomes visible again.
- pop() reads and deletes immediately; the PGMQ docs describe at-most-once semantics if the consumer does not guarantee processing.
- set_vt() can extend a message's visibility timeout.

**Correct semantic interpretation:** the visibility window prevents concurrent redelivery while valid; it does not make an external TTS provider call exactly-once. If synthesis succeeds but the worker crashes before acknowledgement, the message may reappear and synthesis may run again. Idempotency and fencing remain necessary.

For a long TTS job, use read + visibility lease + heartbeat/set_vt + delete/archive only after the result is safely committed. Never use pop() for a job that must survive worker failure.

### 2.4 Supabase Cron + pg_net + Edge Functions

Current official documentation adds a possible serverless worker trigger:
- Supabase Cron is marked Beta and can invoke SQL or HTTP/Edge Function endpoints.
- Supabase pg_net is marked Beta; its request queue and response tables are unlogged, and the docs warn that pending requests can be lost on crash/unclean shutdown.
- Cron can schedule Edge Function invocations at up to sub-minute intervals, depending on the supported schedule.
- Edge Functions on Free have 256 MB maximum memory, 150 seconds maximum wall-clock duration and 2 seconds maximum CPU time.
- EdgeRuntime.waitUntil() supports background tasks, but those tasks remain bounded by the same worker wall-clock, CPU and memory limits.

This can provide periodic invocation without an always-on Render worker, but it is not a durable TTS compute plane:
- the pg_net HTTP dispatch is not itself durable;
- the Edge Function is bounded to 150 seconds and 2 CPU seconds;
- local Piper/ONNX synthesis is a poor fit for 2 CPU seconds and 256 MB;
- an Edge Function port of the remote Edge-TTS/WebSocket path would be new implementation and must be validated;
- cron/queue/edge availability and live project plan must be confirmed;
- a Free Supabase project can pause for inactivity.

**Conclusion:** research prototype only. Do not add these extensions or scheduled secrets to the live project without explicit approval and a local security review.

---

## 3. Topology comparison

| Topology | Survives API restart? | Requires always-on compute? | New infrastructure/dependency | $0 fit | Decision |
|---|---|---|---|---|---|
| Current BackgroundTasks + status row | No reliable recovery | Uses current API process | None | Yes, but best-effort only | Do not call durable |
| Inline synchronous TTS | Request survives only while request process is alive | No separate worker | None | Best cost simplicity; latency risk | Safe fallback for bounded short jobs |
| Existing job row + DB lease + poll-triggered attempt | Job state survives; attempt can be reclaimed on later poll | No independent always-on worker | Additive job metadata/RPC | Strongest first prototype under constraints | **Preferred prototype** |
| PGMQ logged queue + separate worker | Queue survives API restart | Yes, a consumer must run | pgmq Public Alpha; worker compute | Queue may be $0; reliable compute not guaranteed | Future option |
| PGMQ + Cron + Edge Function | Queue persists; dispatch/worker still bounded | Periodic invocation, not always-on | Queue Public Alpha, Cron Beta, pg_net Beta, Edge Function | May fit small remote-I/O jobs | Experimental only |
| Render Background Worker | Yes, if worker and queue are durable | Yes | Separate Render worker | Not available as Free service | Not acceptable for current $0 requirement |
| Render Key Value / Redis + API | Queue can survive depending on service plan/semantics | Consumer still required | New datastore and client | No evidence this is free/reliable in current workspace | Do not add |

The choice is not “queue versus no queue.” The required distinction is durable **job state**, recoverable **ownership of an attempt**, and actual **compute availability**. A queue solves only the first two when a consumer exists.

---

## 4. Preferred prototype: the existing job row as a lease-backed queue

### 4.1 Why the current table is enough for the first slice

The existing voice_generation_jobs row already represents one logical job and has:
- stable UUID;
- owner;
- queued/processing/completed/failed status;
- result/error;
- created/expiry timestamps.

For a low-volume, single-purpose voice queue, this row can be both job record and queue item. Introducing PGMQ now would duplicate state and add extension, ACL and operational complexity before any worker consumer exists.

### 4.2 Proposed additive fields

Do not implement before migration/security review. Candidate fields:

- attempt_count integer not null default 0;
- lease_token uuid nullable;
- lease_expires_at timestamptz nullable;
- heartbeat_at timestamptz nullable;
- started_at timestamptz nullable;
- completed_at timestamptz nullable;
- next_attempt_at timestamptz nullable;
- last_error_code text nullable;
- input_digest text not null;
- provider_name text nullable;
- provider_model_revision text nullable;
- result_digest text nullable;
- idempotency_key text nullable.

Avoid storing raw provider stack traces, secrets or unnecessary learner text in diagnostic metadata. The input text is already needed for synthesis; decide whether to persist it, encrypt it, or store a bounded reference according to the existing privacy/retention contract. Do not duplicate the full text into queue payloads.

### 4.3 Proposed state machine

- queued
- leased / processing
- retry_wait
- completed
- failed_permanent
- cancelled
- expired

The existing status check constraint would need an additive migration if these states are selected. Keep status monotonic except an explicit retry transition. A job must not jump from completed back to queued.

### 4.4 Atomic claim

The claim must be one database transaction/RPC:
- validate authenticated server-side worker authority;
- lock the target job row;
- allow claim only if queued and due, or processing with an expired lease;
- increment attempt_count;
- create a fresh unpredictable lease_token;
- set lease_expires_at and heartbeat_at;
- transition to processing;
- return the exact claimed attempt.

For a worker draining arbitrary queued jobs, use a bounded SELECT ... FOR UPDATE SKIP LOCKED strategy. For a poll-triggered single-job claim, a conditional UPDATE ... RETURNING under row lock may be simpler. The implementation must be tested under concurrent claims, not inferred from a Python lock.

### 4.5 Fencing and completion

Every worker write must include:
- job ID;
- current lease token;
- expected attempt count;
- expected status.

Completion must update only where the lease token and attempt still match. If zero rows are updated, the worker is stale and must discard its result. A stale worker must never overwrite a newer retry's output.

Heartbeat extends the lease only while the token is current. Lease duration must exceed the expected heartbeat interval and be tested against the longest supported provider call. A lease is not a hard kill: the old worker may still consume resources after expiry, so provider timeout/process containment is separately required.

### 4.6 Request-triggered recovery

Proposed behavior:
1. POST creates the queued row and may attempt an immediate claim.
2. If claim succeeds, a bounded in-process task starts the attempt.
3. Owner GET status checks the job; if queued or lease-expired, it may attempt a new atomic claim and schedule a retry.
4. If another process owns a valid lease, return processing and do not duplicate work.
5. If the process exits, the next poll after lease expiry can reclaim.
6. If the learner stops polling, the system makes no promise of completion; the job expires/cancels according to retention policy.

This is **poll-triggered recoverable execution**, not a continuously running durable worker. Product copy must not promise autonomous completion after the learner leaves.

### 4.7 Why not just BackgroundTasks again?

BackgroundTasks can remain a local execution mechanism, but it must not own the job's truth. The database lease is the authority. The background task is merely one attempt to process a leased row. Recovery is possible because a later request can reclaim an expired lease.

This still depends on a live API process to execute work. Render Free spin-down and cold starts mean processing is not guaranteed when no user is active.

---

## 5. Voice engine constraints that affect worker selection

### 5.1 Piper path

The current short Bengali Piper branch calls _generate_piper_with_alignment() directly. That path:
- may download model and config at runtime;
- opens each URL with a 60-second timeout;
- checks file size but not a pinned digest;
- loads Piper model into the process;
- performs synchronous synthesis;
- does not use the daemon-thread join timeout used by the Edge-TTS aligned path.

Therefore the current Piper path has no equivalent hard execution deadline in the inspected branch. Moving it into Supabase Edge Functions is not viable without a separate proof of WASM/ONNX compatibility, memory and CPU usage.

### 5.2 Edge-TTS path

The Edge-TTS path runs a daemon thread and waits using thread.join(timeout). If the timeout expires, the method returns but the thread may continue until its provider operation exits. This is not hard cancellation.

A lease timeout must not be confused with provider cancellation. If a lease expires while a TTS thread is still active, a second attempt can begin and duplicate provider work unless the execution layer has a real cancellation/termination boundary or an explicit no-retry-until-provider-timeout policy.

### 5.3 Required worker isolation

Before choosing a worker:
- measure cold/warm memory and CPU for Piper model load and inference;
- measure Edge-TTS network latency and timeout distribution;
- cap concurrent synthesis attempts;
- test process restart during model download and synthesis;
- test stale worker completion after lease re-claim;
- verify cache/model assets on the actual host;
- ensure generated audio is committed to durable storage before marking completed.

The current Render Free plan has limited memory/CPU and ephemeral local storage. Do not infer that Piper fits without benchmark evidence.

---

## 6. Queue/worker security boundary

If PGMQ is later adopted:
- keep queue operations in a non-exposed internal schema unless there is a reviewed reason otherwise;
- do not expose pgmq_public send/read/pop/delete functions to anon/authenticated clients;
- revoke PUBLIC/anon/authenticated EXECUTE from privileged worker functions;
- grant only the service/worker principal that needs the operation;
- keep service_role keys server-side only;
- ensure queue payloads contain job ID and digests, not user-supplied URLs, arbitrary paths or credentials;
- verify owner and current job state before processing;
- treat queue message contents as untrusted data;
- enforce per-user and global concurrency limits outside the queue's delivery guarantee.

Supabase documentation explicitly separates object grants from RLS; RLS does not apply to functions. Function EXECUTE ACL and SECURITY DEFINER review are mandatory. The queue API can expose helper functions through pgmq_public, so that surface must be deliberately controlled.

If Cron + pg_net is used:
- store service credentials in Vault, not hardcoded SQL or repo files;
- understand that decrypted credentials may be present in pg_net's unlogged request queue while awaiting dispatch;
- restrict who can read queue/extension internals;
- protect the Edge Function with a server-only secret/JWT policy;
- never use a publishable key as proof that the caller is a trusted worker.

---

## 7. Prototype acceptance matrix

| ID | Scenario | Pass condition |
|---|---|---|
| QD-01 | Two API instances claim one queued job simultaneously | Exactly one current lease token is issued |
| QD-02 | API process dies after claim | Lease expires and later poll can reclaim |
| QD-03 | Old worker returns after re-claim | Stale token cannot update job/result |
| QD-04 | Worker crashes after provider success before DB completion | Retry is idempotent or duplicate cost is detected/controlled |
| QD-05 | Learner closes tab | No false promise of completion; job follows documented retention/cancel policy |
| QD-06 | Learner resumes polling after API restart | Job is reclaimed or a truthful terminal state is returned |
| QD-07 | Two tabs poll same job | One worker attempt only |
| QD-08 | Lease expires while old process is still active | New attempt is blocked or old attempt is hard-stopped before duplicate synthesis |
| QD-09 | User A guesses User B job ID | Uniform 404; no status/audio leakage |
| QD-10 | Service role/anon/authenticated invoke worker RPC | Only intended server role can claim/complete |
| QD-11 | Queue message is delivered twice | One logical result; duplicate side effects controlled |
| QD-12 | PGMQ worker crashes before acknowledgement | Message reappears after visibility timeout and job remains idempotent |
| QD-13 | pg_net dispatch queue loses request | Cron/dispatcher retries; no job is silently marked completed |
| QD-14 | Supabase project pauses | UI and retry policy degrade honestly; no false worker uptime promise |
| QD-15 | Render Free service spins down/restarts | Lease recovery works on next request; local cache is not required |
| QD-16 | Piper model load exceeds timeout/memory | Process is bounded and job transitions to a stable failure/retry state |

No acceptance test has been implemented or run in this batch.

---

## 8. Final recommendation

**Prototype the existing voice job table as a lease-backed, poll-triggered work queue first.**

Reasons:
- no extra queue infrastructure;
- no PGMQ Public Alpha dependency;
- no Cron/pg_net Beta chain;
- no paid Render worker;
- no assumption of a permanently running process;
- uses the existing owner-filtered job table;
- can recover a queued/expired job when the learner continues polling;
- lets the product honestly fall back to text-only if the worker is unavailable.

But this is only acceptable if:
- the API process can execute bounded TTS attempts within the learner's active session;
- lease/fencing and process/resource limits are implemented and tested;
- the UI clearly labels best-effort processing;
- the user does not expect jobs to continue after closing the browser;
- measured cold/warm voice resource usage fits the actual free instance.

If the product requirement becomes “voice must complete after the learner closes the page, at any time, with reliable latency,” then the $0 topology may not satisfy it. That requires an always-available compute consumer or a provider that offers durable asynchronous synthesis. Do not promise that requirement using a queue table alone.

---

## 9. External references

1. Render Free service limitations, supported service types, spin-down and ephemeral filesystem: https://render.com/docs/free
2. Render persistent disk limitations and paid service types: https://render.com/docs/disks
3. Supabase Queues / PGMQ visibility timeout and pop/read semantics: https://supabase.com/docs/guides/queues/pgmq
4. Supabase Queues feature stage: https://supabase.com/features/queues
5. Supabase Queues quickstart, Postgres version and logged/unlogged queues: https://supabase.com/docs/guides/queues/quickstart
6. Supabase Cron: https://supabase.com/docs/guides/cron
7. Supabase pg_net beta status, unlogged dispatch queue and limitations: https://supabase.com/docs/guides/database/extensions/pg_net
8. Supabase Edge Function limits: https://supabase.com/docs/guides/functions/limits
9. Supabase Edge Function background tasks: https://supabase.com/docs/guides/functions/background-tasks
10. Supabase Free project pausing: https://supabase.com/docs/guides/platform/free-project-pausing
11. Supabase Data API security, grants, RLS and function EXECUTE: https://supabase.com/docs/guides/api/securing-your-api

Re-check all platform stages, plan limits and supported Postgres versions against the live project before implementation. Documentation is not proof that a particular account has the feature enabled.

---

## 10. Evidence status

| Area | Status |
|---|---|
| Existing voice job table and owner filter | CONFIRMED in repository |
| Existing API uses BackgroundTasks | CONFIRMED in repository |
| Render blueprint lacks worker | CONFIRMED in repository |
| Connected Render workspace has no MindLoom-linked service | CONFIRMED for inspected workspace only |
| Render Free web service spins down and has ephemeral filesystem | CONFIRMED by official docs |
| Render Background Worker available on Free | NOT SUPPORTED by current Free service type documentation |
| Supabase Queues stage | PUBLIC ALPHA |
| PGMQ logged/unlogged behavior | CONFIRMED by official docs |
| Cron stage | BETA |
| pg_net stage/dispatch durability | BETA; unlogged request queue |
| Edge Function Free limits | CONFIRMED by official docs |
| Supabase Free project inactivity pause | CONFIRMED by official docs |
| Live Supabase Postgres version/plan/extension state | UNKNOWN |
| Actual MindLoom Render service in another workspace | UNKNOWN |
| Lease-backed poll-triggered design | PROPOSED; not implemented |
| Queue/worker fault-injection tests | NOT RUN |
| Infrastructure or application changes | NONE |

**Final status: IN_RESEARCH / DRAFT.** This is a design decision proposal for the next bounded prototype, not a production readiness claim.
