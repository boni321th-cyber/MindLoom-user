# Clean-Subprocess Import Guard, Report Determinism & CI Evidence-Binding Test Specification

**Document ID:** MINDLOOM-ARCH-TESTSPEC-233  
**Research batch:** 228  
**Status:** IN_RESEARCH / DRAFT — test specification only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parents:** Documents 227, 228, 231 and 232.

## 1. Executive decision

The report-only CCM generator must prove three independent properties:
1. **No execution/side effects:** enumeration does not invoke handlers, access databases, contact networks, read secrets or mutate runtime caches.
2. **No optional imports:** clean-process inventory does not import RDKit, SciPy, SymPy, Cantera, NumPy, Pandas, Torch, TTS/provider SDKs or other heavy optional packages.
3. **Deterministic evidence:** same source commit and same report schema produce identical JCS digest across separate Python processes and the TypeScript/Node implementation.

The current source audit suggests the catalogue path is lightweight, but static imports are not enough. These properties must be tested in a clean subprocess before the report-only PR is accepted.

## 2. Test architecture

Use three independent test suites:
- import/side-effect isolation suite;
- report schema and determinism suite;
- CI evidence-binding suite.

Do not combine these into one test whose failure reason is ambiguous.

## 3. Clean-subprocess environment

Recommended process launch:
- invoke the same Python 3.12 executable as the project CI;
- use -S to skip site initialization and third-party site packages;
- use -B to disable bytecode writes;
- use a minimal explicit environment containing only PATH, required platform variables and a chosen PYTHONHASHSEED;
- insert the repository root into sys.path explicitly;
- remove GROQ_API_KEY, OPENAI_API_KEY, Supabase secrets, Cloudflare tokens and all other provider credentials from the child environment;
- set a bounded timeout and memory ceiling at the test runner/CI job level.

Do not use -I if it prevents controlled hash-seed variation or explicit test environment. The isolation goal is no third-party site packages and no inherited secrets; the test must state exactly which interpreter/environment controls are active.

## 4. Forbidden import registry

The import guard should reject and record any attempt to import these package roots:

Scientific/data:
- rdkit;
- scipy;
- sympy;
- cantera;
- numpy;
- pandas;
- sklearn;
- statsmodels;
- astropy;
- pint;
- pymunk;
- geopandas;
- cartopy;
- biopython;
- chempy.

AI/ML/voice/visual:
- torch;
- transformers;
- sentence_transformers;
- openai;
- groq;
- google.generativeai;
- faster_whisper;
- TTS;
- piper;
- cv2;
- matplotlib;
- plotly;
- pyvista;
- manim.

Document/OCR/parser:
- pypdf;
- docx;
- fitz;
- pytesseract;
- PIL;
- magic;
- clamd.

This list is a starting baseline. Derive and update it from requirements, optional dependency groups and the actual import graph. A package may be allowed in a future report generator only with explicit rationale and owner approval.

Implementation technique:
- install a MetaPathFinder/loader guard before importing MindLoom modules;
- reject forbidden top-level package roots and record the attempted import;
- also inspect sys.modules after generation;
- do not rely only on sys.modules because an import may be attempted and fail before registration.

## 5. Handler and storage side-effect instrumentation

Before importing the generator:
- patch DemandDrivenSubjectEngine.execute to raise a dedicated forbidden-execution error;
- patch EngineRegistry.execute to raise;
- instrument registered handler wrappers so any call fails the test;
- patch socket creation/connect/bind to fail;
- patch subprocess/process creation to fail;
- patch sqlite3.connect to fail;
- add an audit hook to reject filesystem writes, file deletion, directory creation and environment mutation;
- allow read-only source-file access required by Python imports and static inspection.

Do not block all file reads; Python must read source modules. Instead, block writes and verify no temporary files, SQLite DBs or cache files are created. Use -B to avoid .pyc writes.

## 6. Manifest-only invariants

For every one of the 25 canonical subject IDs:
1. Create a fresh GlobalCore.
2. Call capability_manifest(subject).
3. Assert response is successful and subject is canonical.
4. Assert core._instances remains empty.
5. Assert no execute method or handler counter was invoked.
6. Assert no optional import was attempted.
7. Repeat the manifest call and compare declaration content/digest.
8. Assert manifest-only flag is true and no runtime engine instance is cached.

For the catalogue:
1. Call capability_catalog(subject, include_shared=False) for each subject.
2. Assert status=declarations_only.
3. Assert no handler, storage or network side effect.
4. Call capability_catalog("general") once for shared callables.
5. Assert exactly three shared callable declarations and no repeated shared entries.
6. Assert raw subject registration count includes 50 inherited retrieval registrations plus 58 subject-specific declarations.
7. Assert shared count is three.
8. Assert no placeholder schema is promoted to typed.

Expected counts are cross-check assertions only; the generator must derive the report records from source and calculate counts from arrays.

## 7. Static router/validator policy extraction

The first report-only generator should parse:
- QuestionRouter._ENGINE_CONTRACTS;
- QuestionRouter._ALLOWED_SUBJECTS;
- EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES.

Do not import QuestionRouter because it imports AIEngine/provider-facing code. The parser must:
- locate exact AST assignments;
- accept only literal dict/set/tuple/string structures;
- reject or mark unresolved any dynamic expression;
- preserve source file and line range;
- never execute code to evaluate a policy expression.

The validator may be imported only if its import graph is independently proven safe, but AST extraction keeps the report method consistent and read-only.

## 8. Filesystem and network isolation

Required checks:
- no socket calls;
- no HTTP client imports/calls;
- no subprocess execution;
- no SQLite connect;
- no RAG database path created or modified;
- no local cache directory created;
- no environment variables read for provider authentication;
- no source file changed;
- no output except the designated report file or CI artifact path.

Run once with output directed to a temporary directory and compare repository worktree hash before/after. The test harness itself may create temporary files in a dedicated temp directory; it must clean them and prove no project data changed.

## 9. Determinism tests

Run two separate processes from the same source commit with different PYTHONHASHSEED values and randomized dict insertion order.

Assert:
- subject records sorted by canonical subject ID;
- registrations sorted by scope-qualified ID;
- aliases sorted by alias ID;
- duplicate-name groups sorted by bare name and qualified IDs;
- router/validator snapshots sorted by subject/capability;
- object property order follows JCS;
- array ordering is stable and semantically defined;
- generated_at changes do not change report_digest;
- source_commit or report schema version changes do change report_digest;
- all Python and TypeScript golden vectors produce identical canonical bytes and SHA-256 digest;
- no floating-point report field is emitted in v1;
- non-finite/unsafe numeric values and lone surrogates fail closed.

## 10. CI evidence binding

A source test declaration is not a test pass. The report generator must not mark pass because a test name exists.

If CI evidence is attached, it must include:
- repository full name;
- source_commit;
- workflow_run_id and attempt;
- workflow file and job name;
- exact test command;
- runner OS and Python version;
- exit code;
- test count and result counts;
- artifact SHA-256;
- timestamp.

Rules:
- evidence source_commit must exactly match report source_commit;
- a workflow run from a different commit is not accepted as current evidence;
- a rerun attempt must be identified;
- missing evidence => unknown;
- partial run => partial;
- skipped tests are not pass;
- source inventory report itself does not run the full project test suite.

For the first report-only PR, keep all last_run_status fields unknown unless an exact-commit CI artifact is available and validated.

## 11. Test failure taxonomy

- forbidden_import_attempt;
- handler_execution_attempt;
- optional_dependency_loaded;
- runtime_cache_mutated;
- network_access_attempt;
- filesystem_write_attempt;
- database_access_attempt;
- secret_environment_present;
- unresolved_dynamic_declaration;
- nondeterministic_record_order;
- jcs_python_typescript_mismatch;
- digest_source_commit_mismatch;
- stale_ci_evidence;
- fabricated_pass_status;
- report_schema_invalid.

Fail the report generation on safety violations. Dynamic declaration parsing may be a report warning/unresolved state, but it must not be silently skipped.

## 12. Performance and resource guard

The report-only generator should remain bounded:
- one manifest at a time;
- no all-engine runtime instance cache;
- no optional package import;
- no handler execution;
- no database;
- deterministic report size cap;
- CPU and wall-time measured in CI;
- peak RSS recorded.

Do not set a production SLO until a real run is measured on the actual CI runner. The generator must not need a worker or background job.

## 13. Acceptance criteria

- clean subprocess imports only approved stdlib/internal modules;
- all 25 manifest-only calls succeed and leave runtime caches empty;
- exactly three shared callables are represented once;
- no handlers execute;
- no RAG/SQLite/network/provider/file-write side effect;
- all raw registrations and aliases are represented or explicitly unresolved;
- router/validator snapshots match exact source literals;
- Python and TypeScript JCS golden vectors match;
- two hash-seed runs produce the same digest;
- exact-commit CI evidence is required for pass labels;
- report status cannot be interpreted as production approval.

## 14. Status and next work

This is a test specification. No test harness was created or executed. The import safety finding remains source-inspected, not runtime-proven. No generator/report, dependency, CI workflow or runtime code changed.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 229 — reconcile the report-only CCM field inventory against actual 25 manifests, 3 shared tools, router and validator, and produce the exact expected report record/count specification without generating the report or modifying source. No code changes before owner approval.
