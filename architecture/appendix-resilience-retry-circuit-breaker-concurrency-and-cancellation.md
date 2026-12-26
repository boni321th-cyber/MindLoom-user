# Failure Taxonomy, Retry, Circuit Breaker, Concurrency & Cancellation Architecture

**Document ID:** MINDLOOM-ARCH-APPX-RESILIENCE  
**Research appendix:** C — supporting resilience evidence  
**Status:** IN_RESEARCH / DRAFT — source audit and target design only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive finding

MindLoom already has useful resilience pieces:
- provider errors are classified into daily quota, minute token limit, rate limit, request rejected and provider error;
- Retry-After is extracted and redacted diagnostic fields are bounded;
- output token budgets are configured per Groq model;
- lesson generation tries multiple configured models and allows one correction retry for malformed/truncated lesson output;
- Supabase-backed fixed-window rate limiting is shared across serverless instances and fails closed by default;
- voice generation has bounded text input, an internal thread join timeout, a DB job record and owner-checked polling.

But the overall system still lacks a coherent resilience policy:
- parsed provider Retry-After is logged but not waited on;
- rate-limit/minute-token-limit errors do not block the current model for the rest of the request, so the next model may hit the same shared quota immediately;
- no provider circuit breaker or global model concurrency budget exists;
- no capability-class concurrency admission exists;
- the voice worker is FastAPI BackgroundTasks in the API process, not a durable worker;
- a timed-out voice worker thread is not terminated, only abandoned and marked for cleanup when it eventually exits;
- voice cache key locks are retained in an unbounded dictionary;
- Gemini TTS has no explicit call timeout in the inspected code path;
- DB rate-limit rows have no cleanup in the latest private-table migration;
- fixed-window request counts do not constrain simultaneous in-flight requests.

## 2. Current failure taxonomy

### 2.1 Provider
- daily_quota_exhausted;
- minute_token_limit;
- rate_limit_unknown_scope;
- request_rejected (400/401/403/404/422);
- provider_timeout/network_error;
- provider_5xx;
- invalid_json;
- output_truncated;
- invalid_lesson_contract;
- reference_grounding_rejected.

Current code explicitly recognizes the first five categories, but timeouts/5xx generally fall into generic provider_error. Schema/lesson failures are handled separately.

### 2.2 Capability
- unknown_capability;
- missing_required_field;
- schema_invalid;
- dependency_unavailable;
- resource_admission_denied;
- handler_exception;
- handler_timeout;
- output_schema_invalid;
- oracle_unavailable;
- oracle_mismatch;
- cancelled;
- stale_plan.

Several are currently returned as general error/status strings; the target should normalize them.

### 2.3 Persistence and rate-limit store
- auth_invalid;
- rate_limit_store_unavailable;
- rate_limit_rpc_malformed;
- write_conflict;
- transaction_failed;
- stale_job;
- owner_mismatch;
- idempotency_conflict.

The current rate-limit path fails closed by default. Explicit fail_open/off modes exist and must remain visibly configured.

### 2.4 Voice
- voice_dependency_missing;
- voice_provider_unreachable;
- voice_generation_timeout;
- voice_empty_audio;
- voice_alignment_unavailable;
- voice_audio_size_out_of_range;
- voice_job_stuck;
- voice_job_owner_mismatch;
- voice_worker_lost;
- voice_cache_write_failed.

The API maps several voice failures to stable public codes.

## 3. Current retry behavior — verified

### 3.1 Groq lesson generation
- For each configured model, malformed/truncated lesson output gets at most one correction retry.
- After correction failure, the engine moves to the next model.
- Provider exceptions are classified and recorded with bounded metadata.
- Daily-quota models are blocked for the remainder of the current generate_lesson call.
- Rate-limit and minute-token-limit models are not similarly blocked.
- Retry-After is attached to diagnostics, but no wait/backoff is performed.
- There is no cross-request provider/model cooldown or circuit breaker.
- A provider HTTP 400 may occur before the correction retry, then the code moves to the next model.
- A 215-prompt benchmark previously showed 447 rate-limit errors; repeated immediate model fallback can multiply attempts under a shared account quota.

### 3.2 Rate limiting
- Lesson defaults: authenticated 6/minute and 100/day; guest 3/minute and 20/day.
- Voice defaults: authenticated 30/minute and 300/day; guest settings exist, but frontend/API voice is authenticated-only.
- Assessment defaults: one request per 30-second cooldown and 20/day.
- Counters are stored in Supabase private.api_rate_limits using an atomic upsert keyed by bucket and window.
- The default mode is enforce/fail-closed; fail_open and off are explicit overrides.
- The latest private-table migration does not include a cleanup/expiry policy for inactive bucket rows.
- Request rate limits do not bound concurrent in-flight model/TTS jobs.

### 3.3 Voice timeout and job execution
- Voice request text is capped at 12,000 characters; audio is checked against 10 MiB after generation.
- VoiceEngine joins a worker thread for 45 seconds or a chunk-scaled timeout capped at 300 seconds.
- If the join times out, the thread continues running; the timeout flag only causes temporary-file cleanup after it eventually exits.
- This is a soft response timeout, not hard cancellation.
- Gemini TTS path is called synchronously and has no explicit timeout at the inspected method call.
- /api/lesson/voice/jobs inserts a queued DB row, then schedules _run_voice_job with FastAPI BackgroundTasks.
- The DB row stores owner/status/result/error and expires after 10 minutes, but the job payload is passed only to the in-process closure.
- A process restart can leave a row queued/processing without a worker to resume it.
- _key_locks stores one threading.Lock per unique content hash and has no pruning; high-cardinality text can grow the dictionary.
- The audio cache has no inspected size/entry eviction budget.

## 4. Target retry policy

Retries must be classified by whether the operation is safe and whether the error is transient.

| Failure | Retry rule | Fallback |
|---|---|---|
| 400/401/403/404/422 request rejected | No automatic retry | Fix request/auth/config; never cycle models for invalid request if error is provider-global |
| 429 with Retry-After | Wait no longer than request deadline; update shared model/provider cooldown | Do not immediately hit another model on same quota scope |
| Daily quota exhausted | No retry until quota reset/explicit operator reset | Return provider_busy/quota_exhausted; optional provider only after rights/budget check |
| Minute token limit | Respect Retry-After; reduce concurrency/token budget | One alternate model only if known independent quota pool |
| Unknown 429 | Conservative cooldown and one retry at most | Do not fan out to every model |
| Network timeout / 5xx | Exponential backoff with jitter; max 1–2 retries total across full request | Alternate model only if request idempotent and budget permits |
| Invalid JSON/schema output | One correction retry on same model | Then next model once, within total attempt/token budget |
| Semantic/evidence rejection | Do not retry unchanged prompt repeatedly | Replan with explicit evidence gap or abstain |
| Oracle mismatch | No provider retry | Mark unverified/disputed and block verified release |
| Capability resource denied | No retry until capacity changes | Return deferred/busy |
| Voice alignment unavailable | Do not resynthesize merely to chase timestamps | Return audio with coarse/none alignment only if product policy permits |
| Voice generation timeout | Stop/terminate worker; no retry until confirmed stopped | Stable failure code |
| DB transaction failure | Retry only idempotent transaction with key and bounded attempts | Never claim saved before commit |

One total retry budget must span router, lesson generation, correction, fallback and assessment. Per-layer retries must not multiply invisibly.

## 5. Circuit breaker design

Use one breaker per provider × model × operation class, not one global breaker for every service.

States:
- CLOSED: requests admitted under normal concurrency.
- OPEN: requests rejected immediately until cooldown.
- HALF_OPEN: one or very few probe requests admitted.
- DISABLED: manually disabled or daily quota exhausted.

Suggested policy defaults to measure/tune:
- open after 5 consecutive transient failures or 50% failure ratio over a bounded rolling sample;
- 30–60 second initial cooldown for network/5xx/429-minute;
- longer cooldown based on Retry-After;
- daily quota opens until the known quota reset window or operator reset;
- half-open permits one probe;
- success closes breaker; repeated failure reopens with capped backoff.

Do not count request-rejected 4xx or learner validation errors as provider availability failures. Record breaker reason, model, operation, window and last transition, not prompt text.

On the $0-first single Render instance, in-process breaker state may help but resets on restart. If Vercel/serverless multi-instance remains active, a shared atomic Supabase RPC/lease is required for global breaker semantics. Do not claim a local Python dictionary is global.

## 6. Concurrency and backpressure

Use independent concurrency budgets:
- provider text generation;
- capability B0;
- capability B1;
- B2 worker;
- B3 isolated parser;
- TTS provider;
- audio decode/encode;
- Supabase/PostgREST operations.

Requirements:
- bounded semaphore/token pool per class;
- queue length cap and maximum queue wait;
- immediate 429/503/deferred response when saturated;
- fairness between users/guests;
- one in-flight synthesis per identical cache key;
- no unbounded thread creation;
- separate cold-start/model-load token from steady-state execution;
- provider model budget counts tokens and request count, not only user requests.

For current Render Free, only low-concurrency B0/B1 is a candidate after measurement. B2/B3 remain disabled. In-process semaphores are per instance, not global.

## 7. Cancellation and deadline propagation

Each request carries:
- request_id;
- absolute deadline;
- cancellation token;
- user/tenant budget context;
- capability/provider operation ID;
- idempotency key for persistence/job creation.

Rules:
- stop planning new operations after cancellation;
- do not start a provider fallback after the request deadline;
- check cooperative cancellation between pipeline stages;
- for native/C-extension or CPU-bound B2/B3 work, terminate the isolated process rather than assuming thread cancellation works;
- cancellation of voice jobs must update job state and stop the actual worker;
- stale/expired job poll must not return cached result;
- DB writes must be idempotent and short; external work must not occur inside the DB transaction.

## 8. Durable voice job design — target only

The current BackgroundTasks model is process-local. A durable design requires:
- DB row with queued/claimed/running/completed/failed/cancelled/expired;
- payload stored privately with encryption/retention policy, not in an unbounded public JSON column;
- atomic claim with lease owner, lease expiry and attempt number;
- worker heartbeat;
- idempotent completion and cache key;
- lease recovery for crashed worker;
- cancellation flag;
- max attempts and total wall deadline;
- owner-checked polling;
- expiry/deletion of payload, audio and result.

On current free hosting without a worker, do not pretend a database row alone is a queue. Keep voice jobs explicitly ephemeral or disable the queued endpoint until a supported worker is available.

## 9. Rate-limit store corrections

- Preserve private schema/RLS and service-role-only RPC.
- Add retention cleanup for stale bucket rows; the current private table is keyed by bucket/window and has no cleanup in the inspected migration.
- Ensure RPC uses a consistent time source and atomic increment.
- Add contention tests with concurrent calls to one bucket.
- Test fail-closed, fail-open and off modes; production should default to enforce.
- Keep separate per-user/per-IP limits, but add global provider and per-capability budgets.
- Add in-flight concurrency limits; fixed-window request counts alone are insufficient.
- Never log raw IP or bearer token.

## 10. Observability and alerting

Bounded metrics:
- provider requests, accepted/rejected, 429 scope, Retry-After, timeout and 5xx;
- token budget and tokens consumed;
- model concurrency, queue wait and breaker state;
- capability resource class, duration, timeout, admission denied;
- voice provider, audio bytes, alignment status, timeout and stuck-job age;
- rate-limit RPC latency/failure and row count;
- job queued/claimed/completed/expired and retry count.

Avoid prompts, lesson text, user IDs, job IDs or cache keys as metric labels. Use trace IDs in protected logs only.

## 11. Required tests

1. Provider 429 Retry-After honored and no immediate cross-model quota storm.
2. Daily quota blocks model for the remainder of request and shared cooldown.
3. 400/401/403/422 do not retry.
4. Timeout/5xx bounded retries and total request budget.
5. Circuit CLOSED→OPEN→HALF_OPEN→CLOSED transitions under deterministic clock.
6. Circuit state behavior across multiple API instances.
7. Concurrency saturation rejects before provider/capability call.
8. Cancellation prevents later pipeline stages.
9. Native worker timeout terminates process, not merely thread.
10. Voice thread timeout does not leave unbounded background work.
11. Voice key-lock/cache cardinality is bounded.
12. Voice job restart/recovery/lease expiry/cancel/owner isolation.
13. Rate-limit RPC atomicity under concurrent same-bucket requests.
14. Rate-limit stale-row cleanup and fail-closed behavior.
15. No false saved/completed state after database failure.

## 12. Status

**IN_RESEARCH / DRAFT.** The audit is based on source and migrations; no concurrency, failure-injection or live-provider benchmark was run in this batch. Proposed thresholds are tuning starting points, not measured production settings.

No source code, tests, dependency, database, migration, API, worker, merge or deployment changed.

**Next:** Batch 209 — persistence, idempotency, job lifecycle, data retention and privacy threat-model audit across lesson, voice, assessment and knowledge-source records.
