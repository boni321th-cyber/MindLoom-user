# D-01 G1-A External Disclosure Risk Scoring, Recipient Trust and Release Tier Calibration — Batch 577

**Document ID:** MINDLOOM-ARCH-582  
**Research batch:** 577  
**Status:** IN_RESEARCH / DRAFT — external disclosure risk framework; no recipient, release or risk acceptance created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–581  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch defines how to calibrate external release tiers using data sensitivity, re-identification risk, recipient trust, purpose, onward sharing, retention and withdrawal capability.

The principal rules:
- the most sensitive field controls the minimum release tier unless it is removed;
- recipient identity alone does not establish recipient trust or purpose suitability;
- risk is not reduced by calling a dataset "pseudonymized" or "metadata only";
- a single critical factor can force denial even when other factors are low;
- owner risk acceptance cannot waive secret/application-row prohibitions, missing authority, or a legal/privacy hard stop;
- public release is a distinct decision and cannot be inferred from partner release approval;
- when a file release is too risky, prefer a restricted enclave/query interface or do not release.

No recipient was assessed, no risk acceptance was recorded, and no release occurred.

## 2. Release tier calibration

| Tier | Audience | Minimum recipient trust | Permitted content | Default decision |
|---|---|---|---|---|
| R0 | Canonical evidence custodian | Internal authenticated, need-to-know | Exact canonical evidence, no prohibited data | Restricted |
| R1 | Confirmed resource owner | Owner identity + provider authority | Exact metadata for confirmed resources | Owner-bound |
| R2 | Independent reviewer | Verified reviewer identity/role + independence | Exact claim-critical sanitized fields | Reviewer-bound |
| R3 | Internal operator | Authenticated internal role | Aliased status/findings and minimal diagnostics | Restricted internal |
| R4 | General user | Authenticated intended audience where appropriate | High-level status, generalized outcomes | No private infrastructure detail |
| R5 | Named external partner | RT3 or RT4 recipient trust | Minimal sanitized projection for defined purpose | Approval required |
| R6 | Public | No recipient identity possible | Only public-safe, low-linkability, non-sensitive aggregate/summary | Explicit public review; denied by default |

Tier is determined by the most sensitive included field, recipient capability and release context. A projection cannot be downgraded to R4 by merely removing a label if it still contains identifying quasi-identifiers.

## 3. Recipient trust model

| Level | Meaning | Evidence | Allowed tier |
|---|---|---|---|
| RT0 — Unknown | Recipient identity/organization not verified | None or display name only | No external release |
| RT1 — Authenticated | Recipient identity authenticated | Verified account/session identity | R4 only, limited |
| RT2 — Organization verified | Recipient organization and role verified | Organization identity, role and authority | R4; R5 only with purpose controls |
| RT3 — Contract-bound | Named recipient + purpose + retention + no-onward-sharing terms | Signed agreement/terms and access controls | R5 candidate |
| RT4 — Controlled environment | Restricted enclave/query interface with logging and export controls | Enclave/secure query controls and reviewer evidence | R5 candidate; limited R6 only after separate review |

Trust level is not based only on:
- email domain;
- organization display name;
- prior conversation;
- possession of a share URL;
- provider account name;
- a valid signature without issuer/authority validation.

Recipient trust must be checked at release time and, for continuing access, during the access window.

## 4. Disclosure risk dimensions

Assess each dimension as LOW, MODERATE, HIGH, CRITICAL or UNKNOWN. No universal numeric weights are set.

| Dimension | Questions |
|---|---|
| Data sensitivity | Does the projection reveal personal, security, business or infrastructure-sensitive facts? |
| Identifiability | Are direct identifiers or unique resource IDs present? |
| Linkability | Can fields be joined with public/provider/auxiliary data or previous releases? |
| Rarity | Are there small counts, unique events, rare roles or unusual timestamps? |
| Recipient capability | Can recipient query, combine, reverse-map or further distribute the data? |
| Purpose fit | Is each field necessary for the approved purpose? |
| Exposure surface | Is it a file, chat, link, public site, API or controlled enclave? |
| Retention | How long will recipient retain it and can it be deleted? |
| Onward sharing | Can recipient share with affiliates, subprocessors or public channels? |
| Withdrawal | Can access be revoked and copies/deletion verified? |
| Accuracy impact | Could suppression/coarsening mislead or alter claim meaning? |
| Security posture | Does it reveal exploitable policy, privilege or topology details? |

### 4.1 Risk disposition

- LOW: no sensitive field, low linkability, limited audience, purpose-bound.
- MODERATE: internal metadata or limited infrastructure details with strong access controls.
- HIGH: person/account linkage, security posture, rare operational pattern or sensitive topology.
- CRITICAL: secrets, application/student rows, raw logs with sensitive data, unauthorized identity disclosure or severe re-identification path.
- UNKNOWN: insufficient evidence to assess; treated as BLOCKED for external release.

No numeric score may average away a HIGH/CRITICAL dimension. Use the maximum material risk plus contextual judgment.

## 5. Hard denial conditions

External release must be denied regardless of owner risk acceptance when:
- any D0 secret/token/password/private key/env value/DB credential is present;
- any D1 application/student/lesson/assessment/auth row is present;
- raw logs/artifacts or unredacted screenshots are present without separate approved scope;
- recipient identity/authority is unknown for R5;
- purpose/recipient/field allowlist is absent;
- disclosure review is missing or bound to another digest;
- package/projection is stale, conflicted, altered or rejected;
- a re-identification risk is unresolved at HIGH/CRITICAL;
- public projection contains private resource IDs, exact key names, schema/role names or sensitive security policy;
- link expiry/revocation cannot be enforced for a controlled recipient release;
- legal/privacy approval required by applicable policy is absent;
- recipient terms permit unrestricted onward sharing where the data requires restriction;
- deletion/retention terms are missing or incompatible with owner requirements.

If the risk is UNKNOWN, do not treat it as LOW.

## 6. R4/R5/R6 decision rules

### 6.1 R4 — general user
Allowed content:
- claim family and safe status;
- high-level summary of what was established/not established;
- generalized timeframe;
- safe limitations and next steps.

Exclude:
- private repo/service/project IDs and names;
- branch/workflow/job names;
- environment key names;
- database schema/table/role/policy names;
- exact reviewer/owner identity;
- detailed branch protection, credential or privilege rules;
- small counts/rare timestamps.

### 6.2 R5 — named external partner
Required:
- RT3/RT4 recipient trust;
- exact purpose and recipient identity;
- owner approval;
- privacy/security review;
- field-level projection;
- re-identification assessment;
- retention/deletion and no-onward-sharing terms;
- authenticated access, expiry and access logs;
- withdrawal plan.

The release should use the minimum projection necessary. A recipient may receive exact fields only if the claim cannot be served with aliases/generalization and the field is approved.

### 6.3 R6 — public
Required:
- explicit public release approval;
- independent privacy/security review;
- re-identification assessment;
- no private resource IDs/names;
- no stable cross-release pseudonyms;
- no exact operational timestamps or small counts;
- no security posture details that increase attack surface;
- no owner/reviewer identities unless intentionally public and approved;
- clear scope, limitations and version date.

R6 cannot be authorized by a normal partner agreement. It is a distinct public disclosure decision.

## 7. Recipient terms and ongoing obligations

For R5/R6 where terms apply:
- defined purpose and permitted use;
- no re-identification or linkage attempts;
- no onward sharing except named approved subrecipients;
- no attempts to obtain omitted fields/secrets;
- retention duration and deletion process;
- incident notification and cooperation;
- access-control and audit requirements;
- deletion/return certification;
- restrictions on AI/model training or secondary analytics where applicable;
- contact for withdrawal/rights requests.

A recipient agreement does not convert prohibited data into allowed data. Contractual controls are additional safeguards, not permission to disclose secrets or application rows.

## 8. Risk acceptance boundaries

Residual risk acceptance must:
- identify exact risk/finding IDs;
- bind to projection digest and recipient;
- state business purpose and necessity;
- identify accountable risk owner;
- include expiry/review date;
- document compensating controls;
- be signed by an authority allowed by policy;
- not waive hard denial conditions.

Risk acceptance cannot:
- waive D0/D1 prohibition;
- replace owner identity or resource authority;
- replace disclosure review;
- authorize a broader recipient/audience;
- permit unbounded retention;
- convert UNKNOWN into LOW;
- close G16 when the required review/approval is missing.

## 9. G16 risk decision algorithm

1. Verify canonical package and projection digests.
2. Verify recipient identity/trust tier.
3. Verify exact audience tier and purpose.
4. Classify every field and its sensitivity.
5. Evaluate linkability/quasi-identifier combinations.
6. Check small-count and timestamp disclosure.
7. Evaluate recipient capability, onward sharing and retention.
8. Evaluate access control, expiry, logging and withdrawal.
9. Check hard denial conditions.
10. Obtain owner/privacy/security/legal approvals as applicable.
11. Record residual risk and conditions.
12. Close G16 only for exact projection/recipient/channel/expiry.
13. Re-evaluate if projection, recipient, purpose, audience or access conditions change.

## 10. Proposed findings

- RSK001 — recipient trust tier insufficient.
- RSK002 — audience tier exceeds approval.
- RSK003 — projection contains field unnecessary for purpose.
- RSK004 — linkability/re-identification risk unassessed.
- RSK005 — rare event/small count exposes sensitive fact.
- RSK006 — recipient can onward-share without controls.
- RSK007 — retention/deletion terms missing.
- RSK008 — access cannot be revoked.
- RSK009 — risk acceptance attempts to waive hard denial.
- RSK010 — UNKNOWN risk treated as LOW.
- RSK011 — public release reuses partner approval.
- RSK012 — stable pseudonym enables cross-release linkage.
- RSK013 — recipient identity/role no longer valid.
- RSK014 — disclosure review stale after projection/recipient change.
- RSK015 — public projection reveals infrastructure/security posture.
- RSK016 — release channel lacks access/audit evidence.
- RSK017 — legal/privacy approval required but absent.
- RSK018 — residual risk acceptance lacks expiry/owner.
- RSK019 — withdrawal/deletion capability overclaimed.
- RSK020 — risk scoring averages away a critical dimension.

## 11. Acceptance tests

Future tests only; no fixtures or reports created.

- recipient RT0 cannot receive R5;
- RT1 cannot receive R5 without contract/purpose controls;
- R4 cannot be escalated to R5/R6 without new review;
- public projection with private resource ID is rejected;
- high-risk metadata combination blocks release even if each field appears low sensitivity alone;
- small-count suppression and complementary suppression applied;
- unknown recipient capability blocks release;
- high/critical risk cannot be averaged to low;
- owner risk acceptance cannot waive D0/D1;
- recipient terms and deletion window are required for R5;
- R6 requires separate public approval;
- change in recipient/projection/purpose invalidates G16;
- expired recipient role/approval blocks access;
- no public release is possible from G2 evidence-scope approval alone.

## 12. Open decisions and blockers

1. Calibrate LOW/MODERATE/HIGH/CRITICAL definitions against actual release contexts.
2. Define recipient identity and trust evidence per platform.
3. Define R5 contract/terms template and R6 public review authority.
4. Define small-count thresholds and re-identification testing standard.
5. Define risk acceptance authority and expiry.
6. Define whether G16 is added to master gate registry.
7. No recipient or external release is authorized by this document.

## 13. Current state and change boundary

- Documentation-only disclosure risk and recipient trust framework.
- No recipient, release, report, share link, risk acceptance or external disclosure created.
- No real personal/provider metadata, credential, secret, environment value, database row or log accessed.
- No schema, risk engine, report generator, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Research references

- NIST SP 800-188 — de-identification, release models and re-identification assessment: https://csrc.nist.gov/pubs/sp/800/188/final
- NIST Privacy Framework 1.1 — privacy risk assessment: https://www.nist.gov/privacy-framework/privacy-framework/appendix-d
- NIST SP 800-226 — differential privacy evaluation: https://csrc.nist.gov/pubs/sp/800/226/final
- D-01 Batch 575 disclosure governance: architecture/580-d01-g1a-privacy-review-governance-disclosure-approval-external-sharing-protocol-batch575.md

## 15. Next batch

**Batch 578 — D-01 G1-A G16 Disclosure Gate Dependency Graph, Risk Acceptance State Machine and Release Revocation Semantics.**

- Formalize G16 prerequisites and dependencies with G0–G15 without circularity.
- Define risk acceptance states and which roles may approve each risk class.
- Specify release approval expiry, recipient changes, revocation and post-release incident state.
- Define gate propagation when privacy findings arise after release.
- Documentation-only; no gate engine, report, share or implementation changes.
