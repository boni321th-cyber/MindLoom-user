# PR0 Test Collection Gap Decision Packet and CI Receipt Adoption Plan — Batch 349

**Document ID:** MINDLOOM-ARCH-354  
**Research batch:** 349  
**Status:** IN_RESEARCH / DRAFT — decision analysis only; no framework or workflow change  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 346–353

---

## 1. Decision summary

Five meaningful, deterministic tests in `tests/test_ai_engine_generation_retry.py` are currently not collected by the main CI workflow. The source contains module-level `test_*` functions, but the workflow runs only:

`python -m unittest discover -s tests -v`

The module has:
- five module-level test functions;
- no `unittest.TestCase` subclass;
- no `load_tests` hook;
- no `FunctionTestCase` wrappers;
- no live provider dependency in the test bodies (fake completion client and local prompt/normalization checks).

This is a confirmed test collection gap. It is not a confirmed test failure: those five functions have not been run by the recorded workflow.

**Recommended lowest-complexity resolution:** convert the five functions into methods on one `unittest.TestCase` class, keeping their current deterministic fake-client behavior and the existing unittest workflow. This is a recommendation only. No code or workflow change is authorized or performed in this batch.

## 2. Source evidence for the five tests

Pinned file:
- `tests/test_ai_engine_generation_retry.py`;
- blob SHA `844dabf53f036e1fc0fc368dd98608148cea9769`.

Functions:
1. `test_lesson_generation_retries_once_when_schema_validation_fails`
2. `test_bengali_lesson_prompt_requires_teacher_style_reasoning_not_symbol_reading`
3. `test_lesson_normalizer_rejects_raw_equations_in_spoken_fields`
4. `test_lesson_normalizer_accepts_verbalized_math_in_spoken_fields`
5. `test_lesson_normalizer_rejects_latin_variables_inside_bengali_speech`

Test isolation evidence:
- the generation retry test uses a local fake completion object with two predetermined responses;
- no live Groq/provider client is created;
- the other four tests exercise prompt construction or lesson normalization locally;
- the module imports `AIEngine`, `json` and `SimpleNamespace`;
- no provider secret or network call is required by the shown test setup.

The functions use ordinary Python assertions. They are valid test functions under frameworks that collect module-level `test_*` functions, but that alone does not make them unittest test cases.

## 3. Why current unittest does not collect them

Python 3.12's `TestLoader.loadTestsFromModule` searches for classes derived from `unittest.TestCase` and builds cases from their test methods. A module may customize collection with `load_tests`. The standard library also provides `FunctionTestCase` to wrap a function.

The current module uses none of those mechanisms. Its five functions are at module scope, so the main unittest workflow imports the module but does not add those functions to the suite.

Official Python references:
- [Python 3.12 unittest TestLoader and loadTestsFromModule](https://docs.python.org/3.12/library/unittest.html#unittest.TestLoader.loadTestsFromModule)
- [Python 3.12 FunctionTestCase guidance](https://docs.python.org/3.12/library/unittest.html#re-using-old-test-code)
- [Python 3.12 load_tests protocol](https://docs.python.org/3.12/library/unittest.html#load-tests-protocol)

The Python documentation notes that FunctionTestCase can wrap existing functions, but recommends proper TestCase subclasses for future maintainability.

## 4. Collection options

| Option | Source change | New dependency | Current unittest job compatibility | Main trade-off |
|---|---|---|---|---|
| A. Convert to TestCase methods | Yes, one file | None | Native | Clearest and most consistent with the existing suite |
| B. Add load_tests + FunctionTestCase wrappers | Yes, one file | None | Native | Small wrapper diff, but custom loading behavior and less conventional structure |
| C. Add isolated pytest job | Workflow only plus CI install | pytest in CI | Existing job unchanged | Preserves free functions, but adds a second Python test runner and dependency |
| D. Leave as explicitly uncollected | None | None | Unchanged | No maintenance cost, but leaves five real tests out of CI |

### Option A — Convert to unittest.TestCase (recommended)

Shape:
- import `unittest`;
- add a named `AIEngineGenerationRetryTests(unittest.TestCase)` class;
- move the five functions into methods without changing their test intent;
- replace bare asserts with relevant `self.assert*` methods where useful;
- retain `_valid_lesson`, `_Completions` and `_Client` as helpers;
- preserve the current test names to minimize result-manifest churn.

Advantages:
- no new package;
- no new workflow;
- one standard test framework;
- existing `python -m unittest discover -s tests -v` collects all five;
- explicit test class makes fixture/assertion structure clear;
- does not change production code or require provider credentials.

Risks:
- source diff required;
- assertions need careful translation to preserve exact semantics;
- test IDs change from module-level function identity to class-method identity, so the test manifest should be updated.

### Option B — load_tests + FunctionTestCase

Shape:
- retain module-level functions;
- define `load_tests(loader, standard_tests, pattern)`;
- wrap each function in `unittest.FunctionTestCase`;
- add the wrappers to a returned `TestSuite`.

Advantages:
- no new dependency;
- existing functions and bare asserts remain intact;
- current unittest command would invoke the load_tests protocol.

Risks:
- adds custom loader behavior to a module for only five functions;
- more hidden collection semantics for future maintainers;
- explicit wrapper names/IDs need stable mapping;
- Python documentation recommends proper TestCase subclasses over FunctionTestCase for maintainability.

This option is technically supported but is not the preferred long-term organization.

### Option C — Add an isolated pytest job

Possible scope:
- install pytest only in the CI job;
- invoke pytest against only `tests/test_ai_engine_generation_retry.py`;
- leave the existing 655-test unittest job untouched.

Advantages:
- no source rewrite;
- pytest collects module-level `test_*` functions by default;
- existing unittest suite can remain on unittest.

Risks:
- adds a second Python runner and a CI-only package;
- separate receipt/count and failure semantics;
- if the entire suite is later moved to pytest, compatibility must be assessed rather than assumed.

Pytest documentation confirms it can collect both module-level `test_*` functions and existing unittest.TestCase subclasses. Current pytest documentation also states that unittest subTest support was added in pytest 9.0; if considering a whole-suite pytest runner, the version must be pinned/verified or a compatible plugin strategy considered.

Official references:
- [pytest discovery rules and python_functions](https://docs.pytest.org/en/latest/reference/reference.html)
- [pytest support for unittest-based tests](https://docs.pytest.org/en/stable/how-to/unittest.html)
- [pytest test discovery conventions](https://docs.pytest.org/en/stable/explanation/goodpractices.html)

A pytest-only job for the five functions avoids changing the current suite runner, but still adds dependency and CI maintenance.

### Option D — Leave the functions uncollected

This is acceptable only if the owner explicitly decides the tests are obsolete or intentionally excluded. That decision must be recorded as NOT_IN_CI with a reason. It must not be reported as coverage or as passed.

## 5. Decision matrix

Qualitative ratings are planning judgments, not measured runtime data.

| Criterion | A. TestCase conversion | B. FunctionTestCase/load_tests | C. Isolated pytest job | D. Leave uncollected |
|---|---|---|---|---|
| No new dependency | Strong | Strong | No | Strong |
| Preserves current runner | Strong | Strong | Existing job preserved, second runner added | Strong |
| Explicit/visible test structure | Strong | Moderate | Strong | Weak |
| Smallest source diff | Moderate | Strong | No source diff | Strong |
| Custom discovery complexity | None | Added | Separate pytest collection | None |
| Long-term maintenance | Strong | Moderate | Moderate | Weak if tests remain valuable |
| Existing five functions collected | Yes after conversion | Yes after wrapper | Yes in pytest job | No |
| Recommendation | **Preferred** | Viable fallback | Use only if pytest is a deliberate project choice | Not preferred |

## 6. CI receipt adoption plan

Receipt adoption is independent from the framework decision. It should not block collection-gap closure.

### Phase 0 — Preserve current CI
- keep the existing unittest command and output unchanged;
- preserve the pinned test inventory and historical run evidence;
- do not infer test completeness from the job's green conclusion.

### Phase 1 — Source inventory receipt
- generate the inventory from the pinned Git tree and source spans;
- represent 455 static methods, 8 dynamic templates and 5 free functions separately;
- include the 64 Python test-prefixed files and the two frontend test files;
- digest the inventory against commit and root tree.

### Phase 2 — Runtime collection receipt
- use the same TestLoader-discovered suite that is about to be executed;
- enumerate nested suites and exact `test.id()` values before running;
- capture loader errors and `load_tests` usage;
- do not discover/import the test suite twice merely to create a receipt.

### Phase 3 — Execution receipt
- preserve normal TextTestRunner output;
- record `startTest`, success, failure, error, skip, expected-failure and unexpected-success events;
- record subTest outcomes separately;
- bind every event to the collection receipt and exact test ID;
- write structured JSON after completion.

### Phase 4 — CI artifact and completeness gate
- upload the receipt as a workflow artifact;
- compare collected IDs to the source inventory;
- require explicit status for every source-declared test;
- treat missing, duplicate or unknown IDs as a manifest finding;
- retain raw logs as diagnostic evidence, not the sole result-count authority.

### Phase 5 — Multi-language receipts
- Node test runner: retain a machine-readable report separately from Python;
- Playwright: use a structured reporter in addition to human-readable output;
- migration-validation: report migration probes separately;
- topic benchmark: report SKIPPED when its workflow condition is false;
- engine-dependency audit (Python 3.13): separate runtime receipt from Python 3.12 main unit tests.

No phase is implemented here. A custom result class, JSON artifact or workflow edit requires separate approval.

## 7. Receipt-specific edge cases

- **Dynamic EX14 tests:** enumerate actual runtime IDs and map them to one of eight source templates; do not pre-create 200 fake static definitions.
- **SubTests:** record nested outcomes but do not inflate TestResult.testsRun.
- **Module aliases:** preserve module identity and invocation context; the same source path under a different module name is not silently merged.
- **Import errors:** represent loader-generated synthetic error tests and loader.errors explicitly.
- **Fail-fast:** collected-but-not-started tests remain COLLECTED / NOT_EXECUTED_AFTER_FAILFAST.
- **Log interleaving:** the ONNX Runtime warning split must not change test identity or outcome count.
- **Free functions:** remain NOT_COLLECTED until Option A, B or C is approved and implemented.

## 8. Owner decision required

No decision is made on the user's behalf. The technical recommendation is Option A, but implementation requires explicit approval.

The decision record should capture:
- selected option;
- reason;
- whether the five functions remain intended tests;
- whether the existing unittest-only policy remains;
- whether a structured receipt is approved as a separate workflow improvement.

## 9. Current status and authorization

- The five functions are deterministic and provider-independent by source design.
- Their historical CI status is NOT_COLLECTED, not PASS and not FAIL.
- Option A is recommended; B and C remain technically viable with the trade-offs above.
- No test, fixture, workflow, dependency, harness, source, database, migration, merge or deployment changes.
- No framework migration or test conversion has been performed.
- PR0 implementation remains NOT AUTHORIZED.

## 10. Next batch

**Batch 350 — PR0 Test Inventory Drift, Duplicate Execution and Cross-Runner Identity Threat Model.**

- Analyze test identity collisions across unittest discovery, explicit module invocation, benchmark imports and frontend runners.
- Define duplicate execution and source-to-runtime identity collision findings.
- Specify inventory drift gates for added, renamed, deleted and moved test files.
- Define how collection receipts reconcile across Python 3.12/3.13, Node and Playwright without merging unlike test units.
- Documentation-only; no test, fixture, workflow, dependency, source, merge or deployment changes.
