# D-01 G1-A Evidence Package Integrity, Retention, Redaction and Audit-Chain Verification — Batch 505

**Document ID:** MINDLOOM-ARCH-510  
**Research batch:** 505  
**Status:** IN_RESEARCH / DRAFT — evidence integrity design; no artifact store or access policy implemented  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–509  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

The approval, event, action and recovery evidence is useful only if reviewers can establish what it contains, which source/baseline it refers to, whether it was altered, and who was allowed to read or change it.

This batch defines a versioned evidence package with:
- canonical manifests and stable artifact identities;
- separate source, event, action, receipt and review evidence;
- digest verification and optional append-only audit chaining;
- redaction that does not silently mutate the original evidence;
- least-privilege access and explicit retention/hold states;
- export and independent verification requirements.

A hash proves byte-level equality against a trusted expected digest. It does not prove who created the artifact, whether the original statement was truthful, whether the storage administrator did not replace both artifact and digest, or whether the approver was the repository owner. Stronger claims require signatures, independently held keys, trusted timestamps or externally witnessed checkpoints.

## 2. Evidence package boundary

A package represents one immutable review snapshot for one approval_id and stage_id. It is not itself an approval and cannot authorize any action.

### 2.1 Required package manifest

| Field | Meaning |
|---|---|
| package_schema_version | immutable schema version |
| package_id | stable unique package identity |
| package_type | APPROVAL / PREFLIGHT / ACTION / TEST / REVIEW / RECOVERY / CLOSURE |
| repository_id | canonical repository identity |
| stage_id | exact stage, here G1-A |
| approval_id | approval stream identity or null before approval |
| base_commit_sha | frozen source baseline |
| scope_digest | exact allowlist digest |
| created_at | trusted server timestamp |
| created_by_reference | opaque actor reference |
| artifact_count | number of manifest entries |
| artifacts | sorted artifact descriptors |
| previous_package_digest | optional prior package link |
| manifest_digest | digest of canonical manifest |
| signature_reference | optional external signature/checkpoint reference |

Every artifact descriptor includes:
- artifact_id;
- artifact_type;
- logical_path;
- media_type;
- byte_length;
- content_digest;
- schema_version if structured;
- source_commit_sha/blob SHA where applicable;
- created_at;
- sensitivity_class;
- redaction_view_reference if applicable;
- retention_class.

### 2.2 Package contents

Required evidence classes:
- frozen approval scope and owner decision;
- source baseline manifest and target blob digests;
- immutable approval events and state projection receipts;
- action admission and outbox/worker receipts;
- remote provider read-back evidence;
- test workflow/run evidence and exact source SHA;
- review decisions and reviewer findings;
- recovery/incident records if any;
- final closure record and unresolved risk list.

An absent artifact must be represented as NOT_PRESENT with a reason, not silently omitted.

## 3. Canonical serialization and digest rules

### 3.1 Canonical JSON

For JSON evidence:
- pin a canonicalization scheme and version;
- validate input against the exact schema before canonicalization;
- reject duplicate object keys, invalid number forms and unsupported values;
- use deterministic property ordering and string/number serialization;
- hash the canonical UTF-8 bytes, not an arbitrary in-memory representation;
- record canonicalization algorithm/version in the artifact descriptor.

RFC 8785 JSON Canonicalization Scheme provides a deterministic representation intended to make JSON data hashable. It is an informational RFC, not a substitute for application schema validation or a signature protocol.

### 3.2 Digest envelope

Use domain separation and explicit version tags:

`artifact_digest = H("MINDLOOM-EVIDENCE-ARTIFACT-v1" || 0x00 || canonical_bytes)`

`manifest_digest = H("MINDLOOM-EVIDENCE-MANIFEST-v1" || 0x00 || canonical_manifest_bytes)`

The selected hash algorithm must be named in the manifest and pinned for a package version. Algorithm migration requires a new digest field/version; never reinterpret an old digest using a new algorithm.

A digest is not encryption. It does not hide content and should not be treated as a secret.

### 3.3 Source and binary artifacts

- Preserve original raw bytes for source files and remote response captures when policy permits.
- Record exact byte length and digest.
- Do not normalize line endings or reformat source before hashing the source artifact.
- If a normalized semantic view is useful, store it as a separate derived artifact with its own digest and transformation version.
- For large binary artifacts, stream hashing with bounded memory; do not load unbounded files into process memory.

## 4. Append-only audit chain

### 4.1 Per-stream hash chain

For ordered approval events:

`event_hash_i = H("MINDLOOM-APPROVAL-EVENT-v1" || 0x00 || sequence_i || event_id_i || payload_digest_i || previous_event_hash)`

The first event uses a fixed genesis value defined by the stream schema. Every subsequent event references the previous event hash.

Verification checks:
- sequence is strictly monotonic;
- event_id is unique;
- payload digest matches canonical payload;
- previous_event_hash matches the prior event;
- event hash recomputes exactly;
- stream head matches the latest event.

### 4.2 Package chain

A package may reference the prior package digest for the same approval stream. This provides a detectable link between snapshots when the expected prior digest is trusted.

### 4.3 Merkle checkpoint option

A future audit service may periodically place event/package digests into a Merkle tree and publish a signed checkpoint to an independently controlled store. This can support inclusion and consistency proofs.

RFC 9162 describes append-only Merkle logging and auditing for Certificate Transparency. It is a useful design reference, not a claim that MindLoom implements Certificate Transparency or that a local Merkle tree is independently trustworthy.

### 4.4 Integrity limitations

- A hash chain detects local edits only when the verifier has a trusted earlier chain head.
- An administrator who can rewrite the entire database and recompute all hashes can rewrite an unanchored chain.
- A Merkle tree stored only beside the source database has the same trust-domain weakness.
- A signed checkpoint is meaningful only if signing keys are protected independently and verifiers can obtain the expected public key/checkpoint from a trusted channel.
- Trusted timestamps require an actual trusted timestamping authority or independently controlled time evidence; ordinary application timestamps are not equivalent.

No "tamper-proof" claim is allowed. Use "tamper-evident under the stated trust assumptions."

## 5. Redaction and privacy

### 5.1 Two-view model

Where evidence contains sensitive operational details:
- preserve a restricted original artifact only when necessary and authorized;
- create a sanitized review view as a separate derived artifact;
- link the sanitized view to the original artifact_id and transformation version;
- hash both artifacts independently;
- record the redaction reason and actor;
- never replace original bytes with redacted bytes under the original digest.

If the original should not be collected at all, collect only the minimum sanitized evidence from the outset.

### 5.2 Never collect into the evidence package

- access tokens, API keys, passwords or private signing keys;
- full authorization headers or cookies;
- database credentials/connection strings;
- personal secrets unrelated to the approval;
- raw environment dumps;
- unnecessary learner/user data;
- private payloads that are not required to prove the action.

### 5.3 Redaction correctness

- Redaction rules are versioned and deterministic.
- Redaction must preserve the fields needed to verify approval ID, action ID, baseline, status, timestamps and source provenance.
- If redaction removes a required verification field, the artifact is NOT_REVIEWABLE rather than silently accepted.
- Hashes of low-entropy secrets can leak information through guessing; do not store secret digests as a substitute for secret handling.
- Redaction must be reviewed for accidental disclosure before export.

## 6. Retention and legal hold

No retention duration is selected in this batch. The correct period depends on applicable law, repository governance, security policy, contractual obligations and storage cost.

Define retention classes:
- ACTIVE_REVIEW;
- APPROVAL_HISTORY;
- SECURITY_INCIDENT;
- TEST_EVIDENCE;
- REDACTED_EXPORT;
- LEGAL_HOLD;
- EXPIRED_PENDING_PURGE;
- PURGED_WITH_RECEIPT.

Rules:
- legal hold overrides routine expiry;
- purge must be authorized, logged and verifiable;
- purge a derived view and original separately according to their policies;
- retention metadata is immutable except by an appended policy event;
- expiry does not authorize silent deletion of an active incident;
- if a retention policy is unknown, preserve under restricted access pending policy decision rather than inventing a duration.

A purge receipt should include artifact IDs, policy version, approval authority, time, method and verification result, without retaining the deleted sensitive content.

## 7. Access control

Least-privilege roles:
- package writer: create new package/artifacts, no overwrite;
- evidence reader: read permitted package classes;
- redaction operator: create derived sanitized view, cannot modify original;
- reviewer: read review scope, add review decision;
- retention custodian: initiate approved expiry/purge workflow;
- auditor: verify chain and read metadata, no mutation;
- storage administrator: infrastructure access; not automatically an approval authority.

Controls:
- deny overwrite/delete for immutable artifacts to normal application identities;
- separate write and read permissions where possible;
- scope access by repository, stage and approval_id;
- require authenticated actor reference and audit every access to restricted evidence;
- rotate credentials and revoke stale identities;
- avoid public links for private evidence;
- exports expire or are revoked according to policy;
- no broad "all files" permission is needed for a single G1-A review.

## 8. Evidence verification algorithm

1. Obtain the package manifest through a trusted channel.
2. Validate package schema/version.
3. Verify manifest canonicalization and manifest digest.
4. For each artifact descriptor, verify artifact presence, byte length and content digest.
5. Verify source artifact SHA/blob references against the frozen repository baseline.
6. Verify approval event ordering, unique event IDs and hash-chain continuity.
7. Verify action receipts reference the same approval_id, state version, fencing epoch, baseline and scope.
8. Verify remote evidence matches the action identity and expected ref/path/SHA/run.
9. Verify test evidence is for the exact current source/test/workflow baseline.
10. Verify redacted views link to originals and carry independent digests.
11. Verify retention/sensitivity/access metadata.
12. Emit a deterministic verification report with PASS/FAIL/NOT_EVALUATED per artifact and per invariant.

Missing or inaccessible artifacts are NOT_EVALUATED/INCOMPLETE, not PASS. A mismatch is FAIL. Do not average verification results.

## 9. Export and review format

An export package contains:
- canonical manifest;
- artifacts or explicit external references;
- package verification report;
- event-chain verification result;
- redaction manifest;
- retention/sensitivity labels;
- reviewer checklist;
- unresolved issues.

The export must be self-describing and verifiable without access to the original ChatGPT conversation. It must not include secrets or unnecessary personal data.

A reviewer must be able to:
- identify exact repository, branch/commit and target blobs;
- trace every approval/action/test result to a source event;
- verify no required artifact is missing;
- distinguish current evidence from historical-only evidence;
- identify every redaction and its transformation version;
- verify the integrity chain under the declared trust assumptions.

## 10. Failure findings

- EVD001 — manifest digest mismatch.
- EVD002 — artifact content digest mismatch.
- EVD003 — artifact missing or inaccessible.
- EVD004 — unsupported/unknown schema version.
- EVD005 — canonicalization mismatch.
- EVD006 — event sequence gap/rollback/duplicate.
- EVD007 — audit-chain predecessor mismatch.
- EVD008 — unanchored chain presented as independently tamper-proof.
- EVD009 — signature/checkpoint key trust cannot be established.
- EVD010 — source artifact does not match frozen repository blob.
- EVD011 — receipt baseline/scope mismatch.
- EVD012 — redacted view is not linked to original.
- EVD013 — redaction removed required verification evidence.
- EVD014 — secret or unnecessary personal data detected.
- EVD015 — retention policy missing or conflicting.
- EVD016 — unauthorized artifact overwrite/delete attempt.
- EVD017 — export contains inaccessible external references.
- EVD018 — historical-only receipt presented as current.
- EVD019 — verification report omitted a required artifact.
- EVD020 — trusted timestamp/actor claim exceeds available evidence.

## 11. Acceptance criteria

- [ ] Package schema is versioned and deterministic.
- [ ] Every required artifact is present or explicitly NOT_PRESENT with reason.
- [ ] Canonicalization and digest algorithms are pinned.
- [ ] Raw source bytes are not silently normalized before hashing.
- [ ] Event chain is append-only and independently verifiable from a trusted head.
- [ ] Hashes are described as tamper-evident, not tamper-proof.
- [ ] Optional Merkle checkpoints have independent trust anchors.
- [ ] Redaction creates a separate derived artifact and never overwrites original evidence.
- [ ] Secrets are excluded rather than merely hashed.
- [ ] Retention durations remain unset until policy owners decide.
- [ ] Legal hold blocks routine purge.
- [ ] Access is scoped by role/repository/stage/approval.
- [ ] Verification reports PASS/FAIL/NOT_EVALUATED per artifact.
- [ ] Exports are self-describing and independently reviewable.
- [ ] No evidence store, artifact, access policy or retention automation is created in this batch.

## 12. References

- RFC 8785 — JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html
- RFC 9162 — Certificate Transparency Version 2.0 (append-only Merkle logs and auditing): https://www.rfc-editor.org/rfc/rfc9162.html

RFC 8785 provides a deterministic JSON representation for hashing/signing workflows; it does not validate application semantics. RFC 9162 provides an append-only transparency-log design; its security properties depend on the stated log, signature and auditing assumptions.

## 13. Current state

- Documentation-only evidence-integrity design.
- No evidence package, artifact store, signature, checkpoint, retention rule or access policy was created.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, test, PR, merge or deployment is authorized.

## 14. Next batch

**Batch 506 — D-01 G1-A Evidence Schema, Canonical Manifest and Verification Report Contract.**

- Define machine-readable logical schemas for package, artifact, event, receipt and verification report.
- Specify canonical field ordering, required/optional/null semantics and compatibility rules.
- Define verification report states and deterministic failure precedence.
- Provide representative schema examples without creating fake approval evidence.
- Documentation-only; no schema file, validator, artifact or test is created.
