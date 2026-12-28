# PR0 Historical CI Result-Count Reconciliation and Test Collection Semantics — Batch 347

**Document ID:** MINDLOOM-ARCH-352  
**Research batch:** 347  
**Status:** IN_RESEARCH / DRAFT — 655/655 historical result reconciliation achieved; one module-level test collection gap remains  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Historical workflow run:** 51945077672  
**Parent:** Documents 349–351

---

## 1. Executive result

The apparent historical CI discrepancy is resolved.

The run reports `Ran 655 tests`. The captured job log contains 655 module-qualified test-start/result prefixes, but only 654 lines where the test name and `ok` status occur on the same physical log line.

The missing same-line status belongs to:

`test_audio_and_word_metadata_are_cached_together (test_voice_alignment.VoiceAlignmentTests.test_audio_and_word_metadata_are_cached_together)`

The exact log sequence is:
1. unittest writes the test description followed by ` ... `;
2. an ONNX Runtime device-discovery warning is interleaved into the captured output;
3. the next physical log line contains `ok`.

Thus the test was counted and passed; the apparent 655-versus-654 discrepancy was a log-line interleaving artifact, not a missing test case.

Independent source inventory also reconciles the expected count:
- 455 statically declared `TestCase.test_*` methods across the 63 result modules;
- 8 regression templates × 25 generated methods = 200 dynamically registered methods;
- total: **655 test cases**.
- The separate five module-level functions in `test_ai_engine_generation_retry.py` are not collected by the unittest command.

## 2. Raw log evidence

Historical run:
- run ID: 51945077672;
- commit: `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`;
- job: `unit-tests`, job ID 160604096997;
- command: `python -m unittest discover -s tests -v`;
- summary: `Ran 655 tests in 4.314s`;
- final status: `OK`.

Raw captured lines around the interleaving:

```text
test_api_exposes_separate_lesson_voice_route (...) ... ok
test_audio_and_word_metadata_are_cached_together (...) ... [W:onnxruntime:Default, device_discovery.cc:95 GetPciBusId] Skipping pci_bus_id ...
ok
test_bengali_boundaries_map_to_exact_source_spans (...) ... ok
```

The first line for the affected test is present and identifies its module/method. The separate `ok` immediately follows the warning. The log parser that required `... ok` on the same physical line undercounted one successful test.

Reconciliation:
| Evidence | Count |
|---|---:|
| `Ran 655 tests` summary | 655 |
| Module-qualified test-start/result prefixes | 655 |
| Same-line `... ok` lines | 654 |
| Interleaved completion marker on following line | 1 |
| Confirmed test outcomes | 655 successful |

No failed, error or skipped result was present in the unit job output.

## 3. Why output interleaving occurs

The pinned workflow uses Python 3.12 and the standard `unittest` command without a custom runner.

CPython 3.12's `TextTestResult` emits a verbose test in separate writes:
- `startTest()` writes the test description and ` ... `, then flushes;
- when the test finishes, `addSuccess()` writes the `ok` status;
- those are separate writes, so another native-library diagnostic can appear between them in the combined job output.

The corresponding CPython 3.12 source locations:
- `Lib/unittest/runner.py`: `TextTestResult.startTest`, `_write_status`, `addSuccess`;
- `Lib/unittest/result.py`: `TestResult.startTest` increments `testsRun`.

Official references:
- [Python 3.12 unittest documentation — TestLoader, TestResult and TextTestRunner](https://docs.python.org/3.12/library/unittest.html)
- [CPython 3.12 Lib/unittest/runner.py](https://github.com/python/cpython/blob/3.12/Lib/unittest/runner.py)
- [CPython 3.12 Lib/unittest/result.py](https://github.com/python/cpython/blob/3.12/Lib/unittest/result.py)

This source behavior is consistent with the exact adjacent log lines. It is not necessary to infer a missing test, hidden subtest or custom runner.

## 4. Source-level test count proof

A source-only scan of the 64 Python test-prefixed files found:
- 455 methods declared at class-method indentation with names beginning `test_`;
- no additional nested test methods at deeper indentation;
- five module-level `test_*` functions in `test_ai_engine_generation_retry.py`, excluded from unittest collection;
- eight `range(25)` loops in `test_engine_regression_200.py`, each with exactly one `_register` call.

The regression helper uses `setattr` to add each generated method to `EngineRegression200Tests`. The eight loop prefixes are distinct:
- cash_conversion;
- palette_contrast;
- inventory_turnover;
- thermal_expansion;
- argument_validity;
- voter_turnout;
- z_score;
- gini_coefficient.

Each loop has a literal bound of 25, so the source represents exactly 200 dynamically registered unittest methods. No loop was executed during this audit.

### 4.1 Per-module static test method count

| Module | Static TestCase methods | Dynamic methods | Module-level free test functions |
|---|---:|---:|---:|
| `test_ai_engine_generation_retry` | 0 | 0 | 5 |
| `test_ai_engine_model_policy` | 4 | 0 | 0 |
| `test_ai_engine_writing_quality` | 2 | 0 | 0 |
| `test_ai_model_compat` | 3 | 0 | 0 |
| `test_assessment_access` | 3 | 0 | 0 |
| `test_assessment_generation_limits` | 14 | 0 | 0 |
| `test_benchmark_checkpoint` | 7 | 0 | 0 |
| `test_browser_animation_contracts` | 3 | 0 | 0 |
| `test_capability_catalog` | 8 | 0 | 0 |
| `test_chemistry_optional_adapters` | 3 | 0 | 0 |
| `test_claim_evidence_auditor` | 5 | 0 | 0 |
| `test_cross_discipline_capabilities` | 36 | 0 | 0 |
| `test_demand_driven_subject_engine` | 12 | 0 | 0 |
| `test_diagnostic_reasoning` | 6 | 0 | 0 |
| `test_engine_dependency_audit` | 6 | 0 | 0 |
| `test_engine_edge_cases` | 7 | 0 | 0 |
| `test_engine_execution` | 1 | 0 | 0 |
| `test_engine_input_contracts` | 5 | 0 | 0 |
| `test_engine_lesson_context` | 7 | 0 | 0 |
| `test_engine_metamorphic_properties` | 8 | 0 | 0 |
| `test_engine_registry` | 13 | 0 | 0 |
| `test_engine_regression_200` | 0 | 200 | 0 |
| `test_execution_plan_binding` | 8 | 0 | 0 |
| `test_gemini_voice_provider` | 5 | 0 | 0 |
| `test_general_response` | 1 | 0 | 0 |
| `test_geography_engine` | 6 | 0 | 0 |
| `test_global_core_manifest` | 3 | 0 | 0 |
| `test_knowledge_retriever` | 5 | 0 | 0 |
| `test_learning_analytics` | 15 | 0 | 0 |
| `test_learning_benchmark` | 7 | 0 | 0 |
| `test_lesson_generation_diagnostics` | 2 | 0 | 0 |
| `test_lesson_generation_failure` | 2 | 0 | 0 |
| `test_lesson_graph_normalization_safety` | 4 | 0 | 0 |
| `test_lesson_voice_failure_isolation` | 1 | 0 | 0 |
| `test_library_readiness` | 5 | 0 | 0 |
| `test_optional_library_manifests` | 3 | 0 | 0 |
| `test_output_validator` | 18 | 0 | 0 |
| `test_pdf_knowledge_ingestion` | 5 | 0 | 0 |
| `test_python_static_analysis` | 6 | 0 | 0 |
| `test_question_router` | 10 | 0 | 0 |
| `test_rag_knowledge_base` | 13 | 0 | 0 |
| `test_rate_limiting` | 29 | 0 | 0 |
| `test_response_contract` | 10 | 0 | 0 |
| `test_safe_math_executor` | 6 | 0 | 0 |
| `test_statistics_probability` | 7 | 0 | 0 |
| `test_student_access_boundaries` | 7 | 0 | 0 |
| `test_subject_engine_batch` | 21 | 0 | 0 |
| `test_subject_engine_capability_matrix` | 4 | 0 | 0 |
| `test_subject_teaching_guides` | 3 | 0 | 0 |
| `test_subject_topic_benchmark` | 4 | 0 | 0 |
| `test_subject_topic_quality` | 2 | 0 | 0 |
| `test_supabase_api_key_headers` | 4 | 0 | 0 |
| `test_symbolic_math_executor` | 6 | 0 | 0 |
| `test_task_planner` | 16 | 0 | 0 |
| `test_teaching_sequence_contract` | 5 | 0 | 0 |
| `test_trusted_sources` | 7 | 0 | 0 |
| `test_universal_knowledge_ingestion` | 8 | 0 | 0 |
| `test_vercel_api` | 3 | 0 | 0 |
| `test_vercel_entrypoint` | 2 | 0 | 0 |
| `test_voice_alignment` | 6 | 0 | 0 |
| `test_voice_engine_reliability` | 10 | 0 | 0 |
| `test_voice_failure_diagnostics` | 6 | 0 | 0 |
| `test_voice_job_api` | 8 | 0 | 0 |
| `test_writing_voice_integration` | 9 | 0 | 0 |
| **Total** | **455** | **200** | **5** |

The five free functions are source-defined but not part of this workflow's unittest suite. The 455 + 200 total independently matches the 655 test count in the historical run.

## 5. TestLoader and subTest semantics

The Python 3.12 documentation establishes:
- `TestLoader.loadTestsFromModule` searches a module for classes derived from `unittest.TestCase` and creates instances for each test method;
- module-level functions are not automatically loaded by this method;
- `unittest.FunctionTestCase` can wrap a free function, but the repository does not use it for the five free functions;
- a module can customize loading through `load_tests`, but no `load_tests` hook was found in the 64 test-prefixed Python files;
- `TestResult.startTest` is called when a test case begins;
- `addSubTest` is called for a subtest, and the default implementation does nothing for a successful subtest.

The 64-file source scan found no custom:
- `load_tests`;
- `TestSuite` construction;
- `FunctionTestCase`;
- `addTest` / `addTests`;
- `TestLoader` / `TextTestRunner` / custom `TestResult`;
- `runTest` or overridden `run()`.

SubTest loops in the suite therefore do not explain the 655 count as separate successful test cases. They remain nested iterations within their parent test method.

## 6. Remaining collection gap

The only identified Python test file not represented by a historical result module remains:

`tests/test_ai_engine_generation_retry.py`

It has five module-level test functions, no `unittest.TestCase` subclass and no custom `load_tests` hook. The workflow uses unittest only, not pytest. These five functions were not run in the historical job.

This is a genuine collection gap and is independent of the now-resolved 655/654 log parsing artifact. No source change or test framework migration is authorized by this research.

## 7. Findings

- **TEST024 — CLOSED:** 655 summary versus 654 same-line status count was caused by one ONNX Runtime warning interleaved between unittest's separate test-start and success-status writes.
- **TEST025 — OPEN:** five module-level functions in `test_ai_engine_generation_retry.py` are not collected by the unittest workflow.
- **TEST031 — VERIFIED:** 455 statically declared TestCase methods plus 200 dynamic regression methods equals the 655 test cases reported.
- **TEST032 — VERIFIED:** eight `range(25)` registration loops each call `_register` once; generated methods are source-defined dynamically and must be counted as templates, not as 200 literal AST function definitions.
- **TEST033 — VERIFIED:** no custom `load_tests`, TestSuite, FunctionTestCase or custom unittest runner/result hook was found in the 64 test-prefixed files.
- **TEST034 — VERIFIED:** successful subTests are not separate default TestResult test cases; they do not explain the summary count.

## 8. Current status and authorization

- Historical unit run count is reconciled: 655/655 successful.
- The 654-line parser discrepancy is closed as a physical log-line interleaving artifact.
- Source-level expected count independently reconciles to 455 + 200 = 655.
- One five-function module-level test collection gap remains.
- No tests were executed in this batch; only pinned source, historical CI logs and CPython 3.12 implementation/documentation were inspected.
- No source, test, fixture, workflow, dependency, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 9. Next batch

**Batch 348 — PR0 Test Inventory Oracle, Collection-Receipt Schema and CI Manifest Completeness Contract.**

- Define a canonical expected-test inventory from static methods, approved dynamic templates and module-level function declarations.
- Define a runtime collection receipt that proves every intended test is collected exactly once.
- Separate source-defined, collected, executed, skipped, failed and uncollected test identities.
- Add count reconciliation invariants so a future CI parser cannot mistake interleaved output for missing results.
- Keep the five free functions explicitly UNCOLLECTED until owner approval decides whether to migrate them to unittest or add pytest.
- Documentation-only; no tests, fixtures, parser, workflow, dependency, source, merge or deployment changes.
