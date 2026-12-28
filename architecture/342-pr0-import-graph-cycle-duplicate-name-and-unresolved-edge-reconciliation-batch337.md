# PR0 Import Graph Cycle, Duplicate-Name and Unresolved-Edge Reconciliation Across the Known Source Closure — Batch 337

**Document ID:** MINDLOOM-ARCH-342  
**Research batch:** 337  
**Status:** PARTIAL — 19 additional source paths verified; full-tree completeness remains blocked  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 258, 268, 337–341

---

## 1. Executive result

This batch reconciles additional exact test-module evidence already named in the Batch 253 CI/source audit.

Seventeen test paths were fetched from the pinned commit using their exact names from the historical test-module inventory. The previously fetched tests/test_engine_dependency_audit.py was also added to the canonical known-path set. One further local source dependency, src/engines/lesson_pipeline.py, was discovered from tests/test_writing_voice_integration.py and fetched.

New additions:
- 18 test modules with exact blob SHAs;
- 1 production Python module (lesson_pipeline.py);
- total 19 new Python paths.

This corrects two earlier source-scope omissions:
1. tests/test_engine_dependency_audit.py was individually inspected in Batch 336 but was not included in the 90-path count.
2. The Batch 253 CI report named 17 additional test modules that had not yet been added to the known path closure.

The known-path closure now contains **109 paths: 89 Python files and 20 non-Python files**. This is a source-evidence closure, not a complete Git-tree inventory.

Manual review of the known production import edges found no confirmed direct static import cycle. GlobalCore's 25 dynamic factory edges remain a separate bounded dynamic edge set. No automated SCC algorithm or parser was run; this is a manually reconstructed graph review only.

## 2. Newly verified test modules

All paths below were fetched at commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.

| Path | Blob SHA | Lines | Primary role |
|---|---|---:|---|
| tests/test_capability_catalog.py | a07f3fa8d8b443fbe7f1dba06ac7f6bad2036086 | 69 | catalog projections |
| tests/test_engine_execution.py | 4de0eb64b6722852d2fc5e4eab2b4d1950209db5 | 16 | graph lesson execution |
| tests/test_engine_registry.py | db273ee684a81c5242cf63791b7d714dc388df89 | 103 | shared registry construction |
| tests/test_python_static_analysis.py | b3828ad974d4b9c7f302bf3898a75406567f7b19 | 70 | Python static-analysis behavior |
| tests/test_safe_math_executor.py | 3baf0f54929b79f3ddffa3dd85ffa59723dd4391 | 35 | safe expression evaluation |
| tests/test_ai_engine_model_policy.py | 57549d53e70bb1b4c1e7c9a66f001ed3c2dcfc26 | 108 | provider/model policy |
| tests/test_ai_engine_writing_quality.py | 685389ed9651d11cc27e9bdb7da8233a05e66f84 | 31 | writing quality behavior |
| tests/test_ai_model_compat.py | d28ccf29569d914f4d2f69ca3cd599b567b8bc47 | 24 | provider compatibility |
| tests/test_general_response.py | ab4fc0f281bd31f851ccbdc81ac515333a83680c | 40 | general response behavior |
| tests/test_lesson_generation_diagnostics.py | 595d6766f6218d7610d28abd22145d49ead588df | 68 | response diagnostics |
| tests/test_lesson_generation_failure.py | b7851665849af938073b9d77ee2e70fee9cdc3a4 | 27 | generation failure handling |
| tests/test_lesson_graph_normalization_safety.py | ec259c60cec9eca83d146ad358d742d26296c3f8 | 63 | lesson graph normalization |
| tests/test_lesson_voice_failure_isolation.py | 09c812bb8c6454ffab970a2167b7731de830bb95 | 54 | voice failure isolation |
| tests/test_response_contract.py | 27fa37ee362f8fb0c06af90c69704bb25a31ae2b | 88 | response contract |
| tests/test_teaching_sequence_contract.py | 8b94e43af058427c90eee6b918d8861516a0585c | 49 | teaching sequence structure |
| tests/test_writing_voice_integration.py | 875677ea51bf4b8346dc8c6af8fe2c82b8c7d474 | 149 | writing/voice integration |
| tests/test_engine_lesson_context.py | 0435c309c9e894ab6a4b69d667394570959a4059 | 106 | computation context in lesson generation |
| tests/test_engine_dependency_audit.py | f9087852455aef59a09aaf5a5cc70d77eeddcc6e | 130 | runtime dependency inventory audit |

The 17 named paths above, plus test_engine_dependency_audit.py, are all source files, not just test names from CI logs. The blob SHAs bind them to the pinned commit.

## 3. Additional local source target

tests/test_writing_voice_integration.py line 9 imports src.engines.lesson_pipeline.

| Path | Blob SHA | Lines | Imports |
|---|---|---:|---|
| src/engines/lesson_pipeline.py | 4e9486d684848307cbe6c9c2529b47d648c6df54 | 71 | future annotations, base64, pathlib.Path, typing.Any |

This is a production source path newly added to the known closure. The import screen found no additional local module target inside lesson_pipeline.py.

## 4. Test-to-production import edges

Observed from the newly fetched test modules:

| Test module | Production/tool target |
|---|---|
| test_capability_catalog | src.engines.capability_catalog |
| test_engine_execution | src.engines.graph_lesson |
| test_engine_registry | src.engines.engine_registry; src.engines.execution_orchestrator |
| test_python_static_analysis | src.engines.computer_science_engine; src.engines.python_static_analysis |
| test_safe_math_executor | src.engines.safe_math_executor |
| test_ai_engine_model_policy | src.ai_engine |
| test_ai_engine_writing_quality | src.ai_engine |
| test_ai_model_compat | src.ai_provider_policy |
| test_general_response | src.ai_engine |
| test_lesson_generation_diagnostics | src.ai_engine |
| test_lesson_generation_failure | src.ai_engine |
| test_lesson_graph_normalization_safety | src.ai_engine |
| test_lesson_voice_failure_isolation | api.index |
| test_response_contract | src.engines.response_contract |
| test_teaching_sequence_contract | src.ai_engine |
| test_writing_voice_integration | src.engines.lesson_pipeline; src.engines.response_contract |
| test_engine_lesson_context | src.ai_engine; api.index |
| test_engine_dependency_audit | scripts.audit_engine_dependencies |

All targets except the tooling relationship were already in the known path closure. lesson_pipeline.py was fetched as the one new production target.

Important scope distinctions:
- tests/test_engine_dependency_audit.py imports scripts.audit_engine_dependencies, which itself imports GlobalCore/catalog/readiness runtime modules. It is not an import edge from production to tests.
- scripts/audit_engine_dependencies.py scans tests as source text using pathlib/glob; file scanning is not a Python import edge.
- tests/test_lesson_voice_failure_isolation.py imports api.index as a module/attribute relationship; preserve the ImportFrom AST node and do not collapse it into a bare string path.
- tests/test_engine_lesson_context.py imports api.index inside a test method, so it is scope-local rather than module-top-level.
- test_safe_math_executor.py contains the string "__import__('os').system('id')" as input data. It is not a Call node in the test file's AST.

## 5. Import graph review

### 5.1 Known production graph

The manually reconstructed direct import graph has these principal layers:

1. API entrypoint: api.index.
2. AI/voice/provider: src.ai_engine, src.ai_provider_policy, src.engines.voice_engine, src.engines.diagnostic_reasoning.
3. orchestration: execution_orchestrator, task_planner, capability_catalog, engine_registry, output_validator.
4. GlobalCore: global_core and its bounded dynamic subject-engine factory edges.
5. Subject engines and shared base: 25 engine modules, source_grounded_subject_engine, demand_driven_subject_engine, cross_discipline_capabilities.
6. Local utilities: safe_math_executor, symbolic_math_executor, python_static_analysis, graph_lesson, graph_spec, response_contract, lesson_pipeline, rag_knowledge_base, rag_reasoning, library_readiness, api_rate_limit.

### 5.2 Direct-cycle review

The following dependency chains were inspected:
- task_planner → capability_catalog → engine_registry/global_core;
- execution_orchestrator → task_planner/capability_catalog/engine_registry/output_validator/global_core;
- engine_registry → safe_math_executor/symbolic_math_executor/graph_lesson → graph_spec;
- source_grounded_subject_engine → demand_driven_subject_engine/rag_knowledge_base;
- rag_reasoning → rag_knowledge_base;
- API → AIEngine/voice/orchestrator/router/planner/GlobalCore;
- subject engines → source-grounded/shared registration helpers.

No confirmed direct static import cycle was identified in these known edges. This is a manual review, not a computed SCC report. It cannot rule out cycles introduced by unenumerated files, package initializers, dynamic imports or runtime import hooks.

### 5.3 Dynamic factory edges

GlobalCore retains 25 DYNAMIC_IMPORT_BOUNDED_TARGET_SET edges derived from the literal _ENGINE_MODULES map under the exact proof from Batch 335.

These edges are not normal Import nodes. They are possible lazy targets when a factory is invoked. They must remain a separate edge kind in the graph and must not be treated as unconditional module-import execution.

### 5.4 Test graph versus production graph

Test modules depend on production modules. This is expected and should be reported in a separate graph layer.

The static report must not:
- count test imports as production runtime dependencies;
- infer that a production module imports a test because an audit script reads the file;
- include dynamic test method creation as module import;
- execute tests to discover import edges.

## 6. Duplicate module-name and path reconciliation

The known closure now includes 109 paths. Candidate module identity remains path-qualified.

Potential identity pairs to preserve:
- src.ai_engine versus ai_engine;
- src.engines.global_core versus engines.global_core;
- src.engines.* versus any same-named package under a different search root;
- api.index versus package attribute imports through from api import index;
- scripts.audit_engine_dependencies as a namespace-package module;
- tests.* as regular-package modules.

No second source path for ai_provider_policy, graph_spec or response_contract was found at the exact repository-root candidates checked. This does not authorize general duplicate-path absence claims for the full repository.

## 7. Import graph cycles and proof graph cycles

Two graph types must be reported separately:

**Source import graph**
- May contain valid or runtime-sensitive cycles.
- Report strongly connected components and their edge kinds.
- Do not mark every SCC as a parser failure.
- Include normal, conditional, local, test and dynamic bounded edges separately.

**Evidence/proof dependency graph**
- Must be a directed acyclic graph for deterministic report generation.
- A cycle in proof dependencies is an internal report-model error.
- Do not use topological sort to erase source import cycles or infer import order.

## 8. Corrected known-path closure accounting

Prior Batch 333–336 counts omitted the Python audit script from the original 73-path set and omitted some previously documented test paths from the expanded closure.

Corrections:
- The 73-path set contains **56 Python files and 17 non-Python files**, not 55/18. The missing Python path was scripts/audit_engine_dependencies.py, which was in the 20 supplementary paths.
- Batch 333's 12 additional import targets plus src/__init__.py and tests/__init__.py were already incorporated in the 90-path closure.
- Batch 337 adds 18 test modules and src/engines/lesson_pipeline.py: 19 additional Python paths.

Current known closure:
- 73 original documented path union;
- 12 import-target modules;
- src/__init__.py and tests/__init__.py;
- three optional dependency manifests;
- 18 additional test modules;
- src/engines/lesson_pipeline.py.

**Total: 109 paths / 89 Python files / 20 non-Python files.**

This is a known-path evidence closure. It is not the complete repository tree or the complete tests/test_*.py set.

## 9. Unresolved edges and scope blockers

- Full recursive Git tree remains unavailable.
- The 109 known paths may not include every Python module or test module.
- Dynamic import targets other than the bounded GlobalCore factory map remain unresolved.
- Package search roots and namespace-package portions remain incomplete.
- CI test module names may not exhaust every test path.
- Third-party import-to-distribution mapping and target-image readiness remain separate evidence tasks.
- No automated SCC computation was run; current cycle statement is a manual review result only.

## 10. Findings

- MOD011 — test/tooling import edge must be isolated from production dependency graph.
- MOD012 — a test reads source files without importing them; do not create false source import edges.
- MOD013 — a source file path was omitted from the previous Python subset count (audit script).
- MOD014 — additional CI-named test files exist outside the earlier 73-path evidence union.
- MOD015 — a new local import target (lesson_pipeline) expands the production source closure.
- MOD016 — test method-local imports require lexical scope metadata.
- MOD017 — source import SCC status is not equivalent to evidence-DAG acyclicity.
- MOD018 — manual no-cycle review is not an automated SCC proof.

## 11. Current status and authorization

- 18 additional test modules and lesson_pipeline.py fetched and SHA-bound.
- Test-to-production import edges reconciled for the new modules.
- Known-path closure corrected to 109 paths / 89 Python / 20 non-Python.
- Manual review found no confirmed direct static import cycle in the known production edges; no automated SCC run.
- Full Git tree, complete test manifest and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 12. Next batch

**Batch 338 — PR0 Known-Path Test-Tree Expansion, Remaining CI Test Modules and Source-Manifest Completeness Gate.**

- Reconcile every test module named by the pinned CI workflow and Batch 253 audit against exact file paths.
- Fetch and SHA-bind any remaining named test modules not already in the 109-path closure.
- Reconcile test discovery conventions, unittest/pytest collection, dynamically generated tests and namespace package context.
- Define the minimum evidence needed to promote the known test manifest from PARTIAL to COMPLETE.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
