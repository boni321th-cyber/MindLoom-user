# PR0 CI Test-Path Reconciliation, Historical Run Evidence and Static Manifest Completeness Decision — Batch 341

**Document ID:** MINDLOOM-ARCH-346  
**Research batch:** 341  
**Status:** HISTORICAL CI MODULE SET RECONCILED; COMPLETE TEST TREE STILL PARTIAL  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Historical workflow run:** 51945077672  
**Historical unit job:** 160604096997  
**Parent:** Documents 258, 321–323, 337–345

---

## 1. Executive result

The Batch 253 exact-commit CI report names 63 test modules across eight coverage areas. This batch verifies the 27 module paths that were not yet in the 36-module known set and fetches their source blobs at the exact pinned commit.

Result:
- 63/63 historical CI-named test modules now have exact source paths and blob SHAs.
- The 27 newly verified test modules are listed in this document.
- Nine additional production Python modules were discovered through their imports and fetched.
- The known source closure expands from 112 to **148 paths: 128 Python files and 20 non-Python files**.
- The historical CI summary remains 655 tests, while the verbose-log parser found 654 named result lines across 63 modules. The one-result discrepancy remains unresolved.
- This is a complete mapping of the 63 named historical CI modules, not proof that the repository has no additional test*.py files. The full Git tree remains unavailable.

## 2. Historical CI evidence

Document 258 records:
- workflow run 51945077672;
- unit job 160604096997;
- source commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- framework summary: 655 tests in 4.314 seconds, OK;
- parsed verbose output: 654 named per-test result lines across 63 modules;
- no named test failures/errors in the parsed lines;
- topic-benchmark workflow job skipped;
- no workflow artifacts attached to that evidence record.

Preserve both 655 and 654 as separate observations. Do not adjust either number to make them match. The raw verbose log is not currently attached, so the missing named result cannot be reconciled in this batch.

## 3. Twenty-seven newly verified historical test modules

All paths were fetched from the exact pinned commit.

| Path | Blob SHA | Lines | CI coverage area |
|---|---|---:|---|
| tests/test_claim_evidence_auditor.py | c86392ca454d02584184590bba0edbe3e9826059 | 64 | knowledge/evidence |
| tests/test_diagnostic_reasoning.py | ac98fb2619f8ab07df634c00642d8ddf21aa6a24 | 43 | knowledge/evidence |
| tests/test_geography_engine.py | 6242bb7dfc145b5106b40a0462ce7687198e920a | 65 | knowledge/evidence |
| tests/test_knowledge_retriever.py | cfd32edb239e48a8f79129974dd71c4b81c02828 | 58 | knowledge/evidence |
| tests/test_pdf_knowledge_ingestion.py | cf798dbfdac5e8aba7f68927a2ff1a8da3ba587b | 49 | knowledge/evidence |
| tests/test_trusted_sources.py | b83d547af1a23aec36880ffc0e57cc1f8e86cc28 | 98 | knowledge/evidence |
| tests/test_universal_knowledge_ingestion.py | 7d79c870794a3003d6291adb5f28a93cb9ecf7ba | 76 | knowledge/evidence |
| tests/test_assessment_access.py | 9fd71183b033cc3fde7fa11f1b45c47c2e98af91 | 41 | API/access |
| tests/test_assessment_generation_limits.py | b93917f6f500b6ac7bb8df122c1c7ee75c473fbc | 230 | API/access |
| tests/test_rate_limiting.py | c8726d5487d900728e94183a30f09c00f21b534c | 254 | API/access |
| tests/test_student_access_boundaries.py | aee43e8af986283c507297df9f1c99e3d4c9d2e2 | 80 | API/access |
| tests/test_supabase_api_key_headers.py | 869af4f794bb034fdd7dee53fd5581d567aa8c4d | 102 | API/access |
| tests/test_vercel_entrypoint.py | 856b61db435d39b2ed41c09d6b00807cd3848b64 | 29 | API/access |
| tests/test_browser_animation_contracts.py | 48b282b85cc013ada358a46f5f15699a983dfe56 | 27 | voice/browser |
| tests/test_gemini_voice_provider.py | 02559bddaea93bcee5e1420e74c348631c5c6d52 | 101 | voice/browser |
| tests/test_voice_alignment.py | ef1b29c1327df21e6247b3e1af8fb2cf7256b2f9 | 84 | voice/browser |
| tests/test_voice_engine_reliability.py | 109cc5657dc885d3dc533ff8894a2f51a4266c07 | 162 | voice/browser |
| tests/test_voice_failure_diagnostics.py | b73aa11f0d1caef2f1ac9dcc674ae809287b9431 | 31 | voice/browser |
| tests/test_voice_job_api.py | 1a3119702aa8b335cb47e8802182f4c31783beb4 | 148 | voice/browser |
| tests/test_benchmark_checkpoint.py | b6ac561c5a63e1684bf6b2acc056e6580eaf3cec | 77 | learning/benchmark |
| tests/test_learning_analytics.py | 684f64932e859dc176735219ca13af45502201c8 | 227 | learning/benchmark |
| tests/test_learning_benchmark.py | 748e95ba297d92f2d274797a2a5a6b681283fbfc | 73 | learning/benchmark |
| tests/test_subject_teaching_guides.py | 33297d579fcdde777b88158b3de48d4bde5ad890 | 49 | learning/benchmark |
| tests/test_subject_topic_benchmark.py | 06be7a113f292e949ed9ee06eea8062cb640bf1d | 53 | learning/benchmark |
| tests/test_subject_topic_quality.py | e84a5f7f0acdb9e56430859550440be8adbfb64e | 32 | learning/benchmark |
| tests/test_library_readiness.py | d684e118c20ba93b3bf7128d1095a2135f4538ce | 52 | library readiness |
| tests/test_optional_library_manifests.py | a39951306ec3c8612792a09c502339c59af38b0d | 48 | library readiness |

The chemistry optional adapter module is already in the earlier 36-module set. The 27 above plus those 36 reconcile all 63 module names listed in Document 258.

## 4. Nine additional production source targets

The new test imports reveal nine additional local production modules. They were fetched and SHA-bound:

| Path | Blob SHA | Lines |
|---|---|---:|
| src/engines/claim_evidence_auditor.py | 7096397f0cfdcccf2f414388e6a54c6896b24146 | 114 |
| src/engines/knowledge_retriever.py | 6af4524c51e16bdfe4c6b65aad0a64da8a9df12e | 85 |
| src/engines/pdf_knowledge_ingestion.py | aad722d49aa082ad58e001528f6e25bf65778735 | 75 |
| src/engines/evidence_verifier.py | 2ee081d6989453f33ae6fde5ae20791f916e2d44 | 59 |
| src/engines/trusted_source_retriever.py | d4eb6c9b9c1dc95486f43515e79f67b00ecec24d | 102 |
| src/engines/universal_knowledge_ingestion.py | 513e579853460be6a7b1bbe3d6d2859ebf061b52 | 184 |
| src/engines/handwriting_engine.py | 2d78656ad698ffebcd9502ce2a12af9f6660f4e7 | 137 |
| src/engines/lesson_player.py | f820d3a1a3a363a36ce4224b59649144520e9220 | 656 |
| src/engines/learning_analytics.py | 95f8247d382a6f0c3ca80fb88346f02c9dc41c95 | 379 |

The observed tests import these targets:
- claim auditor tests → claim_evidence_auditor;
- diagnostic tests → diagnostic_reasoning;
- geography tests → geography_engine (already known);
- knowledge retriever tests → knowledge_retriever;
- PDF ingestion tests → pdf_knowledge_ingestion;
- trusted source tests → evidence_verifier and trusted_source_retriever;
- universal ingestion tests → universal_knowledge_ingestion;
- browser animation tests → handwriting_engine and lesson_player;
- learning analytics tests → learning_analytics.

The nine source modules add no further observed local Python import targets in the line-based screen. They do contain optional/scope-local third-party imports.

## 5. New import and module-identity findings

### 5.1 Same benchmark source path, multiple module names

The source file tests/subject_topic_benchmark.py is imported as:
- tests.subject_topic_benchmark by tests/test_learning_benchmark.py;
- tests.subject_topic_benchmark by tests/test_subject_topic_quality.py;
- subject_topic_benchmark by tests/test_subject_topic_benchmark.py;
- __main__ when the workflow executes python tests/subject_topic_benchmark.py;
- tests.subject_topic_benchmark under the documented python -m tests.subject_topic_benchmark invocation.

Under the main unittest discovery command, the tests directory is the top-level directory and is placed on sys.path. The bare subject_topic_benchmark import can therefore resolve to tests/subject_topic_benchmark.py while package-qualified tests.subject_topic_benchmark also resolves to that same path.

This creates a likely same-process duplicate module identity during discovery: one source path may be loaded under both subject_topic_benchmark and tests.subject_topic_benchmark. The static parser must retain both identities and flag the alias; it must not merge them solely by path.

### 5.2 Benchmark helper identity

- tests/benchmark_checkpoint.py is imported as bare benchmark_checkpoint by tests/test_benchmark_checkpoint.py and the benchmark script.
- No tests.benchmark_checkpoint import was found in the 63 known test modules.
- A repository-root benchmark_checkpoint.py was not found at the exact pinned path.
- Preserve the helper's source path and module spelling separately.

### 5.3 Import calls in tests

Two actual dynamic-import Call nodes were found:
- tests/test_rate_limiting.py uses __import__("fastapi") to construct a FastAPI HTTPException for a patch side effect;
- tests/test_gemini_voice_provider.py uses __import__("pathlib") to access pathlib.Path.

These are literal-target dynamic import calls in test code, not malicious string payloads. They should be recorded as DYNAMIC_IMPORT_LITERAL_TARGET with test source role.

Other test files contain strings resembling __import__ calls as security payloads. Those remain Constant string data and must not be classified as calls.

### 5.4 Scope-local optional imports

- pdf_knowledge_ingestion.py imports pypdf inside the ingestion path.
- learning_analytics.py imports pandas and pyBKT inside a method, and river.drift inside a nested method path.
- test_voice_engine_reliability.py imports miniaudio inside a test method.
- trusted_sources test imports json locally inside a test method.

The parser must preserve scope and control-flow placement. It must not treat these as unconditional module-import requirements.

## 6. CI module count reconciliation

The 63 historical CI modules reconcile by category:

| CI area | Modules |
|---|---:|
| Engine/capability/runtime architecture | 21 |
| Lesson generation/response contracts | 12 |
| Knowledge/evidence/retrieval | 8 |
| API/access/rate limits | 7 |
| Voice/audio/browser | 6 |
| Learning/pedagogy/topic benchmarks | 6 |
| Library readiness | 2 |
| Chemistry optional adapters | 1 |
| **Total** | **63** |

All 63 named module paths are now fetched and SHA-bound at the pinned source commit.

However, the 63-module count is based on named result lines in the historical CI report. It does not prove that no additional test*.py module was imported but produced zero named test results, nor does it prove that the current repository tree has no later or nested test paths.

## 7. Historical CI count discrepancy remains unresolved

| Observation | Value | Status |
|---|---:|---|
| unittest framework summary | 655 tests | historical CI evidence |
| parsed named test result lines | 654 | parser observation |
| distinct module names in named lines | 63 | reconciled to exact paths |
| difference | 1 | unresolved |

Do not infer the missing result was a setup/teardown test, subTest, dynamically generated method, skipped test or parser omission without the raw log. The 200 generated regression methods and their source templates do not explain the one-result discrepancy by themselves.

The historical topic-benchmark job was skipped. The 655-test result does not prove a full topic benchmark ran.

## 8. Corrected known-path closure

Before Batch 341:
- 112 paths;
- 92 Python;
- 20 non-Python.

Batch 341 adds:
- 27 exact CI-named test modules;
- 9 production import targets.

Current known-path closure:
- **148 paths**;
- **128 Python files**;
- **20 non-Python files**;
- **63 historical CI-named test modules**.

The 63 module mapping is complete relative to the names in the historical CI report. The repository-wide test tree remains PARTIAL until the pinned recursive Git tree is obtained.

## 9. Test manifest status decision

The evidence now supports:
- HISTORICAL_CI_NAMED_MODULE_SET = COMPLETE (63/63 names mapped to exact paths and blob SHAs);
- KNOWN_TEST_SOURCE_SET = PARTIAL (additional test files may exist outside the historical named results);
- REPOSITORY_TEST_TREE = PARTIAL (recursive tree unavailable);
- RUNTIME_TEST_OUTCOME = HISTORICAL_ONLY (no new CI run or raw artifact acquired);
- HISTORICAL_RESULT_LINE_RECONCILIATION = PARTIAL (655 summary vs 654 named lines);
- EX18_IMPORT_INVENTORY = PARTIAL (full source tree and dynamic import targets remain incomplete).

This distinction prevents a complete historical CI module map from being misrepresented as a complete repository test manifest.

## 10. New findings

- TEST019 — historical 63-module CI list now has exact path/blob mapping.
- TEST020 — one named module was omitted from earlier regex inventory because chemistry adapter was referenced as a file rather than a module-list row.
- MOD019 — tests/subject_topic_benchmark.py has multiple import identities within the main discovery process.
- MOD020 — benchmark helper is imported under the bare name benchmark_checkpoint.
- IMP022 — literal __import__("fastapi") call in rate-limit test.
- IMP023 — literal __import__("pathlib") call in Gemini voice test.
- DEP006 — learning_analytics has lazy pandas, pyBKT and river imports not yet reconciled to the optional dependency manifests.
- TEST021 — all 63 historical CI module names are mapped, but test-tree completeness remains unproven.
- TEST022 — 655 summary versus 654 named results remains unresolved without raw CI log.

## 11. Current status and authorization

- All 63 historical CI-named test modules have exact source paths and blob SHAs.
- Nine additional production import targets were fetched.
- Same-path/multiple-module-name risk for subject_topic_benchmark.py is recorded.
- Two actual literal-target dynamic import calls in test code are distinguished from string payloads.
- Known-path closure is 148 paths / 128 Python / 20 non-Python.
- Full Git tree and repository-wide test manifest remain PARTIAL.
- Historical CI evidence is not a new CI run; no tests or benchmarks were executed.
- No parser, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 12. Next batch

**Batch 342 — PR0 Known Import Graph Expansion, Namespace/Package Alias Collision and Test Benchmark Module De-duplication Policy.**

- Reconcile the nine new production modules and their optional imports against the 148-path closure.
- Formalize the duplicate subject_topic_benchmark module identities and benchmark helper resolution contexts.
- Audit whether any other same-path/multiple-name aliases appear in the 63 test modules.
- Define how the parser reports likely duplicate module loads without executing unittest discovery.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
