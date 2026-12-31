# D-01 G1-A DISC Claim Registry and Disclosure ControlArtifact Field-Level Contract — Batch 580

**Document ID:** MINDLOOM-ARCH-585  
**Research batch:** 580  
**Status:** IN_RESEARCH / DRAFT — disclosure claim/artifact schema contract; no schema or registry implementation  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–584  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16 and DISC-001–005 NOT APPROVED

---

## 1. Executive result

This batch defines field-level contracts for the proposed disclosure claim family and ControlArtifact types.

The five proposed claims are:
- DISC-001 — independent privacy/disclosure review accepted for exact projection;
- DISC-002 — owner release approval valid for exact projection/recipient/audience/channel/expiry;
- DISC-003 — exact approved projection shared through the approved channel;
- DISC-004 — platform access revocation and recipient-copy status bounded for the stated scope;
- DISC-005 — residual risk accepted by authorized risk owner for exact projection/recipient/expiry.

The five claim IDs are proposals. The existing 54-claim registry remains unchanged until owner approves the new family. If all five are adopted, the total becomes 59.

The contract separates:
- factual evidence classes E0–E6;
- control/authority artifacts that authorize an event;
- independent reviewer acceptance;
- platform share/revocation events;
- recipient-side deletion attestations.

E6 independent acceptance never substitutes for owner release authorization. Owner approval never substitutes for independent privacy review.

No schema, registry or gate engine was created.

## 2. Common artifact envelope

All disclosure ControlArtifacts use the Batch 554 common envelope:
- artifact_id, artifact_type, schema_id/version;
- issuer identity/authority;
- authority_domain and exact subject;
- issued_at/expires_at where applicable;
- nonce/replay fields for interactive approval;
- content_digest and signature_refs;
- provenance_refs;
- append-only lifecycle event references.

Additional common fields:
- canonical_package_id/digest;
- projection_id/digest;
- disclosure_policy_id/version;
- audience_tier;
- purpose_id;
- recipient_set_digest where applicable;
- retention_policy_ref;
- status_projection.

Disclosure artifacts must not be embedded in the package or projection whose digest they approve. They are separate append-only records referencing immutable digests.

## 3. DISC-001 — Privacy/Disclosure Review claim

### 3.1 Proposition
An authorized independent privacy/security reviewer assessed the exact projection for the stated audience, recipient class and purpose, and issued the recorded decision.

### 3.2 Required artifact fields
- disclosure_review_id;
- reviewer_identity_attestation_ref;
- reviewer_authority_ref;
- independence_statement and conflict-check result;
- canonical_package_id/digest;
- projection_id/digest;
- audience_tier and recipient class;
- purpose_id;
- field_allowlist_digest;
- transformation_policy_id/version;
- privacy classification by field family;
- re-identification/linkability assessment;
- small-count/timestamp assessment;
- prohibited-content scan receipt;
- residual risks and conditions;
- decision: APPROVE, APPROVE_WITH_LIMITATIONS, REJECT or NOT_EVALUATED;
- reviewed_at, expires_at;
- reviewer signature.

### 3.3 Evidence class and freshness
- The review decision is a control/reviewer artifact; it is not itself E2 provider truth.
- E6 may support the proposition that an independent reviewer accepted the exact package/projection digest.
- Underlying provider facts retain their own E0–E5 class.
- Any projection byte change invalidates this review.
- Any audience/recipient/purpose change requires a new review.
- Review expires at its declared time or when policy/recipient/risk context materially changes.

### 3.4 Contradiction rules
- Reviewer rejects while owner requests approval → BLOCKED.
- Review references another projection digest → REJECTED.
- Required field/recipient not reviewed → PARTIAL/NOT_EVALUATED.
- New privacy finding after approval → review revoked/reopened.
- Reviewer is exporter/owner where separation is required → REJECTED.

## 4. DISC-002 — Owner External Release Approval claim

### 4.1 Proposition
The verified resource owner/authorized release approver explicitly authorized the exact projection to the exact recipient/audience for the stated purpose, channel and time window.

### 4.2 Required artifact fields
- release_approval_id;
- owner_identity_attestation_ref;
- owner_confirmation_refs;
- owner_authority_evidence_refs;
- canonical_package_id/digest;
- projection_id/digest;
- disclosure_review_id/digest;
- audience_tier;
- exact recipient identities or approved recipient-set digest;
- purpose_id and permitted use;
- field_allowlist_digest;
- channel_id/type;
- access-control policy;
- start_not_before/expires_at;
- retention/deletion terms;
- onward-sharing terms;
- withdrawal conditions;
- residual risk acceptance refs if required;
- nonce_id and replay result;
- owner approval event ID and signature.

### 4.3 Evidence class and freshness
- This is a control/authority artifact, not an E6 reviewer artifact.
- Owner identity and provider authority are verified separately under G1/G0.
- Approval is valid only for the exact projection, recipient set, audience, purpose, channel and expiry.
- Any change to those values invalidates approval.
- Approval must be rechecked immediately before the share event.
- No wildcard recipient unless R6 public release is separately approved.

### 4.4 Contradiction rules
- Owner approval exists but owner authority is missing/revoked → REJECTED.
- Recipient differs from approved set → REJECTED.
- Disclosure review rejected/expired → BLOCKED.
- Approval signature valid but issuer lacks authority → REJECTED.
- G2 evidence scope or G12 action approval presented as external release approval → REJECTED.

## 5. DISC-003 — Share Event claim

### 5.1 Proposition
The exact approved projection was made available through the approved channel to the approved recipient set.

This claim proves the platform/channel event, not that a recipient opened, read, downloaded or understood the content.

### 5.2 Required artifact fields
- share_receipt_id;
- release_approval_id/digest;
- projection_id/digest;
- channel_id/type;
- channel_event_id;
- recipient_set_digest and recipient identities where visible;
- access-control mode;
- created_at/shared_at;
- expires_at;
- access event status;
- delivery status;
- download status;
- channel confirmation/provenance refs;
- share outcome: CONFIRMED, REJECTED or UNKNOWN;
- limitations;
- receipt signature.

### 5.3 Separate delivery/access semantics
- SHARED means the channel accepted/published the approved projection.
- DELIVERED means the channel reports delivery to a recipient.
- ACCESSED means an authenticated recipient access event is recorded.
- DOWNLOADED means a download event is recorded.
- These are distinct facts; do not infer one from another.
- If the channel exposes no recipient access log, status is NOT_VISIBLE, not "not accessed".

### 5.4 Evidence class and freshness
- Channel confirmation may be E2 AUTHENTICATED_READ or E5 BEHAVIORAL_RESULT depending on the actual channel event source and verification.
- Share event is immutable and time-bound; it does not expire as a historical event.
- Current access validity is evaluated separately from historical share event.

### 5.5 Contradiction rules
- Channel reports share accepted but recipient set mismatch → CONFLICT.
- Channel event missing or timeout → SHARE_OUTCOME_UNKNOWN.
- No access log → access status NOT_VISIBLE.
- Projection digest differs from approval → REJECTED/INCIDENT.
- Do not retry an unknown share blindly; reconcile channel state first.

## 6. DISC-004 — Withdrawal and recipient-copy status claim

### 6.1 Proposition
Platform access was revoked and the recipient-side copy status is accurately represented for the stated recipient/scope.

The claim must not imply universal deletion unless every known copy, download, screenshot, cache, backup and onward share is covered.

### 6.2 Required artifact fields
- withdrawal_receipt_id;
- release_approval_id/digest;
- share_receipt_id/digest;
- projection_id/digest;
- revocation_event_id;
- revoked_at;
- platform_access_state: ACTIVE, EXPIRED, REVOKED, UNKNOWN;
- platform_rejection_test_ref;
- recipient_copy_status: UNKNOWN, REQUESTED, ATTESTED, INDEPENDENTLY_VERIFIED, REFUSED or NOT_APPLICABLE;
- recipient_deletion_attestation_refs;
- known downloads/copies/forwarding status;
- backup/cache limitations;
- deletion_receipt_refs;
- reviewer decision;
- signature.

### 6.3 Evidence class and freshness
- Platform access revocation may be E2 if provider/channel state is authenticated and exact.
- Recipient attestation is a separate control statement and is not E6 by itself.
- Independent verification can support a scoped E6 acceptance of the stated deletion evidence, not universal erasure.
- Current access state is checked at the time of review; historical revocation event remains immutable.

### 6.4 Contradiction rules
- Platform revoked but recipient copy status unknown → platform access claim SUPPORTED; recipient deletion claim NOT_EVALUATED.
- Recipient says deleted but platform link remains active → CONFLICT.
- Recipient refuses deletion → REFUTED for deletion claim, platform access may still be revoked.
- Link revocation only → never claim all-copy deletion.
- Any known onward share without status → recipient-copy status UNKNOWN.

## 7. DISC-005 — Residual Risk Acceptance claim

### 7.1 Proposition
An authorized risk owner accepted explicitly listed, waivable residual disclosure risks for the exact projection/recipient/audience/purpose and validity window.

### 7.2 Required fields
- risk_acceptance_id;
- finding_ids and severity;
- canonical_package_id/digest;
- projection_id/digest;
- recipient_set_digest;
- audience_tier and purpose_id;
- risk dimensions and rationale;
- necessity/business justification;
- compensating controls;
- accountable risk owner identity/authority;
- privacy/security reviewer refs;
- approval authority;
- conditions/prohibited uses;
- start_not_before/expires_at/review_due;
- nonce/replay status;
- signature.

### 7.3 Non-waivable conditions
Risk acceptance cannot waive:
- D0 secret values/credentials/private keys;
- D1 application/student/lesson/assessment/auth rows;
- missing owner/recipient identity or authority;
- invalid signatures/digest mismatch;
- legal/contractual prohibition;
- CRITICAL/UNKNOWN risk under the current proposed policy;
- missing mandatory privacy review.

HIGH risk requires explicitly designated senior privacy/security and owner approval and may be non-waivable. LOW/MODERATE risk acceptance must be bounded and time-limited.

### 7.4 Contradiction rules
- risk severity worsens after acceptance → REVOKED/REVIEW_REQUIRED.
- projection or recipient changes → invalid.
- acceptance expiry passes → EXPIRED.
- risk owner lacks authority → REJECTED.
- finding marked hard-stop cannot be closed by acceptance.

## 8. Artifact status and lifecycle event model

Artifacts are immutable. Status is derived from append-only events.

Common lifecycle events:
- ISSUED;
- REVIEWED;
- APPROVED;
- REJECTED;
- RELEASE_REQUESTED;
- RELEASE_OUTCOME_UNKNOWN;
- RELEASED;
- ACCESSED;
- DOWNLOADED;
- EXPIRED;
- REVOKED;
- WITHDRAWAL_REQUESTED;
- PLATFORM_ACCESS_REVOKED;
- RECIPIENT_COPY_DELETION_REQUESTED;
- RECIPIENT_COPY_DELETION_ATTESTED;
- INCIDENT;
- SUPERSEDED.

Do not store one mutable status field as the sole source of truth. Keep the signed artifact and event receipts; compute status_projection.

## 9. Claim registry mapping

| Claim | Evidence/artifact requirements | Minimum class/authority | Freshness | Gate |
|---|---|---|---|---|
| DISC-001 | DISCLOSURE_REVIEW + package/projection digest + reviewer authority | E6 reviewer acceptance of exact digest; underlying claims keep own classes | Until expiry/change | G16 |
| DISC-002 | EXTERNAL_RELEASE_APPROVAL + owner identity/authority + exact recipient/channel | Control authority artifact + G1/G0 proof | Recheck immediately before share | G16 |
| DISC-003 | SHARE_RECEIPT + channel event + approved projection digest | E2/E5 depending channel proof | Historical event immutable | release lifecycle |
| DISC-004 | WITHDRAWAL_RECEIPT + platform revoke proof + recipient status | E2 for platform state; recipient attestation separately | Current state rechecked | release lifecycle |
| DISC-005 | RISK_ACCEPTANCE + authorized risk owner + finding IDs | Control authority artifact | Until expiry or risk/context change | G16 |

DISC-003 does not entail recipient access. DISC-004 does not entail universal copy deletion. DISC-005 does not waive hard stops.

## 10. Gate and dependency mapping

- DISC-001/002/005 are G16 prerequisites.
- DISC-003 is created only after G16 approval and channel event.
- DISC-004 is created only after release/revocation/withdrawal event.
- G9 package integrity and G11 independent evidence review precede disclosure review.
- G2 evidence scope is source acquisition authorization, not release authorization.
- G4 applies if provider credential collection is used; owner-export provenance/authority is checked under its own method.
- G12/G13/G14/G15 are conditional if the projection asserts action approval/preflight/execution/post-work claims.
- G16 cannot authorize provider mutation.
- Release/withdrawal artifacts are separate append-only ControlArtifacts/EvidenceRecords and do not alter the canonical package digest.

## 11. Proposed findings

- DCL001 — DISC artifact missing from common registry.
- DCL002 — disclosure review not bound to projection digest.
- DCL003 — owner release approval lacks verified authority.
- DCL004 — recipient/audience/channel/purpose mismatch.
- DCL005 — G2/G12 artifact misused as external release approval.
- DCL006 — share event confused with delivery/access/download.
- DCL007 — recipient access inferred without event evidence.
- DCL008 — platform revocation confused with recipient-copy deletion.
- DCL009 — recipient attestation treated as universal erasure.
- DCL010 — risk acceptance lacks authority/expiry/finding binding.
- DCL011 — risk acceptance used to waive hard stop.
- DCL012 — status overwritten instead of append-only event.
- DCL013 — disclosure artifact included in package it approves.
- DCL014 — artifact freshness not rechecked at share time.
- DCL015 — share outcome unknown but blindly retried.
- DCL016 — claim evidence class promoted beyond underlying source.

## 12. Acceptance tests

Future tests only; no schema/tests created.

- DISC-001 reviewer acceptance cannot satisfy DISC-002 owner approval;
- DISC-002 does not imply DISC-003 share event;
- DISC-003 shared status does not imply delivered/accessed/downloaded;
- DISC-004 platform revoked with recipient-copy UNKNOWN remains limited;
- DISC-005 cannot waive D0/D1/CRITICAL/UNKNOWN hard stops;
- every artifact digest binds exact package/projection/recipient scope;
- artifacts remain outside the package/projection digest they approve;
- expired/revoked artifacts fail G16;
- any recipient/projection/audience/channel change invalidates approval;
- unknown share outcome requires reconciliation;
- recipient deletion attestation is not universal proof;
- status projection is derived from immutable events;
- claims remain at correct E0–E6 or control-authority evidence class.

## 13. Open decisions and blockers

1. Adopt DISC-001–005 and increase finite claim count 54→59.
2. Add DISCLOSURE_REVIEW, EXTERNAL_RELEASE_APPROVAL, RISK_ACCEPTANCE, SHARE_RECEIPT and WITHDRAWAL_RECEIPT to ControlArtifact/EvidenceRecord union.
3. Define exact schema IDs/versions and canonical digest domains.
4. Define freshness/expiry and recipient access-log requirements.
5. Define reviewer/owner authority mapping and role separation.
6. Define recipient deletion evidence and public release limitations.
7. Reconcile DCL001–DCL016 with global finding registry.
8. G16 remains proposed and not design-frozen.

## 14. Current state and change boundary

- Documentation-only disclosure claim and artifact field contract.
- No claim registry, schema, ControlArtifact implementation, gate engine or release workflow created.
- No report, recipient, share link, release approval, risk acceptance or withdrawal event created.
- No real personal/provider data, credentials, secrets, environment values, database rows or logs accessed.
- No code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL; G16/DISC-001–005 remain proposals.

## 15. Research references

- D-01 Batch 554 common ControlArtifact field contract: architecture/559-d01-g1a-common-evidencerecord-controlartifact-field-contract-requiredness-conditional-invariants-batch554.md
- D-01 Batch 533 E0–E6 evidence classes and finite claim registry: architecture/538-d01-g1a-evidence-claim-registry-entailment-contradiction-rules-batch533.md
- D-01 Batch 579 G16 coverage audit: architecture/584-d01-g1a-g16-gate-coverage-crossgate-cycle-release-lifecycle-consistency-audit-batch579.md
- NIST SP 800-188: https://csrc.nist.gov/pubs/sp/800/188/final

## 16. Next batch

**Batch 581 — D-01 G1-A DISC Claim Entailment, Freshness, Contradiction and Evidence-Class Conformance Matrix.**

- Define exact claim entailment and contradiction rules for DISC-001–005.
- Specify evidence-class requirements, freshness and source scope for each claim.
- Define how partial visibility and unknown recipient copies affect claim status.
- Reconcile DISC claims with existing E0–E6 and status model.
- Documentation-only; no claim registry/schema implementation or release.
