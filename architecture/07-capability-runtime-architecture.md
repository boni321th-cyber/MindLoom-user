# 07 — Capability Runtime Architecture

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Runtime Architecture Reconciliation  
**Document ID:** MINDLOOM-CAPABILITY-RUNTIME-007  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded architecture proposal; not approved for implementation  
**Parent contracts:** 00 Architecture Plan; 01 Architecture Contracts; 02 Global Core Execution Architecture; 04 Runtime Execution Contract; 05 Claim Verification & Lesson Release Contract; 06 Subject Engine Integration Architecture  
**Existing research reconciled:** `docs/ADAPTIVE_CAPABILITY_RUNTIME.md`; `docs/CANONICAL_CAPABILITY_CONTRACT_MIGRATION.md`  
**Change type:** Documentation only. No application code, dependencies, database, tests, merge or deployment changed.

> This document reconciles the existing runtime, adaptive-capability and canonical-contract designs into one execution architecture. It is not a second registry, a new Subject Engine, or an authorization to add Redis, Celery, microservices, paid workers or a new dependency.

---

## 0. Executive decision

MindLoom should use **one capability execution plane** behind the existing Global Core and canonical capability catalogue. That plane resolves a fully qualified capability, checks the version-bound contract and authorization, validates inputs, reserves resources, chooses an approved execution adapter, runs the handler, validates the result, and releases resources. No model, planner, Subject Engine, registry or API route may invoke a handler around this boundary.

The runtime is a logical boundary inside the current modular monolith. It may use several execution mechanisms, but those mechanisms are not separate capability registries:

1. **Inline deterministic execution** for small, pure, measured work.
2. **Bounded I/O execution** for external providers, database and network calls.
3. **Isolated process execution** for CPU-heavy, memory-heavy, native or non-cooperative work when the platform can enforce the required boundary.
4. **Durable job execution** only for work that must survive the request and API-process lifetime.

The architecture must not send every task through a process pool or durable queue. Doing so would add startup, serialization, memory and operational cost to simple teaching tasks. Nor may it execute every task in the API thread pool. Placement is a capability contract decision based on evidence, input complexity and current platform support.

**Primary decisions proposed:**
- Documents 04, 06 and this document have separate responsibilities: 04 defines execution envelopes and invariants; 06 defines capability identity and declarations; 07 defines admission, scheduling, execution placement, resource accounting, cache semantics and recovery.
- `ADAPTIVE_CAPABILITY_RUNTIME.md` remains the device-aware feasibility/benchmark research source; its historical source snapshot must not override current branch evidence.
- `CANONICAL_CAPABILITY_CONTRACT_MIGRATION.md` remains the migration sequence for consolidating duplicate contracts; this document does not create a replacement catalogue.
- One provider-neutral executor adapter is the only production path from an admitted capability to a handler.
- A local semaphore is not a cluster-wide concurrency limit. Per-process and cross-instance limits are separate.
- Rate limiting, concurrency admission, resource budgets and provider spending limits are separate controls; none substitutes for another.
- A process boundary enables termination and memory/CPU controls only to the extent the OS/container actually enforces them. A child process running under the same user is not automatically a security sandbox.
- A persisted job row plus FastAPI `BackgroundTasks` is not a durable worker queue.
- No numeric resource ceilings or worker count are approved until representative benchmarks and actual deployment limits are known.
- The current Render blueprint describes one free web service and no dedicated worker service. The target architecture must work without assuming a paid or separately provisioned worker.

## 1. Reconciliation with existing architecture documents

| Document | Canonical responsibility | What this document reuses | What it must not duplicate |
|---|---|---|---|
| `04-runtime-execution-contract.md` | ExecutionContext, principal, AuthorizationReceipt, ResourceBudget, CancellationToken, ExecutionResult, admission invariants, execution classes, idempotency and audit events | The 15-stage admission protocol, A–E classes, multidimensional budget, cancellation and failure-state vocabulary | A second set of envelope definitions or conflicting class names |
| `06-subject-engine-integration.md` | 25 Subject identities, namespaced capability IDs, typed manifest, dependency declarations, capability lifecycle and cross-subject composition | The manifest as the source of execution requirements and capability ownership | A second Subject list, handler registry or package catalogue |
| `05-claim-verification-and-lesson-release-contract.md` | Claim extraction, independent verification, evidence conflict and lesson release | Verification requirements as a capability output/release dependency | Treating runtime success as factual verification |
| `docs/ADAPTIVE_CAPABILITY_RUNTIME.md` | Device-aware target feasibility, browser/WASM/edge/worker comparison and benchmark protocol | Capability-specific target selection, small-path optimization and named-device evidence | Treating unimplemented WASM/WebGPU/ONNX prototypes as available production executors |
| `docs/CANONICAL_CAPABILITY_CONTRACT_MIGRATION.md` | Safe reconciliation of router, manifest, registry, planner and output validator | Freeze-before-migration and one-contract migration stages | Blindly replacing the router map or output validator allowlist |
| This document | Execution admission, capacity, placement, resource enforcement, worker lifecycle, recovery and runtime cache | Connects the above contracts to actual execution | New top-level architecture service or new source of capability truth |

### 1.1 Binding precedence

If documents appear inconsistent:
1. Preserve established security and user-visible behavior in the current source until a reviewed migration changes it.
2. Use document 04 for execution-envelope semantics.
3. Use document 06 for capability identity, version and declaration ownership.
4. Use document 05 for factual verification and lesson release.
5. Use this document for executor placement, capacity and recovery.
6. Treat older feasibility notes as hypotheses until rechecked against the current branch and actual deployment.

No architecture document alone proves production configuration, live database state, dependency installation, worker availability or runtime performance.

## 2. Source baseline and evidence scope

**Repository:** `boni321th-cyber/MindLoom-user`  
**Branch:** `docs/mindloom-architecture-plan`  
**Branch head inspected:** `2c928049348faf037d439f07745c72a95ae2173a`  
**Application source snapshot:** the inspected application files retain the blob SHAs below. The architecture commits in this batch are documentation-only.

| Source | Blob SHA | Directly observed | Not proven |
|---|---|---|---|
| `api/index.py` | `808cb69f474dcd10e5d2ab587dcc5e01ec721833` | Lesson generation, voice synthesis and several blocking calls use `run_in_threadpool`; voice job creation stores a row then schedules `BackgroundTasks`; API has user/guest rate-limit paths. | A dedicated capability pool, process worker, cluster-wide capability concurrency reservation or durable queue consumer. |
| `src/engines/global_core.py` | `9837baf2bacd2a62941dbc33e211a4149b9768c4` | Static 25-subject factory map; per-process singleton; per-instance engine cache; `capability_manifest` imports/constructs one engine; `route` calls engine execution directly. | A universal admission boundary or cross-process shared engine state. |
| `src/engines/demand_driven_subject_engine.py` | `8887c57a6fad5c82245c52cf30f7bf490d91f17d` | Lazy handler loader; required-field presence checks; lock around declarations/load state; handler invocation occurs after the lock is released. | Typed schemas, handler thread-safety guarantees, resource admission, cancellation, timeout or hard termination. |
| `src/engines/capability_catalog.py` | `ade0ad4976e0719bdecc443a36ebc47c4e3078ac` | Per-subject `lru_cache(maxsize=25)`, shared declaration `lru_cache(maxsize=1)`, manifest hash and explicit `unmeasured` resource / `not_enforced` timeout fields. | Cache invalidation, dynamic operational-state refresh, implementation-code digest or dependency-lock binding. |
| `src/engines/engine_registry.py` | `92ffa773d1ffc447bb87d98f334a791b5337991c` | In-memory registry of three callable shared tools; direct handler invocation; required-field checks; raw exception text truncated into result. | Shared admission, strict typed schemas, bounded concurrency, redacted error mapping or resource controls. |
| `src/engines/execution_orchestrator.py` | `3a0463ab8c79d04616d205c5a1acbc8ff4bb1124` | Checks route/plan/catalogue hash consistency; executes shared registry and subject-engine paths sequentially; validates returned outputs. | Aggregate resource budget, per-action deadline, cancellation propagation, general DAG scheduling, retry ledger or one executor adapter. |
| `src/engines/mathematics_engine.py` | `5063f61fcb6cfb02b1c719e2f9d55d3ee5298c26` | Imports `SymbolicMathExecutor` at module import time. | Whether SymPy is installed in the live Render instance. |
| `src/engines/symbolic_math_executor.py` | `6cba8ffed963c5134c9d8c03b8c9e17ea94d87ac` | Imports `sympy` at module import time. | A runtime-safe optional-dependency boundary for the Mathematics engine manifest. |
| `src/engines/chemistry_engine.py` | `8afcae3d504298c1fec81ede450db8128a73f0b4` | RDKit, ChemPy and Cantera adapters import inside execution functions; stoichiometric helper imports SymPy when called. | Native package availability and actual worker isolation. |
| `src/engines/source_grounded_subject_engine.py` | `a6217f1daee10fbfa3767d2348fb65d12e329a9f` | In-memory reviewed passage store; `domain_query` and `knowledge_search` use the same handler; RAG module import occurs inside search execution. | Cross-process persistence/consistency of in-memory passages. |
| `src/engines/library_readiness.py` | `d29da4d1bb107e4bd206726f34aa0b720c93df76` | Optional-library inventory uses module discoverability checks and reports inventory-style readiness. | Successful native import, model files, licence, adapter correctness or resource profile. |
| `src/api_rate_limit.py` | `0bcbeec1a4238a99872aa4a886065e03fe6c8055` | Fixed-window limit configuration, guest IP hashing, user buckets, trusted proxy hop handling and `enforce/fail_open/off` modes. | Concurrent execution slots, CPU/memory budget or provider-wide in-flight limits. |
| `render.yaml` | `02f46afd35cf1c6254127a2d6b5ea41846ce4f02` | One free `mindloom-api` web service, `pip install -r requirements.txt`, Python 3.12.0, Uvicorn start command; no worker service declared. | Actual current Render dashboard settings, instance size, autoscaling, restart policy or live environment variables. |
| `requirements.txt` | `90fda6a87ec984f543e9f3d4bb28be4e973110d3` | Base requirements include FastAPI/Pydantic/Groq/Uvicorn plus edge-tts, Piper TTS, audio libraries and Google GenAI. | Actual installed versions or process memory footprint. |
| `requirements-optional/science-core.txt` | `eb9af00b4464e7396b50a297c024a1ab163f02bc` | SymPy, NumPy, SciPy, Pint, Pymunk and Z3 are declared in an optional group. | Their presence in the base API environment. |
| `requirements-optional/chemistry.txt` | `f6f5c8fd9d564c80e13b65967891fa70a1153ffb` | ChemPy, Cantera and RDKit are optional native/scientific dependencies. | Wheel compatibility, licence/mechanism data and operational capacity. |
| `requirements-optional/audio-worker.txt` | `152386f2fe6d385e1eb70622d9475f22649693be` | Includes faster-whisper, soundfile and librosa; comments describe worker-only intent. | A deployed audio worker consuming this manifest. |
| `requirements-optional/notebook-sandbox.txt` | `8ec1875fff4772dc53fad8c2c106b60db3280703` | Notebook packages are explicitly described as an isolated ephemeral worker only. | Any such worker or sandbox implementation in this branch. |
| `tests/test_global_core_manifest.py` | `9f719915ef06301b02635a7e9602065b0d8ec101` | Checks manifest lookup does not populate `GlobalCore._instances`. | It does not prove that importing a subject module imports no optional dependency. |
| `tests/test_capability_catalog.py` | `a07f3fa8d8b443fbe7f1dba06ac7f6bad2036086` | Checks declaration aggregation, stable hash and explicit unmeasured metadata. | Operational cache invalidation or runtime-state binding. |
| `tests/test_engine_registry.py` | `92ffa773d1ffc447bb87d98f334a791b5337991c` | Checks duplicate registration, missing required fields and current three shared handlers. | Thread/process safety, timeout, budget or bypass resistance. |
| `tests/test_optional_library_manifests.py` | `a39951306ec3c8612792a09c502339c59af38b0d` | Checks 20 optional groups and that Render base requirements do not install all optional groups. | Actual optional imports, cold/warm cost or isolation. |

This is a bounded source audit of the listed files, not a complete audit of every API endpoint, every imported package, all deployment settings or production runtime state.

## 3. Existing runtime: concrete gaps

### 3.1 Two execution paths still exist

The current orchestrator calls `EngineRegistry.execute` for shared capabilities and `GlobalCore.route` for subject capabilities. Both paths invoke handlers directly. A plan/catalogue hash check is valuable, but it is not the runtime admission boundary defined in document 04.

Consequences:
- authorization receipt and policy scope are not attached to handler execution;
- no common strict input/output schema adapter exists;
- resource class, deadline, cancellation and budget are not enforced;
- shared and subject tools have different lifecycle/error paths;
- tests can call the low-level entry points directly;
- the namespace is flattened in part of plan validation, as noted in document 06.

**Target:** keep the existing registries as declaration/provider sources during migration, but make the runtime executor the only production invoker. Low-level methods become internal adapters or test seams; they must not remain public bypasses.

### 3.2 The thread pool is not a capability runtime

The API uses Starlette's `run_in_threadpool` for blocking lesson, voice, auth, rate-limit and database/provider operations. Starlette documents a shared AnyIO worker-thread limiter with a default of 40 tokens; this is a general blocking-call capacity, not a per-capability policy. It is not a CPU or memory sandbox.

A slow voice provider call, lesson generation, database request and a short blocking operation can compete for the same thread capacity. Raising the thread count is not automatically a fix: it can increase memory use, contention and downstream load.

The target must introduce separate, explicitly measured capacity pools/limiters by work class. Do not globally increase the default AnyIO limiter as a substitute for admission design.

### 3.3 Rate limiting is not concurrency admission

Current user/guest rate limits count requests in time windows. They protect request frequency and provider cost to some extent. They do not answer:
- how many jobs are executing now;
- how much CPU or memory is reserved;
- how many calls may concurrently use RDKit, SymPy, voice provider or an external API;
- how many requests may wait in a queue;
- whether all API instances collectively exceed a global provider quota.

Keep rate limits, concurrency permits, resource budgets and cost/token budgets as separate policy dimensions.

### 3.4 Background voice jobs are not durable execution

The voice-job endpoint inserts a row with `queued`, then schedules `_run_voice_job` with FastAPI `BackgroundTasks`. The job state/result is stored in Supabase, but the actual work is tied to the API process that accepted the request.

If that process restarts after the row is inserted, the database row may remain `queued` or `processing` without a worker resuming it. There is no inspected claim lease, heartbeat, attempt counter, fencing token or dead-letter/reclaim loop. A persisted status row does not make the task durable.

Do not describe this route as a production durable queue until those mechanics exist and are tested.

### 3.5 Manifest hash is not runtime readiness or permission

The catalogue explicitly reports field types as undeclared, resource profiles unmeasured, timeout policy not enforced, and verification not assessed. The hash is useful to bind a plan to a declaration snapshot. It is not:
- a permission receipt;
- proof the handler can load;
- proof a dependency is installed;
- proof implementation code matches the declared version;
- proof a capability is operationally enabled in every process;
- proof an output is correct.

These concerns must remain separate.

## 4. Dependency graph across the 25 Subject Engines

The current 25 modules form one shared import graph, not 25 independent processes. All inherit `SourceGroundedSubjectEngine` and `DemandDrivenSubjectEngine`. Eleven thin Subject modules import the shared `cross_discipline_capabilities.py` registration helper. Most engine-module top-level imports are standard-library or MindLoom modules; however, the Mathematics engine currently has a significant eager optional dependency edge.

### 4.1 Subject module import classes

| Subject module | Current top-level import profile | Runtime/dependency note |
|---|---|---|
| Mathematics | Imports `SymbolicMathExecutor` at module import | `symbolic_math_executor.py` imports SymPy at top level. This defeats the intended lazy boundary and can make Mathematics manifest discovery depend on optional SymPy installation. |
| Chemistry | Standard-library imports at module level | RDKit, ChemPy and Cantera adapters import inside capability functions; SymPy is imported by the reaction-balance helper when that path executes. |
| Biology | Capability/base engine modules | Optional bioinformatics packages must remain behind capability-specific loaders; no package presence implies readiness. |
| Computer Science | Imports `python_static_analysis` | Inspected analyzer uses Python AST and typing; this is a lightweight standard-library path, not a notebook sandbox. |
| Astronomy, Bangla, Economics, Electronics, English, Geography, ICT, Music, Physics, Statistics | Primarily standard-library imports plus shared engine base | Their module-level imports do not prove every capability is cheap; each handler still needs input-complexity and execution profiling. |
| Accounting & Finance, Arts & Design, Business Management, Engineering, Health & Sports Science, History, Law, Philosophy & Ethics, Political Science, Psychology, Sociology & Anthropology | Import `register_discipline_capabilities` from `cross_discipline_capabilities.py` | Shared helper currently uses standard-library imports but is a broad 1,026-line domain implementation module. Do not split or duplicate it without cohesion and dependency evidence. |

All 25 engine modules also import shared engine base code. The shared source-grounded base lazily imports the RAG knowledge module inside retrieval execution. That is a useful pattern: metadata construction should not need to load the retrieval backend.

### 4.2 Shared capability dependency paths

- `safe_arithmetic`: its handler imports `SafeMathExecutor` when called.
- `symbolic_math`: its handler imports `SymbolicMathExecutor` when called; that module imports SymPy.
- `graph_engine`: its handler imports the graph lesson implementation when called; the graph path uses symbolic tooling.
- `domain_query` and `knowledge_search`: currently share the same retrieval handler; that handler imports RAG tooling at execution time.
- Chemistry `molecule_analysis`: RDKit import is inside the adapter.
- Chemistry `reaction_balance`: ChemPy adapter is imported when that capability executes; the internal stoichiometric solver also imports SymPy.
- Chemistry `chemical_equilibrium`: Cantera import is inside its adapter.

### 4.3 Critical lazy-loading defect: Mathematics

The inspected chain is:

```text
capability_catalog("mathematics")
  -> GlobalCore().capability_manifest("mathematics")
  -> import mathematics_engine
  -> mathematics_engine imports SymbolicMathExecutor
  -> symbolic_math_executor imports sympy
```

But:
- Render's base install uses only `requirements.txt`.
- `requirements.txt` does not declare SymPy.
- SymPy is declared in `requirements-optional/science-core.txt`.
- Manifest inspection is supposed to be a lightweight discovery operation.

Therefore, if SymPy is absent in the base environment, merely constructing the Mathematics manifest can fail before the requested capability is selected. This is a concrete source-level dependency mismatch, not a claim about the live package inventory.

**Required correction principle:** the Mathematics declaration module must be importable without importing SymPy. The symbolic implementation should be imported only inside its capability loader/handler. Do not solve this by moving SymPy into the base API requirements unless measurements and deployment policy explicitly justify that change.

### 4.4 Dependency readiness is a multi-stage state

A single `installed=True` flag is insufficient. Record separately:

1. **Declared:** capability metadata names the dependency and version range.
2. **Distribution present:** package metadata is installed.
3. **Module discoverable:** import system can locate a module spec.
4. **Importable:** the package actually imports in the target process.
5. **Native-ready:** required DLL/SO/system library can load and initialize.
6. **Data-ready:** model weights, mechanism files, projection databases or other data assets exist and pass integrity checks.
7. **Adapter-ready:** the MindLoom adapter contract passes a real smoke/contract check.
8. **Operationally admitted:** policy, capacity and executor are currently available.
9. **Correctness-qualified:** independent verification evidence meets the capability's release policy.

These states must not be collapsed. In particular, `find_spec` is only discoverability. It does not prove native DLL loading, model data, licensing, adapter correctness or resource fit.

### 4.5 Dependency lock and provenance

For each executable capability, the manifest should reference:
- exact dependency group/lock digest;
- package name and pinned compatible version;
- import module and callable adapter identifier (trusted static metadata, not a user path);
- native/system library requirements;
- model/data artifact version and checksum where relevant;
- licence and redistribution status;
- target platform/Python ABI compatibility;
- cold-start and warm resource profile.

No request-time `pip install`, package download, arbitrary import path or model download is permitted. Large model/data downloads require an explicit controlled provisioning workflow and storage budget.

## 5. Target logical architecture

The runtime is one admission/execution plane with four adapters. It does not replace the existing 25 Subject Engines.

```mermaid
flowchart TD
  A[API ingress] --> B[Identity and request limits]
  B --> C[Global Core and planner]
  C --> D[Canonical capability manifest]
  D --> E[Policy and authorization decision]
  E --> F[Runtime admission]
  F --> G[Typed validation and dependency readiness]
  G --> H[Capacity and budget reservation]
  H --> I{Execution class}
  I --> J[Inline deterministic adapter]
  I --> K[Bounded I/O adapter]
  I --> L[Isolated process adapter]
  I --> M[Durable job adapter]
  J --> N[Output validation]
  K --> N
  L --> N
  M --> N
  N --> O[Claim verification and release]
  O --> P[Teaching delivery]
  N --> Q[Telemetry and audit]
  H --> Q
  F --> Q
```

### 5.1 Component ownership

| Component | Owns | Must not own |
|---|---|---|
| API ingress | Request parsing, identity semantics, body-size limits, endpoint rate limits | Engine handler execution or global capability truth |
| Global Core | Canonical Subject selection and domain context | Runtime admission, resource reservation or direct authorization |
| Capability catalogue | Immutable declarations, IDs, versions, schemas and dependency references | Dynamic process health, user permission or handler execution |
| Governance/PDP | Policy decisions and receipt scope | Capability implementation or model-generated permissions |
| Runtime admission | Strict validation, dependency check, capacity reservation, executor choice and lifecycle | Subject/domain business logic |
| Executor adapter | One controlled invocation protocol and safe result mapping | User authentication, broad database credentials or policy decisions |
| Execution backend | Actual bounded work for its execution class | Self-authorizing or changing capability identity |
| Claim verifier/release gate | Claim-level evidence and release decision | Resource scheduling or handler execution |
| Teaching delivery | Convert eligible results into pedagogy and multimodal artifacts | Upgrading verification state or suppressing failed execution |

## 6. Execution classes and placement policy

The A–E classes from document 04 remain canonical. This section clarifies placement and cancellation semantics for MindLoom's Python 3.12 target.

| Class | Work | Default placement | Admission requirements | Cancellation/recovery |
|---|---|---|---|---|
| A — tiny deterministic | Small pure arithmetic, bounded parsing, simple transforms, small Boolean checks | API process, inline only after complexity bounds | Strict schema, finite values, input/output caps, per-capability in-flight limit, measured latency | Cooperative checkpoints; no retry needed for deterministic pure function unless transient loader failure |
| B — measured compute | Moderate deterministic computation with proven CPU/memory profile | Dedicated bounded executor; in-process only if measurement supports it | Measured input-size curve, global/per-capability concurrency, deadline, memory envelope where enforceable | Cooperative cancellation; if work can become non-cooperative or exceed hard ceiling, promote to C |
| C — heavy/native/untrusted | RDKit/Cantera/GIS/native numerical workloads, large symbolic/numerical tasks, untrusted code | Isolated worker process or separately sandboxed worker service | OS-enforced CPU/memory/time, restricted filesystem/network, bounded IPC, dependency image/lock, no ambient credentials | Supervisor sends graceful stop, waits bounded grace, then kills the isolated process; classify possible side effects |
| D — external I/O | AI provider, web retrieval, database, TTS provider, remote API | Async I/O adapter where possible; dedicated thread limiter for blocking clients | Destination allow-list, connect/read/total timeout, response bytes, provider and DB concurrency, retry/idempotency policy | Cancel request where supported; late responses cannot commit after lease/receipt expiry |
| E — durable long-running | Work that must survive API process restart or user disconnection | Durable database-backed queue and independently managed worker | Atomic job claim, lease, heartbeat, fencing token, attempt cap, idempotency, expiry, progress/status contract | Lease expiry/reclaim, deduplicated result commit, dead-letter or terminal failure |

### 6.1 Class assignment is capability metadata

The planner cannot select a weaker execution class. The class belongs to the trusted capability declaration and may be tightened based on input size, risk or data classification.

A capability may expose multiple approved implementations (for example, browser-native versus Python worker), but each implementation is a distinct target profile under the same semantic capability contract. The planner selects only among implementations whose correctness, precision, licence, privacy and runtime constraints have been qualified.

### 6.2 Process isolation is not automatically a sandbox

Python 3.12 supports process creation, explicit `spawn` contexts, process termination and kill. But:
- a process pool does not make arbitrary code safe;
- cancelling a running `Future` does not stop its running function;
- terminating a process that owns shared queues/locks can corrupt those resources;
- child processes running as the same OS user are not isolated from that user's permissions;
- environment variables, filesystem access, network access and inherited handles require explicit control.

For a trusted, bounded scientific adapter, a supervised process may be enough to enforce termination and contain crashes. For learner-submitted code/notebooks, use a separate OS/container security boundary with no API secrets, no unrestricted network, an ephemeral filesystem and explicit CPU/memory/process limits. Never run untrusted notebooks in the public API process.

### 6.3 Do not default to a general ProcessPoolExecutor

A shared process pool can be efficient for repeatable, trusted CPU tasks. However, a timeout on a future does not kill an already running task. A process-pool worker crash may break the pool, and forcibly terminating a worker that uses shared multiprocessing queues/locks can damage those resources.

Use a process pool only for workloads that:
- are trusted and side-effect-free;
- have a bounded input/output serialization contract;
- do not require per-job hard termination, or can tolerate recycling the entire affected pool;
- have measured startup/memory costs;
- can be safely retried after worker failure.

If one task needs a hard per-execution kill, use a supervisor that owns an isolated child process or an isolated worker container for that job. Communicate through bounded, per-job IPC; do not kill a process while it owns shared coordination primitives.

## 7. ResourceBudget: enforceable dimensions

The ResourceBudget from document 04 remains the canonical envelope. The capability manifest supplies the profile; the admitted execution receives a server-calculated slice.

| Dimension | Required controls | Measurement and enforcement notes |
|---|---|---|
| Wall-clock | Absolute request/job deadline; separate bounded queue wait; per-stage deadline | Use monotonic clock for in-process elapsed time; persist UTC deadline/lease metadata for durable jobs and convert on worker start |
| CPU | Execution-class-specific CPU allowance | Wall timeout is not CPU-time enforcement; measure CPU separately and use OS limits where available |
| Memory | Maximum RSS/working-set target; input/output size caps | Python object-size estimates are advisory; hard memory containment needs OS/container support |
| Concurrency | Global, per-class, per-capability and per-principal in-flight slots | Local semaphore protects one process only; cluster-wide ceilings need atomic shared reservations |
| Queue | Max depth, max age, bounded admission wait, per-principal fairness | Do not keep unbounded jobs in process memory |
| Input complexity | Bytes, tokens, array dimensions, graph nodes/edges, reaction species, sequence length, nesting depth | Capability-specific schema and semantic limits; request byte cap alone is insufficient |
| Output | Bytes, rows, nodes, attachments, audio bytes, claims and serialization depth | Validate before persistence and before sending to the client |
| Network | Allow-listed hosts, connect/read/total timeout, redirects, response bytes, retry ceiling | Protect DNS resolution and redirects; never allow arbitrary user-supplied URL fetches through privileged network access |
| Dependency | Approved package/ABI/data set; no request-time install | Readiness must be checked for the selected implementation only |
| Provider cost | Token, request, audio duration or other billable units where available | Provider quota and account-level limits are separate from per-user request limits |
| Database | Bounded concurrent calls, request timeout, row/response cap, pool or connection budget | Do not create a database connection per child task without a measured cap |

### 7.1 Reservation versus measured usage

At admission, reserve the scarce dimensions that must be protected (for example, one heavy worker slot and a provider-call slot). During execution, record actual usage. On every terminal path—completed, rejected after reservation, failed start, timed out, cancelled or crashed—release reservations exactly once.

If the process dies before releasing a local permit, process termination naturally releases process-local memory state. A cross-instance reservation requires an expiring lease and safe reclamation. A stale worker must not be able to release or commit another worker's reservation; use a reservation ID and monotonically increasing fencing/generation token.

### 7.2 Hard versus advisory limits

Every budget field must identify its enforcement strength:
- `HARD_OS`: enforced by OS/container/runtime boundary;
- `HARD_APPLICATION`: checked by trusted code at every bounded stage;
- `PROVIDER_ENFORCED`: enforced by remote provider quota/timeout;
- `ADVISORY_MEASURED`: observed but cannot be forcibly capped.

Never label an advisory CPU or memory estimate as a hard limit. If the selected executor cannot enforce the capability's minimum requirement, admission must reject it or choose another already-qualified implementation.

## 8. Concurrency and backpressure model

### 8.1 Independent concurrency dimensions

Do not use one global `max_workers` value for every workload. The runtime needs separate ceilings for:

1. API blocking-thread capacity;
2. lightweight inline capability invocations;
3. each measured CPU capability or capability family;
4. each native/heavy worker class;
5. each external provider/model and provider account;
6. TTS/voice generation;
7. retrieval/database calls;
8. each durable worker queue;
9. per-request DAG fan-out;
10. per-principal/tenant concurrent executions.

The effective concurrency is the minimum of the relevant limits. A user-level rate limit does not grant an execution slot.

### 8.2 Local and cluster-wide controls

- **Process-local:** AnyIO capacity limiters, semaphores and bounded worker queues protect a single API/worker process.
- **Cross-instance:** an atomic database RPC or another shared admission store reserves global/per-principal/per-capability permits across instances.
- **Provider account:** account-level rate/concurrency limits apply even when calls originate from different API instances.
- **Deployment-wide:** aggregate process/worker counts must be multiplied by the maximum configured instance count when computing worst-case resource usage.

Never assume a process-local `RLock`, semaphore, cache or singleton coordinates multiple Render instances or separate worker processes.

### 8.3 Backpressure and fairness

When capacity is exhausted:
- return a stable `CAPACITY_EXHAUSTED` result or bounded `202` job response, depending on execution class;
- include a conservative retry hint only when the system can justify it;
- do not create an unbounded in-memory wait queue;
- do not silently switch to a weaker or unverified execution path;
- preserve per-principal fairness so a single user cannot occupy every expensive slot;
- reserve a small policy-defined capacity for health/administrative recovery operations without allowing those paths to execute learner capabilities.

For synchronous Class A/B/D calls, admission waiting must consume the same absolute request deadline. If the slot cannot be obtained within the remaining budget, reject rather than begin work after the deadline.

### 8.4 AnyIO thread pool policy

Starlette documents that its default AnyIO thread limiter is shared by multiple synchronous paths and defaults to 40 tokens. MindLoom should not treat that value as the target capability capacity.

Target policy:
- retain the framework default for ordinary short blocking framework work unless measurement justifies a change;
- give voice synthesis, provider calls and blocking database work dedicated limiters where separate isolation is required;
- avoid nesting calls that each wait on the same exhausted limiter;
- keep CPU-bound Python work out of the general I/O thread pool;
- never use `abandon_on_cancel` as if it stopped the underlying thread;
- instrument limiter wait time and active-token saturation.

Any increase to the default thread count requires load and memory evidence. A larger thread count is not a substitute for a worker architecture.

## 9. Single authoritative Runtime Admission

The 15 stages in document 04 are retained. This section makes the order and atomicity requirements explicit.

1. **Ingress:** enforce request/body limits, parse schema and establish request correlation.
2. **Identity:** preserve current semantics—no Authorization header may use the public guest lesson path where permitted; a supplied invalid token must be rejected, never downgraded to guest.
3. **Canonical resolution:** resolve alias to canonical Subject and fully qualified capability ID/version from trusted metadata.
4. **Plan binding:** verify plan digest, manifest/schema version, dependency lock digest, policy version and exact dependency edges.
5. **Policy decision:** evaluate principal, action, resource scope, data classification and risk. The model's proposed capability name is not authority.
6. **Typed input validation:** strict structural schema, domain semantic rules, finite numeric values, units, bounds, input complexity and provenance.
7. **Dependency readiness:** check only the selected adapter's required package, native library, data and target. Do not import unrelated optional libraries.
8. **Execution classification:** take the class from trusted metadata; tighten based on input/risk, never weaken it.
9. **Budget calculation:** derive server-side child budget from parent request/job budget and measured profile.
10. **Capacity reservation:** reserve local and, where required, cross-instance slots atomically; reject if the budget/capacity cannot be met.
11. **Immutable context creation:** mint execution ID, cancellation generation, idempotency key and scoped authorization receipt; bind all versions.
12. **Executor dispatch:** invoke the one approved adapter with typed input and narrow capability handles.
13. **Output validation:** strict output schema, semantic constraints, byte/shape caps, safe serialization and side-effect status.
14. **Evidence/release handoff:** pass output and provenance to claim verification; do not mark it verified merely because execution completed.
15. **Cleanup and result:** release permits, close handles, reap child processes, emit telemetry and return typed status.

### 9.1 Admission is not a time-of-check-only gate

Immediately before execution, the adapter must revalidate:
- capability still enabled and same version;
- receipt not expired/revoked and exact capability scope matches;
- worker lease/fencing token is still current for durable jobs;
- deadline and cancellation generation are still valid;
- dependency and executor remain available;
- budget/permit remains reserved.

A plan hash is not a permission receipt. A cached manifest is not permission. A worker job payload is not a source of identity or authorization.

### 9.2 One executor interface

All current provider paths should eventually adapt to one internal contract, conceptually:

```text
execute(
  admitted_context,
  fully_qualified_capability_ref,
  validated_input,
  scoped_dependencies,
  resource_budget,
  cancellation_handle
) -> ExecutionResult
```

The API, planner and model do not call `EngineRegistry.execute` or `GlobalCore.route` directly in production. The adapter resolves the trusted handler internally. Low-level registry methods remain private implementation details or test seams until the migration is complete.

## 10. Manifest cache and operational state

### 10.1 Current cache behavior

Current source:
- `_subject_declarations` caches up to 25 subject declarations.
- `_shared_declarations` caches shared declarations once per process.
- The catalogue uses a fresh `GlobalCore()` for manifest inspection rather than the live `get_global_core()` singleton.
- `GlobalCore.capability_manifest` creates an engine to read declarations but does not populate that instance's runtime engine cache.
- The manifest hash includes the declaration rows and placeholder execution/verification metadata.
- No explicit cache invalidation API or operational-state epoch is present in the inspected catalogue.

This separation is useful for immutable discovery, but it means the catalogue is not a live view of a running engine's loaded/disabled state. A disabled flag held by one process's cached engine cannot be assumed to update the catalogue or other processes.

### 10.2 Separate immutable contract cache from dynamic operational state

Maintain two distinct data planes:

**A. Immutable declaration cache**
- Key: manifest schema version, canonical Subject, capability version, engine declaration version, application build ID, dependency-lock digest and relevant verification-policy version.
- Value: immutable capability records, typed schemas, dependency graph and canonical hash.
- Invalidation: new build/version or explicit manifest epoch; do not mutate an old published version in place.
- Scope: per process is acceptable if records are immutable and version-pinned.

**B. Dynamic operational state**
- Values: enabled/disabled, degraded/unavailable, dependency health, capacity state, kill-switch state, rollout cohort and revocation epoch.
- Authority: trusted control-plane/store or process-local config only when the deployment is provably single-instance.
- Refresh: bounded TTL plus push/epoch invalidation where available; hard-disable must not wait for a long-lived LRU cache to expire.
- Scope: cross-instance if the capability may run on multiple instances/workers.

Do not put loaded/unloaded state, per-process memory pressure or transient queue depth into the immutable capability hash. Do not put authorization into a cacheable manifest.

### 10.3 Hash composition

A plan's execution digest should bind:
- fully qualified capability ID and capability version;
- input/output schema version and canonical schema digest;
- semantic constraint version;
- implementation build/version identifier;
- dependency lock and model/data artifact digest;
- executor profile/version;
- verification policy version where release eligibility depends on it;
- parent plan graph digest.

The digest detects stale plans only if implementation and policy versions are maintained correctly. A manifest hash cannot detect an unversioned source-code change by magic. Enforce a release/build rule that changes to execution semantics bump the relevant capability or implementation version.

### 10.4 Cache safety

- Cache only deterministic, pure results or explicitly cacheable read-only retrieval results.
- Cache key includes capability/version, normalized input, unit normalization, relevant configuration, dataset/model version, execution target and precision.
- Never share learner-private or personalized results across principals.
- Verification state is attached to the exact output digest; changed output invalidates its previous verification.
- Do not cache transient `enabled` decisions as permanent permission.
- A dependency readiness cache may be short-lived, but a failed native import must not be silently reclassified as ready.

## 11. Durable jobs, leases and recovery

### 11.1 When a job is justified

Use Class E only if work must:
- survive API process restart;
- outlive the HTTP request or client connection;
- report progress over a meaningful duration;
- be retried/recovered by another worker;
- execute under a worker-specific dependency/resource profile.

Do not enqueue every short calculation, route selection or ordinary explanation.

### 11.2 Database-backed queue as the initial low-cost candidate

Given the current Supabase-backed architecture and the user's $0 infrastructure constraint, a Postgres-backed job table/RPC is the first candidate to evaluate before adding Redis or a paid queue. This is a candidate, not an approved migration.

A robust claim protocol should atomically:
1. select an eligible queued/expired-lease job;
2. lock it using a queue-appropriate transaction pattern such as `FOR UPDATE SKIP LOCKED`;
3. set `status=processing`, `lease_owner`, `lease_expires_at`, `heartbeat_at`;
4. increment `attempt_count` and a monotonic `fencing_token`;
5. return the job payload and exact token only to the claimant;
6. commit before expensive work begins.

Worker heartbeat and final commit must use a conditional update matching job ID, lease owner and fencing token. An old worker whose lease expired must not overwrite a newer worker's result.

PostgreSQL's `SKIP LOCKED` is useful for queue-like consumers but intentionally provides an inconsistent view; it is not a general-purpose read pattern. Keep claims short and transactional. Never hold a database transaction open while running an AI model or native calculation.

### 11.3 Job state machine

```text
QUEUED
  -> CLAIMED
  -> RUNNING
  -> SUCCEEDED
  -> FAILED_RETRYABLE -> QUEUED (bounded attempt/backoff)
  -> FAILED_FINAL
  -> CANCEL_REQUESTED -> CANCELLED
  -> EXPIRED
  -> UNKNOWN_REQUIRES_RECONCILIATION
```

A claim lease is not the same as a job deadline. Lease renewal must stop when the absolute job deadline expires. Retry attempts and backoff are bounded by the original job policy. Terminal jobs are retained only for a documented TTL and privacy purpose.

### 11.4 Crash and duplicate scenarios

| Failure window | Required behavior |
|---|---|
| Worker crashes before claiming | Job remains eligible |
| Worker crashes after claim but before work | Lease expires; another worker may reclaim with a higher fencing token |
| Worker crashes during pure deterministic work | Retry only if attempts/deadline allow |
| Worker commits side effect, then crashes before acknowledgement | Idempotency record/unique key returns the committed result; do not repeat the side effect |
| Old worker resumes after lease expiry | Fencing token rejects stale heartbeat/result commit |
| Provider times out after possible remote commit | `UNKNOWN_REQUIRES_RECONCILIATION`; never blind retry |
| User cancels while worker is running | Cancellation is recorded; worker checks token; late commit is rejected if cancellation won before commit |
| Queue store unavailable | Stop new durable admission; do not silently run the task in the API process |
| Worker deploy/restart | In-flight leases expire/reconcile; startup does not mark every processing job successful or failed without evidence |

### 11.5 Voice-job reconciliation

Current voice jobs already have persisted status/result/expiry and a UUID lookup. The current executor is nevertheless FastAPI `BackgroundTasks`, which is process-local. The next voice-worker design must decide between:
- keeping synthesis synchronous and tightly bounded if measured duration fits the HTTP path; or
- promoting it to a true durable Class E worker with atomic claim, lease, heartbeat, attempt count, fencing, cancellation and safe result retention.

Do not create a second voice job table. Extend the existing job contract only after reviewing its migration, retention and security. Preserve the current unguessable job ID behavior, prevent ID leakage, use no-store response semantics for private audio, and rate-limit polling. Add owner binding only if the product's access model requires it; if UUID is treated as a bearer capability, its entropy, expiry and exposure controls must be explicit.

## 12. Retry, idempotency and partial failure

- Pure deterministic computation is normally safe to rerun, but only within the same capability version, input digest and deadline.
- External GET/retrieval may be retryable if it is read-only and the source/provider semantics allow it.
- Provider generation may incur cost even when the client times out; a timeout does not prove the provider did not process the request.
- Database writes must use unique constraints/idempotency keys or one transaction for logically atomic state transitions.
- Never retry a non-idempotent side effect without the same scoped idempotency key.
- Do not silently fall back from a precise scientific solver to an approximation, from a verified source to an unreviewed source, or from an isolated worker to in-process execution.
- If a DAG has independent siblings, a declared policy may allow the safe sibling to finish. A failed prerequisite blocks dependent nodes. Final output must disclose partial completion.
- A result is not committed to lesson persistence until the relevant output/release policy permits it. Execution completion and lesson release are separate state transitions.

## 13. Failure taxonomy and user-facing behavior

| Internal condition | Stable result | Learner-facing behavior |
|---|---|---|
| Unknown/stale capability | `UNKNOWN_CAPABILITY` / `VERSION_MISMATCH` | Explain unsupported operation; do not invent a handler |
| Missing optional dependency | `DEPENDENCY_UNAVAILABLE` | Explain this capability is temporarily unavailable; use only a pre-approved equivalent |
| Capacity full | `CAPACITY_EXHAUSTED` | Ask learner to retry later or show job status; never overload |
| Budget exhausted | `BUDGET_EXCEEDED` | Stop safely; explain task is too large for the current execution path |
| Deadline expired | `DEADLINE_EXCEEDED` | Do not continue hidden work after response |
| Cooperative cancel | `CANCELLED` | Report stopped; retain committed effects honestly |
| Worker process died | `EXECUTOR_CRASHED` | Recover only if safe; otherwise request retry/reconciliation |
| Invalid result | `OUTPUT_INVALID` | Do not show as a valid calculation/lesson artifact |
| Oracle disagreement | `VERIFICATION_INCONCLUSIVE` / verification failure | Explain uncertainty; do not claim correctness |
| Unknown external commit | `SIDE_EFFECT_UNKNOWN` | Reconcile status before retry |
| Partial DAG | `PARTIAL` | Identify completed and unavailable parts; do not hide missing prerequisite |

Internal exceptions, stack traces, provider details, file paths, credentials and raw SQL never enter learner-facing errors. Map failures to stable codes and safe Bangla/English messages.

## 14. Security and isolation invariants

1. No handler starts before admission succeeds.
2. A model-generated capability name, dependency path, URL, command or worker class is never authority.
3. No engine or worker receives Supabase service-role credentials or raw learner bearer tokens.
4. Worker payload contains only validated inputs, scoped opaque handles and immutable version references.
5. Environment variables are not inherited wholesale by an isolated worker; pass a minimal explicit allowlist.
6. Worker filesystem is restricted; temporary data is isolated and deleted after completion.
7. Network egress is disabled by default for pure compute; Class D destinations are allow-listed.
8. IPC has byte limits, schema validation and authentication/integrity appropriate to the process boundary.
9. Worker identity/lease is checked before progress and result writes.
10. Hard kill cannot be treated as rollback; external side effects require idempotency/reconciliation.
11. No untrusted code/notebook runs under the API process identity.
12. A capability's dependency package is not trusted merely because it is in an optional requirements file.
13. A stale process-local singleton or manifest cache cannot override a global kill switch/revocation.
14. Logs do not contain student prompts, uploaded source contents, answer keys, audio payloads or credentials by default.

## 15. Deployment and $0-cost constraints

Current `render.yaml` specifies:
- one `web` service named `mindloom-api`;
- free plan;
- Python 3.12.0;
- install of `requirements.txt`;
- Uvicorn API start command;
- no separately declared worker service.

The architecture must not assume a second worker is already deployed or that the free plan guarantees a persistent background process. Before adding a worker, verify current platform support, sleep/restart behavior, process limits, memory, disk, build/runtime constraints and free-tier policy directly in the deployment account/documentation.

**Low-cost rollout principle:**
- keep Classes A and small D in the API process with bounded admission;
- keep heavy optional dependencies out of the API base image where feasible;
- fix eager import boundaries before adding infrastructure;
- benchmark whether one supervised child process can safely handle a specific Class C capability on the actual instance;
- use a durable worker only if the platform can keep it alive and the workload requires restart survival;
- if a capability cannot meet its isolation contract on the free deployment, mark it unavailable there rather than pretending a thread timeout is isolation;
- do not introduce Redis, Celery, Kubernetes or another paid service without measured evidence and explicit owner approval.

The current base requirements include audio-related packages. The old Adaptive Runtime note that described a five-package base set is stale relative to the inspected current `requirements.txt`. Re-audit actual installed dependency size and cold-start before calling the API image lightweight.

## 16. Observability and runtime metrics

Emit structured lifecycle events with request ID, execution ID, parent execution ID, canonical capability ID/version, schema/manifest digest, executor class, worker/job ID, policy/receipt reference, queue wait, execution duration, terminal status and safe error code.

Measure at least:
- admission decision and rejection reason;
- local limiter wait and saturation;
- cross-instance reservation latency and contention;
- queue depth, age, lease expiry and reclaim count;
- cold/warm dependency load time;
- handler wall time and CPU time;
- process RSS/peak memory where available;
- network bytes and provider latency;
- output bytes and validation time;
- timeout/cancellation latency;
- retry attempts, duplicate/idempotency hits and unknown-commit cases;
- worker crash/restart count;
- cache hit/miss/invalidation and stale-plan rejection;
- per-capability correctness/verification status separately from operational success.

Use trace spans for agent invocation and individual tool execution. These conventions are still evolving; pin the semantic-convention version and do not make product logic depend on telemetry field names. Never put raw prompts or secrets into span attributes. Cardinality must be bounded; do not use raw user IDs, full prompts or arbitrary capability payloads as metric labels.

## 17. Non-dummy verification and benchmark plan

No placeholder tests or arbitrary load targets are accepted. Every test must prove a concrete runtime invariant.

### 17.1 Dependency and lazy-load tests

- Import each of the 25 Subject modules in a clean environment with optional groups absent.
- Build every Subject manifest without importing optional scientific packages.
- Specifically prove Mathematics manifest construction succeeds without SymPy installed.
- Prove SymPy imports only when the SymPy-backed capability is admitted.
- Prove Chemistry optional adapters fail with stable dependency codes when absent and do not break other Chemistry capabilities.
- Prove a Geography request does not import RDKit, Cantera, SciPy or unrelated packages.
- Distinguish `find_spec`, import success, native load, data readiness and adapter readiness.

### 17.2 Admission and bypass tests

- Direct low-level registry and GlobalCore calls are not reachable from production routes without an admitted context.
- Unknown, disabled, stale-version and wrong-namespace capabilities are rejected before handler import.
- Plan hash alone cannot authorize execution.
- Expired/revoked/wrong-capability receipt is rejected immediately before invocation.
- Strict schema rejects missing, extra, wrong-type, non-finite, oversized and semantically invalid input.
- Dependency absence/capacity exhaustion produces typed rejection without fallback to weaker execution.

### 17.3 Concurrency and resource tests

- Saturate one capability and prove unrelated short capabilities retain reserved capacity.
- Prove per-user/per-capability/global limits hold across two API instances, not only within one process.
- Verify a local semaphore cannot be mistaken for a cross-instance limit.
- Measure p50/p95/p99 queue wait, execution, CPU and peak memory at increasing concurrency.
- Test fairness under one noisy user and mixed guest/authenticated traffic.
- Prove bounded queue depth and rejection/backpressure when full.
- Verify provider-account concurrency does not exceed configured limits across instances.
- Verify output/input limits and oversized graphs/arrays/reactions cannot exceed the admitted profile.

### 17.4 Cancellation and isolation tests

- Cancel a cooperative task and prove it stops at defined checkpoints.
- Cancel a thread-backed call and prove the underlying function is not falsely reported as terminated.
- Run a deliberately non-cooperative child process and prove the supervisor can terminate it within a measured bound.
- Prove worker kill does not corrupt shared queue/lock state because job IPC is isolated.
- Verify process crash does not leave stale permits, orphan descendants or falsely successful results.
- Test Python 3.12 on Windows development and Linux deployment targets using the explicit supported start method.
- For notebook/untrusted-code paths, test filesystem, network, environment, process-count, CPU and memory restrictions at the OS/container boundary.

### 17.5 Durable job/recovery tests

- Claim the same queued job concurrently from two workers and prove only one valid fencing token wins.
- Kill a worker after claim; verify lease expiry and safe reclaim.
- Let an old worker resume after reclaim; prove its stale token cannot heartbeat or commit.
- Simulate crash after side-effect commit but before acknowledgement; prove idempotent replay returns the original result.
- Simulate provider timeout after possible commit; prove the system enters reconciliation rather than blind retry.
- Restart the API process with queued/processing voice jobs; prove the durable worker resumes or reports a terminal state.
- Verify job expiry, cancellation, retention and private result access.

### 17.6 Manifest/cache tests

- Change capability version, schema, dependency lock, build ID or policy epoch; prove stale plan rejection.
- Change operational enable/disable state; prove kill switch is visible across all relevant processes within the documented bound.
- Prove immutable manifest cache cannot cache a permission decision.
- Prove result cache keys include capability, dependency/data version, input normalization and execution target.
- Prove private learner results are never shared across principals.

### 17.7 Benchmark protocol

For each capability profile, report:
- hardware/OS/Python/runtime version;
- package/lock/model/data version;
- input-size distribution and fixture provenance;
- cold versus warm state;
- repetitions and p50/p95/p99;
- wall time, CPU time, peak memory, network bytes and output size;
- correctness/oracle results and precision tolerance;
- failure, cancellation and retry rates;
- concurrency level and queue wait;
- cost per successful verified result where a provider is involved.

Use real capability fixtures and independent expected results. Do not claim a 100/500/1,000/5,000/10,000 concurrent-user capacity from synthetic request counts alone. Such a load test must include realistic model/provider limits, DB quotas, worker memory and correctness outcomes.

## 18. Safe migration sequence

This is the proposed implementation order after owner approval. No implementation is authorized by this document.

### Stage 0 — Baseline freeze and reconciliation
- Preserve current guest/authenticated behavior and current endpoint contracts.
- Complete the call-site inventory for every direct `GlobalCore.route`, `EngineRegistry.execute`, engine `execute`, API `run_in_threadpool` and background task.
- Reconcile all router, subject manifest, shared registry and output validator declarations using the canonical migration document.
- Capture dependency imports for all 25 engines in a clean base environment.
- Verify the current Render service configuration and Python 3.12 runtime.

**Exit gate:** every production execution path and every declared capability has a named owner, schema status, executor class candidate and known bypass status.

### Stage 1 — Repair metadata-only import boundary
- Move Mathematics' SymPy import behind the specific loader/handler.
- Prove all Subject manifests can be built without optional dependencies.
- Keep module-level declaration imports side-effect-free.
- Add explicit dependency readiness states; do not claim optional packages are ready from `find_spec`.

**Exit gate:** manifest discovery works in the actual base API environment with all optional groups absent.

### Stage 2 — One executor adapter for Class A
- Implement one provider-neutral admission/executor path for the smallest pure deterministic capabilities.
- Preserve old interfaces temporarily as wrappers that route through the new boundary or are explicitly test-only.
- Add strict schemas, stable error codes, budget/deadline and output limits.
- Preserve fully qualified IDs end-to-end.

**Exit gate:** no production Class A handler bypasses admission; current API behavior remains regression-tested.

### Stage 3 — Dedicated bounded I/O capacity
- Separate blocking provider/database/TTS limiters from general framework thread capacity.
- Add provider-level concurrency, timeouts, response caps and safe retry classification.
- Instrument saturation and queue wait before changing limits.

**Exit gate:** load tests prove short API work remains responsive during slow provider/voice/database traffic.

### Stage 4 — Measured Class B/C profiles
- Benchmark real capability inputs and dependencies.
- Keep measured moderate work in-process only if it meets CPU/memory/concurrency limits.
- Move heavy/native/non-cooperative work to an isolated process only when the platform boundary can enforce the required limits.
- Do not add all optional libraries to the base API.

**Exit gate:** real workload benchmarks and hard-stop tests pass on the actual deployment target.

### Stage 5 — Durable jobs only where required
- Decide whether voice synthesis and any future heavy operation truly need restart survival.
- Extend the existing voice-job contract or introduce a justified generic job abstraction; do not duplicate job tables.
- Add atomic claim, lease, heartbeat, fencing, idempotency, cancellation, expiry and recovery.
- Verify the platform can run the worker continuously within the $0 constraint.

**Exit gate:** worker crash/restart and duplicate-claim tests prove exactly-once effect semantics where possible, otherwise explicit at-least-once execution with idempotent commit.

### Stage 6 — Manifest/cache and cross-instance state
- Separate immutable declaration cache from dynamic operational state.
- Bind plan digest to code/build/dependency/schema/policy versions.
- Add cross-instance kill switch and global capacity only where multiple instances/workers exist.
- Keep permission decisions outside cache.

**Exit gate:** stale plan, disable, deployment rollout and cache invalidation tests pass across multiple processes.

### Stage 7 — Subject-by-subject promotion
- Classify every real capability across all 25 Subjects.
- Do not promote a Subject merely because its engine module exists.
- Require real schema, dependency, resource, security and independent-verification evidence per capability.
- Maintain an honest availability matrix by deployment target.

**Exit gate:** no capability is advertised as executable/verified beyond its actual evidence.

## 19. Open decisions and unresolved evidence

1. Complete repository-wide direct-execution call-site scan, including scripts, tests, admin routes and any frontend/API alternate route.
2. Verify whether production has one or multiple API instances and the actual concurrency/autoscaling configuration.
3. Verify actual Render memory/CPU/process limits and whether any worker service can run under the current free-tier policy.
4. Confirm actual Python 3.12 patch version and Linux native-library compatibility.
5. Complete a clean base-environment import test for all 25 engine manifests; Mathematics is already a source-level risk.
6. Inventory all optional dependency import edges, including transitive native/system libraries and model/data assets.
7. Measure thread pool saturation, API memory, voice generation time and provider concurrency under realistic traffic.
8. Decide whether the shared Supabase/Postgres database can safely handle global permit reservation and durable queue claims at expected traffic.
9. Inspect the complete existing voice-job migration, retention, result privacy and all job call sites before changing its contract.
10. Define exact job idempotency and side-effect semantics for AI provider generation, assessment generation and persistence.
11. Decide whether capability disable/rollout state requires a database-backed control plane or can remain deployment configuration for the current single-instance stage.
12. Establish code/build digest provenance and a mandatory capability-version bump process.
13. Decide the approved sandbox mechanism for notebook/student-code execution; same-user child process is insufficient.
14. Complete output-size and input-complexity profiles for all 55 deterministic capability matrix cases.
15. Decide the first real Class C capability and benchmark it end-to-end before choosing process topology.
16. Reconcile the older Adaptive Runtime baseline: its five-package base-requirements statement is outdated because current `requirements.txt` includes audio and Google GenAI packages.
17. Reconcile any old worker/queue assumptions with the current branch; no dedicated worker service or general worker manager was found in the inspected tree.
18. Independent architecture/security review is required before approval.

## 20. Acceptance gate

This document may be marked REVIEWED only when:
- documents 04, 06 and the canonical capability migration plan are mutually consistent;
- the complete production call graph has no unexplained execution bypass;
- the 25-engine dependency/import graph is verified in the base and optional environments;
- Mathematics metadata import no longer requires optional SymPy;
- resource classes are assigned from actual benchmark evidence, not intuition;
- local and cross-instance concurrency controls are distinguished and tested;
- cancellation semantics match the actual executor;
- durable queue claims, leases and fencing are proven under crash/restart tests;
- manifest cache and operational state are separate;
- deployment/free-tier feasibility is verified;
- an independent reviewer checks security, correctness, cost and operational failure modes.

It may be marked APPROVED only after explicit owner review. Approval does not mean all 25 Subjects or all capabilities are complete, independently verified, or production-deployed.

---

## 21. Research references

### Python 3.12 execution and cancellation
- Python 3.12 `multiprocessing`: process lifecycle, spawn context, terminate/kill behavior and warnings about shared queues/locks. https://docs.python.org/3.12/library/multiprocessing.html
- Python 3.12 `concurrent.futures`: a running Future cannot be cancelled by `Future.cancel()`; ProcessPoolExecutor uses separate processes but does not itself provide per-task sandbox guarantees. https://docs.python.org/3.12/library/concurrent.futures.html
- Starlette thread pool: `run_in_threadpool` uses AnyIO; documented default shared limiter is 40 tokens. https://www.starlette.io/threadpool/
- AnyIO threads: cancellation of the host task does not stop the underlying worker thread; cooperative checks are required. https://anyio.readthedocs.io/en/stable/threads.html

### Resource and API security
- OWASP API Security Top 10 API4:2023 — Unrestricted Resource Consumption: execution timeout, memory, process, upload, operation and provider-spending limits. https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption/
- OWASP Web Security Testing Guide — Rate Limiting and Resource Consumption. https://wstg.owasp.org/latest/16-API_Testing/06-Rate_Limiting_and_Resource_Consumption/

### Durable coordination and telemetry
- PostgreSQL explicit locking and `SKIP LOCKED` queue-consumer use. https://www.postgresql.org/docs/current/sql-select.html
- PostgreSQL transaction isolation and retry/serialization considerations. https://www.postgresql.org/docs/current/transaction-iso.html
- Redis distributed locks documentation: lease expiry, crash/failover caveats and fencing-token considerations; Redis is not selected as a dependency by this document. https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/
- OpenTelemetry GenAI tool execution conventions (development status; pin version if adopted). https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/execute-tool.md

### Interpretation limits
These sources provide implementation constraints and known failure modes. They do not establish that MindLoom has deployed these controls, that a free-tier host supports a particular isolation mechanism, or that a proposed queue/worker design meets MindLoom's workload. Those require repository tests, platform verification and measured benchmarks.

---

**Current conclusion:** MindLoom already has useful demand-driven declarations, a catalogue hash, shared and Subject Engine handlers, request rate limits and a persisted voice-job record. It does not yet have one enforceable capability runtime. The strongest next move is not to add a queue or worker library immediately; it is to repair the eager dependency boundary, freeze the canonical contract, centralize admission, and measure real workloads. Only then should each capability be assigned to inline, I/O, isolated-process or durable-job execution.


---

## 22. Additional production-path audit — API, voice and retrieval

**Audit extension:** current branch `docs/mindloom-architecture-plan`; API and subsystem files re-read after the initial runtime draft. This is a bounded endpoint/subsystem trace, not yet a repository-wide proof that no alternate caller exists.

### 22.1 Observed production request paths

| Entry path | Observed call chain | Runtime implication |
|---|---|---|
| `POST /api/lesson` | `create_lesson` → `run_in_threadpool(_create_lesson)` → `QuestionRouter.understand` → `TaskPlanner.plan` → cached `ExecutionOrchestrator.execute` → shared `EngineRegistry.execute` and/or `GlobalCore.route` → `AIEngine.generate_lesson` → optional JWT-scoped persistence | Lesson orchestration and synchronous model/provider/database work occupy a general AnyIO worker thread. Capability handlers still use direct low-level registry/core calls from inside the orchestrator. |
| `POST /api/lesson/voice` | endpoint → voice rate limit → cached `VoiceEngine.generate_voice_with_alignment` through `run_in_threadpool` → audio read/validation/base64 | Dedicated voice endpoint, but no separate voice concurrency limiter or worker admission is visible in this route. |
| `POST /api/lesson/voice/jobs` | endpoint → voice rate limit → expired-job pruning → insert `queued` row → FastAPI `BackgroundTasks.add_task(_run_voice_job)` | The database row persists; execution is still tied to the accepting API process. No atomic worker claim or lease is shown. |
| `GET /api/lesson/voice/jobs/{job_id}` | UUID lookup via service-role PostgREST; return queued/processing/failed/completed | UUID is effectively a bearer lookup capability; access/expiry/no-store controls need their own security review. |
| `POST /api/assessment/generate` | Authenticated session read → rate limit → AI provider call via `run_in_threadpool` → privileged save | Assessment generation is a separate expensive AI path; it is not scheduled through the capability executor and does not currently consume the lesson execution budget. |
| `POST /api/assessment/submit` | Authenticated question read → privileged grading RPC | This is a side-effect/transaction boundary, not a pure engine invocation; idempotency and atomic-claim requirements remain in document 03. |
| `GET /api/health/libraries` and `GET /api/health` | Read-only dependency inventory/engine health | Health reporting must not eagerly import optional packages or execute expensive readiness probes. |

The inspected API file has no other route that directly calls `GlobalCore.route`, `EngineRegistry.execute` or the Subject Engine handler. That does not close the repository-wide call-site audit: scripts, future routes, tests and non-API entry points still require scanning.

### 22.2 Voice timeout is not worker termination

The current `VoiceEngine` uses an inner daemon thread for Edge-TTS generation. It calls `thread.join(generation_timeout)`; if the thread is still alive, it marks a timeout and returns `None`. The worker thread can nevertheless continue executing until the provider/network operation returns. The same pattern exists in the simpler `generate_voice` path.

The temporary-file cleanup flag reduces stale temporary files, but it does not stop the provider call or release the thread's CPU/network capacity. This is a second layer beyond AnyIO cancellation: even if the outer API task returns, the inner thread may still be running.

**Required target correction:**
- never describe this timeout as a hard execution stop;
- use a provider-level timeout/cancellation API where it is genuinely supported;
- otherwise place the call in a separately bounded, killable process/worker if hard termination is required;
- enforce voice concurrency before starting the provider call;
- track timed-out-but-still-running work until it actually exits;
- prevent a late worker from publishing an audio result after the request/job has been cancelled or superseded.

The Python/AnyIO documentation explicitly distinguishes cancelling the waiter from stopping the underlying running thread. Tests must assert actual worker termination or explicitly classify the operation as abandoned-but-running.

### 22.3 Voice cache and memory growth

The cached API singleton keeps a `VoiceEngine` instance for the process lifetime. That instance maintains:
- a `_key_locks` dictionary keyed by a SHA-256 of narration identity; inspected code adds locks but does not show eviction;
- per-key audio and JSON alignment files in the cache directory; no bounded cache eviction policy is shown in the inspected paths;
- a Piper model object and lock;
- mutable last-provider/error/model fields.

The API result helper calls `audio_path.read_bytes()` and only then checks whether the byte array exceeds the 10 MiB response ceiling. That is a post-allocation check, not a bounded read. Base64 serialization further increases peak memory.

**Required target correction:**
- use a bounded streaming/stat-before-read check and reject oversized files before allocating the full payload;
- bound cache bytes, entry count, age and lock-map cardinality;
- use atomic cache writes and per-key coordination with a lifecycle policy;
- separate per-request provider diagnostics from shared mutable singleton fields, so concurrent requests cannot misattribute provider/model/error state;
- measure Piper model memory and voice-cache disk growth;
- ensure cleanup/retention cannot delete a file while another request is reading it.

These are resource-management findings; the existing voice quality/failure tests do not establish bounded cache growth or concurrent request isolation.

### 22.4 Runtime model download on first voice use

The inspected Piper setup path downloads a model and JSON config from Hugging Face when the assets are absent. Each download has a 60-second request timeout and a 200 MiB size ceiling. This is not a package installation, but it is still a large model/data download initiated from the runtime path.

This conflicts with the target rule that large model/data artifacts should be provisioned, version-pinned, checksum-verified and licence-reviewed before production execution. The source shows a download size cap but the inspected path does not establish a signed/checksummed artifact manifest, immutable model revision, provisioning approval or shared cache strategy.

**Required target correction:** model acquisition must become a controlled provisioning step or a separately approved lazy artifact-fetch workflow with pinned revision, checksum/signature verification, licence record, atomic install, disk budget and concurrency lock. No learner prompt should cause arbitrary model download.

### 22.5 RAG SQLite concurrency and deployment scope

The current `RAGKnowledgeBase` defaults to `data/knowledge/mindloom_rag.sqlite3`, uses SQLite WAL, and configures a 30-second connection/busy timeout. A new `RAGKnowledgeBase()` is constructed from the Subject Engine retrieval path. Each object creates its own Python `RLock`; separate instances and separate processes do not share that lock.

The fallback retrieval path can scan up to 5,000 chunks and score them in Python when FTS retrieval is unavailable or returns no matches. This path needs a measured query-size × corpus-size profile and a bounded CPU/memory budget. The 30-second SQLite busy timeout may hold a blocking thread while waiting for a writer.

**Deployment implication:** a SQLite file under the service filesystem is not automatically a cross-instance shared knowledge store. The inspected Render blueprint does not declare a persistent disk or a shared filesystem. Unless the deployment provides and verifies one, different API instances may have different local RAG files, and deploy/restart persistence is not established.

**Required target correction:**
- decide explicitly whether SQLite is a single-instance/local cache or the authoritative knowledge store;
- if multi-instance/shared durability is required, use a managed shared database/object store or a verified shared-volume topology rather than assuming a local path is global;
- cap document/chunk count, chunk bytes, fallback scan count and retrieval CPU;
- bound SQLite lock wait below the parent request deadline;
- instrument busy/locked errors, WAL growth and query latency;
- do not hold a database transaction while performing retrieval ranking or model calls;
- preserve review state, document hash and subject scope when moving storage.

### 22.6 Current tests and what they do not establish

| Test file | Current meaningful coverage | Missing runtime evidence |
|---|---|---|
| `tests/test_voice_engine_reliability.py` | Provider fallback, cache key and word-alignment behavior | No demonstrated assertion that a timed-out inner thread is actually terminated; no cache eviction/memory-growth test found |
| `tests/test_voice_job_api.py` | Mocked job row transitions and HTTP polling responses | No real process restart, two-worker duplicate claim, lease expiry, fencing or stale-worker commit test |
| `tests/test_lesson_voice_failure_isolation.py` | Voice failure does not destroy the lesson response | Does not prove provider work stops or concurrency is bounded |
| `tests/test_rag_knowledge_base.py` | Ingestion, review, subject scope, duplicate upload, size/query checks | No multi-process writer contention, 30-second busy-timeout behavior, cross-instance persistence or 5,000-row fallback load test |
| `tests/test_knowledge_retriever.py` | Local-note retrieval and path safety | Does not validate the SQLite RAG runtime or production shared-store topology |

### 22.7 Updated priority from this audit

The most urgent runtime sequence is now:
1. Fix Mathematics metadata import so optional SymPy is not imported during manifest discovery.
2. Make voice timeout truthful and bounded; cap audio read, cache bytes, lock map and provider concurrency.
3. Decide/prove RAG storage topology and cap SQLite lock wait/fallback scan cost.
4. Complete the API/script/test call-site inventory and centralize capability invocation.
5. Only then select the first isolated process worker and durable queue use case from measured evidence.

No code, tests, dependencies, database or deployment were changed by this addendum.


## 23. API call graph and direct-call test inventory

### 23.1 API production boundary as inspected

The inspected `api/index.py` contains one lesson capability orchestration path:
- `create_lesson` performs authentication semantics and rate limiting;
- `_create_lesson` performs routing, planning and `ExecutionOrchestrator.execute`;
- `ExecutionOrchestrator` is the production caller of `EngineRegistry.execute` and `GlobalCore.route`;
- lesson generation follows the capability execution and then persists the lesson for an authenticated user.

The same API module has separate voice and assessment paths. They are expensive operations but do not currently pass through the same capability admission/budget object:
- synchronous voice uses `run_in_threadpool` around `VoiceEngine.generate_voice_with_alignment`;
- queued voice writes a database row and schedules a process-local FastAPI background task;
- assessment generation uses a rate limit and `run_in_threadpool` for provider/database calls;
- assessment submission uses a service-role-backed grading RPC after ownership checks.

This means a future runtime must not be scoped only to Subject Engine math/science handlers. The resource policy should cover all expensive execution surfaces, while preserving their distinct authorization and side-effect semantics. Some routes may use specialized adapters rather than being represented as Subject Engine capabilities.

### 23.2 Direct low-level invocations in tests

The inspected test inventory deliberately exercises low-level components:
- `tests/test_subject_engine_batch.py` calls `GlobalCore.route` and direct Subject Engine `execute` methods.
- `tests/test_subject_engine_capability_matrix.py` calls `GlobalCore.route` for the 55 deterministic capability cases.
- `tests/test_engine_registry.py` calls `EngineRegistry.execute` directly and tests `ExecutionOrchestrator.execute`.
- `tests/test_demand_driven_subject_engine.py` calls the base engine's `execute` method directly.
- `tests/test_execution_plan_binding.py` tests the orchestrator's plan/catalogue binding.

These direct calls are useful for unit and capability contract tests. They are not evidence that the public production API should call them directly. The migration must preserve a testable low-level seam while ensuring every production invocation is wrapped by the admission layer. Tests should be divided into:
1. handler/unit tests that intentionally bypass admission and prove domain semantics;
2. runtime adapter tests that prove admission and resource controls;
3. API integration tests that prove production routes cannot bypass admission.

A blanket change that makes low-level methods inaccessible would break useful unit testing and could force brittle test setup. Prefer explicit internal adapter boundaries and a production call-graph assertion.

### 23.3 Current test evidence is not resource evidence

The inspected 55-case subject matrix proves selected handlers return deterministic outputs through `GlobalCore.route`. It does not measure concurrent calls, per-handler memory, timeout behavior, process termination, provider quotas, SQLite contention, cross-instance fairness or restart recovery.

Likewise, voice job tests use a fake job store and invoke the background worker within the test process. They prove response/status mapping, not a durable queue. RAG tests use temporary local SQLite databases and a single-process test fixture; they do not prove cross-instance shared persistence.

**Required test architecture:** retain deterministic unit tests, then add a separate non-dummy integration/operational suite for resource isolation, concurrency, worker crash, deployment topology and recovery. Do not inflate the existing 55-case functional matrix and label it a load or resilience benchmark.

### 23.4 Call-site audit status

This audit confirms the API route chain and the primary low-level invocations listed above. It does **not** yet certify every Python file in the repository, every script, frontend-triggered alternate endpoint, admin utility, migration/RPC caller or future worker entry point. The complete repository-wide call-site inventory remains an open acceptance item.


## 24. Expanded source inventory — what was and was not found

A further source scan covered all 64 Python files under `src/`, the API module, and the operator-only `scripts/grant_admin.py`. The scan searched for runtime entry points, registry/core invocations, thread/process executors, asyncio/AnyIO primitives, voice/RAG constructors and cache patterns. It supplements the bounded audit; it is not a formal static-analysis proof.

### 24.1 Execution and scheduling findings

- No `ProcessPoolExecutor`, `ThreadPoolExecutor`, general worker manager, Celery/RQ/Arq task queue, or generic `asyncio.Semaphore`/AnyIO capability limiter was found in the inspected source tree.
- The only generic API thread-offload mechanism found in `api/index.py` is Starlette `run_in_threadpool`.
- The only inspected background job mechanism is FastAPI `BackgroundTasks` for voice jobs.
- The explicit thread/process activity found in engine source is inside `voice_engine.py` (daemon threads, thread joins and locks), not a reusable capability executor.
- Production Subject Engine execution still flows through `ExecutionOrchestrator`, which calls the shared registry and GlobalCore paths directly. Direct `GlobalCore.route`, Subject Engine `execute` and `EngineRegistry.execute` calls also appear in unit/integration tests by design.
- `scripts/grant_admin.py` is a separate operator-only privileged Supabase utility; it does not invoke Subject Engine capabilities and must remain outside learner runtime execution.

### 24.2 Additional import/dependency observations

- `graph_lesson.py` imports NumPy and SymPy at module load; the shared graph registry loader imports graph implementation only when graph execution is selected.
- `graph_spec.py` and `graph_topic.py` also import NumPy/SymPy at module level. No production call site for `graph_topic.py` was established in this scan; treat it as an importable legacy/helper module until usage is confirmed.
- `rag_reasoning.py` can construct its own `RAGKnowledgeBase`; `SourceGroundedSubjectEngine` also constructs a `RAGKnowledgeBase` during retrieval. Each instance owns its own Python lock.
- `lesson_pipeline.py` contains a synchronous voice preparation helper that invokes `VoiceEngine.generate_voice`. Its production caller was not established in this source scan; do not count it as a current active API path without a caller reference.
- `TrustedSourceRetriever` is more tightly bounded than a generic network adapter: allow-listed English/Bengali Wikipedia hosts, 8-second timeout, 1 MB response cap and at most three results. It is a useful example of capability-specific I/O policy, not a substitute for a common admission boundary.
- `library_readiness.py` uses `find_spec` and remains inventory-only; it does not import/initialize every optional library.

### 24.3 Call-graph conclusion

The current source is not using a general executor abstraction that can simply be configured with worker counts. The runtime boundary must be introduced around existing handlers and specialized API operations, then the direct paths migrated one by one. This is a meaningful refactor, not a configuration-only change.

The next source-audit work should focus on complete capability-to-dependency-to-handler mapping and the exact production callers of retrieval, graph and voice helper modules. Any module with no confirmed production caller should be classified as unused/legacy candidate only after a complete import/reference audit; it must not be deleted based on this scan alone.
