# D-01 G1-A Privacy Threat Model, Re-Identification Risk and Metadata Exposure Review — Batch 573

**Document ID:** MINDLOOM-ARCH-578  
**Research batch:** 573  
**Status:** IN_RESEARCH / DRAFT — metadata privacy risk review; no real personal data or provider access  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–577  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch assesses privacy risks created by metadata that appears non-secret but can reveal identity, infrastructure, security posture, activity patterns or sensitive business context.

The main findings:
- Repository/workspace/project IDs, branch names, commit SHAs, service names, deployment timestamps, workflow/job names, environment key names, database object names and role memberships can be linkable and sensitive.
- Removing direct identifiers does not make a dataset anonymous. Combinations of quasi-identifiers can re-identify a resource or person when joined with public or auxiliary data.
- Plain hashes of low-entropy identifiers are vulnerable to guessing and should not be used as pseudonyms.
- Pseudonymization reduces exposure only when mapping keys are protected and linkage scope is controlled; stable pseudonyms can themselves create cross-package tracking.
- Exact immutable IDs remain necessary inside restricted evidence to support source integrity and provider linkage. General reports should use scoped aliases.
- Small counts, rare role combinations and timestamps can disclose sensitive operational facts; aggregation thresholds must be owner-approved.
- Differential privacy is not appropriate for exact provider-state claims. It may be used only for a separate aggregate reporting purpose with a defined privacy budget and no claim of exact underlying counts.

No real personal data, provider metadata or user records were accessed.

## 2. Privacy risk scope

The review covers:
- direct identifiers: human principal IDs, email addresses, provider user IDs where person-linked;
- quasi-identifiers: timestamps, role combinations, branch names, resource names, regions, service types, run IDs and rare event sequences;
- infrastructure metadata: repository, workspace, project, service, group, database, schema, table, function and policy names;
- configuration metadata: environment key names, deployment topology, runtime and plan/region;
- security metadata: grants, memberships, RLS flags, branch rules, bypass actors and credential scopes;
- operational history: CI outcomes, deploy events, migration versions, failure/recovery events;
- derived metadata: digests, aliases, counts, fingerprints and cross-provider linkage IDs.

The privacy model is not limited to personal data. Non-public infrastructure/security metadata can create confidentiality, safety and business risks even where no natural person is identified.

## 3. Metadata exposure threat register

| Threat ID | Metadata | Exposure/inference | Impact |
|---|---|---|---|
| PRIV01 | Repository full_name/branch | Reveals organization/product/project and active development branch | Business/security disclosure |
| PRIV02 | Commit/tree/blob SHA | Links evidence to public/private source history | Source linkage and correlation |
| PRIV03 | Workflow/job names | Reveals test coverage, deployment process and internal architecture | Attack-surface inference |
| PRIV04 | CI/deploy timestamps | Reveals work schedules, incident timing and release cadence | Behavioral inference |
| PRIV05 | Service/workspace names | Reveals product components, environments and ownership | Infrastructure mapping |
| PRIV06 | Region/runtime/plan | Reveals hosting topology and resource constraints | Targeting/business disclosure |
| PRIV07 | Environment key names | Reveals vendors, databases, integrations, auth systems and secret purpose | Infrastructure and secret-purpose disclosure |
| PRIV08 | Environment group names/linkage | Reveals shared services and production dependencies | Topology disclosure |
| PRIV09 | Supabase project_ref | Enables cross-reference to project endpoints and public metadata | Project linkage |
| PRIV10 | Schema/table/function names | Reveals domain model, student/assessment/auth systems and security controls | Sensitive business/education context |
| PRIV11 | Role/grant membership | Reveals privilege structure and potential weak points | Security posture disclosure |
| PRIV12 | RLS/policy names/commands | Reveals authorization design and policy gaps | Security posture disclosure |
| PRIV13 | Small object/job/user counts | May identify a person or rare activity | Inference/disclosure |
| PRIV14 | Principal IDs/emails | Directly link activity to people/accounts | Personal data exposure |
| PRIV15 | Rare role + timestamp + service combination | Re-identifies operator or environment through auxiliary data | Linkability |
| PRIV16 | Stable pseudonym across packages | Enables longitudinal tracking/cross-source linkage | Re-identification |
| PRIV17 | Unsalted/ordinary hash of IDs | Dictionary/brute-force recovery of predictable identifiers | Re-identification |
| PRIV18 | Error/finding detail | Reveals resource names, paths, SQL, secret patterns or internal state | Information leakage |
| PRIV19 | Package digest/size/timing | Correlates package to public commit/release or operator activity | Metadata linkage |
| PRIV20 | Reviewer identity/decision | Reveals who reviewed/approved a sensitive operation | Personal/organizational disclosure |
| PRIV21 | Backup/deletion metadata | Reveals retention and storage architecture | Operational disclosure |
| PRIV22 | Export completeness gaps | Reveals which controls/data are inaccessible | Security posture disclosure |

## 4. Privacy classification and handling

| Class | Description | Examples | Handling |
|---|---|---|---|
| P0 | Public, independently confirmed | public repository name/default branch | May be displayed if relevant; still scope-limited |
| P1 | Internal operational metadata | workflow names, deploy IDs, service runtime | Restricted package; alias in general reports |
| P2 | Sensitive infrastructure/security metadata | env key names, DB object names, grants, branch rules | Need-to-know only; encrypted; purpose-bound |
| P3 | Person/account-linked metadata | principal IDs, reviewer identity, membership/timestamps | Pseudonymize in reports; restrict mapping |
| P4 | Prohibited sensitive content | secret values, application/student rows, raw logs with PII | Never collect/transfer; quarantine if received |

Classification is field- and context-dependent. A public repository name may become P1/P2 when joined with a private service ID, production timestamp and security configuration.

## 5. Re-identification and linkage model

### 5.1 Quasi-identifier combinations
The risk assessor must evaluate combinations such as:
- provider + resource ID + timestamp;
- service name + region + runtime + deploy time;
- workflow name + job duration + branch + commit;
- environment key name + linked group + service;
- database schema/table name + role + policy command;
- reviewer role + approval timestamp + action type.

No single field needs to be a direct identifier for a combination to become identifying.

### 5.2 Auxiliary data sources
The privacy review should consider whether a motivated recipient could join the export with:
- public GitHub repository/commit/workflow information;
- public service/project naming conventions;
- status pages/release announcements;
- public package metadata;
- provider documentation or public project endpoints;
- known team schedules or organizational role lists;
- prior evidence packages.

The reviewer must not access unrelated private accounts or real student/person datasets to perform this assessment.

### 5.3 Re-identification test
For each external/reporting projection:
1. define the recipient and purpose;
2. list all released fields;
3. identify plausible auxiliary datasets;
4. test uniqueness/linkability of the released combinations;
5. assess whether aliases remain stable across packages;
6. remove/generalize fields or restrict access;
7. record residual risk and reviewer decision.

A successful motivated-intruder test cannot prove zero re-identification risk. It identifies plausible attack paths and informs controls.

## 6. Pseudonymization and identifier handling

### 6.1 Restricted canonical evidence
Exact immutable IDs remain in the encrypted, access-controlled evidence package when necessary for:
- source blob/commit integrity;
- provider resource identity;
- cross-provider linkage;
- reviewer reproduction;
- action/preflight target binding.

Access is limited to owner, authorized collector and independent reviewer roles as required.

### 6.2 General reports and UI
Use scoped aliases:
- repository → REPO-<case-local alias>;
- workspace/service → WORKSPACE-<case alias>/SERVICE-<case alias>;
- project → PROJECT-<case alias>;
- principal → PRINCIPAL-<case alias>;
- reviewer → REVIEWER-<case alias>.

Aliases must be generated per package or approved purpose, not globally stable by default. The mapping table is stored separately under stricter access control.

### 6.3 Pseudonym generation
- Do not use plain SHA-256 of predictable provider IDs, email addresses, names or key names as a pseudonym.
- If deterministic joins are required, use a keyed pseudonym function with a protected key and explicit domain separation.
- Use per-purpose/per-package keys where cross-package linkage is not required.
- Keep mapping keys separate from evidence package storage.
- Rotate keys according to an approved policy; key loss/replacement changes pseudonym mapping and must not alter canonical resource identity.
- Pseudonymized data is still potentially personal/linkable data; do not call it anonymous.

### 6.4 No pseudonymization of exact evidence fields
Do not replace exact source IDs inside signed canonical evidence records where doing so would break:
- provider API verification;
- source object integrity;
- claim entailment;
- cross-provider linkage;
- action target binding.

Instead, use a restricted canonical record plus a separately generated report projection.

## 7. Field-level minimization matrix

| Field family | Canonical evidence | General report | Notes |
|---|---|---|---|
| Repository ID/full_name | Exact if required | Alias; name only if public/relevant | Branch/ref is mutable context |
| Commit/tree/blob SHA | Exact | Short digest/alias if needed | Exact digest may link public code |
| Workflow/job name | Exact only for CI claim | Generalized label | Avoid internal task names |
| Run/deploy timestamps | Exact for freshness | Rounded/coarsened interval | Preserve raw time only in restricted record |
| Service/workspace ID | Exact | Alias | Do not disclose internal names unnecessarily |
| Region/runtime/plan | Exact if claim requires | Generalize | May expose topology/cost |
| Env key names | Exact owner export if required | Omit or aggregate | P2 sensitive metadata |
| Env values | Prohibited | Prohibited | No value/hash/prefix/suffix/length |
| DB project_ref | Exact | Alias | No project secret |
| Schema/table/function names | Exact allowlist | Generalize/alias | Avoid revealing student/auth domains |
| Role names/grants | Exact in restricted security record | Summarize by risk | Do not reveal principal details |
| Principal ID | Exact issuer-scoped ID | Pseudonym | Email/display name omitted |
| Reviewer identity | Exact in signed review receipt | Role/alias | Need-to-know |
| Counts | Exact only if claim requires | Suppress/aggregate small counts | Threshold owner-approved |
| Error/finding | Safe code/path | Finding code only | Never include matched sensitive value |

## 8. Small-count and aggregation disclosure

Counts can reveal sensitive facts when the population is small or a rare event is unique.

Rules:
- do not publish counts below an owner-approved minimum group size;
- do not infer or set a universal k threshold in this document;
- where counts are necessary for exact completeness claims, retain them in restricted evidence and suppress them in general reports;
- do not release complementary totals that allow a suppressed count to be calculated by subtraction;
- avoid repeated overlapping queries that allow differencing attacks;
- retain exact counts only for authorized reviewer validation;
- if no threshold is approved, omit aggregate counts from general outputs.

Differential privacy:
- not used for exact source/configuration/evidence claims;
- may be considered for separate aggregate analytics only with a defined privacy unit, contribution bounds, privacy budget, composition accounting and utility assessment;
- noise must never be added to exact provider resource IDs, permission manifests, migration versions or claim evidence.

## 9. Metadata privacy by provider

### 9.1 GitHub
- Exact repo/commit/workflow IDs stay in restricted evidence.
- General reports alias private repository names and branches.
- Workflow/job names are generalized unless necessary to explain a claim.
- CI/deploy timestamps are coarsened in reports.
- Branch policy and bypass actor details are restricted security metadata.
- Do not export raw logs/artifacts or secret/variable metadata.
- Public repository data may still be sensitive when correlated with private deployment information.

### 9.2 Render
- Workspace/service/group names and IDs are restricted infrastructure metadata.
- Environment key names are P2 and only collected under owner-sanitized export.
- Do not display key names in broad reports; use counts or aliases if the exact name is not necessary.
- Region/runtime/plan may reveal topology/cost and should be generalized externally.
- No environment values, secret-file content, Postgres credentials or raw logs.

### 9.3 Supabase/PostgreSQL
- Project refs, schema/table/function/role names and RLS policy names are restricted metadata.
- Avoid exporting function bodies, policy expressions, comments or SQL text unless separately reviewed.
- No application/auth/student/lesson rows.
- Role memberships and grants are security-sensitive; general reports summarize risk rather than list individual principal grants.
- Schema object counts may reveal business activity; exact counts stay restricted.

## 10. Privacy risk scoring

Proposed review dimensions (no automatic numerical score until calibrated):
- identifiability/linkability;
- sensitivity of the inferred fact;
- rarity/uniqueness;
- auxiliary data availability;
- recipient capability/access;
- aggregation size;
- exposure surface (chat, file, logs, connector, public link);
- retention duration;
- reversibility of pseudonymization;
- consequence if re-identified.

Disposition:
- LOW: limited metadata, low linkability, access-controlled;
- MODERATE: identifiable infrastructure or operational pattern;
- HIGH: person/account linkage, sensitive security posture or rare combination;
- CRITICAL: secret, application/student data or unauthorized re-identification path.

P4 prohibited data remains prohibited regardless of score.

## 11. Proposed findings

- PRVY001 — direct identifier disclosed without claim need.
- PRVY002 — quasi-identifier combination enables re-identification.
- PRVY003 — stable pseudonym enables cross-package tracking.
- PRVY004 — plain hash of low-entropy identifier used as pseudonym.
- PRVY005 — alias mapping key stored with pseudonymized data.
- PRVY006 — public report includes private resource ID/name.
- PRVY007 — env key names disclosed beyond authorized reviewer.
- PRVY008 — database object/role names disclose sensitive domain.
- PRVY009 — small count or complementary total reveals sensitive information.
- PRVY010 — timestamps too precise for reporting purpose.
- PRVY011 — reviewer identity or membership exposed unnecessarily.
- PRVY012 — error/finding includes sensitive value or raw SQL.
- PRVY013 — pseudonymized data incorrectly called anonymous.
- PRVY014 — exact canonical evidence replaced with alias and integrity broken.
- PRVY015 — privacy transformation alters claim truth/accuracy.
- PRVY016 — differential privacy/noise used for exact evidence.
- PRVY017 — re-identification review omitted for external projection.
- PRVY018 — data retained after purpose/authority ends.

## 12. Acceptance tests

Future tests only; no tests or fixtures created.

- general report contains aliases rather than private immutable IDs;
- restricted canonical package retains exact IDs where required;
- alias map is stored separately and access-controlled;
- plain SHA-256 of low-entropy IDs is rejected as pseudonym;
- per-purpose keyed pseudonym prevents cross-package join unless explicitly authorized;
- stable aliases across packages are detected as linkability;
- small counts suppressed in general output without affecting restricted completeness evidence;
- complementary totals cannot reveal suppressed values;
- timestamps coarsened in reports while exact canonical timestamps remain restricted;
- Render key names not exposed to unauthorized reviewer;
- DB schema/role names generalized in external reports;
- no logs, values, application rows or secrets in any projection;
- pseudonymization is not labelled anonymization;
- exact source IDs remain bound to signed canonical evidence;
- re-identification risk review required before external sharing.

## 13. Open decisions and blockers

1. Define recipient classes and external/internal report formats.
2. Define field-specific privacy classification and access roles.
3. Set minimum aggregation threshold based on risk; no universal value assumed.
4. Select pseudonym generation/key management and per-package linkage policy.
5. Determine whether resource names/IDs may appear in user-facing reports.
6. Define re-identification review process and independent reviewer.
7. Define whether aggregate analytics needs differential privacy; not part of exact evidence path.
8. No real data or external sharing is authorized by this document.

## 14. Current state and change boundary

- Documentation-only metadata privacy threat model and minimization review.
- No real personal data, provider metadata, environment key, database object, account, credential or user record accessed.
- No pseudonym key, alias map, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment created/changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Research references

- NIST SP 800-188 — De-Identifying Government Datasets: Techniques and Governance: https://csrc.nist.gov/pubs/sp/800/188/final
- NIST SP 800-188 re-identification and pseudonymization risks: https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-188.pdf
- NIST Privacy Framework 1.1 — privacy risk assessment: https://www.nist.gov/privacy-framework/privacy-framework/appendix-d
- NIST SP 800-226 — Guidelines for Evaluating Differential Privacy Guarantees: https://csrc.nist.gov/pubs/sp/800/226/final
- D-01 Batch 571 retention/privacy lifecycle: architecture/576-d01-g1a-export-retention-quarantine-deletion-data-minimization-privacy-lifecycle-batch571.md

## 16. Next batch

**Batch 574 — D-01 G1-A Metadata Disclosure Review Matrix, Report Projection Contract and Safe UI Output Rules.**

- Convert privacy risks into a field-by-field report projection policy for owner, reviewer and general user audiences.
- Define exact aliasing, redaction, count suppression and timestamp coarsening rules.
- Specify safe chat/report output and prohibited disclosure patterns.
- Ensure canonical evidence remains exact while external projections are minimized.
- Documentation-only; no report generator, real data or implementation changes.
