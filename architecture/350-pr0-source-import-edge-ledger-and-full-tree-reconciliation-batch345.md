# PR0 Source-Import Graph Edge Ledger and Full-Tree Reconciliation — Batch 345

**Document ID:** MINDLOOM-ARCH-350  
**Research batch:** 345  
**Status:** IN_RESEARCH / DRAFT — full pinned Git-tree inventory verified; import graph remains source-screened, not AST-complete  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 333–349

---

## 1. Executive result

A recursive Git tree request for the exact pinned root tree succeeded and returned a complete, non-truncated tree. This supersedes the earlier assumption that the recursive tree was unavailable.

| Measure | Verified result |
|---|---:|
| Recursive tree entries | 226 |
| Directory/tree entries | 18 |
| Blob/file entries | 208 |
| Python files | 134 |
| Non-Python files | 74 |
| `tests/test*.py` files | 64 |
| Subject-engine modules mapped by GlobalCore | 25 |
| Tree response truncated | false |

The commit metadata was independently fetched and confirms:
- commit: `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`;
- root tree: `60c7a46e0a10fffacf5b85f347ea25ff51f5c875`.

All 134 Python blobs in the complete tree were fetched individually at the pinned commit and source-screened for import/from-import line starters and obvious `__import__` / `import_module` call sites. Returned file blob SHAs matched the recursive tree entries. This is a line-oriented source screen, **not** AST import extraction. Multi-line imports, exact lexical scopes, conditionality and all dynamic behavior still require a future parser.

## 2. Correction to previous source-scope status

Earlier batches reported a known-path closure of 149 paths / 128 Python / 21 non-Python because the recursive tree could not be obtained. The complete recursive tree now provides a stronger and authoritative path inventory for this pinned commit:

- 208 blob paths, not 149;
- 134 Python files, not 128;
- 74 non-Python files, not 21;
- 64 test-prefixed Python files under `tests/`, compared with 63 historical CI-named modules.

The prior 149-path set remains a historical evidence closure; it must not be relabelled as the full repository manifest. Exact set-difference reconciliation is still required to identify which paths were absent from the earlier closure and to match the 64 test paths against the 63 historical CI module names. The complete pinned Git-tree path scope is now available, but this does not resolve module search-path aliases or dynamic runtime targets.

## 3. Twenty-five GlobalCore subject-engine targets

The source file `src/engines/global_core.py` was fetched at the pinned commit (blob SHA `9837baf2bacd2a62941dbc33e211a4149b9768c4`). Its literal `_ENGINE_MODULES` mapping contains 25 subject IDs, and its factory expression is:

- `_CORE_ENGINE_FACTORIES = {subject: _factory(module) for subject, module in _ENGINE_MODULES.items()}`;
- `_factory` contains `__import__(f"src.engines.{module_name}", fromlist=["create_engine"])` at line 61.

This is one dynamic import call site with a bounded target set of 25 modules, not 25 separate source import statements and not 25 eager imports. The factories are lazy; this static audit does not instantiate any engine.

| Subject engine module | Blob SHA | Registration pattern |
|---|---|---|
| `src/engines/accounting_finance_engine.py` | `a7eb75dbc40e4558dbf7a2c30b56e6ad50a82082` | shared `register_discipline_capabilities` |
| `src/engines/arts_design_engine.py` | `cce08edf6cb8d9f2338d4f57befc0dbf6972ffcd` | shared `register_discipline_capabilities` |
| `src/engines/astronomy_engine.py` | `f1b1b8790513eb5b6bbaa377e79547ca064c829b` | direct `CapabilitySpec` declaration |
| `src/engines/bangla_engine.py` | `41193fcea8ee63c511a19688ff113d1fbbd75fc0` | direct `CapabilitySpec` declaration |
| `src/engines/biology_engine.py` | `adc6aa59fbb49af3367d29867ca3fa83155e0079` | direct `CapabilitySpec` declaration |
| `src/engines/business_management_engine.py` | `b44b86f5779aed4346a517fb4478320f84f6755c` | shared `register_discipline_capabilities` |
| `src/engines/chemistry_engine.py` | `8afcae3d504298c1fec81ede450db8128a73f0b4` | direct `CapabilitySpec` declaration |
| `src/engines/computer_science_engine.py` | `0f57e1e9f1076fb70486955cc912edf1387b95b6` | direct `CapabilitySpec` declaration |
| `src/engines/economics_engine.py` | `c244114af66e44cfce0943791c7216c437ffbbfb` | direct `CapabilitySpec` declaration |
| `src/engines/electronics_engine.py` | `35d01b8770ce057fa6168b5fa18d3d1a0ee0cbf1` | direct `CapabilitySpec` declaration |
| `src/engines/engineering_engine.py` | `c4e6e7fd5a42eb9a59323446aabd216465ef8cfd` | shared `register_discipline_capabilities` |
| `src/engines/english_engine.py` | `cf2879ed7835e134c40cc1efd4f0cb05bb800ce8` | direct `CapabilitySpec` declaration |
| `src/engines/geography_engine.py` | `04b64cf1428fe8717abe48d4bff39229d14d6014` | direct `CapabilitySpec` declaration |
| `src/engines/health_sports_science_engine.py` | `1a5395f1c2b208769e1f4988f7dd5c65ca03af1e` | shared `register_discipline_capabilities` |
| `src/engines/history_engine.py` | `af35bcd4e80887f29f975afae1d15c7823c98b45` | shared `register_discipline_capabilities` |
| `src/engines/ict_engine.py` | `1beb39a7851f794cff321f6fb0410d99ac65f372` | direct `CapabilitySpec` declaration |
| `src/engines/law_engine.py` | `9aa4c2616bafc59712a38daf4e465b9284099a3b` | shared `register_discipline_capabilities` |
| `src/engines/mathematics_engine.py` | `8db1df8394f735d7994bba70dbd30a19f9165dc5` | direct `CapabilitySpec` declaration |
| `src/engines/music_engine.py` | `2906f41fa5e44e53241b10306664c77aee50ecf3` | direct `CapabilitySpec` declaration |
| `src/engines/philosophy_ethics_engine.py` | `8afee32b3e01c76a590a92239f3a5f0d2e83482b` | shared `register_discipline_capabilities` |
| `src/engines/physics_engine.py` | `532ac1668edc4c65babfef0f270a6125536a85d2` | direct `CapabilitySpec` declaration |
| `src/engines/political_science_engine.py` | `73f5ceb2a338baa66e3e790b879d17ebc3fd5ec4` | shared `register_discipline_capabilities` |
| `src/engines/psychology_engine.py` | `ac2f7ac60c68b7ea81acfa517d1c8892df2ce80d` | shared `register_discipline_capabilities` |
| `src/engines/sociology_anthropology_engine.py` | `ef2135ee57de865a9a07baa873d76e0b6534415e` | shared `register_discipline_capabilities` |
| `src/engines/statistics_engine.py` | `7525f6e4e1c2d0e57bd9becbf7346369449e2f5e` | direct `CapabilitySpec` declaration |

Source-screen observations:
- 11 modules import `SourceGroundedSubjectEngine` and `register_discipline_capabilities` (shared registration path).
- 14 modules import `CapabilitySpec` and the shared subject base directly.
- Mathematics additionally imports `SymbolicMathExecutor`.
- Computer Science additionally imports `analyze_python_source` from `python_static_analysis`.
- Chemistry imports RDKit, SymPy, ChemPy and Cantera inside capability handlers.
- Statistics imports SciPy inside handler functions and also has literal-target `__import__("scipy")` version probes.
- Biology has a local `collections.Counter` import.
- Geography imports `Callable` and math; other subject modules are generally small and share the same base/registration contracts.

The counts describe source patterns in the pinned files. They do not prove that all 25 modules load successfully or that all declared capabilities are callable.

## 4. Core production import-edge ledger

The following internal edges were observed in source text. Line numbers are 1-based source lines at the pinned blob snapshot. Edges are classified by placement where that was established from the source review; the complete AST parser must independently confirm every scope/ancestor.

| Source path | Line(s) | Import target(s) | Edge class / note |
|---|---:|---|---|
| `api/index.py` | 21–33 | `src.ai_engine`, `src.ai_provider_policy`, `src.engines.diagnostic_reasoning`, `src.api_rate_limit`, `src.engines.execution_orchestrator`, `src.engines.global_core`, `src.engines.library_readiness`, `src.engines.question_router`, `src.engines.task_planner`, `src.engines.voice_engine` | production API-to-runtime imports |
| `src/ai_engine.py` | 10, 12 | `.ai_provider_policy`, `ai_provider_policy` | relative import plus ImportError fallback; preserve as two source edges |
| `src/ai_engine.py` | 37 | `src.engines.graph_spec` | production utility import |
| `src/ai_engine.py` | 623 | `src.engines.response_contract` | scope-local response validation import |
| `src/engines/capability_catalog.py` | 15–16 | `src.engines.engine_registry`, `src.engines.global_core` | catalog-to-registry/core |
| `src/engines/task_planner.py` | 8 | `src.engines.capability_catalog` | planner-to-catalog |
| `src/engines/execution_orchestrator.py` | 4–6 | `engine_registry`, `output_validator`, `task_planner` | orchestration dependencies |
| `src/engines/execution_orchestrator.py` | 19, 127 | `capability_catalog`, `global_core` | scope-local/lazy imports |
| `src/engines/engine_registry.py` | 99, 103, 107 | `safe_math_executor`, `symbolic_math_executor`, `graph_lesson` | imports inside registry builder |
| `src/engines/graph_lesson.py` | 6 | `src.engines.graph_spec` | graph renderer/spec dependency |
| `src/engines/graph_topic.py` | 5–7 | `graph_spec`, `graph_lesson`, `equation_lesson` | graph-topic utility; one target is absent |
| `src/engines/diagram_lesson.py` | 6 | `src.engines.concepts` | lesson helper |
| `src/engines/mathematics_engine.py` | 16 | `src.engines.symbolic_math_executor` | mathematics capability dependency |
| `src/engines/computer_science_engine.py` | 3 | `src.engines.python_static_analysis` | static-analysis capability dependency |
| `src/engines/source_grounded_subject_engine.py` | 14, 250 | `demand_driven_subject_engine`, `rag_knowledge_base` | base class plus lazy knowledge-base import |
| `src/engines/rag_reasoning.py` | 7 | `src.engines.rag_knowledge_base` | RAG reasoner dependency |
| `src/engines/output_validator.py` | 145 | `src.engines.safe_math_executor` | scope-local validation helper |
| `tests/test_engine_dependency_audit.py` | 3 | `scripts.audit_engine_dependencies` | test-to-tooling edge, not production edge |
| `tests/test_lesson_voice_failure_isolation.py` | 6 | `api.index` | package-submodule binding candidate |
| `tests/test_engine_lesson_context.py` | 68 | `api.index` | import inside test method; scope-local |
| `tests/test_writing_voice_integration.py` | 9–10 | `lesson_pipeline`, `response_contract` | test-to-production edges |
| `tests/test_learning_benchmark.py` | 4 | `tests.subject_topic_benchmark` | package-qualified benchmark import |
| `tests/test_subject_topic_quality.py` | 5, 23 | `tests.subject_topic_benchmark` and `from tests import subject_topic_benchmark` | two package-qualified spellings |
| `tests/test_subject_topic_benchmark.py` | 3 | `subject_topic_benchmark` | bare import of same benchmark path; duplicate identity risk |
| `tests/test_benchmark_checkpoint.py` | 6 | `benchmark_checkpoint` | bare support-module import |
| `tests/subject_topic_benchmark.py` | 24 | `benchmark_checkpoint` | bare support-module import |

The ledger intentionally separates production, test, benchmark and tooling edges. A test importing a production module is not evidence of a production-to-test dependency.

## 5. Confirmed missing local target

A full-tree comparison identifies one concrete local-target miss in the source-screened imports:

- source: `src/engines/graph_topic.py`;
- source blob SHA: `6c94fa5460b4fa36654a2bcd5b9d363ee98162e4`;
- line 7: `from src.engines.equation_lesson import _BN2EN`;
- expected path: `src/engines/equation_lesson.py`;
- target path is absent from the complete recursive tree.

This is no longer merely "outside the known 149-path manifest": the complete pinned tree contains no matching target path. Add finding:
- **UE015 / IMP024:** local import target absent from complete pinned tree.

Implications:
- importing `src.engines.graph_topic` will encounter this unresolved top-level import unless an external/custom import mechanism supplies the module;
- the source tree alone does not show a custom finder or alternate local path for this exact dotted name;
- no evidence from this audit shows that any production entrypoint imports `graph_topic`; therefore report the module-local defect without claiming the application startup is necessarily blocked;
- no code repair is made in this documentation batch.

## 6. Package and module identity findings

The full tree confirms:
- `src/__init__.py` exists: `src` is a regular package;
- `tests/__init__.py` exists: `tests` is a regular package;
- `src/engines/__init__.py` is absent: `src.engines` is a namespace-package portion beneath regular package `src`;
- `api/__init__.py` is absent: `api` is a namespace-package candidate;
- `scripts/__init__.py` is absent: `scripts` is a namespace-package candidate.

Known module identity risks remain:
- `tests/subject_topic_benchmark.py` can be exposed as `tests.subject_topic_benchmark` and `subject_topic_benchmark` under differing discovery/search-root contexts;
- `tests/benchmark_checkpoint.py` is imported by bare name from the benchmark script and its test;
- `src.ai_engine` and bare `ai_engine` are distinct possible identities under different source roots;
- `src.ai_provider_policy` and bare `ai_provider_policy` are connected by a relative/absolute fallback pattern;
- `from api import index` is a package-submodule binding, not a fictitious top-level `index.py`.

Do not merge module identity nodes solely because they resolve to the same source path.

## 7. Dynamic and lazy import register

| Source | Location | Construct | Required treatment |
|---|---:|---|---|
| `src/engines/global_core.py` | 61 | `__import__(f"src.engines.{module_name}", ...)` | one dynamic call site; bounded 25-target set |
| `src/engines/statistics_engine.py` | 149, 445 | `__import__("scipy")` | literal-target dynamic import call; separate from Import nodes |
| `tests/test_rate_limiting.py` | 197 | `__import__("fastapi")` | test-only literal-target dynamic import |
| `tests/test_gemini_voice_provider.py` | 86 | `__import__("pathlib")` | test-only literal-target dynamic import |
| `src/engines/library_readiness.py` | 8 | `importlib.util.find_spec` | package availability probe, not a module import statement |
| `src/engines/learning_analytics.py` | 111, 112, 229 | `pandas`, `pyBKT`, `river` | lazy optional imports; mocked tests do not prove real package readiness |
| `src/engines/chemistry_engine.py` | 10–11, 77, 122, 143 | RDKit, SymPy, ChemPy, Cantera | capability-local optional imports |
| `src/engines/voice_engine.py` | 39, 46, 80–81, 138–139, 224, 303–304, 425 | edge-tts, lameenc, miniaudio, Piper, Google GenAI | capability/provider-local optional imports |
| `src/engines/rag_knowledge_base.py` | 77–78, 93–95 | pypdf, python-docx, io, zipfile | ingestion-path imports |
| `src/engines/statistics_engine.py` | 120, 184, 316 | SciPy | handler-local imports |
| `src/engines/english_engine.py` | 14 | spaCy | method-local optional import |

The line screen also found two dangerous-code-like strings in tests:
- `tests/test_cross_discipline_capabilities.py` line 272;
- `tests/test_safe_math_executor.py` line 19 and `tests/test_symbolic_math_executor.py` line 27.

These are input strings/assertions, not executable imports in the test module. The future AST parser must distinguish Constant string data from Call nodes.

## 8. Test and source-role reconciliation

The complete tree contains 64 paths matching `tests/test*.py`. Previous batches reconciled 63 historical CI-named modules, but the current tree count is 64. This difference must be resolved by an exact set comparison; it is not valid to infer that all 64 ran in the historical CI job.

The tree also contains:
- benchmark script: `tests/subject_topic_benchmark.py`;
- benchmark helper: `tests/benchmark_checkpoint.py`;
- runtime audit tool: `scripts/audit_engine_dependencies.py`;
- separate admin utility: `scripts/grant_admin.py`.

The recursive tree includes frontend E2E tests and JavaScript tests outside the Python test manifest:
- `app/tests/e2e/lesson-playback.spec.ts`;
- `app/tests/lesson-audio.test.mjs`.

Therefore a "complete Python test tree" is not equivalent to a complete repository test inventory.

## 9. Import graph projection and completeness status

Continue using the graph projections from Document 349:
- G0_PRODUCTION_EAGER;
- G1_PRODUCTION_ALL_STATIC;
- G2_PRODUCTION_DYNAMIC_BOUNDED;
- G3_TEST;
- G4_BENCHMARK_TOOLING;
- G5_KNOWN_ALL;
- G6_ALIAS;
- G7_PROOF_DAG.

Updated evidence status:

| Gate | Status | Evidence |
|---|---|---|
| Pinned Git tree | COMPLETE | recursive tree response, truncated=false, exact root tree SHA |
| Blob path manifest | COMPLETE for pinned commit | 208/208 blob paths returned |
| Python source acquisition | COMPLETE for pinned tree | 134/134 Python blobs individually fetched; SHA matched tree |
| Manual import line screen | COMPLETE for bounded regex screen | 134/134 Python files screened |
| AST import extraction | NOT DONE | 0/134 parser-extracted |
| Local import target resolution | PARTIAL | one confirmed missing local target; package/search-root semantics remain |
| Dynamic import candidate coverage | PARTIAL | known call sites only; no AST-wide candidate sweep |
| Alias identity coverage | PARTIAL | prior 18 alias records; full module-name collision scan not computed |
| SCC computation | NOT DONE | no graph algorithm executed |
| Repository-wide import graph | PARTIAL | source line screen is not a full semantic graph |

The complete tree resolves the path-scope blocker for this exact commit, but not the import-graph semantic or AST-extraction gates.

## 10. Full pinned-tree blob manifest

The following manifest is generated from the recursive tree response. It binds every blob path to the Git object SHA and byte size. Directory entries are represented by the root-tree structure, not repeated as files.

| Path | Mode | Type | Git object SHA | Bytes |
|---|---|---|---|---:|
| `.env.example` | `100644` | blob | `7b8d4ec4b5e01f1ea3e43c68acebd4549df34bed` | 1875 |
| `.github/DEPLOYMENT.md` | `100644` | blob | `88766101241e9da06f871278080a5fcd294e5c5f` | 437 |
| `.github/workflows/engine-dependency-audit.yml` | `100644` | blob | `66bc04ce510439552b019767b6e59fade8de734b` | 3306 |
| `.github/workflows/mindloom-tests.yml` | `100644` | blob | `3e0199e343747893346564d20b847d38127bf20b` | 9177 |
| `.gitignore` | `100644` | blob | `6ee9bb96f2c3aae84133b333e77b6d493092d8a6` | 1131 |
| `.python-version` | `100644` | blob | `e4fba2183587225f216eeada4c78dfab6b2e65f5` | 5 |
| `README.md` | `100644` | blob | `951b1c741033012c031c2cfaa6e01e156a318702` | 75923 |
| `api/index.py` | `100644` | blob | `c288ab37654eb93cd88c575644b135dcce62fdee` | 42468 |
| `app/admin/page.tsx` | `100644` | blob | `72a731d31fe84626234aec804e6edec644ecff35` | 2774 |
| `app/globals.css` | `100644` | blob | `7ff6d91f3a22356763fd7e95de96e5c2650e59df` | 14539 |
| `app/layout.tsx` | `100644` | blob | `d634c4ea47e04925f2a480c2c814953191f9ae3b` | 344 |
| `app/lesson-audio.d.mts` | `100644` | blob | `78fa48c7041d7d42a4fb57002be65b0a092d1ea3` | 2093 |
| `app/lesson-audio.mjs` | `100644` | blob | `0ce9c6f40ad236ec82e5ef579eb2d2973c8e5a29` | 8802 |
| `app/page.tsx` | `100644` | blob | `f7d68ad56c91dab01ecaef646b1252cc7ca33fc1` | 39237 |
| `app/tests/e2e/lesson-playback.spec.ts` | `100644` | blob | `2d1bf54d8587320f20d7eae4827344d5a7574610` | 8088 |
| `app/tests/lesson-audio.test.mjs` | `100644` | blob | `a54ea72dfca9bc0803b8c87f7642b6caffd34eb5` | 7284 |
| `docs/ADAPTIVE_CAPABILITY_RUNTIME.md` | `100644` | blob | `56b6e8ba58ef209147aa6b23ae7a9acb285b2762` | 17591 |
| `docs/ADVANCED_LEARNING_TOOLING.md` | `100644` | blob | `b7c4801fb31a6e0df6ba59b39f57b938a8215c16` | 2963 |
| `docs/AUTONOMOUS_TEACHING_INTELLIGENCE_CONTRACT.md` | `100644` | blob | `1f64593b83a95e604dfbedf26696dc99795e8445` | 19349 |
| `docs/AUTONOMOUS_TEACHING_SYSTEM_BLUEPRINT.md` | `100644` | blob | `f7e1ef3f49e662d55087a1ec4489294091947b7d` | 12349 |
| `docs/BROWSER_ANIMATION_CONTRACTS.md` | `100644` | blob | `553745c48feca2560a32cdc2dbdad34dded94658` | 940 |
| `docs/CANONICAL_CAPABILITY_CONTRACT_MIGRATION.md` | `100644` | blob | `edfa36fe86c4fb19e278c738f4b7c268335cb36e` | 14391 |
| `docs/CROSS_SUBJECT_DIAGNOSTIC_REASONING.md` | `100644` | blob | `db43e445cda5071d0c10fc9b6abf012ba007cf2a` | 2161 |
| `docs/LEARNING_LIBRARY_CATALOG.md` | `100644` | blob | `141209ab502d215ac282139af1ae50e0624c68a5` | 20399 |
| `docs/LIVE_LESSON_BENCHMARK.md` | `100644` | blob | `bdd3fca97c5744eff856e0a655b45ddc120d3a29` | 6329 |
| `docs/MINDLOOM_SYSTEM_FAILURE_AUDIT.md` | `100644` | blob | `aa75481fd1f4d1ca36e46a91135065d024146db6` | 18504 |
| `docs/OPTIONAL_LIBRARY_READINESS.md` | `100644` | blob | `b4da6ca6a164e2265b4efa9d99bff367aab55c0c` | 3039 |
| `docs/PDF_OCR_INGESTION.md` | `100644` | blob | `45c8dfa24594d9aef45ed36ae2e7143e5dffd085` | 897 |
| `docs/RAG_KNOWLEDGE_BASE.md` | `100644` | blob | `a63f85c68431bc1805c993311a8530947b1cbe18` | 3235 |
| `docs/SHARED_LEARNING_ANALYTICS.md` | `100644` | blob | `d1b52d2f77398b9ae5352242406c017e971968ee` | 4726 |
| `docs/SUBJECT_ENGINE_BATCH_STATUS.md` | `100644` | blob | `4ed3ec5e46d0cf94c9d138b90d6c4ce1ac042f51` | 2585 |
| `docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md` | `100644` | blob | `3dc439f628b62d891ec4f30591c495b606559060` | 13450 |
| `docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md` | `100644` | blob | `3a3b8c90e09d5618b07aa67b10bcf3a7021c4d0a` | 10433 |
| `docs/TEACHING_SEQUENCE_ARCHITECTURE.md` | `100644` | blob | `481722e6de26c699afbb8cfdff8a61af4510bb58` | 6091 |
| `docs/UNIVERSAL_KNOWLEDGE_INGESTION.md` | `100644` | blob | `e38da17d33a7180abcc4b974858ed9f9d02dae9d` | 953 |
| `docs/VOICE_ENGINE_RELIABILITY.md` | `100644` | blob | `9b4ea9b3e6693521551813c8ab2438ddcd69fb02` | 5436 |
| `knowledge/history/language-movement.md` | `100644` | blob | `55baa0213474e6cdc8f1703d5c453301c4985dc2` | 6226 |
| `lib/supabase.ts` | `100644` | blob | `5a5827b3fdd2d6b99dd7a8536661d03d854058c5` | 546 |
| `next.config.ts` | `100644` | blob | `92f25b70455dd8fda495e5dac566514cf5ae95a7` | 931 |
| `package.json` | `100644` | blob | `ea61ad850e14ec9a7b28f0be4a4b6fcb5c8792bc` | 611 |
| `playwright.config.ts` | `100644` | blob | `e175517c18cf307b6b1d4ec98deaa73c6c18fac3` | 653 |
| `render.yaml` | `100644` | blob | `02f46afd35cf1c6254127a2d6b5ea41846ce4f02` | 599 |
| `requirements-optional/accessible-content.txt` | `100644` | blob | `e156d3c7c8500e89fc77bd36a726c3bfcfc168c4` | 155 |
| `requirements-optional/animation-rendering.txt` | `100644` | blob | `f62d1230e108e955b56cabe46c1c2d2fd7e19055` | 215 |
| `requirements-optional/astronomy.txt` | `100644` | blob | `98fd20b591a7643cb1710c895dbb8140a3cec907` | 116 |
| `requirements-optional/audio-worker.txt` | `100644` | blob | `152386f2fe6d385e1eb70622d9475f22649693be` | 231 |
| `requirements-optional/biology.txt` | `100644` | blob | `9d1fa905c8ee9c9ac7eb8007f4020c165e646bcc` | 132 |
| `requirements-optional/chemistry.txt` | `100644` | blob | `f6f5c8fd9d564c80e13b65967891fa70a1153ffb` | 199 |
| `requirements-optional/computer-vision.txt` | `100644` | blob | `2ba447770279e3cc44ba909132e533b174fcfc9f` | 152 |
| `requirements-optional/data-analytics.txt` | `100644` | blob | `cf22fe32e327b1e27c82ea506baf7719e25e7cf1` | 132 |
| `requirements-optional/documents-ocr.txt` | `100644` | blob | `d28de1023073fd7e8a240bd1f6b3fa678a98f50e` | 143 |
| `requirements-optional/embedding-worker.txt` | `100644` | blob | `ad36d60e9063fdcefe168408cd9aeebce9f854d4` | 155 |
| `requirements-optional/engineering.txt` | `100644` | blob | `8f9d0eacd4d48e212292843b0d8eb2c8f8010884` | 126 |
| `requirements-optional/geospatial.txt` | `100644` | blob | `4520ae27664e0af536f93465246a57165a9f7033` | 173 |
| `requirements-optional/language-nlp.txt` | `100644` | blob | `6f8039cabafc071937e3dc891d97476b6da5eba6` | 150 |
| `requirements-optional/learning-science.txt` | `100644` | blob | `bee0fa6109d5e0f16f4fb3826cde8af3784e5ac8` | 208 |
| `requirements-optional/multimodal-models.txt` | `100644` | blob | `245ff00791c8cc0ef4443ddd338de1002559c664` | 312 |
| `requirements-optional/music.txt` | `100644` | blob | `017358ac083029b8579248fb3afc7af6f504c706` | 85 |
| `requirements-optional/notebook-sandbox.txt` | `100644` | blob | `8ec1875fff4772dc53fad8c2c106b60db3280703` | 175 |
| `requirements-optional/readability-accessibility.txt` | `100644` | blob | `c467e3db97be8c432970494b8448cd40b3a809d3` | 163 |
| `requirements-optional/science-core.txt` | `100644` | blob | `eb9af00b4464e7396b50a297c024a1ab163f02bc` | 219 |
| `requirements-optional/visualization.txt` | `100644` | blob | `ac3b099bb368eeea465895824bb26c7d566febcf` | 176 |
| `requirements.txt` | `100644` | blob | `90fda6a87ec984f543e9f3d4bb28be4e973110d3` | 203 |
| `scripts/audit_engine_dependencies.py` | `100644` | blob | `fa2576f3b801b96ca4852fd3dfc4eb55410f5ade` | 20112 |
| `scripts/grant_admin.py` | `100644` | blob | `64be3e265256bb18359bdc462ca80ee77bcdb2d9` | 2475 |
| `src/__init__.py` | `100644` | blob | `ff4fcd729a1a20955a3dae84b377c28571117751` | 23 |
| `src/ai_engine.py` | `100644` | blob | `3a77db24a5e464266b0c238ceb90d012ef24f27c` | 51805 |
| `src/ai_provider_policy.py` | `100644` | blob | `b30acc372e7a9094c8e826375998c442a94bb404` | 4290 |
| `src/api_rate_limit.py` | `100644` | blob | `0bcbeec1a4238a99872aa4a886065e03fe6c8055` | 3889 |
| `src/engines/accounting_finance_engine.py` | `100644` | blob | `a7eb75dbc40e4558dbf7a2c30b56e6ad50a82082` | 645 |
| `src/engines/arts_design_engine.py` | `100644` | blob | `cce08edf6cb8d9f2338d4f57befc0dbf6972ffcd` | 603 |
| `src/engines/astronomy_engine.py` | `100644` | blob | `f1b1b8790513eb5b6bbaa377e79547ca064c829b` | 1705 |
| `src/engines/bangla_engine.py` | `100644` | blob | `41193fcea8ee63c511a19688ff113d1fbbd75fc0` | 1359 |
| `src/engines/biology_engine.py` | `100644` | blob | `adc6aa59fbb49af3367d29867ca3fa83155e0079` | 2437 |
| `src/engines/business_management_engine.py` | `100644` | blob | `b44b86f5779aed4346a517fb4478320f84f6755c` | 651 |
| `src/engines/capability_catalog.py` | `100644` | blob | `fec7fbb5365bc224d9609f020cc9f830e32f90c7` | 6214 |
| `src/engines/chemistry_engine.py` | `100644` | blob | `8afcae3d504298c1fec81ede450db8128a73f0b4` | 8488 |
| `src/engines/claim_evidence_auditor.py` | `100644` | blob | `7096397f0cfdcccf2f414388e6a54c6896b24146` | 4704 |
| `src/engines/computer_science_engine.py` | `100644` | blob | `0f57e1e9f1076fb70486955cc912edf1387b95b6` | 935 |
| `src/engines/concepts.py` | `100644` | blob | `6ad8232914a65d3832343fab52cb3aca654c752b` | 454 |
| `src/engines/cross_discipline_capabilities.py` | `100644` | blob | `b48e71213a02528628e29872dcb9fe585bd0d0ca` | 59647 |
| `src/engines/demand_driven_subject_engine.py` | `100644` | blob | `c7c86332a13e3eae19970c10f346ea555f179b51` | 9890 |
| `src/engines/diagnostic_reasoning.py` | `100644` | blob | `4852f99014d0ecf422eabf151a2ae021f9e74aef` | 4050 |
| `src/engines/diagram_lesson.py` | `100644` | blob | `03558296c8198750a2fb9bfbf1e231337555fc0d` | 16293 |
| `src/engines/diagrams.py` | `100644` | blob | `a1cf784bd275c89900f6625a90ead5be3a7be588` | 2876 |
| `src/engines/economics_engine.py` | `100644` | blob | `c244114af66e44cfce0943791c7216c437ffbbfb` | 3726 |
| `src/engines/electronics_engine.py` | `100644` | blob | `35d01b8770ce057fa6168b5fa18d3d1a0ee0cbf1` | 2095 |
| `src/engines/engine_registry.py` | `100644` | blob | `92ffa773d1ffc447bb87d98f334a791b5337991c` | 5307 |
| `src/engines/engineering_engine.py` | `100644` | blob | `c4e6e7fd5a42eb9a59323446aabd216465ef8cfd` | 599 |
| `src/engines/english_engine.py` | `100644` | blob | `cf2879ed7835e134c40cc1efd4f0cb05bb800ce8` | 1945 |
| `src/engines/evidence_verifier.py` | `100644` | blob | `2ee081d6989453f33ae6fde5ae20791f916e2d44` | 2573 |
| `src/engines/execution_orchestrator.py` | `100644` | blob | `3a0463ab8c79d04616d205c5a1acbc8ff4bb1124` | 8855 |
| `src/engines/geography_engine.py` | `100644` | blob | `04b64cf1428fe8717abe48d4bff39229d14d6014` | 4468 |
| `src/engines/global_core.py` | `100644` | blob | `9837baf2bacd2a62941dbc33e211a4149b9768c4` | 7643 |
| `src/engines/graph_lesson.py` | `100644` | blob | `0c1d71ee0215b7ec10c6439358c74de4de6a14a8` | 6045 |
| `src/engines/graph_spec.py` | `100644` | blob | `7c322402c12a6594478deed1413ca51a67626f49` | 3554 |
| `src/engines/graph_topic.py` | `100644` | blob | `6c94fa5460b4fa36654a2bcd5b9d363ee98162e4` | 1778 |
| `src/engines/handwriting_engine.py` | `100644` | blob | `2d78656ad698ffebcd9502ce2a12af9f6660f4e7` | 4798 |
| `src/engines/health_sports_science_engine.py` | `100644` | blob | `1a5395f1c2b208769e1f4988f7dd5c65ca03af1e` | 661 |
| `src/engines/history_engine.py` | `100644` | blob | `af35bcd4e80887f29f975afae1d15c7823c98b45` | 575 |
| `src/engines/ict_engine.py` | `100644` | blob | `1beb39a7851f794cff321f6fb0410d99ac65f372` | 5543 |
| `src/engines/knowledge_retriever.py` | `100644` | blob | `6af4524c51e16bdfe4c6b65aad0a64da8a9df12e` | 3465 |
| `src/engines/law_engine.py` | `100644` | blob | `9aa4c2616bafc59712a38daf4e465b9284099a3b` | 599 |
| `src/engines/learning_analytics.py` | `100644` | blob | `95f8247d382a6f0c3ca80fb88346f02c9dc41c95` | 16853 |
| `src/engines/lesson_pipeline.py` | `100644` | blob | `4e9486d684848307cbe6c9c2529b47d648c6df54` | 2858 |
| `src/engines/lesson_player.py` | `100644` | blob | `f820d3a1a3a363a36ce4224b59649144520e9220` | 37682 |
| `src/engines/library_readiness.py` | `100644` | blob | `1195759baa87f83910d0eeabc77ed1c802360573` | 7547 |
| `src/engines/mathematics_engine.py` | `100644` | blob | `8db1df8394f735d7994bba70dbd30a19f9165dc5` | 1812 |
| `src/engines/music_engine.py` | `100644` | blob | `2906f41fa5e44e53241b10306664c77aee50ecf3` | 1723 |
| `src/engines/output_validator.py` | `100644` | blob | `8801dbb55406bb51b5f92f52933346db778960a6` | 13088 |
| `src/engines/pdf_knowledge_ingestion.py` | `100644` | blob | `aad722d49aa082ad58e001528f6e25bf65778735` | 3950 |
| `src/engines/philosophy_ethics_engine.py` | `100644` | blob | `8afee32b3e01c76a590a92239f3a5f0d2e83482b` | 639 |
| `src/engines/physics_engine.py` | `100644` | blob | `532ac1668edc4c65babfef0f270a6125536a85d2` | 5088 |
| `src/engines/political_science_engine.py` | `100644` | blob | `73f5ceb2a338baa66e3e790b879d17ebc3fd5ec4` | 633 |
| `src/engines/psychology_engine.py` | `100644` | blob | `ac2f7ac60c68b7ea81acfa517d1c8892df2ce80d` | 593 |
| `src/engines/python_static_analysis.py` | `100644` | blob | `cc71b626f86024f83e3b505a447641d3a74f903f` | 8110 |
| `src/engines/question_router.py` | `100644` | blob | `73ffaa5a51ca28481b00d205ad241b0b1187cf4b` | 16739 |
| `src/engines/rag_knowledge_base.py` | `100644` | blob | `744791a46bfcf80e1b333f552cb4c5c62e4240d0` | 17026 |
| `src/engines/rag_reasoning.py` | `100644` | blob | `0c24d09b40212fdd2689e6f60ffc0cd6d4856055` | 3436 |
| `src/engines/response_contract.py` | `100644` | blob | `fa51287d18982a70a72bdbc2f3c1a789729036ab` | 4688 |
| `src/engines/safe_math_executor.py` | `100644` | blob | `c275d6f0c2dd99cac64f2d49cca0ed4ccb8600b0` | 2486 |
| `src/engines/sociology_anthropology_engine.py` | `100644` | blob | `ef2135ee57de865a9a07baa873d76e0b6534415e` | 669 |
| `src/engines/source_grounded_subject_engine.py` | `100644` | blob | `a6217f1daee10fbfa3767d2348fb65d12e329a9f` | 15063 |
| `src/engines/statistics_engine.py` | `100644` | blob | `7525f6e4e1c2d0e57bd9becbf7346369449e2f5e` | 26891 |
| `src/engines/symbolic_math_executor.py` | `100644` | blob | `6cba8ffed963c5134c9d8c03b8c9e17ea94d87ac` | 5719 |
| `src/engines/task_planner.py` | `100644` | blob | `c0eaedb5f42f33ab292735fbf6defce3f5169e42` | 5049 |
| `src/engines/trusted_source_retriever.py` | `100644` | blob | `d4eb6c9b9c1dc95486f43515e79f67b00ecec24d` | 4606 |
| `src/engines/universal_knowledge_ingestion.py` | `100644` | blob | `513e579853460be6a7b1bbe3d6d2859ebf061b52` | 8763 |
| `src/engines/voice_engine.py` | `100644` | blob | `ada0c44d7062641706e5cf52d28359a551a91105` | 32476 |
| `supabase/migrations/20261216041131_mindloom_rls_access_hardening.sql` | `100644` | blob | `3346d5031a24e6805d978d49251cdba4384595a5` | 2207 |
| `supabase/migrations/20261216041230_mindloom_admin_foreign_key_indexes.sql` | `100644` | blob | `99913648e628a7111551ea6018db2ea98402a40d` | 278 |
| `supabase/migrations/20261216043000_mindloom_general_subject_sessions.sql` | `100644` | blob | `28526183269e1d0dc7b29e3d68754b88348b6489` | 473 |
| `supabase/migrations/20261216043500_mindloom_persist_lesson_content.sql` | `100644` | blob | `dba42dc535c5634fda7f8316b573882dfc491f65` | 479 |
| `supabase/migrations/20261216050000_mindloom_assessment_mastery_pipeline.sql` | `100644` | blob | `639244f4d8727fa5ccbb55276de0a35b0dae2ffd` | 6703 |
| `supabase/migrations/20261216050500_mindloom_adaptive_recommendations.sql` | `100644` | blob | `502616e7a11b7ef42bd6bb33eb4a906fbd4f7006` | 4498 |
| `supabase/migrations/20261220000000_mindloom_api_rate_limits.sql` | `100644` | blob | `a82d08fef05df212a4a87348961f032b7a661f46` | 2179 |
| `supabase/migrations/20261222052619_mindloom_voice_generation_jobs.sql` | `100644` | blob | `54fb4b0bc6beae410fedbf0b2e7e4eb367f11618` | 867 |
| `supabase/migrations/20261222090000_restore_private_api_rate_limit_rpc.sql` | `100644` | blob | `b4edb1f96dd8d1807693985e24f2469794d8ed6a` | 2452 |
| `supabase/migrations/20261223160045_mindloom_voice_job_ownership.sql` | `100644` | blob | `be28259f7ac17ab4dddae929a5bb7b95263afefb` | 421 |
| `tests/__init__.py` | `100644` | blob | `24fe13a85b786b582c3713d7b569c337e1d664ab` | 35 |
| `tests/benchmark_checkpoint.py` | `100644` | blob | `77c0bc4d2916dce3987e6677139add339dfd259a` | 2643 |
| `tests/subject_topic_benchmark.py` | `100644` | blob | `cbd71e4fd7eee5772a09526ad1afa6245e0dc4dc` | 48752 |
| `tests/test_ai_engine_generation_retry.py` | `100644` | blob | `844dabf53f036e1fc0fc368dd98608148cea9769` | 4046 |
| `tests/test_ai_engine_model_policy.py` | `100644` | blob | `57549d53e70bb1b4c1e7c9a66f001ed3c2dcfc26` | 3883 |
| `tests/test_ai_engine_writing_quality.py` | `100644` | blob | `685389ed9651d11cc27e9bdb7da8233a05e66f84` | 1155 |
| `tests/test_ai_model_compat.py` | `100644` | blob | `d28ccf29569d914f4d2f69ca3cd599b567b8bc47` | 1058 |
| `tests/test_assessment_access.py` | `100644` | blob | `9fd71183b033cc3fde7fa11f1b45c47c2e98af91` | 1244 |
| `tests/test_assessment_generation_limits.py` | `100644` | blob | `b93917f6f500b6ac7bb8df122c1c7ee75c473fbc` | 10904 |
| `tests/test_benchmark_checkpoint.py` | `100644` | blob | `b6ac561c5a63e1684bf6b2acc056e6580eaf3cec` | 3506 |
| `tests/test_browser_animation_contracts.py` | `100644` | blob | `48b282b85cc013ada358a46f5f15699a983dfe56` | 1180 |
| `tests/test_capability_catalog.py` | `100644` | blob | `a07f3fa8d8b443fbe7f1dba06ac7f6bad2036086` | 2691 |
| `tests/test_chemistry_optional_adapters.py` | `100644` | blob | `15ea9ae2bfd22a85d0596bc597076739f8a1408f` | 2557 |
| `tests/test_claim_evidence_auditor.py` | `100644` | blob | `c86392ca454d02584184590bba0edbe3e9826059` | 3042 |
| `tests/test_cross_discipline_capabilities.py` | `100644` | blob | `79a8b3ed68337082d5e5dd4d40ff1a335ccf3c98` | 24937 |
| `tests/test_demand_driven_subject_engine.py` | `100644` | blob | `5679694852d8537943d21eb5cf5b99ab106ef92b` | 5040 |
| `tests/test_diagnostic_reasoning.py` | `100644` | blob | `ac98fb2619f8ab07df634c00642d8ddf21aa6a24` | 2250 |
| `tests/test_engine_dependency_audit.py` | `100644` | blob | `f9087852455aef59a09aaf5a5cc70d77eeddcc6e` | 6526 |
| `tests/test_engine_edge_cases.py` | `100644` | blob | `7fabf9c2abe20ea3f7beef9aa09314d70f868488` | 3721 |
| `tests/test_engine_execution.py` | `100644` | blob | `4de0eb64b6722852d2fc5e4eab2b4d1950209db5` | 449 |
| `tests/test_engine_input_contracts.py` | `100644` | blob | `59bf7500421d4434290d91cb80926208cf1ce2ac` | 2604 |
| `tests/test_engine_lesson_context.py` | `100644` | blob | `0435c309c9e894ab6a4b69d667394570959a4059` | 5330 |
| `tests/test_engine_metamorphic_properties.py` | `100644` | blob | `95dfd43934b27bc9063c3ad5cf85fdcba05f8caa` | 8731 |
| `tests/test_engine_registry.py` | `100644` | blob | `db273ee684a81c5242cf63791b7d714dc388df89` | 4661 |
| `tests/test_engine_regression_200.py` | `100644` | blob | `274753439b426dd227dc758f7b29ca58cb1c562c` | 10011 |
| `tests/test_execution_plan_binding.py` | `100644` | blob | `819248f95906ab3df9ad45ef254e1936bda227ca` | 4719 |
| `tests/test_gemini_voice_provider.py` | `100644` | blob | `02559bddaea93bcee5e1420e74c348631c5c6d52` | 4903 |
| `tests/test_general_response.py` | `100644` | blob | `ab4fc0f281bd31f851ccbdc81ac515333a83680c` | 1451 |
| `tests/test_geography_engine.py` | `100644` | blob | `6242bb7dfc145b5106b40a0462ce7687198e920a` | 3136 |
| `tests/test_global_core_manifest.py` | `100644` | blob | `9f719915ef06301b02635a7e9602065b0d8ec101` | 1860 |
| `tests/test_knowledge_retriever.py` | `100644` | blob | `cfd32edb239e48a8f79129974dd71c4b81c02828` | 2510 |
| `tests/test_learning_analytics.py` | `100644` | blob | `684f64932e859dc176735219ca13af45502201c8` | 9522 |
| `tests/test_learning_benchmark.py` | `100644` | blob | `748e95ba297d92f2d274797a2a5a6b681283fbfc` | 3278 |
| `tests/test_lesson_generation_diagnostics.py` | `100644` | blob | `595d6766f6218d7610d28abd22145d49ead588df` | 2473 |
| `tests/test_lesson_generation_failure.py` | `100644` | blob | `b7851665849af938073b9d77ee2e70fee9cdc3a4` | 1004 |
| `tests/test_lesson_graph_normalization_safety.py` | `100644` | blob | `ec259c60cec9eca83d146ad358d742d26296c3f8` | 2266 |
| `tests/test_lesson_voice_failure_isolation.py` | `100644` | blob | `09c812bb8c6454ffab970a2167b7731de830bb95` | 2226 |
| `tests/test_library_readiness.py` | `100644` | blob | `d684e118c20ba93b3bf7128d1095a2135f4538ce` | 2309 |
| `tests/test_optional_library_manifests.py` | `100644` | blob | `a39951306ec3c8612792a09c502339c59af38b0d` | 2090 |
| `tests/test_output_validator.py` | `100644` | blob | `449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44` | 7035 |
| `tests/test_pdf_knowledge_ingestion.py` | `100644` | blob | `cf798dbfdac5e8aba7f68927a2ff1a8da3ba587b` | 2043 |
| `tests/test_python_static_analysis.py` | `100644` | blob | `b3828ad974d4b9c7f302bf3898a75406567f7b19` | 2997 |
| `tests/test_question_router.py` | `100644` | blob | `758bf37f610225b7748d20e751b7f22721d224d1` | 6306 |
| `tests/test_rag_knowledge_base.py` | `100644` | blob | `dbffb46a792ac76e81a32c167ff6fa9030693fda` | 6635 |
| `tests/test_rate_limiting.py` | `100644` | blob | `c8726d5487d900728e94183a30f09c00f21b534c` | 12844 |
| `tests/test_response_contract.py` | `100644` | blob | `27fa37ee362f8fb0c06af90c69704bb25a31ae2b` | 3306 |
| `tests/test_safe_math_executor.py` | `100644` | blob | `3baf0f54929b79f3ddffa3dd85ffa59723dd4391` | 1150 |
| `tests/test_statistics_probability.py` | `100644` | blob | `b58480de444770135a6bdb62a794528ab9d13af5` | 6796 |
| `tests/test_student_access_boundaries.py` | `100644` | blob | `aee43e8af986283c507297df9f1c99e3d4c9d2e2` | 3363 |
| `tests/test_subject_engine_batch.py` | `100644` | blob | `14be86edcba901e4d551e66210152cdebda64efa` | 15582 |
| `tests/test_subject_engine_capability_matrix.py` | `100644` | blob | `cb4f2c9dfeade61b1159cb5dc80d9a144aadb279` | 12068 |
| `tests/test_subject_teaching_guides.py` | `100644` | blob | `33297d579fcdde777b88158b3de48d4bde5ad890` | 2145 |
| `tests/test_subject_topic_benchmark.py` | `100644` | blob | `06be7a113f292e949ed9ee06eea8062cb640bf1d` | 2284 |
| `tests/test_subject_topic_quality.py` | `100644` | blob | `e84a5f7f0acdb9e56430859550440be8adbfb64e` | 1388 |
| `tests/test_supabase_api_key_headers.py` | `100644` | blob | `869af4f794bb034fdd7dee53fd5581d567aa8c4d` | 3287 |
| `tests/test_symbolic_math_executor.py` | `100644` | blob | `628b265494431a25134a0db63fd657046714c46d` | 1559 |
| `tests/test_task_planner.py` | `100644` | blob | `0a4b299d9dfa61bbd13aa635b7385c9a1f866eb1` | 7943 |
| `tests/test_teaching_sequence_contract.py` | `100644` | blob | `8b94e43af058427c90eee6b918d8861516a0585c` | 2293 |
| `tests/test_trusted_sources.py` | `100644` | blob | `b83d547af1a23aec36880ffc0e57cc1f8e86cc28` | 4553 |
| `tests/test_universal_knowledge_ingestion.py` | `100644` | blob | `7d79c870794a3003d6291adb5f28a93cb9ecf7ba` | 3707 |
| `tests/test_vercel_api.py` | `100644` | blob | `b998a84850a28334ef4d3602b19860d061382d97` | 903 |
| `tests/test_vercel_entrypoint.py` | `100644` | blob | `856b61db435d39b2ed41c09d6b00807cd3848b64` | 861 |
| `tests/test_voice_alignment.py` | `100644` | blob | `ef1b29c1327df21e6247b3e1af8fb2cf7256b2f9` | 4222 |
| `tests/test_voice_engine_reliability.py` | `100644` | blob | `109cc5657dc885d3dc533ff8894a2f51a4266c07` | 7652 |
| `tests/test_voice_failure_diagnostics.py` | `100644` | blob | `b73aa11f0d1caef2f1ac9dcc674ae809287b9431` | 1250 |
| `tests/test_voice_job_api.py` | `100644` | blob | `1a3119702aa8b335cb47e8802182f4c31783beb4` | 9011 |
| `tests/test_writing_voice_integration.py` | `100644` | blob | `875677ea51bf4b8346dc8c6af8fe2c82b8c7d474` | 6923 |
| `tsconfig.json` | `100644` | blob | `aba83d3fcbc9ab3391df99682bee52269bc57c99` | 455 |
| `vercel.json` | `100644` | blob | `e404ce49ea6716301c8e60d210ee8ac75aaf16c2` | 271 |

## 11. Source acquisition and safety

- All source reads were pinned to commit `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`.
- The root tree SHA was independently confirmed through commit metadata.
- No Python source module was imported or executed.
- No application function, test suite, benchmark, provider, database or deployment was run.
- No source file, test, fixture, dependency, workflow, database, migration, merge or deployment was changed.
- The import line screen is not a parser implementation and is not evidence of runtime import success.

## 12. New findings

- **TREE001:** complete recursive Git tree was recovered for the pinned commit; previous full-tree-unavailable status is superseded.
- **TREE002:** full tree contains 208 blob files, 134 Python and 74 non-Python.
- **TEST023:** 64 test-prefixed Python files exist; historical CI mapping has 63 named modules and requires one-path reconciliation.
- **IMP024 / UE015:** graph_topic.py line 7 targets absent src.engines.equation_lesson.
- **IMP025:** manual line screening is complete across 134 Python blobs, but AST import extraction remains 0/134.
- **MOD030:** package marker/namespace-package classification can now be grounded against the full tree.
- **MOD031:** benchmark path has distinct package-qualified and bare module identities; alias risk remains possible, not runtime-observed.

## 13. Next batch

**Batch 346 — PR0 Full-Tree Test Manifest Reconciliation and Python/Frontend Discovery Boundary.**

- Compare all 64 Python test-prefixed paths against the historical 63-module CI manifest and exact workflow discovery commands.
- Inspect the two frontend test files and classify Python versus JavaScript test discovery boundaries.
- Reconcile benchmark scripts/support modules, explicit module invocations, and same-path/different-name risks.
- Determine whether one of the 64 Python test files is not in historical CI, and why.
- Update source-role and import graph projections without treating test/tooling imports as production dependencies.
- Documentation-only; no test execution, parser, fixtures, workflow, source, dependencies, database, merge or deployment changes.
