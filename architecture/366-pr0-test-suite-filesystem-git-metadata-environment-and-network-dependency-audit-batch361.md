# PR0 Test-Suite Filesystem, Git-Metadata, Environment and Network Dependency Audit — Batch 361

**Document ID:** MINDLOOM-ARCH-366  
**Research batch:** 361  
**Status:** IN_RESEARCH / DRAFT — pinned source audit; no test execution or runtime probe  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 283–284 and 355–360

---

## 1. Executive result

The pinned test tree is compatible with a source-only worker in principle, with several important constraints.

Static audit of all 67 Python files under tests/ found:
- 64 test_*.py test modules;
- 3 support modules: tests/__init__.py, tests/benchmark_checkpoint.py and tests/subject_topic_benchmark.py;
- no direct .git/Git CLI dependency in the test Python files;
- no actual subprocess/process-launch call in the test harness;
- no direct requests/httpx/socket/PostgreSQL client usage in the test files;
- API-facing tests use in-process FastAPI TestClient, patch urllib.request.urlopen or patch the API storage/auth functions;
- local SQLite/file tests use temporary directories;
- test_optional_library_manifests.py reads requirements.txt and render.yaml from the repository root;
- scripts/audit_engine_dependencies.py is imported by a test and reads source/manifests;
- tests/subject_topic_benchmark.py imports src.ai_engine and GlobalCore, and its main benchmark path is guarded so default unittest discovery does not run the live benchmark.

One significant environment side effect was found in the transitive source closure: importing src.ai_engine attempts python-dotenv load_dotenv() and falls back to reading .env from the current directory/project root if python-dotenv is unavailable. The worker must have no .env file, no home/parent credential mounts and no inherited secrets. The source-only snapshot naturally excludes untracked .env files.

**Decision:** source-only snapshot remains the preferred sandbox option, provided it includes the full tracked tree (not only Python files), is read-only, has a bounded writable temporary directory, disables bytecode writes, and receives a minimal environment. The test suite has not been executed in such a sandbox.

## 2. Audit scope and method

Pinned Git tree was fetched from the immutable main commit. The recursive tree was not truncated.

Scope:
- every Python file under tests/ (67 files);
- all 64 default-pattern test modules;
- the 3 test support modules;
- targeted directly imported source files: src/ai_engine.py, src/engines/global_core.py, api/index.py, scripts/audit_engine_dependencies.py;
- targeted API tests for storage/auth/network behavior;
- current mindloom-tests workflow job boundaries.

This was a source-text audit using exact pinned blobs and targeted pattern/line inspection. It was not dynamic syscall tracing, runtime network monitoring or a proof that arbitrary imported application code has no side effects.

## 3. Test tree inventory

| Category | Count | Role |
|---|---:|---|
| tests/test_*.py | 64 | Default unittest discovery candidates |
| tests/__init__.py | 1 | Package marker |
| tests/benchmark_checkpoint.py | 1 | Checkpoint serialization helper |
| tests/subject_topic_benchmark.py | 1 | Benchmark support module and separately executable benchmark |
| Total Python files under tests/ | 67 | Complete Python test/support source scope |

The default unittest pattern is test*.py. The benchmark support module is not itself a discovered test file, but it is imported by test modules under both bare and package-qualified names.

## 4. Git metadata and process execution

### 4.1 Git metadata

No direct .git path access, Git command invocation or git-rev-parse dependency was found in the 67 test/support Python files.

The test_engine_dependency_audit module imports scripts.audit_engine_dependencies. That script:
- computes the repository root from its own file path;
- conditionally inserts the root into sys.path;
- parses source files and reads requirements/manifests;
- does not require Git history or invoke a Git subprocess in the inspected implementation.

This supports removing .git from the child, subject to a later transitive source-closure audit and an explicit runtime test.

### 4.2 Process execution

No actual subprocess, os.system, Popen or child-process launch was identified in the test harness. A subprocess spelling occurs inside a Python static-analysis fixture/source string; it is test input for the analyzer, not an executed test-harness process call.

Do not interpret a string fixture as a runtime process dependency.

## 5. Network and service dependencies

### 5.1 Test-side behavior

The test sources contain:
- FastAPI TestClient usage for API routes; this is an in-process ASGI test client, not an external HTTP service dependency;
- urllib.parse usage for query parsing;
- a test of urllib.request.urlopen where the function is patched to a fake response;
- tests that patch api.index._sb_request, authentication functions, rate limits or lesson/voice handlers.

No direct socket client, requests/httpx client call, outbound URL fetch or PostgreSQL driver usage was found in the test Python files.

### 5.2 API source behavior

api/index.py imports urllib.request and defines _sb_request, which can perform a real HTTP request to Supabase. That is an application capability, not proof that tests use the network.

Targeted API test review:
- test_supabase_api_key_headers.py patches urllib.request.urlopen and supplies a fake response;
- test_voice_job_api.py patches _sb_request with an in-memory fake store for storage operations;
- test_student_access_boundaries.py patches lesson/auth handlers or exercises unauthenticated paths that return before backend access;
- test_assessment_access.py exercises unauthenticated/validation rejection paths;
- rate-limit and API tests use controlled test inputs and mocked dependencies.

Network-disabled execution is still mandatory. If a test unexpectedly reaches _sb_request/urlopen, the request must fail and the receipt must record the failure; do not add network exceptions or silently skip the test.

### 5.3 Separate workflow services

The migration-validation job provisions PostgreSQL and is outside the standard unit-test probe. The topic-benchmark job uses GROQ_API_KEY and is also outside the probe. The runtime receipt scope is only the unit-tests process.

## 6. Environment and secret reads

### 6.1 Test source

Tests use patch.dict(os.environ, ...) for controlled values such as:
- Supabase URL/publishable/secret test values;
- rate-limit mode;
- other deterministic configuration values.

The values are synthetic test values and are scoped to the patch context. The unit-tests job does not bind GROQ_API_KEY; the live topic-benchmark job is separate.

### 6.2 Benchmark support module

tests/subject_topic_benchmark.py:
- imports src.ai_engine and GlobalCore at module scope;
- performs unconditional repository-root sys.path insertion at line 20;
- reads GROQ_API_KEY and benchmark wait configuration inside its main benchmark function;
- invokes the live benchmark only under its script entry-point guard.

Default unittest discovery imports the module as support code; it does not execute its main benchmark function. The separate topic-benchmark workflow job runs the script and is excluded from this probe.

### 6.3 Transitive dotenv behavior

src/ai_engine.py:
- attempts to import python-dotenv and call load_dotenv() at module import;
- if python-dotenv is unavailable, runs a fallback loader;
- fallback loader checks .env in the current directory and project root, then inserts discovered key/value pairs into os.environ;
- later AIEngine initialization reads GROQ_API_KEY and creates the provider client only when configured.

The unit-test job has no GROQ_API_KEY binding, but a stray .env file could still inject credentials. Therefore:
- source-only snapshot must not include untracked .env;
- worker must not mount home, parent workspace, .config, .netrc, SSH or credential directories;
- worker environment must be allowlisted;
- PYTHON_DOTENV_DISABLED=1 may be set as an additional guard when python-dotenv is installed, but it does not disable the custom fallback loader;
- the primary control is that no .env file is accessible from cwd, project root or parent paths.

### 6.4 API environment reads

api/index.py reads CORS, Supabase, rate-limit, audio-cache and provider configuration from environment variables. Importing the module defines the app and reads some configuration, but does not itself issue a Supabase HTTP request. Backend calls occur only when corresponding route/helper paths are invoked.

The worker environment should omit all SUPABASE_*, NEXT_PUBLIC_SUPABASE_*, GROQ_API_KEY and provider/database secrets. Tests that need configuration use scoped synthetic patch.dict values.

## 7. Filesystem reads and writes

### 7.1 Required tracked inputs

tests/test_optional_library_manifests.py reads:
- requirements.txt;
- render.yaml;
- optional dependency group manifest files.

scripts/audit_engine_dependencies.py reads tracked source and requirements/manifests. The source-only snapshot must therefore include the full tracked tree or at least a separately verified complete dependency closure. The preferred first probe includes all tracked regular files and excludes only .git and untracked workspace artifacts.

### 7.2 Temporary writes

Observed test writes are scoped to temporary directories or temporary files, including:
- checkpoint serialization tests;
- knowledge ingestion/retriever tests;
- PDF ingestion tests;
- local SQLite knowledge-base tests;
- voice-job audio fixture tests;
- voice/provider reliability tests;
- temporary symlink/invalid-path fixtures used to verify rejection behavior.

The benchmark_checkpoint helper can write to a caller-provided path; its unit tests provide temporary paths. The benchmark script's output/checkpoint paths are used by the separate live benchmark entry point, not by default unittest discovery.

Direct test-file writes are temporary, but the transitive subject-engine path has one important exception: tests call domain_query/knowledge_search, which reaches SourceGroundedSubjectEngine._search_knowledge and constructs RAGKnowledgeBase() with its default path. RAGKnowledgeBase.__init__ creates the parent directory and opens SQLite. Without an environment override this writes data/knowledge/mindloom_rag.sqlite3 under the repository root. Therefore the source-only worker is not read-only compatible until MINDLOOM_RAG_DB is set before process startup to a fresh path under bounded TMPDIR.

### 7.3 Read-only source implications

Python may attempt to write __pycache__ bytecode under imported source directories. A read-only source mount should therefore use -B or PYTHONDONTWRITEBYTECODE=1. This changes bytecode-cache behavior, not test assertions, but the runtime receipt must record it.

Use:
- source root: read-only;
- TMPDIR: bounded writable tmpfs;
- output root: separate bounded writable mount;
- cwd: source root;
- HOME: empty/bounded worker directory;
- no parent workspace or home mounts.

Any test that attempts a source-tree write should fail visibly and block the probe until reviewed.

## 8. Source-only snapshot compatibility

| Dependency | Evidence | Required snapshot/control |
|---|---|---|
| Python test modules | 64 test files | include all |
| Test support modules | 3 support files | include all |
| Source imports | tests import src.*, api.*, scripts.* | include complete tracked tree |
| Dependency manifests | requirements.txt, render.yaml and optional groups | include all tracked files |
| .git metadata | no direct test dependency found | exclude .git |
| .env/credentials | transitive dotenv loader | exclude .env and all parent/home credential mounts |
| Network | API helper can call urllib | no network; tests must use mocks/denial |
| PostgreSQL | separate migration job | exclude service/job |
| Groq live benchmark | separate topic-benchmark job | exclude job and secret |
| Temporary files/SQLite | tests use temp directories | bounded TMPDIR |
| Bytecode cache | Python import behavior | disable writes with -B |
| Source writes | none found in test harness | read-only source mount |

## 9. Required worker environment

Allow only the minimum variables needed for Python execution and temporary files, for example:
- PATH to the pinned runtime;
- LANG/LC_ALL fixed to a known UTF-8 locale;
- TZ=UTC;
- TMPDIR pointing to bounded tmpfs;
- HOME pointing to an empty worker directory;
- PYTHONDONTWRITEBYTECODE=1;
- PYTHON_DOTENV_DISABLED=1 as an additional python-dotenv guard.

Do not inherit:
- GITHUB_TOKEN or ACTIONS_RUNTIME_TOKEN;
- GROQ_API_KEY;
- SUPABASE_* or NEXT_PUBLIC_SUPABASE_* secrets;
- DATABASE_URL or PostgreSQL credentials;
- HTTP_PROXY/HTTPS_PROXY/ALL_PROXY;
- SSH_AUTH_SOCK or cloud credentials;
- developer PYTHONPATH or user-site package paths.

The environment allowlist itself is versioned and included in the receipt digest.


## Correction from Batch 362 import-closure review

The earlier filesystem audit identified only direct test-file writes and temporary fixtures. A deeper transitive import/handler review found that several subject-engine tests call domain_query/knowledge_search without patching the shared RAG store. SourceGroundedSubjectEngine._search_knowledge constructs RAGKnowledgeBase(), whose default database path is data/knowledge/mindloom_rag.sqlite3. Its constructor creates the parent directory and opens the SQLite database.

This is a transitive source-tree write that the direct test-file scan did not capture. The source-only worker remains viable only if MINDLOOM_RAG_DB is injected into the child environment before Python starts, so the module-level DEFAULT_DB constant is bound to a fresh file under bounded TMPDIR. The same environment should redirect MINDLOOM_AUDIO_CACHE_DIR. This must be a process-start environment setting because rag_knowledge_base.DEFAULT_DB is computed at module import; setting it inside the runner after imports is too late. This correction supersedes any implication that the default test run performs no source-tree writes.

## 10. Residual limitations

- Static source scans can miss dynamic filesystem/network access.
- Imported application modules may perform side effects not visible in the test files alone.
- The dotenv loader's behavior depends on installed python-dotenv version and file visibility.
- TestClient is in-process but still exercises real FastAPI route code; a route may call external helpers if not mocked.
- The source-only snapshot may expose an unreviewed dependency on cwd or absolute paths.
- No runtime syscall/network/file audit has been executed.
- The first probe must remain NO-GO until Batch 359 gates are met and the owner authorizes execution.

## 11. Findings

- FSDEP001 — test source requires tracked repository-root files outside the Python source manifest.
- FSDEP002 — test or support module attempts to write outside approved temporary/output roots.
- FSDEP003 — source-only worker exposes .git or checkout credentials.
- FSDEP004 — .env or home/parent credential file is accessible to the worker.
- FSDEP005 — dotenv fallback loader can read an unapproved environment file.
- FSDEP006 — test invokes external network or service unexpectedly.
- FSDEP007 — test invokes PostgreSQL/migration service outside probe scope.
- FSDEP008 — test invokes live Groq benchmark/provider path.
- FSDEP009 — source mount is modified by bytecode or test output.
- FSDEP010 — dependency closure is incomplete for the source-only snapshot.
- FSDEP011 — test depends on unapproved inherited environment variable.
- FSDEP012 — test writes outside bounded TMPDIR/output root.

## 12. Acceptance requirements

- [ ] All 67 test/support Python files are included in the manifest.
- [ ] All 64 test_*.py files are included in default discovery scope.
- [ ] All three support modules are included but not counted as test modules.
- [ ] requirements.txt, render.yaml and optional dependency manifests are included.
- [ ] No .git directory or credential file is visible to child.
- [ ] No .env file or parent/home credential mount is visible.
- [ ] Environment is allowlisted; provider/database keys absent.
- [ ] python-dotenv behavior is neutralized by file isolation and documented environment.
- [ ] Source mount is read-only and bytecode writes disabled.\n- [ ] MINDLOOM_RAG_DB is set before Python import to a fresh TMPDIR database path.\n- [ ] MINDLOOM_AUDIO_CACHE_DIR is redirected to TMPDIR.
- [ ] TMPDIR is bounded and writable; output mount is separate.
- [ ] No direct network/database/process use occurs in the standard test suite.
- [ ] TestClient calls remain in-process and external helper paths are mocked or denied.
- [ ] Migration-validation and topic-benchmark jobs are excluded.
- [ ] Parent re-verifies source and receipt digests.
- [ ] Runtime probe remains blocked until explicit owner authorization.

No test or runtime probe was executed in Batch 361.

## 13. Next batch

**Batch 362 — PR0 Transitive Test Import Closure, Import-Time Side Effects and Environment-Loading Audit.**

- Build the full import closure from all test/support modules into api, src and scripts.
- Audit every reachable module for import-time dotenv, file, network, provider, database, subprocess and sys.path effects.
- Distinguish lazy functions from import-time behavior and test-only branches.
- Define which modules can be safely imported in the isolated test worker and which require explicit mocks/guards.
- Documentation-only; no runtime probe, tests, parser, workflow, source or dependency changes.
