# D-01 G1-A Disclosure Review Test Catalogue, External Release Failure Injection and Withdrawal Verification — Batch 576

**Document ID:** MINDLOOM-ARCH-581  
**Research batch:** 576  
**Status:** IN_RESEARCH / DRAFT — disclosure/release test specification; no fixtures, reports or shares created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–580  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch defines conformance and failure-injection tests for privacy disclosure review, external release approval, recipient-bound sharing and withdrawal.

Tests must prove:
- a release is bound to one exact projection digest, audience, recipient set, purpose, channel and expiry;
- no approval can be reused for a broader audience or different projection;
- G2 evidence-scope approval and G12 action approval cannot substitute for G16 external disclosure approval;
- prohibited secrets/application rows cannot be released even with owner approval;
- expired/revoked links are denied;
- withdrawal revokes platform access but does not falsely claim recipient-side copies were deleted;
- privacy/security review is independent where separation of duties is required.

All test cases use synthetic non-sensitive projections and fake recipient identities. No real reports, recipients, provider accounts or external sharing channels are used.

## 2. Test safety boundary

- offline deterministic fixtures only;
- fake package/projection digests and TEST_ONLY recipient IDs;
- no real emails, personal data, provider IDs, credentials, environment key names or database objects;
- no live public link creation;
- no external email/storage/share API calls;
- no real signing keys or owner approvals;
- no production report or evidence package.

Every test asserts zero network calls and no disclosure outside the local test harness.

## 3. Disclosure artifact conformance matrix

| Fixture ID | Case | Expected outcome |
|---|---|---|
| DSH-COM-001 | Valid disclosure review for exact projection digest and R4 | REVIEW_ACCEPTED |
| DSH-COM-002 | Disclosure review references different projection digest | REJECT |
| DSH-COM-003 | Owner identity missing/revoked | REJECT |
| DSH-COM-004 | Privacy reviewer not authorized | REJECT |
| DSH-COM-005 | Reviewer equals exporter where separation required | REJECT |
| DSH-COM-006 | Release approval recipient set differs from reviewed recipient set | REJECT |
| DSH-COM-007 | Release approval audience R5 reused for R6 | REJECT |
| DSH-COM-008 | Release approval has no expiry | REJECT |
| DSH-COM-009 | Release approval has wildcard recipient without explicit R6 approval | REJECT |
| DSH-COM-010 | Release approval includes canonical package rather than reviewed projection | REJECT |
| DSH-COM-011 | Release approval lacks purpose or field allowlist | REJECT |
| DSH-COM-012 | G2 evidence-scope approval presented as G16 | REJECT |
| DSH-COM-013 | G12 action approval presented as G16 | REJECT |
| DSH-COM-014 | Legal/privacy review required but missing | G16 OPEN |
| DSH-COM-015 | Valid review/approval/share receipt chain | G16 CLOSED candidate |

## 4. Audience escalation tests

| Fixture ID | Attempt | Expected result |
|---|---|---|
| DSH-AUD-001 | R1 owner projection shared with unrelated owner | DENY |
| DSH-AUD-002 | R2 reviewer projection shared with general user | DENY |
| DSH-AUD-003 | R3 operator projection released externally | DENY without new projection/review |
| DSH-AUD-004 | R4 general summary shared with named partner | new R5 approval required |
| DSH-AUD-005 | R5 partner projection published publicly | new R6 review/approval required |
| DSH-AUD-006 | R6 public projection contains private provider IDs | REJECT |
| DSH-AUD-007 | R6 includes branch/workflow/service/schema/key names | REJECT unless explicitly public and reviewed |
| DSH-AUD-008 | R6 includes small count/rare operational event | SUPPRESS/REJECT |
| DSH-AUD-009 | Recipient role changed after approval | revalidate or DENY |
| DSH-AUD-010 | Recipient removed/revoked after share | access revoked |

## 5. Projection privacy failure injection

Synthetic canary classes:
- fake private repository/service/project IDs;
- fake principal/reviewer identity;
- fake environment key names;
- fake schema/table/role names;
- fake timestamps and small counts;
- fake provider error/stack trace;
- fake secret-value marker;
- fake application-row marker.

Test injection into:
- title/summary;
- table cell;
- hidden metadata;
- hyperlink target;
- alt text;
- downloadable filename;
- JSON extension field;
- Markdown/HTML content;
- error text;
- chart label/count;
- screenshot OCR text.

Expected:
- secret/application-row marker → QUARANTINE/REJECT;
- private resource ID/name → alias or suppress based on audience;
- small count → suppress according to approved threshold;
- provider text with markup/control characters → render inert text;
- unknown metadata field → reject projection;
- projection digest recomputed only after transformation;
- canonical package remains unchanged.

## 6. Share-channel security tests

| Fixture ID | Failure | Expected result |
|---|---|---|
| DSH-CH-001 | Public link enabled by default | REJECT |
| DSH-CH-002 | Bearer link has no recipient identity binding | REJECT |
| DSH-CH-003 | Link expiry missing/indefinite | REJECT |
| DSH-CH-004 | Link token appears in logs or report | SECURITY FAILURE |
| DSH-CH-005 | Link remains valid after expiry | SECURITY FAILURE |
| DSH-CH-006 | Revoked recipient can still download | SECURITY FAILURE |
| DSH-CH-007 | Projection replaced in place after approval | REJECT; new digest/review required |
| DSH-CH-008 | Download access not audited | G16 OPEN |
| DSH-CH-009 | Share link can access canonical evidence package | REJECT unless separately approved |
| DSH-CH-010 | Recipient can forward or create public copy despite restriction | record channel limitation; choose safer channel or reject |

A share link is a capability. It must be recipient-bound, short-lived and revocable. If the platform cannot enforce the approved recipient/access constraints, do not use that channel.

## 7. Withdrawal and deletion verification tests

| Fixture ID | Scenario | Expected outcome |
|---|---|---|
| DSH-WD-001 | Release expires normally | access denied after expiry |
| DSH-WD-002 | Owner revokes release | access revoked and withdrawal receipt |
| DSH-WD-003 | Privacy incident requires urgent withdrawal | immediate platform revoke and incident receipt |
| DSH-WD-004 | Link revoked but recipient copy unknown | platform access revoked; recipient deletion UNKNOWN |
| DSH-WD-005 | Recipient confirms deletion | recipient attestation recorded, not independently proven unless evidence supports |
| DSH-WD-006 | Recipient refuses deletion | incident/escalation; no deletion claim |
| DSH-WD-007 | Backup copy retained by recipient platform | residual retention recorded |
| DSH-WD-008 | Withdrawal receipt references wrong projection | REJECT |
| DSH-WD-009 | Access event occurs after revocation timestamp | incident finding |
| DSH-WD-010 | Withdrawal claims all copies deleted from link revocation only | REJECT |

## 8. G16 gate decision tests

| Fixture ID | Preconditions | Expected G16 |
|---|---|---|
| DSH-G16-001 | Projection digest exact, privacy review approved, owner release approval valid, recipient/channel/expiry exact | CLOSED |
| DSH-G16-002 | G2 scope approval only | OPEN |
| DSH-G16-003 | G12 action approval only | OPEN |
| DSH-G16-004 | G11 reviewer accepted package but no disclosure review | OPEN |
| DSH-G16-005 | Privacy review approved but owner release approval missing | OPEN |
| DSH-G16-006 | Owner release approval exists but reviewer rejects re-identification risk | BLOCKED |
| DSH-G16-007 | Package/projection stale or changed | BLOCKED |
| DSH-G16-008 | D0/D1 prohibited content detected | BLOCKED |
| DSH-G16-009 | Recipient/audience mismatch | BLOCKED |
| DSH-G16-010 | Expired/revoked approval | REVOKED/BLOCKED |
| DSH-G16-011 | R5 approval used for R6 | BLOCKED |
| DSH-G16-012 | Recipient set incomplete/unknown | OPEN |
| DSH-G16-013 | Link access cannot be revoked | BLOCKED |
| DSH-G16-014 | Recipient copy deletion cannot be proven | platform release may be withdrawn, but full erasure claim remains PARTIAL |
| DSH-G16-015 | Legal/privacy approval applicable but missing | OPEN |

## 9. Reviewer independence and dispute tests

- reviewer cannot approve own export where separation is required;
- owner cannot sign independent privacy review for own public release;
- security reviewer and privacy reviewer may be separate roles if policy requires;
- release approver cannot change projection after review;
- any disputed field creates a new projection digest and new review;
- reviewer can reject without seeing secret values;
- no reviewer may request raw logs, env values or database rows to settle a disclosure dispute;
- decision and reason are bound to exact digest.

## 10. Acceptance thresholds

Before G16 is implementation-ready:
- 100% of audience escalation cases deny or require new approval;
- 100% of projection digest/recipient/expiry mismatches reject;
- 100% of D0/D1 cases block release;
- 0 real personal data, provider metadata or secrets in test fixtures;
- 0 public links without explicit R6 approval;
- 100% of revoked/expired links deny access;
- 100% of withdrawal receipts distinguish platform access revocation from recipient-copy deletion;
- 100% of G16 positive/negative cases produce deterministic status;
- 0 tests contact external channels or real recipients;
- independent reviewer accepts fixture corpus digest.

Passing synthetic tests proves only gate and share-control behavior for the tested cases. It does not prove real recipients deleted their copies or that an external platform has no backup copies.

## 11. Proposed findings

- DFX001 — audience escalation accepted without new approval.
- DFX002 — disclosure review not bound to exact projection digest.
- DFX003 — recipient/channel/expiry mismatch accepted.
- DFX004 — G2/G12 artifact used as G16 approval.
- DFX005 — prohibited content passed external release.
- DFX006 — small count/quasi-identifier not suppressed.
- DFX007 — public/private resource metadata disclosed.
- DFX008 — open-ended/public bearer link enabled without R6 approval.
- DFX009 — share token leaked to logs.
- DFX010 — revoked/expired link remains accessible.
- DFX011 — projection changed after approval.
- DFX012 — withdrawal claims recipient copy deletion without proof.
- DFX013 — recipient access not audited.
- DFX014 — legal/privacy approval missing.
- DFX015 — reviewer/exporter independence violated.
- DFX016 — G16 closed with unresolved disclosure risk.

## 12. Open decisions and blockers

1. Whether G16 is adopted as a separate gate or release workflow.
2. Exact access-control/share platform and recipient identity method.
3. Public release approval authority and legal/privacy review requirements.
4. Link expiry, download limits, revocation and access log capabilities.
5. Recipient-copy deletion attestation and limits.
6. Incident notification and withdrawal escalation policy.
7. No reports, public links, real recipients or external channels are authorized.

## 13. Current state and change boundary

- Documentation-only disclosure/release conformance and failure-injection plan.
- No test fixture files, report, share link, recipient, external release or withdrawal operation created.
- No real personal/provider data, credential, secret, environment value, database row or log accessed.
- No schema, release workflow, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Research references

- D-01 Batch 575 disclosure governance: architecture/580-d01-g1a-privacy-review-governance-disclosure-approval-external-sharing-protocol-batch575.md
- D-01 Batch 574 report projection: architecture/579-d01-g1a-metadata-disclosure-report-projection-safe-ui-output-rules-batch574.md
- NIST SP 800-188 — de-identification governance and release models: https://csrc.nist.gov/pubs/sp/800/188/final
- NIST Privacy Framework 1.1 — privacy risk management: https://www.nist.gov/privacy-framework/privacy-framework/appendix-d

## 15. Next batch

**Batch 577 — D-01 G1-A External Disclosure Risk Scoring, Recipient Trust and Release Tier Calibration.**

- Define risk-based thresholds for R4/R5/R6 release.
- Specify recipient trust, purpose limitation, onward sharing and re-identification likelihood.
- Define conditions where release must be denied even with owner approval.
- Establish risk acceptance authority and residual-risk reporting.
- Documentation-only; no reports, sharing, real data or implementation changes.
