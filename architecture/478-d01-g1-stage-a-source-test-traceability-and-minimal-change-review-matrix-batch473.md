# D-01 G1 Stage-A Test/Source Traceability and Minimal Change Review Matrix — Batch 473

**Document ID:** MINDLOOM-ARCH-478  
**Research batch:** 473  
**Status:** IN_RESEARCH / DRAFT — G1-A-only review design; no source/test edits or execution  
**Application source baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Pinned source blobs:** `src/ai_engine.py` `70a6e7adb727831abadb1bfc74843815a259e15f`; `tests/test_lesson_graph_normalization_safety.py` `ec259c60cec9eca83d146ad358d742d26296c3f8`  
**Parent:** Documents 463–477  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

This batch narrows the full G1 package to G1-A only: the normalizer's internal graph-draw authorization and validator contract.

The pinned source has:
- `AIEngine._normalize(lesson)` at `src/ai_engine.py:504`;
- a graph branch that currently treats `_clean_expr is None` as valid at lines 523–540;
- one call from `generate_lesson` at line 742, which invokes `self._normalize(parsed)` without an authorization argument;
- four existing tests in `tests/test_lesson_graph_normalization_safety.py`, all of which currently expect graph retention;
- five unchanged teaching-sequence tests in `tests/test_teaching_sequence_contract.py`.

The smallest G1-A change is:
1. add a keyword-only `allow_graph_draw=False` parameter to the static normalizer;
2. require literal `True`, callable validator, no exception and a non-empty string validator result;
3. downgrade every unapproved/invalid graph draw to text;
4. leave the public `generate_lesson` call unchanged so it uses default false;
5. refactor the four existing axis tests to explicitly use the internal test-only positive branch and a deterministic validator stub;
6. add NRM-001–010 and additional strict-return negative assertions in the already approved normalizer test file.

No other production file is required. No tests were run.

## 2. Pinned source evidence

### 2.1 Current normalizer behavior

The current function is at `src/ai_engine.py:504–585`.

Relevant current graph branch:
- lines 523–526: graph is considered valid when expression is a string, graph count is below two, and either `_clean_expr is None` or the cleaner returns a non-None value;
- lines 527–538: accepted graph gets finite/default axis bounds and a normalized graph object;
- lines 539–540: rejected graph becomes `{"type": "text", "content": content}`.

This is fail-open when the optional cleaner is unavailable. It also does not require the cleaner to be callable or its result to be a non-empty string, and a cleaner exception is not locally contained.

### 2.2 Public generation call

At `src/ai_engine.py:688`, `generate_lesson` has no graph authorization argument. At line 742 it calls:

```python
lesson = self._normalize(parsed) if parsed is not None else None
```

The G1-A design must preserve this call. Do not add an `allow_graph_draw` argument to `generate_lesson`, do not add an API field, and do not store authorization in AIEngine instance/module state.

### 2.3 Optional graph cleaner

Pinned `src/engines/graph_spec.py` blob:
`7c322402c12a6594478deed1413ca51a67626f49`.

The cleaner:
- imports NumPy and SymPy at module import;
- `_clean(expression)` returns a cleaned string or `None`;
- catches no exception at the AIEngine call site today;
- is not a graph renderer or proof that graph geometry is correct.

The top of `src/ai_engine.py` catches exceptions importing graph_spec and sets `_clean_expr=None`. G1-A must treat that state as denial, not permission.

## 3. Exact G1-A source edit contract

Only the function `AIEngine._normalize` in `src/ai_engine.py` may change during G1-A.

Proposed signature:

```python
@staticmethod
def _normalize(lesson, *, allow_graph_draw: bool = False):
```

Required graph acceptance predicate:
1. `allow_graph_draw is True` (identity check; truthy values are not enough);
2. expression is a string;
3. existing graph-count limit is not exceeded;
4. `_clean_expr` is callable;
5. calling `_clean_expr(expression)` completes without exception;
6. its result is a non-empty string.

Every failed condition downgrades the draw to the existing text fallback. Validator exceptions are caught locally and cannot invalidate the whole lesson.

### 3.1 Forbidden G1-A edits

- no change to `generate_lesson` signature or its call at line 742;
- no public request/model authorization field;
- no AIEngine instance authorization field;
- no module-global mutable authorization;
- no environment-variable switch;
- no graph_spec source change;
- no dependency addition/removal or requirements edit;
- no API, frontend, CI, database, migration or persistence edit;
- no new graph renderer, geometry, sampling or visualization behavior.

## 4. Canonical NRM case-to-assertion matrix

| Case | Test input | Primary expected assertion | Primary oracle | Requirement |
|---|---|---|---|---|
| NRM-001 | `allow_graph_draw=True`; cleaner is `None`; graph expression valid string | no graph keys survive; draw becomes exact text object | O3 + literal expected object | G1-01, I-02, FI-04, SEC-T09 |
| NRM-002 | explicit true; callable cleaner returns `None` | graph becomes exact text fallback | O3 | G1-02, FI-05 |
| NRM-003 | explicit true; cleaner raises controlled exception | exception does not escape; graph becomes text | O3 | G1-03, FI-06, SEC-T10 |
| NRM-004 | omit authorization; cleaner returns valid non-empty string | graph is still downgraded | O0/O3 | G1-04, I-01, SEC-08 |
| NRM-005 | explicit false; cleaner returns valid non-empty string | graph is downgraded | O3 | G1-05, SEC-08 |
| NRM-006 | math draw with authorization false | math type/content and sequence remain unchanged | O3 + literal expected object | G1-06, I-03, SEC-11 |
| NRM-007 | text draw with authorization false | text type/content and sequence remain unchanged | O3 + literal expected object | G1-07, I-03, SEC-11 |
| NRM-008 | graph + math + text steps in one lesson | only graph becomes text; math/text steps remain in original order | O3 + literal expected list | G1-08, I-03 |
| NRM-009 | fresh child process blocks `src.engines.graph_spec` import | `src.ai_engine` imports; cleaner unavailable; explicit true still downgrades graph | O6 | G1-09, FI-04, SEC-T11/12 |
| NRM-010 | graph expression is list/dict/bool/number | cleaner is not used to coerce it into valid graph; exact text fallback | O3 + validator-call spy | G1-10 |

### 4.1 Additional strict-return negatives

The validator must reject:
- `False`;
- empty string;
- integer/float;
- list/dict;
- arbitrary object.

These are additional subcases under the strict validator-return contract, not replacement IDs for NRM-001–010. They must have stable subcase labels and assert that no graph object survives.

### 4.2 Controlled internal positive branch

One separate positive-control assertion may call `_normalize(..., allow_graph_draw=True)` with a callable validator returning a non-empty string. It must prove the explicit internal branch can preserve a valid graph object. This is not a public API capability and is not an authorization grant to any caller.

The positive control must not be used as evidence that public `generate_lesson` can authorize graph output.

## 5. Existing four axis tests: safe refactor plan

Current test file has four methods:
- `test_replaces_infinite_axis_bounds_with_finite_defaults`;
- `test_replaces_nan_axis_bounds_without_leaking_nan`;
- `test_replaces_overflowing_numeric_string`;
- `test_keeps_valid_finite_axis_bounds`.

They currently call the normalizer without authorization and expect a graph. Under default-deny, that expectation is intentionally obsolete.

Refactor constraints:
1. Keep all four boundary cases.
2. Call the explicit internal test-only positive branch.
3. Patch `src.ai_engine._clean_expr` to a deterministic callable that returns a known non-empty cleaned string for `x**2`, so axis tests do not depend on the optional NumPy/SymPy installation state.
4. Keep expected axis values as test-owned literals.
5. Assert the first graph step only; the helper currently creates three graph steps while the normalizer's maximum graph count is two. If the helper remains three steps, assert the existing two-graph limit explicitly rather than assuming all three remain graph draws.
6. Do not alter graph_spec or production dependency declarations.

A separate real-cleaner positive integration assertion may run in the science-core tier if the test suite already has that dependency. It must be reported separately from the deterministic axis-bound tests.

## 6. Teaching-sequence regression boundary

Pinned `tests/test_teaching_sequence_contract.py` blob:
`8b94e43af058427c90eee6b918d8861516a0585c`.

It has five existing methods:
- ordered write/pronounce/explain units preserved;
- board-write mismatch rejected;
- missing pronunciation/explanation rejected;
- unknown draw type rejected;
- missing sequence rejected.

These tests exercise math/unknown draw types, not graph authorization. They should remain unchanged. They are required regression evidence because G1-A must not change sequence validation.

Also preserve:
- 1–4 sequence units accepted by the current normalizer;
- per-field length limits;
- board-write concatenation equality;
- minimum three surviving steps;
- maximum fourteen-step handling;
- title normalization;
- math/equation/formula aliases;
- text normalization.

Do not alter the prompt's sequence-unit count in G1-A. The base prompt/correction prompt mismatch remains a separate owner decision documented in prior batches.

## 7. Optional-import subprocess design

NRM-009 must run in a fresh child interpreter because the parent test process may already have imported `src.ai_engine` and cached the cleaner reference.

Required isolation:
- child working directory is a fresh temporary directory with no project `.env`;
- child environment contains only a minimal allowlist and a safe PYTHONPATH to the checked-out source;
- an import blocker rejects `src.engines.graph_spec` before the module body imports NumPy/SymPy;
- child imports `src.ai_engine` and confirms `_clean_expr is None`;
- child calls the normalizer with explicit true and a valid graph-expression string;
- result is a text draw with no graph keys;
- child exits with deterministic status and bounded output;
- no provider, network, Supabase or production credentials are present.

Do not simulate optional-import failure by assigning `_clean_expr=None` only in the parent for NRM-009; that is NRM-001, not the import-isolation proof.

## 8. Assertion independence and anti-duplication

- Expected text fallback must be a literal test-owned object, not generated by a production helper.
- Expected math/text normalized objects must be literal and compare exact fields/order.
- Axis expected values must be literals; do not call production axis normalization to compute them.
- Cleaner invocation count should be asserted where the input is a non-string or authorization is false, proving the validator was not unnecessarily called.
- A graph registry spy is not needed in G1-A; that is a G1-B API boundary oracle.
- Persistence capture is not needed in G1-A; that is G1-C.
- Do not add API, concurrency, retry, browser or persistence tests to the G1-A file.
- Do not create duplicate methods for G1 IDs, FI IDs and SEC IDs when one canonical NRM case already covers them.

## 9. Stage-A minimal diff review checklist

### Production diff
- [ ] Only `AIEngine._normalize` changes.
- [ ] New parameter is keyword-only and defaults to false.
- [ ] Authorization check uses identity with literal True.
- [ ] Validator must be callable.
- [ ] Validator result must be a non-empty string.
- [ ] Validator exception is caught and graph is downgraded.
- [ ] Missing validator is deny, not allow.
- [ ] Invalid expression types are not coerced into a valid graph.
- [ ] Graph count maximum remains two.
- [ ] Finite/default axis behavior remains unchanged for explicitly accepted internal graph tests.
- [ ] Non-graph normalization and sequence logic are byte-for-byte unchanged where practical.
- [ ] `generate_lesson` call at line 742 remains without authorization argument.
- [ ] No module/global/instance authorization state is introduced.

### Test diff
- [ ] Four existing axis tests retain their numeric boundary intent.
- [ ] Axis tests explicitly use internal true and deterministic cleaner stub.
- [ ] NRM-001–010 are each traceable to a test method/subcase.
- [ ] False/empty/non-string validator return cases are included.
- [ ] Internal positive control is separate from default-deny cases.
- [ ] NRM-009 uses a fresh subprocess and import blocker.
- [ ] Teaching-sequence test file is unchanged.
- [ ] No test requires live provider, network or database.
- [ ] All required test methods are collected by unittest.

### Scope and evidence
- [ ] Changed paths are exactly the two G1-A allowlisted files.
- [ ] Source blobs match the approved baseline.
- [ ] Baseline, focused, full-suite and CI receipts are linked.
- [ ] No unrelated full-suite regression is introduced.
- [ ] Independent diff review is complete before G1-A is marked STAGE_ACCEPTED.

## 10. Current state and next batch

- G1-A is not approved or implemented.
- The current four axis tests remain unchanged and still expect graph retention.
- The five teaching-sequence tests remain unchanged.
- No test was run and no receipt exists.

**Next Batch 474 — D-01 G1 Stage-A Adversarial Normalizer Mutation Matrix and Validator-Exception Precedence.**

- Enumerate truthy non-boolean authorization, validator return-type, validator exception and expression-shape mutations.
- Define exact expected downgrade/exception containment for each mutation.
- Specify interactions with graph count, axis bounds, invalid sequence and minimum-step filtering.
- Define regression assertions that prove math/text/sequence paths are unaffected.
- Documentation-only; no source/test edit, test execution or fixture creation.
