# D-01 Graph Runtime Resource Bounds, Adaptive Sampling Decision and Free-Tier Execution Isolation — Batch 438

**Document ID:** MINDLOOM-ARCH-443  
**Research batch:** 438  
**Status:** IN_RESEARCH / DRAFT — runtime/resource feasibility audit; no benchmark or code changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 430–442  
**Decision:** Graph runtime target and resource budget PENDING owner approval

---

## 1. Executive result

The current graph tool executes synchronously inside the API request's threadpool path. It has a fixed default of 240 graph samples and a bounded expression string, but it has no graph-specific concurrency semaphore, execution deadline, cancellation protocol, CPU budget, memory budget or adaptive sampling adequacy check.

The API route does use Starlette run_in_threadpool for the synchronous lesson pipeline, so graph work does not directly execute on the ASGI event loop. However, ExecutionOrchestrator calls EngineRegistry synchronously; EngineRegistry invokes the graph handler directly and catches exceptions, but does not enforce timeouts or resource budgets. Rate limits constrain request frequency, not simultaneous graph CPU work.

The Render deployment has only one free web service. Render's official documentation states that Free instances are not intended for production, spin down after 15 minutes idle, take about a minute to spin back up, use an ephemeral filesystem, cannot scale beyond one instance, and do not support background-worker service types or one-off jobs. Render's published plan details report 512 MB RAM and 0.1 CPU for Free web services. A separate Render background worker is therefore not a free-tier option.

**Recommended direction for the $0 Render target:**
1. Do not assume a dedicated Render worker exists or can be deployed free.
2. First evaluate a dependency-light graph implementation using the restricted AST, standard-library math and exact rational polynomial features already specified in Batches 435–437.
3. If NumPy/SymPy remain necessary, create a graph-specific dependency group containing only those direct requirements; do not install the full science-core group merely for graph.
4. Keep in-process execution only with explicit admission control, measured per-request limits and fail-fast overload behavior.
5. Keep fixed 240-point v1 only with a sampling-adequacy guard; high-frequency expressions such as sin(100*x) on [-5,5] are not represented adequately by 240 uniform samples.
6. Defer adaptive sampling to a separately measured version; if its budget is exhausted, reject or explain rather than display an under-sampled curve.

No source, tests, dependencies, worker, CI, Render service, database or deployment was changed.

## 2. Source evidence

Application source baseline: main 9fc8cbb210a758fcd88481487e007f64ad81f6ac.

| Path | Source fact |
|---|---|
| render.yaml | One free Python web service; base install only; Uvicorn start command; no worker service declaration |
| api/index.py | /api/lesson is async but offloads _create_lesson through Starlette run_in_threadpool |
| api/index.py | Guest/authenticated lesson rate limit is enforced before _create_lesson |
| src/api_rate_limit.py | Guest lesson default: 3/minute and 20/day; authenticated: 6/minute and 100/day |
| src/api_rate_limit.py | Counters are in Supabase RPC, so request quotas are shared; no graph-specific concurrency counter |
| src/engines/execution_orchestrator.py | Calls registry.execute synchronously; no capability deadline, aggregate resource budget or cancellation |
| src/engines/engine_registry.py | Calls handler(payload) directly; catches exceptions but does not bound runtime or memory |
| src/engines/engine_registry.py | Graph handler lazily imports graph_lesson_steps and invokes it in the API process |
| src/engines/graph_spec.py | Uses NumPy/SymPy; default sample count 240; n argument is not independently bounded |
| src/engines/graph_lesson.py | Repeats full graph arrays across staged steps |
| requirements-optional/science-core.txt | Contains NumPy/SymPy plus SciPy, Pint, Pymunk and Z3 |
| requirements-optional/audio-worker.txt | Separate worker-only requirements include faster-whisper, soundfile and librosa |
| requirements-optional/embedding-worker.txt | Separate worker-only requirements include sentence-transformers and qdrant-client |
| docs/ADAPTIVE_CAPABILITY_RUNTIME.md | Explicitly describes missing aggregate budgets, per-capability deadline, cancellation and measured resource profiles |

The main lesson request is already executed through a threadpool, but the application does not configure a graph-specific semaphore or timeout. The exact Starlette/AnyIO threadpool capacity is delegated to framework defaults and is not an application graph budget.

## 3. Render Free execution constraints

Official Render sources checked for this batch:

- Free instance limitations: https://render.com/docs/free
- Background workers: https://render.com/docs/background-workers
- Render FAQ: https://render.com/docs/faq
- Free compute plan details: https://render.com/pricing
- Render article describing Free web-service compute: https://render.com/articles/from-side-project-to-production-scaling-your-first-app

Relevant constraints:
- Render explicitly says Free instances are not intended for production applications.
- Free web services spin down after 15 minutes without inbound traffic.
- Spin-up after idle takes about one minute.
- Local filesystem changes are lost on spin-down/restart/redeploy.
- Free web services cannot scale beyond one instance.
- Free web services do not support persistent disks or one-off jobs.
- Background workers are a separate Render service type and are not among the service types available on the Free compute plan.
- Render's published Free plan details list 512 MB RAM and 0.1 CPU for a Free web service.
- Free web services have 750 instance hours per workspace/month; this is not an always-on guarantee if the included hours are exhausted.

These are platform constraints, not MindLoom benchmark results. They make a durable always-on graph worker on Render Free unavailable as a direct architecture choice.

### 3.1 Implication for worker design

A separate graph worker on Render requires a paid worker service. A FastAPI BackgroundTasks callback or a child process inside the free web service is not equivalent to a durable isolated worker:
- it shares the same 512 MB / 0.1 CPU service allocation;
- it can be interrupted by service restart or spin-down;
- it has no independent scaling or health lifecycle;
- a process-local queue is lost on restart;
- it does not provide a separate deployment/resource boundary.

The existing voice background task pattern should not be treated as proof of a durable worker architecture.

## 4. Current graph execution resource boundary

### 4.1 Request path

The lesson endpoint:
1. validates request/authentication;
2. consumes shared Supabase rate-limit quotas;
3. calls _create_lesson in Starlette's threadpool;
4. _create_lesson routes the question and builds a plan;
5. ExecutionOrchestrator executes planned capabilities;
6. EngineRegistry invokes the graph handler synchronously;
7. graph_lesson_steps imports graph dependencies and builds the graph;
8. output validation runs after the handler returns.

The threadpool avoids blocking the ASGI event loop with this synchronous function, but it does not provide a graph-specific CPU limit, memory cap or hard cancellation.

### 4.2 Existing request quotas

Current defaults:
- guest lesson: 3 requests per minute, 20 per day;
- authenticated lesson: 6 requests per minute, 100 per day.

The counters are stored through Supabase RPC and therefore apply across API instances. These limits reduce request frequency, but several permitted requests can arrive simultaneously. They do not guarantee only one graph computation runs at a time.

### 4.3 Missing resource controls

No explicit graph-level control was found for:
- maximum simultaneous graph handlers;
- queue wait deadline;
- per-graph wall-clock deadline;
- per-graph CPU budget;
- per-graph peak-memory budget;
- cancellation propagation into graph execution;
- maximum AST nodes/depth;
- maximum symbolic polynomial degree/complexity;
- maximum sample count when n is supplied;
- maximum graph output bytes;
- adaptive sampling budget.

A generic exception catch is not a timeout. Returning an error after a Future timeout would not stop a running Python thread.

## 5. Graph workload complexity

The current graph workload has some useful source-level bounds:
- input expression length: 80 characters;
- numeric digit run: six digits;
- exponent: signed one digit (-9 through 9);
- default samples: 240;
- output y magnitude: at most 1,000,000;
- polynomial roots extracted only for degrees 1–4;
- graph lesson table points: at most six;
- graph lesson steps: at most eleven.

These bounds make simple graphs plausible for a small in-process capability. They do not prove a time or memory budget:
- SymPy import and symbolic construction have cold-start costs;
- polynomial/root analysis cost depends on expression structure and coefficients;
- the graph handler has no explicit execution deadline;
- the sample count argument is not validated;
- expression nesting/AST complexity is not yet bounded;
- repeated sample arrays inflate the result;
- high-frequency functions can be under-sampled even when computation is cheap.

## 6. Dependency footprint decision

The current science-core optional group contains:
- SymPy;
- NumPy;
- SciPy;
- Pint;
- Pymunk;
- Z3.

The graph implementation imports NumPy and SymPy. The inspected graph path does not require SciPy, Pint, Pymunk or Z3.

Do not install all of science-core in the API solely to enable graph generation.

Two future dependency options:

### Option A — Dependency-light graph core (preferred for investigation)

Use:
- the bounded AST parser from Batch 435;
- standard-library math for scalar functions;
- a bounded array/list sampler;
- Fraction and exact polynomial routines for roots/vertex where feasible;
- native SVG in the browser.

Benefits:
- no NumPy/SymPy import overhead;
- smaller deployment dependency set;
- graph can run under Render's existing base dependency contract;
- domain and numeric semantics become explicit and auditable.

Costs:
- custom parser/evaluator/root code requires independent oracle evidence;
- Python list operations may be slower than NumPy for larger workloads;
- exact polynomial routines require strict degree/bit-length budgets;
- this is real implementation work, not a free shortcut.

### Option B — Minimal optional graph group

Create a graph-specific optional dependency group containing only NumPy and SymPy, with exact versions/constraints once the lock policy is decided.

Benefits:
- retains existing numerical implementation;
- avoids pulling unrelated SciPy/Pint/Pymunk/Z3 packages into the graph process.

Costs:
- increases API image and import memory;
- graph remains unavailable when the group is absent;
- must be benchmarked against the 512 MB / 0.1 CPU Free service;
- the fail-closed validator and output contract remain mandatory.

Do not decide between A and B using package popularity or theoretical speed. Benchmark both against identical oracle-checked graphs.

## 7. In-process admission control

If graph execution remains in the API process, use explicit admission control:

- a process-local bounded semaphore for graph execution;
- an explicit maximum concurrent graph job count;
- a short, bounded queue/admission wait;
- immediate structured CAPACITY_EXHAUSTED response when saturated;
- a per-capability deadline and resource receipt;
- no unbounded in-memory queue;
- no retry after timeout unless execution is proven idempotent and has stopped;
- release the semaphore in a finally block;
- log queue wait, compute time and failure code without raw learner secrets.

A concurrency value of one is a sensible initial benchmark candidate for the 0.1 CPU Free plan, but it is not yet a proven optimum. Measure concurrency 1, 2 and 3 under controlled load; promote only if p95 latency, memory and error rate remain within approved budgets.

A local semaphore is sufficient only while there is one API instance. If the deployment later scales to multiple instances, the admission policy must become distributed or move to a worker queue.

## 8. Timeout and cancellation model

### 8.1 Cooperative limits

The parser, AST evaluator, interval analyzer and sampler should:
- count nodes/operations;
- check a monotonic deadline at bounded intervals;
- stop when sample/feature/output budgets are exceeded;
- return a structured timeout/resource status.

### 8.2 SymPy limitation

SymPy root finding and other library calls may not expose a cooperative cancellation token. Timing out a thread wait does not terminate the underlying thread.

If a hard timeout is required around a non-cooperative native/symbolic call, process isolation is the reliable boundary, but process startup and memory overhead must be measured. On Render Free, a child process still consumes the same service CPU/RAM and is not a separate worker plan.

### 8.3 No unsafe retry

- Do not retry a graph after a resource timeout while the original computation may still be running.
- Do not automatically resubmit a failed job into an unbounded queue.
- A request cancelled by the client should not continue expensive work if cooperative cancellation is available.
- If cancellation cannot stop the operation, record that limitation and use the semaphore until it exits.

## 9. Fixed 240-point sampling adequacy

### 9.1 Current fixed sampling

The graph builder uses 240 uniformly spaced samples. This is a sample-count setting, not an adaptive quality guarantee.

For a sinusoid sin(kx), period is 2π/|k|. Over [-5,5], sin(100x) completes approximately 159 cycles. With 239 intervals, this is only about 1.5 intervals per cycle. That is below the two-samples-per-cycle Nyquist minimum and far below what is needed for a visually faithful curve.

The expression is syntactically within the current grammar and its y magnitude is bounded by one, so the current magnitude check does not catch the aliasing.

### 9.2 Required v1 adequacy guard

If v1 retains exactly 240 samples:
- compute a conservative phase-variation bound for sin/cos/tan argument ASTs;
- reject a graph when the phase change per interval exceeds the approved threshold;
- estimate curvature/linear interpolation error for non-trigonometric functions;
- check steep rational/exponential behavior near domain boundaries;
- return SAMPLING_UNVERIFIED or SAMPLING_BUDGET_EXCEEDED if adequacy cannot be proven;
- do not display an under-sampled graph as correct.

A candidate phase condition is to require the maximum argument change per sample interval to remain below π/8 for trigonometric curves (approximately 16 samples per full cycle). This is a conservative design candidate, not a measured visual SLO; verify it at the actual SVG viewport and device matrix.

### 9.3 Adaptive sampling v2

A later adaptive sampler may:
1. begin with a coarse grid;
2. evaluate midpoint and quarter points;
3. estimate screen-space deviation from a straight segment;
4. use derivative/phase bounds to catch aliasing that midpoint checks can miss;
5. subdivide only where the error bound exceeds the approved pixel tolerance;
6. stop at a hard maximum sample count;
7. return SAMPLING_BUDGET_EXCEEDED if the target cannot be met.

A screen-space error target must be measured against the actual board viewport. Do not choose an arbitrary point count or pixel threshold before browser tests.

### 9.4 Cases fixed 240 must distinguish

- sin(x) on [-5,5]: low phase change per interval;
- sin(10*x) on [-5,5]: near the proposed adequacy boundary;
- sin(100*x) on [-5,5]: severe under-sampling;
- x^2 on [-5,5]: smooth polynomial;
- sqrt(x) on [0,5]: endpoint curvature;
- 1/(x-5.0001) on [-5,5]: steep but continuous near endpoint;
- exp(x) on [-5,5]: smooth and bounded;
- x^9 on [-1,1]: steep near endpoints but within output range.

The domain analyzer and sampling-adequacy analyzer are separate gates: a function may be continuous but still not adequately sampled.

## 10. Resource benchmark protocol

No CPU/RSS numbers are claimed by this batch. Measure before setting limits.

### 10.1 Baseline environments

1. Render-equivalent Linux, exact Python patch, base requirements only.
2. Same environment with NumPy only.
3. Same environment with SymPy only.
4. Same environment with the minimal graph dependency group.
5. Same environment with full science-core only as a comparison, not as the default design.

### 10.2 Measurements

Record:
- cold API import time;
- incremental import time for NumPy/SymPy;
- baseline and peak resident memory;
- graph parse/domain-proof time;
- sample evaluation time;
- root/feature extraction time;
- output validation time;
- serialization bytes;
- total graph handler wall and CPU time;
- p50/p95/p99;
- concurrent graph requests 1/2/3;
- health endpoint latency while graph work is running;
- memory after repeated graph calls and after garbage collection.

Use actual Render-like constraints where possible: 512 MB memory and 0.1 CPU. A local unconstrained laptop result is not a Render benchmark.

### 10.3 Workload set

Use real expressions and oracle-checked results:
- x^2;
- x^2-4;
- (x-1)^2-0.0001;
- sin(x);
- sin(10*x);
- sin(100*x);
- exp(x) within a safe domain;
- sqrt(x) on [0,5];
- log(x) on [0.1,5];
- rational functions with proven non-zero denominator;
- narrow interval x^2 on [-0.001,0.001].

Domain-invalid expressions remain in the safety suite but are rejected before sampling.

### 10.4 Acceptance measurements

- baseline + graph dependency memory fits the service with explicit headroom;
- one graph request does not cause OOM/restart;
- health requests remain responsive during graph execution;
- concurrency does not exceed the approved limit;
- all operations finish before the measured deadline;
- sampling adequacy and mathematical oracle pass;
- memory does not grow monotonically across repeated graph requests;
- overload returns a controlled capacity response, not process exhaustion.

The actual numeric limits must be recorded in a separate benchmark report; this architecture document does not invent them.

## 11. Execution option comparison

| Option | Free Render fit | Resource isolation | Correctness/control | Recommendation |
|---|---|---|---|---|
| NumPy/SymPy in API process | possible only if dependencies fit | weak; shares API 512 MB/0.1 CPU | current code needs added budgets and fail-closed checks | benchmark, do not assume |
| Minimal stdlib graph in API | strongest base-runtime fit | same process, but lower dependency overhead | requires custom oracle-proven implementation | preferred prototype candidate |
| Browser-native AST evaluation + SVG | reduces server compute | client-local; device varies | must use validated AST and cross-runtime oracle | investigate as optional primary path |
| Separate Render Background Worker | not available on Free plan | good on supported paid plan | best for heavy isolated work | not a $0 Render option |
| FastAPI BackgroundTasks | technically runs in web process | no durable isolation; restart/spin-down risk | unsuitable for long-running graph jobs | reject as worker substitute |
| Child process inside Free web service | possible but shares plan resources | process boundary only, not service isolation | hard timeout possible with OS controls; memory/startup cost | only if measured and justified |

## 12. Rate-limit versus compute-budget distinction

Current per-user/IP lesson limits are useful abuse controls, but they are not a resource scheduler.

A future GraphCapability policy should add:
- maximum AST size/depth;
- maximum interval-proof operations;
- maximum polynomial degree/coefficient bit length;
- fixed/adaptive sample cap;
- maximum feature/state count;
- output byte cap;
- graph concurrency limit;
- queue wait deadline;
- execution deadline;
- per-user graph complexity budget if the product requires one.

The existing Supabase rate limit remains the cross-request frequency control. Do not replace it with an in-process counter.

## 13. Recommended $0 architecture sequence

1. Keep graph disabled in any environment where validator or executor dependencies are unavailable.
2. Finish the dependency-independent parser/domain proof and independent scalar oracle.
3. Prototype a standard-library graph path with 240 full-precision samples and exact polynomial features for supported degree.
4. Benchmark it against current NumPy/SymPy implementation using the same correctness corpus.
5. If standard-library performance/coverage is insufficient, test only NumPy+SymPy as a minimal graph dependency group.
6. Add process-local graph admission control and a measured deadline.
7. Add sampling adequacy guard; do not return high-frequency under-sampled curves.
8. Use native SVG in the browser.
9. If workloads exceed the free web service budget, return explicit unavailable/progress status; do not claim a free Render worker exists.
10. Reconsider a dedicated worker only when a genuinely available and cost-approved compute service is selected.

## 14. Priority findings

| ID | Severity | Finding |
|---|---|---|
| RES438-01 | CRITICAL | Render Free cannot provide a separate background worker service; a worker is not a $0 Render architecture option. |
| RES438-02 | HIGH | Current graph execution has no per-capability concurrency limit, timeout, cancellation or resource budget. |
| RES438-03 | HIGH | 240 uniform samples severely under-sample accepted high-frequency functions such as sin(100*x) on [-5,5]. |
| RES438-04 | HIGH | Installing the full science-core group for graph would include packages not required by the graph handler. |
| RES438-05 | HIGH | Free service has 512 MB RAM and 0.1 CPU; exact package import and peak graph memory are unmeasured. |
| RES438-06 | MEDIUM | Rate limits control request frequency but do not prevent simultaneous graph work. |
| RES438-07 | MEDIUM | run_in_threadpool avoids direct event-loop blocking but does not impose graph CPU/memory limits or terminate a timed-out thread. |
| RES438-08 | MEDIUM | BackgroundTasks/child processes inside the free web service are not durable isolated workers. |
| RES438-09 | MEDIUM | No sampling-adequacy gate exists for steep, high-curvature or high-frequency graphs. |

## 15. Acceptance gates

- [ ] Render Free constraints are reflected accurately in architecture and no free worker is assumed.
- [ ] Base API and graph dependency memory/CPU are measured on Render-equivalent runtime.
- [ ] Graph dependency group, if needed, contains only direct graph requirements.
- [ ] A standard-library graph prototype is compared with NumPy/SymPy using the same oracle corpus.
- [ ] Every graph request has bounded parser, domain, polynomial, sample, output and execution budgets.
- [ ] Graph concurrency is explicitly limited and overload fails safely.
- [ ] No thread timeout is misrepresented as hard cancellation.
- [ ] 240-point v1 has a sampling-adequacy proof/guard.
- [ ] Adaptive sampling has a maximum sample cap and explicit failure status.
- [ ] Browser-local computation never evaluates raw learner text.
- [ ] No dedicated worker is claimed until an actual deployable, cost-approved service exists.
- [ ] No source, tests, dependencies, worker, CI, Render service, database, PR, merge or deployment changed.

## 16. Status and next batch

A dedicated Render graph worker is not available on the Free plan. The practical $0 choices are a measured, bounded in-process capability, a dependency-light graph engine, or browser-local computation with a validated AST. Current 240-point sampling is not adequate for every accepted expression and must gain a sampling guard.

**Next Batch 439 — D-01 Graph Performance Benchmark Protocol, Cold/Warm Import Cost and Concurrency Admission Thresholds.**

- Define a reproducible benchmark harness for baseline API, graph imports, parser, domain proof, sample evaluation and full graph output.
- Define cold/warm and concurrency measurement without adding paid services or production deployment.
- Specify CPU/RSS instrumentation and Render-equivalent resource constraints.
- Derive an evidence-based concurrency/admission threshold and sampling budget from measured results.
- Documentation-only; no benchmark execution, source, tests, dependencies, worker, CI or deployment changes.
