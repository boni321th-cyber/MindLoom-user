# PR0 Static-to-Runtime Import Graph Reconciliation, Lazy Import Coverage and Custom Finder Boundary — Batch 352

**Document ID:** MINDLOOM-ARCH-357  
**Research batch:** 352  
**Status:** IN_RESEARCH / DRAFT — full Python source text screen completed for import-hook and dynamic-import patterns; runtime graph not captured  
**Pinned baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 345, 349–356

---

## 1. Executive result

A bounded source-text sweep of all 134 Python blobs in the complete pinned tree was performed for:
- `sys.meta_path`, `sys.path_hooks`, `sys.path_importer_cache`, `sys.modules`, `sys.path`;
- `importlib.import_module`, `importlib.reload`, `find_spec`;
- `__import__`, `exec_module`, `MetaPathFinder`, `PathFinder`, `spec_from_file_location`;
- `__spec__` and `__loader__`.

Results:
- no direct custom meta-path finder, path-hook or loader implementation was found in the 134 Python source files;
- two source files contain module-level `sys.path` mutations: one conditional and one unconditional;
- one production helper uses `find_spec` to check optional package discoverability;
- one test file uses `find_spec` for four top-level optional packages;
- five executable `__import__` call sites were found (one bounded 25-target GlobalCore factory, two SciPy metadata calls, one FastAPI test call and one pathlib test call);
- three additional `__import__` occurrences are string-literal adversarial test inputs, not executable calls;
- tests temporarily patch `sys.modules` in three test modules.

The source sweep does not prove that the runtime environment has no import hooks: site initialization, .pth files, editable installs, third-party packages and external finders may exist outside the repository. No runtime snapshot was captured.

## 2. Direct source findings

### 2.1 sys.path mutations

| Source | Line(s) | Operation | Scope and effect |
|---|---:|---|---|
| `scripts/audit_engine_dependencies.py` | 15–17 | `ROOT = Path(__file__).resolve().parents[1]`; conditional `sys.path.insert(0, str(ROOT))` | module-level; runs when imported by the dependency-audit test or executed as script |
| `tests/subject_topic_benchmark.py` | 20 | unconditional `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` | module-level; executes on every import of this module or when run as a script |

These are not custom import hooks, but they mutate global import search order. The exact runtime path sequence and number of repeated insertions remain unobserved until a phase-boundary receipt is captured.

In the main unittest discovery process:
- `tests/test_engine_dependency_audit.py` imports `scripts.audit_engine_dependencies`;
- that module may insert the repository root at index 0 if the absolute path is not already present;
- later benchmark imports can use both the `tests` package path and the test-directory top-level path;
- `tests/subject_topic_benchmark.py` has its own conditional root insertion, which may become a no-op if the audit module already inserted the same root.

This path mutation makes the previously documented bare/package-qualified benchmark alias candidate more plausible. It is still not a runtime-confirmed duplicate until a `sys.modules` snapshot is collected.

### 2.2 find_spec usage

| Source | Line(s) | Target names | Purpose |
|---|---:|---|---|
| `src/engines/library_readiness.py` | 8, 138–142 | values from `_LIBRARY_GROUPS` | discoverability check for optional packages |
| `tests/test_chemistry_optional_adapters.py` | 18–19, 34, 51 | `chempy`, `sympy`, `rdkit`, `cantera` | skip/availability checks for optional adapters |

All module names supplied by the current `_LIBRARY_GROUPS` package map are top-level names (e.g. `sympy`, `numpy`, `Bio`, `skbio`, `spacy`, `pypdf`). None is a dotted submodule name.

Python 3.12 documents that `find_spec` for a dotted child can automatically import the parent. The current top-level-name calls avoid that specific parent-import behavior, but still invoke the active meta-path finder search. They do not prove the package can be imported successfully or that native extensions load.

### 2.3 Executable dynamic import call sites

| Source | Line | Expression | Target scope |
|---|---:|---|---|
| `src/engines/global_core.py` | 61 | `__import__(f"src.engines.{module_name}", fromlist=["create_engine"])` | bounded 25-subject factory map; lazy until engine creation |
| `src/engines/statistics_engine.py` | 149 | `__import__("scipy").__version__` | literal top-level package |
| `src/engines/statistics_engine.py` | 445 | `__import__("scipy").__version__` | literal top-level package |
| `tests/test_rate_limiting.py` | 197 | `__import__("fastapi").HTTPException(...)` | test-only literal package; FastAPI is already imported at module top |
| `tests/test_gemini_voice_provider.py` | 86 | `__import__("pathlib").Path(...)` | test-only literal standard-library package |

The three occurrences in:
- `tests/test_cross_discipline_capabilities.py:272`;
- `tests/test_safe_math_executor.py:19`;
- `tests/test_symbolic_math_executor.py:27`;

are string literals used as hostile input fixtures. They are not executable Call nodes and must not be counted as import edges.

### 2.4 Temporary sys.modules patching in tests

| Source | Line(s) | Patch target | Purpose |
|---|---:|---|---|
| `tests/test_learning_analytics.py` | 69, 78, 111, 158 | `river`, `river.drift`, `pandas`, `pyBKT`, `pyBKT.models` | deterministic optional-library mocks |
| `tests/test_pdf_knowledge_ingestion.py` | 27 | `pypdf` | simulate unavailable optional PDF dependency |
| `tests/test_voice_alignment.py` | 36, 67 | `edge_tts` | deterministic voice-provider fake |

These are test-scoped `patch.dict` contexts, not persistent import-cache policy. A runtime snapshot after test execution may not see them because patch cleanup restores the original mapping. A static inventory should record them as TEMPORARY_TEST_MODULE_CACHE_PATCH, not as custom finders.

## 3. Lazy import coverage

Source review already established these function-local or capability-local optional imports:

| Module | Optional packages / libraries | Activation condition |
|---|---|---|
| `src/engines/chemistry_engine.py` | RDKit, SymPy, ChemPy, Cantera | molecule/reaction/equilibrium capability path |
| `src/engines/voice_engine.py` | edge-tts, miniaudio, lameenc, Piper, Google GenAI and provider helpers | selected voice provider or playback path |
| `src/engines/learning_analytics.py` | pandas, pyBKT, river | selected student-model/analytics operation |
| `src/engines/rag_knowledge_base.py` | pypdf, python-docx | file ingestion path |
| `src/engines/english_engine.py` | spaCy | selected language-analysis path |
| `src/engines/statistics_engine.py` | SciPy | distribution/statistical capability path |
| `src/engines/global_core.py` | 25 subject engine modules via dynamic factory | requested subject engine first created |

A source-declared lazy import is not automatically a runtime edge in every test or request. The edge should carry an activation condition and a runtime-observation state.

Absence from `sys.modules` after one run does not prove the lazy import is unused. It may simply not have been activated in that run.

## 4. Static-to-runtime graph model

Each import edge must be represented as a source record and, where available, linked to a runtime module observation.

### 4.1 SourceImportEdge

Required fields:
- `edge_id`;
- `source_commit`, `source_path`, `source_blob_sha`;
- `source_span`;
- `import_kind`: IMPORT, FROM_IMPORT, RELATIVE_IMPORT, DYNAMIC_IMPORT, FIND_SPEC, LAZY_OPTIONAL_IMPORT, PATH_MUTATION, MODULE_CACHE_PATCH;
- `source_module_identity`;
- `target_module_name_literal` or bounded target expression;
- `target_set_id` for finite dynamic target sets;
- `activation_scope` and control-flow ancestry;
- `import_time_class`: MODULE_EAGER, FUNCTION_LAZY, HANDLER_LAZY, TEST_ONLY, TOOLING_ONLY;
- `static_resolution_state`;
- `evidence_source`.

### 4.2 RuntimeModuleObservation

Required fields:
- `runtime_snapshot_id`;
- `invocation_identity`;
- `sys_modules_key`;
- `module_object_token`;
- `module_name`, `spec_name`, `module_file`, `spec_origin`;
- `canonical_source_path`;
- `loader_type`, `module_kind`;
- `capture_phase`;
- `source_tree_match`.

### 4.3 Edge-to-runtime statuses

| Status | Meaning |
|---|---|
| SOURCE_DECLARED | Import syntax or dynamic call exists in source |
| RUNTIME_OBSERVED | Matching module identity appears in runtime snapshot |
| RUNTIME_ALIAS_OBSERVED | Same source appears under an alternate module name |
| RUNTIME_IMPORT_FAILED | Explicit import failure event or loader error is captured |
| SOURCE_TARGET_ABSENT | Full pinned tree has no expected local target |
| LAZY_NOT_OBSERVED | Source edge is lazy and no matching runtime module was observed in this invocation |
| NOT_ATTEMPTED | Only if an explicit event/coverage receipt proves the activation condition was not reached |
| EXTERNAL_ORIGIN | Runtime module resolves outside the pinned source tree |
| DYNAMIC_TARGET_UNBOUNDED | Target expression cannot be bounded statically |
| UNKNOWN | Insufficient evidence |

Do not convert LAZY_NOT_OBSERVED into NOT_ATTEMPTED or IMPORT_FAILED based only on the absence of a `sys.modules` key.

## 5. Custom finder and loader boundary

The complete source-text screen found no direct occurrences of:
- `sys.meta_path` mutation;
- `sys.path_hooks` mutation;
- `sys.path_importer_cache` mutation;
- a class inheriting `MetaPathFinder` or `PathFinder`;
- `exec_module` implementation;
- `spec_from_file_location`;
- `importlib.import_module` or `importlib.reload`.

The full pinned Git tree also contains no:
- `.pth` files;
- `sitecustomize.py`;
- `usercustomize.py`;
- `conftest.py`;
- `pytest.ini`;
- `pyproject.toml` or `tox.ini` that could define repository-level pytest import hooks.

This is evidence about repository-controlled source/configuration only. It does not rule out:
- Python installation-level .pth or site customization;
- editable-install finders in the environment;
- third-party package import hooks;
- externally injected `PYTHONPATH`;
- custom meta-path finders installed before the test process starts.

The future runtime receipt should capture the names and types of existing `sys.meta_path` finders and `sys.path_hooks` callables, without invoking or mutating them. It must not serialize arbitrary object state or secrets.

## 6. Static versus runtime coverage limits

| Evidence | Can prove | Cannot prove |
|---|---|---|
| Git source import statement | declared module name and source span | successful runtime resolution |
| Literal dynamic import target | bounded requested name | target import succeeds |
| GlobalCore 25-entry map | finite possible engine module set | every engine was instantiated |
| Lazy import source | conditional import exists | activation occurred in this run |
| find_spec top-level call | package discoverability search is requested | package import/native load succeeds |
| sys.modules snapshot | modules cached at capture time | every import attempted earlier or every failed attempt |
| import failure receipt | a specific import failed in a run | all other contexts fail |
| no custom hook source match | no direct repository implementation found | no environment/external hook exists |

A complete runtime import graph requires both:
- static source edges, including edges not reached during the run;
- runtime observations and failure events from the same process.

Neither projection replaces the other.

## 7. Findings

- **IMP026:** two source files conditionally mutate `sys.path` at module import time.
- **IMP027:** GlobalCore has one bounded dynamic import call site covering 25 subject engine targets.
- **IMP028:** statistics engine has two literal SciPy dynamic import calls.
- **IMP029:** library readiness and chemistry optional-adapter tests use top-level `find_spec` checks; these are discoverability checks, not import success.
- **IMP030:** three test modules temporarily patch `sys.modules`; treat as test doubles and restore-scoped changes.
- **IMP031:** no direct repository-defined meta-path finder, path hook or custom loader implementation found in the 134 Python source screen.
- **IMP032:** no repository .pth/sitecustomize/usercustomize/conftest/pytest.ini/pyproject/tox import-hook config found in the complete tree.
- **IMP033:** absence from a runtime snapshot is not evidence of an unattempted or failed lazy import.
- **MOD038:** benchmark alias candidate is amplified by test/tooling import-time `sys.path` mutation; runtime proof remains outstanding.


## Correction recorded during Batch 355

A fresh fetch of the pinned source blob confirms that the earlier description of the benchmark module's path mutation as conditional was incorrect: line 20 calls list.insert unconditionally. The dependency-audit script's insertion remains conditional. Python 3.12.16's unittest loader also inserts the absolute top-level directory into sys.path when it is not already present; for the current workflow's directory-based discovery, this is the tests directory and the insertion is not removed in the ordinary directory-start branch. See the Batch 355 caller-attribution and path-state analysis for the corrected runtime receipt contract.

This correction changes the static risk classification, not the historical claim of runtime observation: no runtime module snapshot or path-transition probe has been executed.

## 8. Current status and authorization

- All 134 Python source blobs were line-screened for direct import-hook, module-cache and path-mutation patterns.
- Two module-level `sys.path` mutation sites and three test-scoped `sys.modules` patch sites were identified.
- No direct custom finder/loader implementation was found in repository source.
- Static and runtime import graph edge schemas/statuses are specified; runtime graph remains unobserved.
- No runtime probe, tests, fixtures, parser, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 9. Next batch

**Batch 353 — PR0 Runtime Import Receipt Event Model, Lazy Activation Evidence and Failure Attribution.**

- Define the exact runtime event stream needed to link source import edges to observed module identities.
- Distinguish import requested, finder resolved, loader entered, module inserted, execution completed and import failed.
- Specify lazy activation evidence for GlobalCore factories and optional capability libraries without invoking them during the static audit.
- Define how sys.path mutation and sys.modules patch contexts are represented in runtime receipts.
- Documentation-only; no runtime probe, parser, tests, fixtures, workflow, source, dependencies, merge or deployment changes.
