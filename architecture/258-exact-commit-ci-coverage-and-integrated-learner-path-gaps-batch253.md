# Exact-Commit CI Coverage Map and Integrated Learner-Path Test Gap Matrix — Batch 253

**Document ID:** MINDLOOM-ARCH-258  
**Research batch:** 253  
**Status:** IN_RESEARCH / DRAFT — historical log/source coverage analysis; no new tests executed  
**Source commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Workflow:** MindLoom core tests, run #2613 / 51945077672

---

## 1. Executive result

The unit-test job reports 655 tests run in 4.314 seconds and OK. Parsing the verbose log yields 654 named per-test result lines across 63 test modules. The one-result discrepancy between the unittest summary and parseable named lines is unresolved; no test failure was observed. Future CI evidence parsing must preserve the framework summary and report the raw-line reconciliation as unknown until resolved.

The 63 test modules group into 8 broad architecture areas:

| Area | Named test results | Modules | What it establishes |
|---|---:|---:|---|
| Engine/capability/runtime architecture | 401 | 21 | direct tools, declarations, router/planner/validator components, regression and metamorphic checks |
| Lesson generation/response contracts | 50 | 12 | prompt/model policies, lesson normalization, response schema, sequence/voice integration |
| Knowledge/evidence/retrieval | 55 | 8 | RAG ingestion/retrieval, trusted source checks, claim auditor, PDF ingestion |
| API/auth/access/rate limits | 62 | 7 | guest/auth boundaries, assessment limits, rate limiting, Vercel API and configuration |
| Voice/audio/browser | 37 | 6 | voice provider, timing/alignment, browser animation, voice jobs and reliability |
| Learning/pedagogy/topic benchmarks | 38 | 6 | topic quality, teaching guidance, lesson benchmark mechanics, learning analytics |
| Library readiness | 8 | 2 | optional library manifests and deployment/readiness constraints |
| Chemistry optional adapters | 3 | 1 | RDKit/Cantera/ChemPy success-or-unavailable contract |
| **Total named results** | **654** | **63** | CI summary reports 655 test units |

The 655 summary is the authoritative unittest result. The 654 named-line count is a parser observation. Do not silently adjust either number.

## 2. Engine/capability architecture coverage — 401 named results

| Test module | Results | Primary coverage |
|---|---:|---|
| test_capability_catalog | 8 | catalogue projection, declarations-only metadata, global shared tools |
| test_cross_discipline_capabilities | 36 | shared 31-handler functions, formulas, input bounds and disclaimers |
| test_demand_driven_subject_engine | 12 | duplicate declarations, lazy loader behavior, disable/unknown capability handling |
| test_engine_dependency_audit | 6 | 25-engine dependency inventory and test binding classification |
| test_engine_edge_cases | 7 | scientific/input boundary cases |
| test_engine_execution | 1 | graph capability execution |
| test_engine_input_contracts | 5 | strict text input and expression rejection |
| test_engine_metamorphic_properties | 8 | scale/permutation/translation invariants |
| test_engine_registry | 13 | global shared registry registration and output shape |
| test_engine_regression_200 | 200 | generated deterministic formula regression cases |
| test_execution_plan_binding | 8 | plan hash, question, candidate parity and tamper rejection |
| test_global_core_manifest | 3 | lazy manifest, alias normalization and unknown subject behavior |
| test_output_validator | 18 | structural/secondary checks and orchestrator-validator integration |
| test_python_static_analysis | 6 | AST analysis without executing learner source |
| test_question_router | 10 | grounding and rejection of invented values |
| test_safe_math_executor | 6 | safe arithmetic behavior |
| test_statistics_probability | 7 | distribution/hypothesis-test boundaries |
| test_subject_engine_batch | 21 | 25-engine registration/routing/retrieval and newer direct tools |
| test_subject_engine_capability_matrix | 4 | 55 direct capability tuples plus repeated shared-engine subset |
| test_task_planner | 16 | declared candidate planning and no fabricated candidates |
| test_symbolic_math_executor | 6 | symbolic expression restrictions and solver contract |
| **Total** | **401** | |

### 2.1 The 200 generated regression cases

File: tests/test_engine_regression_200.py, SHA 274753439b426dd227dc758f7b29ca58cb1c562c.

The test module creates 200 unittest methods dynamically at import time from eight deterministic tool groups:
- 25 cash conversion cycle cases;
- 25 palette contrast cases;
- 25 inventory turnover cases;
- 25 thermal expansion cases;
- 25 propositional argument validity cases;
- 25 voter turnout cases;
- 25 z-score cases;
- 25 Gini coefficient cases.

The fixtures are generated in memory and are explicitly not curriculum, source knowledge or learner records. This is a real deterministic regression suite, not a dummy placeholder. It is not a learner/topic benchmark.

The test code calculates expected values independently from the handler call path, but several expected formulas are the same mathematical definitions used by the handler. These are useful formula-regression checks, not external independent-oracle receipts. No authoritative reference package/version or separate qualified reviewer is attached.

### 2.2 Metamorphic properties

Eight metamorphic tests cover:
- cash conversion cycle scale invariance;
- palette contrast symmetry;
- inventory turnover scale invariance;
- thermal expansion linear scaling;
- argument validity invariance to premise order/duplication;
- turnout scale invariance;
- z-score translation/positive-scale invariance;
- Gini permutation/positive-scale invariance.

These improve robustness beyond one fixed example but do not prove every boundary or model assumption.

### 2.3 55-case capability matrix

The 55-case direct matrix test was executed and passed in the exact-commit CI run. It calls GlobalCore.route directly and checks execution success/result.ok. It does not call the full HTTP learner path.

Three subject/capability pairs are absent from this specific matrix:
- chemistry:molecule_analysis;
- chemistry:chemical_equilibrium;
- statistics:one_sample_t_test.

Separate tests exist for all three:
- the two Chemistry optional adapters have dependency-aware tests;
- Statistics one_sample_t_test has a dedicated SciPy test and passed.

Therefore the accurate classification is:
- 55 matrix pairs executed by the matrix method;
- one_sample_t_test separately tested successfully;
- molecule_analysis and chemical_equilibrium separately tested for success-or-unavailable behavior, but successful RDKit/Cantera execution is not established by this CI environment.

## 3. Lesson generation and response coverage — 50 named results

Modules:
- test_ai_engine_model_policy (4);
- test_ai_engine_writing_quality (2);
- test_ai_model_compat (3);
- test_engine_lesson_context (7);
- test_general_response (1);
- test_lesson_generation_diagnostics (2);
- test_lesson_generation_failure (2);
- test_lesson_graph_normalization_safety (4);
- test_lesson_voice_failure_isolation (1);
- test_response_contract (10);
- test_teaching_sequence_contract (5);
- test_writing_voice_integration (9).

Important findings:
- test_engine_lesson_context verifies only successful/display-allowed outputs are formatted and failed/blocked outputs produce an empty engine context.
- It also verifies needs_review warning preservation and that the prompt treats computation as non-citation context.
- The API wiring test verifies validated context is passed into live lesson generation.
- These tests do not establish that the API refuses or explicitly labels a deterministic calculation when the engine fails. An empty context plus continued LLM generation remains possible.
- Prompt tests confirm current “computation as non-citation context” behavior; they do not establish that source-grounded RAG evidence is passed through a separate source-evidence channel.
- Teaching sequence tests validate write/pronounce/explain structure, but do not verify every pronunciation/explanation claim against source evidence.

## 4. Knowledge, evidence and retrieval coverage — 55 named results

Modules:
- test_claim_evidence_auditor (5);
- test_diagnostic_reasoning (6);
- test_geography_engine (6);
- test_knowledge_retriever (5);
- test_pdf_knowledge_ingestion (5);
- test_rag_knowledge_base (13);
- test_trusted_sources (7);
- test_universal_knowledge_ingestion (8).

What these establish:
- claim auditor extracts prose/list claims and treats overlap as a candidate, not verified truth;
- diagnostic reasoning blocks contradictory evidence and asks for probes when knowledge is incomplete;
- retrieval and ingestion enforce several subject/source/path/review constraints;
- trusted source checks cover allowlist, hash and claim-overlap conditions;
- PDF ingestion has size/page/dependency boundaries.

What they do not establish:
- every final lesson claim is bound to an evidence record;
- every RAG passage citation is rendered in the learner UI;
- every source is authoritative or factually true;
- human review is an independent scientific oracle;
- claim-evidence auditor is necessarily invoked in the production /api/lesson path;
- sequence pronunciation and explanation are all source-verified.

## 5. API, access and security coverage — 62 named results

Modules:
- test_assessment_access (3);
- test_assessment_generation_limits (14);
- test_rate_limiting (29);
- test_student_access_boundaries (7);
- test_supabase_api_key_headers (4);
- test_vercel_api (3);
- test_vercel_entrypoint (2).

This is meaningful coverage for guest/auth access, quotas, rate limiting, secret-header handling, API input validation and Vercel entrypoint registration.

It does not prove:
- raw HTTP body byte cap before JSON/Pydantic parsing;
- duplicate JSON key rejection at the ingress parser;
- route payload cannot be forged by an alternate internal caller;
- every production route invokes the same GlobalCore path;
- live Supabase migration was applied.

## 6. Voice, audio and browser coverage — 37 named results

Modules:
- test_browser_animation_contracts (3);
- test_gemini_voice_provider (5);
- test_voice_alignment (5);
- test_voice_engine_reliability (10);
- test_voice_failure_diagnostics (6);
- test_voice_job_api (8).

Combined with the 9 writing_voice_integration tests in Section 3, the CI run provides meaningful voice/board integration coverage. The web-build job additionally passed the voice test, Chromium playback/E2E and Next.js build.

This does not prove the subject-engine release/citation metadata is rendered in the frontend; the inspected app/page.tsx does not consume engine_execution/release_status.

## 7. Learning, pedagogy and topic coverage — 38 named results

Modules:
- test_benchmark_checkpoint (7);
- test_learning_analytics (15);
- test_learning_benchmark (7);
- test_subject_teaching_guides (3);
- test_subject_topic_benchmark (4);
- test_subject_topic_quality (2).

Important distinctions:
- subject_topic_quality checks that at least six distinct topic fixtures exist per registered engine and that fixtures do not create persisted curriculum side effects. It is a test fixture/quality check, not proof that topics are hardcoded in engines.
- subject_topic_benchmark tests board/write-unit/explanation structure.
- learning_benchmark includes a human rubric with ten unscored dimensions; the test does not prove human evaluation occurred.
- learning_analytics tests calibration metrics and bounded record handling; they do not prove validated learner mastery estimates from live outcomes.
- The separate topic-benchmark GitHub Actions job was skipped. Unit-level benchmark-contract tests passed, but no full topic benchmark job ran.

## 8. Library readiness and optional dependencies — 8 named results

Modules:
- test_library_readiness (5);
- test_optional_library_manifests (3).

These tests verify package inventory, dependency grouping and Render base requirements not pulling every optional science group. They do not prove all optional packages import successfully on Render or all heavy tools have resource budgets.

## 9. Chemistry optional adapter evidence — 3 named results

File: tests/test_chemistry_optional_adapters.py.

The tests intentionally pass either when the adapter executes or when the dependency is absent and the engine reports that state clearly.

Observed CI dependency install did not include RDKit, Cantera or ChemPy. Therefore:
- RDKit molecule analysis success path: unknown;
- Cantera equilibrium success path: unknown;
- ChemPy reaction balance success path: unknown;
- explicit dependency-unavailable behavior: tested;
- SymPy fallback for reaction balancing: available and tested.

Do not treat these tests as evidence that the optional heavy libraries are production-ready.

## 10. Integrated learner path coverage matrix

| Layer | Tests present | Exact-commit evidence | Remaining gap |
|---|---|---|---|
| API request schema | vercel_api, entrypoint, student_access | passed | no raw byte/duplicate-key parser evidence |
| QuestionRouter | 10 tests | passed | no complete downstream learner request |
| TaskPlanner | 16 tests | passed | manual route input in tests; no signed route receipt |
| ExecutionPlanBinding | 8 tests | passed | no typed input schema |
| GlobalCore | manifest and direct engine tests | passed | no route policy generation from canonical registry |
| EngineOutputValidator | 18 tests | passed | 19-ID allowlist parity gaps; secondary checks not external oracle |
| Orchestrator + validator | selected integration tests | passed | not one full API→router→planner→orchestrator→validator chain |
| Engine context formatter | 7 tests | passed | failed engine becomes empty context; no mandatory failure state |
| AIEngine lesson generation | generation/prompt tests | passed | no claim-level computation/evidence binding |
| Frontend board/voice | web-build E2E and unit tests | passed | no machine-readable needs_review/citation rendering |
| Persistence | migration validation job | passed for one disposable migration | no evidence of storing claim/evidence/computation receipts |
| Learner outcome | analytics/benchmark unit tests | passed | no full topic benchmark or human outcome evaluation |

### Required integrated tests (specification only)

1. POST /api/lesson with a grounded deterministic calculation, selected subject general; assert route→plan→execution→validator→lesson context binding.
2. Same question with explicit matching subject; assert same-subject deterministic capability is preserved if D-08 approves that behavior.
3. Explicit mismatched subject; assert no cross-subject capability execution.
4. Ohm's law with exactly two values; assert router and handler schema are compatible after D-09 approval.
5. Handler failure; assert the lesson receives an explicit failure state or generation fails closed, not a silent empty context.
6. Validator blocked output; assert no unverified numeric result is stated as computed.
7. needs_review output; assert API and frontend both preserve a visible status.
8. domain_query source passage; assert source evidence is passed as evidence with stable citation, not computation-only context.
9. Source passage containing adversarial instructions; assert it remains untrusted data.
10. Local note reference; assert all say/draw/sequence fields are covered by evidence checks.
11. Persisted lesson; assert evidence and computation receipt references remain available on replay.
12. API route with malicious client-supplied route/plan fields; assert they are rejected/ignored and never reach orchestrator.

These are required test cases for a future approved PR, not tests created or executed here.

## 11. Regression/oracle interpretation

- The 200 generated cases are valuable deterministic regression checks across eight tools.
- The 8 metamorphic tests add invariance coverage.
- The 55-case direct matrix covers direct execution of many declarations.
- The 36 shared-discipline tests cover many handler boundaries.
- The 18 validator tests cover selected recomputation and release policies.

None of those alone is an independent external oracle. An oracle receipt must name the independent algorithm/package/reference, pinned version, fixture digest, tolerances, and exact source commit. The current CI run has no such receipt.

## 12. CI evidence reconciliation

- Unit job summary: 655 tests, 4.314 seconds, OK.
- Parsed named result lines: 654 across 63 modules.
- No named test failures/errors in parsed lines.
- One result count discrepancy remains unresolved and should be reported as an evidence-parser warning until the raw log structure is reconciled.
- topic-benchmark job: skipped.
- Workflow artifacts: none attached.
- CI log is historical evidence for commit 58b2f5a... only.

## 13. Next batch

**Batch 254 — Capability-by-Capability Test Adequacy, Oracle Independence and Missing Boundary Matrix.**

- Map each of the 58 declarations to direct tests, optional adapter tests, shared regression tests, metamorphic tests, validator checks and oracle status.
- Inspect the 200 generated cases' formula independence and the 36 shared handler test coverage.
- Identify which capabilities have no meaningful success-path test, only dependency-unavailable handling, or only structural checks.
- Define per-capability minimum boundary/property/oracle requirements without creating tests.
- Documentation-only; no code/test changes until owner approval.

## 14. Evidence references

- Workflow run: 51945077672; source commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.
- Unit job: 160604096997.
- Test log summary: Ran 655 tests in 4.314s, OK.
- Regression test file: tests/test_engine_regression_200.py, SHA 274753439b426dd227dc758f7b29ca58cb1c562c.
- Metamorphic test file: tests/test_engine_metamorphic_properties.py, SHA 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa.
- Capability matrix: tests/test_subject_engine_capability_matrix.py, SHA cb4f2c9dfeade61b1159cb5dc80d9a144aadb279.
- Lesson context tests: tests/test_engine_lesson_context.py, SHA 0435c309c9e894ab6a4b69d667394570959a4059.
- Output validator tests: tests/test_output_validator.py, SHA 449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44.
- Subject batch tests: tests/test_subject_engine_batch.py, SHA 14be86edcba901e4d551e66210152cdebda64efa.
- Dependency audit tests: tests/test_engine_dependency_audit.py, SHA f9087852455aef59a09aaf5a5cc70d77eeddcc6e.

No new tests or workflows were run. No source, test, dependency, CI workflow, database, migration, merge or deployment changes were made.
