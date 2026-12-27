# Oracle Snapshot Refresh Security, Supply-Chain Integrity and Reference Drift Detection — Batch 259

**Document ID:** MINDLOOM-ARCH-264  
**Research batch:** 259  
**Status:** IN_RESEARCH / DRAFT — security and lifecycle specification; no downloader or tooling implemented  
**Parent:** Document 263

---

## 1. Executive result

Reference snapshots are external inputs and must be treated as untrusted data. A source hash proves that bytes have not changed since hashing; it does not prove who published them, whether the source is authoritative, whether the license permits use or whether the data is factually correct.

The recommended lifecycle is:
- isolate network acquisition from CI and runtime;
- allowlist exact source hosts and data paths;
- verify TLS, redirects, content size/type and checksums;
- verify signatures/attestations when the publisher provides them;
- hash source, normalized fixture, transform and expected output separately;
- parse untrusted files in a bounded sandbox;
- review license and provenance before promotion;
- keep immutable versions and never overwrite active snapshots;
- treat source, schema, license and semantic drift as separate change classes;
- fail closed on unknown rights, invalid signatures or unexplained content drift.

GitHub Artifact Attestations, Sigstore/in-toto and SLSA provide useful provenance patterns, but an attestation does not prove that an artifact is correct or safe. MindLoom must still inspect the content and enforce its own policy.

## 2. Threat model

### 2.1 Assets
- approved reference source identity and license;
- raw/normalized snapshot bytes;
- fixture expected outputs;
- source and transformation manifests;
- oracle package/version;
- CI evidence and artifact digest;
- owner approval state.

### 2.2 Threats
- compromised or spoofed upstream host;
- DNS rebinding or redirect to an untrusted/private endpoint;
- malicious archive, PDF, XML, JSON or scientific data file;
- archive/path traversal or decompression bomb;
- source content silently changed while version string remains the same;
- incorrect or missing license metadata;
- dataset poisoning or mislabeled records;
- fixture generator modified to rewrite expected values;
- compromised GitHub Action or package dependency;
- artifact substituted after CI;
- stale reference data presented as current;
- credentials or learner data leaking through acquisition logs.

### 2.3 Trust boundaries
1. External source publisher.
2. Network acquisition job.
3. Isolated parsing/normalization process.
4. Fixture review and approval.
5. Immutable reference repository/artifact store.
6. Offline CI test environment.
7. Runtime application.

External data never becomes trusted instructions. It is data only. It cannot override parser policy, source policy, test logic or system instructions.

## 3. Secure acquisition boundary

### 3.1 Source allowlist

- Store approved hostnames and exact source path patterns in a reviewed manifest.
- HTTPS only; reject plain HTTP, file, ftp, data, gopher and custom schemes.
- Do not accept arbitrary user-provided URLs.
- Validate DNS resolution and block loopback, private, link-local, multicast and cloud metadata ranges.
- Re-check destination after redirects; reject redirects to unapproved hosts.
- Bound redirect count and response size.
- Protect against DNS rebinding by resolving and pinning the approved address for the request where supported.
- Do not forward cookies, GitHub tokens, Supabase keys or provider secrets to external data sources.
- Do not use a browser session containing personal credentials for automated reference downloads.

### 3.2 Network job isolation

The acquisition job should:
- run in a separate workflow/job from unit tests;
- use a read-only source manifest and a dedicated output directory;
- have no production secrets;
- use narrowly scoped, short-lived credentials only when a source requires them;
- have outbound access only to approved hosts where the runner supports egress restrictions;
- have no write permission to application source or database;
- store temporary downloads outside the repository checkout;
- delete temporary files after promotion/rejection;
- emit a sanitized acquisition receipt.

CI test jobs remain offline and consume only approved snapshots.

### 3.3 Response validation

Before parsing:
- validate TLS and final host;
- validate HTTP status;
- validate Content-Length and actual byte count;
- validate content type and file signature/magic bytes;
- enforce maximum download size;
- reject unexpected compression and nested archives;
- hash the exact raw bytes;
- reject unexpected encoding or invalid UTF-8 where UTF-8 is required;
- record source response headers that identify version/ETag/Last-Modified, without treating them as authenticity proof.

A filename extension is not proof of content type.

## 4. Untrusted file parsing

All downloaded content is untrusted.

- JSON: strict parser, duplicate-key rejection, non-finite number rejection, depth/size limits.
- CSV/TSV: row/column/field length caps; escape spreadsheet-formula prefixes if rendered in spreadsheet tools.
- XML: disable external entities, DTDs and external network resolution.
- HTML: strip active content; never execute scripts; sanitize before any preview.
- PDF: parse in an isolated process with CPU/memory/wall-time limits; do not run embedded actions.
- ZIP/TAR/GZIP: reject path traversal, absolute paths, symlinks outside destination, nested archive bombs and extreme compression ratios.
- FASTA/GenBank: cap sequence length, record count and annotation size; validate alphabet and parser bounds.
- NumPy archives: never enable pickle for untrusted arrays; enforce shape, dtype and total allocation limits.
- HDF5 and other complex scientific containers: require an isolated parser and explicit size/object limits.
- Pickle, Python modules, notebooks and executable formats: never load or execute as fixture data.

No downloaded source is imported as Python code.

## 5. Integrity, authenticity and provenance

### 5.1 Hashes

Keep separate hashes for:
- source raw bytes;
- normalized fixture;
- transform script;
- expected result fixture;
- reference manifest;
- final fixture bundle.

Use SHA-256 or stronger approved digest. Hashes detect byte changes but do not establish publisher identity or license permission.

### 5.2 Publisher authenticity

Prefer, in order:
1. publisher-signed release or detached signature;
2. signed checksum file obtained through an independently verified channel;
3. signed Git tag/commit from the official source repository;
4. HTTPS plus independent publisher metadata and recorded source identity;
5. manual source review when no signature mechanism exists.

If an upstream source has no signature, record signature_status=not_provided; do not claim cryptographic source authenticity.

### 5.3 Build provenance

For a stable fixture bundle that is distributed or relied on by downstream CI:
- consider GitHub Artifact Attestations or Sigstore/in-toto;
- bind the artifact to repository, workflow, source commit, workflow identity and artifact digest;
- verify the attestation before consuming the bundle;
- keep the verification policy in the repository.

Do not create attestations for every transient test log or individual source file. Sign a stable fixture bundle/report when it is an artifact consumers need to verify.

An attestation proves provenance/integrity claims under its trust model; it does not prove factual correctness, license rights or safe contents.

### 5.4 Build workflow hardening

- Pin third-party GitHub Actions to full commit SHAs.
- Set least-privilege GITHUB_TOKEN permissions per job.
- Avoid exposing secrets to pull-request code from forks.
- Do not use pull_request_target to execute untrusted checkout code with privileged secrets.
- Pin Python/npm dependencies and verify hashes.
- Produce an SBOM for released fixture/oracle tool bundles where appropriate.
- Scan dependency licenses and vulnerabilities; review transitive/bundled libraries.
- Keep production dependencies separate from optional oracle/test extras.

## 6. Source drift classification

| Drift type | Detection | Required action |
|---|---|---|
| Publisher version/release changed | version/edition/API version differs | new snapshot version; review and re-run oracle |
| Content changed under same version | raw SHA changes | quarantine; verify publisher correction or compromise |
| Source record corrected | accession/record revision or changed content | retain old snapshot; create new version and output diff |
| API schema changed | parser/schema mismatch or API version field | stop refresh; update parser only after review |
| License changed/revoked | license page/metadata diff | immediately block use pending legal review |
| Source URL/host changed | redirect or domain mismatch | reject and update allowlist only by review |
| Transformation changed | script SHA/version changes | new normalized snapshot version; rederive and compare |
| Oracle implementation changed | package/version/algorithm changes | new oracle receipt; compare old/new outputs |
| Domain interpretation changed | convention/units/model changes | new semantic version and expert review |
| Data quality anomaly | unexpected outlier/missing records/duplicate keys | quarantine and investigate |
| Source unavailable | timeout/404/5xx | keep last approved snapshot; mark stale; no live fallback |
| Signature/checksum invalid | verification failure | quarantine; do not parse/promote |

## 7. Reference staleness policy

A snapshot can remain valid for historical reproducibility even when a newer source exists. “Stale” means not approved for current factual claims; it does not mean the old bytes should be deleted.

Per-source refresh triggers:
- JPL Horizons: record API version and full query parameters; refresh when the API/data release or target/epoch assumptions change.
- NIST constants: refresh only when a new CODATA release is adopted; retain previous constants version.
- NIST Chemistry WebBook: refresh selected species only when source record/data changes; pin species and data fields.
- PubChem: record compound/source IDs and retrieval date; source contributors and data assertions can change independently.
- NCBI: pin accession/version and database release; do not use an accession without version when sequence changes matter.
- Universal Dependencies: pin release and treebank-specific version/license.
- Bangla corpora: pin corpus/treebank release, annotation guidelines and license.
- W3C: pin WCAG version and success criterion; do not silently migrate to a later recommendation.
- MIDI: pin exact specification revision and addenda.
- IFRS: pin the applicable standard/edition and jurisdictional adoption status; do not store copyrighted text.
- Election data: pin jurisdiction, election date, official publication and correction status.
- Financial statements: pin filing accession/date and reporting period.
- Psychology scales: pin instrument version, scoring key and permission/license.
- Education benchmark: pin benchmark version, split, rubric, language and population.

No single global refresh interval is appropriate for all sources.

## 8. Snapshot promotion and rollback

### Promotion
1. Acquisition passes source allowlist and response checks.
2. Raw bytes and metadata are hashed.
3. Rights/license gate passes.
4. Isolated parser completes within limits.
5. Normalization output matches deterministic expectations.
6. Independent oracle or reviewer validates expected results.
7. Manifest and fixture bundle are reviewed.
8. New immutable version is created.
9. CI runs against both active and candidate snapshots.
10. Separate approval promotes candidate to active.

### Rollback
- Switch the active manifest pointer to the previous approved snapshot.
- Preserve both versions and all receipts.
- Do not rewrite expected outputs or delete failed candidate history.
- Record rollback reason and affected capability versions.
- Mark any capability dependent on the failed reference as blocked/needs_review until resolved.

## 9. Drift detection and alerts

Report these conditions:
- same version, different digest;
- license terms changed;
- source host/redirect changed;
- source record count changed unexpectedly;
- schema/parser rejected new content;
- fixture transformation non-deterministic;
- expected output changed;
- independent oracle disagrees;
- source stale beyond policy;
- signature invalid;
- artifact attestation identity mismatch;
- dependency lockfile/SBOM changed;
- test result references a different source commit.

Only high-confidence technical drift may auto-quarantine. No automatic source update or expected-output rewrite is allowed.

## 10. Security controls mapped to MindLoom constraints

- Free-tier production remains network-independent from reference datasets.
- Heavy scientific parsers run only in bounded optional jobs.
- No new mandatory dependency is introduced.
- The acquisition pipeline is separate from learner-facing APIs.
- No learner/student data enters the reference pipeline.
- No credentials are required for public reference downloads; if a source requires a key, use a separate least-privilege workflow secret and never include it in receipts.
- The offline fixture bundle is read-only to test processes.
- CI tests cannot refresh fixtures.
- A compromised reference cannot directly change router policy, schemas, source trust or lesson content.

## 11. Next batch

**Batch 260 — Final Oracle Evidence Readiness Matrix and PR0/PR5 Dependency Boundary.**

- Consolidate all 25 subjects/58 capabilities, fixture licensing status, oracle candidates, snapshot readiness and current test evidence.
- Define which reference fixtures can be built from original synthetic data immediately after approval and which are blocked by rights or external sources.
- Separate PR0 static inventory from PR5 oracle/resource work; no oracle dependency leaks into production base.
- Establish the minimum evidence needed before any capability can be released as ready_with_checks or A1/A2.
- Documentation-only; no acquisition or implementation.

## 12. Security references

- [GitHub Artifact Attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations).
- [GitHub secure use reference for Actions](https://docs.github.com/en/actions/reference/security/secure-use).
- [Sigstore Cosign signing and verification](https://docs.sigstore.dev/quickstart/quickstart-cosign/).
- [Sigstore in-toto attestations](https://docs.sigstore.dev/cosign/verifying/attestation/).
- [SLSA Build Provenance](https://slsa.dev/spec/v1.2/build-provenance).
- [NIST Secure Software Development Framework](https://csrc.nist.gov/Projects/ssdf).

No acquisition pipeline, downloader, signature verifier, fixture refresh tool or test was implemented. No source, dependency, CI workflow, API, database, migration, merge or deployment changed.
