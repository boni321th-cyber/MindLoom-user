# 69 — Zero-State, Canonical Release & Numeric Admission Integration

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 66 — integrate zero semantics with the canonical contract  
**Document ID:** MINDLOOM-ZERO-RELEASE-ADMISSION-069  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — crosswalk proposal; no schema or failure code approved  
**Parent documents:** 00, 34, 40, 46, 56, 59, 63, 64, 65, 66, 67, 68  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

This batch reconciles the zero-state findings with the canonical LinearKinematicsInputV1, LinearKinematicsOutputV1, QuantityEvidenceReceipt and learner release envelope proposed in document 40.

Key conclusions:

1. The canonical contract already requires preserving the original decimal lexeme and exact canonical_value_text before converting to a handler float. That requirement must be enforced before the float conversion, not merely documented.
2. Negative-time validation must use the exact canonical value. A float-only time_s < 0 check is insufficient because a negative nonzero decimal can underflow to -0.0.
3. Explicit -0 is exact zero with sign metadata; -1e-10000 is nonzero and negative even if binary64 converts it to -0.0.
4. Zero states and motion states are domain semantics, not new release states. The existing release_state enum remains the independent verification/disclosure state.
5. The current output schema already says average_velocity_m_s=null at t=0. This must remain explicit; zero-duration average velocity is not zero.
6. The current v1 output does not contain total path distance. Do not silently relabel displacement as distance or add a path-distance field without a reviewed schema change.
7. Numeric exponent, token and exact-rational resource budgets must be checked before constructing large powers of ten or converting to float. D01 remains OPEN; no numeric endpoints are selected.

## 1. Canonical contract crosswalk

### 1.1 QuantityEvidence

Document 40 already defines:
- start_codepoint/end_codepoint (end exclusive);
- raw numeric/unit text;
- unit_id and dimension;
- sign: positive / negative / explicit_zero / unsigned;
- parse_status;
- canonical_value_text as exact decimal/rational text before float conversion;
- conversion_rule_id;
- grounding_state.

Required interpretation:
- explicit -0 and -0.0: sign=explicit_zero; preserve raw lexeme and sign metadata; canonical_value_text="0" or equivalent exact zero representation;
- negative nonzero underflow token: sign=negative and canonical value must remain nonzero; never rewrite it to zero;
- exact arithmetic zero: canonical exact value is zero, regardless of binary sign bit;
- input underflow is a numeric admission state, not a successful parse to zero.

Candidate versioned extension:
- zero_state;
- numeric_conversion_state;
- source_sign_codepoint;
- exact_value_digest;
- float_conversion_digest.

Do not change canonical field names from doc40 without a schema-version review.

### 1.2 FieldAssignment

Document 40's field assignments remain:
- initial_velocity_m_s;
- acceleration_m_s2;
- time_s.

The server must build canonical_value_text from the validated mention and conversion rule. The LLM may propose mention IDs/field mappings, but it cannot supply a trusted numeric value or override exact sign/underflow evidence.

### 1.3 Normalized input

Document 40's LinearKinematicsInputV1 remains:
- finite JSON number;
- strict model;
- extra="forbid";
- allow_inf_nan=false;
- no bool/string/null;
- time_s minimum 0;
- SI units only after deterministic normalization.

The handler float is a derived execution representation. It is not the source of truth for sign, exact zero or input magnitude.

Required order:
1. preserve raw token;
2. parse exact decimal/rational;
3. validate token/exponent budgets;
4. normalize unit exactly;
5. validate domain on exact value;
6. estimate rational/operation bit budgets;
7. convert to binary64 once;
8. detect overflow, underflow-to-zero and subnormal;
9. construct strict normalized input;
10. execute handler;
11. compare handler output with independent exact oracle.

Do not let Pydantic/JSON float conversion erase the source value before step 2.

## 2. Zero and motion states are not release states

The release envelope in doc40 has:
- execution_state;
- schema states;
- internal_check_state;
- oracle_state;
- lesson_state;
- release_state;
- canonical_result;
- learner_notice;
- persistence;
- failure_code.

Keep that vocabulary. Add domain semantics as a separate object only after schema review.

Candidate domain_semantics:
- numeric_input_state;
- motion_state;
- reversal_status;
- zero_state;
- average_velocity_status;
- average_speed_status;
- path_distance_status.

These fields explain what happened physically/mathematically. They do not independently upgrade or downgrade verification.

### 2.1 Motion-state candidates

- STATIONARY;
- STARTS_FROM_REST;
- CONSTANT_VELOCITY;
- ACCELERATING;
- DECELERATING;
- TURN_AT_ENDPOINT;
- REVERSAL_WITHIN_INTERVAL;
- RETURN_TO_ORIGIN;
- INDETERMINATE.

A motion state must be derived from canonical exact inputs/results, not model prose.

### 2.2 Quantity-status candidates

- DEFINED;
- UNDEFINED_ZERO_DURATION;
- NOT_COMPUTED;
- INTERVAL_NOT_CERTIFIED;
- UNDERFLOW_NOT_REPRESENTABLE.

The current v1 output only has final velocity, displacement and average velocity. Total path distance and average speed are not canonical v1 fields.

## 3. Mapping zero conditions to the existing release envelope

| Condition | Domain result | Verification/release handling |
|---|---|---|
| Explicit -0 input | exact zero + sign metadata | Normal validation; release depends on schema/oracle |
| Exact zero input | exact zero | Normal validation |
| Exact cancellation to zero | exact zero output | Valid if oracle agrees |
| Negative nonzero time | invalid domain | BLOCKED before handler |
| Negative time underflows to -0.0 | invalid domain detected from exact token | BLOCKED before handler |
| Positive/negative nonzero input underflows to float zero | input underflow | BLOCKED for float-only v1 handler; exact path only if separately approved |
| Input overflows to infinity | numeric range failure | BLOCKED |
| Subnormal nonzero input | subnormal evidence | NEEDS_REVIEW unless D01/tolerance profile explicitly allows |
| T=0 | valid zero-duration calculation | Handler may execute; average_velocity=null; lesson explains undefined average |
| T>0, u=0, a≠0 | STARTS_FROM_REST | Normal release if oracle and lesson checks pass |
| T>0, u=a=0 | STATIONARY | Normal release if oracle and lesson checks pass |
| T=turning time | TURN_AT_ENDPOINT | Valid; no reversal within the interval |
| T>turning time | REVERSAL_WITHIN_INTERVAL | Valid if model and path semantics are supported |
| Displacement=0, path distance>0 | RETURN_TO_ORIGIN | Do not label stationary; path distance is not in current v1 output |
| Exact output nonzero, float output zero | arithmetic underflow/mismatch | Oracle/internal check fails or NEEDS_REVIEW; never accept as exact zero |

release_state is derived from the existing verification object:
- ORACLE_VERIFIED_WITHIN_SCOPE only if all required schemas/checks/oracle/lesson checks pass for the current evidence tuple;
- INTERNAL_CROSS_CHECK_PASSED only when its mandatory disclosure is present and owner-approved;
- NEEDS_REVIEW for unresolved domain/evidence ambiguity;
- BLOCKED for invalid numeric/domain inputs or failed required checks;
- NO_ENGINE_RESULT when no capability executed;
- GENERAL_MODEL_UNVERIFIED for unverified model-only content.

## 4. Zero-duration compatibility with LinearKinematicsOutputV1

Document 40 already requires:
- t=0 -> displacement=0;
- average_velocity_m_s=null;
- t>0 -> average_velocity finite and oracle-consistent.

Retain this exact behavior.

For T=0:
- final_velocity_m_s = initial_velocity_m_s;
- displacement_m = 0;
- average_velocity_m_s = null;
- average-velocity status = UNDEFINED_ZERO_DURATION;
- reversal status = NOT_APPLICABLE;
- execution can still be verified within scope.

Do not change null to 0. Do not mark the whole lesson blocked merely because one mathematically undefined derived quantity is represented as null.

## 5. Input underflow admission

### 5.1 Exact decimal preflight

For a decimal token:

value = sign × coefficient × 10^exponent.

Before constructing a Fraction:
- bound raw token codepoints;
- bound coefficient digit count;
- bound exponent digit count;
- bound absolute exponent;
- reject malformed grouping/scientific notation;
- estimate numerator/denominator bit size;
- reject or route to exact-safe path if the bit budget is exceeded.

A huge exponent can create a huge power of ten when converted to Fraction. Do not construct it before admission.

### 5.2 Fraction bit estimate

For coefficient with d decimal digits and decimal exponent e, a loose upper bound for the integer bit length is:

B ≈ ceil((d + |e|) × log₂(10)).

Since log₂(10) ≈ 3.322:

B ≈ ceil(3.322 × (d+|e|)).

This is a preflight estimate, not a precise final numerator/denominator size. GCD reduction may shrink the result; arithmetic operations may increase intermediate sizes.

For the 1D formulas:
- v = u + aT;
- s = uT + ½aT².

The T² term can approximately double the time exponent contribution. Exact rational operations can also create large intermediate numerators/denominators before reduction.

### 5.3 Required resource dimensions

Candidate budgets, all UNKNOWN until D01 and runtime evidence are approved:
- max_numeric_token_codepoints;
- max_coefficient_digits;
- max_exponent_digits;
- max_abs_decimal_exponent;
- max_fraction_numerator_bits;
- max_fraction_denominator_bits;
- max_intermediate_bits;
- max_quantity_mentions;
- max_unit_expression_nodes;
- max_conversion_steps;
- max_exact_output_digits;
- max_cpu_ms;
- max_memory_bytes.

Do not invent numeric values for these budgets.

### 5.4 Float conversion status

After exact parse and domain admission:
- exact zero -> float zero is allowed, preserving source sign metadata;
- exact nonzero + float zero -> INPUT_UNDERFLOW_TO_ZERO;
- exact finite + float infinity -> INPUT_OVERFLOW;
- nonzero subnormal -> SUBNORMAL_NONZERO;
- normal finite -> NORMAL_FLOAT_CONVERSION.

For v1's float handler:
- INPUT_UNDERFLOW_TO_ZERO must not be sent as if it were zero;
- INPUT_OVERFLOW must be blocked;
- SUBNORMAL_NONZERO requires a proven error/tolerance profile and D01 approval.

### 5.5 Output underflow

The output validator must compare each handler output with the independent exact oracle.

If exact output is nonzero but the handler returns ±0.0:
- this is not an exact-zero result;
- mark numeric mismatch/underflow;
- do not pass it as a verified canonical result;
- use BLOCKED or NEEDS_REVIEW according to the stable failure registry and approved disclosure policy.

A JSON number can be finite and still be wrong due to underflow. isfinite() is not sufficient.

## 6. Error and failure mapping

The stable failure-code registry is defined by the canonical contract's referenced error taxonomy. This document proposes semantic categories only; it does not add stable IDs.

Candidate categories:
- NEGATIVE_TIME;
- NUMERIC_INPUT_UNDERFLOW;
- NUMERIC_INPUT_OVERFLOW;
- NUMERIC_EXPONENT_LIMIT;
- NUMERIC_TOKEN_LIMIT;
- NUMERIC_INTERMEDIATE_BUDGET;
- NUMERIC_OUTPUT_UNDERFLOW;
- NUMERIC_OUTPUT_MISMATCH;
- NONFINITE_INPUT;
- ZERO_DURATION_AVERAGE_UNDEFINED;
- INTERVAL_NOT_CERTIFIED.

Mapping:
- invalid negative time -> BLOCKED;
- exact nonzero underflow that float-only handler cannot preserve -> BLOCKED;
- exponent/bit budget exceeded -> BLOCKED;
- subnormal not covered by approved tolerance -> NEEDS_REVIEW or BLOCKED;
- zero-duration average -> field-level undefined, not whole-request failure;
- endpoint turn/reversal/return-to-origin -> domain semantics, not failure codes;
- exact zero -> normal result.

Do not create a second independent failure enum. Map these categories to the reviewed stable registry.

## 7. First-slice scope guard

The canonical v1 output schema in doc40 contains:
- initial velocity;
- acceleration;
- time;
- final velocity;
- displacement;
- average velocity;
- formula IDs;
- assumption ID.

It does not contain:
- total path distance;
- average speed;
- a full piecewise-motion trajectory;
- covariance/standard-uncertainty propagation;
- a general algebraic number output type.

Therefore:
- do not add path_distance or average_speed silently;
- do not claim return-to-origin path distance is fully represented in v1;
- do not expand to piecewise or correlated-constraint solvers without a separate approved schema/capability;
- preserve the source/canonical exact value in evidence and use the existing finite output model only within its proven representable range.

## 8. Acceptance matrix

No tests were added or run. These are future requirements.

| ID | Scenario | Expected behavior |
|---|---|---|
| ZR-01 | explicit -0 token | canonical exact zero; sign metadata preserved |
| ZR-02 | -1e-10000 time | rejected before float conversion |
| ZR-03 | +1e-10000 acceleration | not accepted as exact zero |
| ZR-04 | exact zero time | final velocity u; displacement 0; average velocity null |
| ZR-05 | negative nonzero time | BLOCKED |
| ZR-06 | huge exponent beyond budget | rejected before Fraction construction |
| ZR-07 | exact nonzero input converts to float zero | INPUT_UNDERFLOW_TO_ZERO |
| ZR-08 | exact input converts to infinity | INPUT_OVERFLOW |
| ZR-09 | subnormal value inside approved profile | only accepted with measured error/tolerance policy |
| ZR-10 | output exact nonzero but float zero | oracle mismatch/underflow, never verified |
| ZR-11 | endpoint turn | TURN_AT_ENDPOINT; release based on oracle |
| ZR-12 | starts from rest | STARTS_FROM_REST; not reversal |
| ZR-13 | displacement zero but velocity changes sign | not stationary; path distance not silently omitted as if zero |
| ZR-14 | T=0 with average velocity | null and field-level undefined status |
| ZR-15 | exact cancellation to zero | exact zero, not underflow |
| ZR-16 | raw source lexeme differs from float serialization | preserve source lexeme and canonical exact text |
| ZR-17 | release state from zero semantics alone | prohibited; verification object controls release state |
| ZR-18 | model prose says verified while oracle not passed | server release state remains unverified |

## 9. Recommendation

1. Preserve doc40's canonical field names and exact canonical_value_text.
2. Validate sign/domain/exponent before float conversion.
3. Add versioned numeric conversion/zero-state evidence without changing stable field names silently.
4. Keep zero/motion semantics separate from release_state.
5. Keep t=0 average_velocity=null.
6. Treat nonzero underflow as nonzero input loss, not exact zero.
7. Block negative time before the handler even when binary64 would underflow to -0.0.
8. Do not accept subnormal values until D01 and the error policy are approved.
9. Keep path distance and average speed outside current v1 output until a schema change is approved.
10. Set numeric resource budgets only after target-runtime measurement and owner approval.

**D01, D03, D09 and numeric admission policy remain OPEN.** This batch reconciles the zero-state work with the canonical schema; it does not authorize implementation or new release states.

## 10. Next research sequence

1. Derive a defensible numeric admission/resource budget for decimal/Fraction operations.
2. Define exact serialization of canonical decimal/rational values and underflow outputs.
3. Review whether v1 should support subnormal values or block them.
4. Reconcile stable failure codes with the zero/numeric admission categories.
5. Prepare a focused owner decision brief for D01, D03 and D09.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.
