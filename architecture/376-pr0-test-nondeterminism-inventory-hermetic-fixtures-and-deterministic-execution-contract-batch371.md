# PR0 Test Nondeterminism Inventory, Hermetic Fixture Boundaries and Deterministic Execution Contract — Batch 371

**Document ID:** MINDLOOM-ARCH-376  
**Research batch:** 371  
**Status:** IN_RESEARCH / DRAFT — static test-source audit; no test execution or modification  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** 64 test_*.py modules and three support modules  
**Parent:** Documents 361–375

---

## 1. Executive result

A lexical nondeterminism sweep was performed across all 64 test modules, followed by targeted source inspection of the most consequential matches and fixtures.

Observed results:
- no direct use of random-number APIs, UUID generation, secrets/token generation, OS entropy APIs, sleep-based waiting, explicit subprocess creation, or direct socket/network client calls was found in the test modules;
- the main wall-clock-sensitive assertion is in test_assessment_generation_limits.py: it parses an API-generated expiry query timestamp and requires it to be within 30 seconds of the current UTC time;
- another assessment test constructs an expiry one hour in the future; it is relative-time fixture data rather than a tight elapsed-time assertion;
- test_subject_engine_batch.py iterates a set of 12 subject IDs, so subtest/log order can vary with Python hash seed;
- test_optional_library_manifests.py iterates an expected-groups set, so subtest order can vary;
- test_engine_regression_200.py creates 200 unittest methods at module import using deterministic loops, fixed formulas and setattr; no random input generation was observed;
- the suite uses temporary directories/files and SQLite, including a shared RAG DB path reached by subject-engine domain_query routes;
- FastAPI TestClient paths can create internal worker threads even though the test files do not explicitly call threading.Thread;
- chemistry adapter tests and library-readiness tests are dependent on the exact installed package inventory;
- one symlink-ingestion test calls skipTest if the runner cannot create a symlink; on the Linux tmpfs profile this should normally be a required behavior, not an expected skip.

The default suite is mostly deterministic by source design, but it is not fully hermetic until dependency inventory, environment, time, temp paths, thread policy and shared cache/database behavior are fixed and measured.

No tests were executed. Findings below are static source observations and design requirements.

## 2. Audit method and limits

### 2.1 Static sweep

All 64 test_*.py modules were scanned for source patterns involving:
- datetime/date and wall-clock APIs;
- time/sleep/monotonic/perf-counter;
- random, UUID, secrets and OS entropy;
- environment reads and mutation;
- temporary files/directories and filesystem writes;
- SQLite/RAG database construction;
- threads, asyncio and subprocess;
- sockets, urllib, requests and httpx;
- skip decorators/skipTest;
- mocks/patching;
- path creation and text/binary writes.

Targeted manual inspection followed for:
- assessment expiry timestamps;
- subject engine route loops;
- dynamic 200-case regression test generation;
- temporary source ingestion and symlink rejection;
- chemistry optional adapter behavior;
- library readiness;
- voice alignment/provider mocks;
- Supabase and rate-limit environment patches;
- learning analytics dependency fakes.

This is not a full Python data-flow proof. Dynamic aliases, C-extension behavior and indirect time/network access may not be found by a lexical scan. Runtime telemetry remains required.

## 3. Nondeterminism inventory

| ID | Source | Observed behavior | Variability | Risk |
|---|---|---|---|---|
| ND001 | test_assessment_generation_limits.py | Parses expires_at timestamp from API query and compares datetime.now(timezone.utc) with a 30-second tolerance | Wall-clock delay/scheduling | Medium |
| ND002 | test_assessment_generation_limits.py | Builds an expiry timestamp using datetime.now(UTC) + one hour | Run timestamp differs | Low; relative fixture |
| ND003 | test_subject_engine_batch.py | Iterates new_subjects set in a subtest loop | Hash seed changes subtest order | Low for correctness; medium for reproducible logs |
| ND004 | test_optional_library_manifests.py | Iterates EXPECTED_GROUPS set | Hash seed changes subtest order | Low for correctness; medium for reproducible logs |
| ND005 | test_engine_regression_200.py | Defines 200 methods dynamically during module import | Test IDs generated at import | Low; deterministic but must be captured |
| ND006 | test_chemistry_optional_adapters.py | Branches on importlib.util.find_spec for chempy, sympy, rdkit and cantera | Installed package inventory changes path | High for cross-environment reproducibility |
| ND007 | test_library_readiness.py | Calls library_readiness and asserts package inventory count/availability | Installed package inventory changes result | Medium |
| ND008 | TestClient-based API tests | In-process ASGI testing may create worker/event-loop threads | Thread scheduling/event order | Medium for telemetry ordering |
| ND009 | test_universal_knowledge_ingestion.py | Creates a symlink and skips if OS/filesystem denies creation | Host filesystem capability | Medium; skip should be unexpected on supported Linux tmpfs |
| ND010 | subject-engine route tests | Some domain_query paths instantiate shared RAGKnowledgeBase and write SQLite state | DB path and test order/state | High if path not isolated |
| ND011 | VoiceEngine/API voice tests | Direct tests use temporary dirs; API factory can use process-configured cache path | Temp path and cache reuse | Medium |
| ND012 | environment patch tests | patch.dict changes process environment temporarily and restores it via cleanup | Test order/global process state | Medium if cleanup or thread overlap fails |
| ND013 | API import | MINDLOOM_ALLOWED_ORIGINS read at module import | Environment must precede import | High if late environment setup |
| ND014 | AIEngine import | python-dotenv may load .env during module import | Host files/environment | High; handled by source/credential isolation |
| ND015 | API cached factories | _ai, _orchestrator and _voice_engine use cached factory functions | Cross-test singleton/cache state | Medium; cache creation and reset need explicit receipt |
| ND016 | test support modules | subject_topic_benchmark and audit script insert repository root into sys.path | Import path order | Medium; deterministic only with fixed source root |
| ND017 | SQLite/temporary files | Tests use TemporaryDirectory and temporary DB/file paths | Filesystem/inode/order | Low when cleanup works |
| ND018 | optional native adapters | RDKit/Cantera/ChemPy/SciPy and other libraries may load native modules in feature tests | OS/ABI/package versions | Medium to high; pin exact image |

No direct test-module match was found for random.*, uuid.*, secrets.*, os.urandom, time.sleep, subprocess.Popen, or direct socket.connect/requests/httpx request calls in the static sweep. This does not rule out indirect operations in application methods or native dependencies.

## 4. Time and clock behavior

### 4.1 Tight 30-second assertion

In test_assessment_generation_limits.py, the expired-question filtering test:
1. calls the assessment endpoint;
2. extracts the expires_at timestamp from the query passed to the mocked service-row helper;
3. parses it as UTC;
4. compares it to datetime.now(timezone.utc);
5. asserts an absolute difference under 30 seconds.

This assertion depends on elapsed wall-clock time between timestamp creation and assertion. It can fail under a slow or heavily loaded runner even when the timestamp logic is correct.

Recommended future test design:
- inject or patch the API clock for this one test only; or
- capture a bounded before/after interval and assert the generated timestamp lies inside that interval with an explicit tolerance;
- avoid globally freezing time for the entire suite, because other code may depend on monotonic time or wall-clock semantics;
- preserve the intended API behavior while making the fixture deterministic.

No test change is authorized in this batch.

### 4.2 Relative future expiry fixture

The assessment submit-protection tests create a row expiry using current UTC time plus one hour. This is a relative fixture and should remain valid in normal test duration. It still means the raw fixture value differs across runs, so it must not be included in deterministic report content.

### 4.3 Clock policy

- Set process timezone to UTC.
- Use a monotonic parent deadline for runtime timeouts.
- Record wall-clock timestamps only in run-specific receipt fields.
- Do not use host wall-clock timestamps as deterministic source/test identity.
- Freeze only the specific API clock dependency where a test requires exact time.
- Do not monkeypatch time.time globally if timeout, async or rate-limit code uses monotonic clocks.

## 5. Randomness and hash-order behavior

### 5.1 Randomness scan

No direct random/UUID/secrets/OS entropy use was found in the test files. Test identifiers and learner IDs are fixed literals. Regression cases use deterministic arithmetic loops and fixed payloads.

### 5.2 Hash iteration

Two visible test-order sources use sets:
- new subject IDs in test_subject_engine_batch.py;
- expected optional manifest names in test_optional_library_manifests.py.

Set iteration order can vary between interpreter processes because of hash randomization. This changes subtest/log order but should not change the asserted result set.

Recommended:
- launch with an explicit deterministic hash seed using a command-line interpreter option compatible with isolated mode (for example, -X hashseed=0 after verifying the exact CPython build);
- record the hash-seed policy in the runtime identity;
- prefer sorted(set) in test loops in a future approved code change;
- never assume a fixed order merely because one run printed a particular order.

A fixed hash seed does not make arbitrary tests deterministic; it only stabilizes hash-dependent iteration.

## 6. Dynamic regression test generation

test_engine_regression_200.py:
- declares helper functions for generated tests;
- creates fixed numeric cases using range loops;
- binds expected values through default arguments in verifier functions;
- generates unique test method names;
- uses setattr to add 200 test methods to EngineRegression200Tests at module import;
- raises if a generated method name collides;
- uses deterministic inputs and independent expected-value formulas.

The test methods are created during import/discovery, not by a live provider or external data source.

Required runtime evidence:
- module import completes once;
- exactly the expected generated test IDs are present;
- no duplicate IDs;
- each ID appears once in the flattened suite;
- all generated IDs receive a terminal test outcome;
- the 200 generated cases are not counted as 200 source files or 200 separate test templates.

The PR0 discovery receipt must record both source template identity and runtime-expanded test IDs.

## 7. Filesystem fixture inventory

| Test area | Fixture pattern | Required boundary |
|---|---|---|
| benchmark checkpoint | TemporaryDirectory and JSON checkpoint files | TMPDIR only; cleanup after each test |
| knowledge retriever | TemporaryDirectory with local subject markdown | TMPDIR only; cleanup in tearDown |
| universal knowledge ingestion | TemporaryDirectory, markdown/PDF-like files and symlink | TMPDIR only; symlink creation must work in supported Linux profile |
| RAG knowledge base | Temporary SQLite DB under temp directory | Fresh DB per test fixture |
| subject-engine domain_query | Shared RAGKnowledgeBase path from environment | Unique MINDLOOM_RAG_DB per run; no source-root database |
| PDF ingestion | Temporary document paths | TMPDIR only; no external files |
| voice alignment | Temporary audio and JSON cache files | TMPDIR only |
| voice reliability | Temporary cache/model paths | TMPDIR only; no provider network |
| voice job API | Temporary audio file and fake storage rows | TMPDIR only; fake Supabase storage |
| writing/voice integration | Fake audio files in TemporaryDirectory | TMPDIR only; no real TTS provider |

Tests using TemporaryDirectory and explicit tearDown/context managers are structurally isolated. The runtime probe must still verify that no fixture leaks into the repository root or survives cleanup.

### 7.1 Shared RAG DB

test_subject_engine_batch.py contains:
- a route test that sends domain_query to every subject engine without replacing the shared RAG retrieval method;
- a 12-subject route test that also uses the shared RAG path;
- a separate test that patches RAGKnowledgeBase.retrieve to an isolated empty result.

Therefore the suite must set MINDLOOM_RAG_DB before interpreter startup. The database may be shared during one suite run, but must be unique to that run and removed after cleanup. A fresh run must never reuse a prior run's SQLite DB, WAL or SHM files.

### 7.2 Symlink fixture

test_universal_knowledge_ingestion.py creates a symlink inside a TemporaryDirectory and expects ingestion to reject the symlinked source. It calls skipTest if symlink creation is unavailable.

For the approved Linux profile:
- symlink creation in the writable tmpfs should be supported;
- the test should execute, not skip;
- if it skips, record SKIP_UNEXPECTED / HOST_CAPABILITY rather than silently treating it as a passing security test.

## 8. Environment and global state

### 8.1 Environment patching

Tests patch environment variables using unittest.mock.patch.dict. Several tests register patcher.stop with addCleanup, so values are restored after each test.

Important examples:
- rate limit tests patch MINDLOOM_RATE_LIMIT_MODE and related limits;
- assessment tests patch rate limit/cooldown values;
- Supabase header tests use clear=True and fake credentials;
- Gemini voice tests use fake provider configuration;
- voice reliability tests patch provider settings.

The runner must:
- supply a clean process environment before imports;
- omit all real credentials;
- allow tests to patch fake values locally;
- verify patches restore state after each test;
- run unittest serially in the initial profile;
- record environment variable names, not secret values.

### 8.2 Import-time captured configuration

MINDLOOM_ALLOWED_ORIGINS is read when api.index is imported. AIEngine may load dotenv at import. RAGKnowledgeBase captures DEFAULT_DB at import. The API voice factory can cache its first VoiceEngine instance.

Therefore the following must be fixed before discovery:
- MINDLOOM_ALLOWED_ORIGINS;
- MINDLOOM_RAG_DB;
- MINDLOOM_AUDIO_CACHE_DIR;
- HOME/TMPDIR;
- locale/timezone;
- provider keys absent;
- no .env in any visible parent/home path.

### 8.3 Cached factories

The API's cached _ai, _orchestrator and _voice_engine factories can retain objects across test methods. A future deterministic harness must record:
- whether each factory was called;
- whether its cache was cleared between tests;
- which environment/path values were captured at construction;
- whether a test patched the factory function or the returned object.

Do not clear caches globally without confirming the tests' intended lifecycle. Use test-specific patching/cleanup where needed.

## 9. Network and provider hermeticity

Static test inspection found explicit fake/mocked boundaries:
- Supabase API key/header tests patch urllib.request.urlopen;
- voice alignment tests inject a fake edge_tts module;
- Gemini provider tests inject a fake google.genai module/client;
- voice job API tests patch Supabase storage and voice engine factories;
- assessment/rate-limit tests patch AI and storage helpers;
- FastAPI TestClient calls routes in-process.

No test requires a live Groq, Supabase, Gemini, Edge-TTS or trusted-source network connection by design.

The sandbox must still deny all external network. A mocked test is not proof that an unpatched path cannot connect. Any successful external connection is FAIL_POLICY.

## 10. Threading and concurrency

The test source files do not explicitly start threading.Thread or asyncio tasks in the static sweep. However FastAPI TestClient/Starlette/AnyIO may create worker threads and event-loop portal threads internally.

Therefore:
- do not deny all clone/clone3 operations blindly;
- allow only the thread/process behavior proven necessary by a measured baseline;
- keep unittest execution serial in the first profile;
- record thread creation and peak task count;
- do not compare raw thread event order across runs;
- prevent subprocess execution independently of thread creation;
- use cgroup pids.max and whole-cgroup termination.

The parent must distinguish a new thread from a new executable child process.

## 11. Optional dependency determinism

### 11.1 Chemistry adapters

test_chemistry_optional_adapters.py branches based on importlib.util.find_spec:
- ChemPy path if installed;
- SymPy fallback if ChemPy absent but SymPy present;
- explicit unavailable response for RDKit if absent;
- explicit unavailable response for Cantera if absent.

Thus the test outcome and code path depend on installed package inventory. The PR0 default image must pin the exact dependency set. Do not inherit packages from the GitHub runner host or system Python.

### 11.2 Library readiness

test_library_readiness.py calls library_readiness and checks that the package inventory is non-empty and that the runtime scope is current-process-only. The availability count is environment-dependent. Pin the image and record the package inventory digest.

### 11.3 Learning analytics

test_learning_analytics.py injects fake pandas, pyBKT and River modules into sys.modules using patch.dict. These tests validate input/output contracts without requiring real learner analytics packages or live data. The patch context must restore sys.modules after each test.

### 11.4 Optional suites

Chemistry, NLP, OCR, audio and other optional adapter suites must use separate immutable images and policy profiles. Do not let an optional package appear on the host and change default test behavior.

## 12. Deterministic execution profile

Candidate profile for future implementation:
- CPython 3.12.16 exact build;
- immutable OCI image digest and package lock;
- UTC timezone and fixed UTF-8 locale;
- fixed working directory and explicit sys.path root;
- deterministic hash seed via CLI option compatible with isolated mode;
- serial unittest execution;
- no live network, provider credentials or database service;
- unique TMPDIR, RAG SQLite DB and audio cache per run;
- exact optional package inventory;
- parent monotonic timeout;
- captured test discovery IDs and dynamic test expansion;
- event ordering normalized by category/path/policy, not raw timestamp;
- per-test cleanup verified.

Do not globally freeze wall clock or seed all random sources unless a specific test requires it. The source scan found no direct random APIs, so introducing a global seed could alter behavior without benefit.

## 13. Finding registry

- DET001 — test depends on a tight wall-clock tolerance.
- DET002 — unordered set/dict iteration affects test/log order.
- DET003 — dynamically generated test IDs not reconciled.
- DET004 — optional dependency inventory changes expected path/result.
- DET005 — test writes outside TMPDIR.
- DET006 — temporary fixture is not cleaned up.
- DET007 — symlink-dependent security test skipped on supported Linux host.
- DET008 — shared RAG DB path not unique to run.
- DET009 — audio cache path not unique to run.
- DET010 — process environment patch not restored.
- DET011 — API import-time config set after import.
- DET012 — cached API factory retains unexpected object across tests.
- DET013 — live network/provider call occurs.
- DET014 — unexpected thread/process creation.
- DET015 — test outcome differs across equivalent pinned runs.
- DET016 — optional adapter skipped without profile authorization.
- DET017 — report includes run-specific values in deterministic digest.
- DET018 — runtime event ordering is compared byte-for-byte despite scheduling variance.

## 14. Acceptance gates

- [ ] All 64 test modules are covered by the nondeterminism inventory.
- [ ] No direct random/UUID/secrets/OS entropy or sleep API use remains unclassified.
- [ ] Tight assessment timestamp assertion has a deterministic test strategy.
- [ ] Set-based loops are sorted or hash seed is fixed and recorded.
- [ ] 200 generated regression test IDs are captured and reconciled.
- [ ] Exact package inventory is pinned; chemistry/library-readiness branches are deterministic.
- [ ] RAG DB and audio cache paths are unique per run and under TMPDIR.
- [ ] Temporary fixture cleanup is verified.
- [ ] Symlink security test runs on supported Linux profile without unexpected skip.
- [ ] Environment patches restore state; import-time values are set before discovery.
- [ ] Cached API factories are controlled and their lifecycle recorded.
- [ ] TestClient thread creation is allowed and distinguished from child process creation.
- [ ] Provider/network paths are mocked and external network is denied.
- [ ] Two equivalent runs produce the same test ID set and deterministic outcomes.
- [ ] No tests or source code were changed or executed in this research batch.

## 15. Next batch

**Batch 372 — PR0 Hermetic Test Fixture and Shared-State Isolation Matrix.**

- Audit per-test setup/teardown for all temporary files, RAG SQLite, audio cache, sys.modules, environment patches and API singleton caches.
- Define exact fixture ownership and cleanup order.
- Identify cross-test shared-state leakage and test-order dependencies.
- Specify per-test resource reset hooks without changing application semantics.
- Documentation-only; no tests or source modifications.


---

## Current-main supersession notice (Batch 375)

This document's counts and source observations are pinned to historical commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443. Current main is now 9fc8cbb210a758fcd88481487e007f64ad81f6ac (tree a14be715cb0614d1564bf00812a373df8ab0809e), 36 commits ahead. The current test tree has 65 test modules. Ten top-level test functions in tests/test_ai_engine_generation_retry.py (six) and tests/test_model_output_budgets.py (four) are not collected by the current python -m unittest discover -s tests -v workflow. See Batch 375 document 380 for the delta audit. Historical counts in this document remain valid only for its pinned commit; do not use them as current-main inventory.
