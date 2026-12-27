# PR0 Artifact Threat Model, Archive Extraction Safety and Retention/Deletion Controls — Batch 297

**Document ID:** MINDLOOM-ARCH-302  
**Research batch:** 297  
**Status:** IN_RESEARCH / DRAFT — artifact security model; no workflow/storage changes  
**Parent:** Documents 280, 281, 282, 296 and 301

---

## 1. Executive result

The artifact is untrusted input during read-back, even when it was produced by the same CI run.

The required controls are:
- immutable artifact ID and exact-ID download;
- outer artifact digest verification;
- safe archive metadata inspection before extraction;
- strict member/path/size allowlists;
- streaming extraction with resource caps;
- internal SHA256SUMS and report/receipt digest verification;
- no execution/deserialization of artifact contents;
- explicit retention and deletion semantics;
- separate treatment of integrity hashes vs cryptographic provenance.

PR0 does not need artifact signing in its first report-only phase. Hashes and GitHub artifact immutability provide integrity signals, not a cryptographic assertion about the identity or trustworthiness of the workflow code that produced the report.

## 2. Threat actors and trust boundaries

### Threat actors
- malicious PR contributor modifying parser, tests or workflow;
- compromised or malicious dependency/wheel;
- compromised third-party action;
- parser bug or unsafe archive reader;
- compromised runner process;
- accidental artifact overwrite/deletion;
- artifact expiration or workflow-run deletion;
- artifact download corruption or storage-service failure.

### Trust boundaries
1. GitHub repository commit/tree/blob.
2. Checkout/action/runtime environment.
3. Parser worker and parent process.
4. Report/receipt serialization.
5. Artifact creation.
6. GitHub artifact storage.
7. Artifact download/read-back.
8. Long-term archive, if separately approved.

Every boundary has its own digest/identity and must not inherit trust merely because the previous stage succeeded.

## 3. Threat model matrix

| Threat | Attack path | Required control | Residual risk |
|---|---|---|---|
| Malicious PR code | Parser/test exfiltrates token | pull_request, no secrets, read-only token, persist-credentials=false | Hosted runner egress remains available |
| Compromised action | Action modifies report or leaks env | full SHA pin, upstream source review, minimal actions | Upstream commit may itself be malicious |
| Compromised wheel | Install hook/modified package | wheel-only, hashes, provenance, offline install | Approved artifact can still contain malicious code |
| Worker output injection | stdout emits malformed/hostile JSON | strict JSON envelope and byte/depth caps | Parser implementation bugs |
| Archive path traversal | ZIP entry writes outside extraction root | allowlisted flat paths, reject traversal/absolute paths | ZIP parser vulnerabilities |
| ZIP bomb | High compression ratio/size | compressed/uncompressed caps, streaming | Resource exhaustion below caps |
| Symlink/device entry | Archive writes link/special file | reject non-regular file modes | ZIP metadata parser bug |
| Duplicate path | Two entries overwrite one file | reject duplicate normalized/casefolded names | Filesystem-specific behavior |
| TOCTOU | Artifact changes between digest and extraction | immutable artifact ID; hash and inspect same downloaded bytes | Runner memory/process compromise |
| Artifact overwrite | Same name replaced | unique name, overwrite=false, exact artifact ID | Admin can delete and re-upload separately |
| Manifest tampering | Manifest changed with payload | outer digest + member hashes + report/receipt digest | Malicious workflow can create a self-consistent false report |
| Artifact deletion | Artifact removed by user/admin | no workflow delete permission; retention/archival policy | Repository admins can delete |
| Expiration | Artifact expires | explicit retention; long-term archive only by approval | Expired artifacts cannot be downloaded |
| Run/repository deletion | Artifact becomes unavailable | preserve commit and optional approved archive | GitHub artifact retrieval is not permanent |
| False provenance | Hash presented as signature | explicit distinction; optional attestation later | Hash alone does not authenticate producer |

## 4. Safe archive extraction protocol

### 4.1 Download
- Download by exact artifact ID, never by ambiguous name.
- Require digest mismatch behavior = error.
- Keep the raw downloaded archive in a private temporary directory.
- Compute SHA-256 before inspection.
- Compare against upload-artifact's artifact-digest output.
- Do not execute any archive member.

### 4.2 Archive metadata inspection
Before extraction:
- inspect the central directory;
- enforce maximum member count;
- enforce maximum compressed archive size;
- enforce maximum uncompressed total size;
- enforce maximum individual member size;
- enforce maximum path length;
- enforce maximum compression ratio;
- reject encrypted members;
- reject unsupported compression methods;
- reject symlink/device/FIFO/socket entries;
- reject directory entries if the bundle is designed as a flat file set;
- reject nested archives;
- reject duplicate names after path normalization and case folding.

### 4.3 Path policy
The initial bundle is flat: only exact allowlisted root filenames are accepted.

Reject:
- absolute paths;
- leading slash;
- drive-letter paths;
- UNC paths;
- backslash separators;
- NUL bytes;
- empty path segments;
- dot or dot-dot segments;
- percent-encoded or Unicode lookalike path tricks;
- duplicate normalized names;
- hidden files;
- unrecognized extensions/files.

No directory tree is needed for the initial artifact.

### 4.4 Resource caps

Provisional limits to validate against real report size:
- maximum archive compressed size: 10 MiB;
- maximum uncompressed total: 25 MiB;
- maximum individual member: 10 MiB;
- maximum members: 32;
- maximum path length: 180 UTF-8 bytes;
- maximum compression ratio: 50:1;
- nested archives: 0;
- maximum extraction wall time: 10 seconds.

These are initial safety ceilings, not measured. If the actual baseline artifact exceeds them, measure and approve a change rather than silently relaxing the limits.

### 4.5 Extraction
- Parse and hash the same immutable downloaded byte sequence.
- Use an isolated temporary directory with no symlinked parents.
- Stream each file with a hard byte cap.
- Never use unguarded extractall.
- Verify file count and size after write.
- Reject any unexpected path or file.
- Recompute member hashes after extraction.
- Do not preserve executable permission bits.
- Delete temporary extraction directory after verification.

## 5. Internal member integrity

Required:
- exact member allowlist;
- artifact-manifest lists all payload members except itself and SHA256SUMS;
- SHA256SUMS covers payload members plus artifact-manifest;
- report digest verifies canonical report;
- execution receipt digest verifies receipt;
- source manifest digest verifies source list;
- schema manifest digest verifies schemas;
- JCS conformance summary binds canonicalization package/version;
- all member sizes and SHA-256 values match.

Do not trust SHA256SUMS alone if an attacker can replace both the files and the checksum file. The outer GitHub artifact digest and artifact ID bind the uploaded object to the workflow output; the report/receipt bind its semantic contents to the source/run.

## 6. Artifact immutability and overwrite

Modern upload-artifact versions create immutable artifacts with unique IDs. A subsequent upload with the same name and overwrite enabled deletes/replaces the prior artifact and creates a new ID.

PR0 policy:
- overwrite=false;
- one upload per job;
- unique artifact name includes source commit/run ID/run attempt;
- no artifact merge step;
- no shared matrix upload name;
- no deletion step;
- exact artifact ID used for read-back;
- any corrected report creates a new run/attempt and artifact ID.

A name is a display label, not the artifact's primary identity.

## 7. Retention, expiration and deletion

### 7.1 Initial retention proposal
- successful PR artifacts: 30 days;
- PARTIAL/FAILED diagnostic artifacts: 14 days;
- approved baseline evidence: 90 days where repository/organization limits permit, or a separately approved durable archive.

Verify the repository/organization/enterprise maximum. A workflow cannot set retention beyond the configured ceiling.

### 7.2 Deletion
- PR0 workflow receives no actions:write permission.
- Workflow cannot delete or overwrite artifacts.
- Repository administrators can still delete artifacts or workflow runs.
- Deletion may remove artifact access even when the source commit remains.
- A deleted artifact is classified ARTIFACT_UNAVAILABLE, not automatically DIGEST_INVALID.

### 7.3 Expiration
- Record retention-days and expires_at when available.
- After expiration, artifact URL is no longer usable.
- An expired artifact cannot be treated as retrievable evidence.
- The source commit/schema/lock/golden vectors remain useful for rerunning the audit, but a new run is not the same historical artifact.

### 7.4 Long-term evidence
If long-term audit retention is required:
- obtain explicit owner approval;
- preserve exact artifact bytes in a controlled archive;
- record source commit, report digest, artifact digest, original GitHub artifact ID and preservation timestamp;
- verify preserved copy by read-back;
- do not upload automatically to a paid or external storage service;
- do not store secrets or learner data.

## 8. Integrity hash vs cryptographic provenance

### Integrity hashes establish
- exact bytes match a recorded digest;
- members were not accidentally corrupted after digest generation;
- archive download matches upload output when verification succeeds.

### Integrity hashes do not establish
- the workflow code was benign;
- the runner was uncompromised;
- the action source was trustworthy;
- the report is factually correct;
- the source was reviewed/approved;
- the person who initiated the run was authorized.

### Attestation option
GitHub artifact attestations/Sigstore could bind artifact digest to workflow identity and OIDC provenance. This requires additional permissions/actions and a trust-policy decision. It must not be enabled in the untrusted PR parser job without a separate security review.

Initial PR0:
- no id-token:write;
- no attestation action;
- no signing key;
- no claim of signed provenance;
- retain run/workflow/action SHA metadata and artifact digest.

## 9. Tamper scenarios and required outcomes

| Mutation | Expected result |
|---|---|
| Change one report byte | report digest mismatch; fail |
| Change one receipt byte | receipt digest mismatch; fail |
| Change one source manifest hash | source manifest/report linkage mismatch; fail |
| Add an unexpected file | archive allowlist failure |
| Duplicate filename with different case | archive failure |
| Add ../ path | archive failure before extraction |
| Add symlink entry | archive failure |
| Inflate uncompressed size beyond cap | archive failure |
| Change outer artifact archive | artifact digest mismatch; fail |
| Download different artifact by same name | prevented by exact artifact ID |
| Artifact ID missing | fail |
| Artifact expired | unavailable; no success |
| Artifact manually deleted | unavailable; no success |
| Manifest and checksums both replaced before upload | cannot establish trusted origin from hashes alone; requires source/workflow review or attestation |
| Runner compromised before upload | outside hash-only guarantee; security incident |

## 10. Security finding codes

- ART001 — artifact ID missing.
- ART002 — upload digest missing.
- ART003 — artifact digest mismatch.
- ART004 — archive member count exceeded.
- ART005 — compressed/uncompressed size exceeded.
- ART006 — compression ratio exceeded.
- ART007 — unsafe archive path.
- ART008 — duplicate normalized member path.
- ART009 — symlink/special file entry.
- ART010 — encrypted/unsupported compression entry.
- ART011 — unexpected member.
- ART012 — missing required member.
- ART013 — member SHA-256 mismatch.
- ART014 — manifest/checksum mismatch.
- ART015 — report/receipt digest mismatch.
- ART016 — source/run/attempt identity mismatch.
- ART017 — artifact expired/deleted/unavailable.
- ART018 — overwrite attempted.
- ART019 — post-upload receipt missing.
- ART020 — provenance claim exceeds evidence (hash described as signature).

All ART001–ART020 block a COMPLETE post-upload result.

## 11. Acceptance criteria

- [ ] Exact artifact ID is used for download.
- [ ] Artifact digest mismatch is configured to error.
- [ ] Raw archive digest is checked before extraction.
- [ ] Archive path/member/size/compression limits are enforced.
- [ ] Symlinks, special files, encrypted members and nested archives are rejected.
- [ ] Extraction uses the same downloaded bytes that were hashed.
- [ ] No unguarded extractall or pickle.
- [ ] Exact member allowlist and all member hashes verify.
- [ ] Artifact is immutable and overwrite=false.
- [ ] Workflow has no artifact deletion permission.
- [ ] Retention/expiry are explicit.
- [ ] Deleted/expired artifacts are reported unavailable, not silently replaced.
- [ ] Integrity hash is not called cryptographic provenance.
- [ ] Attestation requires a separate approval/security design.

## 12. Next batch

**Batch 298 — PR0 Artifact Attestation, OIDC Permissions and Provenance Trust-Policy Decision.**

- Compare hash-only artifact integrity with GitHub artifact attestations and Sigstore provenance.
- Verify current action permissions and supported artifact attestation workflow.
- Determine whether attestation is useful for an untrusted PR report-only job or should be restricted to protected-branch runs.
- Specify the minimal trust policy and permission boundary without enabling it.
- Documentation-only; no OIDC permission, signing, attestation or workflow changes.
