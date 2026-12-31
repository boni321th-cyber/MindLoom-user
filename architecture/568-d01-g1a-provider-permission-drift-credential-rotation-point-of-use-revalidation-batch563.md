# D-01 G1-A Provider Permission Drift, Credential Rotation and Point-of-Use Revalidation Protocol — Batch 563

**Document ID:** MINDLOOM-ARCH-568  
**Research batch:** 563  
**Status:** IN_RESEARCH / DRAFT — credential drift and revalidation protocol; no credential rotation or provider access  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–567  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Batch 562 defines the initial provider permission matrix. This batch defines how permission evidence remains current when credentials, principal roles, resource ownership, endpoint scopes or provider policies change.

The core rules are:

1. Permission evidence is time-bounded and must be revalidated at G4 and immediately before G13/G14.
2. Credential scope and principal role are independently mutable. Effective permission must be recomputed from both.
3. A credential rotation creates a new credential identity and permission receipt; it does not inherit the old receipt.
4. Revocation, expiry, role loss, resource transfer or scope change invalidates current-use claims immediately when observed.
5. Historical evidence is immutable. It remains valid as a statement about its original observation interval but cannot authorize current access/action.
6. Supabase scoped PAT permissions are fixed at creation; changing scope requires a replacement token. Supabase also re-evaluates current principal role on every request.
7. Render key revocation is documented as immediate; workspace member-role changes adjust the key's effective access.
8. GitHub token lifetimes differ by credential type; a credential can remain valid while its owner's resource access changes. Recheck both token validity and effective principal permission.

No credential was created, rotated, tested, revoked or accessed in this batch.

## 2. Permission drift taxonomy

| Drift ID | Change | Immediate effect |
|---|---|---|
| PD01 | Credential expired | All dependent permission claims STALE/REVOKED |
| PD02 | Credential revoked/deleted | All current-use claims invalid |
| PD03 | Credential scope broadened | Least-privilege claim fails until reviewed; package scope invalid |
| PD04 | Credential scope narrowed | Previously supported claims may become NOT_VISIBLE/PARTIAL |
| PD05 | Principal role downgraded/removed | Effective permission recomputed; affected claims stale |
| PD06 | Principal role upgraded | Does not automatically authorize broader collection; scope approval unchanged |
| PD07 | Repository/workspace/project ownership transferred | Resource authority and owner confirmation invalidated |
| PD08 | Resource moved to another account/org/workspace | Resource identity/authority re-confirmation required |
| PD09 | Organization policy changes | Effective permission recomputed |
| PD10 | Provider API permission semantics change | Endpoint profile and policy version must be re-reviewed |
| PD11 | New secret-value read permission appears | Acquisition profile fails closed |
| PD12 | New write/run/deploy permission appears | Acquisition profile fails closed |
| PD13 | Key/token rotation | New credential ID and permission receipt required |
| PD14 | Credential leak/compromise suspected | Immediate revocation/containment workflow; no normal overlap |
| PD15 | DB role membership/grant/ownership changes | Full effective privilege closure recomputed |
| PD16 | DB role gains BYPASSRLS/pg_read_all_data/service_role path | No-row-data claim REFUTED or BLOCKED |
| PD17 | Trust root/signing key revoked | Authority artifacts signed by affected key cannot authorize new action |
| PD18 | Identity provider session/authentication revoked | New owner approvals blocked; existing action approval rechecked |

A broader credential is not a substitute for missing permission evidence. An upgraded role cannot silently expand an existing EVIDENCE_SCOPE_APPROVAL.

## 3. Drift monitoring inputs

Each permission profile records which sources can reveal changes:

### GitHub
- fine-grained PAT/app installation permission manifest;
- token expiry/revocation/installation state;
- principal's repository/org permission;
- repository transfer/rename/ownership state;
- organization policy and fine-grained token approval state;
- endpoint-specific permission requirements and accepted-permission response headers;
- GitHub audit evidence where the owner-approved scope provides it.

### Render
- scoped API key workspace ID and per-resource permission matrix;
- creating principal's workspace member role;
- key revocation state;
- workspace/resource transfer and membership changes;
- service/group/deploy resource IDs;
- environment-value read permission and Postgres credential read permission remain explicitly absent.

### Supabase
- scoped PAT identity, expiry, organization/project allowlist and permission matrix;
- principal's current organization/project role;
- PAT revocation/deletion status;
- project transfer/organization membership changes;
- Management API endpoint permission requirements;
- SQL role attributes, memberships, grants, ownership, PUBLIC privileges, RLS and function paths for any separately approved database role.

Audit logs/webhooks are supplementary drift signals. They do not replace a point-of-use read because event coverage, delivery, retention or endpoint visibility may be incomplete.

## 4. Revalidation schedule and triggers

### 4.1 Mandatory checkpoints

| Checkpoint | Required validation | Gate effect |
|---|---|---|
| Credential issuance | identity, principal role, credential scope, resource allowlist, expiry | G4 can begin only after receipt passes |
| Before every acquisition run | current credential validity, principal role, scope digest, target IDs | new run blocked if mismatch |
| During long-running acquisition | expiry/approval window and drift event checks | stop at expiry or observed scope change |
| After acquisition | re-read permission/role and resource anchors | package PARTIAL/STALE if scope changed during run |
| Before package finalization | verify all pages were collected under same credential/role/scope profile | mixed profiles cannot form one COMPLETE package |
| G13 preflight | current principal role, credential validity/revocation, exact scope, target IDs, approval status | mandatory fresh revalidation |
| Immediately before G14 | final action credential and owner approval validity | any drift blocks action |
| After rotation/revocation | verify old credential no longer authorizes the permitted probe | rotation/revocation receipt required |

### 4.2 Proposed freshness limits

Preserve Batch 533/558 initial proposals as unapproved values:
- credential permission evidence: no older than 5 minutes for ordinary collection and rechecked immediately at G13/G14;
- resource-role/ownership evidence: no older than 5 minutes for privileged action preflight;
- main ref: no older than 60 seconds at action preflight;
- mutable service/deploy state: no older than 5 minutes, with immediate re-read for action;
- DB identity/schema/migration evidence: no older than 15 minutes for ordinary package evaluation, and re-read immediately before any database action;
- immutable historical source digests: no time expiry while integrity and source identity remain verifiable.

These are not provider guarantees. If a provider exposes an event-driven revocation or role change, it invalidates evidence immediately regardless of TTL.

## 5. Provider-specific drift and rotation rules

### 5.1 GitHub

Credential types differ:
- fine-grained PAT: configurable expiry (documented up to one year or no expiration), manually revocable;
- GitHub App user access token: short-lived (documented eight-hour lifetime) and automatically expires or can be manually revoked;
- GitHub App installation token: short-lived and installation/permission dependent;
- classic PAT/OAuth tokens: longer-lived and broader; not preferred for this acquisition.

Rules:
- prefer GitHub App installation token or fine-grained PAT with exact repository allowlist;
- never use the current push-capable connector principal as a read-only collector;
- capture credential type, non-secret ID/reference, permissions, repository allowlist and expiry;
- re-evaluate principal's repository/org permission at every acquisition and before action;
- org policy/token approval changes invalidate permission claims;
- if repo transfers or principal loses access, stop; token scope does not preserve access;
- if Actions permission changes, re-evaluate CI claims and raw log exposure;
- if Administration read is removed, REP-007 becomes NOT_VISIBLE/PARTIAL;
- token expiration/revocation invalidates future requests but does not rewrite historical evidence.

Rotation:
1. owner approves a replacement credential profile;
2. create a new credential outside the verifier/evidence package;
3. attest exact permission manifest and repository allowlist;
4. perform one harmless, allowlisted metadata GET;
5. compare effective permissions against the approved profile;
6. switch the collector to the new credential;
7. revoke the old credential;
8. verify the old credential is no longer accepted without retaining its value;
9. issue new permission receipt and new evidence run/package.

Do not create overlapping old/new credentials for an incident response. Planned rotation may use a bounded transition only if owner-approved and both scopes are identical or narrower; never allow two credentials with different target scopes to feed one run.

### 5.2 Render

Documented behavior:
- scoped API keys are limited to one workspace;
- the workspace member role caps key permissions;
- changing member role changes the key's effective access;
- revoking a key takes effect immediately;
- the key value is shown only once.

Rules:
- monitor both API key permission manifest and workspace member role;
- any role change triggers effective permission recomputation;
- any permission change requires a new signed permission receipt;
- any new env/group-env/Postgres credential read permission disqualifies the key for the current no-secret scope;
- any write/run/deploy permission disqualifies the key for read-only acquisition;
- workspace transfer/membership change invalidates OWNER_CONFIRMATION and resource authority;
- do not infer revocation from an API 401/403 alone; record the safe error class and confirm through the owner-authorized key inventory/revocation receipt.

Rotation:
1. owner creates a new workspace-scoped key from Clear all;
2. select only approved resource permissions;
3. record the non-secret key reference and permission export;
4. run a harmless metadata GET on the exact workspace;
5. switch the collector;
6. revoke the old key;
7. verify old key rejection and new key scope;
8. create a new permission receipt and evidence run.

If the old key may be compromised, revoke immediately; do not keep it alive for continuity.

### 5.3 Supabase Management API PAT

Documented behavior:
- scoped PAT can be limited to selected organizations/projects and permissions;
- a scoped PAT cannot exceed the user's current role;
- token permissions are fixed at creation; changing scope requires deleting/replacing the token;
- custom expiry is supported; token usage tracking may be delayed;
- a legacy/full-access token carries access across all projects/orgs the user can reach, including future projects.

Rules:
- use only scoped PAT; never use legacy/full-access PAT for the evidence collector;
- use project-specific scope and only required Project settings/Migrations read permissions;
- do not include Database Read-only if it enables arbitrary SQL or application-row access;
- exclude API key secrets, Auth signing keys, environment secret values, Edge Function secrets and write scopes;
- re-check the principal's role on each request; losing project/org access also removes token access;
- token usage tracking is not a real-time revocation signal;
- if permission scope must change, create a new token; do not assume in-place modification;
- expiry/revocation invalidates future reads; prior evidence remains historical.

Rotation:
1. owner approves exact new scope/expiry;
2. create a new scoped PAT limited to the same or narrower project set;
3. verify permission matrix and principal role;
4. perform one allowlisted project metadata or migration-history GET;
5. switch the collector;
6. delete/revoke the old PAT;
7. verify old token rejection and new token's project scope;
8. create new permission receipt and evidence run.

The PAT value must never be copied into chat, source, log or evidence. Use a secret manager/local environment injection under owner control; verifier receives only sanitized receipts.

### 5.4 Supabase PostgreSQL role

Role drift must be checked independently from Management API PAT scope.

Recompute:
- role flags (LOGIN, SUPERUSER, CREATEDB, CREATEROLE, REPLICATION, BYPASSRLS);
- role membership graph and INHERIT behavior;
- schema/table/view/sequence/function grants;
- ownership and owner bypass;
- PUBLIC grants;
- default privileges;
- SECURITY DEFINER function call graph within the approved scope;
- RLS enabled/forced and policy coverage.

Any change to role membership, grants, ownership, BYPASSRLS, function security or protected relation inventory invalidates DB-008/DB-009 and dependent G4/G6 claims.

No automatic repair or privilege revocation is authorized. If a role becomes broader than approved, stop collection, mark permission claims REFUTED/PARTIAL, and notify owner through the approved channel.

## 6. Credential rotation state machine

Proposed rotation states:
- ROTATION_NOT_REQUIRED;
- ROTATION_PROPOSED;
- OWNER_APPROVED;
- NEW_CREDENTIAL_CREATED;
- NEW_SCOPE_VERIFIED;
- COLLECTOR_SWITCHED;
- OLD_CREDENTIAL_REVOKED;
- OLD_CREDENTIAL_REJECTION_VERIFIED;
- ROTATION_COMPLETE;
- ROTATION_FAILED;
- COMPROMISE_CONTAINMENT.

Transitions:
1. planned rotation requires explicit owner approval;
2. replacement is created only with exact approved scope;
3. new permission receipt passes before switch;
4. old credential is revoked after successful switch, unless compromise requires immediate revoke first;
5. old credential rejection is verified;
6. new run/package is created; old package remains immutable;
7. any unknown rotation outcome blocks collection until reconciled.

For suspected compromise:
- immediately revoke/disable the affected credential through the owner/provider control plane;
- do not attempt normal continuity or overlap;
- invalidate permission claims and all current-use action approvals depending on that credential;
- review provider audit evidence for the incident window;
- create replacement only after owner approval and incident containment.

## 7. Permission drift event and receipt schema

Every drift/rotation event records:
- drift_event_id;
- provider/resource/account IDs;
- principal_id;
- credential non-secret reference/type;
- previous permission digest;
- new permission digest (if available);
- role/organization policy digest before/after;
- event source (provider audit event, owner receipt, permission re-read, expiry calculation);
- observed_at and effective_at where provider exposes it;
- change type;
- affected claims/gates;
- revocation/rotation event references;
- reviewer/owner disposition;
- no credential or secret values.

If the provider cannot expose a change event, the receipt says event_source=PERIODIC_REVALIDATION and does not claim exact change time.

## 8. Claim and gate invalidation matrix

| Drift event | Claims affected | Gate effect |
|---|---|---|
| GitHub source credential revoked/expired | REP-001–004 if new read needed; historical REP-004 remains immutable | G0/G4/G13 |
| GitHub principal loses repository access | REP-007–010, CI-002/003 and current acquisition claims | G3/G4/G13 |
| GitHub Actions permission changes | CI-002/003/004/005; CI-008 if audit coverage changes | G4/G8/G9 |
| GitHub branch protection permission lost | REP-007/010 become NOT_VISIBLE | G3/G13 |
| Render member role changes | RND-002/003/004/005/006/007/010 and permission receipt | G0/G4/G5/G8/G13 |
| Render key gains env/secret read | RND-008 and no-secret assurance; acquisition profile rejected | G4/G5/G9 |
| Render key gains write/run/deploy | acquisition permission claim REFUTED | G4/G13; stop |
| Render key revoked | future Render reads NOT_EVALUATED/FAILED | G4/G8/G13 |
| Supabase PAT expires/revoked | DB-002/004 and future provider evidence; historical records retained | G4/G6/G13 |
| Supabase principal role changes | DB-002/007/008/009/011 and permission receipt | G4/G6/G13 |
| Supabase PAT scope broadens | least-privilege claim REFUTED until re-reviewed | G4/G5/G9 |
| DB role gains inherited SELECT/BYPASSRLS | DB-008/009/012 | G4/G6/G9 BLOCKED |
| DB schema/security grants change | DB-005/006/007/008/010/011 | G6/G13 |
| Owner identity or provider authority revoked | OWNER_CONFIRMATION and EVI-006 action approval | G0/G1/G2/G12/G13 |
| Trust root/signing key revoked | EVI-003/004/005 and all authority artifacts signed by affected key | G9/G11/G12 |

Historical package records remain verifiable but may be marked SUPERSEDED_FOR_CURRENT_USE. Do not mutate old evidence or claim digests.

## 9. G4 and G13 point-of-use algorithm

### G4 — acquisition permission gate
1. Verify identity attestation and provider authority.
2. Resolve immutable resource IDs.
3. Read current principal role/permission evidence.
4. Read current credential permission manifest and expiry/revocation.
5. Compute effective permission intersection.
6. Compare against the approved EVIDENCE_SCOPE_APPROVAL.
7. Confirm prohibited permissions are absent.
8. Record permission receipt and limitations.
9. Close G4 only if every provider profile is sufficient and least-privilege.

### G13 — action preflight
1. Verify exact package digest and reviewer acceptance.
2. Verify OWNER_APPROVAL digest, target IDs, operation scope, expiry and nonce status.
3. Re-read current provider principal role and credential status.
4. Recompute effective permission and compare to the approved action profile.
5. Re-read target resource IDs and mutable anchors.
6. Re-read branch policy/deploy/database state required by the action.
7. Confirm no new secret/data exposure or policy drift.
8. Confirm recovery path and idempotency.
9. Record PREFLIGHT_RECEIPT.
10. Any mismatch, expiry, revocation, uncertainty or hidden permission blocks G13.

A G13 pass is short-lived and single-use for the approved action window. It is not reusable after a target, plan, permission or state change.

## 10. Proposed findings

- DRF001 — permission evidence expired at acquisition/action time.
- DRF002 — principal role changed since permission receipt.
- DRF003 — credential scope digest changed.
- DRF004 — credential revoked or expired.
- DRF005 — resource ownership/transfer invalidated authority.
- DRF006 — new prohibited secret-value permission detected.
- DRF007 — new write/run/deploy permission detected.
- DRF008 — old credential remained valid after planned rotation.
- DRF009 — new credential scope differs from approved profile.
- DRF010 — credential overlap exceeded approved window.
- DRF011 — Supabase PAT scope assumed mutable in place.
- DRF012 — legacy/full-access PAT used.
- DRF013 — Render member-role change not reflected in effective permission.
- DRF014 — GitHub token valid but principal/resource role changed.
- DRF015 — SQL role membership/grant/ownership drift not detected.
- DRF016 — database role gained BYPASSRLS/pg_read_all_data/service_role path.
- DRF017 — token usage tracking treated as real-time revocation proof.
- DRF018 — audit event absence treated as no permission drift.
- DRF019 — historical evidence overwritten instead of superseded.
- DRF020 — G13 used stale permission receipt or expired approval.
- DRF021 — old permission receipt reused after rotation.
- DRF022 — credential value/token appears in rotation evidence or logs.

## 11. Acceptance tests

Future tests only; no tests or fixtures created.

- GitHub fine-grained PAT expires; current-use claims become stale while historical source blob evidence remains valid.
- GitHub principal loses repo access while token remains nominally unexpired; effective permission fails.
- GitHub App user token expires at documented lifetime; renewal creates a new permission receipt.
- Render member role downgraded; key effective permission shrinks.
- Render key revoked; subsequent request fails and old permission claim invalidates.
- Render key modified to include environment-variable Read; no-secret acquisition fails closed.
- Supabase PAT expires/revoked; project/migration reads fail without fallback escalation.
- Supabase user loses project role; PAT cannot retain project access.
- Supabase PAT scope changes require replacement; no in-place scope mutation is assumed.
- SQL role gains inherited pg_read_all_data or BYPASSRLS; DB-008 becomes REFUTED.
- role grant changes between G4 and G13; action is blocked.
- permission evidence expires during acquisition; run stops and cannot finalize COMPLETE.
- token rotates between pages; pages from two credentials cannot be merged into one COMPLETE run.
- planned rotation verifies new scope before old token revocation; compromise path revokes immediately.
- unknown rotation outcome cannot be treated as success or retried blindly.
- G13 fails if approval, permission, resource ID or state anchor changes.
- old evidence package remains immutable and is marked superseded for current use.

## 12. Open decisions and blockers

1. Owner approval for any credential creation, permission change, rotation or revocation.
2. Exact provider audit/change-event surfaces and coverage.
3. Exact revalidation interval for each permission class beyond the provisional 5-minute ceiling.
4. GitHub App versus fine-grained PAT and token lifecycle profile.
5. Render scoped-key inventory/export and revocation proof path.
6. Supabase scoped PAT replacement/revocation evidence path.
7. Database role monitoring query set and owner-approved catalog export.
8. Permission drift event schema and global finding registry integration.
9. New PERM claim family and G4 mapping require claim registry update.
10. No provider credentials or role changes are authorized by this batch.

## 13. Current state and change boundary

- Documentation-only credential drift, rotation and point-of-use revalidation protocol.
- No GitHub, Render or Supabase credential created, inspected, rotated, revoked or used.
- No provider account/resource, DB role, environment value, secret or application row accessed.
- No schema, code, dependency, test, fixture, workflow, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Research references

- GitHub credential types, lifespan and revocation options: https://docs.github.com/en/organizations/managing-programmatic-access-to-your-organization/github-credential-types
- GitHub fine-grained PAT permissions and principal limits: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
- Render scoped API keys, immediate revocation and member-role cap: https://render.com/docs/api-keys
- Render API key authentication and revocation: https://api-docs.render.com/reference/authentication
- Supabase scoped PATs, expiry, fixed scopes and current-role checks: https://supabase.com/docs/guides/platform/personal-access-tokens
- Supabase scoped PAT general availability and scope replacement: https://supabase.com/changelog/scoped-personal-access-tokens-ga
- Supabase token usage tracking and expiry: https://supabase.com/changelog/38248-personal-access-tokens-expiration-usage-tracking
- Supabase role hierarchy and PostgreSQL privilege inheritance: https://supabase.com/docs/guides/database/postgres/roles

## 15. Next batch

**Batch 564 — D-01 G1-A Permission Drift Threat Model, Rotation Failure Scenarios and Recovery Acceptance Matrix.**

- Threat-model credential theft, scope escalation, role changes, delayed revocation, audit gaps and stale preflight.
- Define failure injection and exact fail-closed outcomes for each provider.
- Specify safe rotation recovery when new credential creation or old credential revocation has an unknown outcome.
- Define independent proof that old credentials are revoked and new scopes remain least-privilege.
- Documentation-only; no credential, provider, identity, test or implementation changes.
