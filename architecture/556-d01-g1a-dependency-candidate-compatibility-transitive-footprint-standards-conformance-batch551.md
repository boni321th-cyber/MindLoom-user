# D-01 G1-A Dependency Candidate Compatibility Matrix, Transitive Footprint and Standards-Conformance Gate — Batch 551

**Document ID:** MINDLOOM-ARCH-556  
**Research batch:** 551  
**Status:** IN_RESEARCH / DRAFT — candidate compatibility and dependency decision; no installation or lockfile  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–555  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch compares the validator dependency candidates against the current MindLoom Python dependency baseline, Python runtime compatibility, package size, transitive footprint, license, maintenance and publishing provenance.

**Recommended candidate profile for a future isolated verifier:**
1. Python standard library for strict JSON byte parsing, SHA-256, base64, time and file bounds.
2. jsonschema 4.26.0 for Draft 2020-12 validation, without optional format extras.
3. jcs 0.3.0 as the primary JCS candidate, subject to official RFC vectors and cross-language differential tests.
4. securesystemslib 1.6.0 base installation for Ed25519 verification only; do not add its crypto extra to the verifier.
5. A small DSSE PAE/envelope adapter may be implemented only after spec-vector tests and independent review; it must use securesystemslib for signature verification and must not implement cryptographic primitives.
6. A separate signing broker may use securesystemslib[crypto] or an approved KMS/HSM integration; signing dependencies and private keys must not be present in the offline verifier.
7. Do not include the full in-toto framework merely to obtain a DSSE Envelope data model unless a concrete in-toto Statement/attestation workflow is required.

No package was installed and no dependency file was changed.

## 2. Compatibility matrix

| Candidate | Current researched version | Python support | License | Runtime footprint/maintenance | Decision |
|---|---:|---|---|---|---|
| jsonschema | 4.26.0 | >=3.10 | MIT | 90.6 KB wheel; 4 required dependencies; stable; full Draft 2020-12 | RECOMMENDED candidate |
| jcs | 0.3.0 | >=3.8 | Apache-2.0 | 15.8 KB wheel; no runtime dependencies declared; one maintainer; full PyPI provenance | RECOMMENDED candidate with differential tests |
| rfc8785 | 0.1.4 | >=3.8 | Apache-2.0 | no dependencies; 9.2 KB wheel; Beta; last release Sep 2024 | TEST ORACLE only, not preferred production candidate |
| securesystemslib | 1.6.0 | Python ~=3.10 | MIT | 874.8 KB wheel; 3 maintainers; production/stable; trusted publishing provenance | RECOMMENDED verifier crypto candidate |
| cryptography | 51.0.1 | >=3.9 (excludes 3.9.0/3.9.1) | Apache-2.0 OR BSD-3-Clause | platform wheels around 4.9 MB; production/stable; trusted publishing provenance | SIGNER/BROKER only if required |
| in-toto | 3.1.0 | >=3.9 | Apache-2.0 | 75.2 KB wheel, but pulls attrs, iso8601, pathspec, python-dateutil and securesystemslib[crypto]; PyPI release files show no provenance | NOT RECOMMENDED for Envelope-only use |
| Existing Pydantic | requirements lower bound >=2.9.0 | depends on resolved release | MIT | already in app dependency graph; not a full external JSON Schema validator | existing API models only; do not duplicate schema truth |

Sources:
- https://pypi.org/project/jsonschema/4.26.0/
- https://pypi.org/project/jcs/0.3.0/
- https://pypi.org/project/rfc8785/
- https://pypi.org/project/securesystemslib/
- https://pypi.org/project/cryptography/51.0.1/
- https://pypi.org/project/in-toto/3.1.0/

Versions are research snapshots dated 2026-12-30, not permanent pins. Re-check current releases, advisories, hashes and provenance when implementation is separately approved.

## 3. JSON Schema validator decision

### 3.1 Why jsonschema
- full Draft 2020-12 support;
- production/stable release;
- MIT license;
- Python 3.10+ compatibility;
- small pure-Python wheel;
- well-established project;
- explicit validator APIs and error paths.

Required dependencies are:
- attrs;
- jsonschema-specifications;
- referencing;
- rpds-py.

Avoid jsonschema format extras unless a concrete format requirement cannot be met by explicit semantic checks. The project documents that specifying format does not itself activate format checking.

### 3.2 Pydantic role
Pydantic v2 is already used by the application, but the evidence verifier should remain isolated from FastAPI, AI and application runtime dependencies.

Recommended boundary:
- JSON Schema is the published evidence contract;
- jsonschema validates untrusted evidence JSON against the exact contract;
- custom semantic checks enforce cross-record/provenance/claim rules;
- Pydantic remains for existing application/API DTOs, not a second competing source of evidence schema truth.

If a future implementation chooses Pydantic as the sole schema source, it must prove its generated Draft 2020-12 schema has the exact semantics required. Do not maintain two independently edited schema definitions.

## 4. JCS candidate decision

### 4.1 jcs 0.3.0
Advantages:
- small wheel (15.8 KB);
- no runtime dependencies declared;
- Apache-2.0;
- Python >=3.8;
- release workflow runs tests/quality gates and uses trusted publishing with attestations;
- explicitly rejects Python integers that cannot be represented exactly as IEEE-754 doubles;
- points large IDs/counters to strings, consistent with I-JSON constraints.

Risks:
- one listed maintainer;
- package is relatively new (0.3.0 released Nov 6, 2026);
- PyPI provenance confirms publishing origin, not correctness of every implementation path.

### 4.2 rfc8785 0.1.4
Advantages:
- pure Python;
- no dependencies;
- Trail of Bits ownership;
- Apache-2.0.

Risks:
- Beta classifier;
- last release shown Sep 27, 2024;
- no PyPI provenance shown for the release;
- one listed maintainer.

### 4.3 Decision
Use jcs 0.3.0 as the primary candidate only if:
- it passes all official RFC 8785 vectors;
- it passes original JavaScript/reference differential tests;
- its number/Unicode/key-order behavior matches the required profile;
- no unresolved critical issue exists;
- exact artifact hashes and provenance are verified.

Use rfc8785 or the original JavaScript implementation only as an independent test oracle if their environment and maintenance review pass. Do not ship two canonicalizers in the production verifier.

## 5. DSSE and crypto dependency boundary

### 5.1 Why not full in-toto for this narrow task
The in-toto 3.1.0 wheel is small, but its declared dependencies include:
- attrs;
- iso8601;
- pathspec;
- python-dateutil;
- securesystemslib[crypto].

The inspected PyPI release did not show publishing provenance for the 3.1.0 files. The full package provides layout/step execution/verification features that are not needed for a narrow evidence manifest envelope.

Therefore it is not justified as a default dependency solely to construct a DSSE envelope.

### 5.2 Verifier profile
- securesystemslib base installation supports pure-Python Ed25519 verification;
- verifier receives public keys/trust metadata only;
- no private key, signer, KMS/HSM permission or crypto signing extra;
- DSSE payload/envelope parser is strict and schema-validated;
- PAE adapter follows the DSSE specification exactly and is covered by official protocol test vectors.

The PAE/envelope adapter is protocol glue, not a cryptographic primitive. Its implementation must be minimal, reviewed and differentially tested. No custom signature algorithm is permitted.

### 5.3 Signer/broker profile
Signing belongs in a separate broker:
- use securesystemslib signer abstraction;
- prefer managed KMS/HSM where available;
- use securesystemslib[crypto] only in the signer environment if required;
- do not install signing extras in the verifier;
- never store private keys in repository, app settings or evidence package;
- keep key custody and signing authorization independent of evidence validation.

The cryptography package is a candidate primitive library for the signer, not a default dependency for the offline verifier.

## 6. Dependency footprint and separation

### 6.1 Proposed offline verifier runtime
| Component | Dependency |
|---|---|
| strict JSON parser | Python stdlib |
| schema validation | jsonschema + four required dependencies |
| JCS | jcs |
| SHA-256 | Python stdlib |
| DSSE envelope | small spec-conformant adapter + stdlib base64/JSON |
| signature verification | securesystemslib base (verify-only) |
| provenance/claim graph | Python stdlib |
| redaction rules | reviewed built-in pattern set |
| provider access | none |
| app/AI/TTS engines | none |

### 6.2 Separate signing broker
- securesystemslib crypto/HSM/KMS extra as needed;
- cryptography only if the chosen signer backend requires it;
- no JSON Schema/JCS duplication unless signing the canonical payload;
- no application engine/AI/TTS dependencies.

### 6.3 Development/test environment
- second JCS implementation or original JavaScript reference;
- JSON Schema official test suite/meta-schema validation;
- DSSE test vectors;
- fuzz/property testing;
- canary secret scanner;
- SBOM/license/vulnerability tools.

Dev/test packages are excluded from the verifier runtime lock.

## 7. Transitive dependency and lock policy

The future lock must explicitly list:
- direct dependency;
- every transitive dependency;
- exact version;
- artifact filename and SHA-256;
- license SPDX;
- source repository/release tag;
- PyPI provenance status;
- platform/Python tag;
- why the package is required.

Reject:
- optional extras not required by the selected profile;
- direct VCS dependencies;
- unpinned versions;
- missing artifact hashes;
- unreviewed package provenance;
- a package pulled in only to use one tiny helper when a safer smaller boundary exists.

The verifier and signer have separate lockfiles. A verifier must not accidentally install signing dependencies through an umbrella package.

## 8. Standards-conformance gates

### 8.1 jsonschema
- official Draft 2020-12 meta-schema passes;
- all MindLoom schemas validate against the meta-schema;
- positive/negative test vectors pass;
- format annotation vs assertion behavior explicitly tested;
- duplicate JSON keys rejected before jsonschema receives the instance.

### 8.2 JCS
- RFC 8785 vectors;
- original reference implementation differential tests;
- Unicode/UTF-16 ordering;
- number/IEEE-754 edge cases;
- large integer rejection/string handling;
- deterministic bytes across Python 3.12/3.13 environments;
- no silent conversion of unsupported values.

### 8.3 DSSE
- exact PAE bytes;
- payload type authenticated;
- base64/envelope strictness;
- signature verification with securesystemslib;
- wrong key/type/payload/revoked signer rejection;
- no private key available to verifier.

### 8.4 Crypto and trust
- Ed25519 algorithm allowlist and key encoding;
- signature test vectors;
- key identity/authorization/revocation separate from cryptographic validity;
- KMS/HSM signer test in isolated environment;
- no algorithm fallback or downgrade.

## 9. Recommended dependency decision

| Layer | Candidate | Status |
|---|---|---|
| JSON parsing/hash/base64 | stdlib | READY BY DESIGN |
| JSON Schema | jsonschema 4.26.0 | RECOMMENDED, conformance tests required |
| JCS | jcs 0.3.0 | RECOMMENDED CANDIDATE, differential tests required |
| Signature verification | securesystemslib 1.6.0 base | RECOMMENDED CANDIDATE, Ed25519 verification tests required |
| DSSE envelope | minimal spec adapter | CONDITIONAL; must pass official vectors/security review |
| Signing | separate broker with securesystemslib crypto/KMS/HSM | DEFERRED; separate authority and lock |
| Full in-toto | in-toto 3.1.0 | NOT RECOMMENDED for envelope-only use |
| Pydantic | existing app dependency | keep outside standalone verifier unless schema ownership is explicitly unified |

This is a design recommendation only. No dependency is approved for installation.

## 10. Remaining compatibility questions

- Whether Render's deployed Python runtime is pinned to the same minor version as the verifier build environment.
- Whether the verifier will run as a standalone CLI, isolated service or CI job.
- Whether only Ed25519 signatures are required or the trust policy needs multiple algorithms.
- Whether signing is delegated to an external KMS/HSM or GitHub OIDC workload identity.
- Whether the package format needs in-toto Statement interoperability or only DSSE envelope compatibility.
- Whether a second JCS implementation is acceptable in development CI.
- Whether jsonschema should remain runtime dependency or Pydantic should be formally selected as the single source of truth.

## 11. Acceptance criteria

- [ ] Candidate packages are compatible with the selected Python runtime.
- [ ] Direct and transitive dependencies are enumerated.
- [ ] Package wheel/source sizes and maintenance/provenance are considered.
- [ ] JSON Schema validator supports Draft 2020-12 without unnecessary extras.
- [ ] JCS candidate passes official and independent vectors.
- [ ] Verifier uses verify-only cryptographic dependency profile.
- [ ] Signer/broker dependencies are isolated from verifier.
- [ ] Full in-toto is not pulled in solely for an Envelope helper without justification.
- [ ] Pydantic and JSON Schema do not become competing sources of truth.
- [ ] Exact lockfile/hash/SBOM policy is defined.
- [ ] No package installed or dependency file changed in this batch.

## 12. Current state

- Documentation-only dependency compatibility and standards-conformance research.
- Recommended candidate profile documented; final install versions remain subject to implementation-time security/provenance review.
- No package installed, lockfile/SBOM created or dependency changed.
- No schema, validator, signer, test, CI, provider, credential, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 13. Next batch

**Batch 552 — D-01 G1-A JSON Schema/Pydantic Source-of-Truth Decision, Contract Generation and Runtime Validation Architecture.**

- Resolve the source-of-truth choice between hand-authored JSON Schema and Pydantic-generated schemas.
- Compare strictness, unevaluatedProperties, formats, discriminators, cross-field invariants and generated schema fidelity.
- Define the minimal runtime boundary and compatibility tests.
- Document final schema ownership without creating schema files or dependencies.
- Documentation-only; no implementation.
