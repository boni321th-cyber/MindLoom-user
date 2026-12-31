# D-01 G1-A Export Retention, Quarantine Deletion, Data Minimization and Privacy Lifecycle Rules — Batch 571

**Document ID:** MINDLOOM-ARCH-576  
**Research batch:** 571  
**Status:** IN_RESEARCH / DRAFT — retention/privacy lifecycle protocol; no storage, export or deletion performed  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–575  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch defines retention and deletion for owner-supplied exports, evidence packages, redaction receipts, identity/authority artifacts, audit metadata and accidental quarantine inputs.

The controlling rules are:
1. **Do not ingest prohibited data.** Secret values, database application rows, raw logs and credentials are outside the evidence package.
2. **Quarantine is temporary, not a retention store.** If prohibited data arrives accidentally, stop processing, do not echo/hash it, and delete it under the approved incident procedure.
3. **Retention is purpose- and claim-specific.** No numeric retention duration is assigned without owner/privacy/legal approval.
4. **Evidence is immutable while retained, but not permanent by default.** Expiry, supersession and deletion are append-only lifecycle events.
5. **Deletion must cover replicas, versions, caches and backups.** If the storage provider controls backup expiry and cannot provide immediate deletion, record residual retention and do not claim immediate erasure.
6. **Cryptographic erasure is conditional.** It is only claimed when the key hierarchy, encryption coverage and all backup/replica copies satisfy the approved sanitization standard.
7. **Audit records must be sufficient but minimized.** Retain non-secret event metadata, digests of sanitized projections, and deletion receipts—not the prohibited content itself.

This is a design specification. No export, storage object, quarantine item or deletion operation was performed.

## 2. Data classes and handling rules

| Data class | Examples | Collection rule | Retention rule |
|---|---|---|---|
| D0 — Prohibited secret material | API tokens, passwords, private keys, env values, secret-file contents, DB credentials | Never collect/transfer | If accidentally received, quarantine and delete; no raw digest |
| D1 — Prohibited application content | student/lesson/assessment/auth rows, application table rows | Never collect | If accidentally received, quarantine and delete; no row digest |
| D2 — Sensitive operational content | raw logs, job artifacts, screenshots with values, SQL result sets | Excluded by default | Do not retain; sanitized incident metadata only |
| D3 — Limited provider metadata | repo/workspace/service/project IDs, deploy status, migration version/name | Collect only for approved claims | Claim-specific retention |
| D4 — Sensitive configuration metadata | env key names, role names, grants, schema object names, branch rules | Minimize/allowlist and restrict access | Retain only while claim/audit purpose requires |
| D5 — Authority artifacts | identity attestation, owner confirmation, scope approval, action approval | Collect only when explicitly authorized | Expiry/revocation and audit policy; never include token material |
| D6 — Evidence artifacts | sanitized exports, permission receipts, package manifests, reviewer receipts | Immutable after acceptance | Owner-defined evidence/audit retention |
| D7 — Synthetic test data | non-secret canaries, fake IDs and test fixtures | Offline test only | Short-lived; destroy after test/report generation |

Key names and database object names may themselves reveal internal architecture or secret purpose. They are not automatically public metadata. Collect only fields needed for a registered claim and restrict display/export.

## 3. Retention policy record

Every retained artifact family requires a retention policy record:

- retention_policy_id/version;
- artifact/data class;
- purpose and claim/gate references;
- owner/system responsible;
- applicable legal/regulatory/contractual basis (if any);
- start event (created, accepted, superseded, incident closed);
- minimum retention period;
- maximum retention period;
- review interval;
- deletion trigger;
- legal hold behavior;
- backup/replica treatment;
- sanitization method;
- deletion verification method;
- residual-retention disclosure;
- owner/privacy/legal approval.

No duration may be guessed from a common default. If a retention policy is missing, the artifact is NOT_APPROVED_FOR_PERSISTENT_STORAGE; use ephemeral processing only.

## 4. Artifact-specific retention matrix

| Artifact | Default handling | Retention decision | Deletion trigger |
|---|---|---|---|
| Raw provider API response without sensitive fields | Do not persist by default; project allowlisted fields | Only if claim requires and owner approves | claim/audit purpose ends |
| Raw secret-bearing source response | Never transfer to evidence system | No evidence-system retention | immediate quarantine/purge under incident process |
| Owner-sanitized export | Encrypted, immutable, scope-limited | Owner-approved claim/audit period | expiry, purpose end, approved deletion request |
| Sanitized export digest/manifest | Keep with package | Same as package or claim retention | package deletion |
| Permission manifest/receipt | Keep non-secret scope metadata | Until claims/gates and audit purpose expire | credential/claim history retention ends |
| OWNER_IDENTITY_ATTESTATION | Minimal issuer/subject/auth event refs | Until dependent authority decisions expire plus approved audit period | expiry and audit period end |
| OWNER_CONFIRMATION | Immutable resource ID/intent | Until resource mapping is superseded and audit period ends | supersession/retention expiry |
| EVIDENCE_SCOPE_APPROVAL | Exact plan/scope/expiry | Until run and audit period end | scope expiry plus audit period |
| OWNER_APPROVAL | Exact action/package/target digest | Until action dispute/retention period ends | approved retention expiry |
| PREFLIGHT/ACTION/RECOVERY receipts | Non-secret operation/target/outcome metadata | Audit policy | audit period end |
| Redaction receipt | Sanitized policy/count/digest only | Retain with accepted package | package deletion |
| Quarantine item with prohibited value | Isolate; do not index or echo | Ephemeral only, except legal hold outside this system | immediate purge after incident handling |
| Deletion receipt | Metadata only; no deleted content | Retain under audit policy | audit period end |
| Synthetic fixtures | Offline and non-secret | Minimal development/test period | test cycle ends |

## 5. Quarantine lifecycle

### 5.1 Trigger conditions
- scanner detects a secret/value/credential;
- parser finds prohibited application rows;
- unexpected nested field contains sensitive content;
- raw screenshot/HAR/log/archive is uploaded;
- source artifact digest exists for a secret-bearing input;
- archive size/depth/path constraints are violated;
- sanitizer or schema validator fails in a way that may expose raw content.

### 5.2 Quarantine rules
- stop parsing/normalization immediately;
- do not include matched value or raw snippet in error messages;
- do not hash the secret value or raw secret-bearing artifact;
- store only opaque quarantine ID, source export ID, safe finding code and detection time;
- isolate from search/index/preview/AI context;
- prevent connector/file preview and downstream tool access;
- notify owner through approved channel without including the value;
- rotate/revoke the affected credential if compromise/exposure is plausible;
- delete the prohibited content as soon as incident handling permits;
- retain only a sanitized incident receipt.

### 5.3 Quarantine states
- QUARANTINE_PENDING;
- QUARANTINED;
- INCIDENT_REVIEW;
- DELETE_REQUESTED;
- DELETE_IN_PROGRESS;
- DELETED;
- DELETE_UNKNOWN;
- LEGAL_HOLD_EXTERNAL;
- INCIDENT_CLOSED.

No quarantine item may transition to ACCEPTED_EVIDENCE. A sanitized replacement must receive a new export_id and digest.

### 5.4 Legal hold
If a legal/regulatory hold requires retention of content that this evidence system prohibits:
- do not move raw secret/application data into the evidence package;
- refer to the owner/legal vault using a non-secret hold/reference ID;
- retain only sanitized metadata and legal-hold authority receipt here;
- legal counsel/privacy owner controls the separate vault and access;
- document any residual inability to delete; do not claim deletion or erasure.

## 6. Deletion and sanitization protocol

### 6.1 Logical deletion
- identify exact artifact/object IDs, versions and replicas;
- stop new reads/writes and remove access permissions;
- delete primary object and all object versions;
- remove indexes, caches, previews, derived files and temporary copies;
- delete references from active manifests where policy allows, while retaining a minimal tombstone/deletion receipt;
- verify primary object is inaccessible;
- query provider retention/backups policy for residual copies.

### 6.2 Cryptographic erasure
Cryptographic erase may be claimed only if:
- data was encrypted before sensitive content was written;
- encryption keys meet the approved cryptographic strength and management standard;
- a unique per-object or per-cohort data-encryption key is used with a known wrapping-key hierarchy;
- every replica/backup copy is encrypted under the key(s) being destroyed;
- all wrapped copies/key versions and recovery escrow paths are addressed;
- key destruction is independently confirmed by the KMS/key-management system;
- provider backup semantics are understood;
- no plaintext temporary/cache/export copy remains.

If keys are shared across unrelated evidence objects, destroying them may delete unrelated evidence and is not an acceptable targeted erasure method. If a provider retains immutable backups until expiry, record DELETE_PENDING_BACKUP_EXPIRY, not CRYPTO_ERASED.

### 6.3 Media sanitization
For physical/logical storage disposal, select sanitization method according to data sensitivity, storage type and provider capabilities. Use the current approved organizational standard. NIST SP 800-88 Rev. 2 is a reference framework; it does not make a generic cloud delete API call proof of media sanitization.

### 6.4 Deletion verification
Deletion verification must distinguish:
- delete request accepted;
- primary object absent;
- all known versions/replicas deleted;
- caches/indexes cleared;
- backup copies expired or cryptographically erased;
- provider confirmation received;
- residual copies unknown.

Do not compress these into one boolean deleted=true.

## 7. Deletion receipt schema

Required fields:
- deletion_receipt_id;
- target artifact/object IDs;
- data class and storage locations;
- source package/export ID;
- deletion request actor and authority ref;
- requested_at/completed_at;
- operation IDs and provider/storage receipts;
- primary object result;
- version/replica result;
- cache/index result;
- backup result and residual expiry;
- key-destruction result if cryptographic erase is claimed;
- verification method;
- unresolved copies/limitations;
- final state;
- reviewer/owner sign-off where required;
- receipt digest/signature.

Do not include:
- deleted secret values;
- raw deleted content;
- raw source digest of secret-bearing artifacts;
- token values or database rows;
- reversible identifiers beyond what is necessary to prove the target object.

## 8. Backup, replica and retention-window controls

The storage design must inventory:
- primary object store;
- version history/object lock;
- cross-region replication;
- snapshots;
- backup systems;
- CDN/cache layers;
- search indexes/previews;
- temporary processing directories;
- connected app copies;
- export/download locations.

For each location, record:
- retention/expiry policy;
- delete propagation behavior;
- whether immediate delete is supported;
- immutable backup/lock constraints;
- encryption/key boundary;
- verification source.

If backup copies cannot be individually deleted, retain an explicit residual expiry window. Do not promise immediate erasure until every known copy is addressed or its expiry is documented.

## 9. Data minimization and privacy rules

### 9.1 Principal identity
- use issuer-scoped opaque principal IDs;
- omit personal email/display name unless needed for authority mapping;
- do not store full identity tokens or session data;
- separate provider principal ID from human identity subject;
- restrict access to identity mapping.

### 9.2 Environment key names
- key names may disclose internal systems, vendors, database roles or secret purpose;
- include only names needed for a registered claim;
- store direct/group source and resource identity;
- do not store values, value hashes, prefixes, suffixes or lengths;
- restrict visibility to the claim reviewer/owner role.

### 9.3 Database metadata
- allowlist schema/object classes and names;
- avoid function bodies, policy expressions or comments unless specifically reviewed;
- avoid table rows, samples, counts that can reveal small-group sensitive data unless necessary;
- do not collect auth user metadata;
- distinguish object count from application data volume.

### 9.4 Logs and telemetry
- no raw provider logs by default;
- do not put resource names, key names, SQL text, query parameters, user IDs or tokens into metric labels;
- use opaque IDs and bounded finding codes;
- error messages identify field path and finding, never matched value;
- retain only safe event counts/timing.

### 9.5 Export and reviewer access
- owner export is encrypted in transit and at rest;
- reviewers receive only sanitized package fields required for their review;
- no broad access to all evidence packages;
- every read/export/download is audited;
- access expires when review is complete or authority is revoked.

## 10. Retention state machine

Proposed artifact lifecycle:
- CREATED;
- QUARANTINED;
- SANITIZED;
- VALIDATED;
- ACCEPTED;
- ACTIVE_FOR_CLAIM;
- SUPERSEDED;
- EXPIRED;
- LEGAL_HOLD;
- DELETE_REQUESTED;
- DELETE_IN_PROGRESS;
- DELETED_PRIMARY;
- DELETED_ALL_KNOWN_COPIES;
- CRYPTO_ERASED;
- DELETE_PENDING_BACKUP_EXPIRY;
- DELETE_UNKNOWN;
- REJECTED.

Rules:
- artifacts are immutable; state changes are append-only lifecycle events;
- SUPERSEDED does not mean deleted;
- EXPIRED does not mean deleted;
- DELETED_PRIMARY does not mean backups/replicas are gone;
- CRYPTO_ERASED requires key and copy proof;
- DELETE_UNKNOWN blocks any deletion-complete claim;
- LEGAL_HOLD requires an authorized hold receipt and review date;
- quarantine content never becomes accepted evidence.

## 11. Proposed findings

- RET001 — retention policy missing for persistent artifact.
- RET002 — quarantine item retained beyond approved incident window.
- RET003 — prohibited content indexed/previewed/used downstream.
- RET004 — raw secret-bearing artifact digest retained.
- RET005 — primary delete mistaken for all-copy deletion.
- RET006 — backup/replica/cache/index copy unaccounted.
- RET007 — cryptographic erase claimed without key/copy proof.
- RET008 — shared key destruction affects unrelated artifacts.
- RET009 — legal hold lacks authorized receipt/review date.
- RET010 — expired/superseded artifact still used for current gate.
- RET011 — principal PII retained without purpose.
- RET012 — environment key names retained beyond claim need.
- RET013 — database object metadata exceeds allowlist.
- RET014 — raw logs/SQL/application rows retained.
- RET015 — deletion receipt contains deleted secret/content.
- RET016 — backup expiry window omitted.
- RET017 — deletion status collapsed into a single boolean.
- RET018 — reviewer retains access after review/authority expiry.
- RET019 — storage index/cache/preview not cleared.
- RET020 — audit retention duration invented without owner/legal policy.

## 12. Acceptance tests

Future tests only; no tests or fixtures created.

- prohibited secret export triggers quarantine and is never indexed/previewed;
- raw secret-bearing source digest is not created;
- sanitized export retained only under an approved policy;
- expiry creates a deletion request but does not falsely assert deletion;
- primary delete with remaining backup reports DELETE_PENDING_BACKUP_EXPIRY;
- deletion receipt distinguishes primary, versions, replicas, cache and backup;
- cryptographic erase rejected if plaintext copy or shared key remains;
- legal hold prevents deletion only in separately authorized vault and retains no raw content in evidence package;
- key names and principal IDs are access-restricted and removed when no longer required;
- audit metadata retained without raw logs/secrets/application rows;
- expired reviewer access is denied;
- deletion request for a superseded package removes all approved copies and records proof;
- no deletion receipt contains raw deleted content or secret-derived digest.

## 13. Open decisions and blockers

1. Applicable legal/regulatory/contractual retention policy and records owner.
2. Retention durations for packages, approvals, reviewer receipts and audit metadata.
3. Quarantine purge SLA and incident/legal escalation.
4. Storage provider/object-store versioning, replication and backup behavior.
5. KMS/key hierarchy and whether per-object cryptographic erasure is technically available.
6. Deletion verification source for each storage location.
7. Legal hold vault boundary and approval.
8. Privacy classification of environment key names, principal IDs and database object names.
9. No storage, export, retention or deletion operation is authorized by this document.

## 14. Current state and change boundary

- Documentation-only retention, quarantine, deletion and privacy lifecycle rules.
- No data export, storage object, quarantine item or deletion operation created/performed.
- No provider account, credential, database role, secret, environment value, log or application row accessed.
- No schema, storage, KMS, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Research references

- NIST SP 800-88 Rev. 2 — Guidelines for Media Sanitization (final, September 2025): https://csrc.nist.gov/pubs/sp/800/88/r2/final
- NIST SP 800-53 Rev. 5 AU-11 — Audit Record Retention: https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf
- NIST SP 800-53 Rev. 5 SI-12 — Information Management and Retention: https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf
- ICO storage limitation principle (jurisdiction-specific guidance; applicability must be assessed): https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-protection-principles/a-guide-to-the-data-protection-principles/storage-limitation/
- D-01 Batch 568 export sanitization: architecture/573-d01-g1a-evidence-export-sanitization-owner-manifest-redaction-receipt-conformance-batch568.md

## 16. Next batch

**Batch 572 — D-01 G1-A Retention Schedule Decision Matrix, Legal Hold Boundaries and Deletion Proof Requirements.**

- Convert retention classes into a claim/artifact-specific schedule template without inventing durations.
- Define owner/privacy/legal decision inputs and expiry calculations.
- Specify backup/replica and provider-managed retention exceptions.
- Define exact acceptance thresholds for deletion receipts and cryptographic erase.
- Documentation-only; no retention, storage or deletion operations.
