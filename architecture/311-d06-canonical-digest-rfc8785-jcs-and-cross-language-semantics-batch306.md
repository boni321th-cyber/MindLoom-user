# D-06 Canonical Digest Audit: RFC 8785 JCS, Python json.dumps and Cross-Language Numeric Semantics — Batch 306

**Document ID:** MINDLOOM-ARCH-311  
**Research batch:** 306  
**Status:** IN_RESEARCH / DRAFT — digest and provenance design; no serializer or package changes  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 238, 266, 284, 295, 304, 305 and 307

---

## 1. Executive result

The current capability catalog computes a deterministic-looking SHA-256 fingerprint using Python json.dumps(sort_keys=True, separators=(",", ":")). This is not RFC 8785 JSON Canonicalization Scheme (JCS).

The current code:
- sorts object keys using Python's serializer;
- removes insignificant separators;
- uses Python's default ensure_ascii=True;
- uses the default allow_nan=True;
- sorts capability rows by ID before hashing;
- hashes only schema_version, subject, engine_version and capability rows.

JCS requires more than compact sorted JSON:
- I-JSON constraints;
- no duplicate object property names;
- Unicode strings preserved as-is, no normalization during canonicalization;
- IEEE-754 binary64-compatible numbers;
- rejection of NaN and Infinity;
- ECMAScript-compatible number serialization;
- recursive object property ordering by UTF-16 code units;
- array order preserved.

The current catalog hash is useful as a local declaration snapshot fingerprint, but it is not a cross-language JCS digest, source-code fingerprint, schema digest, policy digest or complete provenance receipt.

**D-06 conclusion:** adopt RFC 8785 JCS for canonical JSON projections only after selecting a vetted implementation and cross-language golden vectors. Keep raw source SHA-256, schema digest, policy digest, report digest and artifact byte digest as separate, domain-separated values. D-06 remains PENDING.

## 2. Current repository implementation

Source: src/engines/capability_catalog.py  
Blob SHA: fec7fbb5365bc224d9609f020cc9f830e32f90c7

Current digest projection:

- schema_version;
- subject;
- engine_version;
- capabilities.

The code sorts capability rows by item["id"], then runs:

    json.dumps(digest_payload, sort_keys=True, separators=(",", ":"))

and hashes the resulting UTF-8 bytes with hashlib.sha256.

Notable defaults:
- ensure_ascii defaults to True, so non-ASCII characters are escaped;
- allow_nan defaults to True, so Python can emit non-standard NaN/Infinity tokens if future digest fields contain such values (the inspected current projection does not establish that these values occur);
- no duplicate-key check exists in this catalog projection path; its values are already Python dicts, so duplicate names would have been lost before this stage;
- no RFC 8785 number serialization or UTF-16 property sorting is implemented;
- no JCS conformance library or cross-language golden vectors are referenced.

The output field is named manifest_hash. It should be interpreted as a catalog declaration fingerprint only.

## 3. Why sorted compact JSON is not JCS

### 3.1 String serialization

JCS serializes Unicode code points as-is except required JSON escapes for control characters, quotation mark and reverse solidus. Python json.dumps defaults to ensure_ascii=True, escaping non-ASCII characters as \\u sequences.

Both encodings can represent equivalent JSON strings, but their bytes differ, so their SHA-256 hashes differ.

JCS also rejects invalid Unicode such as lone surrogates. A canonicalizer must fail closed rather than replace malformed characters.

### 3.2 Unicode normalization

JCS explicitly does not normalize Unicode. NFC and NFD strings remain distinct byte sequences and therefore distinct digests.

MindLoom must decide identity normalization before canonicalization:
- SubjectRegistry may normalize approved external subject input under a versioned policy;
- canonicalization must preserve the resulting string exactly;
- the digest layer must not silently normalize again.

This separates D-04 identity normalization from D-06 serialization.

### 3.3 Object property ordering

JCS recursively sorts object property names using unsigned UTF-16 code units, independent of locale.

Python's sorted-key serialization is not a documented RFC 8785 implementation. For many ordinary ASCII keys the results coincide, but non-BMP Unicode property names can produce a different ordering because Python strings are ordered by Unicode code points while JCS compares UTF-16 code units.

Cross-language parity cannot be inferred from the fact that sort_keys=True is enabled.

### 3.4 Number serialization

JCS follows ECMAScript-compatible IEEE-754 binary64 serialization. Examples of cases that need explicit vectors:
- 1 versus 1.0;
- -0 versus -0.0;
- exponent notation thresholds;
- very small and very large finite values;
- values near binary64 precision boundaries;
- large integers above the interoperable exact integer range;
- NaN and positive/negative Infinity.

JCS rejects NaN and Infinity. Python json.dumps permits them by default unless allow_nan=False is set.

For exact decimal quantities, large integers, rational values and scientific values requiring precision beyond binary64, do not silently serialize as JSON numbers. Use a documented decimal/rational string or structured numerator/denominator representation with explicit scale/unit semantics.

### 3.5 Array ordering

JCS recursively canonicalizes objects inside arrays but never reorders array elements.

If a MindLoom field is semantically an unordered set, its application-level projection must sort it with an explicit stable comparator before JCS. The canonicalizer itself must not sort arrays.

The current catalog sorts the top-level capability rows by ID. It preserves nested arrays such as required_fields in declaration order. The owner must decide whether those nested arrays are ordered contract data or set-like fields; this cannot be inferred by JCS.

## 4. I-JSON input constraints

Before canonicalization, the projection must satisfy:
- no duplicate property names;
- valid Unicode strings;
- no lone surrogate code points;
- numbers representable as IEEE-754 binary64;
- no NaN or Infinity;
- no unsupported Python-only values such as sets, tuples requiring implicit conversion, Decimal objects or arbitrary custom objects.

Raw JSON must be parsed with duplicate-key detection before it becomes an ordinary Python dict. Once duplicate keys have been collapsed by a normal parser, a later canonicalizer cannot recover the lost evidence.

If Python Decimal or arbitrary-precision integers are needed, the contract must define a string/structured representation before canonicalization.

## 5. Catalog fingerprint versus source/provenance digest

Current catalog hash covers only:
- catalog schema version;
- canonical subject;
- engine version;
- capability declaration rows.

It does not directly bind:
- source commit/tree/blob hashes;
- handler source code digest;
- Python dependency lock/environment;
- input/output schema digest;
- router contract digest;
- validator policy digest;
- admission/resource policy digest;
- oracle/authoritative evidence profile;
- extractor version or parser configuration.

Therefore, manifest_hash must not be used as a full code provenance or execution attestation.

TaskPlanner and ExecutionOrchestrator compare manifest_hash to ensure the plan still matches the declaration catalog. This is a useful declaration-snapshot check, but it cannot detect a handler implementation change when the declaration projection remains unchanged.

## 6. Proposed digest taxonomy

Use separate, domain-separated digests:

| Digest | Input | Purpose |
|---|---|---|
| source_blob_sha256 | Exact raw source bytes | Immutable source file identity |
| source_manifest_sha256 | Canonical source path/blob manifest | Exact source snapshot |
| capability_schema_sha256 | JCS of input/output schema projection | Contract schema identity |
| capability_policy_sha256 | JCS of routing/assurance/admission policy | Policy identity |
| catalog_projection_sha256 | JCS of declaration catalog projection | Declaration snapshot |
| report_projection_sha256 | JCS of complete report projection | Evidence report identity |
| receipt_sha256 | JCS of execution receipt excluding its own digest field | Run/toolchain provenance |
| artifact_sha256 | Exact stored artifact bytes | Storage integrity |

Do not overload one field named manifest_hash to represent all of these.

### 6.1 Domain separation

Use an explicit, versioned domain prefix outside the canonical JSON document, for example:

- mindloom.source-manifest.v1\0
- mindloom.capability-schema.v1\0
- mindloom.capability-policy.v1\0
- mindloom.catalog.v1\0
- mindloom.report.v1\0
- mindloom.receipt.v1\0

The final digest input is the exact UTF-8 domain prefix concatenated with the JCS bytes. Prefixes must be stable, unambiguous and included in golden vectors.

### 6.2 Avoid circular digests

A report must not include its own digest as a field inside the bytes being hashed.

Recommended:
1. construct report projection without report_digest;
2. JCS-canonicalize and hash it;
3. place report_digest in an external receipt/manifest;
4. hash the receipt separately after excluding its own digest field;
5. publish artifact hashes in the final manifest/commit marker.

The exact manifest/receipt dependency order must be specified before implementation.

## 7. Proposed canonicalization pipeline

1. Build a typed application projection from validated internal data.
2. Reject unsupported types, duplicate keys, invalid Unicode, NaN/Infinity and out-of-range numeric values.
3. Apply domain-defined normalization to identity fields before projection, if the relevant owner decision approves it.
4. Sort only semantically unordered arrays using explicit schema-defined comparators.
5. Pass the JSON-compatible projection to a vetted RFC 8785 implementation.
6. Verify output is UTF-8 and conforms to JCS.
7. Hash domain prefix + JCS bytes with SHA-256.
8. Record canonicalizer package/version, configuration, digest algorithm and projection schema version.
9. Verify the digest independently in TypeScript/JavaScript.
10. Persist raw artifact bytes and verify their separate SHA-256 after storage read-back.

Do not implement JCS by setting json.dumps(sort_keys=True, separators=...) or by hand-writing a partial float formatter.

## 8. Golden vector catalogue

The future conformance suite must include, at minimum:

| Vector | Input property | Expected rule |
|---|---|---|
| JCS-01 | Reordered object keys | Identical canonical bytes |
| JCS-02 | Nested object keys | Recursive key ordering |
| JCS-03 | Object inside array | Object keys sorted; array positions preserved |
| JCS-04 | Reordered array elements | Different canonical bytes |
| JCS-05 | ASCII string escaping | Exact ECMAScript/JCS escaping |
| JCS-06 | Bengali and other non-ASCII text | Unicode serialized as-is |
| JCS-07 | NFC versus NFD text | Remain distinct; no JCS normalization |
| JCS-08 | Non-BMP property names | UTF-16 code-unit ordering |
| JCS-09 | Lone surrogate | Reject |
| JCS-10 | Duplicate raw JSON keys | Reject before object construction |
| JCS-11 | 1 and 1.0 | JCS numeric canonicalization |
| JCS-12 | Negative zero | Canonical positive zero representation |
| JCS-13 | Exponent thresholds | ECMAScript-compatible shortest representation |
| JCS-14 | Large integer beyond safe binary64 range | Reject or encode as contract-defined string |
| JCS-15 | NaN/Infinity | Reject |
| JCS-16 | Decimal arbitrary precision | Require explicit string/structured representation |
| JCS-17 | Null/boolean literals | Exact canonical literals |
| JCS-18 | Empty object/array | Exact canonical representation |
| JCS-19 | Domain prefix | Different digest domains cannot collide by payload reuse |
| JCS-20 | Python and TypeScript implementations | Byte-for-byte and digest equality |

All vectors need expected canonical UTF-8 bytes and expected SHA-256 digests sourced from an independent RFC 8785 implementation. Do not derive the gold vectors from the implementation under test.

## 9. Current catalog-specific recommendations

If D-06 is approved:
- preserve the current manifest_hash temporarily as legacy_catalog_hash for compatibility;
- introduce a separately named JCS catalog digest;
- include schema and policy digests after D-01/D-09/D-10 are approved;
- bind source commit/tree or source manifest digest in the execution receipt, not by pretending the catalog digest already includes source code;
- ensure TaskPlanner and ExecutionOrchestrator compare the exact intended declaration/schema/policy version fields;
- never accept a plan solely because the subject engine version string is unchanged.

No runtime plan format change is authorized by this document.

## 10. Findings

- DIG001 — capability_catalog uses json.dumps sorted compact JSON, not RFC 8785 JCS.
- DIG002 — current serializer defaults ensure_ascii=True, unlike JCS's as-is Unicode serialization for non-control code points.
- DIG003 — current serializer defaults allow_nan=True; this is a latent policy mismatch if numeric fields are later added, although the inspected current projection is not evidence that NaN/Infinity presently occur.
- DIG004 — Python sort_keys does not establish JCS UTF-16 property ordering for all Unicode keys.
- DIG005 — no duplicate-key validation is present in the catalog projection path; duplicate-key rejection is required at any raw-JSON parsing boundary before dict construction.
- DIG006 — JCS preserves array order; semantically unordered arrays require explicit projection-level sorting.
- DIG007 — current manifest_hash covers declarations but not source, handler code, schemas, policies, dependencies or oracle evidence.
- DIG008 — TaskPlanner/ExecutionOrchestrator manifest equality is declaration-snapshot binding, not complete source provenance.
- DIG009 — no RFC 8785 implementation or Python/TypeScript golden vectors were found in the inspected repository files.
- DIG010 — high-precision numeric representation and Unicode identity normalization must be decided separately from canonical serialization.

## 11. Standards references

- RFC 8785 — JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html
- RFC 7493 — The I-JSON Message Format: https://www.rfc-editor.org/rfc/rfc7493.html
- RFC 8259 — The JavaScript Object Notation (JSON) Data Interchange Format: https://www.rfc-editor.org/rfc/rfc8259.html
- ECMAScript specification, JSON serialization: https://tc39.es/ecma262/#sec-json.stringify
- RFC 8037 / JWS and related signature standards are not a substitute for defining this report's canonicalization contract.

## 12. Current status

- D-06: PENDING — current catalog hash is not JCS; cross-language digest contract not implemented.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No serializer, package, schema, test, dependency, source, API, CI, merge or deployment changes.

## 13. Next batch

**Batch 307 — D-07 Raw JSON Ingress Audit: Duplicate Keys, Body Limits, Non-Finite Numbers and Parse-Before-Validation Risks.**

- Inspect FastAPI/Starlette request parsing and the current API ingress path.
- Determine whether raw byte limits and duplicate-key/non-finite rejection happen before model validation.
- Define a safe strict JSON boundary without breaking guest/authenticated lesson access.
- Documentation-only; no middleware, decoder, tests, dependencies or API changes.
