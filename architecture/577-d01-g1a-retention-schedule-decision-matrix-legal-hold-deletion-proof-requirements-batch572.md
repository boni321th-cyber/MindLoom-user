# D-01 G1-A Retention Schedule Decision Matrix, Legal Hold Boundaries and Deletion Proof Requirements — Batch 572

**Document ID:** MINDLOOM-ARCH-577  
**Research batch:** 572  
**Status:** IN_RESEARCH / DRAFT — retention decision framework; no retention periods approved and no deletion performed  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–576  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch turns the D0–D7 data classes into a decision framework for retention schedules, legal holds and deletion acceptance.

No numeric retention period is invented. Each persistent artifact must have a named owner, purpose, claim/gate dependency, legal/contractual basis where applicable, start event, maximum retention, review date, deletion method and backup/replica disposition.

The central decisions are:
- **D0/D1 prohibited data is never part of an evidence package.** Accidental receipt triggers quarantine and deletion; legal hold must be handled in a separate owner/legal vault.
- **Unknown retention policy means no persistent storage.** Ephemeral processing only.
- **Expiry, supersession and deletion are separate states.** Expired/superseded does not mean erased.
- **Deletion proof is layered.** Primary object deletion, version/replica/cache deletion, backup expiry and cryptographic erasure are separate claims.
- **A cryptographic erase claim requires key hierarchy and copy coverage evidence.** A delete API response is not cryptographic erasure.
- **Retention itself must be privacy-minimized.** Digests, principal IDs, key names and reviewer signatures may still be sensitive or personal data when linkable.

No storage/retention setting or deletion action was performed.

## 2. Retention schedule decision template

Every artifact family receives a decision record with:

| Field | Decision required |
|---|---|
| schedule_id/version | Stable policy identity |
| artifact/data class | D0–D7 plus exact artifact type |
| purpose | Specific claim/gate/audit purpose |
| necessity statement | Why each retained field is needed |
| data owner | Accountable system/record owner |
| privacy owner | Responsible privacy contact/role |
| legal basis/contract | Applicable basis if personal/confidential data is processed |
| jurisdiction | Applicable legal/contractual environment; must be assessed, not inferred from user location |
| retention start event | Created, accepted, superseded, incident closed or other exact event |
| minimum period | Only where legally/contractually required |
| ordinary period | Owner-approved period for purpose |
| absolute maximum | Maximum absent a separately approved legal hold |
| review cadence | Scheduled retention review |
| purpose-end event | Claim/gate/audit purpose completion |
| deletion trigger | Exact condition and responsible actor |
| legal hold policy | Authority, scope, review date and release condition |
| backup policy | Versions, replicas, snapshots, backups and expiry |
| sanitization method | Logical delete, provider deletion, crypto erase or media sanitization |
| verification method | Independent evidence required |
| residual retention | Any provider-controlled backup/hold window |
| approval | Owner/privacy/legal acceptance and policy digest |

### 2.1 Retention calculation

The schedule must define:
- retention_start;
- purpose_end;
- ordinary_delete_due;
- absolute_delete_not_after;
- legal_hold_state;
- backup_expiry_due.

A candidate rule is:

`ordinary_delete_due = min(absolute_delete_not_after, purpose_end + approved_post_purpose_period)`

This is only a template. The post-purpose period and absolute maximum must be owner/privacy/legal-approved. A legal hold may suspend ordinary deletion only for the specifically identified artifact set and only under authorized process. It does not authorize storing prohibited secrets/application rows in this evidence system.

## 3. D0–D7 retention decision matrix

| Class | Default collection/storage | Retention decision | Deletion trigger | Non-negotiable boundary |
|---|---|---|---|---|
| D0 — Prohibited secrets | Never collect; accidental receipt only in quarantine | No persistent evidence-system retention | Immediate incident purge after safe handling | No raw digest, prefix/suffix/hash or value |
| D1 — Prohibited application rows | Never collect; accidental receipt only in quarantine | No persistent evidence-system retention | Immediate incident purge | No student/lesson/auth/application rows |
| D2 — Raw logs/artifacts | Excluded by default | No retention in current D-01 scope | Immediate reject/purge if received | No raw log/artifact transfer |
| D3 — Limited provider metadata | Allowlisted fields only | Claim-specific period | Claim purpose + approved audit period ends | Immutable IDs/time/provenance only |
| D4 — Sensitive configuration metadata | Exact allowlist; field-level access | Shortest period that supports the claim/audit | Claim expires/superseded + approved audit period | Key/object names restricted; no values |
| D5 — Authority artifacts | Minimal fields; signed immutable records | Through authority use and required audit/dispute window | Expiry + approved audit retention | No tokens/session secrets; authority domain exact |
| D6 — Evidence artifacts | Sanitized exports/packages/receipts | Owner-approved audit/evidence schedule | Retention schedule expires or approved deletion request | Preserve integrity until deletion; no secret content |
| D7 — Synthetic fixtures | Offline, non-secret only | Development/test lifecycle only | Test cycle/report complete | No real credentials or user data |

### 3.1 D0/D1 exception boundary

A legal hold or incident investigation does not automatically make D0/D1 content acceptable in this evidence system. If the law requires preservation of prohibited content:
- the content remains in the owner's separate legal/incident vault;
- the evidence package stores only a non-secret reference/hold ID and safe metadata;
- access, retention and deletion are controlled by the owner/legal authority;
- no raw content or raw digest is imported into D-01.

## 4. Artifact-specific schedule worksheet

The following entries are templates, not approved durations.

| Artifact | Start event | Purpose-end event | Retention owner | Deletion verification |
|---|---|---|---|---|
| GitHub repository/source evidence | package accepted | source claim/audit purpose ends | evidence owner | object/version inventory + package deletion receipt |
| GitHub branch policy export | export accepted | branch policy claim superseded/expired | repo owner | export object deletion + backup state |
| GitHub CI metadata export | export accepted | CI/release audit purpose ends | repo/evidence owner | export deletion + receipt |
| Render direct/group key manifest | owner export accepted | environment inventory claim expires | Render resource owner | sanitized export deletion + backup state |
| Supabase catalog/security export | export accepted | database posture claim expires | database owner | export/query artifact deletion + receipt |
| Permission manifest/receipt | permission observation accepted | credential/claim audit purpose ends | security owner | receipt deletion; no credential secret exists |
| Identity attestation | issued | dependent authority/action window and audit purpose end | identity/security owner | identity artifact deletion/tombstone |
| Owner confirmation/scope approval | issued | resource/scope superseded and audit purpose end | owner | artifact deletion/tombstone |
| Owner action approval | issued/consumed | action dispute/audit period end | owner/security | approval/consumption receipts deleted under schedule |
| Reviewer attestation | review completed | audit period end | review owner | signature/receipt deletion |
| Evidence package | package accepted | audit/legal/claim purpose end | evidence owner | all package objects/versions/replicas addressed |
| Redaction receipt | sanitized export accepted | package deletion | privacy owner | receipt deletion with package |
| Quarantine item | accidental receipt | incident handling complete | incident/privacy owner | deletion proof; no accepted evidence |
| Deletion receipt | deletion event | audit period end | records owner | itself deleted at end of schedule |
| Synthetic fixtures | test generated | test cycle complete | engineering owner | test fixture/artifact cleanup |

## 5. Legal hold boundaries

### 5.1 Required legal hold record
- hold_id;
- authority/issuer identity;
- case/reference ID;
- legal/contractual basis;
- exact artifact/resource IDs;
- exact data classes covered;
- hold_start and review_due;
- custodian;
- permitted access roles;
- prohibited processing/use;
- release condition;
- release authority;
- audit events.

### 5.2 Hold rules
- hold must be scoped to exact artifacts; no blanket hold on all evidence;
- hold requires authorized legal/privacy owner;
- hold does not grant new provider access or mutation permission;
- hold does not change owner identity/scope/action approvals;
- hold is reviewed periodically;
- release event triggers ordinary deletion workflow;
- if hold requires prohibited secret/application data, preserve only in separate legal vault and store a reference here;
- if a storage provider's immutable backup cannot be deleted, record its expiry and access restriction.

### 5.3 Legal hold vs right-to-erasure/deletion request
When a deletion request conflicts with a hold:
- record the request and exact artifact scope;
- verify the hold authority and applicable basis;
- do not decide legal priority in the evidence tool;
- refer to the designated legal/privacy authority;
- restrict access while disputed;
- retain only what the legal authority confirms is necessary;
- document partial deletion or hold exception without claiming complete deletion.

Applicability of any privacy law depends on the actual controller/processor, data subjects, processing purpose and jurisdiction. Do not assume a legal regime from a user's current location.

## 6. Deletion proof levels

| Level | Proof | What may be claimed |
|---|---|---|
| DLV0 | Deletion requested | Request submitted only |
| DLV1 | Primary object delete acknowledged | Primary object deletion requested/accepted |
| DLV2 | Primary object no longer retrievable | Primary logical deletion verified |
| DLV3 | All known object versions/replicas/caches/indexes addressed | All known active copies deleted |
| DLV4 | Backup retention expired or provider attests backup removal | Backup disposition verified within stated scope |
| DLV5 | Cryptographic erase requirements and key destruction verified | Data access infeasible under stated key/copy assumptions |
| DLV6 | Independent reviewer accepts exact deletion receipt | Reviewed deletion claim for exact artifact set |

A DLV1 result must never be described as DLV3/DLV4/DLV5. If provider backup behavior is unknown, the maximum claim is DLV2 with residual unknown copies.

## 7. Backup and provider-managed retention exception matrix

| Storage behavior | Evidence required | Allowed status |
|---|---|---|
| Object versioning enabled | list all versions/delete markers and verify | DLV3 only after all known versions addressed |
| Cross-region replica | replica IDs and delete propagation receipt | DLV3 after verification |
| CDN/cache | invalidation receipt + bounded cache TTL | DLV3 only after expiry/verification |
| Search index/preview | index deletion receipt | DLV3 after verification |
| Immutable backup | provider retention policy + expiry timestamp | DELETE_PENDING_BACKUP_EXPIRY until due |
| Provider cannot expose backup status | provider limitation receipt | DELETE_UNKNOWN or DLV2 only |
| Per-object encryption key | key ID, wrapping hierarchy and KMS destruction receipt | DLV5 only if every copy covered |
| Shared encryption key | key impact assessment | DLV5 prohibited for targeted deletion |
| Plaintext temporary file | file inventory and verified removal | DLV3 only after all temp copies found |
| Connected-app copy | connector export/deletion receipt | DLV3 only if covered; otherwise unknown |

## 8. Cryptographic erasure acceptance

Before DLV5:
- all data copies were encrypted before writing;
- encryption algorithm/key strength meets approved policy;
- DEK scope is exact and unique enough for the deletion target;
- all wrapped DEKs and KMS replicas are accounted for;
- no recovery/escrow copy remains;
- all backups and replicas use the same destroyed key hierarchy or are separately sanitized;
- KMS/provider destruction event is independently verifiable;
- no plaintext cache/export/temp file remains;
- provider-managed copies are included or residual limitations disclosed.

If any condition is unknown, do not claim cryptographic erasure. NIST SP 800-88 Rev. 2 provides a media sanitization program framework; it does not certify an application's generic delete operation.

## 9. Retention review and expiry automation requirements

Future implementation must:
- evaluate schedule by artifact type and data class;
- calculate due date from approved policy version;
- detect purpose-end, expiry and supersession;
- check legal hold before deletion;
- create deletion work items without silently deleting evidence;
- require owner/privacy authority for destructive deletion where policy demands;
- produce append-only lifecycle/deletion receipts;
- report residual backup/replica windows;
- prevent expired evidence from satisfying current gates;
- prevent deletion of an artifact still required for an active legal hold or unresolved audit;
- prevent indefinite retention when no valid hold exists.

No auto-delete should be enabled until retention policy, backup semantics and legal hold process are approved.

## 10. Retention schedule approval matrix

| Decision | Owner | Privacy/legal | Security | Independent reviewer |
|---|---|---|---|---|
| Data class and purpose | approve | review | review | verify |
| Numeric retention duration | approve | approve applicability | review | verify policy digest |
| Legal hold | request/confirm | authorize | implement controls | verify scope |
| Quarantine purge SLA | approve | approve | implement | verify receipt |
| Backup residual window | acknowledge | review | validate | verify evidence |
| Cryptographic erasure | authorize | review | validate key/copy proof | independently accept |
| Evidence package deletion | approve | review | verify access closure | verify receipt |
| Deletion exception | request | decide | implement | review |

No single operator should approve, execute and independently attest to the same deletion when separation of duties is required.

## 11. Proposed findings

- SCH001 — retention schedule missing or unapproved.
- SCH002 — numeric retention period invented.
- SCH003 — purpose-end event undefined.
- SCH004 — D0/D1 content retained in evidence package.
- SCH005 — legal hold is broad/unauthorized/unreviewed.
- SCH006 — legal hold used to bypass secret/application-data prohibition.
- SCH007 — deletion request ignored or scope ambiguous.
- SCH008 — primary deletion represented as all-copy deletion.
- SCH009 — backup/replica residual period unknown.
- SCH010 — cryptographic erasure claimed without key/copy proof.
- SCH011 — shared key destroyed for targeted object.
- SCH012 — expired evidence used for current gate.
- SCH013 — superseded evidence deleted before active audit need is resolved.
- SCH014 — personal/provider identity metadata retained without purpose.
- SCH015 — audit receipt retained indefinitely without policy.
- SCH016 — deletion receipt omits residual copies.
- SCH017 — provider-managed backup deletion falsely claimed.
- SCH018 — legal hold release does not trigger deletion review.
- SCH019 — retention policy changed without versioned migration.
- SCH020 — deletion evidence lacks independent acceptance.

## 12. Acceptance tests

Future tests only; no tests or fixtures created.

- artifact with no retention policy cannot persist;
- D0/D1 artifact cannot enter accepted evidence package;
- legal hold on one artifact does not hold unrelated package objects;
- legal hold for prohibited content routes to separate vault reference;
- expiry does not imply deletion;
- supersession does not imply deletion;
- primary delete with unknown backup remains DELETE_PENDING_BACKUP_EXPIRY/DELETE_UNKNOWN;
- all object versions/replicas/cache/index must be enumerated for DLV3;
- KMS shared key prevents DLV5 targeted claim;
- plaintext temp copy blocks crypto erase;
- deletion receipt does not include deleted values or raw secret digest;
- expired reviewer access is removed;
- policy duration change produces new version and re-evaluation;
- legal hold release creates deletion task;
- reviewer accepts only the exact deletion receipt/package digest.

## 13. Open decisions and blockers

1. Applicable legal regimes and records retention requirements.
2. Numeric retention periods per artifact/data class.
3. Legal hold authority and separate vault.
4. Storage provider versioning, backup, replica and cache semantics.
5. Whether object-level encryption keys support targeted cryptographic erasure.
6. Deletion receipt evidence sources and independent verifier.
7. Who may approve/execute deletion and retention exceptions.
8. No retention schedule or deletion action is approved by this batch.

## 14. Current state and change boundary

- Documentation-only retention schedule decision matrix and deletion proof levels.
- No numeric retention period approved.
- No legal hold created.
- No export, storage object, backup, replica, cache, KMS key or deletion operation accessed/changed.
- No schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Research references

- NIST SP 800-88 Rev. 2 — Guidelines for Media Sanitization (final, 2025): https://csrc.nist.gov/pubs/sp/800/88/r2/final
- NIST SP 800-53 Rev. 5 AU-11 — Audit Record Retention: https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf
- NIST SP 800-53 Rev. 5 SI-12 — Information Management and Retention: https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf
- ICO storage limitation guidance (applicability depends on jurisdiction/controller): https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-protection-principles/a-guide-to-the-data-protection-principles/storage-limitation/
- D-01 Batch 571 lifecycle rules: architecture/576-d01-g1a-export-retention-quarantine-deletion-data-minimization-privacy-lifecycle-batch571.md

## 16. Next batch

**Batch 573 — D-01 G1-A Privacy Threat Model, Re-identification Risk and Metadata Exposure Review.**

- Threat-model re-identification and sensitive inference from repository, service, environment-key, database-object and identity metadata.
- Define field-level privacy risk, aggregation/small-count disclosure and reviewer access controls.
- Specify safe pseudonymization/tokenization boundaries without breaking immutable resource identity.
- Define privacy failure severity and claim/gate effects.
- Documentation-only; no real personal data, provider access or implementation changes.
