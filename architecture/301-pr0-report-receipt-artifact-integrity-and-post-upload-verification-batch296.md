# PR0 Report/Receipt/Artifact Integrity Chain and Post-Upload Verification Protocol — Batch 296

**Document ID:** MINDLOOM-ARCH-301  
**Research batch:** 296  
**Status:** IN_RESEARCH / DRAFT — artifact integrity protocol; no workflow/artifact changes  
**Parent:** Documents 280, 282, 285, 287, 294 and 295

---

## 1. Executive result

The complete integrity chain is:

**Git commit/tree/blob → source manifest → parser/config identity → canonical report bytes/digest → execution receipt → artifact manifest/member hashes → GitHub artifact archive digest/ID → post-upload read-back verification.**

Each layer binds the previous layer without self-referential hashes.

GitHub Actions upload-artifact exposes artifact-id, artifact-url and artifact-digest outputs. Modern artifact actions use immutable artifact IDs; download-artifact can download by exact ID and supports digest-mismatch=error. PR0 should use these controls and then independently verify the report members after download.

A successful parser run is not enough. The required CI job succeeds only after the uploaded artifact has been read back and verified.

## 2. Integrity chain

### Layer 0 — Git source snapshot
Contains:
- repository identity;
- exact commit SHA;
- exact tree SHA;
- source path set;
- Git blob IDs;
- raw SHA-256 for every required file.

### Layer 1 — Source manifest
Contains:
- source file paths/modes/sizes;
- Git blob IDs;
- raw SHA-256 values;
- source manifest schema/version;
- source path-set digest.

Digest domain: MINDLOOM-SOURCE-MANIFEST-v1.

### Layer 2 — Parser identity
Contains:
- Python runtime;
- parser/extractor/scope/proof/semantic validator versions;
- parser config digest;
- audit lock digest;
- schema manifest digest;
- JCS package/version.

The report binds this identity. No secrets or local absolute paths are included.

### Layer 3 — Canonical report
Contains:
- source snapshot;
- parser identity;
- candidates and records;
- proof receipts/graph;
- invariants/findings;
- summary and derived report status.

Digest domain: MINDLOOM-CCM-REPORT-v1.

### Layer 4 — Execution receipt
Contains:
- exact report digest;
- source manifest digest;
- workflow/run/job identity;
- run attempt;
- event/commit identity;
- runner/toolchain/action SHAs;
- test/schema/JCS outcomes;
- execution status.

Digest domain: MINDLOOM-EXECUTION-RECEIPT-v1.

### Layer 5 — Artifact manifest
Contains:
- schema/version;
- exact member list;
- each member's relative path, size and SHA-256;
- report digest;
- execution receipt digest;
- source manifest digest;
- bundle type and status.

The manifest does not include its own digest. Its digest is placed in SHA256SUMS.

### Layer 6 — GitHub artifact
Contains the approved artifact files as one immutable GitHub Actions artifact. Capture:
- artifact ID;
- artifact name;
- artifact URL;
- artifact digest;
- workflow run ID;
- run attempt;
- retention-days setting.

The GitHub artifact archive digest is external metadata and is not written into the archive itself.

### Layer 7 — Post-upload receipt
Stored in the GitHub job summary/run metadata, outside the artifact:
- artifact ID/name/URL;
- upload action output digest;
- run ID/attempt;
- pre-upload member manifest digest;
- download/read-back result;
- downloaded archive digest;
- exact member verification result;
- retention setting/expiration where available.

This avoids circular digest construction.

## 3. Artifact member layout

One artifact contains only an allowlisted set:

- report.json;
- source-manifest.json;
- parser-summary.json;
- candidate-ledger.json;
- proof-graph.json or bounded proof-graph representation;
- semantic-validation.json;
- schema-validation.json;
- jcs-conformance-summary.json;
- execution-receipt.json;
- artifact-manifest.json;
- SHA256SUMS;
- README.txt.

Optional:
- unit-test-results.json for the PR0 parser conformance job only;
- sbom.cdx.json.

Do not include:
- full source code copies;
- full AST dumps;
- environment variables;
- secrets;
- local absolute paths;
- raw runner logs;
- database/learner records;
- cache directories;
- hidden files unless explicitly reviewed.

## 4. Non-circular member hashing

Construction order:

1. Generate report.json and canonical report bytes.
2. Compute report digest.
3. Generate source-manifest.json and compute source manifest digest.
4. Generate execution-receipt.json containing report/source digests.
5. Compute execution receipt digest.
6. Generate all other payload members.
7. Generate artifact-manifest.json listing every payload member except itself and SHA256SUMS.
8. Generate SHA256SUMS containing every payload member plus artifact-manifest.json.
9. Do not include SHA256SUMS' own hash in itself.
10. Upload the complete directory as one GitHub artifact.

The artifact manifest may include the SHA256SUMS filename but not its digest; SHA256SUMS includes the artifact manifest digest. No hash cycle exists.

## 5. Upload protocol

- Build the entire artifact in a unique temporary directory.
- Validate the exact allowlisted member set.
- Verify every member hash before upload.
- Generate a unique artifact name containing repository, source commit prefix, workflow run ID and run attempt.
- Use upload-artifact with overwrite=false.
- Set include-hidden-files=false.
- Set if-no-files-found=error.
- Set retention-days=30 initially, subject to repository/organization retention ceiling.
- Capture artifact-id, artifact-url and artifact-digest outputs.
- Fail if any output is empty.
- Do not upload multiple partial artifacts under the same name.
- Do not overwrite a previous run's artifact.

Modern upload-artifact versions create immutable artifacts with unique IDs. If an artifact name must be reused, overwriting creates a new artifact ID and removes the old artifact; PR0 must avoid this behavior by using unique run/attempt names and overwrite=false.

## 6. Exact-ID post-upload read-back

After upload:
1. Use the returned artifact ID, not just the artifact name.
2. Download the artifact from the same repository/run by exact artifact ID.
3. Set digest-mismatch behavior to error.
4. Prefer skip-decompress=true to obtain the raw artifact archive.
5. Compute SHA-256 of the downloaded archive and compare with upload artifact-digest.
6. Fail on mismatch.
7. Safely extract the archive into a clean directory.
8. Reject path traversal, absolute paths, symlinks, duplicate names, unexpected files or excessive uncompressed size.
9. Verify exact allowlisted member set.
10. Verify SHA256SUMS and artifact-manifest member digests.
11. Strict-parse report/receipt/manifest JSON.
12. Revalidate schema, semantic report digest and receipt digest.
13. Verify source commit/run ID/attempt match current workflow context.
14. Write post-upload receipt to the job summary.
15. Allow the required gate to pass only after all checks succeed.

Downloading by exact artifact ID avoids a name-based time-of-check/time-of-use ambiguity.

## 7. Digest mismatch handling

GitHub's download-artifact action supports a digest-mismatch behavior and defaults to error in its current action metadata. The workflow must pin a reviewed action commit that contains this input and set it explicitly to error.

Do not rely only on a warning in the workflow log. The post-upload verification step must have a non-zero exit on:
- outer artifact archive digest mismatch;
- missing artifact ID;
- empty upload digest;
- inner member digest mismatch;
- report digest mismatch;
- execution receipt digest mismatch;
- source commit/run/attempt mismatch;
- unexpected or missing member.

If the pinned download action does not expose the required digest behavior, block use until an equivalent explicit verification is implemented.

## 8. Immutable artifact and overwrite policy

- One upload per job.
- One artifact per run attempt.
- Unique name includes run attempt.
- overwrite=false.
- No matrix workers upload to a shared name.
- No merge-artifacts step unless separately reviewed.
- No artifact mutation after upload.
- Any corrected report requires a new run/attempt and a new artifact ID.
- Preserve prior failed artifacts for diagnosis until their configured expiration.

The artifact ID, not its name or URL, is the authoritative object identity.

## 9. Retention and retrieval

Initial proposal:
- PR artifacts: 30 days;
- failed diagnostic artifacts: 14 days if repository policy permits;
- approved baseline evidence: separately preserved under an owner-approved archival policy.

Verify repository/organization/enterprise maximum retention before setting the workflow input. A requested retention period cannot exceed the configured maximum.

GitHub artifacts are not permanent storage:
- artifacts expire;
- deleting the workflow run or repository can make them unavailable;
- URLs stop working after expiration/deletion;
- artifact ID and SHA do not guarantee long-term retrieval.

For long-term historical evidence, preserve the approved archive in a version-controlled or separately managed evidence store only after explicit owner approval. Do not automatically copy learner data or secrets.

## 10. Post-upload receipt schema

Required fields:
- post_upload_receipt_version;
- repository;
- source_commit_sha;
- workflow_id;
- run_id;
- run_attempt;
- job_id;
- artifact_id;
- artifact_name;
- artifact_url;
- upload_artifact_digest;
- downloaded_archive_sha256;
- archive_digest_match;
- artifact_member_manifest_digest;
- report_digest;
- execution_receipt_digest;
- member_verification_status;
- report_status;
- retention_days;
- expires_at if exposed;
- post_upload_status.

The post-upload receipt is outside the artifact and is not part of report digest. It must not contain secrets or temporary signed download URLs.

## 11. Failure matrix

| Failure | Required result |
|---|---|
| Report digest invalid before upload | no upload; FAILED |
| Receipt digest invalid | no upload; FAILED |
| Missing/extra artifact member | no upload; FAILED |
| Upload action fails | CI failure |
| artifact-id empty | CI failure |
| artifact-digest empty | CI failure |
| exact-ID download fails | CI failure |
| outer archive digest mismatch | CI failure |
| archive extraction unsafe | CI failure |
| member hash mismatch | CI failure |
| source commit mismatch | CI failure |
| run ID/attempt mismatch | CI failure |
| report/receipt read-back mismatch | CI failure |
| artifact expired before required verification | CI failure |
| job cancelled before read-back | cancelled/blocking |
| retention policy invalid | CI failure |

## 12. Security considerations

- Artifact archive is untrusted input during read-back even though it was produced by the same workflow.
- Extract only into a clean temporary directory.
- Enforce maximum compressed/uncompressed size and member count.
- Reject absolute paths, parent traversal, symlink entries and duplicate normalized names.
- Never execute files from the artifact.
- Never deserialize pickle.
- Strict-parse JSON with Batch 289 admission policy.
- No secrets or environment dumps in the artifact.
- No post-upload artifact overwrite.
- Download exact artifact ID.
- Verify both GitHub artifact digest and internal member digests.

## 13. Acceptance criteria

- [ ] One immutable artifact contains the complete report/receipt/member set.
- [ ] Report and execution receipt are independently digested.
- [ ] Artifact manifest and SHA256SUMS are non-circular.
- [ ] Artifact name includes commit/run/attempt.
- [ ] Upload uses overwrite=false and if-no-files-found=error.
- [ ] Artifact ID and digest outputs are captured.
- [ ] Download uses exact artifact ID.
- [ ] Digest mismatch is configured as error.
- [ ] Downloaded archive SHA is checked.
- [ ] Extracted member set and hashes are checked.
- [ ] Report/receipt are strict-parsed and revalidated.
- [ ] Post-upload receipt binds artifact to commit/run/attempt.
- [ ] Job cannot pass before read-back verification.
- [ ] Retention is explicit and within repository policy.
- [ ] No source, secrets, caches or learner data are included.

## 14. References

- GitHub upload-artifact outputs and immutable artifact behavior: https://github.com/actions/upload-artifact
- GitHub download-artifact exact artifact ID and digest mismatch input: https://github.com/actions/download-artifact
- GitHub artifact digest validation: https://docs.github.com/en/actions/tutorials/store-and-share-data
- GitHub artifact retention configuration: https://docs.github.com/en/actions/tutorials/store-and-share-data

## 15. Next batch

**Batch 297 — PR0 Artifact Threat Model, Archive Extraction Safety and Retention/Deletion Controls.**

- Define threat actors and tampering paths for source, worker output, artifact manifest, GitHub artifact and download.
- Specify archive bomb/path traversal/symlink/duplicate-file defenses.
- Define retention expiry, deletion and historical verification behavior.
- Separate integrity hashes from cryptographic provenance/attestation.
- Documentation-only; no workflow, artifact, source or storage changes.
