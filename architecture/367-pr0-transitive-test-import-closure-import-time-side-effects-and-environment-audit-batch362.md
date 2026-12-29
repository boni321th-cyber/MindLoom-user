# PR0 Transitive Test Import Closure, Import-Time Side Effects and Environment-Loading Audit — Batch 362

**Document ID:** MINDLOOM-ARCH-367  
**Research batch:** 362  
**Status:** IN_RESEARCH / DRAFT — pinned static import-closure and side-effect audit; no runtime probe  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 355–366

---

## 1. Executive result

The 67-file test/support tree does not have one simple import boundary. It has three distinct closures:

1. **Test discovery/import closure:** modules imported when unittest discovers/imports the 64 `test_*.py` files and their three support modules.
2. **Test execution closure:** additional modules reached only when test methods execute, including lazy GlobalCore subject factories, RAG storage, scientific adapters, document parsers and voice providers.
3. **Separate benchmark/service closure:** live Groq topic benchmark, PostgreSQL migration validation and optional provider/audio workers. These are not part of the default unit-test probe.

The audit confirms several important import-time behaviors:
- Importing `src.ai_engine` invokes python-dotenv `load_dotenv()`; if python-dotenv is absent, a custom fallback reads `.env` from cwd/project root and mutates `os.environ`.
- `src.ai_engine` also attempts to import `src.engines.graph_spec` at module import. That module imports NumPy and SymPy at top level. The exception is swallowed and graph-cleaning is disabled if import fails.
- Importing `api.index` creates the FastAPI app, reads `MINDLOOM_ALLOWED_ORIGINS`, and imports the AI/voice/orchestration stack. It does not itself instantiate the AI client, voice engine, subject engines or issue an HTTP request.
- `tests.subject_topic_benchmark` and `scripts.audit_engine_dependencies` insert the repository root into `sys.path` at module import.
- GlobalCore's 25 engine factory closures are defined at import, but their dynamic imports occur only when a factory is called.

The most important execution-time filesystem controls remain:
- Set `MINDLOOM_RAG_DB` before Python starts. The module-level `DEFAULT_DB` captures the value at import; constructing `RAGKnowledgeBase` creates the parent directory and SQLite database.
- Set `MINDLOOM_AUDIO_CACHE_DIR` before tests start. API voice-engine construction creates the cache directory.
- Keep source read-only, use bounded writable TMPDIR/output mounts, and disable bytecode writes.

**Decision:** a source-only, no-network worker is still plausible, but it must use a pre-import environment allowlist and explicit runtime file/network monitoring. This static audit is not a runtime proof. The worker remains NO-GO pending the earlier sandbox gates and explicit owner authorization.

## 2. Pinned scope and inventory

The recursive Git tree for the exact source commit was fetched and reported `truncated=false`.

| Item | Count | Evidence |
|---|---:|---|
| Python files under tests/ | 67 | Complete recursive tree path set |
| `test_*.py` modules | 64 | Default unittest discovery candidates |
| Support modules | 3 | `tests/__init__.py`, `tests/benchmark_checkpoint.py`, `tests/subject_topic_benchmark.py` |
| Test files individually inspected for imports | 64 | Exact pinned file contents; includes `test_subject_topic_quality.py` |
| Support modules inspected | 3 | Exact pinned file contents |
| Targeted local application modules inspected | Multiple layers | Direct test imports, API imports, shared bases, RAG, voice, registry, router, parser and subject-engine modules |
| Runtime imports/syscalls observed | 0 | No runtime probe was run |

The complete test path inventory is inherited from Batch 361. The source tree was not changed.

## 3. Import-closure model

### 3.1 Layer A — Test roots

Direct local imports in test modules reach:
- `api.index` and selected API helpers;
- `scripts.audit_engine_dependencies`;
- `src.ai_engine` and `src.ai_provider_policy`;
- `src.api_rate_limit`;
- subject engines and shared engine bases;
- router, registry, planner, orchestrator and output validator;
- knowledge/RAG, trusted-source, evidence, PDF and lesson-pipeline modules;
- voice, handwriting and lesson-player modules;
- math, symbolic and graph executors;
- learning analytics and capability catalogue.

All 64 test modules and three support modules were inspected for import statements. Local imports that are inside methods/functions are distinguished from module-level imports in the source review.

### 3.2 Layer B — Shared module closure

The main shared dependency spine is:

```text
test modules
 ├─ api.index
 │   ├─ src.ai_engine
 │   │   ├─ src.ai_provider_policy
 │   │   └─ src.engines.graph_spec  [top-level NumPy/SymPy attempt]
 │   ├─ src.engines.execution_orchestrator
 │   │   ├─ engine_registry
 │   │   ├─ output_validator
 │   │   ├─ task_planner
 │   │   └─ capability_catalog
 │   ├─ src.engines.global_core
 │   ├─ question_router
 │   ├─ library_readiness
 │   ├─ api_rate_limit
 │   └─ voice_engine
 ├─ scripts.audit_engine_dependencies
 │   ├─ capability_catalog
 │   ├─ global_core
 │   └─ library_readiness
 └─ direct engine tests
     ├─ demand_driven_subject_engine
     ├─ source_grounded_subject_engine
     ├─ cross_discipline_capabilities
     ├─ subject engines (25 factory targets)
     ├─ rag_knowledge_base [lazy execution import]
     ├─ graph_lesson / graph_spec
     ├─ safe_math_executor / symbolic_math_executor
     ├─ PDF / document parsers
     └─ voice / trusted-source / analytics adapters
```

This diagram is a dependency outline, not an exhaustive call graph. Function-local imports are activated only when their containing path is executed.

### 3.3 Layer C — Subject factory closure

GlobalCore defines 25 entries in `_ENGINE_MODULES` and builds lazy factory closures. The dynamic `__import__` occurs in `_factory(...).create()`, not while `global_core.py` is first imported.

The 25 factory targets are:
- astronomy, bangla, biology, chemistry, economics;
- electronics, english, geography, ict, mathematics;
- music, physics, statistics, history, computer_science;
- business_management, accounting_finance, psychology;
- sociology_anthropology, political_science, philosophy_ethics;
- law, engineering, health_sports_science, arts_design.

Fourteen subject modules declare their own capabilities directly or through their base class; eleven use `register_discipline_capabilities` from `cross_discipline_capabilities.py`. Importing a module is not equivalent to constructing its engine or executing its capability.

### 3.4 Layer D — Lazy execution adapters

The following imports are inside functions/handlers and must not be classified as import-time dependencies:

| Adapter | Import/use boundary | Isolation implication |
|---|---|---|
| RDKit | Chemistry molecule handler | Optional package only when capability runs |
| ChemPy | Chemistry reaction-balance handler | Optional package only when capability runs |
| Cantera | Chemistry equilibrium handler | Optional package only when capability runs |
| SciPy | Statistics capability handlers | Optional package only when those handlers run |
| spaCy | English text-profile handler | Optional; model is not downloaded implicitly |
| pandas + pyBKT | Cohort mastery method | Explicitly consent-gated, isolated worker capability |
| River | Drift monitoring method | Lazy optional worker dependency |
| pypdf | PDF/document extraction paths | Lazy import when PDF path executes |
| python-docx | DOCX extraction path | Lazy import when DOCX path executes |
| edge-tts | Voice synthesis methods | Lazy import; network-capable when called |
| lameenc/miniaudio | Audio conversion/alignment paths | Lazy optional audio dependency |
| piper_tts | Piper voice path | Lazy model/runtime dependency |
| google.genai | Gemini TTS path | Lazy provider client; network-capable when called |
| Groq | AIEngine constructor | Lazy client import/creation only when GROQ_API_KEY is present |

A lazy import still belongs to the execution closure if a test calls that path. It is not safe to allow network/provider access merely because import is lazy.

## 4. Import-time side-effect ledger

| ID | Module | Observed behavior | Phase | Risk | Required control |
|---|---|---|---|---|---|
| IT001 | `src.ai_engine` | Calls python-dotenv `load_dotenv()`; fallback reads cwd/project-root `.env` and writes keys into `os.environ` | Import | High: secret/config injection | No accessible `.env`; empty HOME/parent mounts; allowlisted environment; set `PYTHON_DOTENV_DISABLED=1` as additional guard |
| IT002 | `src.ai_engine` → `graph_spec` | Attempts top-level import of NumPy/SymPy module; catches any exception and sets graph cleaner to None | Import | Medium: eager optional dependency load and silent feature degradation | Pin required worker dependencies; record import outcome; do not confuse swallowed import error with successful graph support |
| IT003 | `api.index` | Constructs FastAPI app and CORS middleware | Import | Low: in-memory app construction | No server bind occurs; keep import in no-network process |
| IT004 | `api.index` | Reads `MINDLOOM_ALLOWED_ORIGINS` at module import | Import | Medium: environment affects app contract | Set fixed non-secret value before process start and include in receipt |
| IT005 | `tests.subject_topic_benchmark` | Inserts repository root into `sys.path` | Import | Medium: import precedence can change | Fixed cwd/source root; record sys.path; ensure no untrusted writable path precedes source |
| IT006 | `scripts.audit_engine_dependencies` | Inserts repository root into `sys.path` if absent | Import | Medium: import precedence can change | Same as IT005; no external writable path in sys.path |
| IT007 | `src.engines.rag_knowledge_base` | Computes `DEFAULT_DB` from `MINDLOOM_RAG_DB` or relative default path | Import | Medium: captures environment once | Set env before import; never rely on late patch to update DEFAULT_DB |
| IT008 | `src.engines.global_core` | Creates factory closures and in-memory constants; does not import all subject modules | Import | Low | Preserve lazy factory behavior; no eager instantiation |
| IT009 | `src.engines.voice_engine` | Imports stdlib modules; optional provider packages are imported inside methods | Import | Low at import; network/storage when called | No provider/network; redirect cache before constructor |
| IT010 | `src.engines.capability_catalog` | Defines cached functions; imports registry and GlobalCore but does not call them at module import | Import | Low; later manifest calls may instantiate subject engines | Treat catalog invocation as execution closure |
| IT011 | `scripts.audit_engine_dependencies` | Imports catalogue/GlobalCore/readiness helpers after sys.path adjustment | Import | Medium: imports more application code | Keep source closure complete and no credentials mounted |
| IT012 | Test support benchmark | Defines prompt constants/functions; live benchmark guarded by script entry point | Import vs main | High only if main invoked | Default discovery must not call benchmark main; exclude live benchmark workflow |

No outbound network request, provider client construction, database connection or file creation was identified in the inspected module-level code. This is a static source conclusion, not a runtime guarantee.

## 5. Critical environment timing

Environment variables must be supplied to the worker process before the interpreter imports any test or application module.

### 5.1 Required pre-start variables

| Variable | Value policy | Why |
|---|---|---|
| `MINDLOOM_RAG_DB` | Unique absolute path under bounded TMPDIR | `rag_knowledge_base.DEFAULT_DB` is computed at import; RAG constructor creates directory and SQLite DB |
| `MINDLOOM_AUDIO_CACHE_DIR` | Unique absolute path under bounded TMPDIR | `VoiceEngine.__init__` creates cache directory |
| `MINDLOOM_ALLOWED_ORIGINS` | Fixed local/test origin or empty | API CORS middleware reads it at import |
| `PYTHONDONTWRITEBYTECODE` | `1` | Prevent source-tree `__pycache__` writes |
| `PYTHON_DOTENV_DISABLED` | `1` | Disable python-dotenv loading where supported; not a substitute for file isolation |
| `HOME` | Empty worker-only directory | Prevent home credential/config discovery |
| `TMPDIR` | Bounded writable directory | Test fixtures, SQLite and audio cache must not use source tree |
| `TZ` / locale | Fixed deterministic values | Reduce environment-dependent timestamps/formatting |

Do not inherit `GROQ_API_KEY`, `GOOGLE_CLOUD_PROJECT`, Gemini credentials, `SUPABASE_*`, `DATABASE_URL`, GitHub Actions tokens, cloud credentials, proxy variables, SSH agent sockets, developer `PYTHONPATH` or user-site paths.

### 5.2 Dotenv nuance

`PYTHON_DOTENV_DISABLED=1` is only an additional guard. The custom fallback is reached only when importing python-dotenv raises ImportError; it then explicitly reads `.env` files. Therefore the hard boundary is filesystem isolation: no `.env` in cwd, project root, parent directories or mounted HOME. Do not rely on the environment flag alone.

### 5.3 RAG path capture

`DEFAULT_DB = Path(os.getenv("MINDLOOM_RAG_DB", "data/knowledge/mindloom_rag.sqlite3"))` executes during module import. Later setting `os.environ["MINDLOOM_RAG_DB"]` does not change the already-bound constant. The worker launcher must set the variable before Python starts.

When `RAGKnowledgeBase()` is constructed, it calls `self.path.parent.mkdir(...)` and initializes SQLite tables/FTS structures. This is a real write, not a harmless import. It must be redirected to TMPDIR.

### 5.4 Voice cache path capture

`VoiceEngine.__init__` creates its configured cache directory. API `_voice_engine()` is an `lru_cache` factory, so its first construction can persist for the process. Set `MINDLOOM_AUDIO_CACHE_DIR` before startup, not only inside a test method after the cache may have been populated.

## 6. Import-time vs execution-time behavior by subsystem

### 6.1 AI generation
- Importing AIEngine defines constants and helper functions, loads dotenv as described, and attempts graph_spec import.
- `AIEngine()` reads `GROQ_API_KEY`; it imports/constructs Groq client only when a key exists.
- Model requests occur in generation methods, not at import.
- The unit-test worker must omit provider keys and network.

### 6.2 API
- Importing `api.index` creates an in-memory FastAPI app, routes and Pydantic models.
- Cached `_ai()`, `_orchestrator()` and `_voice_engine()` factories do not execute until called.
- Supabase helper `_sb_request` can perform real urllib requests when invoked. API tests patch relevant helpers; network isolation must still deny all outbound traffic.
- Voice routes can reach voice cache/provider code if not mocked. Those tests need explicit deterministic fake provider paths or should fail under network denial rather than silently skip.

### 6.3 Subject engines and GlobalCore
- Importing GlobalCore defines 25 lazy factory closures; it does not import/instantiate all 25 engines.
- Calling `capability_manifest` instantiates the selected engine to read its manifest.
- Calling `route` instantiates and caches the selected engine.
- Engine constructors declare capabilities and may register shared capabilities; optional libraries are generally imported inside handlers.
- Any test calling `domain_query`/knowledge search can reach the shared RAG database at execution time.

### 6.4 RAG and document ingestion
- Importing RAG module defines SQLite helpers and captures the DB path; it does not connect.
- Constructing RAGKnowledgeBase creates the database and schema.
- PDF/DOCX packages are imported only when those document formats are processed.
- Tests must use fresh temp DB paths and temp documents. No persistent source-root database is allowed.

### 6.5 Voice
- Importing VoiceEngine does not instantiate Edge TTS, Piper, Gemini or audio codec clients.
- Constructing VoiceEngine creates its cache directory.
- Calling provider synthesis can invoke outbound network/provider services and create audio files.
- Standard unit tests must use mocks/fakes for provider paths and network-denied runtime; the live benchmark/provider job remains separate.

### 6.6 Trusted sources
- TrustedSourceRetriever imports urllib request primitives at module scope but does not fetch at import.
- Fetch methods can perform outbound requests when invoked.
- Test fixtures should patch the network boundary; sandbox firewall denial is still required.

### 6.7 Learning analytics
- Module import uses standard-library dependencies.
- pandas/pyBKT and River are imported inside their methods.
- These are optional, isolated worker capabilities; no learner-data persistence is established by import.
- Tests must not supply real learner records or imply a production consent workflow from static imports.

## 7. Optional dependency boundary and eager imports

The base `requirements.txt` contains FastAPI/Pydantic, Groq, python-dotenv, Uvicorn and audio packages; the optional scientific manifest contains SymPy, NumPy, SciPy and other worker packages.

The import closure has an important mismatch to track:
- `src.ai_engine` tries to import `graph_spec` at module import.
- `graph_spec` imports NumPy and SymPy at module scope.
- The AIEngine catches import exceptions and falls back to `_clean_expr = None`.
- The optional scientific manifest is not part of Render's base requirements.

Therefore the test environment must explicitly decide whether graph support is required in the unit-test job. If required, install a pinned scientific test extra. If not, test both graph-available and graph-unavailable behavior as separate, explicit configurations. Do not let an optional import failure silently produce a green test result that is interpreted as full graph capability coverage.

Other optional packages such as RDKit, ChemPy, Cantera, SciPy, spaCy, pypdf, python-docx, pandas, pyBKT, River, Piper and Gemini are mostly imported only inside their feature handlers. Their runtime dependency tests should remain separately marked and must not trigger downloads or network access.

## 8. Test-support modules and benchmark isolation

### 8.1 benchmark_checkpoint.py
- Uses standard-library hashing, JSON, filesystem and tempfile utilities.
- Writes only to caller-provided paths; unit tests use temporary paths.
- It does not require Git metadata or a live provider.

### 8.2 subject_topic_benchmark.py
- Imports AIEngine, GlobalCore, provider policy and checkpoint helpers at module scope.
- Inserts the repository root into `sys.path`.
- Defines 25-subject prompt fixtures and benchmark functions.
- Reads `GROQ_API_KEY`, waits and runs live requests only in the benchmark main path.
- The separate topic-benchmark CI job is excluded from the PR0 unit-test probe.

### 8.3 test_subject_topic_quality.py
- Imports benchmark prompt constants and GlobalCore.
- Checks topic fixture shape/coverage and inspects benchmark main source.
- Does not call the live benchmark main path.

## 9. Runtime import-closure verification plan

Static inspection must be followed by an owner-authorized runtime probe, not replaced by one.

The probe should record:
- exact test discovery list and import order;
- `sys.modules` additions attributable to test discovery;
- import events and module origins;
- `sys.path` before/after each support-module import;
- filesystem opens, writes, mkdir, rename and unlink events;
- outbound socket attempts and DNS resolution attempts;
- subprocess/process creation attempts;
- environment reads of secret-like keys (names only; never values);
- lazy optional import attempts and outcomes;
- provider-client constructor attempts;
- RAG DB and audio cache resolved paths;
- exit status, timeout, peak RSS and output bounds.

Use a fresh child process for each probe mode:
1. discovery-only import;
2. complete deterministic unit test run;
3. optional-dependency test groups;
4. network-denied negative-control tests.

Do not run the live topic benchmark or PostgreSQL migration job in these modes. No live credentials are mounted.

## 10. Findings

| Code | Finding |
|---|---|
| IMP001 | Import-time dotenv loader can read environment files and mutate process environment |
| IMP002 | Required environment variable is read/captured before worker policy is applied |
| IMP003 | Module-level optional import is silently swallowed and feature coverage is ambiguous |
| IMP004 | Import path is mutated by a test/support or audit module |
| IMP005 | Importing a module unexpectedly creates files/directories or opens a database |
| IMP006 | Import path reaches a provider/network-capable method without a mock/denial boundary |
| IMP007 | Lazy optional dependency is reached during default test execution but absent from the declared test environment |
| IMP008 | Dynamic import target is missing from the source-only snapshot |
| IMP009 | Test discovery imports a live benchmark entry point or executes provider work |
| IMP010 | Import closure is incomplete or cannot be tied to pinned source blobs |
| IMP011 | Cached singleton captures a pre-policy environment/path |
| IMP012 | Static import audit is incorrectly represented as runtime side-effect proof |

## 11. Acceptance gates

- [ ] All 64 test modules and 3 support modules are pinned and included.
- [ ] Local imports are resolved to exact tracked source paths or explicitly declared external packages.
- [ ] Test-discovery and execution-time closures are separately reported.
- [ ] All 25 GlobalCore factory targets are included in execution closure.
- [ ] Every function-local optional import is classified by call path.
- [ ] `src.ai_engine` dotenv behavior is neutralized by file isolation and process environment.
- [ ] NumPy/SymPy eager import attempt and graph fallback behavior are explicit in test environment policy.
- [ ] `MINDLOOM_RAG_DB` is set before interpreter start and DB writes stay under TMPDIR.
- [ ] `MINDLOOM_AUDIO_CACHE_DIR` is set before interpreter start and cache writes stay under TMPDIR.
- [ ] API module import does not instantiate provider clients or start a server.
- [ ] All provider/network methods are mocked or denied by sandbox network policy.
- [ ] Benchmark main and migration-validation jobs are excluded.
- [ ] `sys.path` mutations are captured and constrained to the pinned source root.
- [ ] Runtime import/file/network/process probe is completed in a fresh child process.
- [ ] No runtime probe occurs without explicit owner authorization.

No tests, parser, runtime probe, workflow, dependency, application source, database, migration, PR, merge or deployment changes were made.

## 12. Next batch

**Batch 363 — PR0 Runtime Probe Instrumentation Design: Import, Filesystem, Network, Process and Environment Evidence.**

- Specify the parent/child event collection protocol and evidence schema.
- Define safe syscall/audit instrumentation for Python imports, filesystem writes, sockets, DNS and process creation.
- Define event redaction, bounded buffers, overflow behavior and tamper-evident receipt.
- Separate instrumentation overhead from application behavior and define negative controls.
- Documentation-only; no probe implementation or execution.
