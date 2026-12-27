# PR0 Evidence Bundle Verification, CI Run Identity and Artifact Retention Audit — Batch 252

**Document ID:** MINDLOOM-ARCH-257  
**Research batch:** 252  
**Status:** IN_RESEARCH / DRAFT — historical exact-commit CI evidence inspected; no new workflow run  
**Repository:** boni321th-cyber/MindLoom-user  
**Inspected source commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Workflow:** MindLoom core tests, run #2613, run ID 51945077672

---

## 1. Executive result

A GitHub Actions push run exists for the exact inspected commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.

Observed:
- workflow run status completed, conclusion success;
- unit-tests job succeeded and reports **655 tests in 4.314 seconds, OK**;
- the 55-case subject capability matrix test was executed and passed;
- 25-engine registration/routing/retrieval tests were executed and passed;
- router, planner, output validator and orchestrator component/integration tests were executed and passed;
- frontend voice tests, Chromium lesson playback/E2E and Next.js build succeeded;
- disposable PostgreSQL voice ownership migration validation succeeded;
- topic-benchmark job was skipped;
- workflow run artifacts list is empty.

This is meaningful historical CI evidence for that exact source commit. It does not prove:
- all 58 capabilities were independently oracle-verified;
- the full learner HTTP path QuestionRouter → TaskPlanner → ExecutionOrchestrator → EngineOutputValidator was tested in one end-to-end test;
- RDKit or Cantera handlers successfully executed;
- ChemPy adapter was used;
- resource/CPU/RSS/concurrency benchmarks passed;
- PR0 import guard or CCM generator exists;
- the source commit remains the current main branch head.

## 2. Workflow identity and evidence

### 2.1 Run identity

| Field | Observed value |
|---|---|
| Repository | boni321th-cyber/MindLoom-user |
| Default branch | main |
| Workflow name | MindLoom core tests |
| Workflow ID | 449945844 |
| Run number | 2613 |
| Run ID | 51945077672 |
| Event | push (queried for exact commit with event=push) |
| Head commit | 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 |
| Status | completed |
| Conclusion | success |
| Log window | 2026-12-26 12:04–12:06 UTC |
| Combined commit status | Vercel: success |
| Artifacts | none returned |

The run was retrieved by querying the workflow runs for the exact commit SHA and push event. The commit object was also fetched and returned the same SHA. The GitHub workflow wrapper did not expose a complete run_attempt/head_branch/timestamp object in its compact response; do not invent those values.

### 2.2 Job identity

| Job | Job ID | Result | Key evidence |
|---|---:|---|---|
| migration-validation | 160604096710 | success | disposable PostgreSQL; validates voice_job ownership migration |
| web-build | 160604096886 | success | voice mapping test, Chromium playback/E2E, Next.js build |
| unit-tests | 160604096997 | success | 655 standard-library unittest cases |
| topic-benchmark | 160604098398 | skipped | no benchmark evidence from this run |

Workflow artifacts endpoint returned an empty list. Raw job logs were retrievable through GitHub Actions log endpoints, but no artifact archive or report bundle was attached.

## 3. Unit test job evidence

### 3.1 Environment and commands

Observed:
- Python: CPython 3.12.16.
- Dependencies installed with:
  python -m pip install -r requirements.txt -r requirements-optional/science-core.txt pypdf httpx
- FastAPI entrypoint import and required-route smoke check passed.
- Test command:
  python -m unittest discover -s tests -v
- Result:
  Ran 655 tests in 4.314s
  OK

This is a broad standard-library unittest suite, not only the capability matrix.

### 3.2 Capability and subject-engine tests executed

The log explicitly includes:
- test_all_deterministic_subject_capabilities_execute — passed;
- test_all_eleven_previously_source_only_engines_execute_real_tools — passed;
- test_capability_execution_is_lazy_and_repeatable — passed;
- test_unknown_subject_capability_is_never_silently_executed — passed;
- test_all_twenty_five_engines_enforce_text_query_contract — passed;
- test_all_twenty_five_engines_execute_both_source_retrieval_capabilities — passed;
- test_all_twenty_five_engines_expose_shared_source_capabilities — passed;
- test_all_twenty_five_subject_engines_are_registered — passed;
- test_every_subject_routes_to_its_own_lazy_engine — passed;
- test_new_twelve_subject_engines_are_registered_and_source_gated — passed;
- test_statistics_engine_runs_scipy_one_sample_t_test — passed;
- test_new_electronics_engine_solves_ohms_law — passed;
- test_new_astronomy_engine_calculates_kepler_period — passed;
- tests for Bangla/English text profiles and MIDI pitch conversion — passed.

This improves the evidence over a static 55-case source count: the 55-case matrix was actually executed in this run.

### 3.3 Chemistry optional-adapter qualification

The optional-adapter test source explicitly accepts either:
- successful calculation when the optional package is installed; or
- a clear dependency-unavailable result when it is absent.

Tests:
- molecule_analysis: test_molecule_analysis_runs_rdkit_or_reports_unavailable;
- chemical_equilibrium: test_chemical_equilibrium_runs_cantera_or_reports_unavailable;
- reaction_balance: test_reaction_balance_uses_installed_chempy_adapter.

The pip-install log lists SymPy and SciPy but does not list RDKit, Cantera or ChemPy. Therefore the passing RDKit and Cantera tests are consistent with the explicit unavailable branch; they do not prove those heavy adapters executed successfully. Reaction balancing used the SymPy fallback when ChemPy was absent.

**Correct interpretation:** optional-dependency failure handling is tested; successful RDKit/Cantera/ChemPy execution is not established by this CI run.

### 3.4 One-sample t-test and missing matrix case clarification

The 55-case matrix omits three capability pairs:
- chemistry:molecule_analysis;
- chemistry:chemical_equilibrium;
- statistics:one_sample_t_test.

However, the full 655-test suite has separate tests for all three:
- the two Chemistry tests are optional-adapter tests described above;
- Statistics one_sample_t_test has a dedicated test and passed.

Therefore the three omissions are **missing from the 55-case matrix**, not necessarily absent from the entire test suite. This distinction must be preserved in the CCM.

## 4. Router/planner/orchestrator/validator test coverage

The same unit run includes component and partial integration tests:
- QuestionRouter tests for grounded numeric expressions, rejecting invented values, verbatim equations and graph expressions;
- TaskPlanner tests for declared capabilities, legacy route inference and no fake candidates;
- ExecutionPlanBinding tests for manifest hash, question binding, candidate parity and plan tampering;
- EngineOutputValidator tests for non-finite outputs, malformed symbolic results, secondary recomputation and blocked invalid outputs;
- OrchestratorValidationIntegrationTests for validation metadata, subject input verification and blocking invalid outputs.

Important boundary:
- these tests exercise components and selected orchestrator-validator integrations;
- the tests do not establish one complete end-to-end request from FastAPI LessonRequest through live QuestionRouter model output, subject override, TaskPlanner, ExecutionOrchestrator, validator, AIEngine lesson generation, frontend display and persistence;
- the route tests use FakeAI payloads; orchestrator tests often construct route dictionaries directly;
- no integrated test in the inspected test set proves the explicit-subject override, Ohm's-law router contradiction, failure propagation to lesson generation, or learner-visible needs_review rendering.

### 4.1 Validator "independent recomputation" terminology

Tests named kinematics/projectile/market/geographic/base-conversion independently recomputed confirm a secondary validator path. The test source explicitly asserts independent_truth_verification=false for arithmetic and symbolic checks; validator output also marks subject-engine calculations needs_review unless the supported secondary check permits ready_with_checks.

Do not promote this to a fully independent scientific oracle:
- the validator uses a second code path in the same repository/runtime;
- it shares formula/convention assumptions with the handler;
- no separate oracle package/reference-data version/independence receipt is attached in this run.

The CI run verifies those test assertions, not an external oracle benchmark.

## 5. Frontend job evidence

Job web-build succeeded. Logs show:
- npm install;
- npm run test:voice;
- npm run test:e2e;
- npm run build.

The voice test step reported zero skipped tests. Chromium full lesson playback and board-caption synchronization test step completed successfully. Next.js build completed successfully.

This supports frontend test/build health at the inspected commit. It does not prove the frontend displays execution validation status or source citations; the inspected app/page.tsx does not consume engine_execution/release_status.

## 6. Migration validation evidence

The migration-validation job ran a disposable PostgreSQL service and validated:
- migration file: supabase/migrations/20261223160045_mindloom_voice_job_ownership.sql;
- SQL execution;
- nullable legacy rows;
- foreign-key behavior;
- index and cascade behavior.

The job log reports: “Voice ownership migration: SQL, nullable legacy rows, FK, index and cascade OK”.

This is a disposable CI migration test. It is not evidence that the live Supabase database was migrated, nor that all 25 subject IDs are supported by the live schema.

## 7. Topic benchmark and artifact gaps

- topic-benchmark job was skipped; no topic benchmark pass is available from this run.
- no workflow artifacts were returned.
- no JUnit XML/coverage/oracle/resource report artifact was attached in the inspected artifact listing.
- raw logs are available but no immutable log bundle digest was returned by the connector.
- there is no PR0 CCM artifact, import-guard receipt, JCS digest or cross-process determinism receipt.

A green workflow conclusion is therefore useful CI evidence but does not replace the structured evidence bundle defined in Document 256.

## 8. Evidence classification

| Claim | Status | Evidence |
|---|---|---|
| Exact commit workflow run completed successfully | confirmed | run ID 51945077672 queried by commit SHA |
| 655 Python tests passed | confirmed | unit-tests job log |
| 55 capability matrix cases executed | confirmed | named test appears in log |
| 25 engine registration/retrieval tests ran | confirmed | named tests appear in log |
| one_sample_t_test test passed | confirmed | dedicated test log |
| RDKit execution passed | unknown/not established | test permits unavailable; package absent from install log |
| Cantera execution passed | unknown/not established | test permits unavailable; package absent from install log |
| ChemPy execution passed | unknown/not established | test permits SymPy fallback; ChemPy absent |
| SymPy reaction-balance fallback passed | confirmed | optional-adapter test passed with SymPy installed; exact branch inferred from dependency list/test logic |
| Router/planner/orchestrator/validator components tested | confirmed | component and partial integration tests |
| full learner request end-to-end passed | unknown/not established | no single integrated test found |
| independent external oracle passed | unknown | no oracle receipt |
| resource/CPU/RSS/concurrency benchmark passed | unknown | topic benchmark skipped; no resource artifact |
| frontend voice/E2E/build passed | confirmed | web-build job logs |
| disposable PostgreSQL migration validation passed | confirmed | migration-validation job logs |
| live database migrated | unknown/not established | disposable CI only |
| PR0 report/import guard passed | unknown/not run | no report/artifact or guard job |
| current main still equals this source commit | unknown | branch head SHA not re-established |

## 9. Artifact retention and CI evidence rules

For future PR0 evidence:
- retain workflow run ID, run attempt, workflow ID, job IDs and exact source commit;
- bind each test receipt to exact command, runtime version, exit code and test counts;
- preserve raw logs as downloadable CI artifacts with SHA-256, not only ephemeral log URLs;
- publish JUnit XML for test discovery and structured summary, but never infer correctness from test count alone;
- separate direct execution, integrated route, oracle, import guard, frontend and resource jobs;
- retain topic-benchmark result as skipped/unknown when not run;
- use explicit artifact retention period and owner; never upload secrets, provider environment values or learner data;
- when artifacts expire, mark evidence unavailable rather than claiming a current pass;
- require source commit equality for all CI evidence;
- reruns must record run_attempt; do not overwrite prior failed attempt history.

## 10. Corrections to prior inventory interpretation

1. The 55 direct matrix cases were not merely source-defined: they were executed and passed in this exact-commit CI run.
2. Three capability pairs remain absent from that matrix, but separate tests exist for all three.
3. The two Chemistry tests are dependency-optional and do not prove successful RDKit/Cantera execution when the packages are absent.
4. One-sample t-test has a dedicated test and passed, despite being absent from the 55-case matrix.
5. The full 655-test suite includes component and partial integration tests, so the accurate statement is “no complete FastAPI learner-request-to-lesson end-to-end test was established,” not “no integration tests exist.”
6. The output validator's secondary recomputation tests are not independent external oracle receipts.

These corrections supersede any broader interpretation of the matrix gaps in Documents 248, 252 and 254; the original source-count facts remain valid.

## 11. Next batch

**Batch 253 — Exact-Commit CI Coverage Map and Integrated Learner-Path Test Gap Matrix.**

- Map all 655 test names into architecture layers and capability groups from the exact-commit CI log.
- Identify which direct capabilities have actual success-path tests, dependency-unavailable-only tests, secondary validator checks, or no test evidence.
- Distinguish component integration from full API learner-path integration.
- Add exact tests for the explicit-subject override, Ohm's-law impossible contract, failed calculation propagation, retrieval evidence context and learner-visible release state as requirements only.
- Documentation-only; no tests or code until owner approval.

## 12. Evidence references

- GitHub repository: boni321th-cyber/MindLoom-user.
- Source commit: 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.
- Workflow: MindLoom core tests, run #2613, run ID 51945077672.
- Unit job: 160604096997.
- Web build job: 160604096886.
- Migration validation job: 160604096710.
- Topic benchmark job: 160604098398 (skipped).
- Test sources: tests/test_subject_engine_capability_matrix.py, tests/test_chemistry_optional_adapters.py, tests/test_subject_engine_batch.py, tests/test_output_validator.py, tests/test_question_router.py, tests/test_execution_plan_binding.py.

No new workflow was run. No code, tests, dependency, CI workflow, database, migration, merge or deployment changed.
