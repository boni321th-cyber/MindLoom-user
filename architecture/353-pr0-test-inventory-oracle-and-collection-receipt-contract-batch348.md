# PR0 Test Inventory Oracle, Collection-Receipt Schema and CI Manifest Completeness Contract — Batch 348

**Document ID:** MINDLOOM-ARCH-353  
**Research batch:** 348  
**Status:** IN_RESEARCH / DRAFT — canonical test inventory and runtime receipt contract; no harness or workflow changes  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 345–352

---

## 1. Executive result

The test evidence model must distinguish four things that have previously been conflated:

1. **Source-declared test intent** — test methods, module-level functions, dynamic templates, subTest families and frontend test declarations.
2. **Collected test identities** — concrete tests returned by a specific framework/loader in a specific invocation context.
3. **Executed test cases** — test identities for which the runner invoked a test case.
4. **Recorded outcomes** — pass, failure, error, skip, expected failure, unexpected success or interruption.

A file matching a discovery glob is not proof that it contributed a test case. A source-declared test function is not proof that a runner collected it. A collected test is not proof it executed. A successful workflow is not proof every source-declared test was collected.

The canonical evidence unit is a **TestInventoryRecord plus a TestCollectionReceipt and TestExecutionReceipt**. A text log is supporting evidence, not the sole source of test counts.

## 2. Pinned source inventory baseline

From the complete recursive tree and Batch 346/347 reconciliation:

| Source role | Current pinned count | Evidence state |
|---|---:|---|
| Python `tests/test*.py` files | 64 | complete for pinned Git tree |
| Historical unittest result module identities | 63 | complete for run 51945077672 |
| Static TestCase test methods | 455 | manually source-counted |
| Dynamic regression template loops | 8 | exact source patterns |
| Dynamic regression methods represented | 200 | 8 × range(25) |
| Module-level free test functions | 5 | one module; not collected by unittest |
| Python unittest cases in historical run | 655 | source count and log summary agree |
| Node `node:test` cases | 10 | historical web-build log |
| Playwright E2E cases | 2 | historical web-build log |
| Python test source files outside `tests/test*.py` | 0 additional known | full tree reviewed |
| Frontend test files | 2 | complete for pinned tree |

Benchmark and test-support files remain separate:
- `tests/subject_topic_benchmark.py` — benchmark script;
- `tests/benchmark_checkpoint.py` — benchmark support;
- `scripts/audit_engine_dependencies.py` — audit tooling.

The 5 module-level functions in `tests/test_ai_engine_generation_retry.py` are recorded as source-declared but UNCOLLECTED by the main workflow's unittest command. They are not included in the 655 unittest cases.

## 3. Canonical identity model

### 3.1 TestInventoryRecord

Required fields:

| Field | Meaning |
|---|---|
| `test_source_id` | Stable ID from source commit, path, blob SHA and source role |
| `repository` | Repository full name |
| `source_commit` | Exact Git commit SHA |
| `root_tree_sha` | Exact root tree SHA |
| `source_path` | Normalized source path |
| `blob_sha` | Git blob SHA |
| `source_span` | Start/end line and column or byte offsets |
| `module_name_candidates` | Source module spellings supported by import evidence |
| `source_role` | Python test, frontend unit, frontend E2E, benchmark, test support or audit tooling |
| `test_kind` | STATIC_TESTCASE_METHOD, DYNAMIC_TEMPLATE, MODULE_FUNCTION, SUBTEST_FAMILY, NODE_TEST, PLAYWRIGHT_TEST |
| `class_qualname` | Test class identity when applicable |
| `method_or_function_name` | Static method/function name where applicable |
| `template_id` | Dynamic template source ID where applicable |
| `template_expansion_count` | Literal or otherwise source-proven expansion count; not a fabricated list of method records |
| `collection_policy` | Expected framework and discovery mechanism |
| `source_evidence_status` | VERIFIED, PARTIAL, AMBIGUOUS, UNSUPPORTED |

Identity rules:
- Static Python method identity includes source path/blob, class qualname and method name.
- Module identity and invocation context are additional runtime dimensions; they are not collapsed into source identity.
- Dynamic method identity is not synthesized from an f-string by the static parser. The source record is a template; a runtime receipt can map actual collected IDs back to that template.
- A subTest family is a child of one parent test method, not a separate TestCase identity.
- A module-level function remains a MODULE_FUNCTION record until a runner explicitly wraps or collects it.

### 3.2 TestModuleIdentityRecord

Required fields:
- `test_source_id`;
- `module_name`;
- `invocation_context_id`;
- `search_root_profile`;
- `loader_or_runner`;
- `discovery_pattern`;
- `import_result`;
- `resolved_module_path`;
- `module_object_identity` only if captured by a runtime receipt.

This prevents a file imported as `test_subject_topic_benchmark` from being silently merged with the same file imported as `tests.subject_topic_benchmark`.

## 4. Collection and execution state machines

### 4.1 Source-to-collection states

- SOURCE_DECLARED;
- DISCOVERY_MATCHED;
- MODULE_IMPORTED;
- COLLECTED;
- NOT_COLLECTED;
- IMPORT_ERROR;
- DISCOVERY_EXCLUDED;
- COLLECTION_CUSTOMIZED;
- COLLECTION_UNKNOWN.

A source record must not jump directly from SOURCE_DECLARED to EXECUTED without collection evidence.

### 4.2 Execution states

- NOT_STARTED;
- STARTED;
- PASSED;
- FAILED;
- ERROR;
- SKIPPED;
- EXPECTED_FAILURE;
- UNEXPECTED_SUCCESS;
- INTERRUPTED;
- CANCELLED;
- NOT_EXECUTED_AFTER_FAILFAST.

Each executed TestCase identity receives exactly one terminal execution outcome. SubTest outcomes are recorded separately and linked to the parent test.

### 4.3 Current five-function gap

`tests/test_ai_engine_generation_retry.py`:
- five MODULE_FUNCTION records;
- no TestCase-derived class;
- no `load_tests` hook;
- no FunctionTestCase wrapper;
- no pytest invocation in the main workflow.

Required current classification:
- SOURCE_DECLARED = yes;
- DISCOVERY_MATCHED = yes (filename matches `test*.py`);
- MODULE_IMPORTED = consistent with successful discovery, but retain explicit receipt if later available;
- COLLECTED = no evidence; source and framework contract indicate no;
- NOT_COLLECTED = yes, reason `MODULE_FUNCTION_NOT_SUPPORTED_BY_DEFAULT_TESTLOADER`;
- EXECUTED = no evidence; do not claim execution.

The inventory must not label these functions as passed or failed.

## 5. Dynamic template and subTest contracts

### 5.1 EX14 regression templates

Source facts:
- `tests/test_engine_regression_200.py`;
- eight loops;
- each loop has literal `range(25)`;
- each loop contains one `_register` call;
- helper uses `setattr` to attach a generated method to `EngineRegression200Tests`.

Static inventory:
- 8 DYNAMIC_TEMPLATE records;
- each expansion_count = 25;
- aggregate represented methods = 200;
- no 200 fabricated AST function definitions.

Runtime collection receipt:
- records the actual test IDs returned by unittest discovery;
- maps each generated ID to its template ID and source loop span;
- verifies the actual count per template equals 25;
- records collisions or duplicate method names as findings.

### 5.2 EX16 metamorphic methods

- eight ordinary TestCase methods;
- subTest loops are SubTestFamily records;
- successful subtests are not counted as independent TestCase executions by the default TestResult;
- failing subtests are recorded as subtest outcomes linked to the parent method.

The same policy applies to subTest loops across the subject-engine matrix, statistics probability, edge-case, learning-analytics and other test modules.

## 6. TestCollectionReceipt schema

A receipt is one immutable snapshot for one discovery invocation.

Required fields:
- `receipt_schema_version`;
- `receipt_id`;
- `repository`;
- `source_commit`;
- `root_tree_sha`;
- `workflow_file_path` and blob SHA;
- `workflow_run_id`;
- `workflow_job_id`;
- `attempt`;
- `job_name`;
- `runner_os`;
- `language_runtime` and exact version;
- `working_directory`;
- `command_argv`;
- `start_directory`;
- `top_level_directory`;
- `discovery_pattern`;
- `loader_class`;
- `module_import_contexts`;
- `collected_test_ids` (sorted, exact strings);
- `uncollected_source_ids` with reason codes;
- `import_errors`;
- `custom_collection_hooks`;
- `expected_inventory_digest`;
- `collection_receipt_digest`.

Do not use branch name, timestamp or file name alone as identity. The receipt binds exact commit/tree/workflow and runtime context.

## 7. TestExecutionReceipt schema

Required fields:
- `execution_receipt_id`;
- `collection_receipt_id`;
- `runner_name` and version;
- `result_class`;
- `start_test_ids`;
- `terminal_outcomes` keyed by exact test ID;
- `tests_run` as reported by TestResult;
- `passed`, `failed`, `errors`, `skipped`, `expected_failures`, `unexpected_successes`;
- `interrupted_or_cancelled`;
- `subtest_outcomes` separately;
- `duration`;
- `raw_log_reference` and SHA if retained;
- `structured_receipt_digest`.

The canonical count is based on structured test identities and TestResult events, not physical log lines. Logs are retained for diagnosis but must not be the only count source.

## 8. Count and coverage invariants

For one standard unittest execution receipt:

1. Every `startTest(test)` event has exactly one terminal outcome.
2. `tests_run = passed + failed + errors + skipped + expected_failures + unexpected_successes`.
3. A test not started because of fail-fast remains COLLECTED but NOT_EXECUTED_AFTER_FAILFAST.
4. Successful subTest events do not increase `tests_run`; subtest counts are a separate metric.
5. Every collected test ID maps to one source inventory record or one explicitly classified synthetic loader/error record.
6. Every intended source test record is either COLLECTED or has an explicit NOT_COLLECTED reason.
7. No two distinct source test records silently collapse to one test ID.
8. Duplicate execution of one source test under two module identities is reported as two invocation identities, not silently deduplicated.
9. The generated EX14 runtime IDs reconcile to exactly 8 templates × 25 cases.
10. The 5 module-level free functions remain outside the unittest count until an explicit loader/framework collects them.
11. The inventory digest, collection receipt and execution receipt all bind to the same source commit/tree.
12. A physical log line split or interleaving does not change test identity or outcome counts.

## 9. Multi-language CI manifest

The current repository's test roles must be represented separately:

| Job/runner | Runtime | Source scope | Historical evidence |
|---|---|---|---|
| main unit-tests | Python 3.12 / unittest | 64 Python test-prefixed files; 63 modules produced results | 655 passed |
| web-build / Node unit | Node 22 / node:test | app/tests/lesson-audio.test.mjs | 10 passed |
| web-build / browser E2E | Playwright / Chromium | app/tests/e2e/lesson-playback.spec.ts | 2 passed |
| migration-validation | PostgreSQL 17 + psycopg | one configured voice-ownership migration probe | job success |
| topic-benchmark | Python 3.12 + Groq | tests/subject_topic_benchmark.py | skipped in push run |
| engine-dependency-audit | Python 3.13 / unittest | explicit audit test and optional-adapter matrix | separate workflow; do not infer run from main job |

The benchmark script and benchmark helper are not unittest test modules. The migration validation is a migration probe, not an additional unit test count.

## 10. Structured receipt implementation boundary

A future approved harness may:
- discover tests with the configured loader;
- enumerate exact `test.id()` values before execution;
- instrument TestResult events;
- record subTest events separately;
- map dynamic IDs to source templates;
- write a canonical JSON receipt and digest.

It must not:
- modify source tests during discovery;
- import application code in the PR0 static parser;
- count source functions as executed tests without runtime evidence;
- expand dynamic templates into fabricated static records;
- infer pass status from a successful workflow conclusion alone;
- parse console text as the only authoritative test count.

This batch defines the contract only. No harness, custom TestResult, JSON artifact or workflow change is created.

## 11. Acceptance vectors

- 64 test-prefixed Python paths reconcile with the complete pinned tree.
- 63 unittest result module identities reconcile with 455 static methods + 200 dynamic regression methods.
- 5 module-level free functions are marked NOT_COLLECTED under the current unittest command.
- 8 EX14 templates each map to 25 runtime IDs.
- EX16's 8 methods remain separate from their subTest families.
- A test method's source identity remains stable across log-line interleaving.
- The ONNX Runtime warning split is represented as log-output interleaving, not a missing test result.
- Same source path under two module names remains two invocation identities.
- Python 3.12 and Python 3.13 workflow receipts remain separate.
- Node, Playwright, migration and benchmark jobs are not folded into the Python unittest count.

## 12. Findings

- **INV001:** source intent, collection, execution and outcome are separate evidence states.
- **INV002:** dynamic template records must map to actual runtime IDs without generating fake static methods.
- **INV003:** module-level test functions require an explicit supported collection mechanism.
- **INV004:** test IDs include invocation-specific module identity.
- **INV005:** structured TestResult receipts are the canonical future count evidence.
- **INV006:** subTest families are not independent TestCase counts under default unittest semantics.
- **INV007:** multi-language CI jobs require separate runner receipts.
- **INV008:** a successful workflow without a collection receipt cannot prove complete test collection.

## 13. Current status and authorization

- Static test inventory count is reconciled to 655 intended unittest cases.
- Historical run 51945077672 reports 655 successful cases; the apparent one-line discrepancy is resolved.
- Five module-level functions remain an explicit uncollected source gap.
- Canonical inventory, collection receipt and execution receipt schemas are specified.
- No tests, fixtures, parser, harness, JSON artifact, workflow, dependencies, source, database, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 14. Next batch

**Batch 349 — PR0 Test Collection Gap Decision Packet and CI Receipt Adoption Plan.**

- Produce a decision-ready packet for the five uncollected functions, without choosing or applying a framework change.
- Compare unittest conversion, explicit FunctionTestCase wrapping and a pytest job as distinct options with compatibility/cost/maintenance trade-offs.
- Define a phased receipt-adoption plan that does not break current CI output or existing test commands.
- Separate owner decision items from technical facts and reversible preparatory work.
- Documentation-only; no test, fixture, harness, workflow, dependency, source, merge or deployment changes.
