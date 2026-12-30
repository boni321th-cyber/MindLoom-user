# D-01 G1-A Recovery Verification Oracle, Independent State Comparison and Evidence Acceptance Protocol — Batch 543

**Document ID:** MINDLOOM-ARCH-548  
**Research batch:** 543  
**Status:** IN_RESEARCH / DRAFT — independent oracle and acceptance protocol; no oracle implementation or provider access  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–547  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

A recovery test is not proven by the same component that performed the action merely reporting success. The acceptance protocol needs independent observations of the resulting provider state.

This batch defines independent verification oracles for:
- GitHub branch/ref/commit/tree state;
- Render deployment state and actual serving revision;
- Supabase migration history and live schema/security state;
- unintended side effects and action receipt integrity.

The verifier must compare:
1. exact expected-before state;
2. approved intended change;
3. provider-reported operation result;
4. independently observed after-state;
5. unrelated-resource inventory;
6. signed operation receipt.

An oracle is independent only to the extent that its implementation, collection path and evidence source do not simply reuse the executor's success response. Two API calls to the same provider may provide useful cross-checks, but they are not fully independent trust roots.

## 2. Oracle design principles

- **Separate implementation:** verifier does not import or call executor code.
- **Separate credentials:** verifier has read-only access only, with no action credential.
- **Separate path:** use a distinct read endpoint/protocol or independently generated artifact where possible.
- **Independent expected state:** derive expected result from the approved action envelope and pinned source/migration digest, not executor output.
- **Exact identity:** compare immutable provider resource IDs and digests, not display names.
- **No self-asserted success:** HTTP 200 or executor status alone never closes an operation.
- **No hidden tolerances:** every permitted difference is enumerated.
- **No evidence laundering:** a provider response cannot be copied into a second record and called an independent oracle.

## 3. Oracle independence levels

| Level | Meaning | Example | Acceptance use |
|---|---|---|---|
| O0 | Same executor response | action HTTP response | diagnostic only |
| O1 | Separate read endpoint, same provider/credential | GET ref after PATCH ref | useful reconciliation, not independent trust root |
| O2 | Separate client/protocol and read-only credential | GitHub REST + independent Git protocol fetch | strong state cross-check |
| O3 | Different representation/source within same provider | Render deploy record + application runtime build identity | strong runtime cross-check if identity is authenticated |
| O4 | Independent reconstruction | apply migration to disposable DB then compare schema fingerprint with target catalog | strong semantic oracle for intended schema |
| O5 | Independent reviewer and signed evidence acceptance | reviewer verifies exact package digest and all O2–O4 evidence | acceptance gate |

No action may be accepted solely at O0. Critical production operations require O2/O3/O4 as appropriate plus O5.

## 4. GitHub state oracle

### 4.1 Expected state
The action envelope defines:
- repository immutable ID;
- target branch/ref;
- expected base SHA;
- expected new commit SHA;
- expected parent SHA;
- expected tree SHA;
- allowlisted changed paths and blob digests;
- required CI/status checks;
- expected branch protection/ruleset state (if relevant).

### 4.2 Independent observation
Primary read:
- GitHub REST GET branch/ref and commit/tree/blob endpoints using read-only credential.

Independent cross-check:
- separate Git client fetch or `git ls-remote` against the exact repository/ref;
- verify the fetched commit object and tree;
- compare exact SHA values;
- inspect the changed path set and blob contents against the approved action plan.

REST and Git transport still share GitHub as the hosting provider, so they are independent collection paths rather than independent provider trust roots. For higher assurance, compare signed commit/tag evidence where configured and obtain a separate reviewer verification.

### 4.3 Acceptance conditions
- ref points to the expected commit;
- commit parent is the approved base;
- commit tree digest matches expected;
- changed path set equals the allowlist exactly;
- no unapproved workflow, environment, secret or permission files changed;
- required CI/status checks pass on the exact new commit;
- branch protection/rulesets are unchanged unless explicitly part of the action;
- no unexpected ref/branch was created or deleted.

### 4.4 Tolerances
Allowed:
- provider response timestamps differ;
- GitHub REST and Git protocol metadata ordering differs;
- commit/tree object retrieval order differs.

Not allowed:
- different ref SHA;
- different parent SHA;
- extra or missing path;
- blob digest mismatch;
- status checks attached to a different commit;
- force update or unexpected history rewrite.

## 5. Render deployment state oracle

### 5.1 Expected state
Action envelope defines:
- workspace ID;
- service ID;
- source repository/ref;
- expected commit SHA;
- deploy operation ID (after accepted);
- expected deploy state;
- expected health path/result;
- expected configuration revision;
- expected auto-deploy state;
- expected instance rollout state if provider exposes it.

### 5.2 Independent observations
Primary provider read:
- Render deploy history and service metadata for exact service ID;
- deploy ID, commit SHA, status and Live marker.

Independent runtime observation:
- request the deployed service's health endpoint over HTTPS;
- where the application provides a verified build identity endpoint/header, compare reported build SHA with expected commit;
- correlate health response time with the deployment timeline;
- verify current service configuration and auto-deploy state separately.

Important limitation:
- a generic HTTP 200 health endpoint proves only that the endpoint responded successfully at that moment;
- it does not prove which commit is serving;
- unless a verified runtime build identity exists, the claim must remain "Render reports deploy X as Live and health endpoint responds", not "every request is served by commit C".

The current repository's Render health path is declared as `/api/health` in `render.yaml`; this batch does not verify that the endpoint exposes a commit/build identity. A build identity endpoint is a future design option, not an existing capability claim.

### 5.3 Acceptance conditions
- exact service ID/workspace;
- provider reports expected deploy ID and commit as Live;
- deploy state is successful;
- health checks pass;
- runtime build identity matches, if implemented and independently validated;
- rollout has converged or provider reports stable live state;
- configuration revision matches the approved expectation;
- auto-deploy state matches the approved state;
- no unexpected queued deploy or second deploy is active.

### 5.4 Tolerances
Allowed:
- deployment timestamps differ within measured clock uncertainty;
- old instances remain during the documented rollout window if provider reports rollout in progress and the claim remains IN_PROGRESS.

Not allowed:
- new deployment marked Live but health check fails;
- health check passes but runtime identity is mismatched;
- wrong commit is Live;
- auto-deploy changed unexpectedly;
- saved configuration differs from approved before/after state;
- deployment status remains unknown.

## 6. Supabase migration/schema oracle

### 6.1 Expected state reconstruction
From the frozen Git source:
- identify exact migration files and checksums;
- determine the expected migration order;
- apply the approved migration set to a disposable database using the same supported migration runner/version;
- capture schema-only fingerprint, role/grant/RLS/function metadata;
- record the expected schema digest.

This creates an independent expected-state oracle without touching production.

### 6.2 Target database observations
Use a separate metadata-only read path:
- provider migration history;
- read-only catalog queries;
- schema-only dump where approved;
- role attributes/memberships;
- grants, RLS flags/policies, functions and constraints.

Never use application/student row data as an oracle.

### 6.3 Comparison
Compare:
- source migration set vs applied history;
- migration version/name/order from provider history, plus source blob digests verified independently against the frozen Git baseline;
- schema fingerprint;
- object definitions;
- RLS/policy definitions;
- role/grant/function privileges;
- extension/version set;
- schema ownership/default privileges.

Differences are categorized:
- expected migration result;
- known provider-managed object;
- manually applied schema drift;
- missing migration;
- source blob digest/provenance mismatch;
- role/security drift;
- unsupported/unobserved object.

Unknown differences are CONFLICT, not silently ignored.

### 6.4 Acceptance conditions
- target project/database identity exact;
- all approved migration versions recorded as applied;
- no source blob digest conflict or migration version/name/order mismatch;
- live schema fingerprint equals expected fingerprint after excluding explicitly declared provider-managed objects;
- RLS/policy/grant/function state matches the expected security contract;
- no unexpected role or privilege;
- no application/student rows captured;
- application health and compatibility checks pass after migration.

### 6.5 Tolerances
Allowed only when explicitly declared:
- provider-managed objects outside migration ownership;
- non-semantic catalog fields such as object OIDs;
- environment-specific ownership IDs where the schema contract declares a mapping.

Not allowed:
- missing table/column/index/constraint/policy;
- unexpected SECURITY DEFINER function;
- BYPASSRLS or unexpected role membership;
- migration history/schema mismatch;
- unknown manual DDL;
- data loss or row count change outside approved scope.

## 7. No-unintended-side-effect oracle

The intended change is not the only thing to verify. Compare before/after inventories for:
- GitHub refs, branch protections, rulesets and repository settings;
- Render services, deploys, environment groups, direct key names, auto-deploy and service config;
- Supabase project settings, migration history, schemas, roles, grants, policies, functions and extensions.

The comparison is limited to resources visible under the approved read scope. If audit logs or resource enumeration are incomplete, the claim "no unintended side effects" must be PARTIAL.

A clean action receipt does not prove no side effect occurred. Provider audit logs, complete before/after inventory and independent review are required for a strong no-unintended-change claim.

## 8. Receipt and evidence acceptance

Required receipt chain:
1. original approved action envelope;
2. executor request/response digest and provider operation ID;
3. provider state read after operation;
4. independent oracle result;
5. before/after inventory diff;
6. health/compatibility evidence;
7. recovery outcome if any;
8. signed post-action package digest;
9. independent reviewer acceptance.

Receipt statuses:
- VERIFIED_SUCCESS;
- VERIFIED_NO_EFFECT;
- VERIFIED_RECOVERY;
- PARTIAL;
- CONFLICT;
- UNKNOWN;
- REJECTED.

Only VERIFIED_SUCCESS or VERIFIED_RECOVERY may close the action, and only when all relevant gates pass. VERIFIED_NO_EFFECT closes the attempt as "no effect", not as "action completed".

## 9. Oracle independence failure modes

- ORA001 — verifier reuses executor success response as sole oracle.
- ORA002 — expected state derived from actual provider response instead of approved plan.
- ORA003 — same credential used by executor and verifier.
- ORA004 — Render health response used as proof of deployed commit without build identity.
- ORA005 — Supabase migration history used as sole schema oracle.
- ORA006 — schema fingerprint includes application row data.
- ORA007 — GitHub REST and Git transport described as separate trust roots.
- ORA008 — provider-managed objects excluded without documented allowlist.
- ORA009 — incomplete inventory used to claim no side effects.
- ORA010 — receipt signature accepted without signer authorization.
- ORA011 — timestamps compared without uncertainty bounds.
- ORA012 — reviewer accepts package digest different from action receipt.
- ORA013 — unknown state marked as success.
- ORA014 — recovery accepted without fresh after-state evidence.

## 10. Acceptance criteria

- [ ] GitHub ref state has REST and independent Git protocol cross-check.
- [ ] GitHub parent/tree/path/status checks match exact approved commit.
- [ ] Render deploy ID/Live state and health are independently observed.
- [ ] Runtime build identity is not claimed unless actually implemented and validated.
- [ ] Supabase expected schema is independently reconstructed on disposable DB.
- [ ] Target schema/history/roles/RLS/functions are separately observed.
- [ ] No-unintended-side-effect comparison covers all in-scope resource classes.
- [ ] Limited visibility is reflected as PARTIAL.
- [ ] Receipt chain is signed and digest-bound.
- [ ] Reviewer accepts the exact post-action package digest.
- [ ] UNKNOWN/PARTIAL/CONFLICT cannot close an action.
- [ ] No oracle, provider query, test or action is executed in this batch.

## 11. Current state

- Documentation-only independent recovery verification and acceptance protocol.
- No oracle implementation or test executed.
- No provider account/resource accessed, no GitHub ref operation, Render deploy, Supabase migration/query or recovery action.
- No source, credential, branch, PR, merge or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Next batch

**Batch 544 — D-01 G1-A Full Readiness Dependency Graph, Critical-Path Closure and Owner Decision Package.**

- Consolidate all D01 findings, INV items, claims, gates, approvals, credentials and action/recovery dependencies.
- Identify the true critical path and independent workstreams.
- Define what evidence must exist before owner approval can be requested.
- Produce a compact owner decision package without conflating documentation readiness and production readiness.
- Documentation-only; no approval request, provider access or implementation.
