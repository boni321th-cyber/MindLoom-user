# D-01 G1-A Owner Identity, Resource Confirmation, Scope Approval and Action Approval Separation Protocol — Batch 560

**Document ID:** MINDLOOM-ARCH-565  
**Research batch:** 560  
**Status:** IN_RESEARCH / DRAFT — identity/authority and approval separation; no approval requested or recorded  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–564  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Batch 559 found that the current G0/G1/G2/G12 mapping conflates four different propositions:

1. Who is the human/account principal?
2. Which provider resources does that principal own or administer?
3. What evidence may be collected from those resources?
4. Which later mutation, if any, may be performed?

This batch defines four separate authority artifacts and gate responsibilities:

- **OWNER_IDENTITY_ATTESTATION:** authenticates the principal and the identity-binding method.
- **OWNER_CONFIRMATION:** binds the authenticated principal to exact immutable provider resource IDs and intended environment.
- **EVIDENCE_SCOPE_APPROVAL:** authorizes a bounded read-only evidence acquisition plan, with explicit fields/endpoints and prohibitions.
- **OWNER_APPROVAL:** authorizes one exact action plan and target set after evidence/review gates are complete.

These artifacts are not interchangeable. A resource confirmation does not authorize provider reads beyond the already approved scope. A scope approval does not authorize secret-value access or mutation. An action approval does not prove the action succeeded.

No approval is requested, generated or recorded in this batch. It is a documentation-only authority model.

## 2. Identity and authority domains

### 2.1 Principal identity

The identity artifact establishes:
- issuer/principal ID from a trusted authentication system;
- authentication method and assurance metadata;
- authenticated session/event ID;
- authentication time;
- MFA/authentication strength where available;
- identity-provider/issuer metadata;
- revocation/session validity at verification time.

Do not treat:
- a display name as a principal ID;
- a GitHub username as proof of Render/Supabase ownership;
- a repository collaborator role as repository owner/admin authority;
- a provider API token's possession as proof of the human owner's identity;
- an unsigned chat message as a cryptographically authenticated provider-owner event.

The exact authentication channel and identity assurance level remain owner/security decisions.

### 2.2 Provider authority

For each provider/resource, record a separate authority binding:

| Provider | Identity/resource binding evidence | What it must establish |
|---|---|---|
| GitHub | authenticated principal + repository ID + organization/account identity + provider role/permission evidence | principal can confirm target repository and authorize the requested evidence scope |
| Render | authenticated principal + workspace ID + service/group IDs + workspace owner/team role evidence | principal has authority over the selected workspace/resources |
| Supabase | authenticated principal + organization/project ref + project/org membership/role evidence | principal can confirm target project/environment and approve metadata export scope |

Authority is provider-specific. A person may own a GitHub repository but not the Render workspace or Supabase organization. Never infer cross-provider ownership from matching names or deployment links.

### 2.3 Authority domain

Every authority artifact must declare:
- provider/account/organization domain;
- resource IDs in scope;
- role/authority type;
- evidence source and observation time;
- limitations (e.g. role visible but inherited organization policy not visible);
- exact operations allowed by the artifact;
- expiry/revocation rules.

## 3. Artifact family separation

### 3.1 OWNER_IDENTITY_ATTESTATION

Purpose: establish the identity of the approving principal and the authenticated channel.

Required fields:
- artifact_id, schema_id/version, artifact_type;
- issuer principal ID and identity-provider issuer;
- authentication/session event reference;
- authentication method/assurance class;
- authenticated_at and expires_at/session validity where available;
- MFA state or assurance receipt if supported;
- nonce/challenge ID;
- payload digest and signature/attestation reference;
- revocation/identity status at verification time.

It does not identify which provider resource is owned unless a separate resource-binding section is included and independently supported.

### 3.2 OWNER_CONFIRMATION

Purpose: bind a verified principal to exact intended provider targets and environments.

Required fields:
- identity_attestation_ref;
- provider/account/organization domain;
- immutable resource IDs (repository_id, workspace_id/service_id/env_group_id, Supabase project_ref);
- environment label as owner intent (development/staging/production);
- exact resource display names as non-authoritative context;
- confirmation statement ID;
- confirmation scope;
- confirmed_at;
- source/authority evidence references;
- expiry/revalidation rule;
- signature/nonce.

Invariants:
- display name alone cannot select a resource;
- owner confirmation cannot override a conflicting provider immutable ID;
- one confirmation may bind multiple resources only if each ID and provider domain is listed;
- resource rename does not change identity if immutable ID remains stable;
- a changed resource ID invalidates dependent scope/action artifacts;
- owner confirmation does not grant new API permissions or authorize mutation.

### 3.3 EVIDENCE_SCOPE_APPROVAL

Purpose: authorize a specific bounded read-only evidence acquisition run.

Required fields:
- scope_approval_id;
- identity_attestation_ref;
- owner_confirmation_refs;
- acquisition_plan_digest;
- target resource ID allowlist;
- provider endpoint/method allowlist;
- exact field allowlist;
- read permission profile requested;
- maximum request count, concurrency, response bytes, package size and duration;
- pagination/retry bounds;
- allowed sanitized export formats;
- explicit prohibited data/action list;
- validity window and expiry;
- nonce/unique approval event ID;
- issuer signature and verification receipt.

Mandatory prohibitions for the current D-01 evidence plan:
- no provider mutation;
- no branch protection/ruleset update;
- no PR creation/merge;
- no workflow dispatch/benchmark execution;
- no Render deploy/rollback/service update/environment mutation;
- no environment variable or secret-file value read;
- no Supabase migration or SQL mutation;
- no application/student/lesson/assessment row access;
- no broad Supabase read-only role that can read all tables and bypass RLS;
- no credential/token/private key values in exports/logs.

The scope approval may authorize metadata-only catalog/security queries only when an exact least-privilege role and query set have been approved. If a safe role cannot provide required visibility, the evidence remains PARTIAL.

### 3.4 OWNER_APPROVAL (action-specific)

Purpose: authorize one exact provider/database action after the package and action plan exist.

Required fields:
- identity_attestation_ref;
- owner_confirmation_refs;
- action_plan_digest;
- target immutable resource IDs;
- allowed operation IDs and exact parameter digest;
- explicit prohibited operations;
- preconditions and postconditions;
- risk class;
- idempotency and recovery strategy;
- one-time or bounded-use nonce;
- issued_at and expires_at;
- approval status/revocation reference;
- signature and trust verification receipt.

Invariants:
- approval is invalid if action-plan digest or target IDs change;
- no wildcard target, broad operation class or indefinite expiry;
- approval cannot be reused after consumption/revocation/expiry;
- action approval does not imply preflight passed;
- action approval does not prove action success;
- an approval for one provider does not authorize another provider;
- owner approval cannot bypass G3/G4/G5/G6/G9/G11 or other applicable prerequisites.

## 4. Revised non-circular gate model

### 4.1 Gate responsibilities

| Gate | Purpose | Required artifact/claim | Does not authorize |
|---|---|---|---|
| G0 | Resolve exact target resource identity | Provider immutable IDs + OWNER_CONFIRMATION bound to authenticated principal | Broad reads, secret access or mutation |
| G1 | Establish owner principal identity and provider authority | OWNER_IDENTITY_ATTESTATION + provider authority binding | Resource scope or action |
| G2 | Approve evidence acquisition scope and exclusions | EVIDENCE_SCOPE_APPROVAL bound to acquisition plan digest | Secret-value read, app rows, provider mutation |
| G4 | Attest least-privilege read permissions | provider-specific permission evidence | Permission escalation or mutation |
| G12 | Approve one exact action | OWNER_APPROVAL bound to action plan digest | Any action outside plan/target/expiry |

The gate dependency graph is:

1. Candidate resource IDs may be collected from public metadata or supplied by the owner; this is provisional target discovery, not approval.
2. G1 authenticates the principal and establishes authority domain.
3. G0 binds that principal to exact provider immutable resource IDs through OWNER_CONFIRMATION.
4. G2 approves the exact read-only acquisition plan and exclusions.
5. G4 confirms the actual read-only permission profile before acquisition.
6. Evidence acquisition, validation, redaction and package review proceed.
7. Only if a later mutation is explicitly requested, prepare an action plan and obtain separate G12 OWNER_APPROVAL.
8. G13 performs fresh point-of-use preflight and revocation/expiry checks.
9. G14 performs only the approved operation; G15 independently verifies the after-state.

This removes the previous circularity: G1 is identity/authority, G0 is resource binding, G2 is read scope, and G12 is action authorization. None is inferred from another.

### 4.2 G0/G1 order clarification

G0 has two substates:
- G0-PROVISIONAL: candidate resource IDs are known but not yet owner-bound.
- G0-CONFIRMED: immutable provider IDs are bound to an authenticated principal by OWNER_CONFIRMATION.

G1 may be completed before G0-CONFIRMED. Public metadata or owner-supplied IDs may identify candidates before G1, but no private resource access is authorized by provisional discovery.

### 4.3 Scope approval vs action approval

G2 EVIDENCE_SCOPE_APPROVAL:
- read-only methods/endpoints;
- exact fields and target IDs;
- no secrets, application rows or mutations;
- bounded requests/time/resources;
- evidence package purpose.

G12 OWNER_APPROVAL:
- one exact action plan;
- target IDs and parameter digest;
- explicit operation allowlist;
- preconditions/postconditions/recovery;
- expiry/nonce and one-time use.

A G2 scope approval must never be accepted as G12 action approval.

## 5. Issuer authentication and signature protocol

The exact trust system is OPEN, but the contract must enforce:

- authenticated principal identity is verified independently of artifact content;
- the artifact binds to a nonce/challenge to resist replay;
- signatures bind exact serialized payload bytes and payload type;
- signer key ID is a lookup hint, not identity proof;
- key identity, authorization role and action scope are evaluated separately;
- issuer session and authority are revalidated at the time of use;
- revoked/expired identity or authority invalidates the artifact;
- payload transformation/normalization after signature verification cannot change the signed meaning;
- artifact digest and action/scope plan digest are exact and immutable.

A valid signature alone does not prove:
- provider account ownership;
- repository/workspace/project administration rights;
- authority to grant broader permissions;
- that the provider action was executed;
- that the resulting state is correct.

## 6. Revocation, expiry and replay protection

Each authority artifact has:
- unique artifact ID;
- nonce/event ID;
- issued_at;
- expires_at where applicable;
- issuer identity;
- subject digest;
- authority domain;
- revocation status source;
- consumed status for one-time approvals.

Rules:
- identity/session revocation blocks future use;
- resource authority change invalidates owner confirmation/scope approval for that resource;
- scope approval expiry blocks acquisition start; a long-running run must not continue past expiry without an explicit renewal;
- action approval must be checked immediately before G13/G14;
- one-time action approval is marked consumed after the provider operation is initiated, including unknown-outcome cases;
- unknown outcome requires reconciliation, not replay of the same approval;
- replayed nonce/artifact ID is rejected;
- plan digest change requires a new action plan and new approval.

## 7. Least-privilege permission mapping

| Provider | Read-only scope target | Explicitly excluded |
|---|---|---|
| GitHub source | repository metadata/contents read for exact repo and commit/tree/blob | contents write, pull request write, actions dispatch, secrets/variables read, administration write |
| GitHub policy | metadata/rulesets/administration read only if separately approved and required | ruleset/branch protection write, bypass changes |
| Render | exact workspace/service/deploy/group metadata and direct key-name inventory under a safe permission path | env/secret value read, service update, deploy/rollback, env mutation |
| Supabase Management API | scoped projects/database migration metadata read | project creation/configuration/migration apply |
| Supabase DB metadata | exact custom role/query set with no application-row SELECT and no broad membership | broad supabase_read_only_user, service role, postgres superuser, application table reads, writes |

If the provider requires stronger permission than the approved scope to obtain a field, the collector must omit the field and mark the claim PARTIAL/NOT_VISIBLE. It must not silently escalate.

## 8. Artifact-to-claim/gate mapping

| Artifact | Claims/gates | Authority effect |
|---|---|---|
| OWNER_IDENTITY_ATTESTATION | G1; supports owner identity claim candidate | principal identity only |
| OWNER_CONFIRMATION | G0; LINK-006 target mapping | exact resource intent/binding |
| EVIDENCE_SCOPE_APPROVAL | G2 | bounded read-only acquisition only |
| Provider permission attestation | G4; REP-009/CI-003 and new Render permission claim | exact credential/resource permission scope |
| REVIEWER_ATTESTATION | EVI-004/EVI-005; G11 | independent package review |
| VERIFIER_RECEIPT | EVI-001–003 and stage provenance; G5/G9 | what verifier executed and validated |
| OWNER_APPROVAL | EVI-006; G12 | exact action authorization only |
| PREFLIGHT_RECEIPT | G13 | current target/approval/permission/precondition check |
| ACTION_RECEIPT | G14 outcome | provider operation result, not verified postcondition |
| RECOVERY_RECEIPT | G8/G15 when applicable | recovery attempt and after-state reference |

## 9. Required negative tests

Future tests only; no tests or fixtures created.

### Identity
- valid GitHub principal but no Render workspace authority cannot confirm Render target;
- same display name with different immutable IDs is rejected;
- expired/revoked identity attestation cannot approve a scope;
- provider token possession without human identity proof is insufficient;
- one owner confirmation cannot silently extend to a newly added resource.

### Scope
- scope approval bound to one acquisition-plan digest fails if endpoint/field/target changes;
- read-only scope cannot authorize POST/PATCH/PUT/DELETE;
- scope approval cannot authorize env/secret values;
- scope approval cannot authorize Supabase application-row queries;
- scope approval expires during a long run and blocks continuation;
- missing permission produces PARTIAL, not scope escalation.

### Action
- reviewer attestation cannot satisfy OWNER_APPROVAL;
- G2 EVIDENCE_SCOPE_APPROVAL cannot satisfy G12;
- changed action parameters invalidate approval;
- changed target ID invalidates approval;
- expired/revoked/consumed nonce cannot be replayed;
- unknown provider outcome cannot trigger blind retry with same one-time approval;
- action receipt without independent after-state cannot close G15.

### Gate graph
- G0 provisional can exist before G1, but G0 confirmed requires G1;
- G2 cannot close before G0 confirmed and G1 authority;
- G12 cannot close before exact action plan/package/review prerequisites;
- G5 can close without G12 action approval;
- G12 does not automatically close G13/G14/G15.

## 10. Proposed finding codes

- AUTH001 — principal identity not authenticated.
- AUTH002 — provider/resource authority domain not established.
- AUTH003 — owner confirmation not bound to immutable resource IDs.
- AUTH004 — evidence scope approval missing or digest mismatch.
- AUTH005 — scope approval contains prohibited permission/action.
- AUTH006 — action approval used as identity/resource confirmation.
- AUTH007 — reviewer attestation used as owner approval.
- AUTH008 — action approval target/parameter digest changed.
- AUTH009 — authority artifact expired/revoked/consumed.
- AUTH010 — nonce/artifact replay detected.
- AUTH011 — provider permission exceeds approved read scope.
- AUTH012 — acquisition attempted after scope approval expiry.
- AUTH013 — scope approval presented as action approval.
- AUTH014 — one provider's authority inferred for another provider.
- AUTH015 — unknown outcome treated as permission to replay action.

## 11. Open decisions and blockers

1. Select authenticated owner identity channel and assurance requirements.
2. Define provider-specific role evidence for GitHub repository/org, Render workspace and Supabase org/project.
3. Decide whether OWNER_IDENTITY_ATTESTATION and EVIDENCE_SCOPE_APPROVAL are new ControlArtifact types or versioned subtypes.
4. Define signature algorithm, trust root, key rotation/revocation and identity binding.
5. Define scope approval maximum duration and renewal behavior.
6. Define exact provider read permission manifests and the safe Render/Supabase export boundary.
7. Reconcile new AUTH findings and candidate EVI-009/RND-011 claim additions with the existing registry.
8. Owner approval for G1-A remains pending; this document does not request it.

## 12. Current state and change boundary

- Documentation-only authority and approval separation protocol.
- No identity proof, owner confirmation, scope approval or action approval requested, created or recorded.
- No provider account/resource, credential, environment value, database role, migration or application row accessed.
- No schema, code, dependency, test, fixture, workflow, branch, PR, merge, database or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 13. Research references

- D-01 Batch 559 claim/gate consistency findings: architecture/564-d01-g1a-claim-registry-consistency-gate-coverage-contradiction-freshness-validation-batch559.md
- DSSE Protocol — exact payload bytes/type and signature semantics: https://github.com/secure-systems-lab/dsse/blob/master/protocol.md
- GitHub rulesets visibility and bypass-actor permission boundary: https://docs.github.com/en/rest/repos/rules
- Render environment-group metadata and safe key-name boundary: https://api-docs.render.com/reference/list-env-groups
- Supabase Management API scoped authentication: https://supabase.com/docs/reference/api/introduction

## 14. Next batch

**Batch 561 — D-01 G1-A Authority Artifact Schema, Trust Binding, Revocation and Anti-Replay Field-Level Contract.**

- Define exact field-level schema for OWNER_IDENTITY_ATTESTATION, OWNER_CONFIRMATION, EVIDENCE_SCOPE_APPROVAL and OWNER_APPROVAL.
- Define identity issuer binding, provider authority evidence and exact subject digest semantics.
- Specify revocation/expiry/consumption state machine and anti-replay invariants.
- Map artifact types to common ControlArtifact fields and claim/gate IDs.
- Documentation-only; no schema files, identity setup, approval request or implementation changes.
