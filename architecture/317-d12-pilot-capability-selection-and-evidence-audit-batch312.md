# D-12 Pilot Capability Selection Audit: Physics linear_kinematics and ICT base_conversion — Batch 312

**Document ID:** MINDLOOM-ARCH-317  
**Research batch:** 312  
**Status:** IN_RESEARCH / DRAFT — pilot evidence audit; no pilot activation or schema changes  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 207, 208, 238, 266, 302, 305–311

---

## 1. Executive result

The two selected pilots are small, deterministic and have low external dependency weight, but they exercise different policy classes and expose different contract risks.

### Physics — linear_kinematics
- Disposition in Document 207: STRUCTURED_INPUT_ONLY (SIO).
- Router currently exposes it for LLM extraction from free-text questions.
- Handler validates finite numeric inputs, rejects bools, requires time >= 0 and checks derived values are finite.
- Output validator recomputes final velocity and displacement using a separate formula path.
- The recomputation is not an independent external oracle and does not prove units/physical interpretation.
- Current tests prove execution and a validator formula comparison, but the 55-case matrix itself asserts success shape, not expected numerical output.

### ICT — base_conversion
- Disposition in Document 207: LLM_SELECTABLE (LS).
- Router currently exposes it and checks required fields/value grounding.
- Handler accepts only bases 2, 8, 10 and 16; limits input digits to 4,096; rejects negative values; uses Python arbitrary-precision integers and repeated divmod.
- Output validator recomputes decimal value and target digits.
- The decimal output is a Python arbitrary-precision integer, which may exceed JavaScript's exact integer range and the JCS IEEE-754 number domain. The 4,096-character input cap permits values far above 2^53-1.
- Existing tests check successful execution and one output-validator vector, but no cross-language BigInt oracle or large-number serialization contract is present.

**D-12 conclusion:** retain the proposed pair for report-only pilot evidence, but do not expose either as a production pilot until D-01/D-05/D-06/D-09/D-10/D-11 dependencies are resolved. The physics pilot must use a typed structured-input route; ICT can be LLM-selectable only after strict schema validation and exact output serialization are defined. D-12 remains PENDING.

## 2. Source snapshot and files

Main branch verified at:
- commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

Inspected:
- src/engines/physics_engine.py — blob SHA 532ac1668edc4c65babfef0f270a6125536a85d2;
- src/engines/ict_engine.py — blob SHA 1beb39a7851f794cff321f6fb0410d99ac65f372;
- src/engines/output_validator.py — blob SHA 8801dbb55406bb51b5f92f52933346db778960a6;
- src/engines/demand_driven_subject_engine.py — blob SHA c7c86332a13e3eae19970c10f346ea555f179b51;
- tests/test_subject_engine_capability_matrix.py — blob SHA cb4f2c9dfeade61b1159cb5dc80d9a144aadb279;
- tests/test_output_validator.py — blob SHA 449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44;
- Document 207 — routing disposition register.

No test or handler was executed during this audit.

## 3. Physics linear_kinematics source contract

### 3.1 Inputs and implementation

Required fields:
- initial_velocity_m_s;
- acceleration_m_s2;
- time_s.

The handler:
- rejects bool values;
- converts inputs to float;
- requires all three values to be finite;
- requires time >= 0;
- computes v = u + a*t;
- computes s = u*t + 0.5*a*t*t;
- rejects non-finite derived velocity/displacement;
- computes average_velocity = displacement/time, or null when time is zero;
- returns equations and the assumption "Constant acceleration in one dimension."

No external scientific library is imported for this capability. The handler is pure Python math, but this does not establish measured resource bounds.

### 3.2 Domain boundary

The field names encode SI units but there is no unit-aware input model. The engine cannot determine whether a learner supplied km/h while labeling it m/s.

The model assumes:
- one-dimensional motion;
- constant acceleration;
- compatible SI units;
- time is non-negative.

Negative initial velocity and negative acceleration are valid signed values under a one-dimensional coordinate convention. The handler does not specify a coordinate orientation beyond its formula.

### 3.3 Edge cases

Required future fixtures:
- t=0: displacement=0, final velocity=u, average velocity=null;
- a=0: constant velocity;
- u=0: rest start;
- negative u and/or negative a;
- very small finite values;
- large finite values where multiplication overflows;
- bool input;
- NaN/Infinity;
- missing field;
- string numeric input;
- incompatible unit claims;
- repeated/ambiguous numeric literals in natural language.

The model router's numeric grounding proves a literal number occurs in the question. It does not prove that the number was assigned to the correct physical field or that the stated unit matches the field unit.

## 4. Physics validator and test evidence

EngineOutputValidator recomputes:
- final_velocity_m_s = u + a*t;
- displacement_m = u*t + 0.5*a*t*t.

It compares both fields with rel_tol=1e-9 and abs_tol=1e-9.

This is a separate code path in the same repository, not an independent oracle receipt. It has no pinned external implementation/version or independent test environment.

Existing evidence:
- test_subject_engine_capability_matrix.py includes physics linear_kinematics with u=2, a=3, t=4, but its helper checks only successful execution, subject, status and result.ok.
- test_output_validator.py includes u=4, a=3, t=5 and expects v=19, s=57.5; it also checks a deliberately wrong velocity is blocked.
- an orchestrator integration test checks that the validator's kinematics_recomputed check appears.

Missing:
- exact expected output assertion in the 55-case capability matrix;
- exact Fraction-based or external symbolic oracle;
- unit mismatch and sign-convention tests;
- boundary/overflow/float tolerance tests;
- strict schema validation;
- explicit assurance receipt.

## 5. ICT base_conversion source contract

### 5.1 Inputs and implementation

Required fields:
- value;
- source_base;
- target_base.

The handler:
- converts values to strings and trims them;
- requires non-empty value text of at most 4,096 characters;
- accepts source and target bases only in {2, 8, 10, 16};
- validates digits using a base-specific regular expression;
- parses with Python int(raw, source_base);
- rejects negative values;
- converts using repeated divmod and digits 0–9/A–F;
- returns decimal integer, converted result string, source_base and target_base.

The implementation uses only Python standard-library facilities (int, re, divmod); no scientific dependency is required.

### 5.2 Exactness and interoperability

Python integers are arbitrary precision. The output decimal field is an integer, not a string.

The current 4,096-character input limit permits values far above JavaScript's maximum exactly representable integer (2^53-1). A JavaScript/TypeScript client may round such a JSON number when parsing it. RFC 8785 JCS also restricts JSON numbers to IEEE-754 binary64-compatible values.

Therefore the current output shape cannot safely promise exact cross-language integer preservation for the full accepted input range.

Required owner/schema choice:
- either constrain the input magnitude so decimal output remains within the agreed interoperable safe integer range;
- or serialize the exact decimal value as a string (and define the output schema/client type accordingly);
- or use a structured exact-integer representation with explicit grammar.

Do not rely on a JavaScript number to preserve an arbitrary 4,096-digit integer.

### 5.3 Input normalization and ambiguity

The handler stringifies values and bases, so a Python integer or string may both be accepted. The router expects a grounded structured payload; the handler itself does not require source_base and target_base to be JSON integers specifically.

The schema must decide:
- whether value is string-only;
- whether bases are integers or enumerated strings;
- whether lowercase/uppercase hex digits are accepted;
- whether whitespace is trimmed or rejected;
- whether leading zeros are preserved or normalized;
- whether signs are always rejected;
- exact maximum digit count and output size.

The current code trims the value and accepts uppercase/lowercase hexadecimal digits, rejects signs and spaces within the digits, and normalizes output digits to uppercase.

## 6. ICT validator and test evidence

EngineOutputValidator:
- parses the input value using int(str(value), source_base);
- converts to target base using its own repeated-divmod loop;
- checks payload.decimal and payload.result against the recomputed values.

This is a second implementation path but still in the same repository and same Python runtime. It is not a cross-language oracle receipt.

Existing tests:
- test_subject_engine_capability_matrix.py includes value="101101", source_base=2, target_base=10, but asserts only successful execution;
- test_output_validator.py checks value="101101", source_base=2, target_base=16 and expects decimal=45, result="2D";
- no direct EngineOutputValidator/ExecutionOrchestrator integration test for base_conversion was found.

Missing:
- cross-language BigInt oracle;
- large input/output round-trip;
- exact decimal string/number decision;
- all base pair combinations;
- invalid digit, invalid base, empty input, leading zeros and negative sign vectors;
- 4,096-character boundary and output-size behavior;
- schema validation and serialization round-trip.

## 7. Pilot comparison

| Dimension | Physics linear_kinematics | ICT base_conversion |
|---|---|---|
| D-09 disposition | SIO | LS |
| Router exposure | yes | yes |
| External dependency | none | none |
| Input shape | 3 numeric values | value + source/target base |
| Main algorithm | two elementary formulas | arbitrary-precision integer conversion |
| Existing output recomputation | yes | yes |
| Independent external oracle | absent | absent |
| Direct matrix case | yes, success-only assertion | yes, success-only assertion |
| Validator exact-output case | yes | yes |
| Cross-language numeric risk | finite floats/tolerance | large exact integer risk |
| Required typed schema | yes | yes, despite LS extraction |
| Runtime budget | unmeasured | unmeasured |

The pair provides useful contrast: physics tests numeric units/assumptions and formula verification; ICT tests exact integer representation and cross-language serialization.

## 8. D-09 and D-12 policy interaction

Document 207 classifies:
- linear_kinematics as SIO;
- base_conversion as LS.

Therefore:
- linear_kinematics should be piloted through a typed form/validated structured input, not directly selectable from unstructured LLM extraction, unless the owner revises D-09;
- base_conversion may be selected from a learner question only when value/source_base/target_base are explicit and the resulting payload passes a strict schema;
- router's current free-text exposure of linear_kinematics is inconsistent with the proposed SIO definition (Batch 309);
- both still require pre-execution admission (D-11) and post-execution validation (D-10).

## 9. Proposed report-only pilot evidence protocol

For each pilot, collect a versioned evidence receipt containing:
- canonical capability identity (D-03 pending);
- subject registry version (D-04 pending);
- route disposition and schema refs;
- handler source blob SHA;
- exact input/output schema digests;
- input/output canonical digests;
- independent oracle name/version and environment;
- exact fixture ID and source;
- expected/actual values and tolerances;
- units and assumptions;
- edge-case coverage;
- measured CPU/wall/RSS/output bytes;
- dependency readiness;
- validator status;
- assurance status distinct from display status.

### Physics oracle plan
- use exact rational fixtures (Fraction or a separately maintained symbolic oracle) for rational inputs;
- compare v and s against exact results before float conversion;
- add independent hand-calculated edge vectors;
- test t=0, negative signed values, a=0, overflow and tolerance boundaries;
- keep units/constant-acceleration assumptions explicit.

### ICT oracle plan
- use JavaScript BigInt in a separate test/runtime as an independent cross-language oracle;
- test all 16 source/target base pairs;
- compare normalized target digits and exact decimal strings;
- test large values around 2^53-1 and beyond;
- reject unsupported characters/signs/bases and verify exact output byte representation;
- decide string versus safe-integer output before freezing schema.

This protocol is report-only. It does not expose either capability to additional learners.

## 10. Rollout and safety gates

1. Freeze pilot schema and identity after D-01/D-03/D-05/D-06 decisions.
2. Keep current runtime unchanged.
3. Generate report-only input/output schema and oracle evidence from source-bound fixtures.
4. Run independent oracle comparisons in isolated CI.
5. Measure actual runtime cost without production routing.
6. Shadow-compare current handler outputs and pilot contracts.
7. Require separate approval before canary or learner-facing use.
8. Preserve rollback and capability kill-switch semantics.
9. Do not add dependencies unless the chosen oracle/validator cannot be implemented with already approved tooling.

## 11. Findings

- PILOT001 — Physics linear_kinematics is SIO but is exposed through the free-text QuestionRouter contract.
- PILOT002 — Physics handler validates finite values and t>=0, but no unit-aware schema exists.
- PILOT003 — Physics validator recomputation is a same-repository formula check, not an independent external oracle.
- PILOT004 — Physics matrix test checks execution success, not expected numerical output.
- PILOT005 — ICT base_conversion accepts up to 4,096 digits and returns arbitrary-precision decimal as JSON integer.
- PILOT006 — ICT decimal output can exceed JavaScript/JCS interoperable number range and requires a string/safe-range decision.
- PILOT007 — ICT validator uses a second Python conversion path, not an independent cross-language oracle.
- PILOT008 — ICT tests cover one small example and no large-number/round-trip/cross-language vectors.
- PILOT009 — Both pilots lack typed input/output model references in CapabilitySpec.
- PILOT010 — Neither pilot has measured CPU/RSS/wall/output resource budgets.
- PILOT011 — The selected pair is suitable for a report-only evidence pilot, but not yet for a production pilot.

## 12. Current status

- D-12: PENDING — pilot pair remains the recommended default; evidence and schema gaps must be resolved first.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- Pilot activation: NOT AUTHORIZED.
- No schemas, tests, oracle dependencies, code, route, API, source, merge or deployment changes.

## 13. Next batch

**Batch 313 — D-13 Rollout Sequence Audit: Report-Only, Shadow Schema, Shadow Routing, Canary and Rollback Gates.**

- Reconcile the rollout sequence with the current CI/deployment trust boundaries.
- Define measurable exit criteria for each stage and rollback triggers.
- Separate a successful parser report from permission to alter learner-facing routing.
- Documentation-only; no workflow, deployment, route, CI or source changes.
