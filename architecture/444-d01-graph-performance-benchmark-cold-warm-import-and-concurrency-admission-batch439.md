# D-01 Graph Performance Benchmark Protocol, Cold/Warm Import Cost and Concurrency Admission Thresholds — Batch 439

**Document ID:** MINDLOOM-ARCH-444  
**Research batch:** 439  
**Status:** IN_RESEARCH / DRAFT — reproducible benchmark and admission protocol; no benchmark executed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 438–443  
**Decision:** Performance thresholds and graph concurrency PENDING measured evidence

---

## 1. Executive result

The graph workload is small in sample count but not yet measured on the actual deployment envelope. The graph handler uses 240 samples by default, imports NumPy/SymPy lazily, performs symbolic root/feature work, and runs inside the API request threadpool. Render Free reports 512 MB RAM and 0.1 CPU; no graph-specific memory, CPU or concurrency budget currently exists.

A valid performance claim must measure the same graph output that passes the independent correctness corpus. Faster but under-sampled, unverified or silently degraded graphs do not count as successful results.

This batch defines a reproducible benchmark protocol that separates:
- platform cold start;
- API process startup/import;
- graph dependency cold import;
- first graph execution;
- warm graph execution;
- domain-proof time;
- numerical sample time;
- feature/root time;
- output validation/serialization;
- API request overhead;
- concurrency and memory pressure.

No benchmark has been run and no numerical latency/memory threshold is claimed.

## 2. Benchmark scope and exact source path

Application source baseline: main 9fc8cbb210a758fcd88481487e007f64ad81f6ac.

The benchmark must cover the actual path:

1. API request validation and shared rate-limit check;
2. Starlette run_in_threadpool for _create_lesson;
3. QuestionRouter route;
4. TaskPlanner plan;
5. ExecutionOrchestrator plan validation;
6. EngineRegistry.execute;
7. lazy graph_lesson import;
8. graph_spec parse/domain/sample/features;
9. EngineOutputValidator;
10. graph result serialization and lesson assembly.

The first benchmark stage should bypass live Supabase and AI providers to isolate graph runtime cost. A separate end-to-end stage may use deterministic local stubs. Live provider latency is not part of the graph engine benchmark.

## 3. Benchmark phases

| Phase | Process state | What is timed |
|---|---|---|
| B0 | fresh process | Python interpreter start and baseline API import |
| B1 | fresh process | import graph_spec / graph_lesson and dependency initialization |
| B2 | fresh process | first graph request including lazy import |
| B3 | warm process | graph parse + domain proof |
| B4 | warm process | 240-point numerical sampling |
| B5 | warm process | root/vertex/intercept extraction |
| B6 | warm process | output validation and canonical serialization |
| B7 | warm process | full ExecutionOrchestrator graph path |
| B8 | warm process | API lesson pipeline with deterministic AI/provider stub |
| B9 | concurrent | 1/2/3 simultaneous graph requests and health request responsiveness |
| B10 | constrained | same workload under 512 MB memory and 0.1 CPU simulation |
| B11 | repeated | repeated warm calls, RSS high-water and memory-growth checks |

Report each phase separately. Do not combine provider/network time with graph computation and then attribute the result to SymPy/NumPy.

## 4. Cold-start dimensions

There are three different cold-start events:

### 4.1 Render platform cold start
- Free web service spins down after 15 minutes without inbound traffic.
- The next request triggers service spin-up, which Render says takes about one minute.
- This is platform time, not graph import or compute time.

### 4.2 Python process/API startup
- Uvicorn starts and imports api.index.
- API imports AIEngine, VoiceEngine and orchestration modules.
- Optional graph packages are not necessarily imported at this stage.

### 4.3 Graph capability cold import
- EngineRegistry graph handler lazily imports graph_lesson.
- graph_lesson imports graph_spec.
- graph_spec imports NumPy and SymPy.
- The first graph request pays this import cost if the modules are not already loaded.

Benchmark:
- eager graph dependency import at API startup;
- current lazy import on first graph request;
- optional graph group absent;
- minimal NumPy/SymPy group present;
- standard-library graph prototype if built in a later implementation batch.

Do not prewarm graph dependencies before measuring the current lazy path. The purpose is to distinguish startup cost from first-use cost.

## 5. Reproducible workload corpus

Use the real GraphEngine and the reviewed Graph v1 correctness corpus. Each performance run must pass the corresponding correctness checks.

### 5.1 Valid low-complexity workload
- x^2 over [-5,5];
- 2*x+1 over [-5,5];
- sin(x) over [-5,5];
- 1/(x^2+1) over [-5,5];
- sqrt(x) over [0,5];
- log(x) over [0.1,5].

### 5.2 Valid boundary workload
- x^2 over [-0.001,0.001];
- 0.00001*x over [-5,5];
- quartic with four known real roots;
- repeated-root quadratic;
- safe high-curvature function within the approved domain/output limits.

### 5.3 Rejected workload
- tan(x) over [-5,5];
- 1/(x-0.1) over [-5,5];
- sqrt(x) over [-5,5];
- log(x) over [-5,5];
- exp(x) over an interval that exceeds the output bound;
- expression over AST/depth/operation budget.

Rejected requests must be benchmarked for bounded rejection cost. They must not proceed into full sample generation after domain proof has failed.

### 5.4 Sampling adequacy workload
- sin(10*x) over [-5,5];
- sin(100*x) over [-5,5];
- x^9 over [-1,1];
- 1/(x-5.0001) over [-5,5].

The expected outcome may be a sampling-unverified rejection. Do not score an under-sampled curve as a performance success.

## 6. Dependency comparison matrix

Run the same workload in clean isolated environments:

| Environment | Installed set | Purpose |
|---|---|---|
| E0 | requirements.txt only | exact current Render base |
| E1 | E0 + NumPy | import/runtime delta |
| E2 | E0 + SymPy | import/runtime delta |
| E3 | E0 + NumPy + SymPy | minimal existing graph dependencies |
| E4 | E0 + full science-core | comparison only; identifies cost of unrelated packages |
| E5 | E0 with a standard-library graph prototype | future dependency-light comparison |

Do not infer that E4 is necessary for graph just because the current optional group bundles six packages. The inspected graph code directly imports NumPy and SymPy.

For every environment record:
- exact Python patch;
- OS/architecture;
- pip version;
- direct requirements;
- installed distribution versions;
- import success/failure;
- dependency group digest.

## 7. Instrumentation protocol

### 7.1 Wall and CPU time

Use Python standard-library clocks:
- time.perf_counter_ns() for elapsed wall time;
- time.process_time_ns() for total process CPU time;
- time.thread_time_ns() for the current benchmark thread's CPU time where available.

Measure:
- total graph request;
- parse/domain;
- sample generation;
- feature/root extraction;
- validator;
- serialization;
- queue wait and semaphore acquisition if added.

Record nanosecond readings as integers in the raw artifact, then report milliseconds.

### 7.2 Memory

For Render-equivalent Linux:
- capture /proc/self/status VmRSS and VmHWM;
- use resource.getrusage(RUSAGE_SELF).ru_maxrss in isolated child processes;
- normalize units explicitly (Linux ru_maxrss is reported in KiB);
- measure fresh-process baseline, post-import and peak graph execution.

tracemalloc may be used as a supplementary Python-heap diagnostic, but it does not account for all native allocations made by NumPy/SymPy. It must not be presented as total process RSS.

For cross-platform tests:
- report RSS only where a reliable platform-specific source is available;
- do not compare Windows tracemalloc numbers to Linux RSS as if they were equivalent.

### 7.3 Process isolation

Use a fresh subprocess for cold import and peak-memory cases. This prevents previously imported modules and allocator caches from contaminating the baseline.

The child process should emit a small structured receipt:
- Python/platform;
- dependency versions;
- import timings;
- per-stage timings;
- peak RSS;
- graph correctness status;
- output digest.

No learner secrets or provider tokens are included.

## 8. Resource-constrained simulation

The Render Free service envelope reported by Render is 512 MB RAM and 0.1 CPU. Where the CI runner supports cgroups/containers, run a benchmark container with:
- memory cap 512 MiB;
- CPU quota 0.1 CPU;
- one Uvicorn process;
- the exact Render Python patch and requirements.

A constrained container is a simulation, not proof of identical Render scheduling/network behavior. A staging deployment would be needed for exact platform measurement, but no deployment is authorized by this batch.

Do not run memory/CPU stress tests against the user's live production service.

## 9. Concurrency measurement

Run graph concurrency levels:
- C1: one graph request;
- C2: two simultaneous graph requests;
- C3: three simultaneous graph requests.

For each:
- record wall/CPU per graph;
- record total throughput;
- capture peak RSS;
- capture health endpoint p50/p95 while graph work is running;
- capture API threadpool wait;
- capture rate-limit decisions;
- count timeouts, capacity responses and OOM/restart events.

The current guest quota is 3 lesson requests/minute and authenticated quota is 6/minute. These quotas permit a burst and do not guarantee graph concurrency=1.

A graph-specific admission gate should be tested independently of the shared rate limiter.

## 10. Concurrency threshold derivation

Do not set max_graph_concurrency by intuition.

Let:
- M_limit = service memory limit;
- M_base = peak API RSS with no graph request;
- M_job = measured incremental peak RSS for one graph job;
- M_reserve = measured headroom for framework, provider clients, other requests and allocator variability;
- C_cpu = maximum concurrency meeting the approved CPU/latency target;
- C_mem = floor((M_limit - M_base - M_reserve) / M_job).

Then:

[
C_{max} = max(1, min(C_{mem}, C_{cpu}, C_{policy}))
]

This is a planning equation, not an already measured value. If the numerator is <=0 or one graph job cannot fit with reserve, graph execution is unavailable in that environment.

On a 0.1 CPU service, concurrent CPU-bound work may only time-slice and increase latency. More threads do not create more CPU capacity.

Initial candidate for measurement: C=1. Promote C=2 or C=3 only if measured memory, p95 latency, health responsiveness and correctness all pass.

## 11. Deadline and admission policy

The future runtime should expose:
- max concurrent graph jobs;
- queue/admission wait deadline;
- execution deadline;
- maximum AST operations;
- maximum interval-proof operations;
- maximum sample count;
- maximum output bytes.

Behavior:
- if semaphore is acquired immediately, run within the deadline;
- if the short admission window expires, return CAPACITY_EXHAUSTED;
- if the execution deadline is exceeded, return TIME_BUDGET_EXCEEDED;
- do not start a second attempt while a non-cancellable first attempt is still running;
- always release the admission token in a finally block;
- include Retry-After only when derived from an actual bounded queue/retry policy.

A Future timeout is not hard cancellation of a running Python thread. If hard cancellation is required for a non-cooperative library call, benchmark a subprocess boundary separately.

## 12. Sampling budget measurement

For fixed 240 v1:
- measure per-sample evaluation cost;
- measure phase/curvature adequacy;
- reject when the graph cannot meet the approved visual error budget.

For adaptive v2:
- measure additional samples required by each workload;
- record sample count distribution;
- record max refinement depth;
- record time per refinement;
- record output bytes;
- stop at a hard sample cap;
- return SAMPLING_BUDGET_EXCEEDED if the cap is reached.

Do not set the adaptive maximum sample count until the 512 MB / 0.1 CPU workload and browser payload size are measured.

## 13. Cold/warm statistical protocol

Report raw observations and sample count.

Recommended reporting:
- cold API startup and graph import: independent fresh-process runs;
- first graph request: fresh process for each run;
- warm graph request: pre-import, fixed warm-up, then repeated measurements;
- concurrency: repeated batches at each concurrency level;
- p50/p95/p99 only when sample count supports meaningful quantile estimation;
- confidence intervals or bootstrap ranges for reported quantiles;
- outliers retained and classified rather than silently discarded.

A short PR smoke can check functional budgets, but it should not claim statistically stable p99. A controlled benchmark lane should use enough repetitions to narrow the p95 confidence interval to the predeclared target.

## 14. Acceptance criteria for benchmark evidence

A benchmark report is accepted only if:
- source commit and dependency inventory are pinned;
- each successful graph passes the independent oracle;
- rejected inputs fail before expensive sampling where possible;
- cold and warm phases are separated;
- CPU and RSS are measured separately;
- native extension memory is included;
- Render-equivalent CPU/memory limits are applied;
- concurrency 1/2/3 results are recorded;
- health responsiveness is measured under graph load;
- sampling adequacy is included;
- raw result artifact and analysis script are versioned;
- no live production secrets/provider calls are used.

## 15. Threshold decision rules

After benchmark:
- choose the smallest concurrency that meets user experience and throughput requirements;
- reserve measured memory headroom;
- use one graph at a time if concurrent work violates CPU or health latency;
- use a dependency-light graph engine if SymPy/NumPy cold memory or compute cost is too high;
- disable graph in base-only environment if the required validator/executor is absent;
- reject high-frequency/under-resolved functions rather than returning false geometry;
- move to a dedicated worker only when a cost-approved worker service exists.

No target latency, RSS maximum or sample cap is approved in this document.

## 16. Priority findings

| ID | Severity | Finding |
|---|---|---|
| BENCH439-01 | HIGH | No reproducible cold/warm graph performance or peak-RSS evidence exists. |
| BENCH439-02 | HIGH | No graph concurrency threshold is derived from the 512 MB / 0.1 CPU service envelope. |
| BENCH439-03 | HIGH | First graph request includes lazy NumPy/SymPy import cost after Render cold start. |
| BENCH439-04 | MEDIUM | Existing rate quotas do not establish per-graph admission or concurrency limits. |
| BENCH439-05 | MEDIUM | tracemalloc alone would under-report native NumPy/SymPy memory. |
| BENCH439-06 | MEDIUM | Performance results are meaningless unless the same graph output passes correctness and sampling checks. |

## 17. Acceptance gates

- [ ] Cold API startup, graph import, first graph and warm graph costs are measured separately.
- [ ] Baseline, NumPy-only, SymPy-only, minimal graph and full science-core environments are compared.
- [ ] Peak process RSS includes native allocations.
- [ ] Render-equivalent 512 MiB / 0.1 CPU simulation is run where supported.
- [ ] Concurrency 1/2/3 and health responsiveness are measured.
- [ ] Max graph concurrency is derived from measured memory/CPU/latency, not guessed.
- [ ] Admission wait and execution deadlines are explicit.
- [ ] Thread timeout is not misrepresented as cancellation.
- [ ] Sampling adequacy and adaptive sample budget are measured.
- [ ] No performance claim is made from an output that fails the independent correctness oracle.
- [ ] No benchmark, source, tests, dependencies, worker, CI, Render service, database, PR, merge or deployment changed.

## 18. Status and next batch

No performance numbers have been measured. The next step is to formalize the benchmark harness and artifact schema so a later approved run can derive concurrency, memory and sampling thresholds reproducibly.

**Next Batch 440 — D-01 Graph Benchmark Artifact Schema, Reproducibility Hashes and CI Evidence Integration.**

- Define machine-readable benchmark result schema and run identity.
- Bind source commit, Python patch, OS, dependencies, corpus, graph contract and raw measurements.
- Define CI artifact retention and compare-only regression policy without flaky hard thresholds.
- Separate PR smoke, scheduled benchmark and Render-equivalent constrained run.
- Documentation-only; no benchmark execution, source, tests, dependencies, CI or deployment changes.
