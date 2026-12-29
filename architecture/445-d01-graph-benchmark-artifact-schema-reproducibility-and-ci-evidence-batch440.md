# D-01 Graph Benchmark Artifact Schema, Reproducibility Hashes and CI Evidence Integration — Batch 440

**Document ID:** MINDLOOM-ARCH-445  
**Research batch:** 440  
**Status:** IN_RESEARCH / DRAFT — benchmark artifact and CI evidence contract; no workflow or benchmark changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 438–444  
**Decision:** Benchmark artifact v1 and regression policy PENDING owner approval

---

## 1. Executive result

The repository already has two useful CI patterns:
- Engine dependency audit uploads a machine-readable inventory artifact and retains it for 30 days.
- The manual topic benchmark can upload a report/checkpoint and resume a prior run, but it uses a live Groq key and is not appropriate for deterministic graph performance evidence.

Graph benchmarking needs a separate, secret-free artifact that binds:
- exact source commit/tree;
- Python patch and OS/architecture;
- installed dependency versions and dependency-file hashes;
- graph contract/grammar/numeric policy versions;
- reviewed correctness corpus digest;
- benchmark harness version and parameters;
- CPU/memory constraints;
- raw stage measurements;
- correctness/oracle outcomes;
- summary percentiles and regression decision.

The artifact must distinguish a reproducibility configuration hash from raw result/artifact hashes. Timing values are expected to vary; identical configuration does not imply identical measurements.

CI should have three evidence lanes:
1. deterministic PR smoke: correctness and schema only, no unstable latency gate;
2. scheduled/manual benchmark: controlled warm/cold and concurrency measurements;
3. constrained-runtime comparison: Linux container constrained to the Render Free resource envelope, with the caveat that it is a simulation rather than a real Render deployment.

No workflow, test, benchmark, dependency or deployment change is authorized by this document.

## 2. Current CI source evidence

Application source baseline: main 9fc8cbb210a758fcd88481487e007f64ad81f6ac.

### 2.1 Engine dependency contract workflow

The current .github/workflows/engine-dependency-audit.yml:
- uses GitHub Actions workflow_dispatch, push and pull_request;
- sets contents: read;
- uses a concurrency group with cancel-in-progress;
- runs the base contract audit on Python 3.12 and 3.13;
- installs only requirements.txt for that job;
- runs scripts/audit_engine_dependencies.py and tests.test_engine_dependency_audit;
- uploads engine-dependency-inventory.json using actions/upload-artifact@v4;
- sets retention-days to 30;
- runs optional adapter smoke in a separate matrix with selected optional requirement groups.

This is a useful model for artifact upload and environment separation. It is not a graph performance benchmark.

### 2.2 Core tests workflow

The current .github/workflows/mindloom-tests.yml:
- runs unit tests, migration validation, web build and a manually dispatched topic benchmark;
- the topic benchmark is gated to workflow_dispatch;
- the topic benchmark requires a live GROQ_API_KEY and uploads a report/checkpoint;
- it can download a previous benchmark artifact to resume.

The live provider benchmark must remain separate from graph numerical/performance CI. Graph benchmarks should not require GROQ_API_KEY, Supabase credentials, model calls or learner data.

### 2.3 Current gaps

- No graph-specific benchmark artifact exists.
- No graph benchmark schema/version exists.
- No reproducibility hash binds source/runtime/dependency/corpus/resource profile.
- No CI comparison policy distinguishes a correctness failure from a noisy performance regression.
- No scheduled graph benchmark lane exists.
- The main API unit job uses an extended dependency environment; the base-only API parity gap is separately documented in Batch 430.

## 3. Proposed GraphBenchmarkArtifact v1

The benchmark artifact is a versioned JSON document. Raw repeated observations may be stored in JSONL to avoid a single very large JSON file.

### 3.1 Top-level structure

- schema_version;
- run;
- source;
- contract;
- environment;
- benchmark_config;
- workloads;
- measurements;
- correctness;
- summary;
- digests;
- regression_decision.

### 3.2 Field contract

| Section | Required fields | Notes |
|---|---|---|
| schema_version | exact graph-benchmark.v1 | artifact schema version |
| run | run_id, run_attempt, event, branch, started_at, ended_at | unique execution identity |
| source | commit_sha, tree_sha, workflow_sha, benchmark_harness_sha | exact source identity |
| contract | graph_contract_version, grammar_version, domain_analyzer_version, numeric_policy_version | graph semantics identity |
| corpus | corpus_version, corpus_hash, case_ids | reviewed correctness inputs |
| environment | python_version, implementation, os, kernel, architecture, runner_image | runtime identity |
| dependencies | requirements_hashes, installed_distribution_hash, numpy_version, sympy_version | resolved dependency identity |
| resource_profile | cpu_quota, memory_limit_bytes, container_runtime, cgroup_mode | measured limits |
| benchmark_config | phase, warmups, repetitions, concurrency, sample_count, timeout_budget | run parameters |
| workloads | workload_id, case_id, category, input_hash, expected_status | no learner data |
| measurements | stage, iteration, wall_ns, process_cpu_ns, thread_cpu_ns, rss_before, rss_peak, output_bytes | raw observations |
| correctness | domain_proof_status, oracle_pass, max_abs_error, max_rel_error, max_ulp_error, root_match, output_valid | correctness gate |
| summary | count, min, median, p95, p99, max, confidence_interval | only when sample count supports it |
| digests | config_hash, raw_measurements_hash, summary_hash, artifact_hash | separate digest scopes |
| regression_decision | comparable, baseline_id, status, reason, metrics | no silent baseline substitution |

### 3.3 Example skeleton

This is a schema illustration, not a fabricated benchmark result:

```json
{
  "schema_version": "graph-benchmark.v1",
  "run": {
    "run_id": "github-actions-run-id",
    "run_attempt": 1,
    "event": "workflow_dispatch",
    "started_at": "ISO-8601",
    "ended_at": "ISO-8601"
  },
  "source": {
    "commit_sha": "40-character-git-sha",
    "tree_sha": "git-tree-sha",
    "workflow_sha": "workflow-blob-sha",
    "benchmark_harness_sha": "harness-blob-sha"
  },
  "contract": {
    "graph_contract_version": "mindloom.graph.v1",
    "grammar_version": "graph-grammar.v1",
    "domain_analyzer_version": "domain-proof.v1",
    "numeric_policy_version": "graph-f64.v1",
    "corpus_hash": "sha256"
  },
  "environment": {
    "python_version": "exact-patch",
    "os": "linux",
    "architecture": "x86_64",
    "cpu_quota": "recorded-cgroup-value",
    "memory_limit_bytes": 536870912
  },
  "benchmark_config": {
    "phase": "warm",
    "warmups": 0,
    "repetitions": 0,
    "concurrency": 1,
    "sample_count": 240
  },
  "measurements": [],
  "correctness": {},
  "summary": {},
  "digests": {},
  "regression_decision": {}
}
```

Zero values and placeholder strings in this skeleton are schema placeholders only. They are not measurements and must not appear in a real run artifact.

## 4. Hash boundaries

Use separate hashes so a change in one dimension does not obscure the reason another changed.

### 4.1 benchmark_config_hash

Covers:
- source commit/tree;
- benchmark harness version;
- workflow version;
- graph contract/grammar/domain/numeric policy versions;
- correctness corpus hash;
- exact Python version;
- OS/architecture/runner image;
- dependency file hashes and resolved installed distribution inventory;
- CPU/memory profile;
- workload IDs and benchmark parameters.

Excludes:
- GitHub run ID;
- timestamps;
- raw timing values;
- secrets;
- learner data.

The config hash identifies comparable runs.

### 4.2 raw_measurements_hash

Covers exact UTF-8 bytes of the raw measurement JSONL file, including line order and numeric representations.

This is an artifact-integrity digest, not a semantic graph hash.

### 4.3 summary_hash

Covers the canonical summary fields and correctness decisions.

### 4.4 artifact_hash

Covers the final manifest plus raw/summary artifact digests using a documented canonical serialization profile.

If cross-language verification is required, use the RFC 8785 profile approved in Batch 433. Do not call sorted-key Python JSON JCS unless it passes RFC 8785 vectors.

### 4.5 Environment comparability

Two runs are comparable only if all of these match:
- graph contract and numeric policy;
- source/harness version or an explicitly approved baseline relation;
- Python patch;
- OS/architecture/runner image;
- resolved dependency inventory;
- CPU/memory profile;
- corpus and workload set.

If any material dimension differs, mark BASELINE_INCOMPARABLE and establish a new baseline. Never silently compare a Python 3.13 run with the Render Python 3.12.0 production lane.

## 5. Artifact file set

Recommended artifact:
- graph-benchmark-manifest.json;
- graph-benchmark-measurements.jsonl;
- graph-benchmark-summary.json;
- graph-benchmark-environment.json;
- graph-benchmark-correctness.json;
- SHA256SUMS.txt.

The manifest references exact filenames, byte sizes and SHA-256 hashes.

No API keys, bearer tokens, raw Supabase URLs, user IDs, IP addresses, raw learner questions or provider request bodies may be included. Use only the fixed reviewed graph corpus.

## 6. CI evidence lanes

### Lane P — Pull-request smoke

Purpose:
- validate benchmark artifact schema;
- run a small deterministic set of real graph cases;
- verify graph correctness and output shape;
- prove the benchmark harness can emit a valid artifact;
- check that no secrets/network/provider calls are required.

Properties:
- no live Groq or Supabase;
- no performance regression hard gate;
- no unconstrained adaptive benchmark;
- short timeout derived from measured smoke runtime;
- upload artifact only when useful for debugging;
- use exact production Python patch for the Render-parity subset.

A PR smoke can fail on correctness/schema or a gross resource-limit breach. It must not fail because a shared GitHub runner is temporarily slower by a few milliseconds.

### Lane S — Scheduled/manual controlled benchmark

Purpose:
- cold/warm import;
- full graph workload set;
- repeated warm runs;
- concurrency 1/2/3;
- peak RSS;
- CPU/memory constrained run;
- p50/p95/p99 and confidence intervals.

Triggers:
- workflow_dispatch;
- scheduled cadence after the corpus and harness are stable.

Properties:
- no live model/provider calls;
- use fixed corpus;
- run only on a known runner/container profile;
- record exact environment fingerprint;
- upload raw and summary artifacts;
- use concurrency group to avoid overlapping benchmark runs.

### Lane R — Render-equivalent constrained runtime

Purpose:
- simulate the free service envelope with a Linux container capped at 512 MiB and 0.1 CPU;
- test the exact Python patch and dependency set;
- verify graph request and health responsiveness under constrained load.

Caveat:
- a GitHub Actions container is not the Render host;
- this is a controlled simulation only;
- it cannot reproduce Render's platform spin-down, cold start, network, scheduler or service lifecycle;
- exact platform evidence requires an explicitly approved staging deployment, which is not authorized here.

### Lane X — Optional dependency compatibility

Purpose:
- test minimal graph dependency group and optional group compatibility;
- separate Python 3.13 compatibility from Python 3.12.0 Render parity;
- ensure graph tests do not accidentally depend on unrelated SciPy/Pint/Pymunk/Z3.

Do not install the full science-core group in the base API smoke job.

## 7. CI workflow controls

Future workflow should:
- set permissions to contents: read unless another permission is proven necessary;
- use actions/checkout and setup-python versions already approved in the repository;
- pin exact production Python patch for Render-parity runs;
- record runner image and cgroup limits;
- use concurrency grouping to prevent overlapping controlled benchmarks;
- use timeout-minutes selected from measured run duration plus bounded setup overhead;
- upload artifacts with actions/upload-artifact@v4;
- use an explicit retention period, initially 30 days to match the existing engine dependency inventory artifact;
- upload partial diagnostic artifacts with if: always() only after ensuring they contain no secrets;
- fail if required artifact files are missing;
- never pass production secrets into deterministic graph benchmarks.

The current engine dependency workflow's 30-day artifact retention is a useful repository precedent.

## 8. Regression comparison policy

### 8.1 Correctness is a hard gate

Regardless of timing:
- any unsafe domain accepted;
- any oracle mismatch;
- any invalid graph payload;
- any non-finite sample;
- any false graph success;
- any missing proof receipt

must fail the correctness lane.

### 8.2 Performance is initially advisory

Shared hosted runners have variance. Do not add arbitrary millisecond thresholds before the baseline exists.

A future comparison should:
1. require matching environment fingerprints;
2. require a minimum number of successful baseline runs;
3. use a robust baseline (median and median absolute deviation);
4. compare p50/p95, CPU and peak RSS separately;
5. incorporate measurement noise/confidence interval;
6. mark a run incomparable if runner image/dependency/runtime changed;
7. report regressions before converting them into a merge-blocking threshold.

Candidate robust flag:
- new metric exceeds baseline median by more than the larger of a premeasured noise floor or a multiple of baseline MAD;
- the multiplier and noise floor are approved only after benchmark data exists.

Do not use an uncalibrated 10%/20% threshold as a release rule.

### 8.3 Baseline governance

- Main-branch successful runs establish the baseline.
- Baseline must pass correctness gates.
- Baseline is keyed by environment/config hash.
- A new dependency lock, Python patch, OS image or resource profile starts a new baseline series.
- A deliberate algorithm change includes a before/after comparison and updated graph contract version.
- Do not delete a slow or failed run from the audit history; mark its failure reason.

## 9. Raw measurements and statistical reporting

Every stage measurement records:
- workload ID;
- phase;
- iteration;
- wall nanoseconds;
- CPU nanoseconds;
- thread CPU nanoseconds where available;
- RSS before and peak;
- output bytes;
- correctness status;
- error code if rejected.

Summary reports:
- sample count;
- min/median/p95/p99/max where sample count is sufficient;
- confidence interval;
- variance/MAD;
- environment fingerprint;
- whether the run is comparable.

If a sample count is too small for p99, report NOT_ESTIMATED instead of publishing the maximum as p99.

## 10. CI integration with existing workflows

Recommended separation:
- keep engine-dependency-audit.yml for base manifest and optional adapter contract;
- keep mindloom-tests.yml for unit tests, migration validation, browser E2E and the existing live topic benchmark;
- add a separate graph benchmark workflow only after GraphLesson v1 and the independent oracle are implemented;
- do not add graph benchmarks to the live Groq topic benchmark job;
- do not make every pull request run a full 512 MiB/0.1 CPU load test;
- run a small real graph correctness smoke on PR, and reserve full cold/warm/concurrency benchmarks for scheduled/manual execution.

No new workflow is created by this document.

## 11. Benchmark artifact validation rules

Before upload:
- JSON parses with strict finite numbers;
- schema_version is supported;
- source and environment identity are present;
- all measurements refer to known workload IDs;
- successful graph measurements have oracle_pass=true;
- rejected inputs have a precise failure status;
- raw measurement digest matches the file bytes;
- config hash matches the canonical config payload;
- no secret-like fields are present;
- no user data appears;
- timestamps are valid ISO-8601 values;
- summary percentiles are consistent with raw observations.

The artifact validator must not silently fill missing values with zeros. Missing evidence is missing evidence.

## 12. Findings

| ID | Severity | Finding |
|---|---|---|
| ART440-01 | HIGH | No graph benchmark artifact schema or run identity exists. |
| ART440-02 | HIGH | No hash binds source/runtime/dependencies/corpus/resource profile for comparable runs. |
| ART440-03 | HIGH | Current live Groq topic benchmark is not a deterministic graph benchmark and must remain separate. |
| ART440-04 | MEDIUM | Existing engine dependency inventory upload provides a 30-day artifact precedent. |
| ART440-05 | MEDIUM | No graph performance baseline or noise model exists; hard thresholds would be arbitrary. |
| ART440-06 | MEDIUM | Current CI does not distinguish benchmark configuration drift from performance regression. |

## 13. Acceptance gates

- [ ] GraphBenchmarkArtifact v1 schema is approved.
- [ ] Config, raw measurement, summary and final artifact hashes have distinct scopes.
- [ ] Source, Python, OS, dependencies, corpus and CPU/memory profile are bound to each run.
- [ ] PR smoke is deterministic, secret-free and correctness-gated.
- [ ] Scheduled/manual benchmark records cold/warm, CPU/RSS and concurrency.
- [ ] Constrained run records cgroup CPU/memory limits and is labelled a Render simulation.
- [ ] Live Groq topic benchmark remains separate.
- [ ] Artifact validation rejects missing values, NaN/Infinity and secret-like fields.
- [ ] Regression comparison is advisory until sufficient baseline data and noise model exist.
- [ ] No new workflow, test, benchmark, dependency, source, worker, CI or deployment changed.

## 14. Status and next batch

The artifact schema, hash boundaries, CI lanes and regression policy are specified. No benchmark artifact or workflow has been generated. Performance thresholds remain pending actual measurements.

**Next Batch 441 — D-01 Graph Benchmark Harness Source Audit, Instrumentation Feasibility and Safe Execution Plan.**

- Inspect existing benchmark scripts/utilities and identify reusable instrumentation.
- Define the smallest real graph benchmark harness that can be implemented without dummy outputs or new dependencies.
- Validate that the artifact schema can represent cold import, warm execution, correctness and resource measurements.
- Define a staged implementation sequence and explicit approval boundary.
- Documentation-only; no benchmark, tests, workflow, source or deployment changes.
