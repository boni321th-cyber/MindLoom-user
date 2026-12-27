# PR0 Dependency Lock Provenance and JCS Conformance Test Plan — Batch 268

**Document ID:** MINDLOOM-ARCH-273  
**Research batch:** 268  
**Status:** IN_RESEARCH / DRAFT — exact release and test protocol; no package installed  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 269–272

---

## 1. Executive result

Batch 267's provisional tool choice is refined using exact tagged source, release metadata, license files, test sources and workflow configuration.

**Leading candidate set (not approved or installed):**
- JCS: jcs 0.3.0 at Git tag commit a5fb6bc783453737b06c84b0bf87ad029bdd85bc.
- JSON Schema validator: jsonschema 4.26.0, development-only.
- Comparator: rfc8785 0.1.4 published artifact, with source/release divergence explicitly unresolved.

The JCS implementation must pass official RFC 8785 Appendix B and Unicode/property-order vectors before it is allowed to produce a digest labelled JCS. Differential agreement with rfc8785 is supplementary only because both implementations descend from Andrew Rundgren's reference lineage.

No dependency was installed. No lockfile, schema, parser, test or workflow was created.

## 2. Exact candidate provenance

### 2.1 jcs 0.3.0

| Item | Verified value |
|---|---|
| PyPI package | jcs |
| Version | 0.3.0 |
| Git tag | v0.3.0 |
| Tag commit | a5fb6bc783453737b06c84b0bf87ad029bdd85bc |
| Python requirement | >=3.8 |
| Runtime dependencies | none declared |
| License | Apache-2.0; also LICENSE.PSF |
| Wheel | jcs-0.3.0-py3-none-any.whl |
| Wheel SHA-256 | c8e0113e717873f22ea7090cf877eed45a8715997eedc60c18ff789a3e89106d |
| Source archive | jcs-0.3.0.tar.gz |
| Source SHA-256 | 92fecdd084a3e2cf896d11fdd5e2c52b6b86996061a3455fb3a4885cf651c6d6 |
| PyPI upload | 2026-11-06 |
| PyPI provenance | metadata reported for wheel and source archive |

Source files fetched at v0.3.0:
- pyproject.toml SHA 6666c7c16883d3afd9be88aab7956aa18fafc2c0.
- LICENSE SHA d645695673349e3947e8e5ae42332d0ac3164cd7.
- CHANGELOG.md SHA 7acf2beecb5944e28e5adbf8e415e898e8d8b5c5.
- jcs/_jcs.py SHA 07a198c0d2db128026e9b41e7823fef7aea90110.
- jcs/ntoj.py SHA 35064e50404fea7b750c899e17750b801c1a9be0.
- tests/test_jcs.py SHA 35ee1322acbd85ca75d7b2170ba4b9b6ed002e90.

The tagged CI workflow tests Python 3.8–3.15 on Ubuntu, macOS and Windows. Third-party actions are pinned to full commit SHAs; the test workflow grants contents: read. The release workflow defaults to no permissions, uses OIDC only for PyPI publishing and uploads PEP 740 attestations.

License note: jcs/_jcs.py explicitly states that it is based on the Python standard library and points to LICENSE.PSF. A redistribution or vendoring decision must retain both Apache-2.0 and PSF notices as applicable. Installing the unmodified package does not mean copying its source into MindLoom.

### 2.2 jsonschema 4.26.0

| Item | Verified value |
|---|---|
| Package/version | jsonschema 4.26.0 |
| Python requirement | >=3.10 |
| License | MIT |
| Wheel SHA-256 | d489f15263b8d200f8387e64b4c3a75f06629559fb73deb8fdfb525f2dab50ce |
| Source SHA-256 | 0c26707e2efad8aa1bfc5b7ce170f3fccc2e4918ff85989ba9ffa9facb2be326 |
| Direct dependencies | attrs>=22.2.0; jsonschema-specifications>=2023.03.6; referencing>=0.28.4; rpds-py>=0.25.0 |
| Optional format dependencies | separate extras; not required if format assertions are avoided |

Validator contract:
- instantiate Draft202012Validator explicitly;
- call check_schema before report validation;
- use iter_errors and convert errors to stable internal codes;
- sort normalized errors by instance path, schema path and stable keyword/code, not localized prose;
- do not activate format extras by default;
- do not use remote reference retrieval;
- do not rely on JSON Schema to prove cross-record references, file hashes or AST truth.

### 2.3 rfc8785 0.1.4 comparator

Published PyPI metadata:
- wheel SHA-256 520d690b448ecf0703691c76e1a34a24ddcd4fc5bc41d589cb7c58ec651bcd48;
- source SHA-256 e545841329fe0eee4f6a3b44e7034343100c12b4ec566dc06ca9735681deb4da;
- upload date 2024-09-27;
- Apache-2.0; no runtime dependencies.

The current GitHub main branch project metadata and test workflows differ from the published 0.1.4 metadata. Do not substitute a moving branch for a published release. Use only the exact PyPI artifact if this comparator is used.

## 3. Dependency lock proposal

Do not add any dependency to requirements.txt or requirements-optional/science-core.txt.

If separately approved, create a dedicated PR0 tooling input/lock:
- direct requirements: jcs==0.3.0 and jsonschema==4.26.0;
- lock every transitive dependency to exact versions;
- include SHA-256 hashes for every permitted wheel/sdist;
- record Python implementation/version and platform tag;
- reject unhashed or unexpected artifacts;
- build in a clean environment with no optional science group;
- do not resolve dependencies at parser runtime;
- use an offline wheelhouse after initial reviewed acquisition where practical.

The PyPI wheel hashes above are candidate evidence, not a generated requirements lock. They must be checked against downloaded artifact bytes before installation.

### 3.1 Lock acceptance

- [ ] Resolve all transitive packages and record exact versions.
- [ ] Record artifact filename, Python/platform tags, size, SHA-256 and source URL.
- [ ] Verify PyPI provenance for jcs 0.3.0 wheel and sdist.
- [ ] Verify the JCS tag commit and source archive correspond to the same release.
- [ ] Review Apache-2.0 and PSF license obligations.
- [ ] Verify jsonschema 4.26.0 MIT license and its four direct dependencies.
- [ ] Exclude optional format extras unless specifically required.
- [ ] Install only in a temporary PR0 tool environment after approval.
- [ ] Preserve lockfile and wheelhouse digest in the CI evidence artifact.

## 4. RFC 8785 normative test suite

The following tests are mandatory. Expected bytes must be stored as literal golden fixtures derived from RFC 8785, not generated by the candidate library under test.

### 4.1 RFC 8785 Section 3.2.2 canonical sample

Input contains:
- numbers 333333333.33333329, 1E30, 4.50, 2e-3 and 1e-27;
- a string containing euro sign, dollar, control escapes, quote, backslash and slash;
- null, true and false literals.

Expected canonical JSON (UTF-8 bytes, no whitespace):
```json
{"literals":[null,true,false],"numbers":[333333333.3333333,1e+30,4.5,0.002,1e-27],"string":"€$\u000f\nA'B\"\\\\\"/"}
```

Assertions:
- exact byte equality;
- output decodes as UTF-8;
- no whitespace outside strings;
- object keys sorted recursively;
- array element order unchanged.

### 4.2 RFC 8785 Appendix B numeric vectors

For every RFC Appendix B IEEE-754 bit pattern, construct the exact binary64 value using big-endian bytes and assert its expected representation.

Mandatory cases:
- positive and negative zero both serialize as 0;
- minimum positive and negative subnormal;
- maximum finite positive and negative values;
- ±2^53 values;
- 2^68 exact double representation;
- NaN and positive Infinity rejected;
- exponent transition around 1e21;
- decimal transition around 1e-6;
- rounding-to-even case;
- the full 25-row Appendix B table, not a selected subset.

The RFC table and notes are normative expected data. Its note recommends the interoperable integer range ±(2^53−1); the PR0 report schema should enforce that narrower range for integer fields even if the selected JCS library supports additional exactly representable integer values.

### 4.3 RFC 8785 Unicode/property-order vector

Use the RFC object with property names:
- euro sign U+20AC;
- carriage return U+000D;
- Hebrew letter U+FB33;
- ASCII "1";
- grinning face U+1F600;
- control U+0080;
- Latin small letter o with diaeresis U+00F6.

Expected sorted value order:
1. Carriage Return
2. One
3. Control
4. Latin Small Letter O With Diaeresis
5. Euro Sign
6. Emoji: Grinning Face
7. Hebrew Letter Dalet With Dagesh

This vector distinguishes UTF-16 code-unit ordering from UTF-8/Unicode code-point ordering. Verify exact bytes and escaped/unescaped output as specified by RFC.

### 4.4 Invalid inputs

Reject:
- NaN, positive Infinity and negative Infinity;
- lone UTF-16 surrogate code points;
- non-string object keys;
- unsupported Python objects;
- integer values outside the report's safe integer policy;
- cyclic containers;
- duplicate JSON object names at parse boundary.

Duplicate names require a strict JSON parser using object_pairs_hook or equivalent before the input becomes a Python dict. A canonicalizer receiving an already-built dict cannot detect a duplicate key that was overwritten during parsing.

## 5. Differential and metamorphic test plan

### 5.1 Candidate differential tests

Run identical valid JSON-domain values through:
- jcs 0.3.0;
- rfc8785 0.1.4 published artifact;
- official RFC expected-byte fixtures.

For the PR0 report's safe subset, require byte-for-byte agreement between both candidates and the RFC golden bytes.

Do not compare integers outside ±(2^53−1) as a required cross-library case because rfc8785 intentionally applies the stricter safe-integer range. Keep those cases as documented policy tests.

Both libraries share reference lineage. Agreement between them is not an independent correctness proof; the RFC golden vectors are the authoritative expected outputs.

### 5.2 Metamorphic properties

- object insertion-order permutation leaves canonical bytes unchanged;
- nested object property order is recursively normalized;
- array reordering changes canonical bytes where the array order changes;
- repeated serialization yields identical bytes;
- UTF-8 bytes are identical across clean processes;
- locale and timezone changes do not affect canonical output;
- PYTHONHASHSEED changes do not affect output;
- NFC/NFD strings remain distinct if their code points differ; no Unicode normalization is applied;
- bool is not serialized as an integer;
- safe integer values preserve their exact value;
- no non-finite value is accepted;
- no implicit conversion of non-string keys is permitted.

### 5.3 Cross-language golden vectors

Store a language-neutral vector file with:
- vector ID;
- JSON-compatible input;
- expected canonical UTF-8 string;
- expected hex bytes;
- expected SHA-256;
- source (RFC section/table or locally reviewed case);
- input validity and expected error code.

Future TypeScript verification must consume the same golden vector file. Do not implement a TypeScript canonicalizer in PR0.

## 6. JSON Schema validation test plan

Use Draft202012Validator explicitly.

### Schema self-validation
- schema meta-schema validation passes;
- unknown dialect rejected;
- local $defs references resolve without network;
- schema has no remote $ref;
- additionalProperties is false on every strict object branch;
- no ambiguous nullable/required fields;
- enum values match the finding/record registry.

### Instance validation
- valid COMPLETE, PARTIAL and FAILED reports pass;
- unknown status/record kind/finding code fails;
- missing required field fails;
- extra field fails;
- null is accepted only where explicitly declared;
- malformed commit SHA and digest patterns fail;
- invalid path and out-of-range counters fail;
- invalid source span shape fails;
- unsupported resolution/evidence enum fails.

### Semantic validation outside JSON Schema
- record_id uniqueness across all record arrays;
- relationship targets exist;
- source paths resolve inside root;
- source file hash and source span bind to exact bytes;
- no unresolved required registration hidden behind COMPLETE;
- observed counts reconcile with records;
- invariant state and report_status agree;
- duplicate property names were rejected before schema validation;
- JCS digest is computed only after all structural/semantic checks pass.

## 7. Error handling and stable diagnostics

- Do not persist jsonschema's raw human-readable error message as a stable finding identity.
- Convert failures to stable codes from Document 271.
- Preserve validator keyword, instance path, schema path and bounded message as diagnostics.
- Sort errors deterministically before report serialization.
- A schema validator exception is a report validation failure, not an AST parser failure.
- JCS canonicalization exception is a canonicalization failure; do not fall back to ordinary JSON serialization.
- Any digest failure blocks artifact publication.
- Missing optional format support must not be silently treated as a passing date-time check.

## 8. Evidence artifact requirements

The PR0 conformance artifact should contain:
- Python and platform identity;
- exact lockfile digest;
- installed package versions and artifact hashes;
- JCS tag commit and PyPI file hashes;
- jsonschema version and artifact hash;
- RFC vector result table;
- differential result table;
- metamorphic property result table;
- JSON Schema self-validation and instance result table;
- canonical payload byte length and SHA-256;
- test process exit status;
- explicit statement that no MindLoom application modules were imported.

Do not include absolute runner paths, secrets, environment dumps or unrelated learner data.

## 9. Remaining decisions

- Owner approval for PR0 and its development-only dependency set.
- Whether jcs 0.3.0 is accepted after reproducing its published artifacts and all RFC vectors.
- Whether rfc8785 is retained as a test-only comparator.
- Exact jsonschema transitive lock versions and wheel hashes.
- Whether the PR0 environment is pinned to Python 3.12 only or also tested on 3.13.
- Whether the cross-language vector file is produced now or deferred to a later approved frontend package.

No package was installed; no tests were run; no schema, lockfile, parser, workflow or application code changed.

## 10. Next batch

**Batch 269 — PR0 Strict JSON Input, Duplicate-Key Rejection and Canonical Payload Boundary.**

- Define the strict JSON parsing boundary for the report artifact.
- Specify duplicate-key, non-finite, Unicode, numeric-domain and payload-size rejection before schema/JCS.
- Separate source manifest digest, canonical report digest and execution receipt digest.
- Define digest domain separation and exact canonical payload projection.
- Documentation-only; no parser, schema, dependency, test or workflow changes.
