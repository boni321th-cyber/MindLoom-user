# PR0 Import-Target Resolution Audit, Package-Root Assumptions and Known-Path Closure Reconciliation — Batch 335

**Document ID:** MINDLOOM-ARCH-340  
**Research batch:** 335  
**Status:** PARTIAL — known import targets reconciled; repository-wide resolution not established  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 337–339

---

## 1. Executive result

This batch reconciles the import-target graph from Batch 333 with package-root and dependency-manifest evidence.

Three additional optional dependency manifests were located through the exact CI workflow references and fetched at the pinned commit:
- requirements-optional/science-core.txt;
- requirements-optional/chemistry.txt;
- requirements-optional/language-nlp.txt.

Together with src/__init__.py discovered in Batch 334, the known source closure now contains **89 paths: 68 Python files and 21 non-Python files**. This is the currently evidenced path closure, not a complete repository tree.

Key conclusions:
- Most observed local imports resolve to exact source paths within the 89-path known closure.
- GlobalCore's dynamic import has a bounded, statically provable 25-target set through the literal _ENGINE_MODULES map and exact factory closure. The call remains a dynamic-import Call node; no module is imported.
- src/engines and api lack __init__.py at their exact pinned paths. Python 3.12 namespace-package semantics may support these paths, but full-tree and runtime search-path completeness remain unproven.
- src/ai_engine.py has a relative import and an except-ImportError absolute fallback. The relative import is statically resolvable from package src; the absolute fallback's target depends on sys.path and must not be silently mapped to a root-level file.
- Optional package manifests and CI smoke jobs are distinct from production dependency readiness.

## 2. New path evidence

| Path | Blob SHA | Role |
|---|---|---|
| src/__init__.py | ff4fcd729a1a20955a3dae84b377c28571117751 | regular src package marker |
| requirements-optional/science-core.txt | eb9af00b4464e7396b50a297c024a1ab163f02bc | optional numerical/scientific dependency group |
| requirements-optional/chemistry.txt | f6f5c8fd9d564c80e13b65967891fa70a1153ffb | optional chemistry/native dependency group |
| requirements-optional/language-nlp.txt | 6f8039cabafc071937e3dc891d97476b6da5eba6 | optional language/NLP dependency group |

These four paths were not part of the 73-path union or the 12 additional import-target files from Batch 333. Adding them yields 89 known paths / 68 Python / 21 non-Python.

The three requirements-optional files were found because the pinned engine-dependency-audit workflow explicitly references the three matrix group names. This does not prove that the directory contains no other files.

## 3. Local import target reconciliation

### 3.1 Confirmed local target edges

| Importing source | Import target | Resolution |
|---|---|---|
| subject engines | src.engines.demand_driven_subject_engine | exact local file |
| subject engines | src.engines.source_grounded_subject_engine | exact local file |
| shared subject engines | src.engines.cross_discipline_capabilities | exact local file |
| mathematics_engine | src.engines.symbolic_math_executor | exact local file |
| computer_science_engine | src.engines.python_static_analysis | exact local file |
| engine_registry | src.engines.safe_math_executor | exact local file |
| engine_registry | src.engines.symbolic_math_executor | exact local file |
| engine_registry | src.engines.graph_lesson | exact local file |
| graph_lesson | src.engines.graph_spec | exact local file |
| source_grounded_subject_engine | src.engines.rag_knowledge_base | exact local file |
| rag_reasoning | src.engines.rag_knowledge_base | exact local file |
| output_validator | src.engines.safe_math_executor | exact local file |
| api/index.py | src.ai_engine | exact local file |
| api/index.py | src.ai_provider_policy | exact local file |
| api/index.py | src.engines.diagnostic_reasoning | exact local file |
| api/index.py | src.api_rate_limit | exact local file |
| api/index.py | src.engines.execution_orchestrator | exact local file |
| api/index.py | src.engines.global_core | exact local file |
| api/index.py | src.engines.library_readiness | exact local file |
| api/index.py | src.engines.question_router | exact local file |
| api/index.py | src.engines.task_planner | exact local file |
| api/index.py | src.engines.voice_engine | exact local file |
| capability_catalog | src.engines.engine_registry | exact local file |
| capability_catalog | src.engines.global_core | exact local file |
| task_planner | src.engines.capability_catalog | exact local file |
| execution_orchestrator | src.engines.engine_registry | exact local file |
| execution_orchestrator | src.engines.output_validator | exact local file |
| execution_orchestrator | src.engines.task_planner | exact local file |
| execution_orchestrator | src.engines.capability_catalog | exact local file |
| execution_orchestrator | src.engines.global_core | exact local file |
| ai_engine | src.engines.graph_spec | exact local file |
| ai_engine | src.engines.response_contract | exact local file |
| test_rag_knowledge_base | src.engines.rag_knowledge_base | exact local file |
| test_rag_knowledge_base | src.engines.rag_reasoning | exact local file |
| test_engine_input_contracts | src.engines.symbolic_math_executor | exact local file |

These edges are source-derived. They do not prove that importing a target succeeds in the Render image or that any handler executes correctly.

### 3.2 Package context

Exact pinned-path checks:
- src/__init__.py exists and contains only a package comment.
- src/engines/__init__.py does not exist at that exact path.
- api/__init__.py does not exist at that exact path.

Python 3.12 import documentation permits namespace packages without __init__.py, including namespace subpackages nested under regular packages. Therefore:
- src is a regular package;
- src.engines is a namespace-package candidate;
- api is a namespace-package candidate.

Because the full Git tree is unavailable, do not claim that every namespace-package portion or runtime search path is known. The parser should record PACKAGE_KIND_CANDIDATE and preserve the evidence level.

### 3.3 Relative/absolute fallback in src/ai_engine.py

Source lines 9–12:
- try: from .ai_provider_policy import ...
- except ImportError: from ai_provider_policy import ...

The relative form has package context src and maps to src/ai_provider_policy.py, whose exact blob is already in the known closure.

A repository-root ai_provider_policy.py was not found at the exact pinned path. The absolute fallback may work when the src directory itself is present on sys.path, for example in a direct-module compatibility context. The parser must:
- preserve both ImportFrom nodes;
- preserve the try/except ImportError ancestry;
- resolve the relative target to src.ai_provider_policy;
- mark the absolute fallback as SEARCH_PATH_DEPENDENT;
- not rewrite the absolute import as src.ai_provider_policy without explicit package/search-path proof.

This is a conditional fallback pair, not two unconditional dependencies.

## 4. Bounded static resolution of GlobalCore's dynamic factory import

### 4.1 Exact source pattern

global_core.py contains:
- a literal _ENGINE_MODULES map with 25 subject → module-stem entries;
- _factory(module_name), which returns a nested create closure;
- inside create, __import__(f"src.engines.{module_name}", fromlist=["create_engine"]);
- _CORE_ENGINE_FACTORIES, a dict comprehension over _ENGINE_MODULES.items() calling _factory(module).

### 4.2 Safe static proof

The parser may derive a **bounded dynamic target set** only if all these conditions hold:
1. _ENGINE_MODULES is one unique module-scope literal dictionary.
2. No mutation/reassignment/escape invalidates the map.
3. _factory is the unique supported local function.
4. The returned nested create closure is the exact supported function body.
5. The dynamic import call is exactly __import__(f"src.engines.{module_name}", fromlist=["create_engine"]).
6. The function parameter module_name is the one returned by the exact factory-comprehension value call.
7. The comprehension's iterator is the exact _ENGINE_MODULES.items() expression.
8. No alias, conditional, extra call or alternative module construction changes the target.

Result:
- 25 potential module targets, each sourced from one literal module-map value;
- edge kind DYNAMIC_IMPORT_BOUNDED_TARGET_SET;
- evidence proof references EX01 and the _factory function source span;
- no import statement is fabricated;
- no module is loaded or initialized.

If any proof condition fails, classify as DYNAMIC_IMPORT_COMPUTED_TARGET or DYNAMIC_IMPORT_UNRESOLVED. Do not evaluate the f-string or call _factory.

### 4.3 Runtime semantics remain separate

The dynamic import occurs when the lazy factory's create closure runs. The static proof establishes the declared possible target set only. It does not establish:
- that each module imports successfully;
- that create_engine exists or returns a valid engine;
- that all 25 modules are loaded at application startup;
- that the registry is runtime-ready;
- that any subject engine was instantiated during this audit.

## 5. Optional dependency manifest reconciliation

### 5.1 Base requirements

requirements.txt (SHA 90fda6a87ec984f543e9f3d4bb28be4e973110d3) includes:
- fastapi;
- pydantic;
- groq;
- python-dotenv;
- uvicorn[standard];
- edge-tts;
- piper-tts[alignment];
- lameenc;
- miniaudio;
- google-genai.

Observed source import names include fastapi, pydantic, groq, dotenv, edge_tts, piper_tts, lameenc, miniaudio and google.genai. Distribution names and import names are not always identical.

### 5.2 Optional science-core

requirements-optional/science-core.txt includes:
- sympy;
- numpy;
- scipy;
- pint;
- pymunk;
- z3-solver.

Observed source imports among the known Python closure include sympy, numpy and scipy. No source import for pint, pymunk or z3 was found in the inspected 68 known Python files; they remain DECLARED_WITHOUT_OBSERVED_EDGE, not proven unused.

### 5.3 Optional chemistry

requirements-optional/chemistry.txt includes:
- chempy;
- cantera;
- rdkit.

All three import names are present in chemistry_engine.py in handler-local/lazy code paths. This confirms source wiring and manifest declaration, not target-image native-library readiness.

### 5.4 Optional language-NLP

requirements-optional/language-nlp.txt includes:
- spacy;
- nltk;
- rapidfuzz;
- language-tool-python.

The known English engine imports spacy lazily. No import for nltk, rapidfuzz or language_tool_python was found in the inspected 68 known Python files. Do not infer they are unused repository-wide because the full tree is unavailable.

### 5.5 CI-only document dependencies

The mindloom-tests workflow installs pypdf and httpx alongside base/science-core requirements in the unit-test job. Its manually dispatched topic-benchmark job installs pypdf and python-docx directly.

rag_knowledge_base.py imports pypdf and docx lazily, but neither pypdf nor python-docx appears in the fetched base requirements or the three optional manifests. Therefore:
- CI test availability is established for the job that installs them;
- production/base-service availability is not established;
- a lazy import does not establish dependency readiness;
- other unenumerated manifests or external deployment settings remain possible but unverified.

### 5.6 Python version alignment

- .python-version declares 3.12.
- mindloom-tests unit job uses Python 3.12.
- engine-dependency-audit optional-adapter matrix uses Python 3.13.

This is a test-matrix divergence. Optional adapter smoke under Python 3.13 is not proof of compatibility with the Python 3.12 Render target. Native chemistry wheels and other platform-dependent packages require target-version/platform verification.

## 6. Import/dependency status vocabulary

Use separate statuses:
- IMPORT_EDGE_RESOLVED — source module target path is identified.
- IMPORT_EDGE_SEARCH_PATH_DEPENDENT — runtime sys.path may change target resolution.
- DYNAMIC_IMPORT_BOUNDED_TARGET_SET — exact static proof yields finite possible targets.
- DYNAMIC_IMPORT_UNRESOLVED — target cannot be derived without runtime evaluation.
- DECLARED_AND_SOURCE_WIRED — dependency is in a manifest and a source import is observed.
- DECLARED_WITHOUT_OBSERVED_EDGE — dependency is declared but no import was found in the inspected known closure.
- SOURCE_IMPORT_WITHOUT_KNOWN_MANIFEST — source import exists but no declaration was found in the fetched base/optional manifests.
- CI_ONLY_DECLARED — dependency is installed directly in a CI job but not in fetched runtime manifests.
- TARGET_RUNTIME_UNVERIFIED — no target-image import/readiness evidence.
- TREE_SCOPE_PARTIAL — repository-wide absence or completeness cannot be claimed.

Do not merge source wiring, dependency declaration, installation, successful import and production admission into one boolean.

## 7. Findings

- IMP019 — absolute import fallback depends on runtime sys.path and cannot be resolved to the src package automatically.
- IMP020 — GlobalCore dynamic import has a finite target set only under the exact EX01 factory-map proof.
- IMP021 — namespace package candidate cannot be promoted without complete tree/package-path evidence.
- DEP001 — pypdf/docx source imports are not declared in the fetched base or optional manifests; CI-only installation observed.
- DEP002 — manifest package has no observed source edge in the 68-file known Python closure.
- DEP003 — optional adapter smoke runs under Python 3.13 while the base target is Python 3.12.
- DEP004 — source import and manifest declaration do not prove native dependency readiness.
- DEP005 — optional manifest inventory is not complete until full tree enumeration.

## 8. Current known-path closure

| Category | Paths |
|---|---:|
| Batch 332 documented union | 73 |
| Batch 333 local import targets | 12 |
| Batch 334 package initializer | 1 |
| Batch 335 optional manifests | 3 |
| **Known path closure** | **89** |
| Python files | 68 |
| Non-Python files | 21 |

This is a known-path closure from source imports and workflow references, not a full repository file inventory. New local imports or unenumerated paths may expand it.

## 9. Current status and authorization

- Observed internal import edges reconciled against the known path set.
- GlobalCore's dynamic factory import has a bounded 25-target static proof design.
- Relative and absolute fallback semantics are separated; sys.path-dependent behavior remains unresolved.
- Three optional dependency manifests were fetched and reconciled against known imports and CI jobs.
- 89 known paths / 68 Python / 21 non-Python are recorded; full tree remains unavailable.
- EX18 remains PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 10. Next batch

**Batch 336 — PR0 Import Graph Integrity, Duplicate Module Identity and Source-Root Ambiguity Audit.**

- Detect multiple source paths that can represent one module name.
- Define module identity under src-root versus repository-root search paths.
- Reconcile aliases, relative imports and conditional fallback imports without runtime import.
- Define graph nodes for normal imports, dynamic bounded target sets and unresolved search-path-dependent edges.
- Add cycle, duplicate-name and package-namespace findings.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
