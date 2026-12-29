# D-01 Graph Benchmark Harness Source Audit, Instrumentation Feasibility and Safe Execution Plan — Batch 441

**Document ID:** MINDLOOM-ARCH-446  
**Research batch:** 441  
**Status:** IN_RESEARCH / DRAFT — existing harness audit and staged implementation plan; no code or benchmark executed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 438–445  
**Decision:** Minimal graph benchmark harness PENDING owner approval

---

## 1. Executive result

The repository has reusable benchmark-adjacent infrastructure, but no graph performance harness.

Reusable:
- tests/benchmark_checkpoint.py creates stable SHA-256 case IDs;
- it writes JSON atomically using a temporary file, fsync and os.replace;
- tests/test_benchmark_checkpoint.py verifies stable IDs, atomic writes and reusable-case filtering;
- the dependency audit script demonstrates a deterministic, source-bound JSON report pattern;
- the engine dependency CI workflow uploads a machine-readable artifact for 30 days.

Not reusable as the graph benchmark:
- tests/subject_topic_benchmark.py is a live Groq lesson-quality benchmark across 25 subject contexts;
- it uses time.monotonic for wall elapsed time and provider retry waits;
- it does not measure process CPU, thread CPU or RSS;
- it is sequential and provider-quota-aware, not a graph compute benchmark;
- it preserves model responses and lesson evaluation, which is not needed for graph performance;
- it requires GROQ_API_KEY and must remain separate.

The smallest safe graph harness can be built with Python standard-library instrumentation and the existing graph implementation. It does not need pytest-benchmark, psutil, pandas, SciPy or another runtime dependency. However, current graph internals combine parsing/sampling/features inside build_graph, so the first baseline can measure total stages only. It must not invent sub-stage timings that the current source does not expose.

No code, benchmark, test, dependency, workflow or deployment change is made by this batch.

## 2. Existing benchmark and audit assets

Application source baseline: main 9fc8cbb210a758fcd88481487e007f64ad81f6ac.

| Path | Blob SHA | Current capability | Reuse decision |
|---|---|---|---|
| tests/benchmark_checkpoint.py | 77c0bc4d2916dce3987e6677139add339dfd259a | stable case IDs, atomic JSON writes, checkpoint loading | reuse atomic-write design; harden JSON serialization |
| tests/test_benchmark_checkpoint.py | ebd413d5ece103dbbd76aa4044d1cc2640b8aa76 | tests stable IDs and atomic checkpoint behavior | reuse test patterns, not provider-specific tests |
| tests/subject_topic_benchmark.py | cbd71e4fd7eee5772a09526ad1afa6245e0dc4dc | 25-subject live Groq teaching-sequence benchmark | keep separate; do not reuse for graph timing |
| tests/test_subject_topic_benchmark.py | 06be7a113f292e949ed9ee06eea8062cb640bf1d | lesson sequence contract tests | unrelated to graph numerical correctness |
| docs/LIVE_LESSON_BENCHMARK.md | bdd3fca97c5744eff856e0a655b45ddc120d3a29 | documents live provider benchmark, quota and checkpoint rules | use only as separation/secret-handling precedent |
| scripts/audit_engine_dependencies.py | fa2576f3b801b96ca4852fd3dfc4eb55410f5ade | deterministic AST audit and JSON report | reuse report discipline, not graph metrics |
| .github/workflows/engine-dependency-audit.yml | 688c8f23cd1b8a0296d63dfbbb82e0487b03f478 | base/optional dependency jobs and 30-day artifact | reuse artifact pattern |
| .github/workflows/mindloom-tests.yml | 3e0199e343747893346564d20b847d38127bf20b | core tests and live Groq benchmark | keep live benchmark isolated |

## 3. Existing checkpoint helper: safe reuse boundary

### 3.1 Reusable behavior

The current atomic writer:
1. creates the destination directory;
2. creates a temporary file in the same directory;
3. writes JSON;
4. flushes and fsyncs;
5. atomically replaces the destination;
6. removes the temporary file on failure.

This is a good pattern for a benchmark artifact because a cancelled process should not leave a half-written final JSON file.

The current case_id function:
- serializes a small identity object with sorted keys and UTF-8;
- hashes it with SHA-256;
- produces a stable case identity for identical inputs.

This pattern can be adapted to graph case IDs using case_id, contract version and canonical input hash.

### 3.2 Required hardening before reuse

The current atomic_write_json uses json.dump defaults. It does not set allow_nan=False and does not validate an artifact schema.

A graph artifact writer must:
- reject NaN and Infinity;
- validate required fields before writing;
- reject unknown or missing schema versions;
- use the approved canonicalization profile for hashes;
- write exact UTF-8 bytes;
- compute and store the SHA-256 of the final bytes;
- keep raw measurements separate from summary;
- preserve the atomic replace/fsync behavior.

Do not reuse a live benchmark checkpoint as a graph result cache. Graph benchmark runs are short, deterministic and should be reproducible from a fixed corpus; a resumable provider-call checkpoint adds unnecessary complexity.

## 4. Existing live benchmark: why it must remain separate

The subject-topic benchmark:
- performs 215 live Groq lesson requests;
- uses 25 subject names as request contexts, not 25 independently executed subject engines;
- checks the teaching-sequence structure;
- runs sequentially to avoid provider concurrency;
- records provider model attempts and output;
- uses time.monotonic for elapsed request/retry timing;
- handles provider quota and Retry-After;
- stores evaluation checkpoint/report artifacts.

It does not measure:
- graph parse time;
- graph sample time;
- CPU time;
- RSS/peak memory;
- SymPy/NumPy cold import;
- graph output bytes;
- graph concurrency;
- graph mathematical correctness.

It requires a live provider key and can consume quota. Graph benchmarking must be deterministic and must not call a model/provider. Keep the live benchmark unchanged.

## 5. Existing static audit: reuse boundary

scripts/audit_engine_dependencies.py:
- parses source files with ast;
- derives declaration/test bindings;
- emits a JSON inventory;
- uses stable source paths and literal IDs;
- does not measure runtime or performance.

Reuse:
- deterministic ordering;
- explicit report schema;
- source commit identity;
- exact source references;
- static-vs-runtime evidence distinction.

Do not treat an AST declaration audit as a runtime graph benchmark.

## 6. Minimal graph benchmark harness proposal

Future implementation target: scripts/benchmark_graph_runtime.py.

The first version should use only the standard library:
- argparse;
- json;
- hashlib;
- os/pathlib;
- subprocess;
- sys/platform;
- time;
- statistics;
- concurrent.futures;
- resource on supported Unix runtimes;
- tempfile;
- datetime.

No new runtime or benchmark dependency is required.

### 6.1 Modes

| Mode | Purpose |
|---|---|
| --mode environment | record Python/OS/dependency/cgroup identity |
| --mode cold-import | run a fresh child process and measure graph import |
| --mode first-graph | fresh process; first real graph call includes lazy import |
| --mode warm | import once, then repeat real graph calls |
| --mode concurrency | run 1/2/3 simultaneous graph requests |
| --mode artifact-validate | validate an existing GraphBenchmarkArtifact v1 |
| --mode report | compute summaries from raw JSONL |

A mode must not silently fall back to another mode if optional dependencies are missing.

### 6.2 Workload source

Use the reviewed graph correctness corpus from Batch 437. Every workload has:
- stable case_id;
- graph expression;
- requested bounds;
- expected domain status;
- expected oracle status;
- workload category;
- source corpus hash.

No user prompt, model output, learner history or provider response is included.

### 6.3 Current-source measurement limits

The current graph_spec.build_graph function combines:
- expression cleaning/parsing;
- SymPy expression construction;
- NumPy sampling;
- y-bound calculation;
- polynomial roots/vertex/intercept extraction;
- serialization-ready rounding.

The current source does not expose stable internal timing hooks for these sub-stages. Therefore the initial baseline may report:
- graph_spec.build_graph total;
- graph_lesson_steps total;
- output validation total;
- JSON serialization total;
- full orchestration total.

It must not report parse_ns, domain_ns or root_ns as if independently measured until those stages are separated by a future reviewed interface.

### 6.4 Cold import

A parent benchmark process launches a fresh Python child:
- child records perf_counter_ns immediately before import;
- imports graph_spec and graph_lesson;
- records import completion;
- records Python and dependency versions;
- records RSS baseline/high-water;
- emits one structured result to stdout.

This separates interpreter start from module import. Parent wall time can be reported separately.

### 6.5 Warm execution

Within one process:
- import dependencies once;
- run a fixed warm-up count;
- run the deterministic corpus repeatedly;
- record wall time and thread CPU time for each call;
- record process CPU time for the batch;
- capture RSS before and after;
- serialize the actual graph output and record bytes/hash;
- run the independent oracle before marking the measurement correctness_pass.

### 6.6 Concurrency

Use concurrent.futures only for benchmark orchestration:
- run concurrency 1, 2 and 3;
- call the real graph handler/orchestrator;
- record each job's queue/start/end times;
- record process CPU and per-thread CPU where available;
- measure peak RSS in the isolated benchmark process;
- include a health request during load only in the API-level benchmark.

The benchmark must not create an unbounded work queue. It should use the exact admission behavior under test.

## 7. Instrumentation feasibility

### 7.1 Standard-library timing

- time.perf_counter_ns: monotonic high-resolution wall time;
- time.process_time_ns: process CPU time;
- time.thread_time_ns: current thread CPU time where available;
- time.monotonic_ns: queue/deadline timestamps.

Do not use time.time for elapsed durations.

### 7.2 Memory

Linux Render-equivalent:
- read VmRSS and VmHWM from /proc/self/status;
- use resource.getrusage(RUSAGE_SELF).ru_maxrss in fresh child processes;
- normalize Linux ru_maxrss from KiB to bytes;
- record the exact measurement source.

tracemalloc is supplementary only; it does not capture all native allocations made by NumPy/SymPy.

### 7.3 Dependency inventory

Record:
- Python patch;
- platform and architecture;
- NumPy version if installed;
- SymPy version if installed;
- direct requirement file hashes;
- pip freeze or a normalized installed-distribution list;
- whether graph optional dependencies are present.

If a package is absent, record ABSENT. Do not substitute a guessed version or mark the graph benchmark passed.

### 7.4 Cgroup constraints

Record:
- /sys/fs/cgroup/cpu.max;
- /sys/fs/cgroup/memory.max;
- whether cgroup v1 or v2 is active;
- container image/runtime;
- reported effective limits.

If the runner cannot enforce 0.1 CPU/512 MiB, mark the constrained run NOT_EXECUTED rather than pretending the host matches Render.

## 8. Artifact output and integrity

The harness should emit:
- graph-benchmark-manifest.json;
- graph-benchmark-measurements.jsonl;
- graph-benchmark-summary.json;
- graph-benchmark-correctness.json;
- graph-benchmark-environment.json;
- SHA256SUMS.txt.

Write final files atomically using the checkpoint helper's same-directory temp + fsync + replace pattern, after strict JSON validation.

The artifact must:
- match GraphBenchmarkArtifact v1;
- include source and environment identity;
- include exact workload IDs;
- include correctness/oracle outcomes;
- reject NaN/Infinity;
- contain no secrets or learner data;
- include raw file hashes and byte sizes.

## 9. Implementation staging and approval boundary

### Stage 0 — Documentation (completed in this research batch)
- inspect existing benchmark utilities;
- define reusable patterns;
- define the minimal harness;
- define measurement and artifact boundaries.

### Stage 1 — Harness-only implementation (requires explicit approval)
- add the standard-library benchmark script;
- add strict artifact schema validation;
- add fixed graph workload manifest;
- add unit tests for case IDs, strict serialization and artifact validation;
- do not alter graph implementation or production API.

### Stage 2 — Baseline measurement (requires explicit approval)
- run current graph path in a local isolated environment;
- record cold/warm import and execution;
- mark mathematical correctness as NOT_PROVEN until Batch 437 oracle is implemented;
- do not publish performance as a release claim.

### Stage 3 — Correctness-gated measurement (requires explicit approval)
- connect independent sample/domain/root oracle;
- rerun the same workloads;
- only correctness-passing runs become baseline candidates.

### Stage 4 — CI integration (requires explicit approval)
- add PR smoke workflow;
- add scheduled/manual controlled benchmark;
- add constrained Linux simulation if supported;
- upload 30-day artifacts;
- no live Groq/Supabase secrets.

### Stage 5 — Render staging (requires separate explicit approval)
- deploy only to a designated staging service;
- measure platform cold start and lazy graph import;
- never load-test the user's live production service without a separate approved plan.

No stage after Stage 0 is authorized by this batch.

## 10. Minimal first implementation scope

To avoid unnecessary work, the first harness implementation should contain only:
1. fixed corpus loading;
2. environment fingerprint;
3. cold import subprocess;
4. one real graph call in a fresh process;
5. repeated warm graph calls;
6. wall/thread/process CPU timing;
7. Linux RSS measurement;
8. strict artifact write/validation;
9. correctness status field;
10. summary output.

Do not add:
- live AI/provider benchmark;
- database persistence;
- new queue;
- dashboards;
- third-party benchmark package;
- automatic deployment;
- adaptive sampler implementation;
- generic performance framework for all 25 engines.

## 11. Findings

| ID | Severity | Finding |
|---|---|---|
| HARNESS441-01 | HIGH | No graph benchmark harness exists; current live topic benchmark is a different workload. |
| HARNESS441-02 | HIGH | Existing checkpoint atomic writer is reusable but must add strict finite JSON and schema validation. |
| HARNESS441-03 | MEDIUM | Current graph build combines internal stages; first baseline can measure only externally visible totals. |
| HARNESS441-04 | MEDIUM | Existing subject benchmark uses wall elapsed timing and provider retry logic, not CPU/RSS instrumentation. |
| HARNESS441-05 | MEDIUM | Existing static dependency audit provides report discipline but no runtime performance evidence. |
| HARNESS441-06 | MEDIUM | The smallest harness can use standard library only; no new dependency is necessary. |

## 12. Acceptance gates

- [ ] Harness design uses fixed reviewed graph corpus only.
- [ ] Existing live Groq benchmark remains separate.
- [ ] Existing atomic writer pattern is reused only after strict JSON/schema hardening.
- [ ] Cold import, first graph and warm graph are measured separately.
- [ ] Current combined graph_build is not falsely split into unmeasured sub-stages.
- [ ] Wall, process CPU, thread CPU and native RSS are recorded separately.
- [ ] Dependency and cgroup identity are captured.
- [ ] Artifact files are atomically written and SHA-256 verified.
- [ ] Missing dependencies/cgroup limits are reported as absent/not executed, not passed.
- [ ] Correctness status is explicit and performance claims require oracle pass.
- [ ] No source, test, benchmark, workflow, dependency, worker, CI or deployment changed.

## 13. Status and next batch

The repository's existing checkpoint writer and CI artifact pattern are reusable, but the live Groq benchmark is not. The minimal graph harness can be implemented with the standard library and real graph outputs only. It must not publish a correctness or performance claim until the independent oracle is connected.

**Next Batch 442 — D-01 Graph Benchmark Baseline Risk Review, Benchmark Gate Sequencing and Approval Checklist.**

- Review remaining risks before any harness implementation.
- Define dependency-present/dependency-absent behavior and base-only fail-closed benchmark outcomes.
- Establish the order in which parser/domain/oracle, payload, renderer and benchmark gates must pass.
- Produce an explicit no-code approval checklist for the first implementation stage.
- Documentation-only; no benchmark, tests, workflow, source or deployment changes.
