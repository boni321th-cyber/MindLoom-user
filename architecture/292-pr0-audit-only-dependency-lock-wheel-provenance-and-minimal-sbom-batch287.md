# PR0 Audit-Only Dependency Lock, Wheel Provenance and Minimal SBOM — Batch 287

**Document ID:** MINDLOOM-ARCH-292  
**Research batch:** 287  
**Status:** IN_RESEARCH / DRAFT — package research and dependency policy; no packages installed or files changed  
**Canonical runtime proposal:** CPython 3.12.16  
**Parent:** Documents 266, 269, 281, 286 and 290

---

## 1. Executive result

PR0 should have a separate audit-only dependency environment. It must not install MindLoom production requirements, science-core packages, provider SDKs, database clients, frontend packages or optional scientific libraries.

Recommended direct dependencies for the report-producing parser job:
- jcs==0.3.0 for RFC 8785 canonicalization;
- jsonschema==4.26.0 for JSON Schema Draft 2020-12 validation.

The JCS and JSON Schema dependencies are development/CI-only. The parser source inventory itself can use Python standard-library modules for Git blob handling, AST parsing, hashing, JSON decoding and subprocess isolation.

All transitive dependencies must be pinned and hash-locked. Wheels only; no source distributions, VCS dependencies, editable installs or unpinned URLs.

The SBOM should be generated from the exact lock and wheelhouse without adding a large SBOM generator to the parser environment. A small standard-library CycloneDX 1.6 emitter, validated against a pinned official schema, is the lowest-dependency candidate. It remains a proposal pending schema conformance tests.

## 2. Package research: JCS implementations

### 2.1 jcs 0.3.0

PyPI evidence:
- Latest listed release: 0.3.0, released 2026-11-06.
- License: Apache-2.0.
- Requires Python >=3.8; Python 3.12 classifier is present.
- PyPI reports Trusted Publishing and provenance attestations for both source distribution and universal wheel.
- Publishing repository: titusz/jcs.
- Publishing commit: a5fb6bc783453737b06c84b0bf87ad029bdd85bc.
- Wheel: jcs-0.3.0-py3-none-any.whl.
- Wheel SHA-256: c8e0113e717873f22ea7090cf877eed45a8715997eedc60c18ff789a3e89106d.
- Source distribution SHA-256: 92fecdd084a3e2cf896d11fdd5e2c52b6b86996061a3455fb3a4885cf651c6d6.

The package documentation explains that JCS numbers use IEEE-754 double precision. Python integers outside the exactly representable range are rejected rather than silently rounded. For hashed/signed data, it recommends the I-JSON safe integer range ±(2^53−1) and strings for large identifiers.

Assessment:
- Best current default candidate for PR0 JCS.
- Recent release and PyPI provenance are positive supply-chain signals, not a security guarantee.
- One listed maintainer; review upstream source and release workflow before pinning.
- Verify wheel METADATA for Requires-Dist before final lock approval.
- Run RFC 8785 golden vectors and independent cross-language tests before use.

### 2.2 rfc8785 0.1.4

PyPI evidence:
- Latest listed release: 0.1.4, released 2024-09-27.
- License: Apache-2.0.
- Pure Python and no dependencies.
- PyPI classifies development status as Beta.
- One maintainer.
- The release files show no provenance attestation.

Assessment:
- Attractive for minimal dependency count.
- Older release and missing PyPI provenance make it a weaker default than jcs 0.3.0 for a new CI contract.
- Do not select merely because it has no transitive dependencies.
- Keep as an alternate only if jcs 0.3.0 fails compatibility/conformance review.

### 2.3 JCS decision

Recommended candidate: jcs 0.3.0, subject to:
- wheel metadata review;
- source review at the attested publishing commit;
- RFC 8785 test vectors;
- integer boundary and floating-point edge tests;
- Unicode property/key ordering tests;
- independent implementation comparison;
- hash-locked wheel acquisition.

No JCS package has been installed in this batch.

## 3. Package research: JSON Schema validator

### 3.1 jsonschema 4.26.0

PyPI evidence:
- Latest listed release: 4.26.0, released 2026-01-07.
- License: MIT.
- Development status: Production/Stable.
- Requires Python >=3.10; Python 3.12 classifier present.
- Supports JSON Schema Draft 2020-12.
- PyPI reports Trusted Publishing and provenance metadata for release files.
- Universal wheel: jsonschema-4.26.0-py3-none-any.whl.
- Wheel SHA-256: d489f15263b8d200f8387e64b4c3a75f06629559fb73deb8fdfb525f2dab50ce.
- Source distribution SHA-256: 0c26707e2efad8aa1bfc5b7ce170f3fccc2e4918ff85989ba9ffa9facb2be326.

Required dependencies reported for jsonschema:
- attrs;
- jsonschema-specifications;
- referencing;
- rpds-py.

Assessment:
- Appropriate validator for the selected Draft 2020-12 report schema.
- Pin all four transitive packages with exact versions and hashes.
- Do not install optional extras format or format-nongpl in the parser job.
- The presence of a format keyword in JSON Schema does not itself activate format assertion. Keep format annotations separate from explicit domain validation.
- Avoid network-backed remote $ref resolution. Bundle local schema files and use a local registry only.
- Run schema meta-validation and negative/positive schema fixtures.

## 4. Minimal dependency boundary

### 4.1 Parser core — standard library only

Expected standard-library use:
- ast;
- tokenize only for coordinate cross-checks;
- hashlib;
- json;
- pathlib or os path primitives for controlled output only;
- subprocess;
- sys;
- importlib.metadata for installed distribution inventory;
- time/perf_counter;
- dataclasses/typing;
- xml.etree only if a derived JUnit file is later required.

The parser must not import application modules.

### 4.2 Report validation/canonicalization layer

Direct:
- jcs==0.3.0;
- jsonschema==4.26.0.

Transitive:
- exact versions of attrs, jsonschema-specifications, referencing and rpds-py, selected from the resolver under CPython 3.12.16/Linux x86_64;
- exact wheel hashes for every package.

No other runtime dependency is justified for the initial PR0 report job.

### 4.3 Explicitly excluded

- requirements.txt;
- requirements-optional/science-core.txt;
- RDKit, SciPy, SymPy, NumPy, Cantera and other subject-engine libraries;
- Groq/OpenAI/Anthropic SDKs;
- Supabase/PostgreSQL clients;
- browser/voice/Playwright packages;
- frontend npm packages;
- pip-audit in the parser environment;
- cyclonedx-bom in the parser environment;
- pytest or coverage unless a separately reviewed parser-test job needs them.

The existing application unit-test job installs requirements.txt and optional science-core dependencies. PR0 must not reuse that installation step.

## 5. Lockfile requirements

The approved audit lock must contain:
- exact CPython target/runtime;
- exact package name/version;
- normalized package name;
- every allowed wheel filename;
- wheel SHA-256;
- package source index;
- PyPI release URL;
- Requires-Python metadata;
- Requires-Dist dependency edges;
- license expression;
- PyPI provenance/attestation status;
- upstream repository and release commit where verifiable.

Lock rules:
- all direct and transitive versions pinned exactly;
- all hashes required;
- no wildcard version ranges in the resolved lock;
- no unpinned environment markers;
- no VCS or editable dependency;
- no external direct URL unless its artifact hash and provenance are reviewed;
- no source distribution;
- no build-isolation dependency install;
- no extra index URL;
- no dependency resolution during the parser run.

The lock is a generated and reviewed artifact, not an editable requirements list.

## 6. Offline wheelhouse protocol

1. Resolve the exact dependency graph in a controlled preparation environment.
2. Verify each release's metadata and provenance where available.
3. Download only the approved wheels.
4. Compute SHA-256 independently after download.
5. Compare hashes to the lock and PyPI file metadata.
6. Store wheels in a content-addressed wheelhouse.
7. Generate a wheelhouse manifest and SHA256SUMS.
8. Build the CI audit environment with package index access disabled.
9. Install with no-index, find-links to the approved wheelhouse, require-hashes and binary-only mode.
10. Verify installed distribution versions and metadata against the lock.
11. Emit installed-environment inventory and wheelhouse digest in the execution receipt.

If a required wheel is missing, hash-mismatched or incompatible with CPython 3.12.16, fail. Do not fall back to an sdist or latest compatible version.

## 7. SBOM options and decision

### 7.1 cyclonedx-bom 9.0.2

Current PyPI evidence:
- release 9.0.2 dated 2026-12-01;
- Trusted Publishing provenance available;
- supports environment and requirements input;
- produces CycloneDX;
- its project metadata shows dependencies including cyclonedx-python-lib, packageurl-python, pip-requirements-parser, packaging and chardet.

Assessment:
- established dedicated SBOM generator;
- more dependencies than the PR0 parser itself;
- installing it in the parser environment would expand the attack surface and complicate the lock;
- do not add it to the core parser job.

### 7.2 pip-audit 2.10.1

PyPI/project evidence:
- scans Python environments and requirements;
- supports OSV/PyPI vulnerability sources;
- can emit CycloneDX;
- requires a larger dependency set including cachecontrol, cyclonedx-python-lib, packaging, pip-api, pip-requirements-parser, platformdirs, requests and rich.

Assessment:
- useful for a separate dependency vulnerability audit;
- requires external advisory data/network access;
- not deterministic/offline by default;
- do not include it in the core PR0 parser job.

### 7.3 Recommended minimal SBOM

Generate a CycloneDX 1.6 JSON BOM from the exact lock/wheelhouse using a small standard-library emitter, then validate it against a pinned official CycloneDX 1.6 JSON Schema using the already-approved jsonschema validator.

Required component fields:
- type=library;
- name;
- version;
- package URL (PURL);
- SPDX license ID or explicit UNKNOWN;
- SHA-256 wheel hash;
- distribution filename;
- source/index URL;
- dependency relationships;
- provenance/attestation status as a property;
- direct/transitive classification.

BOM metadata:
- serial number deterministically derived from the lock digest;
- BOM version;
- timestamp in execution metadata;
- tool name/version;
- source commit;
- lockfile digest;
- wheelhouse digest.

The BOM schema itself is a pinned input with a recorded SHA-256. Do not fetch a moving schema URL during CI.

The custom emitter must not claim full CycloneDX conformance until validated against the official schema and the relevant CycloneDX test vectors. If this cannot be done with a bounded implementation, use cyclonedx-bom in a separate tooling environment and include its full dependency graph in the SBOM.

## 8. Vulnerability review boundary

The initial PR0 job:
- verifies wheel hashes and provenance;
- records licenses and dependency relationships;
- does not query live vulnerability databases;
- does not auto-upgrade packages;
- does not install pip-audit;
- does not claim "no known vulnerabilities" from absence of a scan.

A separate scheduled/manual dependency audit may run pip-audit against the exact lock and record:
- advisory database/provider;
- database timestamp;
- package/version;
- advisory ID;
- severity;
- fixed version;
- scan exit status.

Because vulnerability feeds change, this result is time-bound and must not be included in the deterministic source inventory digest.

## 9. JCS and JSON data restrictions

The report schema must prevent canonicalization ambiguity:
- object keys are strings only;
- reject duplicate JSON keys before schema validation;
- reject NaN and Infinity;
- restrict numeric integers to the safe IEEE-754 integer range ±(2^53−1);
- use strings for large identifiers, hashes, external IDs and potentially large counters;
- do not serialize Decimal, datetime, bytes, set or arbitrary Python objects;
- floats must be finite and conform to JCS serialization;
- negative zero and exponent forms require explicit golden vectors;
- canonical bytes are UTF-8;
- no pretty-printing or whitespace normalization before JCS;
- schema and semantic validation happen before canonicalization.

The report digest uses the JCS bytes and a domain-separated SHA-256 prefix.

## 10. Proposed audit lock package inventory

| Package | Role | Version candidate | Direct/transitive | Decision |
|---|---|---:|---|---|
| jcs | RFC 8785 JCS | 0.3.0 | direct | recommended candidate |
| jsonschema | Draft 2020-12 validation | 4.26.0 | direct | recommended candidate |
| attrs | jsonschema dependency | pending lock | transitive | required |
| jsonschema-specifications | meta-schema support | pending lock | transitive | required |
| referencing | reference registry | pending lock | transitive | required |
| rpds-py | persistent data structures | pending lock | transitive | required |
| cyclonedx-bom | SBOM generator | 9.0.2 | separate tooling only | do not add to core parser |
| pip-audit | vulnerability scanner | 2.10.1 | separate tooling only | optional later |

Exact transitive versions and hashes are deliberately not invented. They must be generated and reviewed on the canonical Python/runtime/platform.

## 11. Acceptance criteria

- [ ] JCS package selected only after RFC 8785 vectors pass.
- [ ] jsonschema validates Draft 2020-12 schemas and meta-schema.
- [ ] All direct/transitive package versions and hashes are pinned.
- [ ] Wheel-only, offline install succeeds.
- [ ] No source distribution or build hook runs.
- [ ] No optional extras are installed.
- [ ] No application/scientific/provider/database dependencies enter the audit environment.
- [ ] Installed distribution set exactly matches the lock.
- [ ] SBOM lists every direct/transitive package and dependency edge.
- [ ] CycloneDX 1.6 output validates against pinned official schema.
- [ ] JCS safe-integer, Unicode, float and negative-zero vectors pass.
- [ ] No live vulnerability feed is required for deterministic PR0 success.
- [ ] No packages or lockfiles are added to production requirements.

## 12. References

- jcs 0.3.0 PyPI metadata, release provenance and wheel hash: https://pypi.org/project/jcs/
- rfc8785 0.1.4 PyPI metadata and release history: https://pypi.org/project/rfc8785/
- jsonschema 4.26.0 PyPI metadata, Draft 2020-12 support and wheel hash: https://pypi.org/project/jsonschema/
- CycloneDX Python SBOM generator: https://pypi.org/project/cyclonedx-bom/
- pip-audit project and SBOM/vulnerability features: https://pypi.org/project/pip-audit/
- CycloneDX official specification: https://github.com/CycloneDX/specification

## 13. Next batch

**Batch 288 — PR0 JCS Canonicalization Edge Cases, RFC 8785 Golden Vectors and Cross-Language Parity.**

- Define exact JCS conformance vectors for strings, Unicode, object key ordering, integers, floats, exponent notation and negative zero.
- Verify the selected jcs 0.3.0 behavior against RFC 8785 reference vectors and an independent implementation.
- Define Python/TypeScript cross-language golden tests and report digest invariants.
- Specify duplicate-key and non-finite JSON rejection before canonicalization.
- Documentation-only; no packages installed, no lockfile or code changes.
