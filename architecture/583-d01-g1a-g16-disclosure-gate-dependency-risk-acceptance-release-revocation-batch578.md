# D-01 G1-A G16 Disclosure Gate Dependency Graph, Risk Acceptance State Machine and Release Revocation Semantics — Batch 578

**Document ID:** MINDLOOM-ARCH-583  
**Research batch:** 578  
**Status:** IN_RESEARCH / DRAFT — disclosure gate and release lifecycle; no release or risk acceptance created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–582  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch formalizes the proposed G16 Disclosure/External Sharing Gate and its relationship to G0–G15.

Key decisions:
- G16 is a release gate, not a provider acquisition gate and not a mutation/action gate.
- G16 requires a valid canonical package, exact audience projection, independent evidence review, independent privacy/security review, owner release approval and recipient/channel controls.
- G16 does not require G12 action approval, G13 action preflight or G14 action execution. Those gates concern provider mutation and remain separate.
- G16 inherits only the claim-specific prerequisites relevant to the fields in the projection; unrelated gates do not become global prerequisites.
- Critical/hard-stop risks cannot be waived through ordinary risk acceptance.
- Release approval expires or is revoked when projection digest, recipient, audience, purpose, channel, risk, source claim status or access conditions materially change.
- Platform link revocation and recipient-side copy deletion remain separate outcomes.

No external release, report, recipient or risk acceptance was created.

## 2. G16 scope and non-scope

G16 governs:
- internal/general/partner/public projection release;
- disclosure review and re-identification risk;
- owner release approval;
- recipient identity/trust;
- channel/access/expiry;
- onward sharing/retention;
- withdrawal and post-release incident response.

G16 does not govern:
- provider read permission (G4);
- verifier isolation (G5);
- database evidence collection (G6);
- provider action fencing/execution (G7/G14);
- remote recovery (G8);
- canonical package integrity alone (G9);
- formal verification (G10);
- independent evidence review alone (G11);
- owner action approval (G12);
- action preflight (G13);
- post-work acceptance (G15).

Those gates may provide prerequisites for a particular projection, but they are not interchangeable with G16.

## 3. Non-circular G16 dependency graph

### 3.1 Base dependencies
- G0: target resources and owner confirmation are resolved for the evidence package.
- G1: owner principal identity and provider authority are authenticated.
- G2: evidence acquisition scope was approved; this establishes lawful/authorized provenance for the source package, not disclosure permission.
- G5: verifier and redaction controls pass for the package.
- G9: package integrity, provenance and signatures pass.
- G11: independent evidence reviewer accepts the exact canonical package digest.
- EVIDENCE_SCOPE_APPROVAL remains limited to collection; it is not release authorization.

### 3.2 Conditional claim dependencies
G16 requires only the applicable claim gates for the fields being released:
- G3 if branch policy claims are included;
- G4 if provider permission claims are included;
- G6 if database/catalog/security claims are included;
- G8 if recovery claims are included;
- G10 if formal verification claims are included;
- G15 if post-work acceptance claims are included.

A projection that excludes a claim family does not need that family's gate solely for disclosure. It must not imply the omitted claim is verified.

### 3.3 Release-specific dependencies
- DISCLOSURE_REVIEW approved for exact projection digest and audience;
- OWNER_CONFIRMATION for the underlying resource;
- EXTERNAL_RELEASE_APPROVAL for exact recipient/audience/purpose/channel/expiry;
- recipient trust evidence appropriate to R4/R5/R6;
- retention/deletion/withdrawal plan;
- no hard-stop findings;
- residual-risk acceptance only for explicitly waivable risks.

### 3.4 Explicit non-dependencies
- G12 action approval is not required for a read-only evidence report release.
- G13/G14 are not release gates.
- G16 does not authorize any provider mutation or additional data collection.
- A G16 release approval cannot be used as OWNER_APPROVAL for an action.

## 4. G16 evaluation algorithm

1. Resolve source package_id and digest.
2. Confirm package is COMPLETE for the exact claims included; no mandatory claim is stale/conflicted/refuted.
3. Resolve projection_id/digest and audience tier.
4. Verify owner identity/authority and resource binding.
5. Verify source acquisition scope and provenance.
6. Verify canonical package integrity and independent evidence review.
7. Verify field allowlist, aliasing, suppression and sanitization.
8. Evaluate privacy risk dimensions and re-identification/linkability.
9. Verify recipient trust and purpose.
10. Verify channel authentication, expiry, revocation and access logging.
11. Verify retention, deletion and onward-sharing terms.
12. Check hard denial conditions.
13. Verify risk acceptance, if any, is valid and bounded.
14. Verify owner release approval binds exact projection/recipient/channel/expiry.
15. Emit G16 decision and release-ready receipt.
16. Recheck approval and source/projection status immediately before actual share.
17. Emit SHARE_RECEIPT after the channel reports the release event.

If any mandatory item is UNKNOWN, stale, mismatched or missing, G16 remains OPEN/BLOCKED.

## 5. Separate G16 gate decision and release lifecycle

### 5.1 G16 gate decision states
- NOT_APPLICABLE — no disclosure/release requested.
- OPEN — prerequisites not complete.
- IN_REVIEW — privacy/security review underway.
- APPROVED — exact projection/recipient/audience/channel/expiry is authorized for release.
- BLOCKED — hard denial or critical/unknown risk.
- REVOKED — prior approval withdrawn.
- EXPIRED — approval window elapsed.

G16 APPROVED means only that the exact projection may be shared under the approval. It does not mean the share event occurred.

### 5.2 Release lifecycle states
- DRAFT_PROJECTION;
- DISCLOSURE_REVIEW_PENDING;
- DISCLOSURE_REVIEW_APPROVED;
- OWNER_RELEASE_APPROVAL_PENDING;
- APPROVED_PENDING_SHARE;
- SHARE_REQUESTED;
- SHARE_OUTCOME_UNKNOWN;
- RELEASED;
- ACCESS_EXPIRED;
- ACCESS_REVOKED;
- WITHDRAWAL_REQUESTED;
- WITHDRAWAL_IN_PROGRESS;
- PLATFORM_ACCESS_REVOKED;
- RECIPIENT_COPY_DELETION_REQUESTED;
- RECIPIENT_COPY_DELETION_ATTESTED;
- RECIPIENT_COPY_DELETION_UNKNOWN;
- INCIDENT;
- CLOSED.

Transition rules:
- DRAFT_PROJECTION → DISCLOSURE_REVIEW_PENDING only after projection digest is frozen.
- DISCLOSURE_REVIEW_APPROVED → OWNER_RELEASE_APPROVAL_PENDING only for exact projection/recipient/audience.
- APPROVED_PENDING_SHARE only after G16 is APPROVED and all release-specific prerequisites remain fresh.
- APPROVED_PENDING_SHARE → SHARE_REQUESTED only at actual release.
- SHARE_REQUESTED → RELEASED only after channel receipt; otherwise SHARE_OUTCOME_UNKNOWN.
- SHARE_OUTCOME_UNKNOWN must be reconciled through channel state; do not blindly re-share.
- any projection/recipient/audience/purpose/channel change invalidates approval and requires new review with a new digest.
- expiry/revocation blocks new access and triggers withdrawal as required.
- INCIDENT can occur from any post-approval state and forces access revocation/triage.
- RECIPIENT_COPY_DELETION_ATTESTED records only recipient attestation for the stated copy scope; it is not proof that all copies/backups are gone.

### 5.3 Conditional action-claim dependencies
G12/G13/G14 are not prerequisites for a read-only report merely because they exist in the global gate graph. However, if the projection makes claims about an action approval, preflight, execution or post-work outcome, the corresponding G12/G13/G14/G15 claim evaluations must be included and supported for those exact propositions. G16 does not execute or authorize those actions.

## 6. Risk acceptance state machine

Risk acceptance states:
- PROPOSED;
- UNDER_REVIEW;
- APPROVED;
- APPROVED_WITH_CONDITIONS;
- REJECTED;
- EXPIRED;
- REVOKED;
- SUPERSEDED.

Required risk acceptance fields:
- risk_acceptance_id;
- finding IDs;
- projection/package digest;
- recipient/audience;
- risk dimensions and severity;
- business purpose and necessity;
- compensating controls;
- accountable risk owner;
- privacy/security review;
- expiry/review date;
- prohibited use;
- signature and approval authority.

Rules:
- LOW/MODERATE residual risks may be considered for acceptance only by the designated authority.
- HIGH risk requires explicit senior privacy/security and owner approval, and may still be non-waivable under policy.
- CRITICAL and UNKNOWN risk cannot be accepted for external release under this protocol.
- D0/D1 prohibited content, missing owner identity, missing recipient authority, unresolved projection digest mismatch, invalid signature and illegal/contract-prohibited release are hard stops.
- risk acceptance is exact to projection, recipient, purpose and expiry; it does not transfer to another audience or projection.
- acceptance expires automatically and must be re-evaluated if the risk or context changes.

## 7. Release lifecycle state machine

Release states:
- DRAFT_PROJECTION;
- DISCLOSURE_REVIEW_PENDING;
- DISCLOSURE_REVIEW_APPROVED;
- OWNER_RELEASE_APPROVAL_PENDING;
- RELEASE_APPROVED;
- RELEASE_READY;
- RELEASE_REQUESTED;
- RELEASE_OUTCOME_UNKNOWN;
- RELEASED;
- ACCESS_EXPIRED;
- ACCESS_REVOKED;
- WITHDRAWAL_REQUESTED;
- WITHDRAWAL_IN_PROGRESS;
- WITHDRAWN_ACCESS;
- RECIPIENT_DELETION_PENDING;
- RECIPIENT_DELETION_ATTESTED;
- INCIDENT;
- CLOSED.

Transition rules:
- DRAFT_PROJECTION → DISCLOSURE_REVIEW_PENDING only after projection digest is frozen.
- DISCLOSURE_REVIEW_APPROVED → OWNER_RELEASE_APPROVAL_PENDING only for exact projection/recipient/audience.
- RELEASE_APPROVED → RELEASE_READY only if all prerequisites remain fresh.
- RELEASE_READY → RELEASE_REQUESTED only at actual release.
- RELEASE_REQUESTED → RELEASED only after channel receipt; otherwise RELEASE_OUTCOME_UNKNOWN.
- RELEASE_OUTCOME_UNKNOWN must be reconciled through channel state; do not blindly re-share.
- any projection/recipient/audience/purpose/channel change returns to review with a new digest.
- expiry/revocation blocks new access and triggers withdrawal as required.
- incident can occur from any post-approval state and forces access revocation/triage.

## 8. Revocation semantics

Revocation triggers:
- owner withdraws approval;
- privacy/security reviewer discovers new risk;
- recipient identity/role changes;
- recipient violates terms or attempts onward sharing;
- projection/package is corrected or found conflicted;
- approval expires;
- link/channel compromise;
- secret/application data is found in projection;
- legal/contractual restriction changes.

Revocation sequence:
1. mark approval REVOKED in append-only state projection;
2. revoke platform access and link/token;
3. confirm access denial for authorized test identity;
4. notify recipient/owner as required;
5. request recipient-side copy deletion if appropriate;
6. record recipient response/attestation;
7. assess backups, downloads, forwarded copies and screenshots;
8. retain only safe incident/withdrawal metadata;
9. create a new projection/review if continued release is needed.

A platform access revocation proves only the platform-controlled link/access path is revoked. It does not prove recipient downloads, screenshots, caches or backups are deleted.

## 9. Post-release claim/status changes

If a source claim becomes STALE/CONFLICT/REFUTED after release:
- determine whether the released projection contains that claim;
- if yes, mark release projection SUPERSEDED/INCIDENT as appropriate;
- revoke active access where material;
- issue corrected projection only after new review/approval;
- notify recipients if the prior statement may mislead;
- retain old release receipt as historical evidence;
- never overwrite the old projection.

If a new source observation does not materially alter the released historical claim, preserve it as an observation update and document why no withdrawal is required.

## 10. Gate propagation matrix

| Event | G16 effect | Other gate effects |
|---|---|---|
| Projection digest changed | BLOCKED/re-review | G9 package unchanged; new projection |
| Recipient changed | OPEN/re-approve | G1 identity may need recheck |
| Audience tier increased | BLOCKED until new review | G16 only |
| G9 package integrity fails | BLOCKED | G9 REJECTED |
| G11 reviewer rejects package | BLOCKED | G11 OPEN/BLOCKED |
| G2 scope invalid | BLOCKED | G2 invalidates provenance |
| G4 permission claim becomes stale | affected projection re-evaluated | G4/G13 as applicable |
| G6 database claim conflict | projection containing DB claim BLOCKED | G6 BLOCKED |
| G12 action approval revoked | no direct G16 effect unless projection describes that approval | G12 revoked |
| G16 owner release approval revoked | REVOKED/WITHDRAWAL_PENDING | G12 unaffected |
| Re-identification incident | INCIDENT/REVOKED | privacy review and possible package reclassification |
| Recipient copy deletion unknown | PLATFORM_ACCESS_REVOKED, RECIPIENT_COPY_DELETION_UNKNOWN | retention/deletion claim PARTIAL |

## 11. Proposed findings

- G16-001 — release gate closed without mandatory prerequisite.
- G16-002 — G2 scope approval treated as external release approval.
- G16-003 — G12 action approval treated as disclosure approval.
- G16-004 — projection/recipient/audience/purpose mismatch.
- G16-005 — risk acceptance used to waive hard stop.
- G16-006 — critical/unknown risk accepted.
- G16-007 — expired/revoked risk acceptance reused.
- G16-008 — release outcome unknown but link re-shared.
- G16-009 — projection changed after approval.
- G16-010 — recipient/audience changed without new review.
- G16-011 — platform access revocation represented as all-copy deletion.
- G16-012 — claim conflict after release not propagated.
- G16-013 — release approval not rechecked before share.
- G16-014 — G16 used to authorize provider mutation.
- G16-015 — recipient trust evidence stale.
- G16-016 — withdrawal event missing or not signed.

## 12. Acceptance tests

Future tests only; no tests or fixtures created.

- G16 can close for a valid R4/R5/R6 projection with exact approval and recipient;
- G16 remains open when any conditional claim gate required by included fields is open;
- G16 does not require G12/G13/G14 for read-only release;
- G12 cannot substitute for G16;
- G2 cannot substitute for G16;
- changed projection/recipient/audience invalidates approval;
- HIGH/CRITICAL/UNKNOWN risk cannot bypass hard-stop rules;
- release outcome unknown does not trigger duplicate share;
- expired/revoked approval blocks access;
- link revocation results in PLATFORM_ACCESS_REVOKED, not automatic RECIPIENT_COPY_DELETION_ATTESTED;
- recipient copy deletion needs separate evidence;
- source claim becomes conflicted after release and triggers projection re-evaluation;
- G16 cannot authorize provider mutation;
- no gate cycle exists between G0/G1/G2/G9/G11/G12/G16.

## 13. Open decisions and blockers

1. Confirm G16 as a new gate or separate release workflow.
2. Final gate dependency policy for R4/R5/R6.
3. Risk severity thresholds and non-waivable risk list.
4. Authorities allowed to accept LOW/MODERATE/HIGH residual risk.
5. Exact release channel and revocation capabilities.
6. Recipient-copy deletion evidence standard.
7. Notification obligations after release incident.
8. No G16 engine, report, release or approval is authorized by this document.

## 14. Current state and change boundary

- Documentation-only G16 dependency graph, risk acceptance and release revocation semantics.
- No release, report, recipient, link, approval or risk acceptance created.
- No provider account, credential, personal data, secret, environment value, database row or log accessed.
- No gate engine, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Research references

- D-01 Batch 575 disclosure governance: architecture/580-d01-g1a-privacy-review-governance-disclosure-approval-external-sharing-protocol-batch575.md
- D-01 Batch 577 risk/recipient trust: architecture/582-d01-g1a-external-disclosure-risk-scoring-recipient-trust-release-tier-calibration-batch577.md
- NIST SP 800-188 — de-identification governance and re-identification: https://csrc.nist.gov/pubs/sp/800/188/final
- NIST Privacy Framework 1.1: https://www.nist.gov/privacy-framework/privacy-framework/appendix-d

## 16. Next batch

**Batch 579 — D-01 G1-A G16 Gate Coverage Audit, Cross-Gate Dependency Cycle Detection and Release Lifecycle Consistency Review.**

- Independently audit G16 against G0–G15, all claim dependencies and ControlArtifact types.
- Detect circular prerequisites, missing release claims/artifacts and contradictory status transitions.
- Define a finite G16 gate coverage matrix and cross-gate conformance catalogue.
- Documentation-only; no gate engine, schema, release or implementation changes.
