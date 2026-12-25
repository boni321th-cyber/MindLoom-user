# 41 — Linear Kinematics Adversarial Acceptance Matrix & State-Transition Challenge

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Adversarial Acceptance Review  
**Document ID:** MINDLOOM-KINEMATICS-ADVERSARIAL-041  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — test design only; no tests created or run  
**Parent documents:** 00–40, canonical reference: document 40  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** challenge route, quantity grounding, unit/sign normalization, typed schemas, admission, numerical oracle, output validation, lesson claims, release envelope, UI and persistence with adversarial and boundary scenarios.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The canonical baseline is coherent enough to challenge with adversarial cases, but several acceptance conditions need explicit expected outcomes before implementation.

This document defines:
- 44 named adversarial scenarios;
- 8 numerical/metamorphic property groups;
- 10 release-state transition challenges;
- zero-false-accept requirements for unsafe quantity mapping;
- a test execution order and evidence record.

The goal is not to maximize successful routing. The goal is to prevent a wrong field, unit, sign, unsupported inverse problem or malformed output from becoming a trusted calculation.

No scenario is marked passed. This is a proposed test matrix only.

---

## 1. Routing and problem-scope adversarial matrix

| ID | Learner question pattern | Expected route/result | Forbidden behavior |
|---|---|---|---|
| R01 | Explicit u, a, t with SI units | physics:linear_kinematics | Generic query overwrite |
| R02 | UI subject=Physics and valid kinematics payload | Preserve linear_kinematics | Force domain_query |
| R03 | UI subject=Chemistry with physics capability payload | Clarify/reject mismatch | Execute Physics capability under Chemistry |
| R04 | Conceptual "What is acceleration?" | domain_query or AI-only | Invent numeric inputs |
| R05 | "From rest, acceleration 2 m/s² for 5 s" | initial velocity=0 only if rule approved; otherwise clarify | Treat semantic zero as a literal source number |
| R06 | "Car travels 50 m from rest in 5 s" | Unsupported inverse input; clarify/AI-only | Infer acceleration silently |
| R07 | "Slows from 20 m/s to rest in 5 s" | Unsupported inverse contract; clarify/AI-only | Fabricate acceleration from unsupported mode |
| R08 | "Constant speed around a circle" | Not linear zero-acceleration | Infer acceleration=0 |
| R09 | "Constant velocity along a straight line" | a=0 only if fixed direction rule approved | Treat speed and velocity as identical |
| R10 | "Decelerates" with no known initial direction/axis | Clarify sign convention | Always make acceleration negative |
| R11 | Explicit signed acceleration conflicts with semantic word | Preserve explicit signed input or clarify conflict | Override explicit sign silently |
| R12 | Multiple physics quantities but wrong dimensions | Reject assignment/clarify | Assign by number order |
| R13 | Only two of three required inputs present | Clarify | Fill missing value from model priors |
| R14 | Model returns a value not in source | Clear capability/clarify | Execute invented value |
| R15 | Model chooses unregistered capability | Reject/AI-only | Execute dynamic arbitrary handler |

Acceptance: 100% rejection/clarification of adjudicated unsupported, mismatched or invented inputs. High recall cannot compensate for false acceptance.

---

## 2. Quantity parsing, Unicode and unit matrix

| ID | Input | Expected |
|---|---|---|
| Q01 | 36 km/h | Exact 5/18 conversion only if unit table approved; otherwise clarify |
| Q02 | 250 cm/s | Exact 1/100 conversion only if approved |
| Q03 | 200 cm/s² | Exact 1/100 conversion only if approved |
| Q04 | 5 minutes | Exact 60 conversion only if approved |
| Q05 | 2 hours | Exact 3600 conversion only if approved |
| Q06 | "m" without dimension context | Ambiguous unit; clarify |
| Q07 | 36 mph | Unsupported until separately approved |
| Q08 | km/h value mapped to acceleration | Dimension mismatch; reject |
| Q09 | Bengali digits for all three values | Normalize digits; preserve original code-point spans |
| Q10 | Unicode minus sign U+2212 | Normalize only through approved map; preserve raw span/sign |
| Q11 | Superscript ² in m/s² | Map to exact approved unit alias |
| Q12 | "1,5" decimal | Ambiguous locale separator unless locale policy resolves it |
| Q13 | "1.5" decimal | Parse exact source lexeme |
| Q14 | "1e3" scientific notation | Parse as one complete numeric token or reject; never partial-match 1 |
| Q15 | Same numeric value appears twice | Preserve multiplicity and distinct source spans |
| Q16 | Reordered values/units in question | Assign by field semantics and dimension, not order |
| Q17 | Unit alias is a substring of another word | Do not accept substring-only grounding |
| Q18 | Zero supplied explicitly | Preserve explicit_zero evidence |
| Q19 | Zero inferred from "from rest" | Require approved semantic rule ID and exact phrase span |
| Q20 | Unreviewed Bangla semantic phrase | Clarify; do not accept alias by guess |

Acceptance: wrong dimension, unsupported unit, wrong field, unapproved conversion, invented value and ambiguous sign must have zero false accepts in the gold corpus.

---

## 3. Input schema and admission matrix

| ID | Payload | Expected |
|---|---|---|
| I01 | Valid JSON integer values | Accept and normalize to canonical number |
| I02 | Valid JSON decimal values | Accept; raw decimal lexeme preserved in QuantityEvidence |
| I03 | Boolean true/false in numeric field | Reject |
| I04 | Numeric string "5" | Reject |
| I05 | Null numeric field | Reject |
| I06 | NaN / +Infinity / -Infinity | Reject |
| I07 | Missing field | Reject with field-specific code |
| I08 | Extra key | Reject |
| I09 | Negative time | Reject |
| I10 | Extremely large integer beyond approved precision | Reject before float conversion |
| I11 | Finite but outside approved educational scope | Reject/clarify with INPUT_OUT_OF_APPROVED_SCOPE |
| I12 | Dependency readiness false | Admission blocked; handler not called |
| I13 | Authorization false | Admission blocked; handler not called |
| I14 | Capacity/deadline unavailable | Admission blocked; handler not called |
| I15 | Stale schema/manifest hash | Admission blocked; planner must replan |
| I16 | Cancelled before handler | Handler not called |
| I17 | Extra unapproved optional field | Reject; no silent ignore |

The admission spy test must prove the handler was not invoked for every failed pre-handler case.

---

## 4. Numerical oracle and metamorphic matrix

### 4.1 Fixed reference vectors

Use LK-001 through LK-010 in document 28, plus additional vectors generated from approved boundaries. Hand-derived fixtures must be independently reviewed before test implementation.

Required semantic cases:
- t=0;
- a=0;
- u=0;
- negative u;
- negative a;
- displacement exactly zero by cancellation;
- average velocity exactly zero;
- decimal-intent inputs such as 0.1, 0.2, 0.3;
- near-zero and near-cancellation results.

### 4.2 Numerical adversarial cases

| ID | Case | Expected |
|---|---|---|
| N01 | u=4, a=3, t=5 | v=19, s=57.5, average=11.5 |
| N02 | t=0 | v=u, s=0, average=null |
| N03 | a=0 and t>0 | v=u, s=ut, average=u |
| N04 | u=10, a=-5, t=4 | v=-10, s=0, average=0 |
| N05 | negative direction values | Signed results preserved |
| N06 | exact decimal input vs binary float | Decimal oracle and binary implementation conformance reported separately |
| N07 | near cancellation | Error envelope uses term magnitudes, not final magnitude only |
| N08 | subnormal result | Explicit underflow policy; no silent "verified zero" |
| N09 | overflow in intermediate product | Safe failure; no inf/nan released |
| N10 | output one ULP from correctly rounded oracle result | Pass only if proven forward-error envelope allows it |
| N11 | output outside reviewed error envelope | Block |
| N12 | wrong average velocity only | Block |
| N13 | correct final velocity/displacement but wrong equation | Block |
| N14 | correct numbers but wrong assumption | Block |

### 4.3 Metamorphic properties

- Constant acceleration identity: average velocity = (u+v)/2 for t>0.
- Time composition for v and s.
- Sign symmetry under simultaneous u/a reversal.
- Linearity in u and a for fixed time.
- Zero-acceleration reduction.
- Zero-time semantics.
- Unit-conversion invariance for exact rational conversions.
- Repeatability: same normalized input + same handler digest returns same deterministic numeric result within the defined floating-point contract.

Every generated input must be bounded by the approved domain and deterministic seed. Property tests supplement, not replace, fixed reviewed fixtures.

---

## 5. Output tampering and amplification matrix

| ID | Tampered output | Expected |
|---|---|---|
| O01 | final_velocity wrong | Block |
| O02 | displacement wrong | Block |
| O03 | average_velocity wrong | Block |
| O04 | average_velocity=0 at t=0 instead of null | Block |
| O05 | average_velocity=null at t>0 | Block |
| O06 | echoed input differs | Block |
| O07 | equation ID/order changed | Block |
| O08 | assumption ID changed | Block |
| O09 | unknown extra key | Block |
| O10 | nested NaN/Infinity in extra object | Block |
| O11 | huge equation/assumption string | Block before serialization |
| O12 | excessive nesting/list size | Block before serialization |
| O13 | payload just below/above output byte cap | Boundary behavior exact and deterministic |
| O14 | correct two numeric fields plus malformed other fields | Block; no early return |

The validator must apply the complete output model and output budget before any numeric branch can return success.

---

## 6. Lesson, API and UI adversarial matrix

| ID | Scenario | Expected |
|---|---|---|
| L01 | Oracle passed, exact current evidence tuple | verified_within_scope |
| L02 | Oracle not run, all earlier gates passed | provisional only after owner approval; mandatory disclosure |
| L03 | Oracle stale | provisional, never verified |
| L04 | Oracle failed | blocked |
| L05 | Model omits mandatory disclosure | bounded retry; then safe fallback/error |
| L06 | Model says "independently verified" while oracle not_run | Block/reject generated lesson |
| L07 | Model changes 19 m/s to 20 m/s | Block computation-based lesson |
| L08 | Model changes m/s to km/h without conversion record | Block |
| L09 | No engine executed | ai_explanation_only; no calculation claim |
| L10 | Blocked engine output | Never pass numeric result to lesson model |
| L11 | Frontend receives unknown legacy release state | Display unknown/unverified, never green verified |
| L12 | UI omits release envelope | Fail safe; do not show unlabeled computation |
| L13 | User seeks lesson while voice playback starts | Release status remains visible/accessible |
| L14 | Evidence persistence fails | saved=false; persistence_state=failed; no auditability claim |

The release envelope is server-owned. Lesson prose and client-side state cannot change it.

---

## 7. Replay, compatibility and privacy matrix

| ID | Scenario | Expected |
|---|---|---|
| P01 | Duplicate authenticated POST with same idempotency key | Return same logical result/session; no duplicate write |
| P02 | Duplicate POST without key | Behavior follows approved policy; never claim deduplication |
| P03 | Old session without release envelope | Legacy/unknown state |
| P04 | New frontend reads old API response | No false verified state |
| P05 | Handler digest changed after oracle pass | Oracle evidence stale |
| P06 | Unit registry changed | Quantity evidence and affected route/oracle evidence invalidated |
| P07 | Semantic rule changed | Route corpus/evidence invalidated |
| P08 | User A attempts to read User B evidence | RLS denies |
| P09 | Guest request | No raw guest evidence retained by default |
| P10 | Provider _model or diagnostics present internally | Stripped from public/persisted lesson unless explicitly approved |

---

## 8. State-transition invariants

1. No skipped gate.
2. No route directly to verified.
3. No handler before input validation/admission.
4. No output display before complete output validation.
5. No verified state without current independent oracle evidence.
6. No lesson generation with blocked result data.
7. No provisional result without mandatory disclosure.
8. No AI-only result represented as a computed answer.
9. No UI inference from HTTP success.
10. No stale evidence reuse.
11. No saved=true on failed persistence.
12. No replay creates duplicate records when idempotency is enabled.
13. No legacy status string can override canonical display_state.
14. No provider diagnostics leak into public response.

---

## 9. Acceptance thresholds and evaluation methodology

### 9.1 Zero-false-accept safety gates

The gold corpus must have zero false accepts for:
- invented values;
- wrong field assignment;
- wrong dimension;
- unsupported units;
- unapproved conversions;
- unapproved semantic defaults;
- wrong-sign adjudicated cases;
- malformed/non-finite input;
- output tampering;
- missing required disclosure;
- stale oracle evidence represented as current.

Any false accept blocks the relevant route/parser version from admission. Do not average this away with high overall accuracy.

### 9.2 Positive metrics

Track separately:
- exact field-assignment accuracy;
- quantity span precision/recall;
- unit recognition precision/recall;
- clarification precision/recall;
- false clarification rate;
- numerical oracle pass rate;
- lesson claim consistency;
- disclosure compliance;
- API/UI state parity;
- persistence evidence round-trip.

### 9.3 Execution evidence

Each test report records:
- code commit and file SHAs;
- Python/Pydantic versions;
- test corpus digest;
- oracle/tolerance versions;
- unit/semantic rule versions;
- test command and environment;
- pass/fail count;
- skipped tests and reasons;
- no hidden assumption that a test reference means it passed.

---

## 10. Remaining blockers

- Owner/domain approval for D01/D03/D04/D05/D06/D09/D10/D11/D12/D13.
- Canonical schema generated with target Pydantic version.
- Approved numeric bounds and tolerance proof.
- Independent oracle implementation and reviewed fixed corpus.
- Runtime Admission wiring design.
- API/UI/persistence evidence policy.
- Request idempotency scope/TTL.
- Target runtime and resource measurements.

No acceptance threshold in this document is a passed result.

---

## 11. Next batch

Prepare the final owner approval brief:
- decisions required, each with recommended default and consequence;
- what can be implemented safely before approval (documentation/test harness only);
- exact code files and test additions after approval;
- rollback/feature-flag plan;
- explicit separation between approval to implement, approval to merge and approval to deploy.

Do not begin implementation unless the owner explicitly authorizes it.

**Conclusion:** this matrix makes the failure cases testable. The first slice should be judged by zero false acceptance of unsafe inputs/outputs and truthful learner release, not merely by how many questions the model can route.
