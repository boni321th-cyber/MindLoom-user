# PR0 Strict JSON Parsing, Duplicate-Key Detection and I-JSON Admission Boundary — Batch 289

**Document ID:** MINDLOOM-ARCH-294  
**Research batch:** 289  
**Status:** IN_RESEARCH / DRAFT — strict JSON admission protocol; no parser or tests created  
**Canonical runtime proposal:** CPython 3.12.16  
**Parent:** Documents 269, 285, 287 and 293

---

## 1. Executive result

JSON decoding must be treated as a security and integrity boundary before schema validation and JCS canonicalization.

Python 3.12's standard json decoder provides the required hooks:
- object_pairs_hook for duplicate-key detection;
- parse_int and parse_float for numeric policy;
- parse_constant to reject NaN and Infinity;
- strict=True to reject raw control characters in strings.

However, the default decoder accepts NaN/Infinity extensions and normally builds dictionaries from object pairs, which can hide duplicate names. Therefore PR0 must not call json.loads with defaults on report, worker or artifact input.

Recommended sequence:
1. enforce raw byte/encoding/depth limits;
2. decode strict UTF-8;
3. reject BOM;
4. parse with duplicate-key and numeric hooks;
5. validate Unicode and data types recursively;
6. enforce structural limits;
7. validate JSON Schema locally;
8. run semantic/domain validation;
9. canonicalize with JCS;
10. hash exact canonical UTF-8 bytes.

## 2. Input classes

The strict admission function is required for:
- parser worker stdout JSON;
- parser summary/report JSON read-back;
- execution receipt JSON;
- test-result JSON;
- SBOM JSON;
- schema files;
- artifact manifests;
- any externally supplied or downloaded JSON consumed by PR0.

Source Python files are not JSON and use the separate raw-blob/AST admission protocol.

## 3. Encoding and byte boundary

Required:
- input arrives as bytes;
- raw byte length checked before decode;
- decode using UTF-8 strict only;
- reject UTF-8 BOM by default;
- reject UTF-16/UTF-32 input even though Python json.loads can accept those byte encodings;
- no replacement decoding;
- no Unicode normalization;
- no trimming of the JSON document before parse;
- exactly one JSON document; trailing non-whitespace data is rejected by the decoder;
- preserve raw input SHA-256 and byte count.

Provisional planning caps, to be measured against the actual PR0 report:
- maximum JSON document: 5 MiB;
- maximum nesting depth: 64;
- maximum total value nodes: 200,000;
- maximum object members: 50,000 per object;
- maximum array items: 100,000 per array;
- maximum decoded string: 64 KiB UTF-8;
- maximum integer token length: 16 decimal digits plus optional sign;
- maximum float token length: 64 ASCII bytes.

These are initial defensive ceilings, not measured production budgets. If the real report exceeds them, measure the baseline and approve a justified new ceiling; do not silently raise limits.

## 4. Pre-parse lexical guard

Python's standard JSON decoder does not expose a maximum nesting-depth parameter. Before decoding:
- scan the UTF-8 text with a bounded state machine;
- track whether the scanner is inside a string;
- track backslash escape state;
- count object/array nesting only outside strings;
- reject depth greater than the configured maximum;
- reject unmatched closing delimiters early;
- do not attempt to fully parse JSON in this guard.

The JSON decoder remains the syntax authority. The pre-scan only enforces safe depth and early rejection.

After parsing, perform an iterative tree walk to enforce node count, array length, object member count, decoded string size, Unicode validity and allowed Python types.

## 5. Duplicate-key rejection

Use object_pairs_hook for every JSON object.

For each list of pairs:
1. initialize an empty set of decoded key strings;
2. iterate in source order;
3. reject a key already present;
4. validate key Unicode;
5. enforce member count;
6. create the dictionary only after all keys are unique.

This catches equivalent decoded names such as:
- "a";
- "\u0061".

They are duplicate keys because the decoded strings are identical.

Unicode-normalization variants are not duplicates:
- precomposed é;
- e followed by combining acute accent.

JCS preserves those strings as-is and does not normalize them.

Duplicate-key detection must apply recursively to nested objects. Do not rely on JCS canonicalization to detect duplicates after a dictionary has already discarded them.

## 6. Numeric admission

### 6.1 Integers
- parse integer tokens through a custom parse_int function;
- check token length before int conversion;
- enforce the MindLoom report safe-integer range ±9007199254740991;
- reject larger integer tokens;
- encode large identifiers and hashes as strings.

This is a stricter report-domain rule based on interoperable IEEE-754 safe integer handling. It is not a claim that RFC 8785's serializer algorithm cannot represent every larger finite double.

### 6.2 Floating-point values
- parse through a custom parse_float function;
- reject tokens longer than the configured limit;
- convert to IEEE-754 double;
- require math.isfinite(value);
- reject overflow to Infinity;
- reject NaN;
- allow negative zero only where the schema permits a number; JCS canonicalizes it to 0;
- prefer integer/string fields over floats in the report schema.

### 6.3 Non-standard constants
Use parse_constant that always raises for:
- NaN;
- Infinity;
- -Infinity.

Python's default JSON decoder recognizes these values even though they are outside the JSON specification. PR0 must reject them.

## 7. String and Unicode admission

After parsing, walk every string value and object key:
- reject code points in the surrogate range U+D800–U+DFFF unless they have already been combined into a valid scalar value by JSON decoding;
- do not normalize NFC/NFD;
- do not strip or lowercase;
- ensure the string can be encoded as UTF-8 with strict errors;
- enforce decoded UTF-8 length limit;
- preserve all valid Unicode characters.

Raw unescaped control characters inside JSON strings must be rejected by strict=True. Escaped controls are valid JSON and later serialized according to JCS rules.

## 8. Allowed in-memory JSON types

The JCS input tree must contain only:
- dict with string keys;
- list;
- str;
- int within safe range;
- finite float;
- bool;
- None.

Reject:
- tuple;
- set/frozenset;
- bytes/bytearray;
- Decimal;
- datetime/date/time;
- Path;
- dataclass instances;
- custom mappings/sequences;
- objects with toJSON-like methods;
- non-string dictionary keys;
- arbitrary user-defined classes.

The serializer must not coerce keys to strings or call arbitrary conversion methods.

## 9. Strict parser pseudocode contract

The implementation should follow this logical sequence, with all functions bounded and deterministic:

1. verify bytes input and maximum byte count;
2. verify no UTF-8 BOM;
3. decode UTF-8 strict;
4. run depth pre-scan;
5. invoke json.loads with:
   - object_pairs_hook=reject_duplicate_pairs;
   - parse_int=bounded_safe_integer;
   - parse_float=finite_float;
   - parse_constant=reject_non_json_constant;
   - strict=True;
6. catch JSONDecodeError, UnicodeDecodeError, RecursionError and custom admission errors;
7. iterative tree validation for types, Unicode, depth, nodes, arrays, objects and strings;
8. require expected top-level object;
9. schema validation using local Draft202012Validator;
10. semantic/domain validation;
11. JCS canonicalization;
12. verify output bytes and compute digest.

No fallback to default json.loads or json.dumps is allowed.

## 10. JSON Schema reference boundary

- Use Draft 2020-12 validator explicitly.
- Check schema against the bundled meta-schema.
- Bundle all schema files in the repository and bind their SHA-256.
- Allow only local JSON Pointer or known local schema references.
- Reject remote HTTP/HTTPS $ref and remote schema retrieval.
- Do not rely on format annotations as assertions.
- Implement domain formats such as SHA-256 hex, Git SHA, source path and version grammar in explicit semantic validators.
- Sort validation errors deterministically by instance pointer, schema pointer, keyword and stable error code.

No schema-validation step may initiate network access.

## 11. Worker protocol boundary

Worker stdout must contain exactly one JSON envelope and no diagnostic text.

- Worker diagnostics go to stderr.
- Parent reads bounded stdout/stderr.
- Parent verifies protocol version, source path, raw source SHA, parser config digest and worker identity.
- Parent strict-parses the worker envelope with the same admission function.
- Duplicate keys, extra trailing data, malformed UTF-8, unknown fields or oversized envelopes are rejected.
- A worker cannot return a custom Python object or pickle payload.
- Pickle is prohibited for IPC.

## 12. Proposed finding codes

- JSON001 — input exceeds raw byte limit.
- JSON002 — UTF-8 decoding failed.
- JSON003 — UTF-8 BOM present.
- JSON004 — duplicate object property name.
- JSON005 — non-standard NaN/Infinity constant.
- JSON006 — integer outside report safe range.
- JSON007 — non-finite float or numeric overflow.
- JSON008 — nesting depth exceeded.
- JSON009 — total node count exceeded.
- JSON010 — object/array member limit exceeded.
- JSON011 — decoded string length exceeded.
- JSON012 — lone surrogate/invalid Unicode.
- JSON013 — non-string object key in in-memory payload.
- JSON014 — unsupported Python object type.
- JSON015 — raw control character in JSON string.
- JSON016 — trailing non-whitespace data.
- JSON017 — unsupported schema dialect.
- JSON018 — remote schema reference/retrieval attempted.
- JSON019 — worker envelope protocol mismatch.
- JSON020 — decoder recursion/resource failure.

Malformed external report/worker JSON is FAILED. A source-level unsupported AST candidate is PARTIAL; it is not a JSON admission error.

## 13. Adversarial JSON fixture matrix

Positive:
- empty object/array;
- nested objects and arrays within limits;
- escaped quote/backslash/slash;
- escaped control characters;
- Bangla/emoji/CJK/Hebrew valid strings;
- NFC and NFD distinct values;
- safe integers at both boundaries;
- finite floats;
- negative zero;
- one JSON document with trailing whitespace.

Negative:
- duplicate keys at top level;
- duplicate keys in nested objects;
- literal and escaped spelling of the same key;
- NaN/Infinity/-Infinity;
- integer just outside safe range;
- float overflow such as 1e400;
- malformed UTF-8;
- UTF-16/UTF-32 bytes;
- UTF-8 BOM;
- lone high surrogate;
- lone low surrogate;
- raw unescaped control character;
- excessive nesting;
- excessive node count;
- oversized string;
- too many array elements;
- multiple JSON documents/trailing text;
- non-string in-memory dictionary key;
- tuple/set/Decimal/datetime object;
- remote $ref.

Every negative fixture must produce the expected JSON finding and fail before JCS digest publication.

## 14. Acceptance criteria

- [ ] Raw byte cap occurs before decode.
- [ ] UTF-8 strict is the only accepted encoding.
- [ ] BOM is rejected.
- [ ] Depth pre-scan occurs before json.loads.
- [ ] object_pairs_hook rejects duplicate keys recursively.
- [ ] parse_constant rejects NaN/Infinity.
- [ ] parse_int enforces safe integer range.
- [ ] parse_float rejects non-finite values.
- [ ] strict=True rejects raw control characters.
- [ ] lone surrogates are rejected after decode.
- [ ] all in-memory JCS values use only approved JSON types.
- [ ] schema refs are local and no network retrieval occurs.
- [ ] worker IPC is strict JSON, not pickle.
- [ ] no default decoder/serializer fallback exists.
- [ ] all failure codes are deterministic.

## 15. References

- Python 3.12.16 JSON decoder: https://docs.python.org/3.12/library/json.html
- Python object_pairs_hook, parse_int, parse_float, parse_constant and strict behavior: https://docs.python.org/3.12/library/json.html
- RFC 8785 I-JSON input constraints and duplicate property prohibition: https://www.rfc-editor.org/rfc/rfc8785.html
- RFC 7493 I-JSON: https://www.rfc-editor.org/rfc/rfc7493.html

## 16. Next batch

**Batch 290 — PR0 JSON Schema Contract Architecture, Structural vs Semantic Validation and Local Reference Registry.**

- Define the report schema module layout and schema versioning.
- Separate structural JSON Schema constraints from cross-record semantic invariants.
- Define local $ref registry, meta-schema pinning and validator configuration.
- Specify deterministic error ordering and error aggregation limits.
- Documentation-only; no schema, parser, package or test changes.
