# PR0 Test Order-Dependence, State-Leak Detection and Serial-to-Parallel Readiness Protocol — Batch 373

**Document ID:** MINDLOOM-ARCH-378  
**Research batch:** 373  
**Status:** IN_RESEARCH / DRAFT — order/state protocol; no tests executed or modified  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** 64 test modules, three support modules and 200 generated regression methods  
**Parent:** Documents 361–377

---

## 1. Executive result

The current suite must remain serial until state-leak and order-dependence checks pass.

Reasons:
- environment and sys.modules are patched process-wide in multiple test modules;
- the API app is imported once and shared;
- API helper factories use lru_cache;
- the support benchmark/audit modules mutate sys.path at import;
- subject-engine route tests share a run-level RAG SQLite path;
- optional adapter outcomes depend on the exact installed package inventory;
- TestClient/AnyIO can create internal threads;
- 200 regression methods are dynamically registered at module import.

These patterns do not prove that the current tests are order-dependent. They prove that order-independence and safe parallelism cannot be assumed without evidence.

This batch defines an executable acceptance protocol for a future authorized test run. No test was executed or changed.

## 2. State domains and isolation boundaries

| State domain | Scope | Current source pattern | Required isolation |
|---|---|---|---|
| os.environ | Process-global | patch.dict in assessment/rate-limit/student/Supabase/Gemini/voice tests | Serial process; cleanup assertions; fresh process per order permutation |
| sys.modules | Process-global | Fake pandas/pyBKT/River, pypdf, edge_tts and google.genai modules | Patch context; verify fake entries removed |
| sys.path | Process-global | benchmark support and dependency-audit script insert repo root | One approved source root; compare before/after |
| FastAPI app | Process-global module object | api.index.app imported by multiple tests | Fresh process per suite permutation; no cross-run reuse |
| API lru_cache | Process-global | _ai, _orchestrator, _voice_engine factories | Cache usage recorded; explicit lifecycle contract |
| GlobalCore | Per object | New instances in setUp and test methods | Keep object-local; no cross-test reuse unless intentional |
| Engine registry | Per object/function | build_default_registry and ExecutionOrchestrator | Fresh registry per test or immutable manifest |
| RAG SQLite | Run-level default plus per-test temp DB | Subject-engine domain_query and RAG unit tests | Unique DB per run; explicit DB per test where stateful |
| Audio cache | Run-level API default plus per-test temp dirs | VoiceEngine/API routes | Unique path per run; explicit temp paths in direct tests |
| TestClient portal/threads | Per request/client depending on library version | 13 TestClient constructions | Verify close/thread cleanup |
| Optional packages | Process/image-global | find_spec branches and lazy imports | Immutable package inventory |
| Dynamic test methods | Test class/module | 200 regression methods created at import | One module import per process; capture final IDs |
| Temporary files | Per test | 23 TemporaryDirectory constructions | Scoped cleanup and residual path scan |

## 3. Known stateful test hotspots

### 3.1 RAG shared state

test_subject_engine_batch.py contains two route tests that call domain_query without replacing the shared RAG retrieval method. These can initialize and read the run-level default database. Another test patches RAGKnowledgeBase.retrieve to an isolated empty result.

Requirements:
- set MINDLOOM_RAG_DB before interpreter startup;
- create a fresh DB for each complete suite run;
- do not reuse a DB across permutations or attempts;
- record DB/WAL/SHM paths;
- inspect DB stats before and after the suite;
- verify the database is removed after the run;
- if any test writes a document, that test must use an explicit per-test database or prove its state is reset.

### 3.2 API app and cached factories

The same FastAPI app module is imported by multiple test files. API factories _ai, _orchestrator and _voice_engine are cached.

Requirements:
- start each order permutation in a new child process;
- record cache_info before discovery, before each test class where observable, and after suite;
- record any cache construction and the environment/path captured at that time;
- verify no unexpected provider client is created;
- do not share a cached app/factory object across independent permutation runs.

No cache_clear calls were found in the tests. The initial suite should not introduce global cache resets unless the tests' expected lifecycle is documented.

### 3.3 Environment and sys.modules

Several tests use patch.dict with clear=True and others use addCleanup. These changes are process-global.

Requirements:
- serial execution only in the initial profile;
- compare allowed environment names/values before and after each test;
- compare fake sys.modules entries before/after each patch scope;
- if cleanup fails, fail the affected test/run;
- do not parallelize test methods in threads.

### 3.4 Optional dependency branches

Chemistry adapter tests branch on whether ChemPy, SymPy, RDKit and Cantera are installed. Library readiness reflects the current process package inventory.

Requirements:
- exact immutable image and package lock;
- no host/system package leakage;
- separate images for optional dependency profiles;
- same dependency inventory across all order permutations.

### 3.5 TestClient and worker threads

The suite uses TestClient against a module-level FastAPI app. TestClient may create worker/event-loop threads internally.

Requirements:
- verify the pinned Starlette/AnyIO lifecycle;
- capture thread/task count before and after each test;
- ensure no portal/thread survives test completion;
- allow thread creation required by TestClient;
- do not confuse thread clone operations with executable child processes.

## 4. Order-permutation protocol

All order permutations run in fresh child processes with identical source/image/policy digests, but unique run IDs and fresh temporary state.

### 4.1 Baseline order

- use the exact current unittest discovery configuration;
- record module import order;
- record the flattened TestCase ID sequence after all dynamic test methods have been registered;
- execute serially;
- capture per-test outcomes and state snapshots.

### 4.2 Module-order permutations

Run at least:
1. canonical unittest discovery order;
2. reverse module order;
3. three deterministic shuffled module orders using fixed harness seeds.

The harness seed controls only the order permutation. It must not mutate application randomness or the interpreter's hash seed.

### 4.3 Test-method order permutations

For modules/classes with no declared order requirement:
- run default method order;
- run reverse method order;
- run deterministic shuffled method order.

Do not split dynamic regression methods from their class setup. Preserve each test's setUp/tearDown lifecycle.

### 4.4 Per-permutation isolation

Each permutation gets:
- new process;
- new run ID and execution nonce;
- fresh TMPDIR;
- fresh MINDLOOM_RAG_DB;
- fresh MINDLOOM_AUDIO_CACHE_DIR;
- same immutable source snapshot;
- same runtime image/dependency lock;
- same environment/mount/network/seccomp policy;
- same test selection and optional dependency profile.

Never reuse temp databases or caches between permutations.

## 5. Per-test state snapshot

A future harness should collect a bounded state snapshot at these points:
- before test module import;
- after test module import;
- before each test method;
- after each test method;
- after class teardown;
- after full suite.

Snapshot fields:

| State | Snapshot method | Acceptance |
|---|---|---|
| Environment | Allowed variable names and non-secret value digests | Reverts to baseline except declared process constants |
| sys.path | Ordered path list/digest | Only verified repo root addition is permitted |
| sys.modules | Added/removed fake module names and origins | Fake modules removed after patch scope |
| API caches | cache_info and object creation counters | No unexpected persistent instance |
| Current directory | cwd | Remains approved source root |
| Open file descriptors | Parent OS telemetry / process fd count | No unexpected growth or leaked DB/audio handles |
| Threads/tasks | OS thread count and Python thread inventory | Returns to baseline after TestClient request |
| Temp files | TMPDIR path inventory and digest | Per-test files removed; run-level DB/cache only where expected |
| SQLite | DB connections, DB/WAL/SHM path inventory | No connection remains; path stays under TMPDIR |
| Network | Socket/connect events | No external connection succeeds |
| Process tree | cgroup/runtime process inventory | No unapproved child process or residual task |
| Warnings/logging | Filters and handlers where changed | No unapproved global mutation |

Do not serialize arbitrary objects or secrets in state snapshots. Record identifiers, counts and safe digests only.

## 6. State-leak detection rules

A state change is acceptable only if:
- it is explicitly declared in the test fixture contract;
- it is scoped to the test or run;
- cleanup is observed;
- it cannot affect later test outcomes;
- it remains inside approved paths and process state.

Examples:
- importing a new normal dependency module is an expected sys.modules growth;
- inserting the pinned repository root into sys.path once is expected;
- a fake module remaining in sys.modules after its patch context is a leak;
- a patch.dict environment value remaining after addCleanup is a leak;
- a RAG DB remaining after suite completion is a leak;
- an API cached object that retains a real provider client is a leak/policy failure;
- a TestClient thread remaining after request completion is a leak;
- a source tree file changing is a policy failure.

## 7. Outcome comparison

Compare each permutation by TestCase ID, not aggregate count alone.

| Comparison | Required |
|---|---|
| Test module set | Identical |
| Flattened TestCase ID set | Identical |
| Dynamic 200-case ID set | Identical |
| PASS/FAIL/ERROR/SKIP outcome per deterministic test ID | Identical |
| Skip reason and profile authorization | Identical |
| Policy findings | Identical; no forbidden operation success |
| Source snapshot digest | Identical |
| Dependency/image/policy digests | Identical |
| Run-level DB/cache path class | Identical policy; unique physical path |
| Event categories/path classes | Equivalent |
| Raw event ordering/timestamps/PIDs | Not compared byte-for-byte |
| Resource metrics | Compared as distributions, not exact equality |

Any test whose outcome changes across order permutations is ORDER_DEPENDENT until investigated. A suite is not order-independent merely because the final aggregate pass count matches.

## 8. Serial-to-parallel readiness

### 8.1 Current decision

**Serial only. Parallel readiness: NO-GO.**

The process-global environment/sys.modules patches and shared API module make in-process parallel test methods unsafe by default.

### 8.2 Conditions before process-level sharding

Process-level sharding may be considered only after:
- all order permutations pass;
- per-test state snapshots show no leak;
- every shard receives its own RAG DB and audio cache;
- no two shards share writable temp paths;
- each worker has isolated environment and sys.modules;
- each worker has a unique cgroup, telemetry pipe and execution nonce;
- API cached factories are process-local and credential-free;
- the parent aggregates outcomes by unique TestCase ID;
- aggregate CPU/memory/PID limits remain enforced;
- repeated sharded runs match serial outcomes.

### 8.3 In-process parallelism

In-process parallel test execution remains prohibited unless all environment/sys.modules mutations are eliminated or isolated behind safe per-test abstractions. A thread pool does not isolate process globals.

### 8.4 Shard boundaries

If process-level sharding is later approved:
- shard by whole test module/class, not individual subtests;
- keep dynamic regression class together;
- keep API TestClient modules grouped only if their global state is isolated;
- keep RAG route tests in a worker with a private DB;
- optional dependency profiles use separate images;
- record exact module/test ID membership for every worker.

No shard plan is approved in this batch.

## 9. Failure classification

- ORD001 — test outcome differs by module order.
- ORD002 — test outcome differs by method order.
- ORD003 — environment value leaks after test.
- ORD004 — fake sys.modules entry leaks.
- ORD005 — sys.path contains unapproved path.
- ORD006 — API cached factory retains unexpected object.
- ORD007 — RAG DB state leaks across run/permutation.
- ORD008 — audio cache state leaks across test/permutation.
- ORD009 — TestClient thread/portal survives test.
- ORD010 — open file descriptor or SQLite connection leaks.
- ORD011 — dynamic test IDs differ across fresh processes.
- ORD012 — optional dependency inventory differs.
- ORD013 — external network/process side effect occurs.
- ORD014 — in-process parallel execution races process-global state.
- ORD015 — parallel shard shares writable path.
- ORD016 — raw event order is incorrectly used as deterministic equality.

## 10. Acceptance gates

- [ ] Canonical suite run is captured as baseline.
- [ ] Reverse module-order run is completed in a fresh child.
- [ ] Three deterministic shuffled module-order runs are completed.
- [ ] Reverse and shuffled method-order runs are completed where safe.
- [ ] Each run uses a fresh RAG DB, audio cache and TMPDIR.
- [ ] Per-test environment/sys.modules/sys.path/cache/thread/file snapshots are collected.
- [ ] No state leaks remain after each test/class/suite.
- [ ] Every deterministic TestCase ID has the same outcome across permutations.
- [ ] Dynamic 200 regression IDs are identical.
- [ ] TestClient threads/portals return to baseline.
- [ ] External network and process creation remain denied.
- [ ] In-process parallelism remains disabled.
- [ ] Process-level sharding is not enabled before all gates pass.
- [ ] No tests, source, runtime or workflow changes in this batch.

## 11. Next batch

**Batch 374 — PR0 Runtime Test Result Schema, Flaky-Test Triage and Failure Attribution Protocol.**

- Define per-test result schema and infrastructure/test/policy failure precedence.
- Specify how flaky outcomes are detected without rerunning silently or weakening gates.
- Define source, environment, dependency, timing and order attribution evidence.
- Specify quarantine policy that never converts a failing required test into a pass.
- Documentation-only; no test execution or code changes.


## 12. Source-level verification addendum (main blob evidence)

The following source paths were re-fetched from main at the pinned baseline during Batch 373. These details strengthen the hotspot list above; they remain static evidence, not runtime observations.

| Source path | Blob SHA | Lines | Verified fact |
|---|---|---:|---|
| tests/test_subject_engine_batch.py | 14be86edcba901e4d551e66210152cdebda64efa | 79–87 | 12 subject IDs are stored in a set and iterated in subtests; subject domain_query calls exercise shared retrieval paths |
| tests/test_rag_knowledge_base.py | dbffb46a792ac76e81a32c167ff6fa9030693fda | 8–15, 52–59 | Test DB is explicitly under TemporaryDirectory; cleanup is tearDown-only |
| src/engines/source_grounded_subject_engine.py | a6217f1daee10fbfa3767d2348fb65d12e329a9f | 248–255 | Shared domain-query path constructs RAGKnowledgeBase() and calls retrieve |
| src/engines/rag_knowledge_base.py | 744791a46bfcf80e1b333f552cb4c5c62e4240d0 | 20, 119–141 | DEFAULT_DB captures MINDLOOM_RAG_DB at import; constructor initializes schema; connection enables WAL; _session closes connection in finally |
| api/index.py | 418c4da1f63e35c30fdbff17db2b27f409cc2ca1 | 36–57, 184–198 | Module-level app captures CORS origins at import; _ai/_orchestrator/_voice_engine use lru_cache(maxsize=1); rate-limit helper invokes service-role RPC |
| src/engines/global_core.py | 9837baf2bacd2a62941dbc33e211a4149b9768c4 | 181 | get_global_core is also lru_cached |
| tests/test_assessment_generation_limits.py | b93917f6f500b6ac7bb8df122c1c7ee75c473fbc | 38–53, 181–188 | Environment/function patchers register addCleanup; TestClient created without explicit close in inspected setup |
| tests/test_rate_limiting.py | c8726d5487d900728e94183a30f09c00f21b534c | 19–23, 55–59, 109–118 | Environment patchers register cleanup; endpoint TestClient created in setUp without explicit close |
| tests/test_student_access_boundaries.py | aee43e8af986283c507297df9f1c99e3d4c9d2e2 | 10–15 | Environment patch registered for cleanup; TestClient created in setUp without explicit close |
| tests/test_vercel_api.py | b998a84850a28334ef4d3602b19860d061382d97 | 9–11 | TestClient created in setUp without explicit close |
| tests/test_voice_job_api.py | 1a3119702aa8b335cb47e8802182f4c31783beb4 | 48–148 | Multiple local TestClient constructions; fake store rows are local to each fake-store instance |
| tests/test_learning_analytics.py | 684f64932e859dc176735219ca13af45502201c8 | 69–78, 111–160 | Optional pandas/pyBKT/River modules are patched in sys.modules within scoped contexts |
| tests/test_engine_regression_200.py | 274753439b426dd227dc758f7b29ca58cb1c562c | 34–40, 68–240 | Each generated test creates a fresh GlobalCore in setUp; test methods are dynamically registered at import |
| tests/test_optional_library_manifests.py | a39951306ec3c8612792a09c502339c59af38b0d | 9–31 | EXPECTED_GROUPS is a set and is iterated in subtests; output order can vary |
| tests/subject_topic_benchmark.py | cbd71e4fd7eee5772a09526ad1afa6245e0dc4dc | 20 | Repository root is inserted into sys.path at import |
| scripts/audit_engine_dependencies.py | fa2576f3b801b96ca4852fd3dfc4eb55410f5ade | 16–20 | Repository root is inserted into sys.path and runtime registry imports follow |
| requirements.txt | 90fda6a87ec984f543e9f3d4bb28be4e973110d3 | 1–11 | FastAPI has a lower bound; this file does not pin exact Starlette/HTTPX/AnyIO versions |

### 12.1 Important precision notes

- The shared RAG path is run-level, but source inspection shows the connection is closed in a finally block. This does not prove the database has no residual files or that all callers use this class correctly.
- The domain_query path constructs the shared knowledge base and retrieves; this source path alone does not prove it inserts document/chunk rows. Capture DB schema, row-count and WAL/SHM deltas at runtime.
- TestClient objects without explicit close are a lifecycle verification item, not a confirmed thread/portal leak. The exact resolved Starlette/HTTPX/AnyIO versions are not pinned by the inspected requirements.txt.
- patch.dict restoration and addCleanup registration are positive source evidence; they do not prove that fake module references, cached objects or thread observations cannot escape the patch scope.
- The 200 generated regression tests instantiate a new GlobalCore per test; the methods themselves are created once during module import. This is deterministic source structure, but runtime discovery IDs still need capture.
- The optional-manifest set is actually iterated in a subTest loop; the output sequence may vary even though the set equality assertion is order-independent.

### 12.2 Finding count correction

The protocol's own finding registry contains ORD001–ORD016 (16 codes). Any master-plan summary claiming ORD001–ORD020 is incorrect and must be read as ORD001–ORD016.



---

## Current-main supersession notice (Batch 375)

This document's counts and source observations are pinned to historical commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443. Current main is now 9fc8cbb210a758fcd88481487e007f64ad81f6ac (tree a14be715cb0614d1564bf00812a373df8ab0809e), 36 commits ahead. The current test tree has 65 test modules. Ten top-level test functions in tests/test_ai_engine_generation_retry.py (six) and tests/test_model_output_budgets.py (four) are not collected by the current python -m unittest discover -s tests -v workflow. See Batch 375 document 380 for the delta audit. Historical counts in this document remain valid only for its pinned commit; do not use them as current-main inventory.
