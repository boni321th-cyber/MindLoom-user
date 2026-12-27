# PR0 JCS Canonicalization Edge Cases, RFC 8785 Golden Vectors and Cross-Language Parity — Batch 288

**Document ID:** MINDLOOM-ARCH-293  
**Research batch:** 288  
**Status:** IN_RESEARCH / DRAFT — canonicalization conformance plan; no package installed or code changed  
**Candidate Python implementation:** jcs 0.3.0  
**Independent reference:** RFC 8785 Appendix A ECMAScript sample canonicalizer  
**Parent:** Documents 266, 269, 287 and 292

---

## 1. Executive result

JCS is not equivalent to sorted-key JSON or Python json.dumps(sort_keys=True).

RFC 8785 requires:
- input data constrained to I-JSON;
- no duplicate object property names;
- valid Unicode strings, with no lone surrogates;
- IEEE-754 double-precision JSON numbers;
- no NaN or Infinity;
- ECMAScript-compatible primitive serialization;
- deterministic object-property sorting by raw property names using UTF-16 code units;
- no Unicode normalization;
- no inter-token whitespace;
- UTF-8 output bytes.

The PR0 canonicalization gate must use jcs 0.3.0 only after it passes the full RFC 8785 conformance corpus and byte-for-byte comparison with an independent ECMAScript reference implementation. Python/TypeScript golden vectors must be shared, checked into the repository and versioned.

## 2. RFC 8785 requirements that commonly break implementations

### 2.1 Duplicate object names
- JSON objects must not contain duplicate property names.
- Python json.loads default behavior keeps the last duplicate value; this is unacceptable for a digest input.
- Parse with object_pairs_hook and reject duplicate keys before constructing the canonical object.
- Duplicate detection applies recursively at every object depth.
- A duplicate-key input is rejected; it is never silently normalized.

### 2.2 Unicode validity and preservation
- Strings and property names must be valid Unicode.
- Lone high/low surrogate code points must be rejected.
- Valid non-ASCII characters are emitted as-is in UTF-8, except quotes, backslashes and control characters.
- JCS does not normalize Unicode.
- NFC and NFD strings that look the same to a person remain distinct byte sequences and therefore produce different canonical bytes/digests.
- Do not trim, lowercase, normalize or otherwise rewrite report strings before canonicalization.

### 2.3 UTF-16 property sorting
- Sort raw, unescaped property-name strings.
- Compare UTF-16 code units as unsigned integers.
- Do not sort by locale.
- Do not assume Python Unicode code-point ordering is equivalent for all supplementary-plane characters.
- Do not sort by UTF-8 bytes or Unicode scalar values.
- The RFC's sample property set includes carriage return, ASCII digit, U+0080, U+00F6, U+20AC, a supplementary emoji and U+FB33; the expected order is fixed by the RFC.

### 2.4 String escaping
- U+0000 through U+001F use lowercase hexadecimal escapes unless a predefined short escape exists.
- Backspace, tab, line feed, form feed and carriage return use their short JSON escapes.
- Quote and backslash are escaped.
- Other valid Unicode is emitted as-is.
- Slash is not unnecessarily escaped.
- The resulting string is enclosed in double quotes.

### 2.5 Number serialization
- Use ECMAScript-compatible IEEE-754 double serialization.
- Do not rely on Python repr(), format() or json.dumps().
- Negative zero serializes as 0.
- NaN and positive/negative Infinity are rejected.
- Exponent notation thresholds and exponent signs must match the RFC.
- Rounding follows the specified ECMAScript algorithm, including ties-to-even behavior.
- Integers beyond the exact safe range should be represented as JSON strings in the MindLoom report schema.

### 2.6 Arrays and objects
- Array element order is preserved.
- Object property order is canonicalized.
- No whitespace is emitted between tokens.
- Final canonical data is UTF-8 encoded.

## 3. RFC 8785 golden-vector catalogue

### 3.1 Primitive and structural vectors
- null, true, false;
- empty object and empty array;
- nested object/array combinations;
- object input with deliberately scrambled key insertion order;
- nested objects with scrambled key order;
- arrays with mixed primitive/object values;
- empty string and ordinary ASCII strings.

Expected:
- identical canonical bytes regardless of object insertion order;
- array order remains unchanged;
- no spaces or line breaks between JSON tokens.

### 3.2 String vectors
- quote;
- backslash;
- slash;
- U+0000;
- all control characters U+0000–U+001F;
- predefined short escapes;
- non-ASCII Latin, Bangla, Hebrew and CJK strings;
- supplementary-plane emoji;
- combining marks;
- NFC/NFD pair;
- escaped input that parses to the same Unicode string;
- lone high surrogate;
- lone low surrogate;
- valid surrogate pair.

Expected:
- valid Unicode is preserved exactly;
- no normalization;
- lone surrogate rejected;
- escape spelling in input does not affect output if the parsed string value is identical.

### 3.3 Property-order vectors
Use the exact RFC 8785 Section 3.2.3 sample:
- carriage return U+000D;
- ASCII "1";
- control U+0080;
- Latin small letter o with diaeresis U+00F6;
- Euro sign U+20AC;
- grinning-face emoji U+1F600;
- Hebrew letter dalet with dagesh U+FB33.

Expected sorted order:
1. carriage return;
2. "1";
3. U+0080;
4. U+00F6;
5. U+20AC;
6. U+1F600;
7. U+FB33.

Also add:
- empty key;
- prefix keys "a", "aa", "ab";
- BMP vs supplementary-plane key pairs that distinguish UTF-16 sorting from code-point sorting;
- keys containing escaped newline;
- keys with canonically equivalent but byte-distinct Unicode sequences.

### 3.4 RFC Appendix B number vectors
Use the complete RFC 8785 Appendix B table as a checked-in fixture set, not a hand-picked subset only.

Mandatory edge cases include:
- +0 and -0 → 0;
- minimum positive/negative subnormal;
- maximum positive/negative finite double;
- 2^53 boundary;
- ~2^68 sample;
- NaN/Infinity rejection;
- 9.999999999999997e+22;
- 1e+23;
- 1.0000000000000001e+23;
- 999999999999999700000;
- 999999999999999900000;
- 1e+21;
- values immediately below/at/above the 1e-6 notation boundary;
- decimal values that exercise rounding;
- ties-to-even sample 1424953923781206.25 → 1424953923781206.2.

The expected serialized values must be copied from the RFC fixture, not recomputed by the implementation under test.

### 3.5 MindLoom report-domain vectors
In addition to RFC conformance, the report schema should enforce:
- integer counters within ±9007199254740991;
- hashes and opaque IDs are strings;
- no floating-point fields unless required by a reviewed schema;
- no NaN/Infinity;
- no decimal monetary/measurement values in the canonical report unless represented by an explicitly defined string or scaled integer;
- timestamps are strings in a single normalized representation in the execution receipt only;
- report-content projection excludes volatile wall-clock timestamps.

A number can be valid under JCS serialization but outside MindLoom's recommended safe-integer domain. These are separate checks.

## 4. Python input parser requirements

Before calling jcs.canonicalize:
1. Decode input bytes as strict UTF-8.
2. Reject a UTF-8 BOM unless the report contract explicitly permits it; default reject.
3. Parse with object_pairs_hook that detects duplicate keys recursively.
4. Reject NaN and Infinity through parse_constant.
5. Validate strings recursively for lone surrogate code points.
6. Validate object keys are strings.
7. Validate values are only null, bool, string, safe integer, finite float, list or dict.
8. Reject custom Python objects, bytes, tuples, sets, Decimal and datetime.
9. Run JSON Schema validation.
10. Run domain semantic validation.
11. Call jcs.canonicalize exactly once on the approved JSON value.
12. Verify returned type is bytes and output is valid UTF-8.
13. Hash the exact returned bytes.

Do not use Python json.dumps as a fallback. If JCS fails, report FAILED.

## 5. Independent ECMAScript reference

RFC 8785 Appendix A provides an ECMAScript sample canonicalizer. It is a useful independent reference because ECMAScript string/number serialization and UTF-16 string ordering are the foundation of JCS.

Proposed test arrangement:
- Python canonicalizer: jcs 0.3.0.
- Independent reference: Node.js ECMAScript implementation based on the RFC Appendix A algorithm.
- Runtime: Node 24.11.1 in the existing verified web-build environment, or a separately pinned exact Node runtime for the conformance job.
- The JS reference is test-only; it is not a production report dependency.
- No npm package is required if the RFC sample implementation is used and reviewed.
- If an npm package is selected instead, it must be full-version and integrity-pinned, with its own provenance review.

The reference implementation must explicitly reject invalid Unicode and duplicate keys at the input parser boundary. The RFC sample canonicalizer alone must not be assumed to provide all input-validation safeguards.

## 6. Cross-language golden test protocol

For each vector, store:
- vector_id;
- input JSON bytes or constructed JSON value;
- expected canonical UTF-8 bytes;
- expected canonical hex;
- expected SHA-256 of canonical bytes;
- expected domain-separated report digest where applicable;
- source RFC section/table;
- expected acceptance/rejection;
- reason.

Run:
1. strict Python input parser;
2. Python jcs canonicalizer;
3. Node ECMAScript reference;
4. byte-for-byte comparison;
5. SHA-256 comparison;
6. schema/domain validation result comparison.

Required:
- Python bytes equal expected bytes;
- JavaScript bytes equal expected bytes;
- Python bytes equal JavaScript bytes;
- all digests equal;
- rejected inputs are rejected by the specified validation layer, not silently serialized.

The same vector file is consumed by both implementations. Do not maintain separate hand-edited Python and JavaScript expected values.

## 7. JCS digest domains

Keep canonicalization and domain separation separate.

Canonical bytes:
- exact JCS UTF-8 output;
- no prefix included.

CCM report digest:
- SHA-256 over the fixed domain prefix plus canonical bytes.

Execution receipt digest:
- separate domain prefix and separate canonical payload.

Test-result digest:
- separate domain prefix and stable test-result projection.

Do not reuse a single digest domain for reports, receipts, test results and SBOMs. The domain prefix must be fixed, versioned and included in the schema contract.

## 8. Failure and finding codes

- JCS001 — duplicate JSON object key.
- JCS002 — invalid Unicode/lone surrogate.
- JCS003 — NaN or Infinity.
- JCS004 — non-string object key.
- JCS005 — unsafe integer in report-domain payload.
- JCS006 — unsupported Python object type.
- JCS007 — canonicalizer returned non-bytes or invalid UTF-8.
- JCS008 — Python and ECMAScript canonical bytes differ.
- JCS009 — RFC golden vector mismatch.
- JCS010 — canonical digest mismatch.
- JCS011 — Unicode normalization/rewrite detected before canonicalization.
- JCS012 — fallback serializer invoked.
- JCS013 — JCS package/runtime identity mismatch.
- JCS014 — object key ordering mismatch.
- JCS015 — float/exponent/negative-zero mismatch.

Any JCS001–JCS015 finding blocks a COMPLETE report.

## 9. Acceptance matrix

- [ ] Full RFC 8785 Appendix B number vector table is included.
- [ ] RFC Section 3.2.3 Unicode property ordering vector is included.
- [ ] RFC Section 3.2.2 string serialization vectors are included.
- [ ] Lone surrogates are rejected.
- [ ] Duplicate keys are rejected before canonicalization.
- [ ] NaN/Infinity are rejected.
- [ ] Unsafe report integers are rejected or represented as strings.
- [ ] Negative zero serializes as 0.
- [ ] 1e-6 and 1e+21 boundaries match RFC.
- [ ] UTF-16 property ordering matches ECMAScript.
- [ ] NFC/NFD values remain distinct.
- [ ] Python and JavaScript canonical bytes are identical.
- [ ] Python and JavaScript digests are identical.
- [ ] No Python json.dumps fallback exists.
- [ ] Domain-separated digest prefixes are fixed/versioned.
- [ ] JCS package wheel and runtime identity are locked.

## 10. References

- RFC 8785 JCS, input/I-JSON constraints, string/number serialization, UTF-16 property ordering and UTF-8 output: https://www.rfc-editor.org/rfc/rfc8785.html
- RFC 8785 Appendix B number serialization samples: https://www.rfc-editor.org/rfc/rfc8785.html#appendix-B
- RFC 8785 Appendix A ECMAScript sample canonicalizer: https://www.rfc-editor.org/rfc/rfc8785.html#appendix-A
- I-JSON RFC 7493: https://www.rfc-editor.org/rfc/rfc7493.html

## 11. Next batch

**Batch 289 — PR0 Strict JSON Parsing, Duplicate-Key Detection and I-JSON Admission Boundary.**

- Define exact JSON decoding/parsing behavior before schema validation and JCS.
- Specify duplicate-key detection, UTF-8/BOM policy, non-finite numbers, lone surrogates and object-key types.
- Separate parser byte limits from JSON depth/node/string limits.
- Define safe failure behavior for malformed or adversarial report inputs.
- Documentation-only; no parser, package, test or source changes.
