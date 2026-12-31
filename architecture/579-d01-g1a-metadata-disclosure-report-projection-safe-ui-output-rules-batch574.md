# D-01 G1-A Metadata Disclosure Review Matrix, Report Projection Contract and Safe UI Output Rules — Batch 574

**Document ID:** MINDLOOM-ARCH-579  
**Research batch:** 574  
**Status:** IN_RESEARCH / DRAFT — audience projection and safe output contract; no report generator or real data  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–578  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch defines how the same canonical evidence is projected differently for owners, independent reviewers, internal operators and general/public audiences.

The central rule is **one exact canonical evidence record, multiple purpose-bound projections**:
- canonical evidence retains exact immutable IDs and claim-critical fields under restricted access;
- owner views may show exact resources within the owner's authority domain;
- reviewer views show exact fields needed to reproduce claims, but no secrets/raw data;
- operator views use aliases and bounded findings;
- general/public reports expose only safe status and high-level outcomes.

A report projection must not modify the canonical evidence or weaken its claim. Aliasing, coarsening and suppression are display transformations only. Exact claim evaluation always uses the restricted canonical record.

No report generator, alias map, real data or UI implementation was created.

## 2. Audience classes

| Audience | Purpose | Default access |
|---|---|---|
| A0 — Evidence custodian | Package integrity, retention, deletion and provenance | Exact canonical metadata; no secret values |
| A1 — Resource owner | Confirm own provider resources and evidence scope | Exact IDs/names within verified authority domain |
| A2 — Independent reviewer | Reproduce claim, permission and privacy checks | Exact claim-critical IDs/fields; no secret values/app rows |
| A3 — Internal operator | Understand gate/finding status and next safe step | Aliased resources, finding codes, bounded diagnostics |
| A4 — General user | Understand high-level result without internal infrastructure details | Summary, safe claim status, no private resource metadata |
| A5 — Public recipient | External publication | Only separately approved de-identified/aggregate projection |

Audience membership is authenticated and purpose-bound. A reviewer is not automatically an owner; an operator is not automatically a reviewer; a public recipient receives no canonical package access.

## 3. Projection layers

### 3.1 Canonical evidence layer
- exact provider/resource IDs;
- exact commit/tree/blob digests;
- exact timestamps/intervals;
- exact field availability and limitations;
- exact permission atoms and claim/gate references;
- exact owner/reviewer artifacts;
- no secret values, app rows, raw logs or prohibited content.

### 3.2 Restricted reviewer projection
- exact claim-critical identifiers;
- source method and API version;
- exact evidence digests;
- exact counts/page receipts where needed;
- field-level visibility and completeness;
- sanitized role/grant/policy metadata;
- no credential values, raw logs, environment values or application rows;
- exact principal/reviewer identity only where required to verify authority.

### 3.3 Owner projection
- exact resources bound to the owner;
- exact source/export status and limitations;
- key names only if the owner supplied the sanitized export and the viewer is authorized;
- exact gate and approval status;
- no secrets or application rows;
- no resources outside the owner confirmation.

### 3.4 Operator projection
- scoped aliases;
- gate state and finding codes;
- safe field paths;
- no raw provider payload;
- no principal email/display name;
- no key names unless required for an approved remediation and authorized.

### 3.5 General/public projection
- high-level claim family/status;
- safe summary of what was/was not established;
- generalized date range if relevant;
- no private repository/service/project IDs;
- no branch names, workflow/job names, env key names, schema/role names, reviewer identities or detailed security rules;
- no small counts or rare combinations that enable inference.

## 4. Field-level disclosure matrix

| Field | Canonical evidence | Owner view | Reviewer view | Operator/general/public |
|---|---|---|---|---|
| Repository ID | Exact | Exact if confirmed | Exact if claim needs | Alias/omit |
| Repository full_name | Exact | Exact | Exact if source linkage requires | Alias/omit |
| Branch/ref | Exact | Exact | Exact for source claim | Generalize/omit |
| Commit/tree/blob SHA | Exact | Exact | Exact for integrity | Short digest only if needed; otherwise omit |
| Workflow/job names | Exact | Exact | Exact for CI claim | Generalize |
| Workflow run ID/attempt | Exact | Exact | Exact for CI claim | Alias/status only |
| CI/deploy timestamps | Exact | Exact | Exact for freshness | Coarsened interval |
| Render workspace/service IDs | Exact | Exact | Exact for linkage | Alias |
| Service name/region/runtime/plan | Exact | Exact | Exact if claim needs | Generalize/omit |
| Environment key names | Exact sanitized list | Exact within resource authority | Exact only for RND-006/007 | Omit or aggregate |
| Environment values | Prohibited | Prohibited | Prohibited | Prohibited |
| Environment group IDs | Exact | Exact | Exact if claim needs | Alias |
| Supabase project_ref | Exact | Exact | Exact for DB linkage | Alias |
| Schema/table/function names | Exact allowlist | Exact if owner needs | Exact for DB claim | Generalize/omit |
| Role/grant names | Exact restricted | Exact if owner needs | Exact for security claim | Summarize by risk |
| RLS/policy details | Exact restricted | Exact | Exact for security review | High-level only |
| Principal ID | Exact issuer-scoped | Exact if authority check | Exact if signature/role check | Pseudonym |
| Email/display name | Omit unless necessary | Only if owner UI needs | Omit unless identity proof requires | Prohibited |
| Reviewer identity | Exact signed receipt | Role/alias | Exact for independence check | Role/alias |
| Object/item counts | Exact restricted | Exact if completeness needed | Exact if claim needs | Suppress small/rare counts |
| Finding code | Exact | Exact | Exact | Safe subset only |
| Raw error text | Prohibited | Prohibited | Prohibited | Prohibited |
| Secret-derived digest | Prohibited | Prohibited | Prohibited | Prohibited |

## 5. Report projection contract

Every projection has:
- projection_id;
- source_package_id and digest;
- audience_class;
- purpose;
- projection_policy_id/version;
- authorized principal/role;
- field allowlist;
- field transformations (alias/coarsen/suppress/generalize);
- suppressed field list and reasons;
- residual privacy risk;
- created_at and expires_at;
- projection digest;
- reviewer/owner approval if required.

Rules:
- projection is deterministic for the same package/policy/audience and scoped alias key;
- alias keys are not reused across unrelated packages unless explicit linkage is required;
- exact canonical source remains unchanged;
- missing fields are not fabricated;
- suppressed fields are not represented as empty;
- report claims never exceed canonical claim status;
- report must retain limitations and PARTIAL/NOT_EVALUATED state.

## 6. Alias and tokenization rules

### 6.1 Alias format
- use stable case-local labels such as REPO-01, SERVICE-02, PROJECT-01, PRINCIPAL-01;
- aliases are unique only within one projection scope;
- do not encode real names, IDs, regions or role values into aliases;
- no alias is a security boundary without access control.

### 6.2 Mapping store
- store alias→canonical ID mapping separately from report;
- encrypt at rest;
- restrict to owner/evidence custodian and authorized reviewer;
- audit every lookup/export;
- delete mapping when projection retention expires unless legal/audit purpose requires retention.

### 6.3 Pseudonym limitations
- alias/pseudonym does not make metadata anonymous;
- stable pseudonyms enable linkability;
- plain hashes of low-entropy IDs are prohibited;
- per-purpose keyed aliases are preferred where cross-package matching is unnecessary;
- exact provider IDs remain in restricted canonical evidence.

## 7. Counts, timestamps and aggregation

### 7.1 Counts
- exact counts remain in restricted evidence when needed for pagination/completeness;
- general output suppresses small/rare counts according to an owner-approved threshold;
- do not release overlapping totals that allow subtraction/differencing;
- if no threshold exists, omit count from general output;
- never alter exact canonical counts to make a report look safer.

### 7.2 Timestamps
- exact timestamps remain in canonical evidence for freshness/order;
- reviewer sees exact timestamps where needed;
- operator/general report uses date or bounded interval;
- do not round timestamps in signed evidence;
- do not publish exact approval/reviewer/action times unless necessary.

### 7.3 Aggregation
- aggregation must preserve the proposition being reported;
- aggregation that merges different provider scopes or hides a conflict is prohibited;
- no synthetic/noisy values in exact claim reports;
- differential privacy applies only to separate aggregate analytics, not source evidence.

## 8. Safe UI and chat output rules

### 8.1 Provider text is untrusted
- provider names, branch names, workflow names, resource descriptions, errors and database object names are untrusted input;
- render as text, not executable HTML/Markdown;
- escape control characters and bidirectional override characters where relevant;
- never interpolate provider text into HTML, shell commands, SQL or URLs;
- do not create clickable links to secret-bearing dashboard pages or raw API responses.

### 8.2 Findings and errors
- display finding code and safe field path;
- do not display matched secret values, raw logs, SQL text, credentials or full error bodies;
- do not echo key names in broad reports;
- include a safe remediation summary only if it does not reveal private topology;
- suppress stack traces and internal filesystem paths from general output.

### 8.3 Status labels
- distinguish SUPPORTED, PARTIALLY_SUPPORTED, NOT_EVALUATED, STALE, CONFLICT and REFUTED;
- never show NOT_EVALUATED as "no issue" or empty;
- never show PARTIAL as success;
- gate CLOSED only if mandatory claim prerequisites pass;
- report projection cannot promote a claim or gate.

### 8.4 Downloads and sharing
- package download is authenticated, purpose-bound and time-limited;
- no public links by default;
- links do not expose provider tokens or direct secret-bearing dashboards;
- access revocation and expiry are checked at download time;
- download/access events are audited.

## 9. Projection validation and privacy review

Before projection release:
1. verify audience identity/role and purpose;
2. verify exact package digest and claim status;
3. apply allowlist and transformations;
4. scan for prohibited fields/secrets/raw logs/application rows;
5. check re-identification risk from quasi-identifiers and small counts;
6. verify aliases are scoped and mapping store is separate;
7. confirm report does not expose exact private provider IDs/names;
8. ensure timestamps/counts are appropriately coarsened/suppressed;
9. verify findings/errors are safe;
10. compute projection digest;
11. obtain owner/privacy approval for A4/A5 where required;
12. record projection receipt.

If privacy review fails, do not publish the projection. Keep the canonical evidence package unchanged.

## 10. Projection failure cases

| Case | Expected result |
|---|---|
| General report contains private repository ID | REJECT projection |
| Owner sees resource outside owner confirmation | REJECT |
| Reviewer sees secret value or raw log | SECURITY INCIDENT |
| Operator report includes env key name without need | REJECT projection |
| Public report includes small count/rare combination | SUPPRESS/REJECT |
| Alias map embedded in report | REJECT |
| Projection status stronger than canonical claim | REJECT |
| Exact timestamp rounded inside canonical evidence | INTEGRITY FAILURE |
| Provider-controlled string rendered as HTML | SECURITY FAILURE |
| Finding includes secret/error body | SECURITY INCIDENT |
| Download link remains usable after expiry | ACCESS CONTROL FAILURE |
| Unknown field bypasses allowlist | REJECT |

## 11. Proposed findings

- OUT001 — audience identity/role not verified.
- OUT002 — projection exposes private immutable resource ID/name.
- OUT003 — projection includes environment key name outside authorized audience.
- OUT004 — projection includes secret/application/log content.
- OUT005 — small count or quasi-identifier combination disclosed.
- OUT006 — alias map exposed or alias reused across unrelated scopes.
- OUT007 — projection claim status exceeds canonical claim status.
- OUT008 — provider text rendered as executable markup.
- OUT009 — error/stack trace exposes internal or sensitive content.
- OUT010 — timestamp/count transformation applied to canonical evidence.
- OUT011 — public report includes private workflow/schema/role details.
- OUT012 — projection download not purpose-bound/expired.
- OUT013 — reviewer/owner identity over-disclosed.
- OUT014 — suppressed field represented as empty or absent.
- OUT015 — projection not bound to source package/policy digest.
- OUT016 — report release bypassed privacy review.

## 12. Acceptance tests

Future tests only; no tests or fixtures created.

- canonical evidence remains byte-identical after report projection;
- same package/policy/audience yields deterministic projection;
- different package uses different aliases unless approved linkage;
- owner sees only confirmed resources;
- reviewer sees exact claim-critical fields but no secret values;
- general/public output uses aliases and omits private names/IDs;
- small counts and complementary totals are suppressed;
- exact timestamps remain in canonical evidence and are coarsened only in report;
- unknown provider strings are rendered as escaped text;
- raw error body/stack trace never appears in general output;
- projection status never promotes claim/gate status;
- expired download token is denied;
- alias map is never embedded in projection;
- projection digest binds source package and policy version.

## 13. Open decisions and blockers

1. Final audience role mapping and authentication.
2. Exact owner/reviewer/operator/general/public projection templates.
3. Small-count suppression threshold and complementary suppression policy.
4. Alias format and key-management approach.
5. Field-level classification of service names, key names, schema names and branch names.
6. UI/chat rendering implementation and security review.
7. Download link TTL and audit policy.
8. No report generation, public sharing or external disclosure is authorized by this document.

## 14. Current state and change boundary

- Documentation-only audience projection and safe output contract.
- No report generator, alias map, pseudonym key, real data or external projection created.
- No provider account/resource, credential, environment key/value, database object/row, log or personal data accessed.
- No schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Research references

- NIST SP 800-188 — De-Identifying Government Datasets: Techniques and Governance: https://csrc.nist.gov/pubs/sp/800/188/final
- NIST SP 800-226 — Guidelines for Evaluating Differential Privacy Guarantees: https://csrc.nist.gov/pubs/sp/800/226/final
- D-01 Batch 573 privacy threat model: architecture/578-d01-g1a-privacy-threat-model-reidentification-metadata-exposure-review-batch573.md
- D-01 Batch 572 retention schedule and deletion proof: architecture/577-d01-g1a-retention-schedule-decision-matrix-legal-hold-deletion-proof-requirements-batch572.md

## 16. Next batch

**Batch 575 — D-01 G1-A Privacy Review Governance, Disclosure Approval and External Sharing Decision Protocol.**

- Define privacy review authority, independent disclosure review and external sharing approval.
- Specify public/internal/owner/reviewer release tiers and exact approval evidence.
- Define re-identification incident response and withdrawal of a released projection.
- Ensure external disclosure cannot be inferred from owner evidence-scope approval.
- Documentation-only; no report, external share, real data or implementation changes.
