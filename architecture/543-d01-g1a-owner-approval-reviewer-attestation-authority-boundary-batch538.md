# D-01 G1-A Owner Approval Record, Independent Reviewer Attestation and Authority-Boundary Protocol — Batch 538

**Document ID:** MINDLOOM-ARCH-543  
**Research batch:** 538  
**Status:** IN_RESEARCH / DRAFT — authority and approval protocol; no approval requested or recorded  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–542  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

The evidence process must distinguish:
- permission to continue research/documentation;
- permission to perform read-only provider inventory;
- permission to inspect a specific provider resource;
- permission to change code/configuration;
- permission to mutate a database;
- permission to deploy/rollback;
- final acceptance of completed work.

These are separate authority decisions.

The user's repeated "allow", "approve" or "next" in this conversation is treated as authorization to continue the already-scoped documentation-only research and update the architecture documentation branch. It is not a cryptographically verifiable G12 approval for a specific provider resource, database operation, source change, merge, deployment or external action.

G12 approval must be bound to an exact package digest, baseline, resource scope, action allowlist, exclusions, expiry and authenticated decision record. Approval of one trust domain does not imply authority over another provider account.

## 2. Authority domains and principals

### 2.1 Distinct authority roles

| Role | Authority it may establish | Authority it does not automatically establish |
|---|---|---|
| Product/project owner | product scope, priority, risk acceptance and intended outcomes | GitHub admin, Render workspace owner or Supabase project/database owner |
| GitHub repository owner/admin | repository settings, branch policy, GitHub App/PAT permissions and Actions configuration | Render/Supabase ownership or production DB authority |
| Render workspace owner/admin | workspace, service, environment group, deploy and API-key scope | GitHub repo ownership or Supabase DB authority |
| Supabase organization/project owner | project access, project settings, migration/export approval | PostgreSQL superuser/database ownership unless separately granted |
| PostgreSQL database owner/admin | DB role, schema, migration and catalog-access authorization | application product acceptance or provider account ownership |
| Evidence collector | collect only approved evidence within exact scope | accept evidence, approve actions or broaden permissions |
| Independent reviewer | review evidence package and findings | owner authorization or production change authority |
| Action operator | execute an explicitly approved action within the approved action envelope | change the approved scope or self-approve |
| Verifier | validate schema, hashes, signatures and claims | attest that the provider's facts are true beyond their evidence |

A single human may hold more than one role, but each authority must be evidenced independently for the relevant provider/resource. Do not infer provider ownership from the GitHub account name, repository name, service name or chat identity.

### 2.2 Separation of duties
- Collector must not be sole reviewer of a critical evidence package.
- Reviewer must not approve their own unreviewed evidence as independent.
- Action operator must not broaden the approved action set.
- Credential administrator must not silently use a more privileged credential than the permission manifest declares.
- Database role provisioner and database evidence reviewer should be separate for high-risk access.
- Owner approval and independent technical acceptance are separate gates.

If staffing requires one person to hold multiple roles, the package must record the overlap and apply a compensating review by another authorized person.

## 3. Approval scope classes

Every approval event uses one exact scope class:

| Scope class | Permitted activity | Excluded by default |
|---|---|---|
| S0 DOCUMENTATION_ONLY | research, architecture docs, README/master-plan updates on approved docs branch | source code, tests, dependencies, DB, provider settings, merge/deploy |
| S1 READ_ONLY_REPOSITORY | read exact repository/branch/files/metadata | contents write, branch changes, PR merge, secrets |
| S2 READ_ONLY_PROVIDER | read exact owner-confirmed Render/Supabase resource metadata | secret values, deploy, rollback, env change, migration |
| S3 READ_ONLY_DATABASE_METADATA | catalog-only DB inspection through approved metadata role/export | application/student rows, function execution, DDL/DML |
| S4 SOURCE_CHANGE | change exact source paths under approved implementation plan | merge/deploy unless separately approved |
| S5 DATABASE_CHANGE | apply exact migration set to exact target DB | any other DDL/DML, data backfill or destructive operation |
| S6 PROVIDER_CONFIGURATION_CHANGE | change exact named setting/resource in exact workspace/project | deploy/rollback or unrelated environment change |
| S7 DEPLOYMENT | deploy exact commit to exact environment with rollback plan | migration or config changes unless explicitly included |
| S8 MERGE | merge exact PR/head SHA into exact base branch | deploy unless separately included |
| S9 PRODUCTION_OPERATION | specific production operation, resource, time window and rollback/recovery plan | wildcard future operations |

Approval for S0 does not imply S1/S2/S3. S1 does not imply S2. S2 does not imply S3. S4/S5/S6/S7/S8/S9 each require a separate explicit scope or an approval record that lists them individually.

## 4. Owner approval record schema

Required fields:

### 4.1 Identity and authority
- `approval_id`;
- `requestor_identity`;
- `approver_identity`;
- `approver_role`;
- `authority_domain` (PROJECT, GITHUB, RENDER, SUPABASE, POSTGRES);
- `authority_evidence_ref`;
- `identity_assurance_method`;
- `authenticated_decision_channel`.

### 4.2 Exact target and baseline
- `repository_id/full_name`;
- `base_branch`;
- `commit_sha`;
- `tree_sha`;
- `package_id`;
- `manifest_digest`;
- `provider_resource_ids`;
- `environment` (development/staging/production);
- `scope_digest`.

### 4.3 Action envelope
- `scope_class`;
- `allowed_actions[]`;
- `allowed_paths[]` or `allowed_resources[]`;
- `allowed_commands[]` where relevant;
- `explicit_exclusions[]`;
- `max_operation_count`;
- `max_duration`;
- `change_window_start/end`;
- `budget/cost_ceiling`;
- `required_preconditions[]`;
- `rollback_or_recovery_plan_ref`;
- `data_handling_constraints[]`.

### 4.4 Lifecycle and signature
- `decision`: REQUESTED, APPROVED, REJECTED, EXPIRED, REVOKED, SUPERSEDED;
- `approved_at`;
- `expires_at`;
- `revocation_check_at`;
- `approval_signature/attestation_ref`;
- `approval_record_digest`;
- `audit_event_ref);
- `reviewer_acceptance_ref` where required.

No wildcard action scope is allowed. If the operation, target resource, environment, commit, migration, or allowed paths change, the approval is no longer valid for the changed work.

## 5. What counts as explicit approval

A valid approval event must:
1. identify the approver and authority domain;
2. identify the exact target resource(s);
3. bind to the exact evidence package digest and baseline commit/tree;
4. enumerate the allowed actions and explicit exclusions;
5. specify environment, time window, expiry and operation budget;
6. specify preconditions and rollback/recovery;
7. be recorded in an authenticated, auditable channel;
8. be signed/attested or otherwise verifiably attributable to the authorized approver;
9. remain unrevoked at preflight.

A general message such as "allow", "approve", "next", "go ahead" or "continue" is sufficient only for the current low-risk documentation continuation when that scope has already been stated. It is not a substitute for an exact G12 approval record.

A repository comment, commit message, issue label, chat reply or workflow input is not automatically an authenticated owner approval unless the identity, authority, exact digest and action scope are independently established.

## 6. Approval lifecycle state machine

States:
- AP0 NOT_REQUESTED;
- AP1 DRAFTED;
- AP2 AUTHORITY_CHECK_PENDING;
- AP3 AUTHORITY_VERIFIED;
- AP4 REQUESTED;
- AP5 APPROVED;
- AP6 REJECTED;
- AP7 EXPIRED;
- AP8 REVOKED;
- AP9 SUPERSEDED;
- AP10 PRE_FLIGHT_VALID;
- AP11 CONSUMED;
- AP12 CLOSED.

Allowed transitions:
- NOT_REQUESTED → DRAFTED → AUTHORITY_CHECK_PENDING → AUTHORITY_VERIFIED → REQUESTED;
- REQUESTED → APPROVED or REJECTED;
- APPROVED → PRE_FLIGHT_VALID only if digest/scope/baseline/time/authority/revocation checks all pass;
- PRE_FLIGHT_VALID → CONSUMED only when the exact approved action begins;
- any active state → REVOKED if the approver/authority revokes it;
- APPROVED → EXPIRED at expiry;
- APPROVED → SUPERSEDED if the package, baseline, scope or action plan changes;
- CONSUMED → CLOSED after the action outcome and post-work evidence are recorded.

No transition from REJECTED/EXPIRED/REVOKED/SUPERSEDED to PRE_FLIGHT_VALID is permitted. A new approval request is required.

## 7. Revocation, expiry and drift

An approval is invalidated when:
- package digest changes;
- main commit/tree changes where approval is baseline-bound;
- provider resource ID/workspace/project changes;
- action list or path allowlist changes;
- credentials or permission scopes change;
- security findings materially change;
- rollback plan is no longer valid;
- approval expires or is revoked;
- provider environment changes from staging to production;
- a required precondition is no longer true.

Preflight must check:
- approver authority still valid;
- signature/attestation valid;
- approval not expired/revoked;
- exact digest and scope match;
- exact resource IDs match;
- credential permissions match the approved permission manifest;
- fresh provider anchors and claims are valid;
- no open critical finding blocks the action.

An approval must never be silently widened to cover a new commit, migration, path or resource.

## 8. Independent reviewer attestation

Reviewer record fields:
- reviewer identity and role;
- independence/conflict-of-interest statement;
- exact package ID/digest;
- source baseline and provider snapshot window;
- schema/verifier version;
- claims and findings reviewed;
- sampling plan and sample digest;
- discrepancies and resolutions;
- accepted/rejected/conditional result;
- residual limitations;
- signed timestamp and revocation/expiry if applicable.

Reviewer acceptance:
- confirms evidence package integrity and completeness within its stated scope;
- does not assert facts beyond evidence;
- does not grant owner authority;
- does not approve source/database/provider actions;
- does not close an OPEN finding without its closure artifact.

## 9. Authority conflict and multi-owner protocol

If the product owner approves but the provider account owner does not:
- product scope may be approved;
- provider access/action remains unauthorized.

If GitHub admin approves a repository action but Render owner does not:
- GitHub-side work may proceed only if separately scoped;
- Render deployment remains unauthorized.

If Supabase project owner approves project access but database owner has not approved direct DB access:
- project metadata may be inspected within approved scope;
- direct PostgreSQL catalog access remains unauthorized.

If two authority holders disagree:
- mark authority claim CONFLICT;
- freeze affected scope;
- preserve both decisions;
- require resolution by the authority domain that controls the resource;
- never use the more permissive interpretation by default.

## 10. Approval-to-action binding

The action request must carry:
- approval_id;
- package digest;
- action plan digest;
- exact action type;
- target resource IDs;
- commit/migration/config digest;
- execution window;
- operation counter;
- executor identity.

Before execution:
- verify approval and action plan digests;
- verify target resource identity;
- verify action belongs to allowed_actions;
- verify operation count and budget;
- verify no prior consumption or duplicate action;
- verify rollback/recovery prerequisites.

After execution:
- record provider operation ID;
- capture final status and exact target;
- compare before/after anchors;
- record any unknown outcome;
- do not retry unsafe operations automatically;
- create post-work evidence package;
- obtain independent acceptance.

This binding is a design contract only. No action executor is implemented in this batch.

## 11. Approval and authorization failure codes

- AUTH001 — approver identity unverified.
- AUTH002 — authority domain mismatch.
- AUTH003 — provider owner/admin not authorized for target resource.
- AUTH004 — approval not bound to exact package digest.
- AUTH005 — approval not bound to exact action plan.
- AUTH006 — wildcard/ambiguous action scope.
- AUTH007 — target resource mismatch.
- AUTH008 — baseline changed after approval.
- AUTH009 — approval expired.
- AUTH010 — approval revoked.
- AUTH011 — approval superseded.
- AUTH012 — reviewer conflict of interest.
- AUTH013 — reviewer signature invalid/untrusted.
- AUTH014 — reviewer acceptance misused as owner approval.
- AUTH015 — chat continuation instruction misused as G12 approval.
- AUTH016 — credential permission scope exceeds approved scope.
- AUTH017 — action not in allowlist.
- AUTH018 — action budget/window exceeded.
- AUTH019 — provider/account authority conflict unresolved.
- AUTH020 — post-action evidence missing.

## 12. Current authorization interpretation

For this architecture research stream:
- continued research/documentation and updates to the approved documentation branch are authorized;
- no GitHub main source changes are authorized;
- no new credential or permission change is authorized;
- no Render workspace/service selection or provider mutation is authorized;
- no Supabase project/database access, SQL, migration or mutation is authorized;
- no workflow dispatch, rerun, cancellation or benchmark is authorized;
- no PR merge or deployment is authorized.

This interpretation preserves the user's intent to continue deep research without turning "approve/next" into blanket production authority.

## 13. Acceptance criteria

- [ ] Product owner, GitHub admin, Render owner and Supabase/database owner authority are distinct.
- [ ] Approval scopes S0–S9 are explicit and non-transitive.
- [ ] Approval record binds package digest, baseline, resources, actions, exclusions, expiry and budget.
- [ ] Identity/authority verification is separate from the message text.
- [ ] Approval lifecycle and revocation are defined.
- [ ] Baseline/scope/resource drift invalidates approval.
- [ ] Independent reviewer attestation is separate from owner approval.
- [ ] Reviewer conflict-of-interest is checked.
- [ ] Preflight validates approval, permissions and fresh provider anchors.
- [ ] "allow/approve/next" only authorizes documented continuation unless exact G12 fields are present.
- [ ] No approval is requested or recorded in this batch.

## 14. Current state

- Documentation-only authority and approval protocol.
- No owner approval request issued; no approval event recorded.
- No credential, provider, database, workflow, branch, source, PR, merge or deployment action.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Next batch

**Batch 539 — D-01 G1-A Action-Scope Risk Classification, Approval Granularity and Preflight Decision Matrix.**

- Define risk classes for repository, provider, database, CI, merge and deployment operations.
- Specify minimum approval granularity and two-person review requirements by risk.
- Define exact preflight decisions, deny reasons and fail-closed behavior.
- Map approvals to least-privilege credentials and immutable action envelopes.
- Documentation-only; no approval request or action execution.
