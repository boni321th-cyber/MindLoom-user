# D-01 G1-A Evidence Validator Implementation Sequencing, Dependency Lockfile Policy and Zero-Secret Test Harness Design — Batch 550

**Document ID:** MINDLOOM-ARCH-555  
**Research batch:** 550  
**Status:** IN_RESEARCH / DRAFT — dependency and implementation sequencing plan; no package installed or code changed  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 535–554  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

The repository's current `requirements.txt` already includes Pydantic v2 and FastAPI, but the inspected main branch has no `pyproject.toml`, `uv.lock`, `poetry.lock` or dedicated evidence-validator lockfile. Existing dependencies use lower-bound ranges rather than a fully reproducible environment.

A minimal validator should reuse Python standard-library primitives wherever they are sufficient:
- `json`, `hashlib`, `base64`, `datetime`, `pathlib`, `hmac`, `secrets`;
- duplicate-key rejection at parse time;
- SHA-256 using `hashlib`;
- Pydantic v2 only where typed internal models are useful.

Additional dependencies should be introduced only for standards that would otherwise require a substantial or risky custom implementation:
- JSON Schema Draft 2020-12 validation;
- RFC 8785 JCS canonicalization;
- DSSE envelope and cryptographic signing/verification.

No package was installed, no lockfile created and no dependency changed in this batch.

## 2. Current repository dependency baseline

Observed on the frozen main branch:
- `requirements.txt` includes `fastapi>=0.115.0` and `pydantic>=2.9.0`;
- the file also includes Groq, dotenv, Uvicorn, Edge TTS, Piper TTS, LAME encoding, miniaudio and Google GenAI;
- no `pyproject.toml`, `uv.lock`, `poetry.lock`, `api/requirements.txt` or `requirements-dev.txt` was found at the checked paths.

Implications:
- Pydantic is already part of the app dependency graph, but its version is not exactly pinned in the current requirements file.
- The evidence validator should not silently add its dependencies to the main production API environment.
- A separate, purpose-specific dependency lock is preferable.
- Current dependency state is not fully reproducible from the requirements file alone.

## 3. Dependency strategy

### 3.1 Standard library first

| Need | Preferred standard-library component | Constraint |
|---|---|---|
| Strict JSON parse | `json.loads` + `object_pairs_hook` | explicitly reject duplicate keys |
| Non-finite numbers | `parse_constant` callback | reject NaN/Infinity |
| SHA-256 | `hashlib.sha256` | fixed digest domain/version |
| Base64 | `base64` | strict decoding |
| Constant-time compare | `hmac.compare_digest` | only where secret comparison is required |
| Time parsing | `datetime` | explicit offset; strict RFC 3339 semantics |
| File handling | `pathlib`/bounded binary reads | no untrusted path traversal |
| Temporary workspace | `tempfile` | isolated and bounded |
| Random nonces | `secrets` | no deterministic action nonce |

No external hashing, JSON parser or generic cryptography dependency should be added merely for convenience.

### 3.2 JSON Schema validation
Candidate: `jsonschema` 4.26.0.
- supports JSON Schema Draft 2020-12;
- MIT license;
- Python >=3.10;
- stable project;
- wheel size around 90.6 KB;
- required dependencies: attrs, jsonschema-specifications, referencing and rpds-py;
- optional format extras add more dependencies and do not automatically activate format assertions.

Decision:
- use as the candidate standard validator for the machine-readable JSON Schema contracts;
- do not install optional format extras by default;
- enforce critical timestamp, digest, URI and cross-field constraints through explicit custom semantic checks;
- pin exact version and all transitive hashes in the dedicated evidence lock;
- re-check current release/security status at implementation time.

Sources: [jsonschema 4.26.0](https://pypi.org/project/jsonschema/4.26.0/) [JSON Schema Draft 2020-12](https://json-schema.org/specification).

Alternative:
- Pydantic v2 can provide strict typed internal models and emit JSON Schema;
- it is already a project dependency;
- however, the validator must not assume that generated Pydantic models are a complete implementation of every externally supplied JSON Schema keyword.
- Avoid maintaining two divergent sources of truth. Either the JSON Schema is authoritative and Pydantic models are generated/adapters, or Pydantic is authoritative and JSON Schema output is tested for conformance. The final choice remains open.

### 3.3 JCS canonicalization
Candidates:
- `jcs` 0.3.0: Apache-2.0, Python >=3.8, released Nov 2026, trusted publishing attestation and test suite; one listed maintainer.
- `rfc8785` 0.1.4: Apache-2.0, pure Python/no dependencies, but classified Beta and last release shown Sep 2024; one listed maintainer.

Decision:
- do not choose by popularity or package size alone;
- evaluate both against RFC 8785 official vectors, cross-language reference implementation and MindLoom's strict numeric/Unicode policy;
- prefer one production implementation only after independent conformance tests;
- keep a second implementation in development/test only as a differential oracle if its maintenance/license review passes;
- do not implement a new general-purpose canonicalizer from scratch.

Sources: [jcs 0.3.0](https://pypi.org/project/jcs/0.3.0/) [rfc8785 0.1.4](https://pypi.org/project/rfc8785/) [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html).

### 3.4 DSSE and signing
Candidates:
- `in-toto` 3.1.0: Apache-2.0, Python >=3.9, stable project; includes a DSSE Envelope model and supports signer abstractions.
- `securesystemslib` 1.6.0: security/cryptography interfaces developed for TUF/in-toto; default installation supports pure-Python Ed25519 verification; crypto extras enable signing and additional algorithms.
- `cryptography` 51.0.1: production/stable, Python >=3.9, Apache-2.0 OR BSD-3-Clause; mature cryptographic primitives and key support.

Decision:
- prefer a maintained DSSE/in-toto envelope model rather than hand-rolling envelope serialization and PAE;
- use an established crypto library for signing primitives;
- evaluate `in-toto` Envelope + `securesystemslib` signer integration before selection;
- keep the action signing key in an external broker/HSM/KMS, not in the validator package or repository;
- verification-only deployments should not carry signing keys or signing permissions;
- do not add the entire in-toto supply-chain CLI if only the Envelope model is needed.

Sources: [in-toto 3.1.0](https://pypi.org/project/in-toto/) [in-toto Envelope model](https://in-toto-lukpueh.readthedocs.io/en/latest/model.html) [securesystemslib 1.6.0](https://pypi.org/project/securesystemslib/) [cryptography 51.0.1](https://pypi.org/project/cryptography/51.0.1/).

### 3.5 Secret scanning
Default:
- no new heavyweight runtime scanner dependency;
- reviewed provider-specific patterns + generic entropy/token heuristics;
- allowlisted field projection;
- strict rejection of unexpected data structures;
- manual review for high-risk exports.

Optional:
- an external secret-scanning CLI may be evaluated in CI or an isolated scanner image;
- it must not receive raw secrets in logs;
- it must not be the sole PII/student-data detector;
- any new tool requires license, provenance, false-positive/negative and resource review.

OCR is not a default dependency. Screenshot/PDF evidence should be avoided where a structured sanitized export is available; if screenshots are allowed, OCR runs in a separate bounded tool environment and manual review is mandatory.

## 4. Proposed dependency profiles

### 4.1 Evidence runtime
Candidate minimal set:
- JSON Schema validator (if JSON Schema remains authoritative);
- one JCS implementation;
- DSSE/in-toto envelope + crypto signing/verification library only if the process must sign/verify;
- standard library for parse, digest, base64 and time.

The offline verifier should not include provider SDKs, AI clients, database drivers, browser automation, TTS libraries or application engines.

### 4.2 Evidence development/test
Additional candidates:
- second JCS implementation as differential oracle;
- independent schema/meta-schema validation tool;
- fuzzing/property-test library only if standard test tools are insufficient;
- secret scanner CLI for controlled canary tests;
- SBOM/license/vulnerability audit tooling.

Development dependencies must not leak into production runtime.

### 4.3 Executor
The action executor is a separate future component and should not be bundled into the evidence verifier. Its provider SDK/API client dependencies are selected per provider and per action, with action-specific credentials and network allowlists.

## 5. Dedicated lockfile policy

Proposed files (not created):
- `requirements-evidence.in`: human-reviewed top-level dependency choices;
- `requirements-evidence.lock`: exact transitive versions and hashes;
- `requirements-evidence-dev.lock`: test-only tools and differential oracles;
- `evidence-dependency-sbom.json`: generated SBOM for the exact lock.

Rules:
- exact pins for all direct and transitive packages;
- hashes required for every installed distribution;
- Python minor version and platform tags recorded;
- no unbounded version ranges in the evidence lock;
- no direct VCS branch dependencies;
- no editable installs in production verifier;
- dependency update requires security/license/provenance review and full conformance suite;
- lock regeneration must be reproducible and reviewed as a complete diff;
- production verifier installs only the runtime lock;
- CI uses a separate development lock;
- existing application requirements remain untouched unless a separate change is approved.

Do not create a full-project lockfile as a side effect of adding the evidence tool.

## 6. Supply-chain and license gates

For each dependency:
- canonical package/project identity;
- maintainer and release history;
- license SPDX expression;
- Python compatibility;
- dependency tree and optional extras;
- wheel/sdist provenance;
- source repository and release tag/commit;
- security policy and vulnerability status;
- package hashes;
- SBOM component record;
- reason the standard library/current project dependencies are insufficient.

Reject:
- unknown/unverifiable source;
- unpinned dependency;
- unreviewed VCS URL;
- unexpected transitive dependency;
- GPL/AGPL or incompatible license without legal review;
- dependency with no maintained release path for security-critical use;
- optional extras that add unnecessary packages.

## 7. Zero-secret test harness

### 7.1 Isolation
- offline by default; network disabled at OS/container layer;
- no GitHub/Render/Supabase credentials;
- no developer home, browser profile, SSH agent or local `.env`;
- read-only test fixture mount;
- bounded temp directory;
- non-root user;
- CPU/memory/time limits;
- no core dumps;
- logs captured in a redacted test sink;
- test canaries generated inside the isolated test process.

### 7.2 Canary inventory
Use synthetic, nonfunctional canaries for:
- GitHub token-shaped string;
- Render API-key-shaped string;
- Supabase secret/service-role/JWT-shaped string;
- PEM private-key block;
- password-bearing database URI;
- generic high-entropy token;
- student/PII-like values;
- hidden PDF/screenshot content.

The canary values must never be valid credentials. Do not copy real provider token formats with valid checksums or use live secrets as tests.

### 7.3 Zero-secret invariants
- canary never appears in stdout/stderr;
- canary never appears in exception or finding text;
- canary never appears in package/manifest/receipt;
- canary is not hashed;
- raw input remains quarantined and excluded from accepted artifacts;
- sanitized export contains only allowlisted metadata;
- test logs report only rule ID, field path and class;
- all test artifacts are destroyed after the run except reviewed expected digests and nonsecret result receipts.

## 8. Implementation sequencing

Only after D-01 design freeze and exact S4 approval:

1. **I0 — Dependency decision:** verify candidate versions, license, provenance and compatibility.
2. **I1 — Lock and SBOM:** create dedicated exact runtime/dev lockfiles and verify installation in clean environment.
3. **I2 — Strict intake parser:** size limits, duplicate-key rejection, Unicode and non-finite rejection.
4. **I3 — JSON Schema contracts:** common/provider schemas, meta-schema validation and negative tests.
5. **I4 — JCS/digest module:** official vectors, differential tests, domain separation and manifest boundaries.
6. **I5 — DSSE verification:** verify-only first, trust store and revocation; signing only after key custody approved.
7. **I6 — Provenance/claim engine:** cross-reference graph, evidence class, claims and contradictions.
8. **I7 — Temporal/coverage engine:** freshness, provider anchors, pagination and completeness.
9. **I8 — Redaction scanner:** canary suite, manual review and quarantine.
10. **I9 — Package verifier:** end-to-end offline acceptance and signed verifier receipt.
11. **I10 — Security review:** threat model, fuzzing, resource isolation and independent review.
12. **I11 — Provider sandbox validation:** only with separate provider/action approval.

Each stage is a separate batch with tests and documentation. Do not implement all stages in one change.

## 9. Stop gates

Stop implementation if:
- schema or claim contract changes after code begins;
- lock contains an unreviewed/unpinned package;
- official JCS vectors fail;
- DSSE exact-byte verification fails;
- duplicate keys are accepted;
- a canary leaks to logs or package;
- verifier accesses network/provider credentials;
- memory/CPU/size caps are exceeded;
- provenance graph permits dangling references;
- E0 source evidence satisfies a runtime claim;
- incomplete provider inventory is marked COMPLETE;
- independent reviewer or trust root is unavailable.

## 10. Acceptance criteria

- [ ] Current main dependency baseline is documented accurately.
- [ ] Existing application dependencies are not modified.
- [ ] Standard-library primitives are used where appropriate.
- [ ] JSON Schema validator candidate supports Draft 2020-12.
- [ ] JCS candidate selection is based on conformance, maintenance, license and provenance.
- [ ] DSSE uses established envelope/crypto libraries rather than custom cryptographic primitives.
- [ ] Evidence runtime is separate from app/provider SDK dependencies.
- [ ] Dedicated exact lockfiles and hashes are required.
- [ ] SBOM/license/security review is mandatory.
- [ ] Zero-secret harness is offline and credential-free.
- [ ] Canary values are synthetic/nonfunctional and never persisted.
- [ ] Implementation sequencing is staged with stop gates.
- [ ] No dependency, lockfile, schema, test, code or CI change is made in this batch.

## 11. Current state

- Documentation-only dependency and implementation sequencing plan.
- Main branch dependency file inspected; no lockfile/pyproject found at checked paths.
- Candidate packages researched; none selected for installation.
- No dependency installed, updated or removed.
- No lockfile, SBOM, parser, schema, verifier, scanner, test or CI workflow created.
- No provider credential, export, database, branch, source, PR, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Next batch

**Batch 551 — D-01 G1-A Dependency Candidate Compatibility Matrix, Transitive Footprint and Standards-Conformance Gate.**

- Compare candidate JSON Schema, JCS and DSSE/crypto packages against MindLoom's Python/runtime constraints.
- Verify transitive dependencies, wheel size, license, provenance and optional-extra behavior.
- Define conformance benchmarks and reject criteria before choosing versions.
- Identify whether Pydantic can remain the internal typed model without duplicating JSON Schema truth.
- Documentation-only; no installation, lockfile or implementation.
