# D-01 Security Test Dependency Graph, Environment Cost and CI Runtime Budget — Batch 429

**Document ID:** MINDLOOM-ARCH-434  
**Research batch:** 429  
**Status:** IN_RESEARCH / DRAFT — test execution/resource plan; no CI changes or test runs  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 427–433  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

Security test tiers have different environment requirements and should not all run in one oversized job. The minimum cost design is:
- deterministic unit/static tests with no production secrets;
- one disposable PostgreSQL service for migration/RLS/RPC tests;
- one isolated queue concurrency environment after the queue exists;
- optional native/model dependency tests only for real adapter groups;
- frontend artifact scan after production build;
- live provider/key-rotation checks only in an approved staging/manual workflow.

The current CI already separates unit, migration, provider benchmark, web build and optional dependency audit. It currently installs science-core in the core unit job, tests optional adapter groups in six matrix cells, and does not set explicit timeout-minutes on all core jobs. This batch defines dependency order and runtime measurement without inventing durations or costs.

## 2. Test dependency graph

| Test suite | Requires | Blocks | Can run in parallel with |
|---|---|---|---|
| T0 source secret scan | checkout, scanner binary/action | release source hygiene | T1, T2, T5 |
| T1 auth/header/admin unit | Python 3.12, base test env, fake HTTP | S1–S3 | T0, T2, T5 |
| T1 redaction | fake HTTP/provider, caplog/stdout capture | S8 | T0, T2, T5 |
| T2 migration/RLS | disposable PostgreSQL 17, exact migrations, test roles | S4 | T0, T1, T5 |
| T3 queue concurrency | T2 schema/RPC + controlled worker processes | S5 | independent frontend/static jobs |
| T4 native worker | exact optional lock, isolated process/container, native/system assets | worker capability gate | separate from API/core unit |
| T5 frontend artifact | Node 22, package lock, production build | S6 | T0, T1, T2 |
| T6 provider staging | staging provider credential and approved account | S2/S7 provider-specific | only manual/separate |
| T7 production canary | approved build/registry/worker, SLO baseline | S9 | none; sequential approval |

Dependencies:
- grant_admin script tests depend on the header compatibility fix and safe CLI contract;
- admin role tests depend on API verified app_metadata behavior;
- RLS tests depend on exact table/function schema and roles;
- queue tests depend on implemented RPCs and worker state machine;
- frontend scanner depends on successful build artifact;
- provider rotation depends on all consumer migration and admin script tests;
- production canary depends on all release-blocking evidence.

Do not schedule a downstream test while its contract/schema prerequisite is missing; mark it BLOCKED, not PASS.

## 3. Existing CI resource footprint

Current workflows:
- core unit job: Python 3.12, base requirements + science-core + pypdf/httpx, unittest discovery;
- migration-validation: PostgreSQL 17 service + psycopg, voice ownership migration;
- topic-benchmark: manual workflow dispatch, Groq live calls, artifact download/upload;
- web-build: Node 22, npm install, voice test, Playwright Chromium and Next build;
- dependency contract audit: Python 3.12/3.13;
- optional adapter smoke: 6 matrix cells (science-core, chemistry, language-nlp on 3.12/3.13).

Current timeouts:
- dependency contract audit: 10 minutes;
- optional adapter smoke: 25 minutes;
- core unit/migration/web/provider jobs: no explicit timeout-minutes in the inspected workflow.

The workflow does not provide actual median/p95 job duration, runner CPU/memory consumption or artifact storage totals. Do not infer cost from configured timeout alone.

## 4. Minimal CI job design

### PR blocking lane
- T0 secret scan: current tree + reachable history (scanner report only);
- T1 auth/header/admin/redaction tests;
- T2 disposable DB RLS/grants/migration tests;
- T5 frontend build + bundle scan;
- existing engine dependency contract audit.

### Optional adapter lane
- only packages with real integration and an approved worker class;
- use exact dependency group, no all-optional install;
- one matrix cell per Python/platform target actually supported;
- cap concurrency to runner resources;
- use explicit timeout and artifact retention.

### Staging lane
- T3 queue/worker concurrency only after queue implementation;
- T4 native/parser/model isolation only in target worker image;
- T6 provider credential/key rotation manually approved;
- T7 production canary only after all evidence is current.

## 5. Cost and runtime accounting

Track:
- runner_minutes per job;
- wall_time p50/p95;
- queue wait for CI runner;
- retry/cancel minutes;
- peak memory/CPU where available;
- artifact bytes and retention days;
- provider request count and approved cost units;
- download/cache hit rate;
- duplicate install/build time.

Conceptual CI cost:
`runner_cost = Σ(job_duration × runner_multiplier × attempts)`

Artifact storage:
`artifact_storage = Σ(artifact_bytes × retention_duration)`

Provider spend:
`provider_cost = Σ(actual_usage_units × provider_rate)`

No numerical cost is asserted without actual GitHub billing, artifact size and provider usage data. For the user's free-tier constraint:
- keep live provider calls manual and bounded;
- use local fake providers in PR tests;
- avoid installing all optional packages in one runner;
- reuse pip/npm caches only when lock digests match;
- keep artifacts small and retention explicit;
- run resource-heavy native tests only when affected code changes or before worker release.

## 6. Parallelism boundaries

Safe parallel groups:
- T0, T1 and T5 can run in parallel if each uses isolated workspaces;
- T2 can run in parallel with unit/frontend jobs using its own ephemeral database;
- independent optional adapters may run in parallel only within runner memory/CPU limits.

Must be isolated/sequential:
- T3 concurrency tests require dedicated DB and deterministic barriers;
- T4 native parser/model workers need process/memory quotas and should not share temp directories;
- T6 provider key rotation must be sequential per credential;
- T7 canary/rollback decisions are sequential and owner-approved.

The six current optional smoke matrix cells may run concurrently. Measure peak memory and runner saturation before adding more groups; do not expand the matrix blindly.

## 7. Timeouts and cancellation

Every workflow/job should have an explicit timeout after baseline measurement. Timeout policy:
- T1: short deterministic ceiling derived from observed p95;
- T2: database startup + migration + authorization tests;
- T3: concurrency race tests with fixed upper bound and fake clock;
- T4: per-native worker limits;
- T5: npm install/build/browser tests;
- T6: provider staging call deadline and manual stop;
- T7: canary observation window approved by operations.

Timeout failure must be recorded as FAIL or INDETERMINATE; it must not be retried until green without preserving the first failure. Cancelled workflows do not satisfy a required gate.

## 8. CI environment parity

Current core unit tests install science-core, pypdf and httpx in addition to base requirements, whereas Render installs only base requirements. Add a separate base-only API import/health smoke test so production API does not depend accidentally on CI-only packages.

For each worker lock:
- install only the lock for that worker;
- run import/adapter/contract tests;
- capture package/native/model digests;
- do not infer Render readiness from Ubuntu CI success.

Python 3.13 CI pass does not replace Python 3.12 Render target evidence.

## 9. Artifact and evidence retention

- retain only sanitized reports and test metadata;
- do not upload workspace directories wholesale;
- separate public test summary from restricted security report;
- artifact contains no secret, raw learner prompt, audio, user JWT or service key;
- retention period is explicit per artifact class;
- benchmark checkpoint artifacts have their own retention policy;
- expired artifacts do not count as current release evidence;
- evidence ledger stores artifact digest and run ID, not the artifact contents where sensitive.

## 10. Flake and rerun policy

- one automatic rerun may diagnose infrastructure flake only if the original failure is preserved;
- a rerun PASS does not erase original failure;
- repeated flake moves the test to INDETERMINATE until cause is resolved;
- provider/network errors are not hidden by retries;
- DB race tests must be deterministic, not pass by luck;
- use fixed fake clock and synchronization barriers;
- CI cancellation due concurrency group is UNKNOWN for release gates;
- no manual artifact replacement to turn FAIL into PASS.

## 11. Findings

| ID | Severity | Finding |
|---|---|---|
| COST429-01 | HIGH | current CI installs science-core in core unit job, unlike base-only Render |
| COST429-02 | HIGH | no explicit timeout is set for all core unit/migration/web jobs |
| COST429-03 | MEDIUM | six optional adapter matrix cells may contend for runner resources; measure before expanding |
| COST429-04 | MEDIUM | queue tests need a dedicated DB/worker environment, not the core unit job |
| COST429-05 | MEDIUM | provider benchmark is correctly manual/separate; retain this boundary |
| COST429-06 | MEDIUM | artifact retention and contents need explicit policy |
| COST429-07 | LOW | CI workflow permissions contents:read/actions:read are a useful least-privilege baseline |

## 12. Acceptance gates

- [ ] Every test suite has a prerequisite graph and target environment.
- [ ] PR blocking lane uses no production secret.
- [ ] Base-only API smoke is separate from optional science-core tests.
- [ ] DB/queue/native worker tests use isolated resources.
- [ ] CI timeout values are set from measured duration, not guessed.
- [ ] Matrix parallelism respects runner memory/CPU.
- [ ] Live provider tests remain manual/staging.
- [ ] Artifacts are sanitized, size-bounded and retention-controlled.
- [ ] Cancelled/INDETERMINATE tests do not satisfy release gates.
- [ ] No CI/test/dependency change is made by this batch.

## 13. Status and next batch

D-01 remains PENDING. Test dependencies, environment tiers, parallelism boundaries, CI runtime/cost accounting and free-tier optimization are specified. No numeric runtime/cost target is invented because actual workflow measurements are not available in this audit.

No CI, test, source, dependency, credential, database, API, PR, merge, activation or deployment changed.

**Next Batch 430 — D-01 API Base-Only Runtime Verification and CI/Render Environment Parity Test Design.**

- Compare base requirements import behavior with the current Render build contract.
- Define base-only API startup/health checks without optional dependencies.
- Identify capability degradation caused by missing optional groups.
- Specify CI checks that prevent optional packages leaking into API runtime.
- Documentation-only; no CI or runtime changes.
