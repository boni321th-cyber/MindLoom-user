# D-01 Job-Type Resource Budgets, Queue Fairness and Multi-Tenant Admission Isolation — Batch 413

**Document ID:** MINDLOOM-ARCH-418  
**Research batch:** 413  
**Status:** IN_RESEARCH / DRAFT — resource/admission policy; no queue or runtime implementation  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 407, 410–417  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

A per-user rate limit does not bound queue depth, concurrent execution, memory, CPU, output bytes or fairness between users. Every asynchronous job class needs an admission budget and a worker execution budget.

Current source evidence:
- voice requests use a Supabase-backed per-user rate limit, default 30/minute and 300/day for authenticated users (environment-overridable);
- lesson limits default 6/minute and 100/day for authenticated users; guest defaults are lower;
- rate-limit counters are stored in Supabase so they span serverless instances;
- rate-limit mode defaults to enforce/fail-closed, but supports fail_open/off modes;
- voice job request text is limited to 12,000 characters;
- voice jobs are scheduled through same-process FastAPI BackgroundTasks;
- no queue capacity, per-user pending-job cap, worker concurrency semaphore, queue fairness scheduler or per-job CPU/memory budget is visible in the inspected voice path.

Rate limits are useful admission controls, but they are not a durable queue or execution budget. This batch defines the missing controls and avoids inventing numeric thresholds before measurement.

## 2. Resource budget dimensions

Every job type must have a versioned JobBudget profile:

| Budget | Required unit | Enforcement point |
|---|---|---|
| request_bytes | bytes | API ingress before parsing/storage |
| normalized_payload_bytes | bytes | after normalization |
| input_items/cardinality | count | schema/admission |
| parser_depth/nodes | count | parser boundary |
| cpu_time | CPU seconds | worker process/container |
| wall_time | seconds | worker supervisor/deadline |
| memory_peak | bytes | process/container limit |
| temp_disk | bytes | per-job isolated workspace |
| subprocess_count | count | sandbox/supervisor |
| thread_count | count | worker runtime |
| network_egress | bytes/host allowlist | network policy |
| provider_calls | count/tokens/cost units | provider admission |
| output_bytes | bytes | serializer/storage boundary |
| output_items | count | output schema |
| concurrency | active jobs | queue/worker scheduler |
| queue_wait | seconds | queue SLA/expiry |
| retry_attempts | count | job state machine |

A profile must distinguish hard safety limit from observed p50/p95/p99 measurements. A benchmark percentile is not itself a hard safety boundary.

## 3. Job execution classes

| Class | Examples | Dominant resource | Isolation requirement |
|---|---|---|---|
| J0_SHORT_CPU | base conversion, simple deterministic formulas | low CPU, small output | bounded worker/process |
| J1_NUMERIC_CPU | statistics, symbolic math, geometry | CPU and memory | worker with strict input/output and wall limits |
| J2_NATIVE_SCIENCE | RDKit, Cantera, PySpice, geospatial native libs | native memory, ABI, CPU | isolated worker/container; no API process loading |
| J3_PARSER_DOCUMENT | PDF/DOCX/OCR/ZIP ingestion | parser CPU/memory/disk and decompression | isolated parser worker with strict file/decompression bounds |
| J4_NETWORK_PROVIDER | voice synthesis, external model/API calls | network latency, provider quota/cost | provider concurrency/rate budget and timeout |
| J5_MODEL_INFERENCE | embeddings, multimodal model inference | model memory/GPU/CPU | dedicated isolated model worker |
| J6_NOTEBOOK_EXECUTION | user code/notebooks | arbitrary CPU/memory/process/network | separate ephemeral sandbox; deny by default |
| J7_RETRIEVAL | RAG query/embedding/search | DB/network/embedding latency | scoped retrieval worker and query limits |

A job class is an admission/risk label, not permission to execute. Each capability is mapped to one class and may have a stricter per-identity profile.

## 4. Per-capability JobBudget profile

Required fields:
- job_type and capability IDs;
- contract version;
- execution class;
- request and normalized input limits;
- CPU/wall/memory/disk/output bounds;
- allowed dependencies and worker roles;
- concurrency and per-user/global pending limits;
- provider/network allowlist and quota;
- retry/cancellation semantics;
- resource profile evidence reference;
- expiry/revalidation trigger;
- owner and approval.

Unknown or unmeasured limits remain UNMEASURED and block admission for that execution stage. Do not copy a sibling capability's budget unless input complexity, dependencies and output growth are demonstrably equivalent.

## 5. Current rate-limit controls and remaining gap

The inspected src/api_rate_limit.py defines:
- authenticated lessons: default 6 requests/minute, 100/day;
- guest lessons: default 3/minute, 20/day;
- authenticated voice: default 30/minute, 300/day;
- guest voice helper defaults: 12/minute, 100/day;
- assessment cooldown and daily quota;
- rate_limit_mode default enforce, with fail_open/off options;
- Supabase RPC consume_rate_limit for shared counters across serverless instances.

The voice endpoint authenticates an account and applies the authenticated voice quota before creating the job. These limits do not constrain:
- how many jobs remain queued;
- how many jobs one user has active simultaneously;
- how much CPU/memory each job can consume;
- whether one user monopolizes a worker;
- how much output or temporary disk a job creates;
- whether provider concurrency/rate limits are exceeded.

The existing 12,000-character request limit is a character limit, not a complete UTF-8 byte, output, memory or provider-cost budget.

## 6. Multi-tenant admission policy

Admission must check four scopes atomically:

1. **Identity/user:** per-user request rate, pending jobs, active jobs, payload storage and provider usage.
2. **Tenant/class:** organization/classroom quota where such tenancy exists; do not assume every user belongs to a tenant.
3. **Worker class:** total queued/active jobs for J0–J7, worker concurrency and native memory.
4. **Service/global:** global queue depth, database/storage pressure, provider quota, API CPU/memory and circuit-breaker state.

Possible admission result:
- ACCEPTED;
- DUPLICATE_EXISTING;
- USER_RATE_LIMITED;
- USER_QUEUE_LIMIT;
- TENANT_LIMIT;
- CLASS_QUEUE_FULL;
- GLOBAL_QUEUE_FULL;
- WORKER_UNAVAILABLE;
- RESOURCE_BUDGET_UNMEASURED;
- PROVIDER_QUOTA;
- STORAGE_PRESSURE;
- CAPABILITY_BLOCKED.

Admission and job creation must be atomic. A job must not be marked QUEUED if the payload cannot be stored or capacity has not been reserved.

## 7. Queue fairness and starvation prevention

### 7.1 Default policy candidate
Use per-owner subqueues with round-robin or deficit-round-robin scheduling across active owners, then FIFO within each owner's queue. This provides a simple fairness baseline without adding an external broker.

The exact scheduler should be chosen after measuring the actual number of active users, job duration distribution and worker capacity. Avoid implementing weighted fair queueing complexity without evidence.

### 7.2 Priority classes
- keep a small fixed set of system-defined priority classes;
- users cannot set arbitrary numeric priority;
- high priority is reserved for approved operational work, not ordinary learner requests;
- apply aging so old low-priority jobs eventually progress;
- cap the share of capacity any one owner/class can consume;
- reserve capacity for health/control/cleanup operations where necessary.

### 7.3 Fairness metrics
Track:
- per-owner queued/active count;
- queue wait distribution;
- oldest job age;
- service time by job class;
- successful/failed/cancelled jobs by owner;
- share of worker slots by owner;
- starvation incidents;
- priority inversion;
- rejected admission reason.

Do not expose another user's counts or job metadata in public APIs.

## 8. Overload shedding and backpressure

When a queue or worker class is overloaded:
- stop accepting new jobs before exhausting memory/storage;
- return stable 429 for user quota and 503/Retry-After for service capacity;
- preserve already accepted durable jobs;
- stop retries for dependencies in circuit-open state;
- avoid synchronous fallback that shifts a long job into the API request path;
- allow cancellation and result retrieval to remain responsive;
- keep cleanup/lease expiry processing bounded;
- do not evict another user's accepted job to make room for a new high-priority request.

Queue limits must be derived from measured storage, worker memory, task duration and service budget. No fixed queue size or concurrency count is asserted here.

## 9. Resource enforcement

### 9.1 API layer
- request body byte limit before Pydantic/model parsing;
- authentication/rate quota;
- payload and output schema cardinality limits;
- per-user/global queue admission;
- no heavy parser/model imports in API process.

### 9.2 Worker supervisor
- per-job process/container memory and CPU limits;
- wall-clock deadline independent of cooperative code;
- bounded temporary directory and file quota;
- subprocess/thread limit;
- egress allowlist;
- process termination on hard deadline;
- result/output byte cap before persistence;
- worker concurrency tied to measured per-job peak memory.

### 9.3 Native libraries and parsers
- isolate RDKit, Cantera, PySpice, GIS, OCR, document parsers and notebook execution according to risk;
- do not assume Python-level timeout interrupts native calls;
- use process boundaries when cancellation cannot be guaranteed;
- one job's native crash must not terminate the API or unrelated worker class.

## 10. Provider/network budgets

For voice/model/provider jobs:
- separate provider request-rate and concurrency quotas from user request quotas;
- reserve budget before dispatch;
- cap text/audio chunk count and output duration/bytes;
- set bounded connection/read/deadline timeouts;
- classify provider 429, 5xx, timeout and uncertain completion;
- honor Retry-After and bounded backoff;
- use circuit breaker when provider is unavailable;
- do not retry an ambiguous request if provider idempotency is unknown;
- do not log full provider error body or user content.

Provider budget should include tokens/characters, expected cost unit, daily quota and per-model limit where provider exposes them. No paid provider expansion is proposed here.

## 11. Budget calibration protocol

Do not set arbitrary CPU/memory/concurrency limits in architecture prose.

For each identity/class:
1. pin target runtime and dependency environment;
2. define accepted input envelope;
3. generate reviewed boundary and worst-case synthetic fixtures;
4. measure cold/warm imports and execution;
5. measure CPU, RSS/peak memory, temp disk and output bytes;
6. measure cancellation latency and worker cleanup;
7. repeat at relevant concurrency;
8. record p50/p95/p99 and worst observed values;
9. set hard limits with headroom based on service budget and risk;
10. review limits and rerun after runtime/dependency/handler changes.

Resource profiles must bind exact worker image, lock digest, CPU/memory class, contract and fixture digest.

## 12. Findings

| ID | Severity | Finding |
|---|---|---|
| BUD413-01 | HIGH | current per-user rate limits do not bound pending queue depth or active job concurrency |
| BUD413-02 | HIGH | current voice path has no explicit queue fairness or global admission control in inspected API flow |
| BUD413-03 | HIGH | 12,000-character text limit does not bound UTF-8 bytes, audio output, memory or provider work |
| BUD413-04 | HIGH | native/parser jobs require process-level budgets and cancellation |
| BUD413-05 | HIGH | one user/class must not monopolize a shared worker pool |
| BUD413-06 | MEDIUM | Postgres-backed per-owner queues are the simplest initial fairness candidate; measure contention before broker adoption |
| BUD413-07 | MEDIUM | numerical budgets remain UNMEASURED and must not be invented |

## 13. Acceptance gates

- [ ] Every job type has a versioned resource profile or remains blocked.
- [ ] Admission checks user, tenant, worker-class and global capacity.
- [ ] Queue/job creation and capacity reservation are atomic.
- [ ] Per-owner fairness and starvation prevention are explicit.
- [ ] Queue depth and active concurrency are bounded.
- [ ] CPU, memory, disk, wall time, output and network budgets are enforced outside cooperative handler logic.
- [ ] Native/parser/model work is isolated according to risk.
- [ ] Provider concurrency and quotas are separate from user rate limits.
- [ ] Overload returns stable 429/503 and does not discard accepted jobs.
- [ ] Budgets are calibrated from measured target environments.
- [ ] No queue, worker, schema, code, test, dependency or deployment change is made.

## 14. Status and next batch

D-01 remains PENDING. Job-type budgets, multi-tenant admission scopes, queue fairness, overload shedding and resource calibration are specified. Existing rate limits are recognized as useful but insufficient for queue/concurrency/resource control; no numeric execution budgets are asserted.

No queue, worker, schema, source, test, dependency, API, database, migration, PR, merge, activation or deployment changed.

**Next Batch 414 — D-01 Job Observability, SLO/Error-Budget Model and Queue/Worker Incident Response.**

- Define queue and worker SLIs/SLOs without inventing thresholds.
- Specify tracing and state-transition observability with privacy-safe fields.
- Define overload, stale lease, provider outage, poison job and data-loss incident response.
- Bind SLO measurement to job classes and learner-visible capability availability.
- Documentation-only; no monitoring or runtime implementation.
