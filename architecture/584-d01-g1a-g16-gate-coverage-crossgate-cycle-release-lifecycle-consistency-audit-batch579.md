# D-01 G1-A G16 Gate Coverage Audit, Cross-Gate Dependency Cycle Detection and Release Lifecycle Consistency Review — Batch 579

**Document ID:** MINDLOOM-ARCH-584  
**Research batch:** 579  
**Status:** IN_RESEARCH / DRAFT — cross-gate consistency audit; no gate engine/registry implementation  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–583  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This audit reconciles the proposed G16 disclosure gate with G0–G15, the 54 existing claims, ControlArtifact contracts and the privacy/release lifecycle.

**Result: G16 is conceptually separable and can be made non-circular, but the current claim/artifact registry is incomplete.** The audit found:
- no finite claim IDs for disclosure review, release approval, share event and withdrawal status;
- risk acceptance is referenced but lacks a dedicated ControlArtifact contract and claim/gate binding;
- the original G16 state list conflated gate authorization with the actual share event and recipient deletion;
- pre-release review/release artifacts could create a self-referential digest if included in the package they approve;
- G12/G13/G14 are correctly not global prerequisites for a read-only report, but become conditional if the projection makes action-related claims;
- recipient-side deletion cannot be proven from link revocation and must remain a separate limited claim.

Document 583 has been corrected to separate G16 gate-decision states from release lifecycle states and to add conditional G12/G13/G14/G15 dependencies for projections containing action claims.

No claim registry, gate engine, schema, report or external release was changed.

## 2. G16 coverage inventory

### 2.1 Required artifact families

| Artifact | Purpose | Current status |
|---|---|---|
| DISCLOSURE_REVIEW | Independent privacy/security review of exact projection | Defined in Batch 575; not yet in common ControlArtifact registry |
| EXTERNAL_RELEASE_APPROVAL | Owner approval for exact audience/recipient/purpose/channel/expiry | Defined in Batch 575; not yet in common registry |
| RISK_ACCEPTANCE | Time-bound residual risk acceptance for exact projection/recipient | Referenced in Batches 577/578; field contract missing |
| SHARE_RECEIPT | Proof of platform share event and recipient/channel/expiry | Defined conceptually; field-level registry mapping incomplete |
| WITHDRAWAL_RECEIPT | Proof of platform access revocation and recipient-copy deletion status | Defined conceptually; field-level registry mapping incomplete |
| RECIPIENT_DELETION_ATTESTATION | Recipient statement about copies deleted/retained | Needs separate trust level and cannot prove all copies |
| DISCLOSURE_INCIDENT_RECEIPT | Privacy/security incident and notification record | Not yet in common registry |

These artifacts must be appended after the canonical evidence package is frozen and reference its digest. They must not be inserted into the package whose digest they approve.

### 2.2 Candidate claim family

Proposed new finite claim family:

| Candidate claim | Proposition | Minimum evidence | Gate |
|---|---|---|---|
| DISC-001 | Exact projection passed independent privacy/security review | DISCLOSURE_REVIEW + projection digest + reviewer authority | G16 |
| DISC-002 | Exact projection/recipient/audience/channel/expiry was authorized by owner | EXTERNAL_RELEASE_APPROVAL + owner identity/authority + projection digest | G16 |
| DISC-003 | Exact approved projection was shared through the approved channel to the approved recipient set | SHARE_RECEIPT + channel event/access log + projection digest | release lifecycle |
| DISC-004 | Platform access was revoked and recipient-side copy status is known for the stated scope | WITHDRAWAL_RECEIPT + channel revoke proof + recipient deletion attestation where applicable | release lifecycle |
| DISC-005 | Residual risk was accepted by the authorized risk owner for exact projection/recipient/expiry | RISK_ACCEPTANCE + authority + expiry + finding IDs | G16 |

DISC-004 must not claim "all copies deleted" unless the evidence covers recipient downloads, screenshots, caches, backups and onward sharing. In most file-release channels this universal proposition will remain NOT_EVALUATED.

The new claim family is a proposal and changes the finite claim count from 54 to 59 if adopted. Do not silently add these claims to the existing registry.

## 3. G0–G16 dependency matrix

| Gate | G16 dependency | Mandatory or conditional | Reason |
|---|---|---|---|
| G0 target/resource identity | Owner-confirmed resources underlying projection | Mandatory for owner-bound provider evidence | Exact target scope |
| G1 owner identity/authority | Authenticated release approver identity and provider authority where required | Mandatory | Approval authority |
| G2 evidence scope | Source package collected under approved scope | Mandatory for private/provider-derived evidence | Provenance and authorized acquisition |
| G3 branch policy | Only if projection includes branch policy claims | Conditional | Claim truth |
| G4 least-privilege permission | If evidence was collected through provider credentials; owner exports require owner authority/source proof instead | Conditional by source method | Acquisition permission |
| G5 verifier/privacy isolation | Sanitization, no-secret, no-row and verifier isolation receipts | Mandatory | Package safety |
| G6 database security | Only if DB/catalog/security claims included | Conditional | Claim truth and privacy |
| G7 executor/fencing | Not needed for read-only disclosure; only if projection describes executor authority | Conditional claim content | Avoid irrelevant mutation prerequisite |
| G8 remote recovery | Only if recovery claims included | Conditional | Claim truth |
| G9 evidence package | Canonical package integrity/provenance and redaction accepted | Mandatory | Source package trust |
| G10 formal verification | Only if projection contains formal verification claims | Conditional | Claim truth |
| G11 independent evidence review | Exact canonical package digest accepted by independent reviewer | Mandatory | Evidence quality |
| G12 action approval | Only if projection makes a claim about an action approval or action plan | Conditional claim content; not a release authorization | Action claim truth |
| G13 action preflight | Only if projection makes a claim about a preflight result | Conditional claim content | Action claim truth |
| G14 action execution | Only if projection reports an executed action | Conditional claim content | Action claim truth |
| G15 post-work acceptance | Only if projection reports verified after-state/post-work acceptance | Conditional claim content | Action claim truth |
| G16 disclosure release | Exact projection/recipient/audience/channel/expiry approval | Gate itself | External/internal release authorization |

### 3.1 No circular dependencies

Proposed order:
1. G0/G1/G2 establish target, owner authority and source acquisition scope.
2. Applicable claim gates G3–G10 evaluate source facts.
3. G9 freezes canonical package digest.
4. G11 independently reviews that exact package.
5. A report projection is derived and frozen with a separate digest.
6. DISCLOSURE_REVIEW evaluates the projection.
7. EXTERNAL_RELEASE_APPROVAL binds the projection/recipient/channel/expiry.
8. G16 becomes APPROVED.
9. SHARE_RECEIPT is appended only after the channel confirms a release event.
10. Withdrawal/revocation receipts are appended later if needed.

G16 does not feed back into G9 or G11. Release artifacts are not included in the package/projection digest they reference.

### 3.2 Action claim conditionality
For a read-only report, G12/G13/G14 are not global G16 prerequisites. If the projection says "owner approved action X", "preflight passed", "action executed" or "postcondition verified", the corresponding claim must be supported by G12/G13/G14/G15 before G16 can release that statement.

## 4. Digest graph and cycle prevention

The canonical evidence package, projection, disclosure review, release approval and share receipt are separate digest domains.

Required binding graph:
- canonical_package_digest → projection source ref;
- projection_digest → DISCLOSURE_REVIEW;
- projection_digest + recipient/audience/channel/expiry → EXTERNAL_RELEASE_APPROVAL;
- projection_digest + release_approval_digest → SHARE_RECEIPT;
- release_approval_digest + share_receipt_id → WITHDRAWAL_RECEIPT;
- risk_acceptance_digest → exact projection/recipient/expiry and finding IDs.

Rules:
- no artifact includes its own digest in the bytes used to compute that digest;
- no disclosure review is embedded in the package it reviews;
- no release approval is embedded in the projection it authorizes;
- no share receipt is included in the pre-release approval digest;
- all follow-on artifacts are append-only and reference prior immutable digests;
- a changed projection creates a new digest and requires new review/approval;
- package and projection digests are never overwritten.

## 5. Gate state vs release lifecycle consistency

Document 583 has been corrected.

### 5.1 G16 gate decision states
- NOT_APPLICABLE;
- OPEN;
- IN_REVIEW;
- APPROVED;
- BLOCKED;
- REVOKED;
- EXPIRED.

APPROVED means the exact projection may be shared under the approval. It does not prove a share occurred.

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

### 5.3 Semantic rules
- G16 APPROVED is not RELEASED.
- PLATFORM_ACCESS_REVOKED is not RECIPIENT_COPY_DELETION_ATTESTED.
- Recipient attestation is not proof of every copy deleted.
- RECIPIENT_COPY_DELETION_ATTESTED is scoped to the recipient's attestation, not a universal erasure claim.
- RELEASED cannot be silently reverted to "never shared"; withdrawal is a new event.

## 6. Risk acceptance coverage

Risk acceptance is a distinct ControlArtifact candidate.

Required:
- finding IDs and severity;
- projection/package digest;
- recipient/audience/purpose;
- compensating controls;
- accountable risk owner;
- approval authority;
- expiry/review date;
- conditions/prohibited uses;
- signature and provenance.

Hard stops:
- D0/D1 prohibited data;
- unknown/unverified owner or recipient authority;
- unresolved CRITICAL/UNKNOWN risk;
- projection digest mismatch;
- legal/contractual prohibition;
- unrevocable public/partner access where policy requires revocability;
- no valid disclosure review.

Risk acceptance cannot close G16 if a hard stop remains. HIGH risk requires explicitly authorized senior privacy/security approval and may remain non-waivable under policy.

## 7. Consistency findings

### CC013 — G16 has no finite claim IDs
DISCLOSURE_REVIEW, EXTERNAL_RELEASE_APPROVAL, SHARE_RECEIPT, WITHDRAWAL_RECEIPT and RISK_ACCEPTANCE are not yet mapped to a finite claim registry.

**Action:** adopt candidate DISC-001–DISC-005 or equivalent and map each to evidence classes, freshness, owner/reviewer authority and G16/release lifecycle.

### CC014 — G16/release state conflation
Original Batch 578 state list mixed gate authorization with release event and recipient deletion.

**Correction:** Document 583 now separates G16 decision states from release lifecycle states. G16 APPROVED does not imply RELEASED.

### CC015 — Self-referential digest risk
If DISCLOSURE_REVIEW/EXTERNAL_RELEASE_APPROVAL/SHARE_RECEIPT are included in the package/projection they approve, the digest becomes self-referential or changes after approval.

**Action:** follow-on artifacts remain separate append-only ControlArtifacts referencing immutable package/projection digests.

### CC016 — Conditional action-gate dependency incomplete
Batch 578 correctly excluded G12/G13/G14 for ordinary read-only reports but did not fully formalize action-claim inclusion.

**Correction:** G12/G13/G14/G15 are conditional when the projection asserts action approval, preflight, execution or post-work claims. They are not global G16 prerequisites.

### CC017 — Recipient-copy deletion overclaim
Platform link revocation cannot prove recipient-side copies, screenshots, caches or backups were deleted.

**Action:** use separate platform access and recipient deletion statuses; universal copy deletion remains NOT_EVALUATED absent complete evidence.

### CC018 — G16 gate closure vs release event
An approval may exist before any share event. Gate closure and release event require distinct receipts.

**Action:** G16 APPROVED; release lifecycle remains APPROVED_PENDING_SHARE until SHARE_RECEIPT.

### CC019 — Risk acceptance artifact missing
Risk acceptance is used by the G16 algorithm but lacks a common ControlArtifact field contract and claim ID.

**Action:** define RISK_ACCEPTANCE and DISC-005 with exact projection/recipient/expiry/finding binding.

### CC020 — Public release withdrawal cannot guarantee recall
Public copies, caches, archives and downstream reposts may persist after origin removal.

**Action:** public release approval must explicitly acknowledge irreversibility; public withdrawal only proves controlled-origin removal and known downstream requests, not global recall.

## 8. Proposed artifact/claim registry additions

| Proposed item | Type | Required fields | Gate |
|---|---|---|---|
| DISCLOSURE_REVIEW | ControlArtifact | projection digest, audience, privacy risk, reviewer identity/authority, decision | G16 |
| EXTERNAL_RELEASE_APPROVAL | ControlArtifact | projection digest, recipients, audience, purpose, channel, expiry, owner identity | G16 |
| RISK_ACCEPTANCE | ControlArtifact | findings, risk, compensating controls, authority, expiry, projection/recipient | G16 |
| SHARE_RECEIPT | EvidenceRecord/ControlArtifact | projection digest, release approval, recipient/channel/event/time | release lifecycle |
| WITHDRAWAL_RECEIPT | EvidenceRecord/ControlArtifact | release/share refs, access revocation, recipient-copy status, residuals | release lifecycle |
| DISC-001 | Claim | privacy review valid for exact projection | G16 |
| DISC-002 | Claim | owner release approval valid for exact projection/recipient | G16 |
| DISC-003 | Claim | approved share event occurred | release lifecycle |
| DISC-004 | Claim | platform access revoked and recipient-copy status bounded | release lifecycle |
| DISC-005 | Claim | residual risk accepted by authorized owner | G16 |

The current 54 claim IDs remain unchanged until owner accepts the new family. If all five are adopted, total becomes 59. The master gate count becomes 17 if G16 is adopted.

## 9. Proposed findings

- COV001 — G16 prerequisite missing.
- COV002 — G16 depends on irrelevant action gate globally.
- COV003 — action claim released without supporting G12/G13/G14/G15.
- COV004 — release artifact included in the package/projection it approves.
- COV005 — G16 APPROVED interpreted as RELEASED.
- COV006 — platform access revoke interpreted as recipient copy deletion.
- COV007 — risk acceptance lacks authority/expiry/projection binding.
- COV008 — G16 closed despite hard-stop privacy finding.
- COV009 — disclosure review/approval not bound to exact projection digest.
- COV010 — release/withdrawal event overwritten instead of appended.
- COV011 — public release approval treated as revocable/fully recallable.
- COV012 — candidate DISC claim not included in registry/gate coverage.

## 10. Acceptance tests

Future tests only; no tests or fixtures created.

- gate graph is acyclic for G0–G16;
- G16 can approve a read-only report without G12/G13/G14;
- a projection with action claims requires corresponding G12/G13/G14/G15 support;
- package digest remains unchanged after disclosure review and release approval;
- G16 APPROVED does not create SHARE_RECEIPT;
- release event requires separate channel receipt;
- withdrawal has separate platform and recipient-copy states;
- risk acceptance cannot waive D0/D1 or critical hard stops;
- recipient change invalidates release approval;
- projection change creates new digest/review;
- public release records irreversible residual risk;
- candidate DISC claims are covered by E0–E6, freshness, contradiction and gate policies.

## 11. Open decisions and blockers

1. Adopt G16 and candidate DISC-001–005 or use alternative IDs.
2. Add disclosure/release artifacts to common ControlArtifact/EvidenceRecord union.
3. Define freshness/expiry for DISC artifacts and share receipts.
4. Define exact recipient deletion evidence level.
5. Define public release irreversibility policy.
6. Reconcile new COV findings with global finding registry.
7. Owner approval remains pending; no release authorized.

## 12. Current state and change boundary

- Documentation-only G16 coverage and cross-gate consistency audit.
- Corrected Document 583 to separate G16 decision states from release lifecycle and to formalize conditional action-claim dependencies.
- No claim registry, gate engine, schema, report, release, recipient, share link or risk acceptance created.
- No provider access, personal data, credential, secret, environment value, database row or log accessed.
- No code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 13. Research references

- D-01 Batch 578 G16 gate protocol: architecture/583-d01-g1a-g16-disclosure-gate-dependency-risk-acceptance-release-revocation-batch578.md
- D-01 Batch 575 disclosure governance: architecture/580-d01-g1a-privacy-review-governance-disclosure-approval-external-sharing-protocol-batch575.md
- D-01 Batch 576 release failure tests: architecture/581-d01-g1a-disclosure-review-test-catalogue-external-release-failure-withdrawal-verification-batch576.md
- NIST SP 800-188: https://csrc.nist.gov/pubs/sp/800/188/final

## 14. Next batch

**Batch 580 — D-01 G1-A DISC Claim Registry and Disclosure ControlArtifact Field-Level Contract.**

- Define exact schema fields for DISC-001–005 and disclosure/release artifacts.
- Map evidence classes, freshness, contradiction rules and gate dependencies.
- Define digest binding, append-only lifecycle events and recipient deletion limitations.
- Reconcile common ControlArtifact/EvidenceRecord statuses and finding registries.
- Documentation-only; no schema files, gate engine, release or implementation changes.
