# PR0 Hermetic Test Fixture and Shared-State Isolation Matrix — Batch 372

**Document ID:** MINDLOOM-ARCH-377  
**Research batch:** 372  
**Status:** IN_RESEARCH / DRAFT — fixture lifecycle audit; no test execution or modification  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** 64 test_*.py modules and three support modules  
**Parent:** Documents 361–376

---

## 1. Executive result

The fixture lifecycle audit covered all 64 test modules for setUp/tearDown, addCleanup, TemporaryDirectory, TestClient, patch contexts, sys.modules, SQLite/RAG and cache reset patterns.

Measured static inventory:
- 13 TestClient constructions across seven test modules;
- 23 TemporaryDirectory constructions across ten test modules;
- four test classes allocate a TemporaryDirectory in setUp and clean it in tearDown;
- the other temporary directories are generally scoped with context managers;
- seven addCleanup calls were found in three test modules, primarily restoring process environment patches;
- no cache_clear call was found in the test modules;
- test modules patch sys.modules and os.environ using context managers in the relevant fake-provider/optional-dependency tests;
- one shared RAG database path is used by subject-engine route tests and must be unique to each complete suite run.

The main fixture risks are:
1. setUp-created temporary directories are cleaned only by tearDown, so an exception during setUp can bypass tearDown and leak the directory;
2. TestClient instances are created without explicit close/context-manager use; Starlette's exact portal lifecycle should be verified against the pinned version;
3. API cached factories and process-global module state have no explicit reset assertions;
4. the shared RAG database is intentionally shared during one run and must not persist across runs;
5. tests that patch environment/sys.modules must remain serial until cross-thread safety is proven.

The current unit suite should remain serial. Parallel execution, test sharding or reordering is not approved by this audit.

## 2. Fixture inventory

### 2.1 Temporary directories and files

Static counts from the 64 test modules:

| Metric | Count | Notes |
|---|---:|---|
| TemporaryDirectory constructions | 23 | Across ten test modules |
| setUp-owned TemporaryDirectory fixtures | 4 classes | knowledge retriever, RAG, universal ingestion, voice reliability |
| tearDown methods for those fixtures | 4 | Normal-path cleanup only |
| Context-managed TemporaryDirectory uses | 19 | Scope cleanup via with blocks |
| TestClient constructions | 13 | Across seven test modules |
| addCleanup calls | 7 | Across three test modules |
| cache_clear calls | 0 | No explicit API LRU cache reset found |

These counts are based on lexical source patterns, not observed runtime resource creation.

### 2.2 SetUp-owned temporary resources

| Test module | Resource | Current cleanup | Risk / recommendation |
|---|---|---|---|
| test_knowledge_retriever.py | TemporaryDirectory, biology folder, markdown note | tearDown calls cleanup | Add cleanup immediately after allocation so partial setUp failure cannot leak |
| test_rag_knowledge_base.py | TemporaryDirectory and SQLite DB | tearDown calls cleanup | Same; verify DB/WAL/SHM files removed |
| test_universal_knowledge_ingestion.py | TemporaryDirectory, markdown/PDF fixture and symlink | tearDown calls cleanup | Same; ensure symlink and outside fixture disappear |
| test_voice_engine_reliability.py | TemporaryDirectory and VoiceEngine cache | tearDown calls cleanup | Same; ensure generated audio/JSON/cache files disappear |

In unittest, tearDown is not guaranteed to run when setUp fails before completion. The future test-hardening change should register self.addCleanup(temp.cleanup) immediately after TemporaryDirectory creation, then remove duplicate teardown cleanup if appropriate. This is a recommendation only; no test was changed.

### 2.3 Context-managed temporary resources

The following modules use TemporaryDirectory in scoped contexts:
- test_benchmark_checkpoint.py;
- test_gemini_voice_provider.py;
- test_pdf_knowledge_ingestion.py;
- test_voice_alignment.py;
- test_voice_job_api.py;
- test_writing_voice_integration.py.

Context-managed fixtures should be checked for exceptions during file creation and ensure all generated paths remain beneath the temporary root.

## 3. TestClient lifecycle matrix

There are 13 TestClient constructions across:
- test_assessment_access.py;
- test_assessment_generation_limits.py;
- test_lesson_voice_failure_isolation.py;
- test_rate_limiting.py;
- test_student_access_boundaries.py;
- test_vercel_api.py;
- test_voice_job_api.py.

Observed:
- clients are generally created in setUp or inside test methods;
- no explicit client.close() call was found in the lexical fixture sweep;
- no TestClient instance is passed into a child process;
- tests call the ASGI app in-process rather than binding a real network server.

Required follow-up:
- inspect the exact pinned Starlette/FastAPI TestClient lifecycle;
- determine whether non-context-managed requests create and close a per-request portal or retain a persistent portal;
- if a persistent resource exists, use with TestClient(app) or addCleanup(client.close);
- record thread creation and verify no worker thread remains after each test;
- do not treat a TestClient call as external network access.

No persistent leak is asserted solely from the absence of close(); this remains a version-specific lifecycle verification item.

## 4. Process-global state isolation

### 4.1 Environment variables

| Test area | Patch pattern | Cleanup status |
|---|---|---|
| assessment generation limits | patch.dict(os.environ), started in setUp | addCleanup registered |
| rate limiting | helper patch.dict and setUp patcher | addCleanup registered |
| student access boundaries | setUp patch.dict | addCleanup registered |
| Supabase header tests | patch.dict(..., clear=True) | context-managed |
| Gemini voice tests | patch.dict(..., clear=True) | context-managed |
| voice reliability tests | patch.dict around provider settings | context-managed |

Required:
- keep the suite serial;
- verify original environment is restored after each test;
- ensure clear=True tests do not call functions that depend on run-level MINDLOOM_RAG_DB or MINDLOOM_AUDIO_CACHE_DIR unless they pass explicit temporary paths;
- assert no environment mutation remains after the suite.

### 4.2 sys.modules and fake dependencies

| Test area | Fake/patch | Cleanup |
|---|---|---|
| learning analytics | pandas, pyBKT, pyBKT.models, river, river.drift | patch.dict context |
| PDF ingestion | pypdf absent/fake PdfReader | patch.dict/patch context |
| voice alignment | fake edge_tts module | patch.dict context |
| Gemini voice provider | fake google.genai client | patch context |

The patch contexts restore dictionary entries. However, a module imported by another module while a fake is installed may retain a reference after the patch exits. Tests should keep fake imports local to the call path and assert the real module state is restored when needed.

### 4.3 sys.path

- tests.subject_topic_benchmark inserts the repository root at import time;
- scripts.audit_engine_dependencies inserts the repository root if missing;
- these are process-global changes and persist for the remainder of the process.

The runtime bootstrap must add the exact verified source root once. After discovery, verify that no unapproved writable path was inserted ahead of it. Do not reset sys.path blindly because imports already resolved from the pinned source root may rely on it.

### 4.4 Global API app and cached factories

The test suite imports a module-level FastAPI app shared by API tests. API helper factories include cached _ai, _orchestrator and _voice_engine functions.

Static observations:
- tests commonly patch these factories or downstream functions;
- no cache_clear call was found in test modules;
- no test currently documents a global cache-reset contract.

Required:
- capture whether each cached factory is invoked in each test;
- assert that provider-backed _ai is not constructed when no provider key is present;
- assert that _voice_engine is patched or uses the run-specific cache path;
- if a test invokes a cached factory, register cleanup or verify the object is safe to retain for the rest of the process;
- do not globally clear caches between arbitrary tests without checking intended object lifecycle.

### 4.5 GlobalCore and engine instances

Most engine tests create GlobalCore or subject engines in setUp or inside a test. Their state is local to the test instance. The 200 regression tests create a fresh GlobalCore in setUp for every generated method. This avoids sharing engine state between those generated test methods, but creates repeated construction overhead that must be measured.

## 5. SQLite and RAG fixture isolation

### 5.1 Isolated RAG unit tests

test_rag_knowledge_base.py:
- creates a TemporaryDirectory in setUp;
- constructs RAGKnowledgeBase with an explicit path under that directory;
- cleans the directory in tearDown;
- uses patch.object(rag_knowledge_base, DEFAULT_DB, database) for a shared-default-path test.

This is an appropriate fixture boundary, subject to setUp-failure cleanup.

### 5.2 Subject engine route tests

test_subject_engine_batch.py includes:
- one test routing domain_query across all 25 subjects without patching RAG retrieval;
- a 12-subject domain_query test that also reaches the shared RAG store;
- another test that patches RAGKnowledgeBase.retrieve to an isolated empty result.

The first two tests can initialize the module-level default RAG database. Therefore:
- set MINDLOOM_RAG_DB before interpreter startup;
- use one fresh run-specific path under TMPDIR;
- do not use repository-relative data/knowledge/mindloom_rag.sqlite3;
- record all SQLite/WAL/SHM writes;
- delete the DB after the full suite and verify no files remain;
- do not reuse DB across separate runs.

Within one serial suite run, the same temporary DB may be reused by the tests that exercise the shared default. If test order is changed or parallelism is introduced, per-test DB isolation must be added first.

## 6. Audio and voice fixture isolation

- VoiceEngine reliability tests allocate a TemporaryDirectory in setUp and cleanup in tearDown.
- Voice alignment tests use scoped TemporaryDirectory instances and fake edge_tts modules.
- Gemini provider tests use fake client objects and temporary paths.
- Voice job API tests use temporary audio files and in-memory fake storage rows.
- Writing/voice integration tests use a fake engine that writes synthetic audio files into scoped temp roots.
- API voice routes are generally patched to fake engines; process-level MINDLOOM_AUDIO_CACHE_DIR remains the safety fallback.

Required:
- no real provider call;
- all audio and metadata files under TMPDIR;
- no default cache under repository root or home;
- no cross-run audio cache reuse;
- file count/path inventory verified after each test group;
- provider modules patched only within their context.

## 7. Fixture ownership and cleanup order

Every fixture must have one owner and one cleanup path.

Recommended lifecycle:
1. allocate temporary root;
2. immediately register cleanup;
3. create files/DB/cache under root;
4. create engine/client/fixture objects;
5. run test;
6. close clients/threads if the pinned library requires it;
7. close SQLite connections;
8. remove files/directories;
9. verify root no longer exists;
10. record any cleanup failure as a test/infra failure.

Do not use both independent cleanup owners for the same path unless cleanup is idempotent. Do not let a fixture's destructor be the only cleanup guarantee.

## 8. Test-order and parallelism constraints

The current unittest suite is expected to execute serially.

Until proven otherwise, prohibit:
- pytest-xdist or parallel unittest execution;
- parallel execution of test modules sharing os.environ/sys.modules;
- test sharding that reuses the same RAG DB or audio cache;
- random test order;
- concurrent runs inside one writable TMPDIR.

Before enabling parallelism:
- isolate process-global environment and sys.modules per worker process;
- provide per-worker RAG DB and audio cache;
- ensure API app/cache state is per worker;
- verify no shared file or SQLite path collision;
- verify TestClient threads do not outlive a test;
- rerun order-permutation tests and compare outcomes.

## 9. Fixture cleanup verification report

The runtime probe should record per test or test class:
- fixture type and owner;
- root path class (never host absolute path in public report);
- created file/dir count;
- SQLite database/WAL/SHM paths;
- audio/JSON cache files;
- environment/sys.modules patch scope start/end;
- TestClient create/close events where observable;
- thread/task count before/after;
- cleanup callback execution;
- residual path count.

If per-test file instrumentation is too expensive, the initial profile may report per-test-class summaries plus run-level path inventory. Any residual file outside the approved run TMPDIR is a policy failure.

## 10. Finding registry

- FIX001 — setUp-created TemporaryDirectory lacks cleanup registration before later setup work.
- FIX002 — tearDown not reached after setUp failure and temp data remains.
- FIX003 — TestClient portal/thread/resource remains after test.
- FIX004 — environment patch not restored.
- FIX005 — fake sys.modules module remains after patch context.
- FIX006 — API cached factory persists unexpected object across tests.
- FIX007 — sys.path contains unapproved path after discovery.
- FIX008 — shared RAG DB path is outside TMPDIR or reused across runs.
- FIX009 — SQLite WAL/SHM or connection remains after cleanup.
- FIX010 — audio/cache file remains outside run TMPDIR.
- FIX011 — fake provider/module patch escapes its test scope.
- FIX012 — test parallelism races on process-global state.
- FIX013 — cleanup callback fails or residual temp path remains.
- FIX014 — test suite leaves child thread/task alive.
- FIX015 — GlobalCore/engine instance is unintentionally shared across test cases.

## 11. Acceptance gates

- [ ] All 64 test modules have fixture lifecycle classification.
- [ ] All 23 TemporaryDirectory constructions are accounted for.
- [ ] Four setUp-owned temp fixtures register cleanup before fallible setup operations.
- [ ] All 13 TestClient constructions have verified lifecycle/close behavior.
- [ ] Environment patchers restore original state.
- [ ] sys.modules fakes restore original module entries.
- [ ] sys.path ends in the approved source-root state.
- [ ] API cached factory usage is recorded; no unexpected singleton survives.
- [ ] RAG DB is unique per run and removed after cleanup.
- [ ] Audio cache is unique per run and removed after cleanup.
- [ ] No SQLite connection/WAL/SHM or worker thread survives test completion.
- [ ] Suite remains serial until process-global isolation is proven.
- [ ] No tests, source or runtime code were modified or executed in this batch.

## 12. Next batch

**Batch 373 — PR0 Test Order-Dependence, State-Leak Detection and Serial-to-Parallel Readiness Protocol.**

- Define order-permutation and repeated-run tests to detect cross-test state leakage.
- Audit global app, cached factories, sys.modules, environment, rate-limit state and shared RAG DB interactions.
- Define serial baseline and parallelization no-go conditions.
- Specify deterministic test-ID grouping and suite sharding only after isolation evidence.
- Documentation-only; no test execution or modification.


## 13. Normative lifecycle references and precise implications

This section pins the external behavior that informs the recommendations above. These references establish library semantics; they do not prove that MindLoom currently uses each behavior correctly.

### 13.1 unittest cleanup semantics

Python 3.12 documents that:
- tearDown runs after the test method, including when the test method raises;
- tearDown is not called when setUp fails;
- addCleanup callbacks are executed in reverse registration order;
- callbacks registered with addCleanup still run if setUp fails;
- enterContext registers the context manager exit callback on the cleanup stack;
- class/module cleanup has analogous failure-aware APIs.

Consequently, the four setUp-owned TemporaryDirectory fixtures are genuine partial-setup leak candidates unless cleanup is registered immediately after allocation. A tearDown-only cleanup is not sufficient when later setUp work can fail. The recommendation is source-level; no test has been changed or run.

### 13.2 patch.dict and import cache semantics

Python 3.12 documents patch.dict as restoring the mapping to its prior state when the patch scope exits. Python's import reference documents that sys.modules is checked before import search and that deleting a key does not destroy module objects still referenced elsewhere. Reimport can therefore create a second module object while old references survive.

The correct acceptance claim is limited: mapping restoration can be verified; complete process-state restoration cannot be inferred from it. The fixture receipt must also detect escaped references and singleton/cache retention. If this cannot be proven, process exit is the cleanup boundary.

### 13.3 TemporaryDirectory semantics

TemporaryDirectory removes its tree on context exit or cleanup, but cleanup can raise; ignore_cleanup_errors enables best-effort suppression. The PR0 acceptance profile must not suppress cleanup errors. It must inspect residual paths after cleanup. The Python documentation also warns about cleanup races and symlink-related behavior on platforms without symlink-attack-resistant rmtree.

### 13.4 SQLite connection and WAL semantics

Python 3.12 documents check_same_thread=True by default. If set to False, writes may need user serialization. That is not a substitute for independent connections or test isolation.

SQLite's WAL documentation explains that the WAL is a separate file, may contain committed transactions not yet checkpointed into the main DB, and normally disappears when the last connection closes cleanly. Abrupt process exit can leave the WAL file. Thus the test harness must not delete a live database tree or treat the main .db file alone as the full database state.

### 13.5 TestClient and Starlette thread pool

FastAPI documents that TestClient communicates with the ASGI app without opening an actual HTTP/socket connection. Starlette separately documents that synchronous endpoints, dependencies and background tasks can use AnyIO's worker thread pool. Therefore:
- TestClient itself is not evidence of external network use;
- app execution may still create internal worker threads;
- closing the client/lifespan and checking residual tasks/threads are separate controls;
- external egress must still be denied at the sandbox boundary.

### 13.6 Source references

1. [Python 3.12 unittest](https://docs.python.org/3.12/library/unittest.html) — TestCase, addCleanup, enterContext, class/module cleanup.
2. [Python 3.12 unittest.mock](https://docs.python.org/3.12/library/unittest.mock.html) — patch.dict restoration.
3. [Python 3.12 sqlite3](https://docs.python.org/3.12/library/sqlite3.html) — connection thread affinity and transaction control.
4. [Python 3.12 import system](https://docs.python.org/3.12/reference/import.html) — sys.modules cache and module object behavior.
5. [SQLite WAL](https://www.sqlite.org/wal.html) and [WAL file format](https://www.sqlite.org/walformat.html) — sidecar lifecycle and committed data.
6. [Python 3.12 tempfile](https://docs.python.org/3.12/library/tempfile.html) — TemporaryDirectory cleanup and cleanup-error behavior.
7. [Starlette thread pool](https://starlette.dev/threadpool/) — AnyIO worker-thread behavior.
8. [FastAPI TestClient](https://fastapi.tiangolo.com/reference/testclient/) — in-process ASGI client behavior.

### 13.7 Evidence classification

- The counts (13 TestClient, 23 TemporaryDirectory, four setUp-owned fixtures, seven addCleanup, zero cache_clear) are static source-inventory observations from Batch 372.
- The Python/SQLite/Starlette statements above are external library-contract facts.
- Whether a particular TestClient instance actually leaks, a particular SQLite connection remains open, or a fixture cleanup fails is NOT_EVALUATED until runtime telemetry is collected.
- No runtime cleanup, isolation or test pass is claimed.



---

## Current-main supersession notice (Batch 375)

This document's counts and source observations are pinned to historical commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443. Current main is now 9fc8cbb210a758fcd88481487e007f64ad81f6ac (tree a14be715cb0614d1564bf00812a373df8ab0809e), 36 commits ahead. The current test tree has 65 test modules. Ten top-level test functions in tests/test_ai_engine_generation_retry.py (six) and tests/test_model_output_budgets.py (four) are not collected by the current python -m unittest discover -s tests -v workflow. See Batch 375 document 380 for the delta audit. Historical counts in this document remain valid only for its pinned commit; do not use them as current-main inventory.
