# PR0 Test Order-Dependence, State-Leak Detection and Serial-to-Parallel Readiness Protocol — Batch 373

**Document ID:** MINDLOOM-ARCH-378  
**Research batch:** 373  
**Status:** IN_RESEARCH / DRAFT — read-only source audit and test strategy; no tests executed or modified  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 371–377  
**Scope:** source-backed review of identified shared-state hotspots, plus the 64-module inventory from Batch 371

---

## 1. Executive result

This batch re-opened the highest-risk source paths from Batch 371/372 and verified their current contents on main. The source evidence confirms several distinct forms of shared state; it does not establish that any test currently fails or that a runtime leak has occurred.

### Confirmed source facts

1. tests/test_subject_engine_batch.py iterates a literal set of 12 subject IDs at line 84. This changes subtest execution/log order across hash seeds. The same file routes domain_query across subject engines, and those paths can reach the shared RAG store.
2. src/engines/source_grounded_subject_engine.py constructs RAGKnowledgeBase() inside the shared domain-query retrieval path (line 251). src/engines/rag_knowledge_base.py captures DEFAULT_DB from MINDLOOM_RAG_DB at module import (line 20), creates the DB directory/object on construction (lines 119–121), enables WAL mode (line 128), and closes every connection in a finally block in _session (lines 134–141).
3. tests/test_rag_knowledge_base.py uses an explicit TemporaryDirectory DB path, but its setUp allocates the directory before constructing RAGKnowledgeBase and cleanup exists only in tearDown. A failure during setUp can bypass tearDown.
4. Four previously inventoried test classes allocate TemporaryDirectory in setUp and rely on tearDown. Those are partial-setup cleanup candidates, not observed leaks.
5. api/index.py creates one module-level FastAPI app, captures MINDLOOM_ALLOWED_ORIGINS during import, and defines three maxsize=1 lru_cache factories: _ai, _orchestrator and _voice_engine. No cache_clear call was found in test modules in Batch 372.
6. tests/test_assessment_generation_limits.py, tests/test_rate_limiting.py and tests/test_student_access_boundaries.py use addCleanup to restore environment/function patches, but create TestClient instances without an explicit close call in the inspected test setup.
7. tests/test_vercel_api.py also creates a TestClient in setUp without explicit close. tests/test_voice_job_api.py constructs TestClient objects locally in several methods and does not explicitly close them in the inspected source.
8. tests/test_learning_analytics.py uses patch.dict(sys.modules, ...) around fake pandas/pyBKT/River modules. The mapping restoration is scoped; whether any fake object escapes into a long-lived reference remains a runtime question.
9. tests/subject_topic_benchmark.py inserts the repository root into sys.path at import time. scripts/audit_engine_dependencies.py also inserts the root if absent and then imports/constructs runtime components. The latter is not a safe PR0 static parser and must not be run as part of source discovery.
10. requirements.txt uses lower-bounded FastAPI and does not pin Starlette/httpx in the file inspected. Exact TestClient/portal behavior therefore cannot be assumed from source alone; a verified image/lock is still absent.

### Decision

Keep the first PR0 profile serial. Do not enable parallel unittest, pytest-xdist, module sharding or concurrent suite runs against one RAG DB/audio cache until the isolation and order-permutation gates in this document pass. Do not claim that TestClient instances leak: the absence of explicit close is a source observation; exact behavior depends on the pinned FastAPI/Starlette/HTTPX versions and must be verified.

## 2. Source evidence register

| Source path | Main blob SHA | Exact relevant lines | Finding |
|---|---|---:|---|
| tests/test_subject_engine_batch.py | 14be86edcba901e4d551e66210152cdebda64efa | 79–87 | Literal set iteration; each subject route is invoked in subtests |
| tests/test_rag_knowledge_base.py | dbffb46a792ac76e81a32c167ff6fa9030693fda | 8–15, 52–59 | Per-test DB path, but tearDown-only temp cleanup |
| src/engines/source_grounded_subject_engine.py | a6217f1daee10fbfa3767d2348fb65d12e329a9f | 248–255 | RAGKnowledgeBase constructed during shared retrieval |
| src/engines/rag_knowledge_base.py | 744791a46bfcf80e1b333f552cb4c5c62e4240d0 | 20, 119–141 | Import-time DB default; WAL; connection closes in finally |
| api/index.py | 418c4da1f63e35c30fdbff17db2b27f409cc2ca1 | 36–57, 184–198 | Import-time CORS origins; three cached factories; remote rate-limit RPC |
| src/engines/global_core.py | 9837baf2bacd2a62941dbc33e211a4149b9768c4 | 181 | Cached get_global_core factory |
| tests/test_assessment_generation_limits.py | b93917f6f500b6ac7bb8df122c1c7ee75c473fbc | 38–53, 181–188 | Environment/function patch cleanup; TestClient created without explicit close |
| tests/test_rate_limiting.py | c8726d5487d900728e94183a30f09c00f21b534c | 19–23, 55–59, 109–118 | Environment patch cleanup; TestClient created without explicit close |
| tests/test_student_access_boundaries.py | aee43e8af986283c507297df9f1c99e3d4c9d2e2 | 10–15 | Environment patch cleanup; TestClient created without explicit close |
| tests/test_vercel_api.py | b998a84850a28334ef4d3602b19860d061382d97 | 9–11 | TestClient created in setUp without explicit close |
| tests/test_voice_job_api.py | 1a3119702aa8b335cb47e8802182f4c31783beb4 | 48–148 | Multiple local TestClient constructions; fake store is test-local |
| tests/test_learning_analytics.py | 684f64932e859dc176735219ca13af45502201c8 | 69–78, 111–160 | Scoped sys.modules fakes |
| tests/test_engine_regression_200.py | 274753439b426dd227dc758f7b29ca58cb1c562c | 34–40, 68–240 | Fresh GlobalCore in each generated test; 200 methods registered at module import |
| tests/test_optional_library_manifests.py | a39951306ec3c8612792a09c502339c59af38b0d | 9–31 | Iterates EXPECTED_GROUPS set in subtests; output order can vary |
| tests/subject_topic_benchmark.py | cbd71e4fd7eee5772a09526ad1afa6245e0dc4dc | 20 | Import-time sys.path insertion |
| scripts/audit_engine_dependencies.py | fa2576f3b801b96ca4852fd3dfc4eb55410f5ade | 16–20 | sys.path insertion and runtime imports |
| requirements.txt | 90fda6a87ec984f543e9f3d4bb28be4e973110d3 | 1–11 | FastAPI lower bound; no exact Starlette/httpx lock in this file |

Line numbers refer to the pinned main blobs above. They are not claims about another branch or a future source revision.

## 3. Distinguish order variation from state leakage

These are different failure classes and must not be conflated.

### 3.1 Nondeterministic ordering only

A set iteration may change the order in which subtests run while preserving the same values and final assertions. Examples:
- 12 subject IDs in test_subject_engine_batch.py;
- optional manifest names in test_optional_library_manifests.py.

Required treatment:
- record actual subtest order in diagnostic mode;
- compare outcome sets rather than raw log ordering where order is not semantically meaningful;
- retain a deterministic hash-seed policy for reproducible logs;
- do not interpret order variation as a correctness failure by itself.

### 3.2 Shared mutable state

A prior test may change an environment variable, module registry, cached object, SQLite row, filesystem path or global app state that changes a later test's result.

Required treatment:
- capture protected-state baselines;
- run tests alone and in ordered pairs;
- compare A→B with B→A and fresh-process runs;
- preserve the test ID and state-domain delta that caused divergence;
- never hide an order dependency by automatically resetting every global.

### 3.3 Shared immutable state

The module-level FastAPI app and imported function/class definitions are intentionally shared within one interpreter. Sharing is not inherently a defect. The risk arises when tests mutate their configuration or objects, or when mutable resources are attached to those shared objects.

The report must distinguish:
- IMMUTABLE_SHARED;
- MUTABLE_SHARED_WITH_OWNER;
- MUTABLE_SHARED_UNOWNED;
- PROCESS_SCOPED;
- RUN_SCOPED;
- TEST_SCOPED.

## 4. RAG/SQLite order-dependence analysis

### 4.1 Verified call path

- DEFAULT_DB is calculated when rag_knowledge_base.py is imported.
- SourceGroundedSubjectEngine's domain retrieval path constructs RAGKnowledgeBase() and calls retrieve.
- RAGKnowledgeBase.__init__ initializes the schema.
- _connect sets journal_mode=WAL.
- _session closes the connection in a finally block.

This means the route tests can touch one shared default DB path, and each retrieval may create/open/initialize/close a database connection. The code path does not establish that every domain_query writes learner or document rows. The default DB's exact data delta must be observed at runtime.

### 4.2 Current test boundaries

- test_rag_knowledge_base.py explicitly supplies a database under its TemporaryDirectory; it does not need the global default for its main fixture.
- test_subject_engine_batch.py exercises domain_query across subjects without patching the shared RAG retrieval path in every test.
- The run-level MINDLOOM_RAG_DB must therefore be set before interpreter startup.
- One unique DB per complete run is the current safe containment boundary.
- Do not share that file across concurrent worker processes.
- Do not assume that deleting only the main .sqlite file is enough; inspect WAL/SHM/journal sidecars after all connections close.

### 4.3 Required state-delta probes

Capture before and after each RAG-using test:
- resolved DB path and whether it existed;
- main DB file existence/size/hash;
- journal mode;
- tables/schema digest;
- document/chunk row counts;
- WAL/SHM/journal sidecar inventory;
- connection-open/close receipt if observable;
- path containment under run root.

Expected baseline for the source-only route tests must be derived from the actual fixture semantics, not guessed. If the only changes are expected schema initialization, classify them as a known run-owned state delta. If document rows, chunks or unexpected files change, report the exact test ID and stop treating the DB as read-only shared state.

## 5. API global state and order interactions

### 5.1 Import-time CORS configuration

api/index.py creates app at import and computes origins from MINDLOOM_ALLOWED_ORIGINS at that time. Later patch.dict changes to the environment do not rebuild middleware configuration. Therefore:
- the process environment must be established before importing api.index;
- tests in one process cannot assume changing MINDLOOM_ALLOWED_ORIGINS per test changes the existing app;
- origin-configuration variants require separate process/app construction or a reviewed factory, not environment patching after import.

### 5.2 Cached factories

The API defines lru_cache(maxsize=1) for _ai, _orchestrator and _voice_engine. GlobalCore also exposes a cached get_global_core. The test-source sweep found no cache_clear calls in test modules.

This is a risk signal, not proof that these caches are populated or contaminated:
- many API tests patch the factory or lower-level dependency;
- subject-engine tests instantiate GlobalCore directly;
- the runtime receipt must record cache hits, misses and cache contents/identity where safe;
- if a cached object is created with a test-specific path or fake dependency, the process must be considered contaminated unless a safe reset is proven.

Do not call cache_clear blindly in a future harness: clearing a cache does not destroy objects already held by request handlers, closures or module globals.

### 5.3 Rate-limit state

api/index.py's _consume_rate_limit calls the Supabase service-role RPC. The rate-limit endpoint tests patch _consume_rate_limit in the inspected cases, and unit-level tests exercise local configuration/bucket functions. The no-network policy remains mandatory: a missed mock must fail closed at the OS egress boundary, not silently contact a real Supabase project.

### 5.4 TestClient lifecycle caveat

The inspected API tests construct TestClient instances without explicit close/context-manager use. This alone does not prove a persistent thread/portal leak. Exact behavior depends on the resolved Starlette/HTTPX versions and whether the context manager/lifespan is used. requirements.txt does not pin those exact versions.

Before changing tests:
- resolve exact FastAPI, Starlette, HTTPX and AnyIO versions from the approved immutable environment;
- inspect the matching source implementation;
- test non-context-managed request and context-managed lifespan behavior;
- measure thread/task/file-descriptor deltas;
- only then choose with TestClient or addCleanup(client.close).

## 6. Environment, sys.modules and sys.path

- The environment patchers in assessment/rate-limit/student-access tests register cleanup. LIFO cleanup order means later function patches are stopped before the earlier environment patch is restored.
- learning_analytics tests use patch.dict on sys.modules for optional fake dependencies. The dictionary patch is scoped, but escaped object references are not ruled out by the source.
- tests/subject_topic_benchmark.py inserts the repository root into sys.path at import.
- scripts/audit_engine_dependencies.py conditionally inserts the root and imports runtime registry/engine modules; it is an execution-backed audit script, not a static discovery tool.

Required process receipt:
- environment variable names and safe value digests before import;
- sys.modules key/object identity baseline for the modules patched by tests;
- sys.path before and after support-module import;
- import order and module source path;
- whether a fake module/object remains reachable after its patch context;
- whether a cached factory retains a reference to a fake object.

The harness must not attempt to make all these states clean by deleting arbitrary sys.modules keys or reloading api.index. That can create multiple module objects and leave stale references in other imports.

## 7. Order-dependence experiment matrix

The future runtime harness should run these as isolated diagnostic experiments, not as an automatic rewrite of the suite.

| ID | Experiment | Comparison | Required interpretation |
|---|---|---|---|
| ORD001 | Test A alone in fresh process | A outcome/state vs baseline | Establish isolated reference |
| ORD002 | Test B alone in fresh process | B outcome/state vs baseline | Establish isolated reference |
| ORD003 | A then B in one process | B vs ORD002 | Detect A→B contamination |
| ORD004 | B then A in one process | A vs ORD001 | Detect B→A contamination |
| ORD005 | A twice in one process | second A vs first A | Detect self-contamination |
| ORD006 | A twice in separate processes | outcome/state parity | Detect process-global reset boundary |
| ORD007 | Full suite in canonical order | per-test outcome/state | Serial baseline |
| ORD008 | Full suite in alternate deterministic order | per-test outcome/state | Detect order-dependent failures |
| ORD009 | Same suite with fixed hash seed | ID/order/outcome digest | Stabilize hash-dependent logs |
| ORD010 | Same suite with a different hash seed | outcome set vs ORD009 | Ensure set order does not change correctness |
| ORD011 | RAG route group repeated | DB schema/row/sidecar deltas | Detect shared-store mutation |
| ORD012 | API tests in separate process | cache/app/env state vs suite process | Identify process-boundary benefit |
| ORD013 | Optional module fake test followed by dependent import | sys.modules and object identity | Detect escaped fake module |
| ORD014 | Voice API test followed by another voice test | audio/cache path and factory identity | Detect cache contamination |
| ORD015 | TestClient API class repeated | thread/task/fd deltas | Detect resource accumulation |
| ORD016 | Support module imported before/after test discovery | sys.path/import resolution | Detect import-path order dependency |
| ORD017 | RAG DB run A then fresh run B | DB root/content/path digest | Prove cross-run separation |
| ORD018 | Test that changes environment followed by import-time-config test | app middleware/config identity | Detect late environment mutation |
| ORD019 | Repeated 200-test discovery in fresh processes | exact generated test ID set | Verify deterministic expansion |
| ORD020 | Test suite with one test intentionally failing after fixture setup | residual resources | Verify failure-path cleanup |

For every mismatch, preserve both test IDs, run IDs, source hashes, environment/profile digest, state-domain delta and first divergent event. Do not automatically retry until a green outcome appears.

## 8. Serial-to-parallel readiness gates

### 8.1 Current status

<badge>NO_GO</badge> Parallel execution is not approved.

Reasons:
- process-global environment and sys.modules patching exists;
- one run-level RAG DB is used by subject route tests;
- API app and cached factories are module-global;
- TestClient lifecycle has not been measured against a pinned dependency set;
- per-test cleanup gaps remain;
- no order-permutation experiment has been executed;
- no per-worker DB/audio-cache ownership has been implemented or tested.

### 8.2 Minimum prerequisites before any parallel experiment

1. A pinned immutable image and exact FastAPI/Starlette/HTTPX/AnyIO package versions.
2. One fresh child process per worker, with independent environment, sys.modules, sys.path and app/factory state.
3. A unique RAG DB per worker, never shared across worker processes.
4. A unique audio/cache root per worker.
5. No worker may write to the immutable source snapshot.
6. All TestClient and background-task lifetimes are measured and bounded.
7. All temp fixtures have failure-safe cleanup registration.
8. The full serial suite passes twice in clean processes with identical deterministic test-ID and outcome projections.
9. A→B/B→A and same-process repeat experiments show no unexplained contamination.
10. Per-worker telemetry and parent cleanup are complete; one worker's timeout/cancellation cannot leave descendants or files behind.
11. The owner explicitly approves a bounded parallel experiment after the serial evidence is reviewed.

### 8.3 Safe progression

- Stage P0: serial canonical run (current target).
- Stage P1: serial order-permutation diagnostics in fresh processes.
- Stage P2: isolated process-per-module experiments with separate DB/cache roots.
- Stage P3: small fixed worker count, only for modules proven independent.
- Stage P4: broader sharding after repeated deterministic outcomes and resource measurements.

Do not jump from P0 to P3 because the tests happen to pass once.

## 9. Corrective recommendations, ranked

| Priority | Issue | Evidence | Future action | Approval |
|---|---|---|---|---|
| P0 | setUp temp cleanup is not failure-safe in four classes | Batch 372 + test source | register cleanup immediately after allocation | code approval required |
| P0 | RAG default DB path captured at import and used by route tests | source-grounded engine + RAG KB | set unique run path before import; observe DB deltas | harness approval required |
| P0 | API CORS config captured at module import | api/index.py lines 36–43 | seed environment before import; separate process for config variants | harness approval required |
| P1 | TestClient instances have no explicit close in inspected tests | seven modules / 13 constructions from Batch 372 | verify pinned Starlette behavior, then use context/cleanup where appropriate | source change approval required |
| P1 | cached API factories have no test cache-clear receipt | api/index.py lines 46–57 | instrument cache use and prove safe lifecycle | harness approval required |
| P1 | sys.modules fake modules may escape via references | test_learning_analytics.py | inspect dependency import and object retention; process-isolate if uncertain | harness approval required |
| P1 | support module mutates sys.path | subject_topic_benchmark.py line 20 | allowlist exact root and record path diff | harness approval required |
| P2 | set-based subtest order varies | subject batch + optional manifests | sort only in approved code change or normalize outcome summaries | source change approval required |
| P2 | runtime versions are not exactly pinned by requirements.txt | requirements blob | create reviewed lock/image in a separate authorized implementation phase | implementation approval required |

No corrective source edits are made in this batch.

## 10. Finding registry

- ORD001 — TEST_OUTCOME_DEPENDS_ON_PRECEDING_TEST.
- ORD002 — SAME_TEST_MUTATES_PROCESS_STATE.
- ORD003 — HASH_ORDER_CHANGES_SUBTEST_SEQUENCE.
- ORD004 — SHARED_RAG_DATABASE_STATE_DELTA_UNEXPECTED.
- ORD005 — RAG_DATABASE_PATH_CAPTURED_BEFORE_RUN_ENVIRONMENT.
- ORD006 — API_IMPORT_CONFIGURATION_CAPTURED_TOO_EARLY.
- ORD007 — CACHED_FACTORY_RETAINS_TEST_CONFIGURATION.
- ORD008 — SYS_MODULES_FAKE_REFERENCE_ESCAPES_PATCH_SCOPE.
- ORD009 — SYS_PATH_DIFF_UNAPPROVED.
- ORD010 — TESTCLIENT_RESOURCE_LIFETIME_UNVERIFIED.
- ORD011 — FIXTURE_CLEANUP_BYPASSED_ON_SETUP_FAILURE.
- ORD012 — CROSS_RUN_CACHE_OR_DATABASE_REUSE.
- ORD013 — PARALLEL_WORKERS_SHARE_MUTABLE_RESOURCE.
- ORD014 — OPTIONAL_DEPENDENCY_PROFILE_MISMATCH.
- ORD015 — TEST_DISCOVERY_ID_SET_DIFFERS.
- ORD016 — ORDER_PERMUTATION_NOT_EVALUATED.
- ORD017 — RUNTIME_DEPENDENCY_VERSION_NOT_PINNED.
- ORD018 — NETWORK_MOCK_MISSING_OR_BYPASSED.
- ORD019 — TEST_SUPPORT_MODULE_EXECUTES_RUNTIME_AUDIT.
- ORD020 — PROCESS_STATE_NOT_RESTORED_AT_WORKER_EXIT.

## 11. Explicit limitations

- This is a read-only source audit. No tests were executed, so no actual order-dependent failure, leak, network attempt, thread leak or SQLite residual is claimed.
- Source SHAs refer to main at the pinned baseline. A future main commit requires a fresh source audit.
- The full 64-module set was inventoried in Batch 371; this batch performs deeper line-level review of the listed high-risk hotspots, not a second full manual review of every test body.
- The exact resolved Starlette/HTTPX/AnyIO versions are not established by requirements.txt.
- RAG route tests may initialize the shared DB schema without inserting document rows; actual DB deltas require runtime observation.
- No application behavior, test outcome or architecture approval is changed by this document.

## 12. References

1. Python 3.12 unittest lifecycle and cleanup: https://docs.python.org/3.12/library/unittest.html
2. Python 3.12 patch.dict restoration: https://docs.python.org/3.12/library/unittest.mock.html
3. Python 3.12 SQLite connection/thread behavior: https://docs.python.org/3.12/library/sqlite3.html
4. Python 3.12 import cache semantics: https://docs.python.org/3.12/reference/import.html
5. SQLite WAL lifecycle and sidecar behavior: https://www.sqlite.org/wal.html
6. Starlette thread pool behavior: https://starlette.dev/threadpool/
7. FastAPI TestClient behavior: https://fastapi.tiangolo.com/reference/testclient/

## 13. Next batch

**Batch 374 — PR0 Deterministic Test Discovery, Test-ID Manifest and Outcome Reconciliation Contract.**

- Specify exact runtime test discovery for all 64 test modules and three support modules.
- Reconcile dynamic 200-test method generation, unittest loader ordering and duplicate/missing IDs.
- Define test-ID manifest schema, expected-vs-observed inventory and outcome completeness.
- Separate source templates, generated test methods, subtests and runtime executions.
- Documentation-only; no test discovery or execution is authorized in this batch.
