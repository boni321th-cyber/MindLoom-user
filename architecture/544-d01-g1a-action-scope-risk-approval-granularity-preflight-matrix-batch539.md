# D-01 G1-A Action-Scope Risk Classification, Approval Granularity and Preflight Decision Matrix — Batch 539

**Document ID:** MINDLOOM-ARCH-544  
**Research batch:** 539  
**Status:** IN_RESEARCH / DRAFT — risk and preflight design; no approval request or action execution  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–543  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

An approval record is not enough unless the system can determine whether the requested action is safe, sufficiently scoped and still valid immediately before execution.

This batch defines:
- action risk classes R0–R6;
- minimum approval granularity by action type;
- two-person review for high-impact changes;
- exact action-envelope fields;
- a fail-closed preflight decision state machine;
- deny/hold reasons and explicit no-bypass rules.

The key distinction is that **READY means all preconditions have been verified; it does not execute the action**. A separate executor must receive an exact one-time authorization and independently verify the envelope.

## 2. Risk classification

Risk is assessed across:
- confidentiality impact;
- integrity impact;
- availability impact;
- financial/cost impact;
- student/learner data exposure;
- privilege escalation potential;
- blast radius;
- reversibility and recovery time;
- uncertainty of outcome.

A numeric score may help sort work, but it cannot override hard-stop criteria.

| Class | Action category | Examples | Minimum controls |
|---|---|---|---|
| R0 | Public, non-mutating research | official docs, public repo metadata | source citations and timestamp |
| R1 | Documentation-only change | architecture docs on isolated docs branch | exact file allowlist, SHA review, no application source |
| R2 | Read-only repository/provider metadata | GitHub source, Render service metadata | least-privilege read credential, owner-confirmed target |
| R3 | Read-only database metadata | schema/RLS/roles/migrations catalog | DB owner approval, metadata-only role/export, independent security review |
| R4 | Non-production source/test change | app code, tests, dependencies on feature branch | owner scope, code review, tests, rollback plan |
| R5 | Provider/database configuration mutation | Render env/config, Supabase migrations, access policy | exact resource/action, two-person review, recovery/rollback plan |
| R6 | Production operation | production deploy/rollback, production DB migration, credential rotation | owner + provider/DB authority + independent reviewer, fresh preflight, one-time action envelope |

Risk class is assigned per action, not per project. A single workflow may contain both R2 and R6 operations; each action is classified independently.

## 3. Approval granularity matrix

| Action | Minimum target specificity | Approval roles | Required preconditions |
|---|---|---|---|
| R0 public research | exact topic/source scope | none beyond conversation intent | citations and date |
| R1 docs-only commit | branch + exact paths + content diff digest | project owner or delegated docs authority + reviewer | no app code, no merge/deploy |
| R2 GitHub read | repo ID + branch/commit + read endpoint scope | repo owner/admin or public-resource scope as applicable | read-only credential attested |
| R2 Render read | workspace ID + service ID + metadata endpoints | Render workspace owner | no env secret-value read |
| R2 Supabase project metadata | org/project ref + endpoint allowlist | Supabase project/org authority | no DB credentials |
| R3 DB catalog | project ref + DB identity + query allowlist + role | DB owner + independent security reviewer | no app-row SELECT, no BYPASSRLS, query caps |
| R4 source change | repo ID + base/head SHA + exact paths + plan digest | project owner + code reviewer | tests, CI, rollback |
| R5 Render config | workspace/service/group ID + exact key/setting names + expected state | Render owner + independent reviewer | no unrelated values; before/after evidence |
| R5 Supabase migration | project ref + migration filename/checksum/order | DB owner + project owner + independent reviewer | backup/restore readiness, compatibility, dry-run/staging |
| R6 production deploy | service ID + commit SHA + environment + rollout window | project owner + Render owner + independent reviewer | build/test evidence, health checks, rollback plan |
| R6 production DB change | project ref + migration checksum + schema precondition | project owner + DB owner + independent reviewer | backup/PITR, lock/resource estimates, compatibility and rollback/recovery |

A role's approval does not substitute for another resource owner's approval. For example, project-owner approval alone cannot authorize a Render workspace change if the project owner lacks Render authority.

## 4. Exact action envelope

Every future action must be represented by an immutable action envelope containing:

### 4.1 Identity
- action_id;
- approval_id;
- package_id and manifest_digest;
- action_plan_digest;
- action class R0–R6;
- actor/operator identity;
- reviewer identity;
- executor identity/version.

### 4.2 Target
- provider;
- account/workspace/project/resource immutable IDs;
- environment;
- repository ID/full name;
- base/head commit SHA and tree SHA;
- exact file paths/content digests or migration/config digest;
- endpoint/API method and path;
- expected current resource revision.

### 4.3 Allowed effect
- exact operation type;
- exact fields/paths/resources permitted to change;
- expected before-state;
- expected after-state;
- maximum number of operations;
- operation budget and time window;
- allowed side effects;
- explicit forbidden effects.

### 4.4 Safety and recovery
- idempotency classification;
- idempotency key or provider operation ID if supported;
- concurrency/lease/fencing requirement;
- rollback/recovery plan digest;
- backup/restore evidence;
- health/acceptance checks;
- abort thresholds;
- unknown-outcome reconciliation procedure.

### 4.5 Approval lifecycle
- approved_at;
- expires_at;
- revocation status;
- preflight timestamp;
- preflight decision;
- consumed_at;
- final provider receipt;
- post-action evidence package digest.

No action envelope may contain wildcard resource selectors or "all services"/"all tables" semantics unless a separate explicit high-risk approval enumerates and justifies the entire set.

## 5. Preflight decision state machine

States:
- P0 NOT_STARTED;
- P1 ENVELOPE_PARSED;
- P2 SCHEMA_VALID;
- P3 APPROVAL_AUTHENTICATED;
- P4 AUTHORITY_VALID;
- P5 PACKAGE_DIGEST_MATCH;
- P6 BASELINE_FRESH;
- P7 RESOURCE_IDENTITY_MATCH;
- P8 CREDENTIAL_SCOPE_MATCH;
- P9 FINDINGS/GATES_CLEAR;
- P10 RECOVERY_READY;
- P11 RATE_BUDGET_AVAILABLE;
- P12 READY;
- P13 CONSUMED;
- P14 EXECUTING;
- P15 POSTCHECK;
- P16 COMPLETE;
- PD DENIED;
- PH HOLD;
- PU UNKNOWN;
- PX ABORTED.

Normal path:
`P0 → P1 → P2 → P3 → P4 → P5 → P6 → P7 → P8 → P9 → P10 → P11 → P12`.

P12 does not trigger execution. A separate user-approved action call is required to consume the one-time envelope and transition to P13/P14.

Failure:
- schema/manifest invalid → PD;
- approval absent/invalid/revoked/expired → PD;
- owner/resource authority missing → PH or PD;
- baseline drift → PH;
- provider identity mismatch → PD;
- credential scope exceeds approval → PD;
- mandatory gate/finding unresolved → PH;
- recovery unavailable → PH;
- rate budget exhausted → PH;
- outcome cannot be determined → PU;
- unexpected mutation/data leak → PX.

No automatic path from PD/PH/PU/PX to P12. A new or corrected envelope and fresh preflight are required.

## 6. Preflight hard-deny conditions

Deny immediately if:
- approval digest does not match package/action plan;
- approver identity/authority cannot be verified;
- target resource ID is different or ambiguous;
- credential grants more privilege than the action needs or approval allows;
- action is not explicitly listed;
- action scope contains wildcard or hidden side effects;
- package signature/digest invalid;
- action is expired, revoked, superseded or already consumed;
- operation would access secret values or student rows outside the approved scope;
- provider API endpoint/method differs from approved envelope;
- required precondition is false;
- action requires an unsafe retry with unknown original outcome;
- action budget/window is exceeded;
- a critical security finding remains open.

## 7. Hold conditions

Hold rather than deny when:
- provider is temporarily unavailable;
- a required read endpoint is rate-limited;
- evidence is stale but can be refreshed safely;
- the resource is in a rolling deployment/migration window;
- a reviewer is not yet assigned;
- rollback/backup evidence is not yet available;
- an external owner must provide a sanitized export;
- a noncritical field is missing but the action is not yet requested.

Hold is not permission to bypass a missing condition. It means no action occurs until the condition is resolved.

## 8. Two-person review and high-risk approval

Mandatory two-person review:
- R3 database metadata access to production;
- R5 database migrations or provider configuration changes;
- R6 production deploy/rollback;
- credential creation/rotation/revocation;
- changes to branch protection, repository permissions, service-role access or RLS policies.

Minimum:
1. authorized owner for the target resource;
2. independent reviewer with relevant technical/security competence;
3. operator distinct from reviewer where practical.

For a high-risk operation, the owner must approve exact action envelope; the reviewer verifies technical controls and package digest; the operator executes only the approved one-time envelope.

A single person cannot fill all roles and still claim independent review.

## 9. Action-specific preflight checks

### 9.1 GitHub source change
- repo ID and branch exact;
- base SHA equals approved baseline;
- head diff touches only allowlisted paths;
- no workflow/secret/permission file change unless explicitly approved;
- branch protection and required checks known;
- no unexpected untracked/binary/generated artifacts;
- commit/tree digests match action plan.

### 9.2 GitHub merge
- PR number and head SHA exact;
- base branch exact;
- required reviews/status checks passed;
- no unresolved merge conflicts;
- no changes after approval;
- merge method and expected result SHA approved;
- merge permission explicitly present.
Merge approval is separate from source-change approval.

### 9.3 Render configuration/deployment
- workspace/service IDs exact;
- service linked to approved repo/ref;
- deployed commit and current config revision fresh;
- environment group and key names match approved set;
- no secret values captured;
- expected plan/region/runtime/health checks known;
- rollback deployment/commit available;
- no concurrent deployment or migration conflict.

### 9.4 Supabase migration
- project ref and database identity exact;
- migration filename/checksum/order approved;
- provider applied-history and schema fingerprint fresh;
- no checksum drift or unknown migration;
- backup/PITR evidence and restore test appropriate to risk;
- lock/statement/resource estimates reviewed;
- application compatibility with old/new schema proven;
- migration is reversible or has an explicit forward-recovery plan;
- no student row extraction.

### 9.5 Production deployment
- exact commit SHA and artifact digest;
- tests/CI and independent acceptance complete;
- target environment and service ID exact;
- DB migration state compatible;
- deploy window and operator authority valid;
- health and rollback thresholds defined;
- no stale/unknown deployment outcome.

## 10. Idempotency and duplicate action prevention

- Read operations follow Batch 535 safe retry rules.
- Mutative operations require an operation-specific idempotency design or provider operation ID.
- Never infer that a failed response means the operation did not occur.
- Before retrying a mutative operation, query provider state through a separately approved read path.
- Use an action nonce/one-time consumption record to prevent duplicate executor submission.
- If the provider lacks idempotency support, require explicit pre/post state reconciliation and human approval for retry.
- Never automatically retry branch merge, workflow dispatch, deploy, rollback, migration or credential rotation.

## 11. Risk acceptance boundaries

Risk acceptance may document a residual noncritical risk, but cannot:
- make an invalid signature valid;
- make an unverified approver authoritative;
- bypass a provider owner;
- permit secret/student data exposure;
- treat NOT_EVALUATED as verified;
- bypass a critical credential/branch/DB gate;
- expand an action allowlist;
- authorize a different baseline/resource;
- replace rollback/recovery for R5/R6 operations.

Any accepted risk must include owner identity, exact finding ID, impact, mitigation, expiry and review date.

## 12. Preflight decision codes

- PRE001 — approval absent.
- PRE002 — approval identity invalid.
- PRE003 — authority domain mismatch.
- PRE004 — action envelope schema invalid.
- PRE005 — package/action digest mismatch.
- PRE006 — baseline stale or changed.
- PRE007 — resource ID mismatch.
- PRE008 — credential privilege exceeds scope.
- PRE009 — action not allowlisted.
- PRE010 — mandatory finding open.
- PRE011 — gate incomplete.
- PRE012 — recovery/backup not ready.
- PRE013 — rate/resource budget exhausted.
- PRE014 — action expired/revoked/superseded.
- PRE015 — duplicate/consumed action envelope.
- PRE016 — provider outcome unknown.
- PRE017 — incompatible deployment/migration window.
- PRE018 — reviewer independence failure.
- PRE019 — secret/student data boundary violation.
- PRE020 — preflight passed but execution not separately requested.

## 13. Acceptance criteria

- [ ] Every action receives an R0–R6 classification.
- [ ] Approval granularity matches the provider/resource/action.
- [ ] Action envelope binds package, baseline, target, operation, expected state and recovery.
- [ ] P0–P16 and PD/PH/PU/PX transitions are fail-closed.
- [ ] READY does not execute.
- [ ] Hard-deny and hold conditions are distinct.
- [ ] R3/R5/R6 and credential/permission changes require independent review.
- [ ] GitHub, Render and Supabase preflight checks are provider-specific.
- [ ] Unsafe operations are never automatically retried.
- [ ] One-time action consumption prevents duplicate submission.
- [ ] Risk acceptance cannot bypass critical security gates.
- [ ] No approval request, preflight or action execution is performed in this batch.

## 14. Current state

- Documentation-only action risk, approval granularity and preflight protocol.
- No action envelope issued or consumed.
- No approval request, provider access, credential, workflow, database query, source change, branch, PR, merge or deployment action.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Next batch

**Batch 540 — D-01 G1-A Action Execution Isolation, Credential Separation and Non-Repudiable Operation Receipt Design.**

- Define isolated executor boundaries and credential delivery/ephemeral use.
- Specify how action credentials remain separate from evidence collection and verification.
- Define pre/post-state receipts, operation IDs, idempotency and tamper-evident logs.
- Define no-secret logging, execution sandbox and emergency stop.
- Documentation-only; no credential creation, executor implementation or action execution.
