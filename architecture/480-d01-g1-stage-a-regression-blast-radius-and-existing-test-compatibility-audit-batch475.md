# D-01 G1 Stage-A Regression Blast-Radius and Existing-Test Compatibility Audit — Batch 475

**Document ID:** MINDLOOM-ARCH-480  
**Research batch:** 475  
**Status:** IN_RESEARCH / DRAFT — read-only call-site/test inventory; no source/test edits or execution  
**Application source baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 462–479  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

A repository-wide scan of all 65 tracked `tests/test_*.py` modules found direct `_normalize(` call expressions in exactly three files:

1. `tests/test_lesson_graph_normalization_safety.py` — one helper call used by four graph-axis tests; these four tests currently expect graph retention and must be refactored for the new default-deny contract.
2. `tests/test_teaching_sequence_contract.py` — five direct calls, all exercise math/text/unknown draw or sequence behavior; they do not depend on graph retention and should remain unchanged.
3. `tests/test_ai_engine_generation_retry.py` — four direct call expressions across module-level tests; all use text draws and do not depend on graph retention. The six module-level test functions are not collected by the current unittest-only CI workflow.

No existing test file contains `allow_graph_draw` or `_clean_expr` references. No other test module contains a direct `_normalize(` call expression.

The only verified production call site in `src/ai_engine.py` is `self._normalize(parsed)` inside `generate_lesson` at line 742. The API module does not call the private normalizer directly. G1-A's keyword-only second parameter therefore preserves all existing one-argument call sites; no positional second-argument call was found in the test tree.

## 2. Scan scope and evidence

- Repository: `boni321th-cyber/MindLoom-user`.
- Branch: current `main` at `9fc8cbb210a758fcd88481487e007f64ad81f6ac`.
- Test scope: all 65 Python files in `tests/` whose names begin `test_`.
- Search terms: `_normalize(`, `allow_graph_draw`, `_clean_expr`.
- Result: three files contain direct normalizer calls; zero files contain the proposed authorization keyword or cleaner patch reference.
- Source-side check: `src/ai_engine.py` contains the normalizer definition at line 504 and the internal one-argument call at line 742. Targeted API/lesson integration modules do not directly call the normalizer.

This is a source-text call-site inventory. It is not runtime call-graph proof and does not claim that arbitrary dynamic reflection cannot invoke the private method.

## 3. Exact existing call-site matrix

| File | Direct call sites | Test structure | Graph-dependent? | G1-A treatment |
|---|---:|---|---|---|
| `tests/test_lesson_graph_normalization_safety.py` | 1 helper call | 4 unittest methods | yes | refactor helper/tests to explicit internal true + deterministic cleaner stub |
| `tests/test_teaching_sequence_contract.py` | 5 | 5 unittest methods | no | unchanged |
| `tests/test_ai_engine_generation_retry.py` | 4 | 6 module-level functions | no | unchanged; not CI-collected |
| **Total** | **10 call expressions** | **15 test definitions across these files** | 4 graph-dependent methods | only one file needs G1-A edits |

Call expression counts are not test counts. The one helper call in the graph test file is executed by four methods. The four expressions in the retry file occur inside module-level test functions, which are not collected by the existing unittest discovery command.

## 4. File-by-file findings

### 4.1 Graph normalization safety tests — required refactor

Current file blob:
`ec259c60cec9eca83d146ad358d742d26296c3f8`.

The helper `_normalize_graph(xmin, xmax)` constructs a three-step lesson where every draw is graph and invokes `AIEngine._normalize(lesson)` without authorization.

Four tests assert:
- infinite axes become finite defaults;
- NaN axes become finite defaults;
- overflowing numeric strings become finite defaults;
- valid finite axis bounds remain.

Under G1-A default-deny, these graph draws must become text unless the test explicitly selects the internal positive branch. Refactor only this file:
- call with `allow_graph_draw=True` for the axis tests;
- patch `src.ai_engine._clean_expr` to a deterministic callable returning a non-empty string for the known test expression;
- preserve the literal axis expected values;
- add explicit tests for default-deny and validator failure;
- retain the existing two-graph-per-lesson maximum.

The helper currently creates three graph steps while the production limit is two. Existing assertions inspect the first step only. Do not change the helper's behavior accidentally; either preserve it and add an explicit graph-count assertion or narrow it with a documented reason and a separate test.

### 4.2 Teaching sequence contract tests — unchanged

Current file blob:
`8b94e43af058427c90eee6b918d8861516a0585c`.

Five class-based unittest methods call the normalizer:
- preserve ordered write/pronounce/explain units on a math draw;
- reject board-write mismatch;
- reject missing pronunciation/explanation;
- reject unknown draw type;
- reject missing sequence.

None relies on graph acceptance. Math and text normalization must remain unchanged under default-deny. Do not edit this file in G1-A; run it as regression evidence.

### 4.3 AIEngine generation retry tests — unchanged and not CI-collected

Current file blob:
`dc21220d88dd2f93f58964de9dce8de8a0fa0b74`.

The file defines six module-level `test_*` functions rather than unittest.TestCase methods. Four direct normalizer call expressions appear in three functions:
- raw equations in spoken fields are rejected;
- verbalized math in spoken fields is accepted;
- Latin variables in Bengali speech are rejected.

The lesson fixture uses text draws, so default-deny does not alter these expected outcomes. No G1-A test edit is required.

Important evidence limitation: `python -m unittest discover -s tests -v` does not collect module-level functions. These tests are source-level legacy checks, not CI evidence. Do not count them as passed by the current workflow. A pytest conversion or runner change is outside G1-A and requires separate approval.

### 4.4 Model output budget module — unchanged and not CI-collected

Current file is one of the ten module-level test functions noted in the earlier CI audit (four functions in `tests/test_model_output_budgets.py`). It contains no direct normalizer call and no graph authorization reference. It is not a G1-A edit target and is not collected by the current unittest-only workflow.

## 5. Corrected regression-only inventory in Document 471

Document 471's regression-only list should explicitly include:
- `tests/test_ai_engine_generation_retry.py` — unchanged, module-level functions not collected by unittest; text-only normalizer use;
- `tests/test_model_output_budgets.py` — unchanged, module-level functions not collected by unittest; no normalizer call.

These files are not added to the G1 five-file edit boundary. Their inclusion is for completeness and to prevent future reviewers from assuming they are collected CI tests.

The other regression-only files in Document 471 remain unchanged. In particular:
- `tests/test_teaching_sequence_contract.py` remains unchanged and is collected;
- `tests/test_engine_lesson_context.py` remains unchanged and protects non-graph route identity;
- `tests/test_engine_registry.py` remains unchanged and protects the internal graph handler diagnostic path.

## 6. Signature compatibility analysis

Proposed signature:
`_normalize(lesson, *, allow_graph_draw: bool = False)`.

Observed existing call forms:
- one positional argument only;
- no existing keyword argument named `allow_graph_draw`;
- no existing positional second argument;
- no existing monkeypatch/assignment of `AIEngine._normalize` found in the 65 test modules.

Compatibility consequences:
- existing one-argument calls continue to work and now receive safe default-deny graph behavior;
- math/text/sequence calls preserve their behavior;
- existing graph-retention axis tests must explicitly opt into the internal branch;
- an unknown external caller attempting a second positional argument would fail, but no such call is present in the scanned repository test tree.

The keyword-only parameter is intentional: it prevents accidental positional authorization and makes the internal test-only opt-in explicit.

## 7. Hidden patch/cache/import considerations

- No current test patches `_clean_expr`; G1-A introduces that focused test seam.
- No current test patches or replaces `AIEngine._normalize`.
- `src.ai_engine` imports graph_spec once at module import and stores the imported cleaner in module variable `_clean_expr`. Parent-process mutation cannot prove import isolation; NRM-009 must use a fresh child process.
- `_ai` is an LRU-cached API factory, but G1-A must not add mutable authorization state to AIEngine or the module.
- `generate_lesson` remains one-argument normalizer caller. The internal test-only flag must never be forwarded by the public generation path.
- No direct normalizer call was found in the API module.

## 8. Minimal Stage-A test change set

Required changes:
1. Refactor the four existing graph-axis tests to explicitly authorize their internal graph path and use a deterministic validator stub.
2. Add NRM-001–010 with exact literal expected values and call-count assertions.
3. Add strict validator-return negatives for False, empty/whitespace and non-string results.
4. Add one isolated subprocess import-blocker case.
5. Add one explicit internal positive control, separate from public/default-deny cases.

Unchanged:
- five teaching-sequence tests;
- six module-level generation-retry tests;
- four module-level model-output-budget tests;
- all other 62 test modules;
- all production source except `AIEngine._normalize`.

Do not add a new test file, pytest dependency or workflow job.

## 9. Review and acceptance questions

- [ ] Are all four graph-axis tests explicitly opting in rather than relying on the default?
- [ ] Does the cleaner stub return a non-empty string and avoid using production normalization to compute expected values?
- [ ] Are the default-deny and explicit-false tests separate?
- [ ] Are validator missing, non-callable, None, False, empty, non-string and raising outcomes covered?
- [ ] Does NRM-009 prove import failure in a fresh process rather than parent monkeypatch only?
- [ ] Are math/text/sequence tests unchanged?
- [ ] Is the two-graph limit preserved?
- [ ] Is the graph-count-before-sequence-validation nuance left untouched?
- [ ] Does the new keyword-only signature preserve all existing one-argument calls?
- [ ] Are the module-level retry/budget functions correctly excluded from unittest CI counts?
- [ ] Are no unapproved paths changed?

## 10. Current state and next batch

- All 65 test modules were inspected for the targeted normalizer/authorization/cleaner references.
- Only the existing graph normalization safety file requires G1-A test refactoring.
- The two other direct-call files remain unchanged for the reasons above.
- Document 471 regression-only inventory needs the two uncollected legacy modules added as explicit unchanged references.
- No test or source code was edited or executed.

**Next Batch 476 — D-01 G1 Stage-A Test Collection, Optional-Import Isolation and Baseline Regression Evidence Closure.**

- Reconcile the exact unittest collection behavior for G1-A and all unchanged regression tests.
- Define the child-process import-blocker implementation requirements without creating it.
- Specify baseline failure comparison and the exact test command matrix.
- Confirm no hidden test-runner or import-mode assumption is needed for the stage.
- Documentation-only; no source/test edits, test execution or CI changes.
