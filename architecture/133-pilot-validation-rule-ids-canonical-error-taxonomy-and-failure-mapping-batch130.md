# 133 — Pilot Validation Rule IDs, Canonical Error Taxonomy & Failure Mapping (Batch 130)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 130 — Pilot rule and error contract  
**Document ID:** MINDLOOM-PILOT-RULE-ERROR-CONTRACT-133  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — metadata and mapping proposal; no runtime error types implemented  
**Parents:** 24, 26, 27, 32, 40, 118, 121–132  
**Scope:** reconcile existing kinematics semantic/conversion/formula IDs; define new ICT base-conversion rule IDs; align validation failures with the existing ExecutionResult/learner release envelope; prevent a second competing error/status vocabulary.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive decision

Do not create a second general validation framework.

Canonical ownership:
- Pydantic v2 input/output models referenced by CapabilitySpec own typed validation.
- Existing QuantityEvidence owns source-grounding, unit identity, exact numeric lexeme and conversion provenance.
- Existing kinematics semantic/unit rule catalogue owns Physics semantic and conversion rules.
- Existing formula/assumption IDs in document 40 remain canonical.
- New base-conversion rule IDs are added only to the ICT capability contract.
- Runtime ExecutionResult keeps its status/error/retry envelope from document 04.
- LearnerReleaseEnvelope keeps `failure_code` and the release/execution/verification state vocabulary from document 40.

A new error code may be added to the existing `ExecutionResult.error` and release `failure_code`; do not add a competing top-level `error_state` or new release state.

---

## 1. Existing canonical contract sources — avoid duplication

### 1.1 Physics numeric provenance

Document 40 is the canonical QuantityEvidence contract:
- `mention_id`;
- `start_codepoint` / `end_codepoint`;
- `raw_text` / `raw_number_text`;
- `normalized_number_text`;
- `raw_unit_text`;
- `unit_id`;
- `dimension`;
- `sign`;
- `parse_status`;
- `FieldAssignment`;
- `semantic_rule_id`;
- `conversion_rule_id`;
- `canonical_value_text`;
- `canonical_unit_id`;
- `grounding_state`;
- unit registry and semantic rule versions;
- normalized payload digest and manifest hash.

Do not create another numeric-source receipt or rename these fields. Document 34 is superseded historical draft; document 40 owns canonical names/status vocabulary.

### 1.2 Existing kinematics semantic rule IDs

Reuse the reviewed IDs from document 32:
- `FROM_REST_ZERO_V1`;
- `FROM_REST_ZERO_BN_V1`;
- `CONSTANT_VELOCITY_ZERO_ACCELERATION_V1`;
- `CONSTANT_SPEED_ZERO_ACCELERATION` (rejected without fixed-direction precondition);
- `DECELERATION_OPPOSES_INITIAL_VELOCITY_V1`;
- `SPEED_UP_ALONG_INITIAL_DIRECTION_V1`;
- `AT_REST_INITIAL_V1`;
- `COMES_TO_REST_FINAL` (not supported by the current three-input schema).

Reuse existing unit conversion IDs such as:
- `VELOCITY_KMH_TO_MS_V1`;
- `VELOCITY_CMS_TO_MS_V1`;
- `ACCELERATION_CMS2_TO_MS2_V1`;
- `TIME_MIN_TO_S_V1`;
- `TIME_HOUR_TO_S_V1`.

Do not duplicate or rename them in the CCM.

### 1.3 Existing formula and assumption IDs

Document 40 owns:
- `KINEMATICS_FINAL_VELOCITY_CONSTANT_ACCELERATION_V1`;
- `KINEMATICS_DISPLACEMENT_CONSTANT_ACCELERATION_V1`;
- `KINEMATICS_ONE_DIMENSIONAL_CONSTANT_ACCELERATION_V1`.

These identify the formulas/assumption used in the canonical output. They are not schema error codes.

### 1.4 Existing execution/release envelope

Document 04 owns:
- typed ExecutionResult status;
- `error` object with safe code/message and internal diagnostic reference;
- `retry_advice`: NEVER, SAFE, SAFE_WITH_SAME_IDEMPOTENCY_KEY, REQUIRES_RECONCILIATION;
- execution/correlation IDs.

Document 40 owns:
- `failure_code`;
- execution_state;
- schema_state;
- internal_check_state;
- oracle_state;
- lesson_state;
- release_state;
- persistence_status;
- disclosure_code.

The new taxonomy below supplies code values for those existing fields; it does not create a parallel status model.

---

## 2. Pilot A — physics:linear_kinematics rule IDs

### 2.1 Pydantic model validator IDs

The Pydantic model classes should expose stable rule IDs in metadata. The implementation remains reviewed Python code; the IDs bind tests, receipts and manifest evidence.

| Rule ID | Stage | Meaning | Failure code | Evidence dependency |
|---|---|---|---|---|
| `PHYSICS_KINEMATICS_INPUT_FINITE_V1` | input model | All three numeric inputs finite; bool/string/null rejected | INPUT_NONFINITE / INPUT_TYPE_MISMATCH | input model digest |
| `PHYSICS_KINEMATICS_TIME_NONNEGATIVE_V1` | input model | time_s >=0 | INPUT_OUT_OF_RANGE | input model digest |
| `PHYSICS_KINEMATICS_SI_UNITS_V1` | normalization | normalized fields are m/s, m/s², s | INPUT_UNIT_UNSUPPORTED / INPUT_DIMENSION_MISMATCH | QuantityEvidence unit registry |
| `PHYSICS_KINEMATICS_SOURCE_GROUNDED_V1` | semantic | each value bound to accepted QuantityEvidence field assignment | INPUT_NOT_GROUNDED / INPUT_SEMANTIC_AMBIGUOUS | parser, semantic rules, corpus |
| `PHYSICS_KINEMATICS_OUTPUT_FINITE_V1` | output model | final velocity/displacement/average are finite where defined | OUTPUT_NONFINITE | output model digest |
| `PHYSICS_KINEMATICS_T0_NULL_AVERAGE_V1` | output model | t=0 requires displacement=0 and average_velocity=null | OUTPUT_SCHEMA_INVALID | output model digest |
| `PHYSICS_KINEMATICS_EQUATION_INVARIANTS_V1` | domain check | v=u+at and s=ut+½at²; echoed input matches | ORACLE_FAILED / OUTPUT_SCHEMA_INVALID | formula IDs, oracle profile |
| `PHYSICS_KINEMATICS_OUTPUT_BOUNDS_V1` | admission/output | output numeric/string/byte bounds are enforced once D01 is approved | INPUT_OUT_OF_RANGE / OUTPUT_TOO_LARGE | D01, resource profile |

Do not use `PHYSICS_KINEMATICS_OUTPUT_BOUNDS_V1` to imply numeric bounds already exist. It remains declared-but-unapproved until D01 and resource evidence close.

### 2.2 Source/semantic rule linkage

The following source rules remain separate:
- a semantic phrase such as “from rest” is resolved by QuantityEvidence/semantic rules before Pydantic input validation;
- unit conversion is resolved by the unit normalizer and conversion rule ID;
- Pydantic validates the normalized engine payload;
- the handler calculates;
- output model validates structure/invariants;
- independent oracle verifies correctness.

No one layer should silently perform another layer's job.

---

## 3. Pilot B — ict:base_conversion rule IDs

These are new capability-specific rule IDs; they do not belong in the Physics QuantityEvidence unit registry.

| Rule ID | Stage | Meaning | Failure code |
|---|---|---|---|
| `ICT_BASE_INPUT_OBJECT_V1` | input model | object only; exact fields; unknown fields rejected | INPUT_UNKNOWN_FIELD |
| `ICT_BASE_VALUE_TEXT_V1` | input model | non-empty digit string, max 4,096 chars | INPUT_TYPE_MISMATCH / INPUT_OUT_OF_RANGE |
| `ICT_BASE_RADIX_ENUM_V1` | input model | source_base and target_base are strict integers in {2,8,10,16}; bool/string rejected | INPUT_TYPE_MISMATCH / INPUT_OUT_OF_RANGE |
| `ICT_BASE_DIGIT_ALPHABET_V1` | field validator | each digit is valid for source_base | INPUT_DIGIT_INVALID |
| `ICT_BASE_SIGN_POLICY_V1` | field validator | negative sign is not supported by current handler contract | INPUT_DIGIT_INVALID |
| `ICT_BASE_WHITESPACE_NORMALIZATION_V1` | normalization | current handler trims surrounding whitespace; canonical policy must preserve that behavior or deliberately version a rejection change | INPUT_NORMALIZATION_FAILED |
| `ICT_BASE_OUTPUT_UPPERCASE_V1` | output adapter | target digits use canonical uppercase A–F | OUTPUT_SCHEMA_INVALID |
| `ICT_BASE_DECIMAL_TEXT_EXACT_V2` | output adapter | Python arbitrary-precision int becomes exact canonical decimal string; never float | OUTPUT_PRECISION_LOSS / OUTPUT_SCHEMA_INVALID |
| `ICT_BASE_OUTPUT_LENGTH_V2` | output validator | decimal_text <=4,933 and result <=16,384 for 4,096 hex-digit input ceiling | OUTPUT_TOO_LARGE |
| `ICT_BASE_ROUND_TRIP_ORACLE_V1` | oracle | independent digit-accumulator and target encoder verify all base pairs | ORACLE_FAILED |

### 3.1 Whitespace decision

Current handler calls `strip()` before validating the value. To preserve current behavior in schema v1:
- accept surrounding ASCII whitespace only through a deterministic pre-normalizer;
- record `ICT_BASE_WHITESPACE_NORMALIZATION_V1`;
- reject internal whitespace;
- preserve raw source token separately if this capability is ever driven from learner text.

A later policy that rejects all surrounding whitespace is a contract change and requires a new schema/normalization version.

### 3.2 Exact output migration

The current handler returns `decimal` as Python int. The proposed v2 adapter returns `decimal_text` string. The rule ID binds:
- exact source handler result type;
- no bool/float coercion;
- decimal string grammar;
- v2 output schema digest;
- compatibility/shadow comparison with v1.

Do not expose both `decimal` and `decimal_text` indefinitely without a deprecation policy; that creates two possible sources of truth.

---

## 4. Canonical error object — extension of existing ExecutionResult

The existing ExecutionResult `error` object and document 40 `failure_code` should share the same stable code taxonomy.

Proposed internal shape:

```json
{
  "code": "INPUT_TYPE_MISMATCH",
  "stage": "input_schema",
  "field_path": "/time_s",
  "message_id": "validation.number_required",
  "user_action_required": true,
  "retry_advice": "NEVER",
  "diagnostic_ref": "server-only-reference"
}
```

Rules:
- `code` is stable and language-neutral;
- `stage` is a controlled enum;
- `field_path` uses JSON Pointer syntax for nested arrays/objects;
- `message_id` maps to localized Bangla/English copy;
- `user_action_required` is distinct from automatic retry;
- `retry_advice` uses the existing document 04 enum;
- `diagnostic_ref` is server-only and must not reveal stack trace or package path;
- never echo the raw invalid value into telemetry or learner-facing error.

For learner requests, a model-generated invalid capability proposal is not automatically an HTTP 422. It should produce a route clarification/fallback according to the subject-selection policy. HTTP 400/413/422 apply to malformed/oversized/invalid public API request bodies, not internal LLM proposal errors.

---

## 5. Error code taxonomy and stage mapping

### 5.1 Transport/parser errors

| Code | Stage | HTTP mapping | Retry advice |
|---|---|---:|---|
| `TRANSPORT_BODY_TOO_LARGE` | transport | 413 | NEVER |
| `TRANSPORT_INVALID_UTF8` | parser | 400 | NEVER |
| `TRANSPORT_INVALID_JSON` | parser | 400 | NEVER |
| `TRANSPORT_DUPLICATE_JSON_KEY` | parser | 400 | NEVER |
| `TRANSPORT_NONSTANDARD_NUMBER` | parser | 400 | NEVER |
| `TRANSPORT_NUMERIC_TOKEN_LIMIT` | parser | 400 | NEVER |
| `TRANSPORT_NESTING_LIMIT` | parser | 400 | NEVER |

### 5.2 API model and route errors

| Code | Stage | Public behavior | Retry advice |
|---|---|---|---|
| `REQUEST_SCHEMA_INVALID` | API model | bounded 422 field error | NEVER |
| `ROUTE_CAPABILITY_UNKNOWN` | route resolution | safe clarification/conceptual fallback | NEVER |
| `ROUTE_SUBJECT_MISMATCH` | subject resolver | reject capability; never execute cross-subject | NEVER |
| `ROUTE_PROPOSAL_INVALID` | QuestionRouter | one bounded constrained repair attempt, then clarification | SAFE for that single route-repair attempt only; no handler retry |
| `ROUTE_INPUT_INCOMPLETE` | route resolution | ask learner for missing quantity | NEVER |
| `ROUTE_INPUT_AMBIGUOUS` | semantic binding | ask learner to disambiguate | NEVER |

### 5.3 Capability input errors

| Code | Stage | Meaning |
|---|---|---|
| `INPUT_MISSING_FIELD` | input schema | required key absent |
| `INPUT_UNKNOWN_FIELD` | input schema | undeclared key present |
| `INPUT_TYPE_MISMATCH` | input schema | wrong JSON type / bool-as-number / string-as-number |
| `INPUT_NULL_NOT_ALLOWED` | input schema | explicit null not permitted |
| `INPUT_OUT_OF_RANGE` | input schema | field value outside approved range |
| `INPUT_NONFINITE` | input schema | NaN/Infinity or non-finite value |
| `INPUT_AGGREGATE_LIMIT` | input schema | total items/cells/nodes exceeds aggregate bound |
| `INPUT_UNIT_UNSUPPORTED` | semantic normalization | unknown/unapproved unit |
| `INPUT_DIMENSION_MISMATCH` | semantic normalization | dimension does not match capability field |
| `INPUT_SEMANTIC_AMBIGUOUS` | semantic binding | multiple valid interpretations |
| `INPUT_NOT_GROUNDED` | source grounding | model inserted a value not supported by source evidence |
| `INPUT_DIGIT_INVALID` | capability rule | digit not valid in source base |
| `INPUT_NORMALIZATION_FAILED` | normalization | unsupported whitespace/Unicode/alias form |

### 5.4 Runtime/dependency/resource errors

| Code | Stage | Meaning | Retry advice |
|---|---|---|---|
| `CAPABILITY_DISABLED` | admission | capability kill switch/off | NEVER |
| `DEPENDENCY_UNAVAILABLE` | admission | required adapter/package/model not ready | SAFE only after readiness recovery |
| `RESOURCE_BUDGET_UNAVAILABLE` | admission | capacity/resource reservation denied | SAFE within deadline |
| `EXECUTION_TIMEOUT` | execution | deadline exceeded | capability-specific; never assume safe |
| `EXECUTION_CANCELLED` | execution | cancellation confirmed or cooperative stop | NEVER |
| `EXECUTION_TERMINATION_UNCONFIRMED` | execution | worker/thread may still be running | REQUIRES_RECONCILIATION |
| `EXECUTION_FAILED` | execution | unclassified handler failure | NEVER by default |
| `EXECUTION_OUTPUT_INVALID` | output boundary | handler returned malformed object | NEVER |

### 5.5 Output/oracle/release errors

| Code | Stage | Meaning |
|---|---|---|
| `OUTPUT_SCHEMA_INVALID` | output schema | required/wrong/extra field or invalid union |
| `OUTPUT_NONFINITE` | output schema | non-finite result |
| `OUTPUT_TOO_LARGE` | output admission | output item/byte cap exceeded |
| `OUTPUT_PRECISION_LOSS` | output adapter | exact integer/decimal lost during serialization |
| `ORACLE_UNAVAILABLE` | verification | oracle could not run; result is not verified |
| `ORACLE_FAILED` | verification | independent reference disagrees |
| `ORACLE_EVIDENCE_STALE` | verification | evidence digest/version mismatch |
| `RELEASE_BLOCKED` | release | release policy denies learner-visible calculation claim |

An oracle unavailable state is not equivalent to oracle failed, and neither is equivalent to schema invalid.

---

## 6. Error-to-release state mapping

Use the existing document 40 state vocabulary.

| Condition | execution_state | schema_state | oracle_state | release_state |
|---|---|---|---|---|
| malformed/oversized HTTP body | not executed | not_run | not_run | BLOCKED / request rejected |
| missing learner quantity | no_engine_executed | failed/not_run as appropriate | not_run | NO_ENGINE_RESULT or NEEDS_REVIEW with clarification |
| schema-invalid model proposal | no handler executed | failed | not_run | NO_ENGINE_RESULT; ask clarification |
| valid schema, dependency unavailable | not admitted | passed | not_run | BLOCKED or NEEDS_REVIEW; no verified numeric claim |
| handler failed | failed | passed | not_run | BLOCKED |
| output schema failed | executed but output rejected | failed | not_run | BLOCKED |
| internal recomputation passed, oracle absent | executed | passed | not_run | INTERNAL_CROSS_CHECK_PASSED at most |
| oracle failed | executed | passed | failed | BLOCKED / NEEDS_REVIEW according to policy; never verified |
| oracle passed and all release gates pass | executed | passed | passed | ORACLE_VERIFIED_WITHIN_SCOPE |

The exact release choice for clarification may use the existing release_state vocabulary; do not introduce a new state such as `NEEDS_USER_INPUT` unless document 40 is formally revised.

---

## 7. Logging and privacy policy

Allowed telemetry:
- error code;
- stage;
- capability/schema version;
- field path from schema-owned names;
- retry advice;
- manifest digest prefix;
- correlation/run ID;
- body/input/output size bucket;
- latency bucket.

Do not log:
- raw invalid values;
- full learner question;
- raw capability payload;
- full text/audio/document;
- bearer tokens;
- provider prompts/responses;
- arbitrary exception messages.

Field path must not contain user-controlled dictionary keys unless sanitized against the schema. Use bounded JSON Pointer paths.

---

## 8. Test mapping

For each rule ID:
- at least one positive fixture;
- at least one negative fixture;
- boundary fixture where a bound exists;
- parity assertion between Pydantic model and JSON Schema;
- no handler invocation when input validation fails;
- exact stable error code and field path;
- no raw value in public error/telemetry;
- digest changes when rule/model/schema changes.

Specific pilot coverage:
- Physics: bool, string, null, NaN, negative time, t=0 null output, source grounding, unit dimension, exact formula IDs, D01 remains open.
- Base conversion: all 16 radix pairs, invalid digits, whitespace policy, bool/string radix, 4,096/4,097 boundary, decimal_text exactness, 4,933/16,384 output ceiling, round trip, no float.

---

## 9. Decisions and open questions

- CCM-D76: use existing document 40 QuantityEvidence and release vocabulary without renaming.
- CCM-D77: reuse document 32 Physics semantic/conversion IDs; add only ICT-specific base rules.
- CCM-D78: stable error codes use uppercase namespace values and JSON Pointer field paths.
- CCM-D79: learner correction is represented by user_action_required; retry_advice remains the existing automatic retry enum.
- CCM-D80: schema-invalid LLM proposal should trigger at most one bounded constrained retry, then clarification; never fallback to unverified numeric prose.
- CCM-D81: exact public HTTP error mapping remains limited to malformed/oversized/API-model errors; internal proposal errors remain lesson route outcomes.
- D01 physical magnitude bounds remain OPEN.
- ICT maximum output length values are mathematical ceilings; runtime byte/resource budgets remain UNMEASURED.

---

## 10. Exit state

| Area | Status |
|---|---|
| Existing QuantityEvidence contract | REUSED |
| Existing Physics semantic/conversion IDs | REUSED |
| Existing formula/assumption IDs | REUSED |
| New ICT rule IDs | PROPOSED |
| Existing ExecutionResult retry/status model | REUSED |
| Existing LearnerReleaseEnvelope states | REUSED |
| Stable error taxonomy | PROPOSED |
| HTTP vs internal route error distinction | SPECIFIED |
| Pydantic validators implemented | NO |
| Error codes implemented | NO |
| Tests added/run | NO |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. Pilot rule IDs and stable error mapping are specified without duplicating the existing QuantityEvidence, ExecutionResult or LearnerReleaseEnvelope contracts.

---

## References

1. [04 — Runtime Execution Contract](04-runtime-execution-contract.md).
2. [27 — Linear Kinematics Pydantic Contract](27-linear-kinematics-pydantic-contract.md).
3. [32 — Kinematics Unit Conversion & Semantic Rule Catalogue](32-kinematics-unit-and-semantic-rule-catalogue.md).
4. [40 — Canonical Linear Kinematics Contract Baseline](40-linear-kinematics-canonical-contract-baseline.md).
5. [121 — Canonical Typed Capability Schema Contract](121-canonical-typed-capability-schema-contract-and-preflight-design-batch118.md).
6. [130 — Two-Pilot CCM Records](130-two-pilot-canonical-capability-manifest-records-and-schema-adapter-design-batch127.md).
