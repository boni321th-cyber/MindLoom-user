# 167 — Pilot Oracle Vector Catalogue and Serialization Acceptance (Batch 164)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 164 — exact pilot fixtures and acceptance-vector design  
**Document ID:** MINDLOOM-PILOT-ORACLE-VECTORS-167  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — expected-value catalogue only; no tests implemented or executed  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parents:** architecture/161, 164, 165, 166  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No application source, test, schema, dependency, CI or deployment changed.

---

## 0. Decision

The two proposed pilot capabilities need deterministic fixture vectors before any Pydantic model or CCM implementation.

- Physics linear_kinematics should use exact rational fixtures as the independent reference for simple values and explicit tolerance policy for floating-point cases.
- ICT base_conversion should use a separate digit-array oracle and exact string equality. Do not use Python int()/format() as the sole oracle.
- The large-hex JSON serialization case must be part of the first regression suite.
- The pilot tests must run under the target Python 3.12 configuration without raising or disabling the process-wide integer-string conversion limit.
- These vectors are a proposed test corpus, not evidence that the current code passes.

---

## 1. Physics linear_kinematics — exact reference vectors

For constant acceleration in one dimension:

- v = u + a·t
- s = u·t + (a·t²)/2
- average velocity = (u+v)/2 = s/t when t > 0

The independent test oracle should use Fraction for rational fixtures, not the production float formulas.

| ID | u (m/s) | a (m/s²) | t (s) | Expected final v (m/s) | Expected displacement s (m) | Expected average velocity (m/s) |
|---|---:|---:|---:|---:|---:|---:|
| K01 | 2 | 3 | 4 | 14 | 32 | 8 |
| K02 | 0 | 10 | 2 | 20 | 20 | 10 |
| K03 | 10 | -2 | 3 | 4 | 21 | 7 |
| K04 | -5 | 1 | 5 | 0 | -25/2 | -5/2 |
| K05 | 5 | -5 | 2 | -5 | 0 | 0 |
| K06 | 2 | 0 | 4 | 2 | 8 | 2 |
| K07 | 5 | 3 | 0 | 5 | 0 | null |
| K08 | 1/3 | 2/7 | 3/5 | 53/105 | 44/175 | 44/105 |

K08 must be represented exactly in the test oracle. The production float result may be compared to the rational result only after the tolerance policy is approved.

### 1.1 Metamorphic invariants

- For t > 0, s/t must equal (u+v)/2 within the documented tolerance.
- If a = 0, v = u and s = u·t.
- If t = 0, v = u, s = 0 and average velocity is null under the current contract.
- Doubling u, a and t scales v by 2 and s by 4; this follows the equations and can detect inconsistent field usage.
- If u = -a·t, final velocity is zero.
- Changing only the sign of u does not permit the engine to change the stated constant-acceleration assumption.

### 1.2 Invalid and adversarial input vectors

| ID | Input condition | Required result |
|---|---|---|
| KI01 | Missing initial_velocity_m_s | Explicit schema/input error |
| KI02 | Missing acceleration_m_s2 | Explicit schema/input error |
| KI03 | Missing time_s | Explicit schema/input error |
| KI04 | Boolean in any numeric field | Reject; booleans are not measurements |
| KI05 | NaN or positive/negative Infinity | Reject |
| KI06 | Negative time | Reject under current contract |
| KI07 | Malformed numeric string | Reject if strict numeric schema is approved |
| KI08 | Numeric string such as "2" | Current handler accepts; pilot schema must explicitly decide whether to reject |
| KI09 | Extremely large finite values causing derived overflow | Reject with stable error, not non-finite output |
| KI10 | Extra unknown fields | Reject or explicitly ignore by schema policy; never accidental |
| KI11 | t = 0 | Average velocity must be null, not NaN/Infinity |
| KI12 | Cancellation-sensitive large values | Compare against high-precision reference |
| KI13 | Unit labels inconsistent with SI field names | Reject unless a typed unit conversion contract is approved |
| KI14 | Output has correct v/s but wrong average_velocity | Validator must block |

### 1.3 Acceptance criteria

- exact Fraction oracle vectors K01–K08;
- float conversion tolerance recorded per field and magnitude range;
- all invalid vectors return stable structured errors;
- output validator checks every numeric output, including average velocity;
- no hidden unit conversion or default constant;
- API-level tests prove the same behavior through the actual lesson route;
- resource profile records cold/warm wall time and peak RSS even though the handler is O(1).

---

## 2. ICT base_conversion — exact reference vectors

Supported bases in the current implementation are 2, 8, 10 and 16 only.

The independent test oracle should use a digit-array multiply-add and long-division implementation. It must not call Python int(raw, base), format(), bin(), oct(), hex() or the production handler.

| ID | Input value | Source base | Target base | Expected output string |
|---|---|---:|---:|---|
| B01 | 0 | 2 | 16 | 0 |
| B02 | 0 | 8 | 2 | 0 |
| B03 | 000101101 | 2 | 10 | 45 |
| B04 | 7F | 16 | 2 | 1111111 |
| B05 | 11111111 | 2 | 16 | FF |
| B06 | 377 | 8 | 16 | FF |
| B07 | 255 | 10 | 16 | FF |
| B08 | FFFFFFFF | 16 | 10 | 4294967295 |
| B09 | ffffffff | 16 | 10 | 4294967295 |
| B10 | 1FFFFFFFFFFFFF | 16 | 10 | 9007199254740991 |
| B11 | 20000000000000 | 16 | 10 | 9007199254740992 |
| B12 | 20000000000001 | 16 | 10 | 9007199254740993 |

B10–B12 establish the JavaScript exact-integer boundary:
- 2^53−1 = 9007199254740991;
- 2^53 = 9007199254740992;
- 2^53+1 = 9007199254740993.

The decimal output must remain exact text. A JavaScript client must not receive these values as a JSON number.

### 2.1 Large-input serialization vectors

| ID | Input | Expected behavior |
|---|---|---|
| BL01 | 4095 hex digits, all F, target base 10 | Return exact decimal string; bounded response |
| BL02 | 4096 hex digits, all F, target base 10 | Return exact decimal string; JSON serialization must succeed |
| BL03 | 4096 hex digits, all F, target base 2 | Exact binary result length 16384; enforce output byte cap |
| BL04 | 4097 hex digits | Reject before integer conversion |
| BL05 | 4096 decimal digits | Accept only if schema and Python limit allow; preserve exact string |
| BL06 | JSON serialization of decimal output above 4300 digits | Must succeed because output is a string, not a Python int |
| BL07 | JavaScript parse of B10–B12 | Exact equality of decimal strings |
| BL08 | Response body size at maximum output | Within explicit API response limit |

The current code returns a Python int in the decimal field. BL02 is a known failure-risk boundary: the accepted input can produce approximately 4933 decimal digits, above Python 3.12's default 4300 integer-to-string limit.

### 2.2 Invalid and adversarial input vectors

| ID | Input condition | Required result |
|---|---|---|
| BI01 | Empty value | Reject |
| BI02 | Whitespace-only value | Reject |
| BI03 | Invalid binary digit, e.g. 102 | Reject |
| BI04 | Invalid octal digit, e.g. 8 | Reject |
| BI05 | Invalid hexadecimal character | Reject |
| BI06 | Source base 3 or target base 36 | Reject under current four-base contract |
| BI07 | Negative sign | Reject under current sign policy |
| BI08 | Leading plus sign | Reject under current sign policy |
| BI09 | Full-width/Arabic-Indic numeral | Reject under current ASCII-only grammar unless explicitly broadened |
| BI10 | Boolean/object/array as value | Reject; do not stringify arbitrary objects |
| BI11 | Float 1.0 as value | Reject; input must be an exact string |
| BI12 | Non-integer source_base/target_base | Reject |
| BI13 | Extra fields | Apply explicit strict-schema policy |
| BI14 | Leading zeros | Accept and normalize output |
| BI15 | Mixed-case hexadecimal | Accept and normalize output uppercase |
| BI16 | Embedded whitespace | Reject or normalize only outer whitespace by explicit policy |

### 2.3 Output schema acceptance

Recommended versioned output fields:
- decimal_value: exact decimal string;
- converted_value: exact target-base string;
- source_base: integer;
- target_base: integer;
- output_digit_count: integer;
- schema_version: string.

Do not preserve a large Python integer in a JSON number field. If a decimal numeric field must remain for backward compatibility, add a new exact string field, deprecate the numeric field and define the compatibility window.

The decimal string itself must be produced without relying on Python str(huge_int) beyond the interpreter's configured digit limit. Use a bounded digit-array decimal conversion or a deliberately smaller input limit justified by a measured requirement. Do not globally set PYTHONINTMAXSTRDIGITS=0.

---

## 3. Oracle implementation independence

### 3.1 Kinematics

The test oracle should:
- parse rational strings into Fraction;
- calculate expected v and s independently;
- calculate average velocity from (u+v)/2, not s/t alone;
- compare the production float output to exact rational values;
- separately test the identity s/t = (u+v)/2.

Do not import PhysicsEngine or EngineOutputValidator in the oracle module.

### 3.2 Base conversion

The test oracle should:
- parse source digits into a custom arbitrary-precision digit array;
- perform multiply-add in the source base;
- convert to target digits using repeated long division on the array;
- return exact strings;
- independently verify round-trip equality.

Do not use Python's built-in int conversion in the oracle; otherwise the handler and oracle share the same conversion primitive and can share bugs.

---

## 4. Required CI test groups

1. Unit tests for pure oracle functions.
2. Property tests for all four supported bases and random bounded values.
3. Boundary tests at 4095/4096/4097 input characters.
4. JSON serialization tests under Python 3.12 with default int_max_str_digits.
5. JavaScript exact-string round-trip tests for values around 2^53.
6. API integration tests proving the actual response is serializable and bounded.
7. EngineOutputValidator tests for every output field.
8. Route tests through QuestionRouter → TaskPlanner → ExecutionOrchestrator → validator.
9. Explicit-subject API tests, because current UI selection may choose domain_query instead of the deterministic capability.
10. Resource tests at maximum accepted input size.

No test in this document has been implemented or run.

---

## 5. Source and standards references

- Current handler: src/engines/physics_engine.py and src/engines/ict_engine.py.
- Current validator: src/engines/output_validator.py.
- Current deployment Python declaration: render.yaml sets Python 3.12.0.
- Python 3.12 integer-string conversion limit: https://docs.python.org/3.12/library/stdtypes.html
- JSON number interoperability and exact integer range: https://www.rfc-editor.org/rfc/rfc8259.html

Python documents a default integer-to-string conversion limit of 4300 digits. RFC 8259 notes exact interoperability for IEEE-754 binary64 integers only within [-(2^53)+1, (2^53)-1].

**Final status: IN_RESEARCH / DRAFT.** The vectors are ready for review, not execution. Implementation remains blocked by the PR-0 owner approval and subject-matter review gates.
