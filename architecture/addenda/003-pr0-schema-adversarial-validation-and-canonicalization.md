# PR0 Schema Adversarial Validation and Canonicalization — Supplementary Research Addendum 003

**Document ID:** MINDLOOM-ARCH-ADD-003  
**Classification:** Supplementary research addendum 003; does not advance the batch sequence  
**Status:** IN_RESEARCH / DRAFT — adversarial validation plan; no schema, tests or fixtures created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Related scope:** PR0 source inventory, evidence graph, report integrity and security architecture.

---

## 1. Executive result

Batch 281 defines the report contract. This batch defines how to prove that the schema validator, canonicalizer and report consumers reject malformed or misleading evidence.

The critical distinction is between three independent validations:
1. **Structural validity:** the report conforms to the pinned JSON Schema dialect and schema version.
2. **Canonical byte validity:** the report is valid under the selected I-JSON profile and canonicalization algorithm, and its digest recomputes exactly.
3. **Semantic authority:** report status is justified by the underlying source, candidate, proof, invariant and completeness evidence.

Passing one layer does not imply passing the other two. In particular, JSON Schema cannot prove that a COMPLETE status is truthful unless the consumer independently recomputes the status from the evidence and versioned policy.

The JSON Schema Test Suite is a language-agnostic validator conformance suite and includes Draft 2020-12 tests. RFC 8785 supplies canonicalization and number/property-order test vectors. These external suites must be pinned by immutable commit/version and digest, not followed as a moving branch during a release. See:
- https://github.com/json-schema-org/JSON-Schema-Test-Suite
- https://www.rfc-editor.org/rfc/rfc8785.html

## 2. Three-gate validation pipeline

| Gate | Input | Required checks | Failure effect |
|---|---|---|---|
| G1 Schema | Parsed JSON value + pinned schema | Draft 2020-12, required fields, record unions, constraints, unknown critical fields | reject report |
| G2 Canonical bytes | Raw bytes + parsed value | UTF-8, duplicate keys, I-JSON, Unicode validity, canonical bytes, digest | reject report |
| G3 Semantic authority | Valid report + evidence graph | source hashes, record provenance, invariant inputs, status policy, snapshot identity | reject authoritative use |

Ordering:
1. Reject oversized input before parsing.
2. Parse with duplicate-key detection and strict Unicode handling.
3. Validate schema version and immutable schema digest.
4. Validate JSON Schema using the pinned dialect/validator.
5. Validate I-JSON and canonicalization profile.
6. Recompute projection digest.
7. Validate graph references and evidence provenance.
8. Recompute completeness/status from invariant outcomes.
9. Accept only if every required gate passes.

A consumer must not trust producer-supplied status, percentages, counts or digest strings without recomputation.

## 3. JSON Schema validator conformance

### 3.1 Official suite

The candidate validator must run the official JSON Schema Test Suite for Draft 2020-12 at a pinned repository commit. Record:
- suite commit SHA;
- suite tree SHA;
- included test directories;
- skipped test IDs and exact reasons;
- validator package/version;
- dialect registration;
- format configuration;
- run result and test count.

Do not claim full Draft 2020-12 support if tests are skipped for unsupported vocabularies, regular-expression differences, annotation collection or format behavior. Any skipped behavior used by the PR0 schema must be independently covered by a focused test.

### 3.2 Format behavior

The format keyword is not automatically an assertion in all Draft 2020-12 validator configurations. For required fields such as date-time, URI and UUID:
- use explicit lexical constraints where feasible;
- pin and test any format-assertion vocabulary;
- do not rely on an undocumented validator default;
- reject values that are structurally strings but semantically malformed where the report contract depends on them.

The official test suite's format behavior and validator configuration must be recorded separately from core schema conformance. See https://json-schema.org/draft/2020-12/json-schema-validation.

### 3.3 Closed and extensible objects

- Closed core objects reject unknown properties.
- Only designated extension containers permit arbitrary extension members.
- Extensions require namespace-like owner identifiers and an explicit criticality flag.
- Critical extensions that a consumer does not understand cause rejection.
- Non-critical extensions may be retained opaquely, but cannot alter status, identity, digest projection or proof semantics.
- A producer cannot smuggle a new status or record kind through an extension object.

### 3.4 Validator selection acceptance

A validator candidate is acceptable only if:
- official Draft 2020-12 suite passes all required tests;
- no required suite area is skipped without a replacement test;
- duplicate-key handling is performed by the parser layer before schema validation;
- format assertion behavior is explicit;
- unevaluatedProperties and applicator annotation semantics are correct for schemas that use them;
- deterministic errors are not required for canonical report bytes, but machine-readable error locations/codes are available for diagnostics;
- validator version and configuration are pinned.

## 4. Adversarial JSON parsing catalogue

| ID | Adversarial input | Expected result |
|---|---|---|
| J01 | Duplicate top-level status keys | reject before schema validation |
| J02 | Duplicate key using escaped equivalent spelling | reject before schema validation |
| J03 | Duplicate nested record_id keys | reject |
| J04 | Invalid UTF-8 byte sequence | reject |
| J05 | Lone high surrogate escape | reject under I-JSON/JCS profile |
| J06 | Unicode noncharacter in a key/value | reject under selected I-JSON profile |
| J07 | NaN token accepted by permissive parser | reject |
| J08 | Infinity/-Infinity | reject |
| J09 | Integer beyond exact interoperable range encoded as number | reject or schema-policy violation |
| J10 | Same exact integer represented as canonical decimal string | accept only for designated string field |
| J11 | Exponent notation where field requires decimal-string grammar | reject |
| J12 | Negative count or byte offset | reject |
| J13 | Floating-point count such as 1.0 | reject |
| J14 | Boolean used where integer is expected | reject |
| J15 | Empty string used for required digest | reject |
| J16 | Uppercase or malformed SHA-256 hex where lowercase required | reject |
| J17 | Path with ../ traversal | reject |
| J18 | Absolute path or drive-prefixed path | reject |
| J19 | Duplicate normalized path with different separators | reject |
| J20 | Unknown report major version | reject |
| J21 | Unknown critical feature | reject |
| J22 | Unknown non-critical extension | retain only in designated extension area |
| J23 | Extra field on closed core object | reject |
| J24 | Missing required schema_digest | reject |
| J25 | Record with zero or multiple matching record_kind variants | reject |
| J26 | Dangling relationship target | reject authoritative report |
| J27 | Invariant omits contributing record IDs | reject invariant |
| J28 | COMPLETE with a required invariant PARTIAL | reject semantic authority |
| J29 | COMPLETE with candidate unclassified count > 0 | reject semantic authority |
| J30 | PARTIAL relabeled COMPLETE without changing evidence | reject semantic authority |

Each case must assert gate, stable finding code, source/input location and whether diagnostic retention is permitted. These are proposed future test cases, not fabricated test results.

## 5. JCS canonicalization vector catalogue

### 5.1 Normative external vectors

The implementation must include the full applicable RFC 8785 examples:
- Appendix A canonicalizer examples;
- Appendix B IEEE-754 number serialization samples;
- Appendix C canonicalized JSON wire-format example;
- Section 3.2.3 property sorting sample.

Do not manually retype an incomplete subset and call it the RFC suite. Pin the RFC source and independently transcribe/verify expected bytes or use a trusted maintained vector corpus.

### 5.2 Number edge cases

Required vector classes:
- positive zero and negative zero;
- smallest positive and negative subnormal;
- largest finite positive and negative binary64;
- integers around the exact JavaScript integer boundary;
- exponent transition around 1e-6 and 1e21;
- adjacent representable values near 1e23;
- long decimal input that rounds to a binary64 value;
- NaN and positive/negative infinity rejection;
- huge integer string preservation.

Expected result:
- canonical bytes exactly match RFC 8785;
- non-finite values reject;
- exact identifiers/counters outside binary64 safe integer range are represented as strings by the report schema.

### 5.3 Property ordering and Unicode

Required vector classes:
- ASCII keys with prefix relationships;
- control characters;
- backslash and quotation mark;
- Latin extended characters;
- Euro sign;
- supplementary-plane emoji;
- Hebrew combining/diacritic characters;
- keys whose UTF-8, Unicode scalar and UTF-16 ordering would differ.

JCS orders property names by UTF-16 code units. A UTF-8 byte sort or locale sort is not a conforming substitute. The canonicalizer must preserve Unicode strings as supplied and must not apply NFC/NFKC normalization.

### 5.4 Canonical equivalence and non-equivalence

- Reordering object members must produce identical canonical bytes.
- Different input whitespace must produce identical canonical bytes.
- Equivalent JSON escape spellings for the same string value must produce identical canonical bytes after parsing.
- Different Unicode normalization sequences remain different strings and produce different canonical bytes.
- Array element reordering remains semantically significant unless the report projection explicitly sorts that array before canonicalization.
- Numeric lexical spellings that parse to the same binary64 value canonicalize to the same JCS representation.
- Decimal-string fields preserve lexical value and therefore are not numerically normalized.

### 5.5 Independent implementation agreement

A cross-language agreement gate must compare at least two independently maintained JCS implementations. The implementations must not share the same serializer code or rely on a common unverified wrapper.

Compare:
- canonical bytes, not only parsed object equality;
- SHA-256 digest of canonical bytes;
- rejection behavior for invalid Unicode and non-finite numbers;
- object property ordering for supplementary Unicode;
- number serialization at every RFC edge vector.

If implementations disagree, PR0 cannot publish a canonical digest until the discrepancy is resolved. A majority vote is not a valid oracle.

## 6. Digest and tamper tests

| ID | Mutation | Expected result |
|---|---|---|
| D01 | Change one source blob digest but not report digest | source-manifest semantic gate fails |
| D02 | Change one record attribute | projection digest mismatch |
| D03 | Change one relationship target | projection digest mismatch |
| D04 | Change invariant outcome from PASS to PARTIAL | digest mismatch and status recomputation |
| D05 | Change finding severity | digest mismatch |
| D06 | Change only diagnostic duration | canonical projection digest unchanged; diagnostic digest changes |
| D07 | Change only runner timestamp | canonical projection digest unchanged; execution receipt digest changes |
| D08 | Reorder set-like records without changing membership | projection canonical bytes unchanged after defined sort |
| D09 | Reorder source-order events | projection digest changes |
| D10 | Remove a source locator from a record | semantic provenance gate fails |
| D11 | Add unreferenced record to records array | projection digest changes; completeness policy evaluates it |
| D12 | Change schema digest but retain old schema version | schema identity mismatch |
| D13 | Recompute digest using ordinary JSON serializer rather than JCS | digest mismatch |
| D14 | Include projection_digest inside its own digest input | self-reference policy violation |
| D15 | Substitute a prior run's execution receipt | run/snapshot binding mismatch |

## 7. Consumer compatibility matrix

| Consumer class | Must understand | Unknown optional fields | Unknown critical feature | Unsupported major |
|---|---|---|---|---|
| Canonical verifier | schema, projection, JCS profile, all record/edge kinds | preserve/ignore only if explicitly safe | reject | reject |
| CI gate | canonical verifier + completeness policy | same as verifier | reject | reject |
| Diagnostic viewer | schema, finding and diagnostic types | display opaque metadata | show unsupported and block authoritative view | display unsupported |
| Archive/indexer | immutable identity, schema version, digests | retain opaque fields | quarantine | retain but not interpret |
| Migration tool | source and target schemas + explicit migration map | preserve only when defined | reject migration | reject |
| Downstream analytics | selected record types and source provenance | ignore only if contract says safe | reject query/result as incomplete | reject |

A diagnostic viewer may display an unsupported report for human inspection, but it must clearly mark it unverified and must not expose a COMPLETE badge based only on the producer's status field.

## 8. Status truth table

| Evidence condition | Permitted report status |
|---|---|
| All required source files verified; all candidates classified; all required proofs resolved; all invariants pass; schema/digest pass | COMPLETE |
| Required source missing or hash mismatch | FAILED |
| Required source parse error but remaining diagnostics collected | PARTIAL or FAILED according to fatality policy; never COMPLETE |
| Required candidate unresolved/dynamic/unsupported | PARTIAL |
| Candidate unclassified | FAILED |
| Proof DAG cycle | FAILED |
| Required invariant fails | PARTIAL or FAILED according to invariant severity; never COMPLETE |
| Schema invalid | FAILED |
| Canonical digest invalid | FAILED |
| Cancellation before commit | CANCELLED |
| Timeout before commit | TIMED_OUT |
| Crash before commit | INTERRUPTED |
| Diagnostic artifact successfully written | does not change underlying status |

The consumer recomputes this truth table from the report evidence and policy version. It must not infer completeness from a numeric percentage alone.

## 9. Schema evolution compatibility tests

For each supported major/minor version pair:
- validate producer output against the exact declared schema;
- validate old consumer behavior against new producer output;
- verify unknown optional fields are safely ignored only where permitted;
- verify unknown critical features cause rejection;
- verify changed enum semantics require a major version;
- verify new record kinds cannot be mistaken for old ones;
- verify migration creates a new digest and retains old artifact;
- verify projection ordering and record identity remain stable when the change is declared non-breaking.

Compatibility claims must be tested across actual consumer versions, not inferred from schema shape alone.

## 10. Failure and downgrade tests

- [ ] A PARTIAL report cannot be upgraded by changing only status.
- [ ] A FAILED report cannot be accepted by a consumer configured for COMPLETE-only mode.
- [ ] A diagnostic bundle cannot be passed to the canonical inventory verifier.
- [ ] A schema-valid but provenance-incomplete report is rejected by semantic gate.
- [ ] A digest-valid report with false completeness counts is rejected after recomputation.
- [ ] A report signed by an untrusted/unknown key is not accepted as authenticated provenance.
- [ ] An unsigned receipt is not described as signed or tamper-evident beyond its digest checks.
- [ ] A valid older report cannot be substituted for the requested current source snapshot.
- [ ] A newer schema cannot be interpreted using an older projection policy.
- [ ] A report with unknown critical extensions is rejected by CI gate.

## 11. Required conformance evidence package

Before schema/canonicalizer selection, retain:
- exact JSON Schema Test Suite commit and digest;
- exact JCS RFC test-vector source and digest;
- validator name/version/config;
- canonicalizer name/version/config;
- supported platform/runtime matrix;
- test runner adapter version;
- list of skipped external tests with reason and replacement evidence;
- cross-implementation byte comparison results;
- adversarial corpus version and digest;
- consumer compatibility matrix result;
- review approval record.

The conformance package is evidence about tooling behavior, not proof that source extraction is complete or correct.

## 12. New finding codes

- SCH001 — report schema version unsupported.
- SCH002 — schema digest does not match declared immutable schema.
- SCH003 — JSON Schema validator does not support a required 2020-12 behavior.
- SCH004 — required format assertion is not enforced.
- SCH005 — unknown critical feature or record kind.
- SCH006 — unknown property appears outside an extension container.
- SCH007 — record union is ambiguous or invalid.
- CAN001 — duplicate JSON object member.
- CAN002 — invalid UTF-8 or invalid Unicode scalar sequence.
- CAN003 — non-finite JSON number.
- CAN004 — number exceeds the declared exact interchange policy.
- CAN005 — canonical bytes differ across implementations.
- CAN006 — property ordering is not JCS UTF-16 order.
- CAN007 — implicit Unicode normalization detected.
- CAN008 — canonical digest mismatch.
- CAN009 — digest projection includes forbidden volatile fields.
- SEM001 — producer status contradicts evidence-derived status.
- SEM002 — COMPLETE report contains unresolved required candidate/proof.
- SEM003 — invariant omits exact contributing record IDs.
- SEM004 — unsupported critical extension accepted.
- SEM005 — report snapshot does not match requested source commit/tree.

## 13. Acceptance criteria

- [ ] Official Draft 2020-12 suite pinned and required tests pass.
- [ ] All schema-dependent skipped suite cases have replacement tests.
- [ ] RFC 8785 applicable vectors pass exactly.
- [ ] Cross-language JCS implementations agree byte-for-byte.
- [ ] Duplicate keys and escaped-equivalent duplicates are rejected.
- [ ] UTF-8, Unicode, number and property-order edge cases are covered.
- [ ] Schema-valid but semantically false COMPLETE reports are rejected.
- [ ] Unknown critical fields/features are rejected.
- [ ] Unknown optional fields are handled only under explicit extension rules.
- [ ] PARTIAL/FAILED/CANCELLED/TIMED_OUT/INTERRUPTED never satisfy COMPLETE-only consumer mode.
- [ ] Digest projection excludes diagnostics and execution metadata.
- [ ] Schema and projection version compatibility is tested, not assumed.

## 14. **Next batch**

Batch 358 — Continue the PR0 source inventory and evidence-closure sequence.


**Batch 283 — PR0 Threat Model, Trust Boundaries and Untrusted Repository-Source Handling.**

- Threat-model malicious or malformed repository source, Git metadata, test files and generated parser inputs.
- Define source path, symlink, submodule, LFS, archive and decompression safety.
- Specify parser process isolation, resource limits and output sanitization.
- Define trust boundaries for CI, artifact consumers and provenance receipts.
- Documentation-only; no parser, schema, tests, workflow or infrastructure changes.
