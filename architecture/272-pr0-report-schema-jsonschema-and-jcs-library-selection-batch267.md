# PR0 Report Schema Draft, JSON Schema Validator Compatibility and JCS Library Selection — Batch 267

**Document ID:** MINDLOOM-ARCH-272  
**Research batch:** 267  
**Status:** IN_RESEARCH / DRAFT — schema and tooling recommendation only; no implementation authorized  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 268–271

---

## 1. Executive summary

This batch evaluates the Batch 266 report contract against JSON Schema Draft 2020-12 and compares two Python RFC 8785 implementations.

### Recommended direction (not owner-approved)

1. Define the PR0 report schema as JSON Schema Draft 2020-12, with a fixed schema ID, strict object properties, explicit enums and reusable definitions.
2. Use Python jsonschema's Draft202012Validator for development/CI schema validation, pinned as a development-only tool. Do not add it to production requirements.
3. Prefer rfc8785 (Trail of Bits, pure Python, no runtime dependencies, Apache-2.0) as the leading JCS candidate, subject to exact-version pinning, source/license review and RFC conformance vectors. Keep jcs (Anders Rundgren-origin implementation, Apache-2.0) as a second candidate for differential verification, not a second production dependency.
4. Do not implement a custom JCS algorithm. Do not use json.dumps(sort_keys=True) as a substitute.
5. Keep schema validation and JCS canonicalization in the isolated PR0 audit-tool environment only. No runtime application dependency is justified.

No dependency, schema file, parser, test, workflow or application code was added.

## 2. Existing repository compatibility

Verified on main 58b2f5a...:
- requirements.txt has FastAPI, Pydantic, provider and voice packages; it has no jsonschema, rfc8785 or jcs.
- requirements-optional/science-core.txt is specifically for optional scientific computation and must not become the home for report-tooling packages.
- package.json includes Node/Next/React tooling but no JCS library.
- Existing CI uses Python 3.12 for the audited workflow run and standard-library unittest discovery. The parser job can use a dedicated pinned tooling requirements file without changing production requirements.

The existing CI Python job installs optional science-core packages for the broad test suite; PR0 should not inherit that environment. It should install only pinned audit-tool dependencies in a separate job, or use a lockfile with hashes.

## 3. JSON Schema Draft 2020-12

### 3.1 Why Draft 2020-12

The report is a versioned JSON evidence contract. Draft 2020-12 supports the structural constructs needed for strict, reusable record definitions, conditional branches and array/object validation. The official JSON Schema specification identifies Draft 2020-12 as a published dialect; Python jsonschema documents full support for it.

Schema header proposal:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://mindloom.example/schemas/ccm-report-1.0.0.schema.json",
  "title": "MindLoom Capability Coverage Manifest Report",
  "type": "object"
}
```

The example host is a placeholder; do not publish it as a live URL or dereference it. The schema should be stored in the repository and referenced by its immutable repository path/version.

### 3.2 Schema authoring rules

- Every object uses additionalProperties: false unless extension behavior is explicitly versioned.
- Every required property is listed in required; nullable fields use an explicit type union with null.
- Use $defs for reusable SourceLocation, SourceFile, Finding, Record, Relationship, UnresolvedSyntax, InvariantResult, ParserReceipt and Integrity structures.
- Use enums for status, record kind, resolution status, severity, evidence class and relationship kind.
- Use minLength, maxLength, minItems, maxItems, minimum, maximum, pattern and uniqueItems where they validate local structural constraints.
- Avoid regex-only validation for semantic identity, source-root containment, duplicate IDs across records, count reconciliation and cross-record ownership; those require semantic validation.
- Avoid default as an implicit mutation. JSON Schema validation does not fill absent fields.
- Avoid remote $ref resolution. Bundle all definitions locally; network resolution is unnecessary and prohibited in PR0.
- Pin the dialect and validator version. Do not accept unknown schema dialects silently.
- Keep report-format version and parser-grammar version distinct.

### 3.3 Important limits of JSON Schema

JSON Schema validates structure and local constraints. It does not prove source truth or cross-file correctness.

In particular:
- uniqueItems: true compares entire array items; it does not enforce uniqueness of a selected property such as record_id.
- JSON Schema cannot prove that a target_record_id points to an existing record without custom semantic logic.
- JSON Schema cannot prove that a record's source span matches file bytes or that a source SHA is correct.
- JSON Schema cannot calculate observed-vs-expected source inventory counts.
- JSON Schema cannot determine that an AST expression is truly a literal without the parser.
- JSON Schema format is annotation-oriented by default; the selected validator must explicitly enable format checking if the contract relies on it.

Therefore the acceptance pipeline must have two distinct validators:
1. structural Draft 2020-12 schema validation;
2. deterministic semantic/integrity validation over the report and source manifest.

### 3.4 Format handling

For required timestamps and hashes:
- prefer strict anchored patterns for 40-character hexadecimal Git commit IDs and 64-character lowercase SHA-256 digests;
- use explicit date-time format checking only if the validator's FormatChecker is enabled and its behavior is pinned;
- do not rely on a format keyword being enforced automatically;
- do not store timezone-naive timestamps;
- volatile timestamps remain outside the canonical inventory digest.

## 4. Validator comparison

### 4.1 Python jsonschema

Official documentation reports full support for Draft 2020-12 and exposes Draft202012Validator, check_schema, lazy validation and detailed error paths.

Advantages:
- explicit Draft 2020-12 validator;
- check_schema can validate the schema itself before validating reports;
- iter_errors can collect multiple structural failures deterministically after sorting;
- useful paths for stable error conversion;
- no need to enable optional format extras if the schema avoids relying on unsupported format behavior.

Costs/risks:
- not currently a direct project dependency;
- brings transitive packages and should remain development-only;
- validator error messages can vary across versions, so the report must map errors to stable internal finding codes and not hash raw human-readable messages;
- format checking is not automatically enabled merely because a schema contains a format keyword.

### 4.2 Pydantic v2

Pydantic is already in production requirements, but it is not a replacement for a Draft 2020-12 schema validator:
- Pydantic models validate Python data against Pydantic's own model semantics.
- Pydantic can generate JSON Schema, but generation is not equivalent to validating arbitrary JSON Schema documents against the full Draft 2020-12 meta-schema.
- Duplicating the report contract in Pydantic and JSON Schema would introduce two schemas unless one is generated from the other and parity-tested.

Recommendation: do not define a second independent Pydantic report model in PR0. Use the JSON Schema as the canonical report contract and a Draft 2020-12 validator in CI.

### 4.3 fastjsonschema and custom validators

Do not choose a validator based on speed alone. The PR0 report is small and CI-only; correctness and explicit Draft 2020-12 compatibility are more important than microbenchmark performance.

A custom hand-written validator would duplicate JSON Schema semantics and create a long-term maintenance burden. It is not recommended.

## 5. JCS implementation comparison

### 5.1 RFC 8785 requirements relevant to MindLoom

JCS creates deterministic UTF-8 canonical bytes for cryptographic hashing/signing. It constrains input to I-JSON:
- duplicate object property names are not permitted;
- strings must be valid Unicode;
- JSON numbers must be representable as IEEE-754 binary64;
- Unicode strings are preserved as-is (no normalization);
- object properties are recursively sorted using UTF-16 code-unit ordering;
- arrays retain their element order;
- NaN and infinities are rejected.

This is why Python json.dumps(sort_keys=True) is not JCS. Python key sorting and number/string serialization are not sufficient evidence of RFC 8785 compatibility.

### 5.2 Candidate A — rfc8785 (Trail of Bits)

Observed project characteristics:
- pure Python implementation;
- no runtime dependencies;
- Apache License 2.0;
- returns UTF-8 bytes;
- explicit canonicalization exceptions;
- project repository includes a test suite and security policy;
- repository metadata currently labels the package Beta;
- package README states behavioral comparability with the original reference implementation.

Strengths:
- small dependency footprint;
- explicit byte API is convenient for SHA-256;
- Apache-2.0 licensing is compatible with a normal third-party dependency review;
- avoids adding a transitive runtime tree.

Risks/open checks:
- Beta status means no assumption of production maturity;
- inspect exact release tag, source archive, hashes, provenance and changelog before pinning;
- confirm actual Python version compatibility from the selected release metadata; repository pyproject and package mirrors may report different minimums;
- run RFC Appendix B number vectors, Unicode/property-order vectors and original reference test corpus;
- differential-test against an independent implementation.

### 5.3 Candidate B — jcs (Anders Rundgren-origin Python package)

Observed PyPI metadata:
- package name jcs;
- Apache-2.0;
- Python >=3.8;
- latest PyPI release metadata surfaced as 0.3.0, dated 2026-11-06;
- one maintainer is listed;
- original project lineage references Anders Rundgren's canonicalization implementation and comprehensive test data;
- API returns canonicalized bytes.

Strengths:
- long-standing reference implementation lineage;
- explicit handling of Python arbitrary-precision integers: values that cannot be represented exactly in binary64 are rejected rather than silently rounded;
- release provenance metadata is available on PyPI for the surfaced release.

Risks/open checks:
- one listed maintainer increases continuity concentration;
- inspect release source and exact license files before pinning;
- verify package API and compatibility behavior against RFC vectors;
- do not assume two packages that share lineage are independent correctness oracles.

### 5.4 Recommendation

Select rfc8785 as the leading candidate for a dedicated PR0 audit-tool environment, but do not install it yet.

Before approval:
1. choose one exact release;
2. record wheel/sdist SHA-256 and source commit/tag;
3. review Apache-2.0 license and transitive dependency list;
4. run official RFC vectors and the reference implementation corpus;
5. differential-test with jcs;
6. test Unicode, escaped controls, astral characters, negative zero, exponent thresholds, integer safe range, duplicate input keys and non-finite values;
7. record the selected release and conformance report in the tool lock manifest.

If candidate A fails a vector, do not silently fall back to candidate B. Record the failure and investigate. If both differ, block JCS approval until a conforming implementation is selected.

## 6. Number and identifier policy

To avoid cross-language ambiguity:
- all opaque identifiers, counters, versions and source line numbers are JSON strings or bounded safe integers as appropriate;
- integer fields included in JCS must remain within the interoperable I-JSON safe integer range unless a separately specified decimal-string representation is used;
- no float is needed in the PR0 inventory schema;
- non-finite values are structurally prohibited;
- source line/column positions are non-negative bounded integers;
- report counts are bounded safe integers;
- hashes are lowercase hexadecimal strings;
- Unicode strings are not NFC/NFD normalized during canonicalization.

Do not include arbitrary scientific numeric results in the PR0 report.

## 7. Schema evolution policy

Proposed versioning:
- MAJOR: required field removal/rename, type change, enum semantic change, identity/digest algorithm change, or changed meaning of existing field.
- MINOR: additive optional field, new record kind, new finding code or optional metadata field where older validators can safely reject/ignore only through explicit version negotiation.
- PATCH: editorial description correction or non-semantic documentation update; no serialized output changes.

Because strict schemas use additionalProperties: false, additive MINOR versions require an explicit schema version bump and a validator that selects the exact schema version. Do not expect an older strict validator to accept new fields automatically.

Parser grammar version is independent:
- change grammar version when recognized source syntax changes;
- change report schema version when serialized contract changes;
- change both only if the extraction change also alters report structure or semantics.

Digest algorithm version is independent:
- changing from JCS to another algorithm or changing canonical projection requires a new integrity algorithm identifier and a versioned digest domain.

## 8. Proposed development-only dependency boundary

Do not change requirements.txt or requirements-optional/science-core.txt.

If PR0 is later authorized, use a separate audit-only dependency lock/requirements file for:
- jsonschema pinned to an exact tested release;
- rfc8785 pinned to an exact tested release;
- their complete transitive dependency hashes.

No package should be installed in the Render base API or production runtime. If the final toolchain can validate the schema and JCS without third-party packages only by reimplementing standards, that is not automatically safer; standards compliance must remain demonstrable.

## 9. Acceptance gates before package approval

### Schema
- [ ] $schema is Draft 2020-12.
- [ ] $id is stable and versioned.
- [ ] All object branches have strict property policies.
- [ ] Nullability and requiredness are explicit.
- [ ] No remote schema references.
- [ ] Schema passes Draft202012Validator.check_schema.
- [ ] Valid and invalid report fixtures cover every record/finding kind.
- [ ] Semantic validator checks cross-record uniqueness, references, source spans, hashes and counts.

### JCS
- [ ] Exact library release selected and pinned.
- [ ] License and source provenance reviewed.
- [ ] RFC Appendix B numeric vectors pass.
- [ ] RFC Unicode and property-order vectors pass.
- [ ] Original reference test corpus passes.
- [ ] Differential comparison with second candidate passes.
- [ ] Cross-language TypeScript golden vectors are recorded for future use.
- [ ] JCS canonical bytes are exactly UTF-8 and SHA-256 input is byte-for-byte reproducible.

### Dependency scope
- [ ] Audit-only lockfile; no production requirements edit.
- [ ] Transitive dependencies pinned with hashes.
- [ ] No science-core packages installed in parser job.
- [ ] No network needed at parser runtime.
- [ ] Artifact contains dependency versions and wheel hashes.

## 10. External references

- RFC 8785 — JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html
- Trail of Bits rfc8785.py: https://github.com/trailofbits/rfc8785.py
- PyPI rfc8785: https://pypi.org/project/rfc8785/
- PyPI jcs: https://pypi.org/project/jcs/
- Python jsonschema documentation: https://python-jsonschema.readthedocs.io/en/stable/
- JSON Schema specification: https://json-schema.org/specification

## 11. Next batch

**Batch 268 — PR0 Dependency Provenance, Exact Release Pinning and Cross-Implementation Conformance Test Plan.**

- Inspect exact package release artifacts, hashes, license files, source tags and provenance for the selected JCS candidates.
- Compare JCS candidate outputs against RFC 8785 Appendix B and the upstream reference corpus.
- Finalize a minimal audit-only lock proposal without modifying project requirements.
- Define cross-language canonical-byte golden vectors for Python and TypeScript.
- Documentation-only; no dependency install, schema file, parser, tests or workflow changes.

No schema file, parser, tests, fixtures, dependency, CI workflow, source, API, database, migration, merge or deployment changed in this batch.
