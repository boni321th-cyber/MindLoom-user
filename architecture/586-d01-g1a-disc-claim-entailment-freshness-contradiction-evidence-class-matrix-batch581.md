# D-01 G1-A DISC Claim Entailment, Freshness, Contradiction and Evidence-Class Conformance Matrix — Batch 581

**Document ID:** MINDLOOM-ARCH-586  
**Research batch:** 581  
**Status:** IN_RESEARCH / DRAFT — disclosure claim semantics; no claim registry/verifier implementation  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–585  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 NOT APPROVED

---

## 1. Executive result

This batch defines what each proposed DISC claim actually proves, which evidence/artifact types can support it, freshness and contradiction behavior, and how it interacts with E0–E6.

The key distinction:
- **E0–E6 classify factual evidence strength.**
- **ControlAuthority artifacts represent an authorized decision/event**, such as owner release approval or risk acceptance. They are not automatically E3 or E6.
- **E6 is independent acceptance of an exact evidence/package/projection digest.** It cannot substitute for owner authority.
- A platform share event does not prove delivery, access or download.
- Platform access revocation does not prove recipient-side copy deletion.
- Risk acceptance proves acceptance of a residual risk, not that the risk was removed or mitigated.

No registry/verifier/schema implementation was created.

## 2. Claim status model

Use the existing claim states:
- UNASSESSED;
- SUPPORTED;
- PARTIALLY_SUPPORTED;
- NOT_EVALUATED;
- STALE;
- CONFLICT;
- REFUTED.

Rules:
- NOT_EVALUATED is neither true nor false.
- PARTIALLY_SUPPORTED means only the explicitly supported sub-proposition is accepted.
- STALE means prior evidence may have been valid but no longer satisfies freshness/dependency requirements.
- CONFLICT requires comparable contradictory evidence.
- REFUTED requires evidence that contradicts the proposition.
- A claim cannot be promoted by a signature alone if its required source evidence is absent.
- Gate closure requires every mandatory claim in scope to be SUPPORTED; PARTIAL/NOT_EVALUATED/STALE/CONFLICT/REFUTED block the relevant gate.

## 3. E0–E6 vs ControlAuthority

| Evidence/artifact role | Meaning | Can prove |
|---|---|---|
| E0 SOURCE_DECLARED | Pinned source/config declaration | What source declares |
| E1 PUBLIC_METADATA | Public provider metadata | Publicly visible provider fields |
| E2 AUTHENTICATED_READ | Authenticated provider/channel fields within exact request scope | Observed provider state |
| E3 PERMISSION_ATTESTATION | Principal/credential permission scope and expiry | Declared/effective permission only when fully attested |
| E4 RUNTIME_CONFIGURATION | Active provider/runtime configuration at a revision/time | Runtime config state |
| E5 BEHAVIORAL_RESULT | Controlled protocol result | Tested behavior under recorded conditions |
| E6 INDEPENDENT_ACCEPTANCE | Independent reviewer acceptance of exact digest | That reviewer accepted the exact evidence package/projection |
| CONTROL_AUTHORITY | Signed authorized decision/event with identity/authority proof | That a named authority approved/revoked/accepted a specific object |
| CHANNEL_EVENT | Authenticated share/access/revocation event from a channel | That a channel event occurred |
| RECIPIENT_ATTESTATION | Recipient's signed statement | Recipient's stated copy/retention status, not universal deletion |

Do not invent E7 for control approvals. Use the ControlArtifact role and separately verify issuer identity/authority. E6 may independently accept the exact ControlAuthority artifact but does not become the authority itself.

## 4. DISC-001 — Independent privacy/disclosure review entailment

### 4.1 Minimum evidence
- DISCLOSURE_REVIEW artifact;
- reviewer identity and authority;
- independence/conflict check;
- exact canonical package digest;
- exact projection digest;
- audience/recipient/purpose;
- field allowlist and transformation policy;
- re-identification/small-count assessment;
- prohibited-content/redaction receipt;
- reviewer decision and expiry;
- E6 independent acceptance of the exact projection/review digest where the registry requires reviewer acceptance.

### 4.2 Supported proposition
"An authorized independent reviewer assessed this exact projection for this audience/recipient/purpose and approved it subject to the recorded conditions."

It does not prove:
- no re-identification risk exists;
- every recipient will comply;
- the source data is factually correct beyond its underlying evidence class;
- a release actually occurred;
- recipient copies can be recalled.

### 4.3 Freshness
- valid until the explicit review expiry;
- immediately stale if projection bytes, audience, recipient, purpose, field allowlist, source package digest or material privacy context changes;
- new public release or new recipient set requires new review;
- underlying claim freshness is evaluated separately.

### 4.4 Contradictions
- reviewer APPROVE vs reviewer REJECT for same digest and policy → CONFLICT pending adjudication;
- reviewer identity/authority revoked → STALE/REFUTED for current approval;
- missing field/recipient in review → PARTIALLY_SUPPORTED;
- projection digest mismatch → REFUTED for that projection.

## 5. DISC-002 — Owner external release approval entailment

### 5.1 Minimum evidence
- EXTERNAL_RELEASE_APPROVAL ControlAuthority artifact;
- owner identity attestation;
- provider/resource authority evidence where relevant;
- owner confirmation;
- exact package/projection digest;
- exact recipient/audience/purpose/channel/expiry;
- valid disclosure review;
- nonce/replay verification;
- signature and issuer authority.

### 5.2 Supported proposition
"The verified owner/authorized approver authorized this exact projection for this exact recipient/audience/purpose/channel/time window."

It does not prove:
- the projection was actually shared;
- the recipient received/accessed/downloaded it;
- the channel can prevent onward sharing;
- the recipient deleted copies;
- the underlying claim facts are true.

### 5.3 Evidence class
- approval is CONTROL_AUTHORITY, not E3/E6 by itself;
- E2/E3 identity/provider authority evidence supports the issuer and resource authority;
- E6 may accept the approval artifact digest independently but cannot replace owner signature/authority.

### 5.4 Freshness
- valid only within not_before/expires_at;
- recheck immediately before release;
- recipient/audience/projection/purpose/channel change invalidates;
- owner authority/session revocation or scope change invalidates current use.

### 5.5 Contradictions
- owner denies approval or revokes it → REVOKED/CONFLICT;
- owner signature valid but authority absent → REFUTED;
- recipient mismatch → REFUTED for that recipient;
- disclosure review rejected/expired → BLOCKED;
- G2/G12 approval substituted → REFUTED.

## 6. DISC-003 — Share event entailment

### 6.1 Minimum evidence
- SHARE_RECEIPT;
- channel event ID and authenticated channel source;
- exact projection digest;
- exact release approval digest;
- recipient set/channel/time/expiry;
- channel response and access-control mode;
- event outcome and limitations.

### 6.2 Supported sub-propositions
- SHARED: channel accepted/published the approved projection.
- DELIVERED: channel reports delivery to the recipient.
- ACCESSED: authenticated access event exists.
- DOWNLOADED: channel records a download event.

Each sub-proposition is separate. SHARED does not entail DELIVERED; DELIVERED does not entail ACCESSED; ACCESSED does not entail DOWNLOADED.

### 6.3 Evidence class
- authenticated channel receipt may be E2;
- controlled end-to-end share behavior may be E5 if independently tested;
- do not promote a provider response to E5 without a controlled behavioral protocol;
- recipient statement is RECIPIENT_ATTESTATION, not channel event evidence.

### 6.4 Freshness and contradiction
- historical share event is immutable;
- current access/expiry state must be rechecked;
- channel event missing/timeout → NOT_EVALUATED/SHARE_OUTCOME_UNKNOWN;
- channel says shared but recipient set differs → CONFLICT;
- recipient denies receipt while channel reports delivered → CONFLICT for DELIVERED, not necessarily SHARED;
- projection digest mismatch → REFUTED.

## 7. DISC-004 — Withdrawal and recipient-copy status entailment

### 7.1 Split propositions
A single broad "withdrawn" claim is too ambiguous. Maintain separate sub-statuses:
- PLATFORM_ACCESS_REVOKED;
- RECIPIENT_COPY_DELETION_REQUESTED;
- RECIPIENT_COPY_DELETION_ATTESTED;
- RECIPIENT_COPY_DELETION_INDEPENDENTLY_VERIFIED;
- RECIPIENT_COPY_DELETION_UNKNOWN;
- RECIPIENT_COPY_DELETION_REFUSED.

The parent DISC-004 reports the vector, not a universal all-copies-deleted boolean.

### 7.2 Minimum evidence
- WITHDRAWAL_RECEIPT;
- original SHARE_RECEIPT and release approval;
- authenticated channel revocation event;
- safe rejection/access-denial test if available;
- recipient deletion attestation where supplied;
- known download/forward/cache/backup scope;
- residual limitations and reviewer acceptance.

### 7.3 Supported proposition
"Platform access has been revoked, and recipient-copy status is represented as known/unknown/attested for the explicitly stated scope."

It does not prove global deletion of screenshots, downloads, backups, forwards, archives or offline copies unless each is independently covered.

### 7.4 Evidence class
- platform revocation event: E2 when authenticated provider/channel state is available;
- safe rejection test: E5 if controlled and recorded;
- recipient deletion statement: RECIPIENT_ATTESTATION;
- E6 reviewer acceptance only accepts the exact bounded evidence and limitations, not universal erasure.

### 7.5 Contradictions
- link active after revocation → CONFLICT/REFUTED for platform revocation;
- recipient claims deletion but known download remains → CONFLICT;
- recipient refuses deletion → REFUTED for recipient deletion subclaim;
- no recipient response → NOT_EVALUATED/UNKNOWN;
- platform revoked but copies unknown → PARTIALLY_SUPPORTED.

## 8. DISC-005 — Residual risk acceptance entailment

### 8.1 Minimum evidence
- RISK_ACCEPTANCE ControlAuthority artifact;
- exact finding IDs/severity;
- projection/package digest;
- recipient/audience/purpose;
- risk rationale and compensating controls;
- accountable risk owner identity/authority;
- required privacy/security approvals;
- expiry/review date and signature.

### 8.2 Supported proposition
"An authorized risk owner accepted these explicitly waivable residual risks for this exact projection/recipient/purpose until the stated expiry."

It does not prove:
- risk was removed;
- compensating controls work unless separately tested;
- a hard-stop risk is waivable;
- approval transfers to another projection/recipient;
- the external release itself occurred.

### 8.3 Evidence class and freshness
- CONTROL_AUTHORITY artifact; not E3/E6 by itself;
- identity/authority evidence supports issuer;
- E5 may test compensating controls; E6 may independently accept the risk artifact digest;
- any new finding, increased severity, recipient change, projection change or expiry invalidates current acceptance.

### 8.4 Contradictions
- hard-stop finding marked accepted → REJECTED;
- risk owner lacks authority → REFUTED;
- privacy/security reviewer rejects → BLOCKED;
- severity increases beyond allowed class → REVOKED/STALE;
- conflicting risk acceptances for same projection → CONFLICT.

## 9. DISC claim matrix

| Claim | Minimum class/role | Freshness | Partial/unknown behavior |
|---|---|---|---|
| DISC-001 | E6 for exact independent review; source claims keep their own E0–E5 | Until expiry or context change | Missing field/recipient = PARTIAL |
| DISC-002 | CONTROL_AUTHORITY + verified identity/resource authority | Recheck immediately before share | Missing authority/recipient = NOT_EVALUATED/REFUTED |
| DISC-003 | E2 channel event; E5 only for controlled behavioral proof | Historical event immutable; current access rechecked | No delivery/access log = NOT_VISIBLE |
| DISC-004 | E2 platform revocation; E5 safe rejection test; RECIPIENT_ATTESTATION for recipient copy | Recheck current access; recipient status time-bound | Copies unknown = PARTIAL |
| DISC-005 | CONTROL_AUTHORITY + risk owner authority; E5 controls if claimed | Until expiry/finding/context change | Unknown severity/authority = NOT_EVALUATED |

## 10. Contradiction precedence and adjudication

When evidence conflicts:
1. Verify identity, signature and exact digest.
2. Check whether records refer to the same projection, recipient, channel and time interval.
3. Separate factual source conflict from approval/authority conflict.
4. Preserve both immutable records.
5. Mark claim CONFLICT; do not choose the newest record automatically.
6. Determine whether one record is stale, superseded, unauthorized or out of scope.
7. Require independent adjudication for material conflict.
8. Emit a new signed adjudication receipt referencing both source digests.
9. Recompute claim and gate state.

A later owner approval does not retroactively authorize an earlier share. A later revocation does not erase the historical fact that a share occurred.

## 11. G16 gate outcome rules

- G16 may close only when DISC-001 and DISC-002 are SUPPORTED, all applicable source claim dependencies pass, and no hard-stop finding remains.
- DISC-005 is required only when the policy permits residual risk acceptance; it cannot waive hard stops.
- DISC-003 is recorded after the share event; it does not determine pre-release G16 approval.
- DISC-004 is a post-release lifecycle claim; it does not alter the historical DISC-003 share event.
- G16 APPROVED is distinct from release lifecycle RELEASED.
- Any stale/revoked DISC-001/002 before share blocks release.
- Any privacy incident after release triggers G16 revocation/incident workflow.

## 12. Proposed findings

- ENL001 — DISC claim supported by wrong evidence class.
- ENL002 — ControlAuthority artifact incorrectly labelled E3/E6.
- ENL003 — E6 reviewer acceptance used as owner release approval.
- ENL004 — owner release approval treated as proof of share.
- ENL005 — share event treated as proof of delivery/access/download.
- ENL006 — recipient copy deletion inferred from platform revocation.
- ENL007 — recipient attestation treated as universal deletion proof.
- ENL008 — risk acceptance treated as risk mitigation.
- ENL009 — stale disclosure review used.
- ENL010 — recipient/audience/purpose changed after approval.
- ENL011 — conflict resolved by recency without adjudication.
- ENL012 — owner approval retroactively authorizes earlier release.
- ENL013 — revocation erases historical share event.
- ENL014 — hard-stop finding waived by risk acceptance.
- ENL015 — unknown access/deletion status treated as negative proof.
- ENL016 — G16 closed while mandatory DISC claim is not SUPPORTED.

## 13. Acceptance tests

Future tests only; no tests or fixtures created.

- DISC-001 E6 review cannot substitute for DISC-002 owner authority;
- DISC-002 does not entail DISC-003;
- SHARED does not entail DELIVERED/ACCESSED/DOWNLOADED;
- PLATFORM_ACCESS_REVOKED does not entail recipient deletion;
- RECIPIENT_COPY_DELETION_ATTESTED remains scoped to recipient statement;
- DISC-005 cannot waive critical/unknown/D0/D1 hard stop;
- stale reviewer identity invalidates DISC-001;
- owner authority revoked before share invalidates DISC-002;
- recipient mismatch produces REFUTED/CONFLICT;
- unknown channel outcome remains NOT_EVALUATED pending reconciliation;
- conflicting share/revocation events remain CONFLICT until adjudicated;
- claim status and G16 gate state recompute deterministically.

## 14. Open decisions and blockers

1. Adopt DISC-001–005 and exact sub-status model for DISC-004.
2. Confirm CONTROL_AUTHORITY and RECIPIENT_ATTESTATION artifact roles in common registry.
3. Define freshness values and time sources for disclosure/release artifacts.
4. Define channel evidence class mapping by actual share platform.
5. Define risk acceptance policy and non-waivable severity.
6. Reconcile ENL001–ENL016 with global finding registry.
7. No claim registry/schema/verifier implementation is authorized.

## 15. Current state and change boundary

- Documentation-only DISC entailment, freshness, contradiction and evidence-class matrix.
- No claim registry, schema, verifier, gate engine, release, recipient or risk acceptance created.
- No real personal/provider data, credentials, secrets, environment values, database rows or logs accessed.
- No code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 remain proposals.

## 16. Research references

- D-01 Batch 533 E0–E6 evidence classes/statuses: architecture/538-d01-g1a-evidence-claim-registry-entailment-contradiction-rules-batch533.md
- D-01 Batch 580 disclosure claim/artifact fields: architecture/585-d01-g1a-disc-claim-registry-disclosure-controlartifact-field-contract-batch580.md
- D-01 Batch 579 G16 coverage: architecture/584-d01-g1a-g16-gate-coverage-crossgate-cycle-release-lifecycle-consistency-audit-batch579.md
- NIST SP 800-188: https://csrc.nist.gov/pubs/sp/800/188/final

## 17. Next batch

**Batch 582 — D-01 G1-A DISC Claim Freshness Policy, Trusted Time, Expiry and Revocation Race Conditions.**

- Define trusted clock/time-source requirements for DISC approvals and share events.
- Specify expiry/revocation checks and race-free pre-share authorization.
- Define time skew, delayed events, event ordering and unknown outcome behavior.
- Define freshness windows without inventing provider guarantees.
- Documentation-only; no clock service, schema or implementation changes.
