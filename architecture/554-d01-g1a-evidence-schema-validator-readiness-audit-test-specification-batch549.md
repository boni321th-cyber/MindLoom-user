# D-01 G1-A Evidence Schema Implementation Readiness Audit and Validator Test Specification — Batch 549

**Document ID:** MINDLOOM-ARCH-554  
**Research batch:** 549  
**Status:** IN_RESEARCH / DRAFT — implementation readiness and test specification; no schemas, validator or tests created  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 535–553  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

The evidence architecture now has a documented schema model, claim registry, canonicalization/signature protocol, provider-specific export contracts, threat model and readiness gates. This batch assesses what is stable enough to implement later and defines the real validator tests required before accepting any evidence package.

**Result:** the conceptual contract is sufficiently mature to prepare a validator design, but implementation is not yet authorized or design-frozen. Several choices remain open: schema IDs and exact field definitions, signature algorithm/trust root, canonicalizer implementation, provider export shape, owner authority records, secret-scanner coverage and actual provider evidence.

No schema JSON, parser, canonicalizer, signature verifier, scanner, test, fixture, dependency or CI workflow is created in this batch.

## 2. Implementation readiness classification

| Component | Design maturity | Implementation status | Remaining blocker |
|---|---|---|---|
| Common EvidenceRecord | DRAFT stable | NOT IMPLEMENTED | exact required/optional fields and schema IDs |
| Provider-specific schemas | DRAFT | NOT IMPLEMENTED | owner export contracts and actual sanitized examples |
| Claim registry | DRAFT stable | NOT IMPLEMENTED | final claim semantics and gate mapping review |
| Evidence classes E0–E6 | DRAFT stable | NOT IMPLEMENTED | semantic class validator and reviewer acceptance |
| Manifest | DRAFT | NOT IMPLEMENTED | final package/artifact layout and digest boundary |
| JSON parsing | requirements defined | NOT IMPLEMENTED | parser choice and duplicate-key handling |
| JSON Schema validation | Draft 2020-12 selected | NOT IMPLEMENTED | validator library/version and format policy |
| JCS canonicalization | RFC 8785 selected | NOT IMPLEMENTED | implementation and official test vectors |
| SHA-256 digest | selected | NOT IMPLEMENTED | domain prefix/version freeze |
| DSSE envelope | selected | NOT IMPLEMENTED | payloadType, algorithm, trust root and key lifecycle |
| Claim/provenance verifier | DRAFT | NOT IMPLEMENTED | graph rules and contradiction adjudication |
| Freshness/coherence | DRAFT | NOT IMPLEMENTED | actual provider anchor fields and TTL measurement |
| Secret/data scanner | DRAFT | NOT IMPLEMENTED | detection corpus, false-negative evaluation and quarantine |
| Signature trust | DRAFT | NOT IMPLEMENTED | authorized identity/key registry and revocation |
| Owner approval | DRAFT | NOT IMPLEMENTED | authenticated approval channel and authority evidence |
| Independent reviewer | DRAFT | NOT IMPLEMENTED | reviewer assignment and independence proof |

## 3. Validator pipeline

The implementation, when separately authorized, should use a deterministic, staged pipeline:

1. **Intake gate:** allowlisted artifact types, byte limits and quarantine.
2. **Byte parser:** strict UTF-8/JSON parsing, duplicate-key detection, nesting/size limits, reject non-finite numbers.
3. **Structural validation:** exact JSON Schema Draft 2020-12 and version/extension rules.
4. **Canonicalization:** RFC 8785 JCS on sanitized JSON only.
5. **Digest verification:** raw artifact/source digests and canonical record/manifest digests.
6. **Signature verification:** DSSE signature over exact payload type and payload bytes, using independently configured trust.
7. **Provenance graph:** IDs, source revisions, references, parent records and artifact edges.
8. **Claim entailment:** evidence class, claim ID, scope and method compatibility.
9. **Temporal validation:** timestamp semantics, uncertainty, anchor stability and freshness.
10. **Completeness validation:** expected/observed sets, pagination, counts, resource coverage.
11. **Redaction validation:** secret/student-data scan and policy receipt.
12. **Review validation:** reviewer identity/independence and exact package digest.
13. **Final decision:** COMPLETE, PARTIAL or REJECTED with machine-readable findings.

Each stage must preserve the exact input digest and emit a deterministic stage receipt. A later stage must not mutate earlier evidence bytes.

## 4. Strict parser requirements

- reject duplicate JSON object keys before schema validation;
- reject invalid UTF-8 and invalid Unicode/surrogate sequences;
- reject NaN, Infinity and -Infinity;
- reject excessive nesting, oversized arrays/objects and oversized strings;
- reject noncanonical numeric representations where exact identity matters;
- distinguish missing, null, empty and false values;
- reject unknown critical schema versions/fields;
- never auto-coerce strings to numbers, timestamps or booleans;
- never evaluate embedded expressions, scripts, SQL or links;
- parse only after quarantine and size/type checks;
- no network or filesystem traversal based on untrusted JSON fields.

JSON Schema cannot detect duplicate keys after a conventional parser has silently overwritten them; duplicate-key rejection belongs in the byte parser and must be tested before schema validation.

## 5. Schema validation test specification

### 5.1 Positive tests
- one valid record for each provider record type;
- valid E0–E6 record with required provenance;
- valid manifest with all referenced artifacts/records;
- valid claim references and resource selectors;
- valid redaction receipt;
- valid partial package with explicit NOT_EVALUATED items;
- valid stale/contradictory record set that remains PARTIAL/CONFLICT, not COMPLETE.

### 5.2 Negative tests
- missing required field;
- unknown provider/record type/status/evidence class;
- unsupported schema major version;
- wrong data type;
- empty required identifier;
- invalid timestamp/offset;
- malformed digest or unsupported algorithm;
- additional unapproved field;
- dangling evidence reference;
- duplicate evidence ID;
- duplicate artifact path;
- duplicate claim ID;
- wrong resource type for provider;
- E0 record claiming runtime configuration;
- manifest with self-referential digest;
- partial evidence marked COMPLETE.

### 5.3 Cross-field invariants
- RENDER_ENV_NAMES requires `value_captured=false`;
- SUPABASE_CATALOG requires `application_rows_captured=false`;
- E0 source declaration requires commit/tree/blob provenance;
- E2 requires authenticated read method and resource scope;
- E3 requires credential permission manifest and authority provenance;
- E4 requires runtime resource/revision and observation time;
- E5 requires protocol, environment and result digest;
- E6 requires reviewer identity, exact package digest and authorization;
- every claim ID resolves to claim registry;
- every finding closure references a closure artifact;
- no owner approval is inferred from reviewer acceptance.

## 6. Canonicalization and digest test specification

### 6.1 JCS tests
Use official RFC 8785 test vectors and independent implementations:
- object key ordering;
- UTF-16 code-unit ordering;
- Unicode strings preserved without normalization;
- array order preserved;
- number formatting and IEEE-754 edge cases;
- high-precision integers represented as strings;
- duplicate property rejection;
- non-finite numbers rejected;
- invalid Unicode rejected;
- canonical bytes stable across supported runtime/platform.

### 6.2 Digest tests
- raw source blob digest differs from canonical sanitized record digest by object type;
- manifest digest excludes its own digest/signature envelope;
- domain separation prefix is exact and versioned;
- one-byte mutation changes digest;
- path/content mismatch rejected;
- source SHA-1 Git object ID is not confused with SHA-256 evidence digest;
- artifact omission/extra file changes package digest;
- redaction before canonicalization changes sanitized digest;
- secret value is never included in digest input.

### 6.3 Independent oracle
For each JCS/digest vector:
- compare output against official vectors;
- compare SHA-256 against an independent system implementation;
- run cross-platform deterministic tests;
- preserve expected bytes and expected digests in reviewed fixtures.

## 7. DSSE and trust verification test specification

Positive:
- valid envelope, exact payload type and trusted authorized key;
- valid signature with correct expiry and revocation state;
- valid payload whose canonical bytes equal the declared JCS form;
- multiple signatures where the trust policy requires a threshold.

Negative:
- modified payload byte;
- modified payloadType;
- wrong key;
- unknown key ID;
- key ID spoofing;
- expired certificate/key;
- revoked key;
- valid signature from unauthorized reviewer;
- valid reviewer signature presented as owner approval;
- invalid base64;
- malformed envelope;
- parser receives bytes different from the verified payload;
- signature checked after parsing/transformation;
- signature algorithm outside the allowlist.

The verifier must distinguish:
- cryptographic signature valid;
- signer identity established;
- signer authorized for the claim;
- owner approval valid;
- package facts supported.

These are separate booleans/results.

## 8. Provenance and claim-graph tests

- source file path and blob SHA match frozen tree;
- provider record points to exact resource ID;
- linkage edge has both endpoint records;
- no orphan artifact;
- no duplicate resource identity within one snapshot;
- E0 cannot satisfy E4;
- E2 cannot prove credential read-only;
- E3 cannot prove behavior;
- signature cannot prove truth;
- owner confirmation cannot replace provider resource ID where provider evidence is available;
- migration source digest, provider version/timestamp history and schema fingerprint remain separate;
- missing permission visibility produces PARTIAL;
- contradictory records preserve both and block dependent gates;
- stale dependency invalidates downstream claims;
- no transitive inference unless explicitly registered.

## 9. Temporal and completeness tests

- provider anchor stable before/after;
- anchor changed mid-pagination;
- missing final cursor;
- duplicate cursor;
- provider returns empty page with nonterminal cursor;
- clock uncertainty intervals overlap;
- timezone-free timestamp;
- wall clock rollback;
- future provider timestamp;
- mutable claim exceeds TTL;
- immutable Git blob remains valid after branch ref advances;
- provider migration history and schema fingerprint disagree;
- Render deploy status changes during snapshot;
- package mixes evidence from two run IDs;
- incomplete inventory marked COMPLETE.

## 10. Secret/data-minimization tests

Use synthetic canary values only in isolated test fixtures:
- GitHub token-shaped canary;
- Render API key-shaped canary;
- Supabase secret/service-role/JWT canary;
- PEM/private key canary;
- password-bearing database URI canary;
- generic high-entropy token;
- student email/phone/name canary;
- sample lesson/assessment row canary;
- hidden PDF attachment and screenshot OCR canary.

Tests must verify:
- scanner detects each class;
- no detected value appears in stdout/stderr/logs/error messages;
- quarantine is enforced;
- sanitized export contains key name/presence/secret boolean only;
- no low-entropy secret hash is stored;
- false positives on public/publishable key formats are classified correctly;
- function bodies/comments/default expressions are scanned;
- no student rows enter the evidence package.

Synthetic canaries are security test fixtures, not dummy MindLoom engine tests or fabricated production evidence.

## 11. Fuzzing, mutation and resource tests

- fuzz JSON parser and schema validator with bounded inputs;
- mutate every required field and enum;
- mutate digest/signature bytes;
- mutate resource IDs and provider links;
- mutate pagination cursors and timestamps;
- fuzz Unicode and number serialization;
- test depth/size/array caps;
- test archive traversal/zip bomb rejection;
- test OCR low-confidence path;
- test malformed DSSE envelope and invalid signature;
- test deterministic output across repeated runs.

Resource tests must prove:
- memory cap;
- CPU/wall-clock cap;
- file/response byte cap;
- no network egress;
- no unbounded recursion;
- no raw secret retention;
- deterministic failure on budget exhaustion.

## 12. Test coverage matrix

| Validator layer | Positive coverage | Negative coverage | Independent oracle |
|---|---|---|---|
| Intake/parser | valid JSON/file types | malformed, duplicate keys, bombs, invalid Unicode | strict parser vectors |
| JSON Schema | all record types | missing/extra/wrong fields | meta-schema validator |
| JCS | canonical vectors | numeric/Unicode/key-order mutations | RFC 8785 vectors + second implementation |
| SHA-256 | valid artifact/manifest | byte/path/self-reference mismatch | independent SHA-256 tool |
| DSSE | trusted signature | wrong bytes/key/type/authority/revocation | DSSE reference vectors |
| Provenance | complete graph | dangling/duplicate/cross-resource links | independent graph checker |
| Claims | valid E0–E6 mapping | overclaim/prohibited inference | claim registry |
| Temporal | coherent anchors | drift/overlap/stale | independent clock/anchor receipt |
| Coverage | complete expected set | missing page/item/visibility | independent expected-set source |
| Redaction | clean export | secrets/PII/student rows | canary suite + manual review |
| Review/approval | valid reviewer/owner event | wrong role/digest/expiry/revocation | independent trust store |

## 13. Implementation entry blockers

The following must be resolved before validator implementation:
- exact schema IDs and canonical field definitions;
- schema major/minor evolution policy and extension namespaces;
- JCS library/runtime selection and official vector conformance;
- DSSE payload type and signature algorithm;
- trust root, reviewer identity binding, key rotation/revocation;
- owner approval authentication channel;
- final provider-specific export shapes;
- secret detector corpus and acceptable false-negative risk;
- canonical package file layout and digest boundary;
- resource budget and test isolation implementation;
- independent reviewer and verification environment.

No library is selected solely because it is popular. Any dependency must be justified by conformance, security maintenance, resource cost and licensing.

## 14. Acceptance criteria

- [ ] Every validator stage has positive/negative tests.
- [ ] Duplicate JSON keys are rejected before JSON Schema validation.
- [ ] JSON Schema Draft 2020-12 behavior is pinned and tested.
- [ ] JCS passes official vectors and an independent implementation.
- [ ] SHA-256 boundaries and domain separation are deterministic.
- [ ] DSSE verifies exact payload bytes and payload type before parsing.
- [ ] Signer identity, authorization, owner approval and factual support are separate.
- [ ] Provenance/claim/temporal/coverage invariants are independently checked.
- [ ] Secret/student-data tests use isolated canaries and never leak values.
- [ ] Resource/isolation limits are tested.
- [ ] No dummy tests, fake engine outputs or fabricated production evidence.
- [ ] No schema, verifier, scanner, dependency, test or CI implementation is created in this batch.

## 15. Current state

- Documentation-only validator readiness audit and test specification.
- No JSON Schema, parser, canonicalizer, digest/signature verifier, secret scanner or test created.
- No export, provider credential, Render workspace, Supabase project/database or GitHub secret accessed.
- No source, workflow, branch, PR, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 16. Next batch

**Batch 550 — D-01 G1-A Evidence Validator Implementation Sequencing, Dependency Lockfile Policy and Zero-Secret Test Harness Design.**

- Define a minimal dependency strategy for strict JSON parsing, JSON Schema, JCS, DSSE, SHA-256 and secret scanning.
- Specify version pinning, SBOM/license/security review and reproducible build requirements.
- Define an isolated test harness with canary secrets and no network/provider credentials.
- Establish implementation batch order and stop gates.
- Documentation-only; no dependency installation, lockfile, schema, test or code changes.
