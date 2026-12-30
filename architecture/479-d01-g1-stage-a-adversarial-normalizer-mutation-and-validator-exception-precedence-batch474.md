# D-01 G1 Stage-A Adversarial Normalizer Mutation Matrix and Validator-Exception Precedence — Batch 474

**Document ID:** MINDLOOM-ARCH-479  
**Research batch:** 474  
**Status:** IN_RESEARCH / DRAFT — adversarial normalizer test design; no fixtures/tests created or executed  
**Application baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 467, 470, 471 and 478  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

This batch closes the main G1-A adversarial gap: the graph authorization flag and cleaner return value must be treated as strict typed gates, not truthy hints.

The correct precedence is:
1. require `allow_graph_draw is True`;
2. require expression to be a string;
3. require the existing graph-count limit to permit another graph;
4. require `_clean_expr` to be callable;
5. invoke the cleaner inside an `Exception` boundary;
6. require a non-empty cleaned string;
7. only then retain the graph and apply the existing axis normalization.

Every failed gate downgrades the draw to the existing text fallback. The validator must not be called when an earlier gate denies the graph.

This is a narrow normalizer safety contract. It does not certify graph mathematics, rendering, sample quality, resource safety or public graph execution. No source or test changes were made.

## 2. Authorization value mutation matrix

The authorization control must use identity with literal `True`, not Python truthiness.

| ID | Input | Cleaner call expected? | Result |
|---|---|---:|---|
| AUTH-01 | omitted | no | text fallback |
| AUTH-02 | `False` | no | text fallback |
| AUTH-03 | `None` | no | text fallback |
| AUTH-04 | `0` | no | text fallback |
| AUTH-05 | `1` | no | text fallback |
| AUTH-06 | `"true"` | no | text fallback |
| AUTH-07 | empty string | no | text fallback |
| AUTH-08 | non-empty string | no | text fallback |
| AUTH-09 | empty list | no | text fallback |
| AUTH-10 | non-empty list | no | text fallback |
| AUTH-11 | empty dict | no | text fallback |
| AUTH-12 | arbitrary object | no | text fallback |
| AUTH-13 | literal `True` | yes, if later gates pass | proceed to validator |

The default must be false. Do not persist authorization on AIEngine, a module global, a request object or a cached singleton.

## 3. Expression-shape mutation matrix

| ID | Expression | Cleaner call expected? | Result |
|---|---|---:|---|
| EXP-01 | `"x**2"` | yes, if authorized and under graph limit | validator decides |
| EXP-02 | empty string | yes under current string-type gate; cleaner should reject | text fallback |
| EXP-03 | whitespace-only string | yes; cleaner should reject | text fallback |
| EXP-04 | `None` | no | text fallback |
| EXP-05 | `False` | no | text fallback |
| EXP-06 | integer | no | text fallback |
| EXP-07 | float | no | text fallback |
| EXP-08 | list | no | text fallback |
| EXP-09 | dict | no | text fallback |
| EXP-10 | arbitrary object | no | text fallback |
| EXP-11 | string subclass | yes under the documented isinstance(str) contract | validator decides |

The normalizer must not stringify a list, dict, boolean or number into a graph expression. The graph cleaner's own string coercion is not an authorization or type-validation substitute.

## 4. Validator availability and return-type matrix

| ID | Cleaner state/result | Expected result | Primary finding/assertion |
|---|---|---|---|
| VAL-01 | `None` | deny | missing validator |
| VAL-02 | non-callable bool | deny | callable requirement |
| VAL-03 | non-callable string | deny | callable requirement |
| VAL-04 | callable returns `None` | deny | invalid result |
| VAL-05 | callable returns `False` | deny | bool is not a valid string |
| VAL-06 | callable returns `""` | deny | empty result |
| VAL-07 | callable returns whitespace-only string | deny after strip | semantically empty result |
| VAL-08 | callable returns integer | deny | invalid type |
| VAL-09 | callable returns list/dict | deny | invalid type |
| VAL-10 | callable returns arbitrary object | deny | invalid type |
| VAL-11 | callable returns non-empty string | allow internal branch to continue | valid validator contract |
| VAL-12 | callable raises `ValueError` | deny; exception contained | ordinary validator failure |
| VAL-13 | callable raises `RuntimeError` | deny; exception contained | ordinary validator failure |
| VAL-14 | callable raises another `Exception` subclass | deny; exception contained | ordinary validator failure |

For VAL-07, the validator result is non-empty only if `result.strip()` is non-empty. A whitespace-only value must not authorize graph retention.

### 4.1 Exception boundary

Catch ordinary `Exception` subclasses raised by the optional cleaner and treat them as validation failure. Do not catch `BaseException` broadly: `KeyboardInterrupt`, `SystemExit` and interpreter-control exceptions must not be swallowed as ordinary invalid graph input.

This rule preserves fail-closed handling for parser/native/runtime errors without turning process termination into a silent text fallback.

## 5. Exact gate precedence

| Priority | Condition | If false/fails | Next operation allowed? |
|---:|---|---|---|
| 1 | `allow_graph_draw is True` | text fallback | no cleaner call |
| 2 | expression is string | text fallback | no cleaner call |
| 3 | graph count below two | text fallback | no cleaner call |
| 4 | cleaner callable | text fallback | no cleaner call |
| 5 | cleaner invocation completes | text fallback on Exception | no result check |
| 6 | result is string and stripped result non-empty | text fallback | no axis normalization |
| 7 | all gates pass | retain graph | apply existing axis normalization |

The order is observable and should be tested with a call-count spy:
- authorization false + raising cleaner → no cleaner call, no exception;
- non-string expression + raising cleaner → no cleaner call, no exception;
- graph limit already reached + raising cleaner → no cleaner call, no exception;
- authorized valid string + raising cleaner → exception contained, text fallback.

## 6. Graph-count and axis-boundary interactions

### 6.1 Existing graph count

The current normalizer allows at most two accepted graph draws per lesson. Preserve this exact limit in G1-A.

Additional regression cases:
- NRM-B07: two valid internal graph draws remain graph; third becomes text.
- NRM-B08: if the first graph fails validation, it does not increment accepted graph count; a later valid graph may still be retained.
- NRM-B09: graph authorization false downgrades all graph draws without consuming accepted graph count.

### 6.2 Axis normalization

After all graph gates pass, preserve existing axis behavior:
- finite numeric bounds remain;
- NaN/infinity/overflow conversion uses the existing finite defaults;
- reversed/equal bounds reset to `xmin=-5`, `xmax=5`;
- accepted bounds are converted to float;
- no new axis range, graph sampling or numerical policy is introduced.

The existing four axis tests should remain deterministic with a stub cleaner and explicit internal authorization. The expected values must be literal test data.

### 6.3 Existing ordering nuance — out of G1-A scope

The current function increments the accepted graph counter before it validates the step's sequence payload. If a graph draw passes cleaner validation but the same step later fails sequence validation, that graph may have consumed one of the two graph slots even though the step is discarded.

This is an existing ordering behavior, not introduced by G1-A. Do not silently change it in the default-deny patch. Record it as a separate future normalizer design question; any change requires a separate requirement, test and owner approval.

## 7. Sequence and step filtering precedence

G1-A must not alter the later lesson-step validation:
- sequence must be a list with one to four units;
- each unit must be a dict;
- write, pronounce and explain must be non-empty and within current length limits;
- pronounce/explain must not contain raw math notation;
- concatenated write content must equal normalized board content;
- at least three steps must survive;
- at most fourteen steps are returned, preserving the final step according to current logic.

A graph that is downgraded to text still proceeds through the same sequence checks. Invalid sequence still removes the step; graph downgrade does not bypass sequence validation.

## 8. Test design and expected independent assertions

Use test-owned literal inputs and expected objects.

Required assertion patterns:
- authorization gate: assert exact text draw and cleaner call count zero;
- expression type gate: assert exact text draw and cleaner call count zero;
- missing/non-callable cleaner: assert text fallback;
- validator return negatives: assert text fallback for every return type;
- validator exception: assert no exception escapes and exact text fallback;
- internal positive control: assert exact graph keys only, with no unexpected keys;
- axis cases: assert exact finite/default numeric values;
- mixed lesson: compare exact ordered draw-type list and sequence payloads;
- graph count: assert two retained maximum and third downgraded;
- sequence regression: assert same surviving step count/order and exact write/pronounce/explain values.

Do not use the production cleaner to generate the expected graph expression. The expected expression and object must be authored independently. A separate cleaner integration check may assert that the real cleaner returns a non-empty string for a known safe expression, but must not be used as the only oracle for normalizer policy.

## 9. Failure precedence findings

Primary stage-A outcome precedence:
1. invalid authorization → deny without validator call;
2. invalid expression type → deny without validator call;
3. graph-count exhausted → deny without validator call;
4. validator missing/non-callable → deny;
5. validator raises ordinary Exception → deny and contain;
6. validator return invalid/empty → deny;
7. valid internal authorization and validator string → accepted graph;
8. after graph handling, existing sequence validation may still reject the step/lesson.

Do not report a validator exception when the authorization gate already denied the call. Do not report a graph failure as a lesson-generation failure if the rest of the lesson normalizes successfully.

## 10. Current state and next batch

- No G1-A source/test edit has been made.
- No adversarial fixture has been created or run.
- The exact two-file Stage-A boundary remains unchanged.
- G1-A remains PENDING OWNER APPROVAL.

**Next Batch 475 — D-01 G1 Stage-A Regression Blast-Radius and Existing-Test Compatibility Audit.**

- Reconcile every existing test that calls AIEngine._normalize or expects graph retention.
- Search all source and test call sites for positional/keyword signature compatibility.
- Define exact unchanged test set and any tests requiring refactoring.
- Identify hidden imports, monkeypatches and cached module references that could bypass the new default.
- Documentation-only; no source/test edits or execution.
