# PR0 Full-Tree Test Manifest Reconciliation and Python/Frontend Discovery Boundary — Batch 346

**Document ID:** MINDLOOM-ARCH-351  
**Research batch:** 346  
**Status:** IN_RESEARCH / DRAFT — full-tree test-path and historical CI evidence reconciled; no tests executed in this batch  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Historical workflow run:** 51945077672 (push event, main)  
**Parent:** Documents 340, 343–350

---

## 1. Executive result

The complete pinned Git tree contains **64 Python files matching `tests/test*.py`**. The historical GitHub Actions unit job has **63 distinct module identities** in its verbose result lines and **654 named outcome lines**.

Set comparison identifies exactly one Python test file that does not appear as a test-result module: `tests/test_ai_engine_generation_retry.py`.

That file contains **5 module-level `test_*` functions**, no `unittest.TestCase` subclass and no `load_tests` hook. The workflow invokes `python -m unittest discover -s tests -v`; it does not invoke pytest. Standard-library unittest discovery does not collect ordinary module-level test functions. Thus:
- 64 test-prefixed Python files exist;
- 63 module identities produced named unittest outcomes;
- the missing file's 5 free functions are not collected by this unittest command;
- this explains the file-count versus result-module-count difference.

It does **not** explain the separate one-test count discrepancy: the log summary says 655 tests, while only 654 verbose result lines are present. That discrepancy remains unresolved.

## 2. Pinned workflow and run evidence

Workflow file:
- `.github/workflows/mindloom-tests.yml`;
- blob SHA: `3e0199e343747893346564d20b847d38127bf20b`.

Historical run metadata:
- run ID: 51945077672;
- event: push;
- branch: main;
- run number: 2613;
- created: 2026-12-26T12:04:33Z;
- completed: 2026-12-26T12:06:10Z;
- overall conclusion: success.

Job results:

| Job | Job ID | Result | What it establishes |
|---|---:|---|---|
| unit-tests | 160604096997 | SUCCESS | Python unittest command completed successfully |
| migration-validation | 160604096710 | SUCCESS | One configured voice-ownership migration probe passed against disposable PostgreSQL |
| web-build | 160604096886 | SUCCESS | Node voice unit tests, Playwright E2E and Next.js build passed |
| topic-benchmark | 160604098398 | SKIPPED | Manual-only benchmark was not run in this push event |

No workflow artifact was retained for this run. The logs are the available historical evidence. This batch did not rerun any workflow or tests.

## 3. Python unittest reconciliation

The workflow's unit-test command is exactly:

`python -m unittest discover -s tests -v`

The historical log contains:
- summary: `Ran 655 tests in 4.314s`;
- final status: `OK`;
- verbose named outcome lines: 654;
- distinct module identities in those lines: 63;
- named outcomes with `ok`: 654;
- named `FAIL`, `ERROR` or `skipped` outcomes: 0.

The exact unresolved test-file set difference is:

| Tree path | Blob SHA | Historical verbose result module | Source-level collection reason |
|---|---|---|---|
| `tests/test_ai_engine_generation_retry.py` | `844dabf53f036e1fc0fc368dd98608148cea9769` | absent | 5 module-level test functions; no TestCase class; no pytest command |

### 3.1 Why the free functions are not collected

The source file defines:
- `test_lesson_generation_retries_once_when_schema_validation_fails`
- `test_bengali_lesson_prompt_requires_teacher_style_reasoning_not_symbol_reading`
- `test_lesson_normalizer_rejects_raw_equations_in_spoken_fields`
- `test_lesson_normalizer_accepts_verbalized_math_in_spoken_fields`
- `test_lesson_normalizer_rejects_latin_variables_inside_bengali_speech`

It does not define a `unittest.TestCase` class and does not define `load_tests`. The workflow does not call pytest. Therefore these functions are not part of the unittest suite, even though the filename matches the discovery pattern and the module can be imported.

This is a real collection gap, not proof that the tests fail. Their behavior remains unexecuted by the recorded workflow run.

### 3.2 The 655 versus 654 discrepancy

The raw job log confirms:
- exactly 654 lines ending in a verbose unittest outcome;
- exactly 63 distinct test modules;
- the summary reports 655.

No 655th named outcome line was found in the downloaded job log. The five free functions in `test_ai_engine_generation_retry.py` are not collected by unittest and cannot be used to explain the one-count difference. Do not attribute the missing count to subTests, fixtures, setup/teardown, dynamic registration or log truncation without further evidence.

Finding **TEST024**: historical unittest summary count exceeds the number of visible verbose outcomes by one; cause remains UNKNOWN.

## 4. Full Python test-path inventory

Every path below exists in the complete pinned tree. Blob SHAs are taken from the recursive tree.

| Test path | Blob SHA | Historical module outcome |
|---|---|---|
| `tests/test_ai_engine_generation_retry.py` | `844dabf53f036e1fc0fc368dd98608148cea9769` | not present |
| `tests/test_ai_engine_model_policy.py` | `57549d53e70bb1b4c1e7c9a66f001ed3c2dcfc26` | present |
| `tests/test_ai_engine_writing_quality.py` | `685389ed9651d11cc27e9bdb7da8233a05e66f84` | present |
| `tests/test_ai_model_compat.py` | `d28ccf29569d914f4d2f69ca3cd599b567b8bc47` | present |
| `tests/test_assessment_access.py` | `9fd71183b033cc3fde7fa11f1b45c47c2e98af91` | present |
| `tests/test_assessment_generation_limits.py` | `b93917f6f500b6ac7bb8df122c1c7ee75c473fbc` | present |
| `tests/test_benchmark_checkpoint.py` | `b6ac561c5a63e1684bf6b2acc056e6580eaf3cec` | present |
| `tests/test_browser_animation_contracts.py` | `48b282b85cc013ada358a46f5f15699a983dfe56` | present |
| `tests/test_capability_catalog.py` | `a07f3fa8d8b443fbe7f1dba06ac7f6bad2036086` | present |
| `tests/test_chemistry_optional_adapters.py` | `15ea9ae2bfd22a85d0596bc597076739f8a1408f` | present |
| `tests/test_claim_evidence_auditor.py` | `c86392ca454d02584184590bba0edbe3e9826059` | present |
| `tests/test_cross_discipline_capabilities.py` | `79a8b3ed68337082d5e5dd4d40ff1a335ccf3c98` | present |
| `tests/test_demand_driven_subject_engine.py` | `5679694852d8537943d21eb5cf5b99ab106ef92b` | present |
| `tests/test_diagnostic_reasoning.py` | `ac98fb2619f8ab07df634c00642d8ddf21aa6a24` | present |
| `tests/test_engine_dependency_audit.py` | `f9087852455aef59a09aaf5a5cc70d77eeddcc6e` | present |
| `tests/test_engine_edge_cases.py` | `7fabf9c2abe20ea3f7beef9aa09314d70f868488` | present |
| `tests/test_engine_execution.py` | `4de0eb64b6722852d2fc5e4eab2b4d1950209db5` | present |
| `tests/test_engine_input_contracts.py` | `59bf7500421d4434290d91cb80926208cf1ce2ac` | present |
| `tests/test_engine_lesson_context.py` | `0435c309c9e894ab6a4b69d667394570959a4059` | present |
| `tests/test_engine_metamorphic_properties.py` | `95dfd43934b27bc9063c3ad5cf85fdcba05f8caa` | present |
| `tests/test_engine_registry.py` | `db273ee684a81c5242cf63791b7d714dc388df89` | present |
| `tests/test_engine_regression_200.py` | `274753439b426dd227dc758f7b29ca58cb1c562c` | present |
| `tests/test_execution_plan_binding.py` | `819248f95906ab3df9ad45ef254e1936bda227ca` | present |
| `tests/test_gemini_voice_provider.py` | `02559bddaea93bcee5e1420e74c348631c5c6d52` | present |
| `tests/test_general_response.py` | `ab4fc0f281bd31f851ccbdc81ac515333a83680c` | present |
| `tests/test_geography_engine.py` | `6242bb7dfc145b5106b40a0462ce7687198e920a` | present |
| `tests/test_global_core_manifest.py` | `9f719915ef06301b02635a7e9602065b0d8ec101` | present |
| `tests/test_knowledge_retriever.py` | `cfd32edb239e48a8f79129974dd71c4b81c02828` | present |
| `tests/test_learning_analytics.py` | `684f64932e859dc176735219ca13af45502201c8` | present |
| `tests/test_learning_benchmark.py` | `748e95ba297d92f2d274797a2a5a6b681283fbfc` | present |
| `tests/test_lesson_generation_diagnostics.py` | `595d6766f6218d7610d28abd22145d49ead588df` | present |
| `tests/test_lesson_generation_failure.py` | `b7851665849af938073b9d77ee2e70fee9cdc3a4` | present |
| `tests/test_lesson_graph_normalization_safety.py` | `ec259c60cec9eca83d146ad358d742d26296c3f8` | present |
| `tests/test_lesson_voice_failure_isolation.py` | `09c812bb8c6454ffab970a2167b7731de830bb95` | present |
| `tests/test_library_readiness.py` | `d684e118c20ba93b3bf7128d1095a2135f4538ce` | present |
| `tests/test_optional_library_manifests.py` | `a39951306ec3c8612792a09c502339c59af38b0d` | present |
| `tests/test_output_validator.py` | `449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44` | present |
| `tests/test_pdf_knowledge_ingestion.py` | `cf798dbfdac5e8aba7f68927a2ff1a8da3ba587b` | present |
| `tests/test_python_static_analysis.py` | `b3828ad974d4b9c7f302bf3898a75406567f7b19` | present |
| `tests/test_question_router.py` | `758bf37f610225b7748d20e751b7f22721d224d1` | present |
| `tests/test_rag_knowledge_base.py` | `dbffb46a792ac76e81a32c167ff6fa9030693fda` | present |
| `tests/test_rate_limiting.py` | `c8726d5487d900728e94183a30f09c00f21b534c` | present |
| `tests/test_response_contract.py` | `27fa37ee362f8fb0c06af90c69704bb25a31ae2b` | present |
| `tests/test_safe_math_executor.py` | `3baf0f54929b79f3ddffa3dd85ffa59723dd4391` | present |
| `tests/test_statistics_probability.py` | `b58480de444770135a6bdb62a794528ab9d13af5` | present |
| `tests/test_student_access_boundaries.py` | `aee43e8af986283c507297df9f1c99e3d4c9d2e2` | present |
| `tests/test_subject_engine_batch.py` | `14be86edcba901e4d551e66210152cdebda64efa` | present |
| `tests/test_subject_engine_capability_matrix.py` | `cb4f2c9dfeade61b1159cb5dc80d9a144aadb279` | present |
| `tests/test_subject_teaching_guides.py` | `33297d579fcdde777b88158b3de48d4bde5ad890` | present |
| `tests/test_subject_topic_benchmark.py` | `06be7a113f292e949ed9ee06eea8062cb640bf1d` | present |
| `tests/test_subject_topic_quality.py` | `e84a5f7f0acdb9e56430859550440be8adbfb64e` | present |
| `tests/test_supabase_api_key_headers.py` | `869af4f794bb034fdd7dee53fd5581d567aa8c4d` | present |
| `tests/test_symbolic_math_executor.py` | `628b265494431a25134a0db63fd657046714c46d` | present |
| `tests/test_task_planner.py` | `0a4b299d9dfa61bbd13aa635b7385c9a1f866eb1` | present |
| `tests/test_teaching_sequence_contract.py` | `8b94e43af058427c90eee6b918d8861516a0585c` | present |
| `tests/test_trusted_sources.py` | `b83d547af1a23aec36880ffc0e57cc1f8e86cc28` | present |
| `tests/test_universal_knowledge_ingestion.py` | `7d79c870794a3003d6291adb5f28a93cb9ecf7ba` | present |
| `tests/test_vercel_api.py` | `b998a84850a28334ef4d3602b19860d061382d97` | present |
| `tests/test_vercel_entrypoint.py` | `856b61db435d39b2ed41c09d6b00807cd3848b64` | present |
| `tests/test_voice_alignment.py` | `ef1b29c1327df21e6247b3e1af8fb2cf7256b2f9` | present |
| `tests/test_voice_engine_reliability.py` | `109cc5657dc885d3dc533ff8894a2f51a4266c07` | present |
| `tests/test_voice_failure_diagnostics.py` | `b73aa11f0d1caef2f1ac9dcc674ae809287b9431` | present |
| `tests/test_voice_job_api.py` | `1a3119702aa8b335cb47e8802182f4c31783beb4` | present |
| `tests/test_writing_voice_integration.py` | `875677ea51bf4b8346dc8c6af8fe2c82b8c7d474` | present |

## 5. Frontend test-discovery boundary

The repository also has two JavaScript/TypeScript test files outside the Python test manifest:

| Path | Blob SHA | Discovery command |
|---|---|---|
| `app/tests/lesson-audio.test.mjs` | `a54ea72dfca9bc0803b8c87f7642b6caffd34eb5` | `npm run test:voice` → Node `--test` |
| `app/tests/e2e/lesson-playback.spec.ts` | `2d1bf54d8587320f20d7eae4827344d5a7574610` | `npm run test:e2e` → Playwright |

Workflow log evidence:
- Node voice tests: 10 tests, 10 passed, 0 failed.
- Playwright E2E: 2 passed using one worker.
- Next.js build step completed successfully.

The Playwright test stubs lesson and voice-job API endpoints and replaces browser Audio with a deterministic fake. It verifies UI timeline/board/caption synchronization under the test harness; it does not establish live provider synthesis quality, real network behavior or production audio latency.

The Node test file directly tests timeline construction, word-boundary mapping, cumulative board writes, caption reveal, legacy fallback, duplicate board-source suppression and partial-alignment behavior. The recorded Node job reports ten passing tests.

## 6. Separate engine-dependency audit workflow

The second workflow file:
- `.github/workflows/engine-dependency-audit.yml`;
- blob SHA: `66bc04ce510439552b019767b6e59fade8de734b`.

It uses Python 3.13 and contains:
- a dependency inventory audit;
- one explicit unittest invocation for `tests.test_engine_dependency_audit`;
- optional adapter smoke matrix for science-core, chemistry and language-NLP.

It does not add a pytest command. Its test path set is not the same as the main Python 3.12 unittest discovery job. Its run history must be considered separately; the main run above does not prove this second workflow ran.

The main workflow uses Python 3.12. The dependency-audit workflow uses Python 3.13. This is a cross-workflow compatibility matrix, not a single identical test environment.

## 7. What the historical run did not prove

- The 5 free functions in `test_ai_engine_generation_retry.py` were not collected by unittest.
- The 655 versus 654 verbose result discrepancy remains unexplained.
- The topic benchmark was skipped because the workflow event was `push`, while the job is guarded by `workflow_dispatch`.
- No live Groq benchmark across all 25 subject contexts was run in this workflow run.
- The Playwright test used fake audio and stubbed API responses.
- The migration-validation job tested the configured voice-ownership migration probe on a disposable baseline schema; it did not execute all Supabase migrations in sequence.
- A successful overall workflow does not prove all 25 engine capabilities are correct or production-ready.

## 8. Findings and required next steps

- **TEST023 (confirmed):** 64 Python test-prefixed files exist in the pinned tree.
- **TEST024 (confirmed discrepancy, cause unknown):** 655 unittest summary versus 654 visible verbose result lines.
- **TEST025 (confirmed collection gap):** 5 top-level functions in `test_ai_engine_generation_retry.py` are not collected by the unittest workflow.
- **TEST026 (confirmed):** the 63 historical result module names exactly match 63 of the 64 Python test-prefixed files; no CI result module is outside the pinned test path set.
- **TEST027 (confirmed):** Node voice test and Playwright E2E are separate frontend test suites.
- **TEST028 (confirmed):** topic benchmark was skipped in the push-triggered run.
- **TEST029 (confirmed limitation):** frontend E2E uses mocked API and fake Audio; not a live voice-provider integration test.
- **TEST030 (confirmed limitation):** migration-validation covers the configured voice-ownership migration probe, not the full migration directory.

Recommended evidence work, without modifying tests:
1. preserve this exact historical run log and the 654 named-result set;
2. locate the source or collection mechanism responsible for the extra summary count, if any, without assuming a cause;
3. separately decide whether the free functions should be converted into unittest cases or a pytest job should be intentionally added—this requires owner approval and is not performed here;
4. compare the two Python versions and optional-adapter workflows before claiming cross-version readiness.

## 9. Current status and authorization

- Full pinned Git tree is COMPLETE for commit `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`.
- Python test path set is COMPLETE at 64 files.
- Historical CI named-module set is COMPLETE at 63 module identities.
- One file-level collection gap is identified and explained by its test declaration style.
- The 655/654 summary discrepancy remains UNKNOWN.
- Frontend test paths and run outcomes are separately reconciled.
- No tests were executed in this batch; only historical logs and pinned source were read.
- No source, tests, fixtures, workflow, dependency, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 10. Next batch

**Batch 347 — PR0 Historical CI Result-Count Anomaly and Test Collection Semantics Deep Audit.**

- Trace the 655-versus-654 discrepancy to unittest runner/result accounting, including custom suites, dynamic test objects, subTest and logging behavior.
- Inspect every test module's top-level test definitions and unittest collection shape without executing the suite.
- Reconcile dynamic EX14 generated methods, subTest loops and module-level free functions against historical result lines.
- Preserve uncertainty if the raw log cannot resolve the discrepancy; do not fabricate the 1th test.
- Documentation-only; no test execution, test edits, parser, fixtures, workflow, dependencies, merge or deployment changes.
