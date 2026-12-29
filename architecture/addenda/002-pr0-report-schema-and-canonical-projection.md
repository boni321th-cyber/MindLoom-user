# PR0 Report Schema and Canonical Projection — Supplementary Research Addendum 002

**Document ID:** MINDLOOM-ARCH-ADD-002  
**Classification:** Supplementary research addendum 002; does not advance the batch sequence  
**Status:** IN_RESEARCH / DRAFT — report contract specification; no schema file or validator created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Related scope:** PR0 source inventory, evidence graph, report integrity and security architecture.

---

## 1. Executive result

PR0 requires one versioned, machine-readable report contract. The report must let consumers distinguish source evidence, derived claims, verification outcomes, diagnostics and execution provenance without treating them as interchangeable.

Recommended separation:
1. **Canonical inventory projection:** deterministic source/evidence records, proof edges, invariants and findings.
2. **Diagnostic projection:** partial/unresolved work, parser errors, timing/resource counters and safe diagnostic context.
3. **Execution receipt:** run identity, toolchain, CI context, publication status and artifact digest.
4. **Manifest:** exact files in the bundle, byte sizes and cryptographic digests.

Only the canonical inventory projection is the subject of the stable report digest. Volatile timestamps, hostnames, elapsed times, runner IDs, stack traces and publication retries belong outside it. The report is not a general event log and must not become a second source of truth for runtime registry behavior.

JSON Schema Draft 2020-12 is the proposed structural contract format, subject to an implementation compatibility spike. It supports vocabularies and applicator/validation semantics; unknown required vocabularies must not be silently ignored. The I-JSON profile and RFC 8785 JCS constraints must be considered separately from JSON Schema validation. See:
- https://json-schema.org/draft/2020-12/json-schema-core
- https://json-schema.org/draft/2020-12/json-schema-validation
- https://www.rfc-editor.org/rfc/rfc7493.html
- https://www.rfc-editor.org/rfc/rfc8785.html

## 2. Contract identity and versioning

Every report carries:
- report_format: stable media/format identifier;
- schema_version: explicit semantic version for the report contract;
- schema_uri: immutable schema identifier or pinned repository schema path;
- schema_digest: SHA-256 of the canonical schema bytes;
- extractor_contract_version: EX01–EX18 grammar version;
- candidate_detector_version: CD001–CD048 detector version;
- binding_proof_version: P1–P7 proof rules version;
- report_projection_version: exact selection/order rules for canonical content;
- canonicalization_profile: named JCS/I-JSON profile or explicitly versioned alternative.

The schema URI must resolve to an immutable version. A moving branch URL is not a schema identity. Schema digest is authoritative for the exact bytes used.

### 2.1 Semantic version rules

- **Major:** incompatible meaning, removed/renamed required fields, changed identity semantics, changed enum meaning, or altered canonical projection.
- **Minor:** additive optional fields, additive record types that old consumers can safely ignore under the negotiated policy, or new non-breaking diagnostic categories.
- **Patch:** clarifications or schema constraints that do not alter accepted valid instances or canonical semantics. A patch must not silently tighten validation for previously valid reports.
- A change to canonicalization, record identity or ordering is at least a major report projection change even if JSON shape is unchanged.

The version string alone is insufficient: consumers verify schema digest and supported projection version.

### 2.2 Compatibility policy

- Producer emits exactly one declared schema/projection version.
- Consumer declares supported major versions and known required feature identifiers.
- Unknown optional fields may be ignored only if the enclosing schema/version explicitly permits that behavior.
- Unknown record kinds or critical features cause consumer rejection, not silent omission.
- Unknown non-critical finding codes may be retained as opaque findings but cannot be used to downgrade a COMPLETE report.
- No consumer may reinterpret a field based on a newer producer version without an explicit migration.
- Schema migration creates a new canonical projection; it must not mutate or rewrite the original immutable report.

## 3. Canonical report top-level shape

The canonical projection contains these top-level members:

| Member | Required | Purpose | Volatile? |
|---|---:|---|---:|
| report_format | yes | Contract identifier | no |
| schema_version | yes | Semantic version | no |
| schema_uri | yes | Immutable schema reference | no |
| schema_digest | yes | Schema bytes identity | no |
| projection_version | yes | Canonical projection semantics | no |
| canonicalization_profile | yes | Canonical bytes profile | no |
| snapshot | yes | Git commit/tree/source manifest identity | no |
| parser_contract | yes | Python/parser/detector/extractor config identity | no |
| status | yes | COMPLETE/PARTIAL/FAILED etc. | no |
| source_manifest | yes | Required files and blob digests | no |
| records | yes | Extracted source records | no |
| relationships | yes | Provenance and semantic edges | no |
| invariants | yes | Count/parity/completeness outcomes | no |
| findings | yes | Stable findings linked to evidence | no |
| completeness | yes | Scope/candidate/resolution coverage summary | no |
| projection_digest | no, computed externally | Digest of the defined digest-excluded projection | derived |

The execution receipt, timings and diagnostics are deliberately absent from this canonical shape.

## 4. Snapshot and parser contract

### 4.1 Snapshot

Required fields:
- repository identifier;
- full commit SHA;
- root tree SHA;
- source manifest digest;
- fixed application source path list digest;
- dynamic test-source-set path list digest;
- Git object format identifier;
- source encoding policy;
- submodule/LFS/symlink policy.

Branch names and tags are descriptive metadata only; they are not immutable source identities. The report's authority binds to commit/tree/blob identities.

### 4.2 Parser contract

Required fields:
- implementation name and exact version;
- Python implementation and full version/build;
- AST grammar/runtime version;
- platform and architecture only if they affect parser behavior;
- source decoding rules;
- AST traversal order version;
- candidate detector registry digest;
- extractor grammar digest;
- binding proof rules digest;
- limits configuration digest;
- schema validator name/version;
- canonicalizer name/version.

Environment values that may reveal secrets or host-specific paths must not be serialized. OS/platform details belong in the execution receipt unless they materially change the canonical parse contract.

## 5. Source manifest schema

Each source manifest entry includes:
- normalized repository-relative path;
- Git tree entry mode;
- Git object type;
- Git blob object ID;
- raw byte length;
- raw SHA-256;
- source role (required application, required test, explicit exclusion);
- acquisition and parse state;
- source encoding result;
- symlink/submodule disposition.

Rules:
- paths use repository-relative POSIX separators regardless of runner OS;
- path traversal, absolute paths, NUL and ambiguous normalization are rejected;
- case-sensitive path identity follows Git tree semantics;
- source byte digests are computed over raw bytes before decoding;
- file order is lexicographic over UTF-8 byte representation of normalized paths, not locale order;
- duplicate normalized paths are fatal;
- no source contents are embedded in the public report by default.

A test file added or removed changes the dynamic test-source-set digest even if the fixed application manifest is unchanged.

## 6. Record model

All records use a discriminated union with record_kind. Every record must include:
- record_id;
- record_kind;
- semantic_key;
- source_locator_ids;
- extractor_id;
- extractor_rule_version;
- resolution_class (R0–R5 or explicitly defined non-resolution status);
- record_status;
- evidence_confidence_class;
- attributes object constrained by record_kind schema.

### 6.1 Record identity

Semantic identity must not depend on line number or formatting. Recommended key composition:
- record kind;
- canonical subject identity, if applicable;
- capability/tool/route/validator/test semantic identifier;
- owning scope/class/function identity where needed;
- source role when the same literal occurs in multiple contexts.

The record_id is derived from a domain-separated hash of the semantic key plus identity version. Source locators are attached separately. A moved declaration can retain semantic identity while source locator and proof receipt change.

### 6.2 Source locator

Required:
- blob SHA;
- raw SHA-256;
- normalized path;
- start/end byte offsets;
- start/end line and column as diagnostic coordinates;
- AST node type;
- locator version.

Byte offsets are the stable coordinates within the exact blob. Line/column are useful for display but must not be the only locator. If Python AST offsets are UTF-8 byte offsets, the implementation must preserve and test that convention rather than treating them as Unicode code-point offsets.

### 6.3 Resolution semantics

- R0: exact literal.
- R1: exact local symbol binding.
- R2: exact versioned pattern proof.
- R3: partial resolution.
- R4: dynamic runtime value.
- R5: unsupported syntax.

R3/R4/R5 are visible unresolved evidence, not successful records for completeness. A candidate can be reported without a resolved semantic record; the candidate ledger must retain it.

## 7. Relationship model

Every relationship includes:
- relationship_id;
- edge_kind;
- source_node_id;
- target_node_id or unresolved_target_ref;
- source_locator_ids;
- rule_version;
- resolution_status;
- proof_receipt_id, where applicable.

The edge kind registry is closed per projection version. New edge kinds require a schema/projection version update or an explicitly declared extension mechanism. No relationship may be created from name similarity alone.

## 8. Invariant model

Each invariant includes:
- invariant_id;
- invariant_version;
- invariant_class;
- outcome (PASS, FAIL, PARTIAL, NOT_EVALUATED);
- exact input record/relationship IDs;
- expected value and observed value, using safe exact representations;
- comparison policy;
- source/proof dependencies;
- finding IDs.

Invariant classes include:
- manifest completeness;
- factory/alias parity;
- direct/shared/inherited capability counts;
- router parity;
- validator parity;
- API subject/persistence parity;
- test-reference coverage;
- proof graph integrity;
- canonical report consistency.

A count without its exact contributing record IDs is not auditable and must not be considered a valid invariant result.

## 9. Finding model

Each finding includes:
- finding_id;
- finding_code;
- severity (INFO, WARNING, ERROR, FATAL);
- category;
- stable summary code/message key;
- source locator IDs;
- related graph node IDs;
- extractor/detector/proof rule version;
- report effect;
- remediation hint code, if defined.

Do not put raw exception messages, stack traces, source snippets, tokens, environment variables or user content in canonical findings. Restricted CI logs can contain a correlated opaque error ID and a redacted stack trace.

Finding IDs should be deterministic from finding code, source locator identity and affected semantic node IDs. Multiple findings with the same code but different source locations remain distinct.

## 10. Completeness summary

The report records exact numerators and denominators, not only rounded percentages:
- required source files expected/acquired/hash-verified/parsed;
- test-source paths expected/acquired/parsed;
- AST nodes traversed;
- candidate nodes discovered/classified/unclassified;
- resolved R0/R1/R2 records;
- unresolved R3/R4/R5 candidates;
- required relationships resolved/unresolved;
- invariants passed/failed/partial/not-evaluated.

Ratios may be derived by consumers. Never round a percentage into a value that could imply 100% when the exact count is incomplete.

Completeness status is computed from a versioned policy table. A producer cannot set status to COMPLETE independently of its invariant outcomes.

## 11. Diagnostic projection

Diagnostics are a separate object/file and include:
- run_id;
- terminal state;
- stage attempt records;
- failure codes;
- safe error IDs;
- counts of skipped/not-evaluated work;
- resource-limit outcomes;
- bounded duration metrics;
- redaction status;
- partial record references.

Diagnostics may be non-deterministic and must not affect projection_digest. They still require schema validation and a separate digest. Diagnostic artifacts are always non-authoritative.

## 12. Execution receipt

The execution receipt includes:
- report and manifest digests;
- run ID;
- CI provider/workflow/run identity;
- runner image/toolchain identity;
- start/end timestamps;
- publication outcome;
- artifact location/identifier;
- verification outcome;
- optional signer/attestation identity.

Timestamps and runner IDs are not included in canonical inventory bytes. The receipt must never claim a signature or SLSA level unless cryptographic verification and required provenance controls actually exist.

## 13. JSON, Unicode and numeric profile

### 13.1 Parsing and duplicate keys

- Input and output JSON are UTF-8.
- Duplicate object member names are rejected during parsing, before schema validation.
- Escaped and literal forms that decode to the same key are duplicates.
- No parser may silently retain the last duplicate key.
- Unpaired surrogate and Unicode noncharacter handling follows the selected I-JSON profile.
- Source-derived strings are preserved exactly; no NFC/NFKC or case normalization is applied unless a field-specific semantic rule explicitly defines a normalized companion value.

I-JSON requires UTF-8 and prohibits duplicate member names; it also warns that numbers outside IEEE-754 binary64 safe interchange can lose precision. See https://www.rfc-editor.org/rfc/rfc7493.html.

### 13.2 Numeric fields

- Counts and bounded counters may be JSON integers only within the interoperable exact integer range.
- Large Git offsets, timestamps, identifiers or exact counters use decimal strings with schema-defined lexical grammar.
- Floating-point measurements are not needed for the static inventory's primary identities; if any are introduced, NaN/Infinity are rejected and rounding/tolerance semantics are explicit.
- Decimal strings are not silently coerced to JSON numbers.
- Hashes and object IDs are strings with exact algorithm-qualified formats.

### 13.3 Canonical ordering

- Arrays representing sets are sorted by their documented stable key.
- Arrays representing source order retain source order and include explicit order semantics.
- Object member order is handled by the canonicalization profile, not by ad hoc serializer behavior.
- No locale-sensitive sorting.
- Unicode code-point sequences are preserved without normalization.
- JCS property ordering and primitive serialization must be implemented by a conforming canonicalizer, not approximated with ordinary JSON serialization.

## 14. JSON Schema design requirements

- Pin Draft 2020-12 with explicit $schema.
- Use $id values that identify immutable schema versions.
- Use $defs for shared record and locator definitions.
- Use oneOf/discriminator-style record_kind validation for record variants.
- Use required for mandatory members; properties alone do not make a field mandatory.
- Use additionalProperties: false at closed contract boundaries, while permitting forward-compatible extensions only in explicitly designated extension objects.
- Use unevaluatedProperties only with a validator that correctly implements the 2020-12 annotation/applicator semantics.
- Pin the validator version and run official test-suite compatibility tests before selecting it.
- Do not rely on format as an assertion unless the validator is configured and verified to assert the required formats.
- Avoid custom vocabularies in v1 unless a concrete constraint cannot be expressed safely with standard keywords.
- Unknown required vocabularies must cause schema processing to fail.

JSON Schema's required keyword is distinct from properties; 2020-12 defines additionalProperties and unevaluatedProperties interactions through evaluation annotations. The validator implementation must match the selected dialect. See https://json-schema.org/draft/2020-12/json-schema-core and https://json-schema.org/draft/2020-12/json-schema-validation.

## 15. Canonical projection algorithm

The canonical projection is created from a typed in-memory model, not by hashing an arbitrary diagnostic bundle.

1. Validate source snapshot and parser contract.
2. Validate record and relationship identities.
3. Sort set-like arrays by their declared stable key.
4. Preserve source-order arrays where semantically meaningful.
5. Remove volatile diagnostics/execution metadata.
6. Build the exact projection object according to projection_version.
7. Validate the projection against the pinned JSON Schema.
8. Validate I-JSON constraints and duplicate-key policy.
9. Canonicalize using the named canonicalization profile.
10. Hash with domain separation.
11. Store the projection bytes and digest in the immutable generation.
12. Re-read and recompute the digest before publication.

The digest input must be specified as a named projection excluding projection_digest itself, to avoid recursive self-reference.

## 16. Schema migration and negotiation

- A major schema change creates a new immutable schema document and projection version.
- Existing reports remain byte-for-byte unchanged.
- A migration tool, if ever required, reads the old schema version and emits a new report with a migration receipt linking old digest to new digest.
- The migrated report is a new artifact, not a replacement of the original.
- A migration must preserve original source locators and record identities where semantics are unchanged.
- If a field's meaning changes, assign a new field or record kind; do not repurpose the old name.
- Consumers must reject unsupported major versions and unknown critical features.
- A minor version is backward-compatible only if older consumers can safely ignore every added optional field/record under an explicit feature negotiation rule.

## 17. Acceptance tests to implement only after approval

- [ ] Every top-level required member is enforced by the pinned schema.
- [ ] Every record_kind validates against exactly one variant.
- [ ] Duplicate keys, including escaped-equivalent keys, are rejected.
- [ ] Large integers and binary64 edge values follow the declared profile.
- [ ] Unicode strings are preserved without implicit normalization.
- [ ] Set-like arrays are deterministically sorted; source-order arrays retain order.
- [ ] Unknown critical record kinds/features are rejected.
- [ ] Unknown optional diagnostic fields follow the declared extension policy.
- [ ] Canonical projection excludes timestamps, hostnames, timing and raw stack traces.
- [ ] Digest recomputes identically across independent supported implementations.
- [ ] Schema digest and projection version are checked by consumers.
- [ ] A major schema change does not mutate old reports.
- [ ] Migration produces a new artifact with an explicit source-digest link.
- [ ] COMPLETE cannot be asserted when a required invariant is PARTIAL/NOT_EVALUATED.
- [ ] Diagnostic and execution receipt digests cannot be mistaken for canonical inventory digest.

These are future acceptance requirements; no schema, validator or test has been created or run in this batch.

## 18. Open decisions

- Exact report_format URI and immutable schema hosting path.
- Whether the first implementation should use a single JSON report plus separate receipt files, or a multi-file generation manifest.
- Exact record-kind union after the EX01–EX18 implementation contract is frozen.
- Whether report major/minor versions follow strict SemVer or a simpler integer schema version plus projection version.
- JSON Schema validator candidate and official test-suite result.
- JCS cross-language implementation compatibility and test vectors.
- Whether unknown non-critical finding codes can be retained as opaque data in the first consumer.

## 19. **Next batch**

Batch 357 — Continue the PR0 source inventory and evidence-closure sequence.


**Batch 282 — PR0 Schema Adversarial Validation, Canonicalization Test Vectors and Consumer Compatibility Matrix.**

- Define adversarial schema payloads: duplicate keys, malformed Unicode, large numbers, unknown fields, invalid unions and misleading status claims.
- Specify cross-implementation canonicalization vectors and digest reproducibility gates.
- Define consumer compatibility matrix across schema/projection versions and unknown critical features.
- Establish negative tests proving PARTIAL/FAILED reports cannot be accepted as COMPLETE.
- Documentation-only; no schema, parser, tests, workflow or artifact changes.
