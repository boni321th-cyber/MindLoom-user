# 131 — Two-Pilot Source-to-Schema Acceptance Fixtures & Cross-Language Digest Vectors (Batch 128)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 128 — Pilot acceptance corpus and digest interoperability  
**Document ID:** MINDLOOM-PILOT-ACCEPTANCE-DIGEST-VECTORS-131  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — deterministic fixture specification; no tests implemented or run  
**Parents:** 121–130  
**Scope:** define positive/negative/boundary fixtures for both pilot CCM records, exact expected outputs, independent oracle requirements and cross-language RFC 8785 canonical digest vectors.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The two pilot schemas now have a testable acceptance corpus specification.

- Physics fixtures test dimensional semantics, signed values, zero time and nullable average velocity.
- Base conversion fixtures test all 16 base pairs, invalid digit grammar, exact arbitrary-precision output and the v1 integer → v2 decimal-string adapter.
- Manifest/payload hashing has seven deterministic canonicalization vectors, including Bengali Unicode, large integers encoded as strings, null, negative zero and exponent formatting.
- Golden digests below are SHA-256 of the exact canonical UTF-8 JSON strings shown. They are interoperability fixtures, not proof that a JCS library has been implemented.

No tests were implemented or executed. No CCM schema files were generated.

---

## 1. Physics pilot — fixture corpus

Capability: `physics:linear_kinematics`  
Input schema: `mindloom.physics.linear_kinematics.input.v1`  
Output schema: `mindloom.physics.linear_kinematics.output.v1`

### 1.1 Positive reference fixtures

| Case ID | Input | Expected output invariants |
|---|---|---|
| KIN-001 constant acceleration | u=4 m/s, a=3 m/s², t=5 s | v=19 m/s; s=57.5 m; average=11.5 m/s |
| KIN-002 zero time | u=7 m/s, a=-2 m/s², t=0 s | v=7 m/s; s=0 m; average_velocity=null |
| KIN-003 negative initial velocity | u=-5 m/s, a=2 m/s², t=3 s | v=1 m/s; s=-6 m; average=-2 m/s |
| KIN-004 zero acceleration | u=12 m/s, a=0 m/s², t=4 s | v=12 m/s; s=48 m; average=12 m/s |
| KIN-005 deceleration | u=20 m/s, a=-4 m/s², t=3 s | v=8 m/s; s=42 m; average=14 m/s |

Expected calculations:
- (v = u + at)
- (s = ut + \frac{1}{2}at^2)
- average velocity = (s/t) only when (t>0).

For KIN-003, displacement is signed and may be negative. Do not impose `displacement_m >= 0`.

### 1.2 Invalid input fixtures

| Case ID | Input mutation | Expected outcome |
|---|---|---|
| KIN-101 missing time | omit time_s | MISSING_FIELD |
| KIN-102 unknown key | add `velocity` | UNKNOWN_FIELD |
| KIN-103 bool velocity | initial_velocity_m_s=true | TYPE_MISMATCH |
| KIN-104 numeric string | initial_velocity_m_s="4" | TYPE_MISMATCH |
| KIN-105 null acceleration | acceleration_m_s2=null | NULL_NOT_ALLOWED |
| KIN-106 negative time | time_s=-0.1 | VALUE_OUT_OF_RANGE |
| KIN-107 non-finite | NaN/Infinity token | NONSTANDARD_JSON_NUMBER at parser boundary |
| KIN-108 overflow output | extreme finite values yielding non-finite derived value | block before successful release |
| KIN-109 unit mismatch | payload says initial velocity 4 km/h but raw value is sent as 4 m/s | DIMENSION/UNIT_NORMALIZATION_MISMATCH |
| KIN-110 source not grounded | model inserts t=9 when question states t=5 | SOURCE_GROUNDING_FAILED |

### 1.3 Nullable output fixtures

- t=0 requires `average_velocity_m_s: null`.
- t=0 requires `displacement_m: 0`.
- t>0 requires finite numeric average velocity.
- Missing average_velocity_m_s is not equivalent to null.
- Null at t>0 must fail output schema.
- A non-finite numeric output must fail even if the handler returned `ok: true`.

### 1.4 Independent oracle design

Do not use the production handler as its own oracle.

Reference implementation:
- represent fixture inputs as rational values where possible;
- compute final velocity and displacement using independent Fraction arithmetic;
- convert to floating output only at the final comparison boundary;
- use a separately documented tolerance based on the output precision contract;
- verify dimensional consistency and sign behavior;
- include metamorphic properties:
  - doubling u and a with fixed t doubles v and s;
  - t=0 gives s=0 and average=null;
  - for a=0, s=u×t;
  - reversing all velocity/acceleration signs reverses v and s.

The existing EngineOutputValidator recomputation is a separate check but is not counted as an independent oracle until the oracle corpus is implemented and reviewed.

---

## 2. Base conversion pilot — fixture corpus

Capability: `ict:base_conversion`  
Input schema: `mindloom.ict.base_conversion.input.v1`  
Output schema proposal: `mindloom.ict.base_conversion.output.v2`

### 2.1 Positive reference fixtures

| Case ID | Input | Expected v2 output |
|---|---|---|
| BASE-001 binary→hex | value="1011", source=2, target=16 | decimal_text="11", result="B" |
| BASE-002 hex→binary | value="7F", source=16, target=2 | decimal_text="127", result="1111111" |
| BASE-003 octal→decimal | value="17", source=8, target=10 | decimal_text="15", result="15" |
| BASE-004 decimal→binary | value="255", source=10, target=2 | decimal_text="255", result="11111111" |
| BASE-005 hex lower-case | value="ff", source=16, target=10 | decimal_text="255", result="255" |
| BASE-006 leading zeros | value="0000", source=8, target=10 | decimal_text="0", result="0" |
| BASE-007 same-base canonical | value="00aF", source=16, target=16 | decimal_text="175", result="AF" |
| BASE-008 zero | value="0", source=2, target=16 | decimal_text="0", result="0" |

### 2.2 Complete base-pair coverage

There are 4 allowed source bases × 4 allowed target bases = 16 combinations.

For each source/target pair, test:
- zero;
- one;
- maximum single digit;
- a multi-digit fixture;
- leading zeros;
- a high-bit fixture;
- round trip back to original base.

The test oracle must be independent of the production `int(value, base)` + `format(...)` path. Use a digit-by-digit accumulator and a separately implemented target-base encoder.

### 2.3 Invalid input fixtures

| Case ID | Input mutation | Expected outcome |
|---|---|---|
| BASE-101 empty value | value="" | MISSING/INVALID_VALUE |
| BASE-102 invalid binary digit | value="102", source=2 | INVALID_DIGIT_FOR_BASE |
| BASE-103 invalid octal digit | value="8", source=8 | INVALID_DIGIT_FOR_BASE |
| BASE-104 invalid decimal digit | value="12A", source=10 | INVALID_DIGIT_FOR_BASE |
| BASE-105 invalid hex digit | value="0G", source=16 | INVALID_DIGIT_FOR_BASE |
| BASE-106 unsupported base | source_base=3 | VALUE_OUT_OF_RANGE |
| BASE-107 boolean base | source_base=true | TYPE_MISMATCH |
| BASE-108 string base | source_base="16" | TYPE_MISMATCH |
| BASE-109 negative sign | value="-10" | INVALID_DIGIT_FOR_BASE |
| BASE-110 whitespace policy | value=" 10 " | either explicit normalizer result or rejection; policy must be fixed |
| BASE-111 too long | 4,097 characters | STRING_TOO_LONG |
| BASE-112 unknown key | add `precision` | UNKNOWN_FIELD |
| BASE-113 null value | value=null | NULL_NOT_ALLOWED |

### 2.4 Maximum-output fixtures

For a 4,096-character hexadecimal input consisting entirely of `F`:
- input digit count = 4,096;
- represented integer = (16^{4096}-1);
- binary representation length = 16,384 digits;
- decimal representation length = 4,933 digits.

These are mathematical output-length ceilings for the accepted input limit:
- max `result` length: 16,384 (hex→binary);
- max `decimal_text` length: 4,933.

Required tests:
- exact max-length input;
- output lengths equal calculated ceilings;
- output byte cap enforced before HTTP serialization;
- 4,097-character input rejected before big-int conversion;
- memory/CPU benchmark in an isolated environment before production admission.

### 2.5 v1→v2 adapter compatibility

Current v1 handler returns `decimal` as a Python int.

Candidate v2 adapter:
- require `type(decimal) is int` (not bool);
- emit `decimal_text = str(decimal)`;
- never convert through float;
- compare v1 decimal integer and v2 decimal string in shadow mode;
- preserve existing v1 output for current consumers until compatibility inventory is complete;
- do not change the public API response shape until a versioned migration is approved.

---

## 3. JSON Schema/Pydantic parity fixtures

For both pilot inputs:
- JSON Schema accepts every positive fixture;
- JSON Schema rejects missing/unknown/wrong-type/enum/range cases;
- Pydantic strict model accepts exactly the same valid fixtures;
- Pydantic rejects bool-as-number and string-as-number;
- cross-field validators match schema behavior;
- error codes and field paths are deterministic;
- output schema accepts exact handler/adapter fixtures;
- output schema rejects extra fields and wrong nullability.

A schema engine may report different low-level messages; map them to stable MindLoom error codes.

---

## 4. Strict JSON boundary fixtures

These are transport/parser tests, not capability schema tests.

| Case ID | Raw JSON body | Expected result |
|---|---|---|
| JSON-001 | valid compact JSON | accepted |
| JSON-002 | duplicate root key | DUPLICATE_JSON_KEY |
| JSON-003 | duplicate nested key | DUPLICATE_JSON_KEY |
| JSON-004 | NaN | NONSTANDARD_JSON_NUMBER |
| JSON-005 | Infinity | NONSTANDARD_JSON_NUMBER |
| JSON-006 | -Infinity | NONSTANDARD_JSON_NUMBER |
| JSON-007 | invalid UTF-8 byte sequence | INVALID_UTF8 |
| JSON-008 | body exactly at cap | accepted |
| JSON-009 | body one byte above cap | HTTP 413 |
| JSON-010 | missing Content-Length but oversized chunks | HTTP 413 |
| JSON-011 | understated Content-Length | HTTP 413 by actual byte count |
| JSON-012 | huge integer token | JSON_NUMERIC_TOKEN_TOO_LONG |
| JSON-013 | huge exponent | JSON_EXPONENT_OUT_OF_RANGE |
| JSON-014 | excessive nesting | JSON_NESTING_LIMIT |
| JSON-015 | excessive total nodes | JSON_NODE_LIMIT |

The actual byte/depth/node/numeric limits must be selected from route contract and measured parser behavior; this document does not invent values.

---

## 5. RFC 8785 cross-language golden vectors

Canonicalization is required for manifest and normalized payload digest parity between Python and TypeScript.

Golden vector requirements:
- canonical JSON string shown exactly;
- SHA-256 computed over UTF-8 bytes of that exact string;
- no BOM or trailing newline;
- object key order canonicalized;
- array order preserved;
- Unicode strings are not normalized by JCS;
- exact big integers are represented as strings;
- non-finite numbers are rejected before JCS;
- duplicate keys are rejected before canonicalization.

### 5.1 Golden vectors

| Vector | Logical input | Canonical UTF-8 JSON | SHA-256 |
|---|---|---|---|
| JCS-001 key order | `{"b":1,"a":2}` | `{"a":2,"b":1}` | `d3626ac30a87e6f7a6428233b3c68299976865fa5508e4267c5415c76af7a772` |
| JCS-002 Bengali value | `{"subject":"physics","question":"বেগ ২০ m/s"}` | `{"question":"বেগ ২০ m/s","subject":"physics"}` | `b3143de08d33e22cb183fdd3b845995b8a283ad7edbf21f4a1d4d2e4ad2a52d7` |
| JCS-003 big integer string | `{"target_base":16,"decimal_text":"115792089237316195423570985008687907853269984665640564039457584007913129639935"}` | `{"decimal_text":"115792089237316195423570985008687907853269984665640564039457584007913129639935","target_base":16}` | `ac91b1d76f84297bf19fdd308b7fad828f4f0fa8f33a112f5d50b02a50cde3a1` |
| JCS-004 null | `{"time_s":0,"average_velocity_m_s":null}` | `{"average_velocity_m_s":null,"time_s":0}` | `0789772e094d3cc09e834fbac7730a78da96d730d8ead7d99d9c769c692e0e59` |
| JCS-005 array order | `{"values":[1,2,3]}` | `{"values":[1,2,3]}` | `abe0a9abcc957f9f5aa04d68c4f49fadee7c4b62343e403a3a1c0b646519d53c` |
| JCS-006 negative zero | `{"x":-0.0}` | `{"x":0}` | `5bff452c5ed93f2e87a23984db5a15050c6477335fdec955b70063bb2d692bf1` |
| JCS-007 exponent | `{"x":1e-7}` | `{"x":1e-7}` | `43c8e92bd5552bd45030718eb9366d6d6500623793c248666d77dca01ba337c0` |

Important:
- JCS-006 and JCS-007 specifically catch naïve Python `json.dumps` behavior (`-0.0` and exponent formatting).
- Do not use `json.dumps(sort_keys=True)` as proof of RFC 8785 compliance.
- The Bengali vector verifies UTF-8 preservation; no NFC/NFKC normalization is performed by JCS.
- Large integer values must be strings before canonicalization; do not put arbitrary Python integers into a JCS number slot.

### 5.2 Cross-language test

The same fixture file must be consumed by:
- Python CCM generator;
- TypeScript frontend/client test utility;
- any future worker-language implementation.

Each implementation must produce:
1. exact canonical string;
2. exact UTF-8 byte sequence;
3. exact SHA-256 digest.

Fail CI if any of the three differs. Store the fixture JSON as immutable test data; do not regenerate expected hashes from the implementation under test.

---

## 6. Payload digest rules

- Physics payload digest covers normalized numeric fields and unit IDs; raw learner lexemes are held in a separate QuantityEvidence receipt.
- Base conversion payload digest covers canonical digit string and integer base enums.
- Do not include raw question text in capability payload digest.
- Do not include timestamps, run IDs, cache state or resource counters.
- Do not canonicalize before duplicate-key rejection.
- Do not digest a payload before strict schema validation/normalization.
- A payload change after validation must invalidate the validation receipt.

---

## 7. Test harness behavior and no-double-execution rule

For each invalid fixture:
- schema validation fails;
- handler invocation count remains zero;
- no optional dependency import occurs;
- no learner lesson claims a verified calculation.

For each valid fixture:
- shadow validator runs on a copy;
- existing handler is called exactly once;
- shadow mode does not call the handler;
- output adapter is called exactly once if in the execution path;
- result digest binds to the exact normalized payload and schema version.

A shadow pass is not production admission.

---

## 8. Exit state

| Evidence | Status |
|---|---|
| Kinematics positive/negative/boundary fixtures | SPECIFIED |
| Base conversion all 16 pairs | SPECIFIED |
| Big-int max output length | MATHEMATICALLY DERIVED |
| v1→v2 adapter compatibility tests | SPECIFIED |
| Strict JSON parser fixtures | SPECIFIED |
| JCS golden vectors | SPECIFIED |
| Python/TypeScript digest parity | NOT RUN |
| JSON Schema/Pydantic parity | NOT RUN |
| Independent oracle implementations | NOT BUILT |
| CPU/RSS/latency benchmarks | NOT RUN |
| Application tests added | NO |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. The two-pilot acceptance corpus and canonical digest vectors are specified; no test or runtime behavior has changed.

---

## References

1. RFC 8785 JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html
2. JSON Schema Draft 2020-12: https://json-schema.org/draft/2020-12/json-schema-core
3. Python 3.12 JSON decoder: https://docs.python.org/3.12/library/json.html
4. MindLoom source baseline main commit `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`.
