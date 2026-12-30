# D-01 G1 Stage-A Normalizer Change Pseudocode, Review Diff Boundary and Rollback Safety — Batch 479

**Document ID:** MINDLOOM-ARCH-484  
**Research batch:** 479  
**Status:** IN_RESEARCH / DRAFT — function-level change design; no source patch created  
**Application baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 467, 478 and 479  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

G1-A requires one narrow production change: make the existing graph branch in `AIEngine._normalize` default-deny and validate the optional cleaner strictly.

The minimal patch:
- adds a keyword-only `allow_graph_draw=False` parameter;
- requires `allow_graph_draw is True`;
- requires string expression and available callable cleaner;
- catches ordinary cleaner exceptions locally;
- requires a non-empty string result after stripping;
- preserves the current normalized graph object, axis policy, graph count, sequence logic and public `generate_lesson` call.

The cleaner's returned string is used as a validation result only; the current output retains the original expression string. Changing expression canonicalization is not part of G1-A.

The only production edit target is `src/ai_engine.py`; the only test edit target is `tests/test_lesson_graph_normalization_safety.py`. No code was changed.

## 2. Minimal function pseudocode

The following is design pseudocode, not executable source:

```python
@staticmethod
def _normalize(lesson, *, allow_graph_draw: bool = False):
    # Existing top-level lesson/steps validation remains unchanged.
    if not isinstance(lesson, dict) or not isinstance(lesson.get("steps"), list):
        return None

    steps, graphs = [], 0
    for raw_step in lesson["steps"]:
        # Existing step/say/draw/content validation remains unchanged.
        ...

        if kind == "graph":
            expr = draw.get("expression")
            valid_graph = False

            if (
                allow_graph_draw is True
                and isinstance(expr, str)
                and graphs < 2
                and callable(_clean_expr)
            ):
                try:
                    cleaned = _clean_expr(expr)
                except Exception:
                    cleaned = None

                valid_graph = (
                    isinstance(cleaned, str)
                    and bool(cleaned.strip())
                )

            if valid_graph:
                graphs += 1
                # Keep existing finite/default axis normalization.
                ...
                # Preserve existing output expression value:
                # "expression": expr
            else:
                draw = {"type": "text", "content": content}

        # Existing math/text and sequence validation remains unchanged.
        ...

    # Existing minimum/maximum step and title handling remains unchanged.
    ...
```

The actual patch must preserve current variable names and surrounding code where practical; the pseudocode does not authorize a function rewrite.

## 3. Exact before/after behavior

| Scenario | Current pinned baseline | G1-A target |
|---|---|---|
| Authorization omitted | no authorization concept; graph may survive | default false; text fallback |
| Explicit false | not supported | text fallback |
| Truthy non-boolean | not supported | text fallback |
| Cleaner missing | treated as valid | text fallback |
| Cleaner non-callable | call may fail or be bypassed depending on value | text fallback |
| Cleaner returns None | text fallback | text fallback |
| Cleaner returns False/empty/non-string | current check may accept some non-None values | text fallback |
| Cleaner raises Exception | may escape normalizer | exception contained; text fallback |
| Cleaner returns non-empty string and explicit true | no authorization gate | internal positive branch may retain graph |
| Math/text draw | existing normalization | unchanged |
| Graph count | max two | max two |
| Axis conversion | existing finite/default behavior | unchanged |
| Sequence validation | existing behavior | unchanged |
| Public generate_lesson | calls one-argument normalizer | same call; default false |

## 4. Gate order and call-count requirements

1. Authorization identity check.
2. Expression type check.
3. Graph-count check.
4. Cleaner callable check.
5. Cleaner invocation.
6. Cleaner return type/non-empty check.
7. Existing axis normalization and graph object construction.

The cleaner must not be called when:
- authorization is not literal true;
- expression is not a string;
- graph count is already at maximum;
- cleaner is missing or non-callable.

If the cleaner raises an ordinary `Exception`, it is called exactly once, the exception is contained and the graph is downgraded. Do not catch `BaseException`.

## 5. Expression preservation decision

The existing normalizer uses `_clean_expr(expr)` as a validation predicate and retains the original `expr` in the normalized graph object.

G1-A preserves that behavior:
- the cleaner return must be a non-empty string;
- the returned cleaned string is not substituted into output;
- no expression rewrite, canonicalization or output-schema change is introduced.

This avoids changing graph output semantics while closing the fail-open authorization bug. If canonical expression output is desired later, it requires a separate contract and tests.

## 6. Exact minimal diff boundary

### Production
- `src/ai_engine.py`
- only `AIEngine._normalize` and its graph acceptance predicate/exception handling.

### Tests
- `tests/test_lesson_graph_normalization_safety.py`
- refactor four existing axis tests to explicit internal true + deterministic cleaner stub;
- add NRM-001–010;
- add strict validator-return negatives;
- add isolated child-process NRM-009;
- add a separate internal positive control if needed.

### Must remain unchanged
- `generate_lesson` signature and its one-argument normalizer call at line 742;
- `src/engines/graph_spec.py`;
- all prompt text and sequence requirements;
- all other tests and source files;
- requirements and optional dependency manifests;
- CI workflows;
- API, frontend, database, migration, persistence and deployment.

## 7. Review questions

- [ ] Does default authorization remain false?
- [ ] Is the check identity-based (`is True`)?
- [ ] Are truthy strings, integers, lists and objects denied?
- [ ] Is expression type checked before cleaner invocation?
- [ ] Is graph count checked before cleaner invocation?
- [ ] Is the cleaner callable check explicit?
- [ ] Is ordinary Exception contained locally?
- [ ] Is BaseException not swallowed?
- [ ] Is a non-empty string after strip required?
- [ ] Is original expression retained, preserving existing output semantics?
- [ ] Are axis defaults and graph maximum unchanged?
- [ ] Is the current graph-count-before-sequence-validation ordering unchanged?
- [ ] Are math/text/sequence branches unchanged?
- [ ] Does generate_lesson still call _normalize without an authorization argument?
- [ ] Are all NRM cases independently asserted?
- [ ] Are only the two G1-A files changed?

## 8. Safe rollback contract

A rollback must never restore the pre-G1 fail-open condition.

### 8.1 Prohibited rollback

Do not revert to the original baseline behavior where:
`_clean_expr is None` could be treated as valid graph acceptance.

That would violate FSI-01 through FSI-04 and reintroduce graph acceptance when the optional dependency is missing.

### 8.2 Acceptable rollback strategies

1. **Reviewed fail-closed rollback target:** revert to a previously reviewed commit that still denies graph output by default and denies when the cleaner is missing/invalid.
2. **Forward fix:** retain the current fail-closed branch and repair the defect without restoring the old predicate.
3. **Safe-disable fallback:** if the internal positive branch is the source of a critical defect, temporarily force graph output to text for all callers while preserving math/text/sequence behavior. This may disable internal graph diagnostics but must not enable public graph output.

Every rollback requires:
- exact target commit SHA;
- source/diff review;
- focused normalizer tests;
- full required regression;
- evidence receipt;
- confirmation FSI-01–04 remain true.

No rollback or deployment action is authorized by this design document.

## 9. Stage-A acceptance and stop conditions

G1-A cannot be marked STAGE_ACCEPTED if:
- any non-True authorization value can retain graph;
- missing/non-callable/raising/invalid cleaner can retain graph;
- a cleaner exception escapes for ordinary Exception subclasses;
- math/text/sequence behavior changes unexpectedly;
- the graph limit or axis behavior changes without approval;
- the public generation call passes authorization;
- any file outside the two-file allowlist changes;
- NRM-001–010 or required regression tests are absent, skipped or failing;
- full-suite/CI evidence is missing or has unexplained regression.

## 10. Current state and next batch

- Pseudocode only; no source patch exists.
- No test was executed.
- G1-A remains PENDING OWNER APPROVAL.

**Next Batch 480 — D-01 G1 Stage-A Review-Ready Requirement-to-Diff Traceability and Final Owner Decision Brief.**

- Consolidate all G1-A requirements, source edits, test cases, invariants and safety gates into one review sheet.
- Identify any remaining ambiguity in the stage-A design before requesting owner approval.
- Define a concise approve/reject scope with no hidden permission expansion.
- Confirm exact no-go conditions and next-stage dependency.
- Documentation-only; no source/test edit, test execution or implementation.
