# D-01 G1-A Privacy Review Governance, Disclosure Approval and External Sharing Decision Protocol — Batch 575

**Document ID:** MINDLOOM-ARCH-580  
**Research batch:** 575  
**Status:** IN_RESEARCH / DRAFT — disclosure governance and release control; no report/shared link/release created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–579  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch defines governance for privacy review, disclosure approval and external sharing.

**Evidence-scope approval is not disclosure approval.** An owner may authorize read-only evidence acquisition for internal verification without authorizing the resulting package or report to be shared outside the owner/reviewer boundary.

The release model introduces:
- **DISCLOSURE_REVIEW:** independent assessment of privacy, re-identification, confidentiality and purpose.
- **EXTERNAL_RELEASE_APPROVAL:** explicit authorization for an exact projection, recipient/audience, purpose, fields, channel and retention.
- **SHARE_RECEIPT:** evidence of what was shared, to whom, when, through which channel and with what access controls.
- **WITHDRAWAL_RECEIPT:** evidence of revocation/deletion after expiry or incident.

A proposed G16 Disclosure/External Sharing Gate is added as a design candidate. It is not implemented or approved. No report, link or external release was created.

## 2. Governance roles and separation of duties

| Role | Responsibility | Cannot self-authorize |
|---|---|---|
| Resource owner | Confirms provider resources and business purpose | Privacy review of own external release where independent review is required |
| Evidence custodian | Maintains canonical package, provenance and retention | External release without approval |
| Privacy reviewer | Assesses personal data, re-identification and disclosure minimization | Provider mutation or owner action |
| Security reviewer | Assesses security metadata, secrets and attack-surface exposure | Owner authority or external release |
| Independent evidence reviewer | Reproduces claim/provenance and signs package acceptance | Owner action or public release |
| Legal/records authority | Determines legal hold/retention constraints where applicable | Technical claim truth |
| Release approver | Approves exact projection/recipient/channel | Changing canonical evidence or bypassing owner scope |
| Recipient | Uses only the approved projection for stated purpose | Further sharing or re-identification |

For high-risk/public disclosure, require at least two distinct approval roles: resource owner and privacy/security reviewer. Legal review is required where law, contract, personal data or legal hold makes it applicable.

The same person should not create the evidence, approve privacy release and independently attest to release completeness when separation of duties is required.

## 3. Disclosure tiers and default policy

| Tier | Audience | Default | Approval |
|---|---|---|---|
| R0 — Canonical restricted | Evidence custodian/authorized verifier | Never shared broadly | Role-based access and purpose |
| R1 — Owner | Confirmed resource owner | Owner-bound only | OWNER_CONFIRMATION |
| R2 — Independent reviewer | Named reviewer | Exact claim fields only | REVIEWER_ATTESTATION and reviewer authorization |
| R3 — Internal operator | Named operational team | Aliased/minimized projection | Internal role and purpose |
| R4 — General user | Non-technical/general recipient | High-level claim status only | Owner + privacy review |
| R5 — External partner | Named external organization/person | No release by default | Owner + privacy/security + recipient controls |
| R6 — Public | Public internet/anonymous recipient | Prohibited by default | Explicit public release approval, independent disclosure review and legal/privacy review where applicable |

R4/R5/R6 must use a projection from Batch 574, never the canonical evidence package. Public release must not include private provider IDs, names, branch/workflow names, environment key names, schema/role names, reviewer identities, security rule details or exact small counts.

## 4. DISCLOSURE_REVIEW artifact

Required fields:
- disclosure_review_id;
- reviewer identity/authority and independence statement;
- source package_id/digest;
- projection_id/digest;
- audience tier;
- intended recipient class;
- purpose and lawful/contractual basis where applicable;
- field allowlist and transformations;
- re-identification assessment;
- small-count/metadata inference assessment;
- secret/application-row/log exclusion result;
- residual risk and mitigation;
- retention/expiry;
- reviewer decision (APPROVE, APPROVE_WITH_LIMITATIONS, REJECT, NOT_EVALUATED);
- conditions and prohibited onward use;
- signature and review time.

Invariants:
- review binds to exact projection digest;
- projection changes require new review;
- approval for R4 does not imply R5/R6;
- owner approval does not replace independent privacy/security review;
- residual risk is explicit; no claim of zero re-identification risk.

## 5. EXTERNAL_RELEASE_APPROVAL artifact

Required fields:
- release_approval_id;
- owner identity and OWNER_CONFIRMATION refs;
- disclosure_review_id;
- source package_id/digest;
- projection_id/digest;
- audience tier and recipient identities;
- purpose and scope;
- exact fields and permitted transformations;
- release channel and access control;
- start/end time and expiry;
- recipient terms/limitations;
- download/view permissions;
- onward-sharing prohibition or separately approved terms;
- withdrawal conditions;
- retention/deletion policy;
- nonce and signature;
- release approver identity.

Invariants:
- binds to exact projection and recipient set;
- no wildcard/public recipient unless R6 is explicitly approved;
- no open-ended link or indefinite access;
- no canonical package release unless separately approved;
- cannot override D0/D1 prohibited content;
- cannot authorize provider reads or mutations;
- cannot be inferred from EVIDENCE_SCOPE_APPROVAL or OWNER_APPROVAL;
- expiry/revocation must be checked at access time.

## 6. SHARE_RECEIPT

Required:
- share_receipt_id;
- release_approval_ref;
- projection_id/digest;
- recipient identity/organization;
- channel/link type;
- access-control mode;
- created_at and expires_at;
- actual view/download event IDs where available;
- number of recipients and access events;
- access revocation status;
- retention/deletion status;
- known copies and limitations.

Do not store:
- recipient credentials;
- access tokens;
- raw download URL with embedded bearer secret;
- content beyond the approved projection.

If access logs are incomplete, state the coverage limitation. Do not claim that no one else accessed the report.

## 7. WITHDRAWAL_RECEIPT and incident response

Triggers:
- expiry;
- owner/privacy/legal revocation;
- recipient no longer authorized;
- privacy review discovers re-identification risk;
- secret/application data accidentally disclosed;
- projection digest or source package corrected;
- legal hold or legal restriction changes;
- link/access-control compromise.

Required actions:
1. revoke link/access grant;
2. disable future downloads/views;
3. notify recipient where required by policy;
4. request deletion of recipient copies where contract/policy permits;
5. retain only safe share/withdrawal metadata;
6. assess whether a privacy/security incident notification is required;
7. preserve exact release/withdrawal receipt;
8. create a new projection and review if release is still required.

A link revocation does not prove recipient copies were deleted. The withdrawal receipt distinguishes platform access revocation from recipient-side copy deletion.

## 8. Proposed G16 — Disclosure and External Sharing Gate

G16 is a candidate additional gate outside the current G0–G15 execution gate set.

Required:
- canonical package integrity G9;
- independent evidence review G11;
- exact projection and audience class;
- DISCLOSURE_REVIEW approved;
- OWNER_CONFIRMATION and release authority;
- EXTERNAL_RELEASE_APPROVAL for exact recipients/channel/expiry;
- retention/deletion policy;
- no prohibited data and acceptable re-identification risk;
- legal/privacy approval where applicable.

G16 outcomes:
- CLOSED: exact projection/recipient release approved.
- OPEN: review/approval missing.
- BLOCKED: prohibited content, unacceptable risk, stale package, identity mismatch or missing legal authority.
- REVOKED: prior release approval withdrawn.

G16 is not required for internal evidence acquisition or canonical package validation. It is required before any external/public sharing.

## 9. External sharing decision matrix

| Scenario | Decision | Required evidence |
|---|---|---|
| Owner views own exact resource metadata | R1 | OWNER_CONFIRMATION and authenticated access |
| Named independent reviewer sees claim-critical metadata | R2 | REVIEWER_ATTESTATION and review scope |
| Internal operator sees aliased status summary | R3 | internal role/purpose |
| General user receives high-level status | R4 | projection + disclosure review + owner approval |
| External partner receives selected sanitized fields | R5 | disclosure review + owner approval + recipient-bound release approval |
| Public report or repository-linked release | R6 | explicit public approval + independent privacy/security/legal review |
| Report includes Render key names | R1/R2 only when necessary and approved | owner export + restricted projection; otherwise suppress |
| Report includes Supabase schema/role names | R1/R2 only if claim requires | restricted projection and security review |
| Report includes raw logs/secret values/app rows | Prohibited | reject; no approval can waive D0/D1 policy |
| Evidence-scope approval only, no release approval | No external sharing | G16 OPEN |

## 10. Re-identification and onward-use conditions

Before R5/R6:
- assess auxiliary-data linkage and motivated-intruder risk;
- evaluate stable pseudonyms and repeated releases;
- suppress small/rare counts and complementary totals;
- generalize timestamps and operational patterns;
- remove exact IDs/names unless essential;
- document residual security/business inference;
- define recipient purpose and prohibited onward linkage;
- decide whether a protected data enclave or query interface is safer than file release.

De-identification does not guarantee anonymity. If risk cannot be reduced to the approved level without destroying claim utility, do not release externally.

## 11. Proposed findings

- DISC001 — external release attempted without G16 approval.
- DISC002 — evidence-scope approval treated as disclosure approval.
- DISC003 — owner approval used as substitute for independent privacy review.
- DISC004 — projection digest differs from reviewed digest.
- DISC005 — recipient/audience differs from approval.
- DISC006 — R4/R5 approval reused for public R6.
- DISC007 — public projection includes private provider IDs/names.
- DISC008 — small-count/quasi-identifier re-identification risk unassessed.
- DISC009 — recipient terms/retention/expiry missing.
- DISC010 — open-ended or bearer-link sharing used.
- DISC011 — recipient copy deletion claimed from link revocation only.
- DISC012 — withdrawal not propagated to all access channels.
- DISC013 — legal/privacy approval omitted where required.
- DISC014 — prohibited secret/application data released.
- DISC015 — reviewer is not independent of exporter/owner.
- DISC016 — onward sharing not controlled or disclosed.

## 12. Acceptance tests

Future tests only; no tests or fixtures created.

- G2 evidence scope approval cannot satisfy G16;
- OWNER_APPROVAL for mutation cannot satisfy EXTERNAL_RELEASE_APPROVAL;
- R4 approval cannot be reused for R5/R6;
- recipient mismatch blocks release;
- projection digest change invalidates disclosure review;
- open link/indefinite access rejected;
- raw secret/application row cannot be released even with owner approval;
- link revocation does not claim recipient copy deletion;
- withdrawal invalidates access at all configured channels;
- public projection omits private IDs, names, key names, schema/role details and small counts;
- independent privacy reviewer cannot be same signer as exporter when separation required;
- release receipt binds exact projection, recipients, channel and expiry;
- expired/revoked release approval denies access.

## 13. Open decisions and blockers

1. Confirm whether G16 is added to the master gate model or represented as a separate release workflow.
2. Define who can approve R4/R5/R6 disclosure.
3. Define privacy/security/legal reviewer authority and independence.
4. Define recipient agreements and onward-sharing terms.
5. Define public release prohibition/exception policy.
6. Define link expiry, access logging and withdrawal mechanisms.
7. Define legal/contractual notification obligations.
8. No report or external release is authorized by this document.

## 14. Current state and change boundary

- Documentation-only privacy governance and external disclosure protocol.
- No report, share link, external release, recipient access or disclosure approval created.
- No real personal/provider data, credentials, environment keys/values, database objects/rows or logs accessed.
- No schema, report generator, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Research references

- NIST SP 800-188 — De-Identifying Government Datasets: governance and release models: https://csrc.nist.gov/pubs/sp/800/188/final
- NIST Privacy Framework 1.1 — Privacy Risk Management: https://www.nist.gov/privacy-framework/privacy-framework/appendix-d
- D-01 Batch 574 metadata disclosure/report projection: architecture/579-d01-g1a-metadata-disclosure-report-projection-safe-ui-output-rules-batch574.md
- D-01 Batch 573 privacy threat model: architecture/578-d01-g1a-privacy-threat-model-reidentification-metadata-exposure-review-batch573.md

## 16. Next batch

**Batch 576 — D-01 G1-A Disclosure Review Test Catalogue, External Release Failure Injection and Withdrawal Verification.**

- Define synthetic non-sensitive tests for audience escalation, recipient mismatch, projection drift, link expiry and withdrawal.
- Specify privacy incident failure injection and recipient-copy limitations.
- Define independent review and G16 gate acceptance.
- Documentation-only; no reports, sharing, real data or implementation changes.
