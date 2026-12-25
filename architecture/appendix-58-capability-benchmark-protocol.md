# Supplemental Appendix — 58-Capability Benchmark Protocol and Evidence Capture

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Document ID:** MINDLOOM-58-BENCHMARK-PROTOCOL  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — protocol design only; no benchmarks executed  
**Scope:** reproducible per-capability CPU, memory, latency, throughput, output-size, cancellation and dependency-readiness evidence.  
**Change type:** Documentation only. No benchmark harness, tests, application code, dependency, database, merge or deployment changed.

---

## 0. Purpose and non-claims

The 58-capability source inventory establishes handler-level limits and risks. It does not establish measured CPU/RSS/latency or production capacity.

This protocol defines how to collect those measurements without:
- inventing resource budgets;
- benchmarking on a live production service;
- using thread cancellation as proof of termination;
- mixing dependency import/model-load cost with steady-state execution;
- measuring only successful average latency;
- ignoring output serialization and response-size amplification.

**Current state:** no per-capability CPU/RSS/p50/p95/p99/cold/warm/concurrency/cancellation benchmark was executed in this audit. All numeric budgets remain UNKNOWN.

---

## 1. Benchmark environment contract

Every benchmark run must record an immutable environment descriptor:

| Field | Required evidence |
|---|---|
| environment_id | stable ID for one benchmark environment |
| source_commit | exact Git commit SHA |
| handler_digest | SHA-256 of handler source/module set |
| schema_version | input/output schema version |
| capability_version | registered capability version |
| python_version | exact interpreter version |
| OS/runtime | OS image digest, libc, architecture |
| CPU | model/architecture, assigned CPU quota and cpuset |
| memory | cgroup/service memory limit and swap policy |
| process model | API process, subprocess, worker count, concurrency |
| dependency_lock | exact installed package versions and hashes |
| model/mechanism | model file hash or chemistry mechanism version |
| service_plan | target compute plan and instance count |
| deployment_digest | image/build identifier |
| clock | UTC timestamp and monotonic clock source |

Do not compare measurements from different Python versions, package versions, OS images or compute plans as if they were the same benchmark.

For Render, the Dashboard exposes service-level CPU and memory metrics; response latency percentile graphs are plan-dependent. These metrics are useful for service-level correlation, not per-capability isolation:
- [Render Service Metrics](https://render.com/docs/service-metrics)
- [Render Compute Plans](https://render.com/docs/compute-plans)

The Render workspace connected in this session is not the MindLoom deployment workspace, so no live target metrics or service plan were inspected. Target environment values remain UNKNOWN.

---

## 2. Per-capability input test matrix

Every capability must have an immutable, versioned case set. Do not use only the common success-matrix input.

Required case classes:

1. **Typical:** representative valid input from a real domain use case, synthetic and non-sensitive.
2. **Smallest valid:** minimum valid structure/length/value.
3. **Largest valid:** exact declared maximum after all aggregate constraints.
4. **Near-boundary:** just below/at/just above each accepted boundary.
5. **Pathological valid:** syntactically valid input designed to maximize algorithmic work or output size.
6. **Invalid small:** malformed but small input; measures validation cost and failure behavior.
7. **Invalid oversized:** beyond each limit; must be rejected before expensive parsing/allocation.
8. **Dependency unavailable:** missing package/model/mechanism; must fail with stable status and bounded work.
9. **Output amplification:** small input designed to create large output (e.g. sparse categorical crosstab).
10. **Cancellation:** long-running case with cancellation requested while executing.

Capability-specific high-risk cases:

| Capability | Adversarial/maximum case to measure |
|---|---|
| statistics:hypothesis_test | maximum groups × per-group values; do not run 10M observation case until isolated and aggregate cap is approved |
| sociology_anthropology:categorical_crosstab | sparse 10K-record case with high unique row×column cardinality; measure dense output amplification |
| biology:dna_sequence_analysis | 2M-base sequence; measure all derived full-length strings and serialized output |
| statistics:frequency_table | 100K distinct values; measure row count and JSON bytes |
| statistics:descriptive_statistics | 100K unique values; measure sorting and mode-list output |
| chemistry:molecule_analysis | high-branching/high-atom valid SMILES and malformed 10K-character strings |
| chemistry:reaction_balance | maximum species count, nested groups, large multipliers, underdetermined system and ChemPy/SymPy parity |
| chemistry:chemical_equilibrium | maximum allowed composition length/species and solver non-convergence |
| computer_science:python_static_analysis | 100K source characters, 20K AST nodes, high call-node findings, nested AST |
| english:text_profile | 20K chars, repeated cold model loads, model unavailable and invalid model name |
| geography:spherical_polygon_area | 10K vertices, antimeridian, polar, self-intersection and degenerate ring |
| ict:base_conversion | 4,096-character hex input and maximum decimal output |
| political_science:dhondt_seat_allocation | 100 parties × 10K seats; output has 10K allocation rows |
| psychology:cronbach_alpha | 10K respondents × 200 items (2M cells) |
| sociology_anthropology:gini_coefficient | 100K values with high magnitude and skew |
| voice generation | 12K-character narration, maximum chunk count, provider timeout and maximum audio output |
| PDF/RAG ingestion | maximum bytes/pages/extracted characters and image-only pages |

**Safety:** pathological valid cases must first run in an isolated staging worker with conservative OS limits. Do not submit a 10M-value or 100M-cell case to the shared API process.

---

## 3. Measurement definitions

Record separate metrics; do not collapse them into one “speed” number.

### 3.1 Time

- queue_wait_ns: time waiting for worker/admission.
- cold_import_ns: dependency import/native loader time.
- model_load_ns: model/mechanism initialization time.
- execution_wall_ns: handler start to handler finish.
- execution_cpu_user_ns: process user CPU time.
- execution_cpu_system_ns: process system CPU time.
- serialization_wall_ns: output validation + JSON serialization.
- total_request_wall_ns: ingress to response completion.
- cancellation_to_exit_ns: cancellation request to confirmed worker process exit.

Use a monotonic high-resolution clock (for example perf_counter_ns). Report cold and warm separately.

### 3.2 Memory

Record:
- baseline RSS before the task;
- peak RSS during the task;
- peak cgroup memory;
- memory delta above baseline;
- Python allocation diagnostics when useful;
- native allocation evidence where available;
- OOM/kill events.

On Linux cgroup v2:
- memory.peak records peak cgroup memory;
- memory.events exposes high/max/oom/oom_kill counters;
- cpu.stat reports usage_usec/user_usec/system_usec and CPU throttling counters.

References:
- [Linux cgroup v2 documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [Python resource module](https://docs.python.org/3/library/resource.html)

Python resource.getrusage exposes user/system CPU time and ru_maxrss, but platform-specific units and process scope must be recorded. Do not assume ru_maxrss is bytes on every OS.

### 3.3 Output and amplification

Record separately:
- handler_result_bytes (canonical JSON serialization);
- HTTP_response_bytes;
- base64_encoded_bytes, if used;
- DB_persisted_bytes;
- output_item_count;
- output_row_count;
- largest_string_bytes.

A handler can be computationally cheap but unsafe because it emits a huge output. Categorical crosstab, frequency_table, descriptive modes, DNA sequence output and voice base64 are examples.

### 3.4 Concurrency and service behavior

Record:
- active workers;
- queued jobs;
- max in-flight tasks;
- throughput requests/second;
- p50/p95/p99 queue wait and total latency;
- error/timeout/cancel rate;
- CPU throttled time;
- memory high/OOM events;
- instance restarts.

Render service metrics are aggregate service metrics. Add application-level capability labels and structured run IDs to logs so individual capability runs can be correlated with service CPU/memory graphs. Do not treat a service-level graph as a per-capability profile.

---

## 4. Isolation and cancellation protocol

### 4.1 One benchmark case per supervised process

For heavy or native operations:
1. parent process validates request envelope and creates a unique run ID;
2. parent launches one child worker process with a bounded input payload;
3. child loads only the required dependency;
4. parent measures CPU/RSS/wall/output;
5. on timeout/cancel, parent sends graceful termination;
6. after a short configured grace period, parent kills the entire child process group;
7. parent waits for process exit and confirms no child remains;
8. result is marked terminated only after exit is observed.

A thread Future cancellation or asyncio task cancellation is not proof that native code stopped. VoiceEngine and other thread-based paths must not be used as hard-cancellation evidence.

### 4.2 OS limits

Where supported, use:
- cgroup memory.max and memory.peak;
- cgroup CPU quota and cpu.stat;
- RLIMIT_CPU for process CPU time;
- RLIMIT_FSIZE for file output;
- RLIMIT_NOFILE for descriptor count;
- process-group termination;
- bounded temporary directory and filesystem quota.

Do not assume a managed hosting service permits creating arbitrary nested cgroups. If the target platform cannot enforce a hard per-job boundary, keep high-risk native capabilities disabled or use a separate supported worker service.

### 4.3 Cancellation proof

A cancellation test passes only if:
- worker PID is observed exited;
- process group has no remaining descendants;
- resource use returns to baseline envelope;
- no result is committed after cancellation;
- retry behavior is deterministic and idempotent;
- cancellation state is visible in audit logs.

---

## 5. Repetition and statistical reporting

- Run a warm-up phase separately; never mix warm-up/import/model-load samples into steady-state percentiles.
- Record every sample, not only aggregate numbers.
- Report median, p90, p95, p99, min/max and sample count.
- Use enough repetitions for the percentile being reported; p99 from a handful of samples is not meaningful.
- Report confidence intervals or explicitly label percentiles as low-confidence when the sample count is small.
- Repeat the benchmark in a clean process for cold-start measurements.
- Repeat on at least two clean deployments of the same image to detect environmental drift.
- Do not discard slow samples unless a documented infrastructure fault invalidates them; preserve them with an exclusion reason.

---

## 6. Proposed benchmark record schema

Each result should be one JSONL record with these fields:

```json
{
  "run_id": "uuid",
  "case_id": "stable-case-id",
  "capability_id": "subject:capability",
  "capability_version": "1.0.0",
  "schema_version": "v1",
  "source_commit": "git-sha",
  "handler_digest": "sha256",
  "environment_id": "immutable-env-id",
  "python_version": "exact-version",
  "os_image_digest": "sha256",
  "cpu_limit": "recorded-value",
  "memory_limit_bytes": 0,
  "dependency_versions": {},
  "cold_or_warm": "cold",
  "cache_hit": false,
  "concurrency": 1,
  "input_case_id": "stable-case-id",
  "input_bytes": 0,
  "queue_wait_ns": 0,
  "cold_import_ns": 0,
  "model_load_ns": 0,
  "execution_wall_ns": 0,
  "execution_cpu_user_ns": 0,
  "execution_cpu_system_ns": 0,
  "peak_rss_bytes": 0,
  "cgroup_memory_peak_bytes": 0,
  "serialization_wall_ns": 0,
  "handler_result_bytes": 0,
  "http_response_bytes": 0,
  "output_item_count": 0,
  "status": "success",
  "error_code": null,
  "timeout_requested": false,
  "termination_confirmed": null,
  "oom_events": 0,
  "cpu_throttled_usec": 0,
  "started_at": "UTC timestamp",
  "finished_at": "UTC timestamp"
}
```

The example is a schema illustration, not benchmark data. Numeric zeros above are placeholders, not measured budgets.

Never store real learner content or access tokens in benchmark JSONL. Store a synthetic case ID and input digest; keep the fixture corpus in an access-controlled test artifact.

---

## 7. Benchmark execution sequence

### Phase A — safe static preflight

Before running expensive cases:
- confirm all input/aggregate/output caps;
- identify any unbounded list, matrix, parser or model-loading path;
- disable or isolate P0 cases;
- verify exact dependency import and version;
- verify model/mechanism checksum;
- verify output schema and response-size caps.

### Phase B — deterministic scalar capabilities

Run O(1) formula/conversion capabilities first:
- typical;
- zero/boundary/sign;
- precision;
- overflow/underflow;
- output serialization.

This establishes baseline measurement instrumentation without stressing the service.

### Phase C — bounded collection capabilities

Run list/matrix/text capabilities with progressively increasing input sizes:
- 1%, 10%, 25%, 50%, 75%, 100% of approved limit;
- one high-cardinality/output-amplifying case;
- one malformed/oversized case.

Do not choose the 100% bound until the aggregate schema and output caps are approved.

### Phase D — native/scientific capabilities

Run RDKit, Cantera, SymPy and SciPy cases in supervised isolated processes. Include dependency cold load, warm repeated operation, pathological valid input, parser failure and hard timeout. No native operation is admitted based only on a thread timeout.

### Phase E — voice and ingestion

Measure:
- TTS provider latency and audio duration;
- model download/load time separately;
- chunk count and bytes;
- word-boundary coverage ratio;
- exact vs estimated timing ratio;
- base64/JSON amplification;
- PDF bytes/pages/extracted text;
- OCR page rasterization and OCR worker resource profile.

### Phase F — bounded concurrency

After single-job profiles exist:
- test concurrency 1, then small bounded levels;
- measure queue wait, throughput, p95/p99, CPU throttling and memory peak;
- increase only while headroom and failure rate remain within approved budgets;
- stop immediately on OOM, sustained throttling or queue growth.

### Phase G — system load ramp

The broader 100→500→1,000→5,000→10,000-user capacity ambition is a separate system-level load test, not a capability microbenchmark. Do not attempt 10,000 concurrent requests on a free-tier production service. Use a staging environment with a declared compute budget, rate limits, synthetic traffic and a rollback/stop condition.

---

## 8. Deriving Runtime Admission budgets

No fixed numeric budgets are assigned in this document.

After measurements, each capability manifest should receive:
- max_input_bytes;
- max_items / max_total_items;
- max_ast_nodes / max_depth where applicable;
- max_native_atoms/species/vertices where applicable;
- max_output_bytes;
- max_cpu_ms;
- max_wall_ms;
- max_peak_memory_bytes;
- max_concurrency;
- execution_class A–E;
- worker_pool;
- cancellation_policy;
- dependency_readiness_policy;
- oracle_status and required evidence version.

Derivation:
1. choose a representative target plan and exact image;
2. measure maximum valid and pathological valid cases;
3. establish p95/p99 and peak resource values;
4. add explicit operational headroom for shared API overhead and concurrent tasks;
5. set limits below the service's hard CPU/memory/response constraints;
6. load-test the combined workload;
7. review each budget after dependency/image changes.

Do not simply multiply a single-run p95 by concurrency. Native memory peaks, caches, imports and output buffers can overlap nonlinearly.

---

## 9. Runtime Admission linkage

The benchmark result feeds the existing ExecutionContext/ResourceBudget contract:
- pre-admission checks the capability's approved input and dependency state;
- resource reservation uses measured worst-case envelopes, not guessed costs;
- heavy native work is routed to an isolated worker;
- output is validated and byte-capped before persistence/response;
- cancellation confirms worker termination;
- retries require idempotency;
- circuit breakers disable a capability when readiness or resource SLOs fail.

The benchmark does not independently prove correctness. Oracle verification and resource verification are separate gates.

---

## 10. Immediate P0 benchmark order

1. sociology_anthropology:categorical_crosstab — prove dense output amplification, then cap/sparsify before stress test.
2. statistics:hypothesis_test — calculate aggregate item count; do not execute the 10M theoretical maximum until isolated and capped.
3. biology:dna_sequence_analysis — measure 2M-base string-copy and serialized response amplification.
4. chemistry:molecule_analysis — RDKit parser/canonicalization native resource profile.
5. chemistry:reaction_balance — ChemPy/SymPy parity, underdetermined systems, coefficient growth.
6. chemistry:chemical_equilibrium — Cantera mechanism/solver cold load and bounded iteration.
7. computer_science:python_static_analysis — max AST nodes and worst-case findings output.
8. english:text_profile — spaCy model load/caching and memory.
9. statistics:frequency_table — 100K unique output rows.
10. voice generation — timeout termination, chunk accumulation, max audio/base64 response.

The P0 list is a risk-based order, not a claim that these cases have been benchmarked.

---

## 11. Stop conditions

Stop a benchmark run and preserve evidence when:
- worker exceeds the approved memory or CPU limit;
- cgroup reports OOM/oom_kill;
- service memory approaches its hard limit;
- CPU throttling persists and queue wait grows;
- output exceeds byte cap;
- cancellation fails to terminate the worker;
- dependency import/native load is unstable;
- result schema becomes non-serializable;
- a test case unexpectedly accesses network/filesystem outside the approved boundary.

Do not retry a pathological input repeatedly against the shared service after a stop condition.

---

## 12. Evidence status

| Evidence | Status |
|---|---|
| 58 capability source-level handler inventory | First pass complete |
| 58-row independent oracle tracker | Strategy drafted; oracle implementations not built |
| Per-capability CPU/RSS/latency benchmark | NOT RUN |
| Exact Render target image verification | UNKNOWN; connected Render workspace is separate |
| Native worker hard-kill proof | NOT RUN |
| Output-byte budgets | NOT APPROVED |
| A–E execution class assignment | PROVISIONAL ONLY |
| Production admission | NOT APPROVED |

No test or benchmark was executed as part of this protocol design.
