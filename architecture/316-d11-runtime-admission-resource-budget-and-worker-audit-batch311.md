# D-11 Runtime Admission and Resource Budget Audit: Dependency Readiness, Concurrency, Timeouts and Cancellation — Batch 311

**Document ID:** MINDLOOM-ARCH-316  
**Research batch:** 311  
**Status:** IN_RESEARCH / DRAFT — runtime/resource source audit; no execution changes  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 207, 208, 238, 266, 304–310

---

## 1. Executive result

The current system has lazy handler loading, input-specific bounds, API request-rate limiting and a package discoverability inventory. It does not yet have the runtime admission model required by D-11.

Source findings:
- capability_catalog explicitly reports resource_profile=unmeasured and timeout_policy=not_enforced;
- DemandDrivenSubjectEngine loads a handler lazily and invokes it synchronously, with no per-capability timeout, CPU/memory limit, concurrency admission or cancellation;
- EngineRegistry invokes handlers synchronously and catches exceptions, but has no timeout, semaphore, queue or resource budget;
- GlobalCore caches subject engine instances per process and uses a lock for initialization, not for execution admission;
- ExecutionOrchestrator validates the plan, then executes synchronous handlers; no capability-level admission or timeout exists;
- library_readiness uses importlib.util.find_spec and reports execution_location_status=declared_only_unverified; it does not prove imports, adapters, workers or data are ready;
- Render manifest declares one free web service and no dedicated Python worker service;
- API rate limiting is shared through Supabase, but it controls request frequency, not in-flight CPU/memory/concurrency;
- voice background jobs are stored in Supabase but executed with FastAPI BackgroundTasks in the web process, not by a separately declared durable worker.

**D-11 conclusion:** lazy imports and request quotas are useful but are not runtime admission or resource isolation. D-11 remains PENDING.

## 2. Source snapshot

Main branch verified at:
- commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

Inspected:
- src/engines/capability_catalog.py — blob SHA fec7fbb5365bc224d9609f020cc9f830e32f90c7;
- src/engines/demand_driven_subject_engine.py — blob SHA c7c86332a13e3eae19970c10f346ea555f179b51;
- src/engines/global_core.py — blob SHA 9837baf2bacd2a62941dbc33e211a4149b9768c4;
- src/engines/engine_registry.py — blob SHA 92ffa773d1ffc447bb87d98f334a791b5337991c;
- src/engines/execution_orchestrator.py — blob SHA 3a0463ab8c79d04616d205c5a1acbc8ff4bb1124;
- src/engines/library_readiness.py — blob SHA 1195759baa87f83910d0eeabc77ed1c802360573;
- src/api_rate_limit.py — fetched from main;
- api/index.py — blob SHA c288ab37654eb93cd88c575644b135dcce62fdee;
- render.yaml — blob SHA 02f46afd35cf1c6254127a2d6b5ea41846ce4f02.

No workload, benchmark, stress test or runtime process was executed.

## 3. Capability catalog resource declarations

The catalog explicitly emits:
- execution.current_target = in_process;
- execution.lazy_handler = true;
- execution.resource_profile = unmeasured;
- execution.timeout_policy = not_enforced;
- verification.status = not_assessed_by_catalog for subject declarations.

This is a useful honesty signal. It also confirms that the catalog does not claim measured resource readiness.

No capability-specific CPU, wall-clock, memory, output-byte, concurrency, cancellation or dependency budget is present in CapabilitySpec (Batch 302).

## 4. Handler loading and execution

### 4.1 DemandDrivenSubjectEngine

The engine:
- stores CapabilitySpec objects in an in-memory dict;
- lazily calls spec.loader() on first execute;
- caches the callable in _loaded;
- checks only required field presence before loading;
- invokes handler(payload) synchronously;
- catches exceptions and returns a bounded error type name;
- has per-instance disable/enable sets.

It does not:
- validate typed payload schema before loading;
- enforce per-handler wall-time or CPU timeout;
- limit memory or output bytes;
- limit concurrent calls to one handler;
- cancel a running handler;
- enforce a resource admission policy;
- persist disabled state across processes;
- distinguish safe cooperative cancellation from hard termination.

The RLock protects registry/load state; the handler call occurs outside the lock. It is not a concurrency semaphore.

### 4.2 GlobalCore

GlobalCore:
- builds lazy factory closures from _ENGINE_MODULES;
- stores instantiated subject engines in a per-instance _instances map;
- uses an RLock around engine lookup/creation;
- invokes engine.execute outside the initialization lock;
- exposes a module-level get_global_core cached with lru_cache(maxsize=1).

This cache is per Python process. Serverless instances/processes do not share the engine cache or the disable set. The lock prevents duplicate local initialization; it does not impose execution concurrency limits or cross-instance admission.

### 4.3 EngineRegistry

EngineRegistry:
- stores handlers in an in-memory dict;
- validates required input field presence;
- invokes capability.handler(payload) synchronously;
- catches exceptions;
- has no timeout, queue, semaphore, memory limit, worker process or cancellation interface.

build_default_registry lazily imports SafeMathExecutor, SymbolicMathExecutor and graph lesson logic inside handler functions. Lazy import reduces startup cost; it does not bound execution cost.

### 4.4 ExecutionOrchestrator

ExecutionOrchestrator:
- validates the plan and manifest hash;
- executes planned global tools;
- calls GlobalCore.route for planned subject capabilities;
- invokes output validation after successful execution.

It does not perform a resource-admission check between plan validation and handler dispatch. It does not wrap synchronous calls in a bounded executor with a hard deadline.

## 5. Dependency readiness is not established by find_spec

library_readiness uses importlib.util.find_spec for package discoverability without importing heavy/native libraries. It correctly labels the result inventory_only and runtime_scope=current_process_only.

It also emits:
- execution_location_status = declared_only_unverified;
- an important_limit that package discoverability does not prove adapter integration, runtime compatibility, model/data availability, licence approval or production readiness;
- execution locations such as python_worker, audio_worker, retrieval_worker, isolated_model_worker and geospatial_worker as declarations only.

Therefore the readiness inventory is not a worker health check and does not prove those worker services exist.

A robust dependency state must distinguish:
1. package distribution installed;
2. import spec discoverable;
3. actual import succeeds in the intended worker image;
4. native/shared-library load succeeds;
5. adapter is wired to the capability;
6. required model/data/mechanism/license is available;
7. worker is deployed and healthy;
8. capability is admitted under its resource/risk policy.

The current library_readiness covers only a limited discoverability check.

## 6. Existing bounds versus resource admission

Some handlers have useful local input bounds:
- Chemistry molecule/reaction/equilibrium inputs have selected string/count constraints; Cantera/RDKit calls remain synchronous.
- Python static analysis caps source length and AST node count, but parsing occurs before the node count check (Batch 206).
- Statistics numeric vectors have a maximum length, and distribution operations have per-input caps.
- ICT Boolean expression analysis has source and AST-node bounds.
- Several shared handlers validate array lengths, string sizes or numeric ranges.

These are handler-specific input guards. They do not provide:
- wall-clock deadlines;
- CPU quotas;
- memory ceilings;
- cancellation;
- per-capability concurrency;
- global queue limits;
- isolation from native library hangs/crashes;
- output serialization byte limits.

A bounded input size can still trigger expensive or pathological computation. Resource budgets require measurement and enforcement.

## 7. API request limits versus execution limits

src/api_rate_limit.py uses a shared Supabase RPC for request counters. Defaults include:
- lesson: authenticated 6/minute and 100/day; guest 3/minute and 20/day;
- voice: authenticated 30/minute and 300/day;
- assessment: cooldown and daily cap.

These are request-frequency controls, not execution concurrency controls. A user can have several in-flight requests within the allowed window, and different users can consume resources simultaneously.

The lesson endpoint executes _create_lesson in Starlette's run_in_threadpool. This avoids blocking the event loop directly, but no capability-specific timeout, queue length, worker count or hard cancellation is declared in MindLoom source.

The HTTP client helper has a 15-second timeout for its urllib request. That timeout applies to that outbound HTTP request, not to arbitrary engine handlers.

## 8. Render topology and worker reality

render.yaml declares one service:
- type web;
- name mindloom-api;
- plan free;
- start command uvicorn api.index:app;
- no separate Python worker service;
- no separate task queue service;
- no worker autoscaling or queue-consumer process declaration.

library_readiness lists several execution locations, but marks them declared_only_unverified. These locations must not be treated as deployed worker infrastructure.

### 8.1 Voice background job distinction

The API has /api/lesson/voice/jobs:
- inserts a voice_generation_jobs row with status queued;
- schedules _run_voice_job with FastAPI BackgroundTasks;
- executes TTS inside the same web process;
- updates Supabase status/result.

The database row persists job state, but the actual task is in-process background work. No separate worker service or durable queue consumer is declared in render.yaml. Process restart/crash can interrupt the task even though the row exists. This is not a general durable worker architecture for subject engines.

## 9. Cancellation and timeout semantics

Current subject engine handlers are synchronous callables. Cancelling the awaiting HTTP request or threadpool future does not necessarily stop the underlying Python/native function.

A reliable timeout model must distinguish:
- queue wait timeout;
- dependency load timeout;
- handler wall-clock deadline;
- CPU budget;
- memory limit;
- response serialization deadline;
- client disconnect;
- cooperative cancellation;
- hard worker termination.

For CPU/native workloads, a hard deadline generally requires a process/worker isolation boundary that can be terminated. Thread cancellation is not a hard execution stop.

No automatic retry should occur for non-idempotent handlers. If retries are introduced, require idempotency key, retry classification and bounded attempts.

## 10. Proposed runtime admission model

Before handler loading or execution, an admission decision should check:

1. canonical capability identity and route disposition;
2. caller authorization and policy snapshot;
3. schema-valid input and maximum input bytes;
4. dependency readiness in the intended execution environment;
5. capability resource profile and current capacity;
6. concurrency/semaphore and queue capacity;
7. deadline/timeout policy;
8. idempotency/retry policy;
9. worker isolation requirement;
10. kill-switch/disabled state.

Admission response should be explicit:
- ADMITTED;
- REJECTED_POLICY;
- REJECTED_SCHEMA;
- REJECTED_DEPENDENCY;
- REJECTED_RESOURCE;
- QUEUE_FULL;
- TIMED_OUT_BEFORE_START;
- CANCELLED_BEFORE_START.

Do not load a heavy optional dependency before admission succeeds.

## 11. Resource profile model

Each capability should declare a versioned qualitative profile before numeric measurements:

- input_size_class;
- algorithm_complexity_class;
- dependency_weight;
- cold_load_cost;
- native_code_present;
- memory_growth_class;
- output_size_class;
- cancellation_mode;
- isolation_level;
- idempotency;
- concurrency_class;
- maximum queue wait.

Then measure:
- CPU time;
- wall time;
- peak RSS;
- import/cold-start latency;
- output bytes;
- p50/p95/p99 latency;
- timeout/error rate;
- throughput under concurrency;
- resource recovery after cancellation;
- behavior under malformed/pathological inputs.

R0–R3 labels from earlier research remain qualitative planning labels, not measurements. No numeric resource limit should be invented from a library name or input length alone.

## 12. Suggested execution tiers

| Tier | Workload examples | Minimum isolation/admission |
|---|---|---|
| T0 | small bounded pure-Python deterministic functions | strict input schema, in-process concurrency cap, wall-time measurement |
| T1 | bounded numeric/statistical calculations | measured size limits, finite-number checks, bounded concurrency and deadline |
| T2 | RDKit/Cantera, heavy SciPy or native libraries | separate worker process, memory/time cap, dependency health and killable execution |
| T3 | arbitrary/static code analysis, notebook, model inference, rendering | isolated ephemeral worker/sandbox, strict CPU/RAM/wall/output limits, no API-process execution |

This is a planning classification only. Assign each capability after handler-level profiling and security review.

## 13. Required benchmarks and operational tests

- cold and warm handler loading for all 58 capabilities and 3 shared tools;
- dependency-unavailable and native-library-load-failure behavior;
- per-capability maximum valid input;
- malformed and adversarial input;
- CPU/wall/RSS/output measurements;
- concurrent same-capability and cross-capability load;
- cancellation before start and during execution;
- process kill/restart recovery;
- queue saturation and bounded rejection;
- duplicate/idempotency behavior;
- worker unavailable and stale dependency status;
- rate limit plus concurrency limit interaction;
- load ramps 1→10→50→100 concurrent executions before any higher scale claim;
- p50/p95/p99 and resource cost on the actual free-tier deployment.

The earlier 100→500→1,000→5,000→10,000 learner scaling goals remain unproven and must not be inferred from request-rate settings.

## 14. Findings

- ADM001 — catalog explicitly marks resource profile unmeasured and timeout policy not enforced.
- ADM002 — DemandDrivenSubjectEngine invokes synchronous handlers without timeout, resource cap or concurrency admission.
- ADM003 — EngineRegistry invokes synchronous handlers without timeout, queue or resource controls.
- ADM004 — GlobalCore's RLock protects initialization, not execution; singleton/cache is per process.
- ADM005 — per-instance disable state is not a distributed kill switch.
- ADM006 — ExecutionOrchestrator performs no pre-dispatch runtime admission.
- ADM007 — library_readiness proves package discoverability only; worker locations are declared, not verified.
- ADM008 — Render manifest declares one free web service and no separate Python worker service.
- ADM009 — API request-rate limits do not limit in-flight handler concurrency or CPU/memory.
- ADM010 — run_in_threadpool avoids direct event-loop blocking but is not a hard timeout or killable execution sandbox.
- ADM011 — voice job records persist status, but BackgroundTasks execute inside the web process; no durable worker consumer is declared.
- ADM012 — some handlers have input bounds, but these are not execution budgets.
- ADM013 — no measured per-capability CPU/RSS/wall/output profiles were found in the inspected source/config.
- ADM014 — no generic cancellation, timeout or hard-kill contract exists for subject capabilities.

## 15. Current status

- D-11: PENDING — dependency readiness and runtime admission are not implemented to the required evidence level.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No worker, queue, timeout, resource budget, dependency, code, tests, API, deployment or infrastructure changes.

## 16. Next batch

**Batch 312 — D-12 Pilot Capability Selection Audit: Physics linear_kinematics and ICT base_conversion.**

- Verify the two pilot handlers, schema gaps, validator recomputation and oracle independence requirements.
- Compare current source/test coverage and dependency/runtime profiles.
- Define a pilot evidence receipt and safe report-only/shadow experiment, without enabling learner-facing execution.
- Documentation-only; no pilot implementation, tests, dependencies, route changes or deployment.
