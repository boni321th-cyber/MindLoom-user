# 15 — CI Workflow, Test Environment & Benchmark Checkpoint Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Test Execution and CI Evidence Audit  
**Document ID:** MINDLOOM-CI-TEST-AUDIT-015  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded; workflow not executed in this pass  
**Parent documents:** 00 Architecture Plan; 09 Capability Correctness/Dependency/Resource Evidence; 13 Oracle Tracker and Benchmark Protocol; 14 Test Reference and Oracle Gap Audit  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** GitHub Actions triggers/jobs, Python and frontend test environments, live topic benchmark, checkpoint reuse semantics, dependency parity and deployment documentation.  
**Change type:** Documentation only. No workflow, test, application code, dependency, database, merge or deployment changed.

---

## 0. Executive findings

1. **CI has three distinct jobs:** Python unit tests, manual live Groq topic benchmark, and frontend build/browser tests. These prove different things and must not be merged into one “all tests passed” claim.
2. **The Python job installs optional science-core dependencies and pypdf that the Render blueprint does not install.** Therefore a green Python CI run does not prove the same import/dependency readiness as the Render API image.
3. **The Python test job runs unittest discovery, not pytest, and has no visible coverage, mutation, lint, type-check or resource benchmark stage.** Test source existence still needs an actual run artifact.
4. **The workflow does not run on every branch push.** Push triggers are main, work/** and vercel-native-migration; the docs/mindloom-architecture-plan branch is not in that push list. A pull request targeting main does trigger it.
5. **Frontend E2E uses a real Chromium browser but mocks the lesson API, voice job API and Audio object.** It verifies UI timing/state behavior, not real provider synthesis, audio decoding or backend voice-job resilience.
6. **The live topic benchmark does not execute Subject Engine capabilities.** It calls AIEngine.generate_lesson and explicitly records subject_engine_executed_for_lesson=false. It measures shared AI lesson generation in 25 subject contexts and mechanical teaching-sequence structure, not 25 Subject Engine correctness.
7. **The live benchmark is sequential (concurrency=1) and records elapsed wall time only.** It does not capture process CPU, peak RSS, dependency readiness, output bytes, worker saturation or cancellation.
8. **Benchmark checkpoint identity is incomplete.** case_id hashes subject, round, prompt, level and language, but not repository commit, handler digest, prompt-template version, model, provider configuration, schema version or benchmark version. A mechanically valid old case may be reused after a code/model/prompt change.
9. **Checkpoint reuse checks only teaching_sequence_contract_valid=true.** That is a mechanical schema/board-reconstruction result, not factual accuracy, human pronunciation review, semantic teaching quality or learning gain.
10. **Python dependency installation is not fully locked.** requirements.txt and optional group files use version ranges, not a complete hash-locked environment. CI can drift as compatible package releases change.
11. **Frontend CI uses npm install rather than npm ci.** package versions are mostly pinned in package.json, but the clean lockfile installation contract should be explicit.
12. **Deployment documentation is split.** .github/DEPLOYMENT.md describes a connected Vercel Hobby deployment; render.yaml describes a free Render API web service. The authoritative frontend/backend topology and which service is production source of truth are not stated in one architecture record.

---

## 1. Workflow triggers and job topology

Source: .github/workflows/mindloom-tests.yml  
Blob SHA: 54b4b99f2f0a29f9bbb1d299be8b3ee6151515a7

Triggers:
- pull_request targeting main;
- push to main, work/** and vercel-native-migration;
- workflow_dispatch, with optional resume_run_id input.

The docs/mindloom-architecture-plan branch does not match the listed push patterns. Its changes will not trigger this workflow from push alone; a pull request to main or manual dispatch is required.

Jobs:
1. unit-tests — Ubuntu latest, Python 3.12, installs base requirements + science-core + pypdf + httpx, checks API import/routes, then runs unittest discovery.
2. topic-benchmark — manual workflow_dispatch only; installs a separate subset of packages, requires GROQ_API_KEY, runs the live model-aware benchmark sequentially and uploads report/checkpoint artifacts.
3. web-build — Ubuntu latest, Node 22, installs npm dependencies, runs Node audio timeline tests, installs Chromium, runs Playwright E2E and builds Next.js.

The jobs are parallel CI jobs, not a single end-to-end deployment test. A green job does not imply another job or a production deployment succeeded.

---

## 2. Python test job — environment parity

### 2.1 Install command

The workflow installs:
- requirements.txt;
- requirements-optional/science-core.txt;
- pypdf;
- httpx.

science-core adds SymPy, NumPy, SciPy, Pint, Pymunk and Z3. Render's render.yaml build command installs requirements.txt only.

Therefore:
- CI can import/run capabilities whose optional dependencies are absent from the Render base image;
- tests that pass under CI do not prove those dependencies exist in the API service;
- target-image dependency probes must run against the exact deployment artifact;
- if a capability requires a scientific package, it should be admitted only on a worker/image that explicitly provisions that package.

### 2.2 Test command

The workflow runs:

    python -m unittest discover -s tests -v

This discovers the repository's standard-library unittest suite. It does not invoke pytest, coverage.py, mutation testing, mypy/pyright, Ruff/Flake8 or a resource benchmark.

The route smoke script imports api.index:app and checks selected paths. It does not validate every route's auth, rate-limit, schema, worker or dependency behavior.

### 2.3 Reproducibility

- setup-python requests Python 3.12; .python-version says 3.12; Render pins 3.12.0. The patch version may differ between CI and Render.
- Python requirements are lower/upper ranges, not a fully resolved lock with hashes.
- ubuntu-latest is mutable; OS image and native library versions are not pinned.
- The workflow does not publish a machine-readable dependency inventory or SBOM artifact in this job.
- The workflow does not upload a JUnit/coverage report or a target-runtime benchmark artifact for the unit suite.

A passing run should be attached to commit SHA, Python patch version, pip freeze/lock digest and runner image identity.

---

## 3. Frontend test job — actual coverage boundary

Sources:
- package.json — SHA ea61ad850e14ec9a7b28f0be4a4b6fcb5c8792bc
- playwright.config.ts — SHA 30142dafabd19ff1e48d7f0e5681d06c55063cbc
- app/tests/e2e/lesson-playback.spec.ts — SHA 0adf89bd0f650c14528c3c2b2a40fa8d3fdaf2b7
- app/tests/lesson-audio.test.mjs — SHA a54ea72dfca9bc0803b8c87f7642b6caffd34eb5

The Playwright test:
- starts the Next.js dev server on localhost;
- intercepts /api/lesson and returns a fixed two-step lesson;
- intercepts /api/lesson/voice/jobs and returns a fake queued job;
- intercepts the job polling route and returns fixed base64 audio plus generated word-boundary metadata;
- replaces window.Audio with a FakeAudio class that advances a synthetic clock;
- checks visible steps, board writing and caption text.

This is useful browser-level UI contract testing. It is not:
- a real backend integration;
- real Edge-TTS/Piper/Gemini synthesis;
- actual MP3/WAV decoder validation in the browser;
- a test of voice job persistence/restart;
- a real provider timestamp accuracy test;
- a mobile-device/browser matrix;
- a screen-reader/keyboard/contrast audit.

The separate Node test file covers timeline calculations, boundary merging, caption reveal, legacy lesson fallback, board accumulation and notation formatting. It is deterministic unit coverage, not real audio playback.

The workflow runs npm install, not npm ci. The project should have a single clean lockfile installation policy before CI is used as a release gate.

---

## 4. Live topic benchmark — semantics and gaps

Sources:
- tests/subject_topic_benchmark.py — SHA cbd71e4fd7eee5772a09526ad1afa6245e0dc4dc
- tests/benchmark_checkpoint.py — SHA 77c0bc4d2916dce3987e6677139add339dfd259a

### 4.1 What it actually measures

The benchmark:
- creates 25 subject-context prompt groups;
- uses AIEngine.generate_lesson;
- runs requests sequentially (report concurrency=1);
- records generation attempts and elapsed seconds;
- applies mechanical structure and teaching-sequence assessments;
- checks sequence field presence/length, board reconstruction and non-echo explanation structure;
- records a human-review template but does not itself complete human review;
- explicitly records subject_engine_executed_for_lesson=false;
- states that automated checks do not certify pronunciation accuracy, semantic correctness or factual truth.

This is a live model-generation/teaching-sequence contract benchmark, not a Subject Engine capability benchmark, oracle benchmark, voice synthesis benchmark or load test.

### 4.2 No independent factual oracle

The structure score and sequence-contract score are mechanical. The benchmark's own score semantics state they do not represent factual accuracy or learning gain. Human review fields are initialized empty. A full lesson response is saved for later human review, but the existence of the review template does not mean review happened.

### 4.3 No resource profile

It records elapsed_seconds for each case and provider attempts. It does not record:
- process CPU;
- peak RSS;
- model import/load time;
- output bytes;
- cache growth;
- concurrent requests;
- API saturation;
- cancellation latency;
- worker termination;
- queue wait time.

### 4.4 Sequential-only behavior

The report explicitly sets concurrency=1 and the loop is sequential. This avoids simultaneous provider pressure, but cannot be used to estimate service concurrency or multi-user capacity.

---

## 5. Benchmark checkpoint correctness

### 5.1 Case identity omits material version inputs

case_id hashes:
- subject;
- round number;
- question;
- level;
- language.

It does not hash:
- repository commit;
- AIEngine source digest;
- prompt-template version;
- model/provider identity;
- model token budget;
- output schema version;
- benchmark source digest;
- evaluator version.

### 5.2 Reuse condition is too weak for cross-version comparison

load_checkpoint imports a prior report and reuses any case with teaching_sequence_contract_valid=true. reusable_cases repeats that same boolean filter. The benchmark report contains benchmark_version, but the import path does not require equality with the current version or verify the case's model/prompt/source identity.

This means a prior case may be skipped after the model, prompt, lesson generator or evaluator has changed, as long as its old mechanical flag remains true.

**Required design:** include a versioned benchmark identity containing source commit, prompt digest, model/provider ID, schema version and evaluator digest. Resume only exact identity matches; otherwise mark the case stale and rerun. Preserve the old result as a historical artifact rather than overwriting its meaning.

### 5.3 Atomic write is a positive control

atomic_write_json writes to a temporary file in the destination directory, flushes/fsyncs, then uses os.replace. This reduces partial checkpoint corruption on process interruption. It does not solve stale identity or multi-process writer contention.

---

## 6. CI, Render and Vercel topology

The repository has:
- render.yaml defining a free Render web service that installs requirements.txt and starts uvicorn api.index:app;
- .github/DEPLOYMENT.md describing a connected Vercel Hobby deployment;
- GitHub workflow route checks for the FastAPI app;
- Next.js frontend build and Playwright tests.

The files do not by themselves establish:
- whether Vercel hosts only the frontend or also a serverless API entrypoint;
- whether Render is the authoritative production API for the same frontend;
- which environment owns the public API base URL;
- whether production traffic routes through Render, Vercel or both;
- how the same secrets/configuration are synchronized;
- whether there are duplicate deployments or stale serverless entrypoints.

The architecture plan should contain one deployment topology diagram and explicit environment ownership. Do not infer the live topology from YAML or deployment documentation alone.

---

## 7. Recommended CI evidence stages

Do not immediately add every optional dependency to the main API job. Separate tests by runtime target:

| Stage | Environment | Required evidence |
|---|---|---|
| Base API unit | Exact base API dependency set | API/auth/schema/rate-limit/GlobalCore tests without optional libraries |
| Optional capability unit | Per-worker dependency image | Import readiness and capability-specific tests |
| Oracle suite | Independent oracle image/corpus | Exact expected-value comparisons |
| Parser security | Killable isolated worker | Adversarial AST/PDF/DOCX/SymPy parsing and termination |
| Resource benchmark | Target-equivalent container | CPU/RSS/wall/output/concurrency raw measurements |
| Voice worker integration | Dedicated voice worker | Real provider/model, cache, timeout kill, recovery |
| Browser unit | Node | Pure lesson timeline and word mapping |
| Browser E2E | Chromium/Firefox/WebKit as selected | Actual UI behavior, with mock-backend tests labelled as such |
| Production smoke | Deployed target | Dependency probes, API route/auth, one bounded lesson/voice request |
| Release gate | Evidence aggregator | Capability-by-capability promotion decision, not global “green” badge |

The API base test job should not silently install all optional scientific packages and then claim the base service is ready.

---

## 8. Immediate corrections to benchmark and CI policy

P0:
1. Do not use the live topic benchmark as proof that the 25 Subject Engines execute.
2. Add source/model/prompt/schema/evaluator digests to benchmark case identity and checkpoint reuse.
3. Preserve separate statuses for mechanical sequence contract, human teaching review, factual oracle and learning gain.
4. Add a target-image dependency probe job using the same dependency set as the actual Render API image.
5. Add a resource benchmark job that records CPU/RSS/output/concurrency/cancellation, not only elapsed time.

P1:
1. Pin a complete Python dependency lock with hashes for each deployable image.
2. Use the lockfile-driven clean install command for Node CI.
3. Pin the Python patch version and OS/container image for release evidence.
4. Publish JUnit/coverage and benchmark artifacts with commit identity.
5. Add branch protection/release rules that require the relevant jobs on the actual branch/PR.
6. Reconcile Vercel/Render deployment topology in one authoritative document.

P2:
1. Split optional-worker test matrices so the base API remains lean.
2. Add SBOM and dependency vulnerability scans.
3. Add browser accessibility and mobile test stages.
4. Add a release evidence manifest linking every capability to oracle, dependency and resource runs.

---

## 9. Audit limitations and next batch

This pass inspected workflow and benchmark source only. It did not:
- trigger or run GitHub Actions;
- read actual historical workflow runs/artifacts;
- inspect live Vercel or Render account settings;
- compare deployed image package inventories;
- create a Python lockfile or modify workflow configuration;
- run live Groq requests.

**Next batch:** define the 58-capability evidence dashboard schema and release gate state machine. Reconcile each capability's current source/test/oracle/dependency/resource state into one row without converting unknowns into failures or passes. Then review the architecture documents for contradictions, duplicate responsibilities and status drift before any implementation proposal.

**Current conclusion:** the CI suite is useful but proves different layers in different environments. The live topic benchmark is a sequential AI teaching-structure check, not a Subject Engine, factual-oracle, voice or capacity benchmark. Checkpoint reuse currently lacks enough version identity to guarantee apples-to-apples comparisons. No workflow was executed in this audit.
