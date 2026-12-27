# D-14 Approval Boundary Audit: Architecture Freeze, Implementation, Merge and Deployment as Separate Authorizations — Batch 314

**Document ID:** MINDLOOM-ARCH-319  
**Research batch:** 314  
**Status:** IN_RESEARCH / DRAFT — governance audit; no approval or repository setting changed  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 238, 266, 304–318

---

## 1. Executive result

D-14's separate-approval rule is necessary and must be enforced as a hard governance boundary.

The user's repeated "allow/next" instructions in this research sequence authorize continued research and documentation on the documentation branch. They do not approve:
- D-01–D-14 product/architecture choices;
- architecture freeze;
- source implementation;
- dependency changes;
- test/CI workflow changes;
- secrets/OIDC permissions;
- pull request merge;
- database migration;
- Render/Vercel deployment.

Current repository state adds a concrete reason to preserve this separation:
- GitHub API reports main.protected=false;
- repository rulesets endpoint returned an empty list;
- branch-protection details endpoint returned 403, but the branch endpoint's protected field is false;
- Render auto-deploy configuration is external and unverified;
- the repository has no deployment job in the two inspected workflows.

A merge to main may have external deployment consequences depending on Render/Vercel account settings. Therefore a merge must never be treated as a harmless documentation action.

**D-14 conclusion:** separate approvals must bind to exact artifacts, commits, paths, environments and actions. D-14 remains PENDING; no implementation, merge or deployment is authorized.

## 2. Canonical owner decision evidence

Document 238 records the D-14 default:
- architecture approval;
- implementation authorization;
- merge authorization;
- deployment authorization;
are separate explicit approvals.

The decision pack states that architecture approval may authorize architecture freeze and a narrowly scoped PR0 report-only implementation plan, but it does not authorize learner-facing routing changes, API changes, handlers, dependencies, database migrations, production secrets, merge or deployment.

Document 304 and 305 repeat the same separation.

This batch does not modify the canonical owner register and does not infer an approval.

## 3. Current repository trust state

Main branch:
- commit: 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- GitHub branch API field protected: false.

Repository rulesets endpoint:
- returned an empty list.

Branch protection details endpoint:
- returned 403 Resource not accessible by integration.
- This endpoint failure alone is not evidence of protection; the branch endpoint explicitly reports protected=false.

Workflows:
- mindloom-tests.yml and engine-dependency-audit.yml have read-only repository permissions;
- neither is a deployment workflow;
- the manual live benchmark uses GROQ_API_KEY without an explicit main-ref/protected-environment guard in the inspected YAML (Batch 313).

External deployment:
- Render service is declared in render.yaml;
- actual auto-deploy branch, deploy hook, environment approvals and service settings are not visible in the repository;
- Vercel deployment settings are also not verified.

Implication: GitHub-side branch protection cannot currently be relied upon as the sole approval control, and external deployment behavior must be verified before any merge to main.

## 4. Approval stages and non-transitive authority

| Stage | Required approval | What it permits | What it does not permit |
|---|---|---|---|
| R — Research/documentation | explicit research permission | read-only source audit and architecture docs on docs branch | source code, CI, merge, deploy |
| A — Architecture freeze | owner approves named D decisions | freeze approved architecture scope and prepare an implementation plan | implementation unless separately authorized |
| I — Implementation | exact file/action scope approved | modify only approved files; add approved tests/schemas; run approved validation | expand scope, change runtime behavior outside scope, merge/deploy |
| C — CI/workflow/security | explicit workflow/permission approval | modify named workflow, permissions, environments, secrets policy | grant broader permissions or production release |
| P — Pull request creation/review | explicit PR scope approval | open/update named PR and collect CI/review evidence | merge |
| M — Merge | exact PR/head SHA/base branch approved | merge the reviewed commit into the named base branch | deploy unless separately approved |
| D — Deployment | exact commit/environment/rollout stage approved | deploy named commit to named environment under stated rollback plan | expand cohort or promote further without approval |
| DB — Database migration | separate migration approval | apply the named migration under backup/rollback plan | unrelated schema/data changes |
| S — Secrets/OIDC | separate security approval | grant exact secret/environment/token permission | reuse for untrusted PRs or other workflows |

No stage inherits permissions from a prior stage unless the owner explicitly states the exact combined scope. Default is non-transitive.

## 5. Required approval record schema

Every approval record should contain:

- approval_id;
- action_stage (A/I/C/P/M/D/DB/S);
- repository_full_name;
- base_branch and working_branch;
- exact head_commit_sha;
- exact PR number and head SHA, where applicable;
- exact file/path allowlist;
- permitted operations (read/create/update/delete/run/merge/deploy/migrate);
- allowed dependency changes and versions;
- allowed test/CI commands;
- secret and OIDC permission scope;
- target environment and service;
- rollout stage/cohort/duration;
- data impact and migration ID;
- expected diff/result;
- rollback/kill-switch procedure;
- approval rationale;
- approver identity and timestamp;
- expiry/revocation condition.

Approval must be rejected if the source commit, PR head, file scope, target environment or action differs from the recorded approval.

## 6. Commit and PR binding

### Implementation
- create a dedicated implementation branch only after A and I approvals;
- start from an exact main SHA;
- record baseline tree SHA;
- do not reuse the documentation branch for code implementation;
- restrict changes to approved path allowlist;
- if a new file/dependency/workflow is needed, pause and request scope expansion.

### PR
- PR description lists exact files, behavior, tests, dependencies, security implications and rollback;
- CI evidence is tied to the PR head SHA;
- approval does not carry forward if new commits materially change the approved diff;
- a review of one commit is not approval of a later unreviewed head SHA.

### Merge
- require separate M approval referencing exact PR number, head SHA and base branch;
- verify CI status and branch protection at merge time;
- check external auto-deploy settings before merge;
- if merge may trigger deployment, require D approval first or disable/hold auto-deploy through an approved control;
- do not assume a docs-only PR is harmless if it merges to a branch configured for automatic deployment.

## 7. Deployment binding

A deployment approval must specify:
- exact commit SHA;
- exact service/project;
- environment (staging/production);
- rollout stage and cohort;
- expected version/build identifier;
- smoke tests and health checks;
- data migration dependency;
- monitoring window;
- rollback target and operator;
- kill-switch behavior;
- whether background jobs/workers must be drained or restarted.

A deployment approval for staging does not authorize production. A canary approval does not authorize full rollout. A successful deployment does not authorize further promotion.

## 8. Database and data approvals

Database changes require a separate DB approval because:
- schema/data changes can be irreversible or difficult to roll back;
- guest/authenticated access and lesson history persistence must remain intact;
- migration ordering and backup state matter;
- application code and schema rollout may need expand/contract sequencing.

Any migration approval must bind to:
- migration filename/hash;
- expected schema before/after;
- data transformation and backfill;
- backup/restore plan;
- compatibility window;
- rollback or forward-fix plan;
- environment and maintenance window.

No database migration is authorized by architecture research approval.

## 9. Secrets, CI and OIDC approval

- PR report-only parser jobs should run without secrets and with read-only repository permissions.
- Untrusted PR jobs must not receive OIDC id-token: write.
- Live benchmark secrets must be restricted to trusted refs/environments and protected reviewers.
- Workflow permission changes require separate C approval.
- Environment secrets must not be available to arbitrary manual dispatch refs.
- Artifact attestation is provenance metadata, not correctness evidence and not a substitute for source review.
- Any attestation workflow must bind exact workflow identity, source SHA, builder identity and artifact digest.

## 10. "Allow" semantics for ongoing research

For this project, the phrase "allow and next" in the current research workflow is interpreted narrowly:
- continue read-only repository inspection;
- create/update architecture research documents on docs/mindloom-architecture-plan;
- update architecture/00-architecture-plan.md and architecture/README.md;
- verify the documentation artifacts.

It does not authorize:
- application source edits;
- test or fixture creation;
- dependency changes;
- GitHub Actions workflow changes;
- branch protection changes;
- secrets or OIDC permission changes;
- pull request creation/merge;
- database migration;
- Render/Vercel deployment.

This explicit interpretation prevents research continuation from accidentally becoming implementation or production permission.

## 11. Current approval ledger

| Stage | Status |
|---|---|
| R — research/documentation | permitted within current docs-only scope |
| A — architecture freeze | NOT APPROVED; D-01–D-14 pending |
| I — implementation | NOT AUTHORIZED |
| C — CI/workflow/security changes | NOT AUTHORIZED |
| P — PR creation for implementation | NOT AUTHORIZED |
| M — merge | NOT AUTHORIZED |
| D — deployment | NOT AUTHORIZED |
| DB — database migration | NOT AUTHORIZED |
| S — secrets/OIDC permission changes | NOT AUTHORIZED |

## 12. Findings

- GOV001 — research permission is not architecture approval.
- GOV002 — architecture approval is not implementation authorization.
- GOV003 — implementation authorization is not merge authorization.
- GOV004 — merge authorization is not deployment authorization.
- GOV005 — database migrations require separate approval.
- GOV006 — secrets/OIDC permissions require separate security approval.
- GOV007 — main branch API reports protected=false and repository rulesets endpoint is empty.
- GOV008 — Render/Vercel auto-deploy settings remain external and unverified.
- GOV009 — manual workflow_dispatch jobs that use secrets require protected-ref/environment restrictions.
- GOV010 — approval records must bind exact commit, path scope, PR, environment and rollback.
- GOV011 — approval does not carry over to a materially changed commit or expanded scope.
- GOV012 — "allow/next" in this research workflow permits documentation-only continuation, not implementation or release.

## 13. Current status

- D-14: PENDING — separate approval model is recommended; owner decision still required.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- Implementation: NOT AUTHORIZED.
- CI/workflow/security changes: NOT AUTHORIZED.
- Merge: NOT AUTHORIZED.
- Deployment: NOT AUTHORIZED.
- Database migration: NOT AUTHORIZED.

## 14. Next batch

**Batch 315 — PR0 Research-to-Implementation Handoff Checklist: Source Refresh, Owner Decisions, Scope Freeze and Safe First Commit.**

- Consolidate the technical evidence needed before any implementation authorization.
- Define the exact preflight refresh of main HEAD/tree/source/workflows and D-01–D-14 record.
- Define the minimal safe first implementation slice and hard stop conditions, without implementing it.
- Documentation-only; no branch, code, tests, CI, merge or deployment changes.
