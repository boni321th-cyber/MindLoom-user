# 166 — Pilot Adversarial Review: Physics Linear Kinematics & ICT Base Conversion (Batch 163)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 163 — two-pilot input/output/oracle/resource adversarial review  
**Document ID:** MINDLOOM-PILOT-ADVERSARIAL-166  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source audit and isolated runtime reproduction; no application tests or code changed  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No source, schema, tests, dependencies, SQL, merge or deployment changed.

---

## 0. Executive decision

The two proposed pilot capabilities have useful bounded behavior, but they are not ready for a typed CCM rollout.

**Physics linear_kinematics**
- Requires initial_velocity_m_s, acceleration_m_s2 and time_s.
- Rejects booleans, non-finite values and negative time.
- Uses float arithmetic and assumes constant acceleration in one dimension.
- Validator recomputes final velocity and displacement using the same equations, but does not verify average_velocity_m_s or all echoed metadata.
- No centralized Pydantic schema, unit conversion, magnitude cap, resource profile or independent reference corpus exists.

**ICT base_conversion**
- Supports only bases 2, 8, 10 and 16.
- Accepts 1–4096 ASCII digits after trimming whitespace; no sign syntax.
- Returns decimal as a Python integer and converted result as a string.
- A 4096-character hexadecimal input can create a decimal integer with approximately 4933 digits. Python 3.12's default integer-to-string conversion limit is 4300 digits; JSON serialization of the decimal integer can therefore raise ValueError.
- A separate Python 3.13.5 reproduction confirmed the failure using the same 4096-hex-digit boundary. The target Render runtime is configured as Python 3.12.0, whose documented default is also 4300.
- Even smaller large values exceed JavaScript's exact integer range (2^53−1), so the JSON number can lose precision in the browser.

The base-conversion serialization issue is a **source-level deterministic failure risk with isolated Python reproduction**. It has not been reproduced through the live API. No production claim is made.

---

## 1. Physics linear_kinematics — current contract

### 1.1 Input and behavior

Source: src/engines/physics_engine.py

Required fields:
- initial_velocity_m_s;
- acceleration_m_s2;
- time_s.

Current handler:
- converts each value using float();
- rejects booleans;
- rejects non-finite inputs;
- rejects time_s < 0;
- calculates final velocity v = u + a·t;
- calculates displacement s = u·t + 0.5·a·t²;
- calculates average_velocity_m_s as s/t when t is non-zero, otherwise null;
- returns the two equations and the assumption “Constant acceleration in one dimension.”

This is a forward calculator for three supplied values. It does not solve an arbitrary missing variable or general motion system.

### 1.2 Input contract gaps

- Numeric strings are accepted because the handler calls float(value).
- The handler has no explicit type model or JSON Schema.
- Unknown extra fields are ignored.
- There is no explicit maximum magnitude for velocity, acceleration or time.
- Units are implied by field names; no unit conversion or dimensional parser is used.
- There is no declared rounding/precision policy.
- There is no separate uncertainty/measurement precision model.

### 1.3 Validator behavior

EngineOutputValidator recomputes:
- final_velocity_m_s;
- displacement_m.

It uses the same formulas and float arithmetic as the handler. This is a second calculation path but not a strong independent oracle because it shares the same mathematical model, input interpretation and floating-point type.

It does not check:
- average_velocity_m_s;
- echoed input fields;
- equations array;
- assumption text;
- whether the output's narrative matches the inputs.

A manipulated or buggy average-velocity field could remain inconsistent while the two checked outputs pass.

### 1.4 Independent oracle design

Use a test-only exact/rational reference for integer and rational fixtures:
- parse rational input values without binary float;
- calculate v = u + a·t;
- calculate s = u·t + (a·t²)/2;
- independently calculate average velocity as (u+v)/2;
- compare s/t with (u+v)/2 for t > 0;
- use Decimal/high precision for non-terminating or decimal input fixtures.

Required vectors:
1. zero initial velocity, positive acceleration;
2. negative initial velocity with positive acceleration;
3. deceleration that reaches zero;
4. negative acceleration;
5. zero acceleration;
6. zero time and null average velocity;
7. very small and very large finite magnitudes;
8. cancellation-sensitive values;
9. boolean, null, missing, malformed and numeric-string inputs;
10. NaN/Infinity supplied internally;
11. overflow during derived result;
12. extra/unknown fields;
13. unit mismatch and unsupported unit labels;
14. inconsistent assumption text.

Do not use the validator's same float formulas as the only correctness evidence.

### 1.5 Resource/complexity assessment

The core calculation is O(1), but numeric magnitude and floating-point conditioning remain important.

Required caps/policies:
- maximum magnitude for each physical quantity;
- finite-only numeric grammar;
- explicit SI units or a typed Quantity model;
- maximum string length before numeric parsing;
- no unbounded arbitrary-precision conversion through float;
- exact tolerance policy per output field;
- explicit zero-time behavior;
- cancellation is not material for this O(1) handler, but API/request deadlines still apply.

No resource profile is currently measured.

---

## 2. ICT base_conversion — current contract

### 2.1 Input and behavior

Source: src/engines/ict_engine.py

Required fields:
- value;
- source_base;
- target_base.

Current handler:
- converts value/source_base/target_base to strings and strips whitespace;
- rejects empty value and values longer than 4096 characters;
- supports only source/target bases 2, 8, 10 and 16;
- accepts ASCII digit patterns for the selected source base;
- parses the value using int(raw, source_base);
- rejects negative values because sign syntax is not in the allowed regex;
- converts the integer to the target base with repeated divmod;
- returns decimal as a Python int and result as an uppercase string.

Semantics:
- leading zeros are accepted;
- hexadecimal letters may be upper- or lowercase;
- output digits are uppercase;
- plus/minus signs are rejected;
- Unicode numerals are rejected by the ASCII regex;
- supported bases are exactly 2, 8, 10 and 16, not the full 2–36 range.

### 2.2 Confirmed serialization risk

The handler accepts up to 4096 hexadecimal digits. A 4096-digit hexadecimal integer contains 16384 bits and has approximately 4933 decimal digits.

The Render blueprint sets PYTHON_VERSION=3.12.0. Python 3.12 documentation states that the default sys.int_info.default_max_str_digits is 4300 and that converting an integer to a decimal string can raise ValueError when the limit is exceeded. The JSON encoder must serialize a Python int as a JSON number, which requires decimal text.

An isolated Python reproduction in this research environment (Python 3.13.5, default limit 4300) showed:
- int("F" * 4096, 16) succeeds;
- the integer has 16384 bits and approximately 4933 decimal digits;
- json.dumps({"decimal": value}) raises ValueError: Exceeds the limit (4300 digits) for integer string conversion.

The same 4300 default is documented for Python 3.12. This establishes a source-level failure risk for a handler-accepted boundary input; API serialization has not been exercised in production.

### 2.3 Cross-language precision risk

RFC 8259 notes that exact JSON integer interoperability is generally reliable only within the range [-(2^53)+1, (2^53)-1] for IEEE-754 binary64 consumers.

The current decimal field is a JSON number. JavaScript clients can lose exact integer precision well below the 4096-digit boundary.

The converted result string is exact text, but the decimal field can be rounded or fail serialization.

### 2.4 Validator is not an independent oracle

EngineOutputValidator recomputes base conversion using Python int() and repeated divmod(), the same core primitives as the handler. It checks the decimal and result fields, but:
- it shares the same large-integer conversion semantics;
- it does not independently validate the handler's 4096-character limit;
- it does not guarantee the response can be serialized as JSON;
- it does not protect JavaScript from unsafe integer precision;
- it does not prove correctness using a distinct digit-array implementation.

This is common-mode recomputation, not a fully independent oracle.

### 2.5 Independent oracle design

Implement a test-only digit-array conversion oracle that does not call Python int(raw, base), format(), bin(), oct(), hex() or the production handler.

For each input digit:
- map the digit to an integer;
- update a base-agnostic digit array using multiply-add;
- convert the intermediate representation to the target base using a separate long-division algorithm;
- preserve exact strings throughout.

Required vectors:
1. zero in each supported base;
2. leading zeros;
3. upper/lowercase hexadecimal;
4. maximum digit in each base;
5. invalid digit for each base;
6. empty/whitespace-only input;
7. source/target base outside {2,8,10,16};
8. boolean/null/object/array payload values;
9. signed input rejection;
10. Unicode numeral rejection;
11. 2→8, 2→16, 8→2, 10→2, 16→2;
12. round-trip conversion across all supported bases;
13. 2^53−1, 2^53, 2^53+1 exactness;
14. 4095, 4096 and 4097-character boundaries;
15. 4096 hexadecimal digits;
16. maximum output byte count;
17. JSON serialization and JavaScript parse round-trip.

### 2.6 Output contract recommendation

Do not return a large integer as a JSON number.

The eventual typed output should represent exact values as strings, for example:
- decimal_value: string;
- converted_value: string;
- source_base: integer;
- target_base: integer.

If compatibility requires the current decimal numeric field, introduce a versioned response contract and a deprecation path. Do not silently change output shape in the pilot.

Do not globally disable or raise Python's integer-string limit to work around this handler. That weakens a process-wide denial-of-service safeguard and does not solve JavaScript precision loss.

### 2.7 Resource/complexity assessment

The current algorithm has:
- input cap 4096 characters;
- output expansion up to 16384 characters for 4096 hex digits converted to binary;
- arbitrary-precision integer parsing;
- repeated big-integer divmod for target conversion;
- potential decimal JSON serialization failure.

Required caps/policies:
- keep a finite input digit cap;
- define maximum output bytes, not only input characters;
- exact string-based output;
- bounded response body;
- reject unsupported base values before parsing;
- benchmark cold/warm conversion at 1, 64, 256, 1024 and maximum digits;
- test JSON serialization and frontend exactness;
- do not disable sys.int_max_str_digits globally.

---

## 3. Pilot schema acceptance

### Physics input model

- strict numeric types; decide whether numeric strings are rejected;
- reject bool, NaN and Infinity;
- SI unit contract explicit;
- magnitude bounds;
- required fields and extra-field policy;
- output model includes nullable average velocity;
- formula/assumption fields constrained;
- output tolerances documented.

### ICT input model

- value is a bounded ASCII string;
- source_base and target_base are strict integers in {2,8,10,16};
- sign policy explicit;
- whitespace/leading-zero policy explicit;
- output exact values are strings;
- output byte limit enforced;
- decimal JSON number removed only through versioned schema migration;
- large-integer serialization and JS precision tests required.

---

## 4. PR-0 and implementation gate

These two capabilities are proposed pilots in architecture documents 134–139. That package records:
- Pydantic models not implemented;
- dependency lock absent;
- independent pilot oracles not built;
- resource profiles unmeasured;
- explicit-subject routing not approved;
- PR-0 blocked;
- owner approvals none recorded;
- implementation approval not granted.

This research does not override that gate.

No source edit, test, schema migration, route change, validator change, dependency addition or deployment should begin until explicit owner approval and required subject-matter sign-off are recorded.

---

## 5. Evidence and references

- src/engines/physics_engine.py
- src/engines/ict_engine.py
- src/engines/output_validator.py
- src/engines/demand_driven_subject_engine.py
- src/engines/capability_catalog.py
- tests/test_subject_engine_capability_matrix.py
- tests/test_engine_input_contracts.py
- tests/test_subject_engine_batch.py
- render.yaml
- architecture/134–139

Python 3.12 documents the default integer-to-string conversion limit as 4300 digits and explains that conversion of large integers to decimal text can raise ValueError: https://docs.python.org/3.12/library/stdtypes.html

RFC 8259 documents the interoperability precision boundary for IEEE-754 binary64 JSON consumers: https://www.rfc-editor.org/rfc/rfc8259.html

**Final status: IN_RESEARCH / DRAFT.** Base conversion has a reproducible serialization-risk boundary and a cross-language precision flaw. Linear kinematics has a narrow deterministic implementation but incomplete typed and independent validation. Both remain blocked from CCM implementation by PR-0 approval.
