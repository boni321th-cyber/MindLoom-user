# D-01 G1-A Provider Authority Evidence Mapping and Least-Privilege Role Proof Matrix — Batch 562

**Document ID:** MINDLOOM-ARCH-567  
**Research batch:** 562  
**Status:** IN_RESEARCH / DRAFT — provider authority and effective-permission mapping; no provider access or credential changes  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–566  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch maps the four authority artifacts to provider-specific principal, resource and effective-permission evidence.

The central security model is:

**Effective permission = principal's provider role ceiling ∩ credential/token scope ∩ resource scope ∩ endpoint permission requirement ∩ organization policy.**

For PostgreSQL, effective privileges additionally require recursive role-membership inheritance, ownership, PUBLIC grants, object grants, function execution, RLS/BYPASSRLS and SECURITY DEFINER path analysis. A credential labelled read-only is not enough.

Key provider findings:

- **GitHub:** fine-grained PATs and GitHub App installation tokens can be repository/resource scoped. Token permission cannot grant more than the principal already has. Branch protection detail requires repository Administration read and an adequately privileged principal; do not elevate merely to close G3. Actions read includes endpoints for runs, jobs and logs, so endpoint allowlisting and log prohibition are required.
- **Render:** scoped API keys are restricted to one workspace and per-resource permissions; the member role caps key permissions. The global Read only preset is unsafe for this task because it grants read access to environment variable/secret-file values, environment-group variable/secret-file values and Postgres credentials/connection details. Start from Clear all and selectively grant only required metadata/deploy read permissions.
- **Supabase:** scoped PATs are limited to selected orgs/projects and permissions cannot exceed the principal's role. Project settings read and Migrations read are separable from Database read-only. Database read-only exposes tools such as execute_sql; it is not safe for a no-application-row policy unless the SQL role itself is separately restricted. Avoid legacy full-access PATs and all secret/API-key-secret scopes.
- **No provider permission may be escalated automatically.** A field that cannot be observed under the approved least-privilege profile remains NOT_VISIBLE/PARTIAL.

No provider account, principal, key, credential, workspace, project or database was accessed or modified.

## 2. Effective permission proof model

### 2.1 Provider principal and credential are different identities

For every permission receipt, record separately:
- human/provider principal ID;
- provider account/organization/workspace/project ID;
- credential type and non-secret credential reference;
- credential issuer/creator;
- credential permission set;
- credential resource allowlist;
- principal role/permission ceiling;
- organization policy constraints;
- endpoint-specific required permission;
- observation time, expiry and revocation state.

Do not infer the principal's role from the credential name. Do not infer a credential's scope from a successful API call.

### 2.2 Permission composition

The evaluator must not simply union every permission seen. It must:
1. compute the principal's effective role/permission ceiling, including inherited roles;
2. intersect with the credential's explicit scopes;
3. intersect with resource allowlists;
4. apply provider organization policies/approval constraints;
5. confirm the endpoint's required permission;
6. preserve permission-dependent fields that remain hidden;
7. record any unknown component as UNPROVEN, not as unrestricted or absent.

For database roles, PostgreSQL role memberships may grant inherited privileges. The evaluator must compute effective role attributes and object privileges, not only direct grants.

### 2.3 Permission evidence levels

| Level | Evidence | What it proves |
|---|---|---|
| P0 | Credential metadata/name only | Nothing about effective access |
| P1 | Credential permission screen/manifest | Declared credential scopes |
| P2 | Principal/provider role evidence | Principal's provider permission ceiling |
| P3 | Resource-specific effective permission evaluation | Effective scope for named resource |
| P4 | Endpoint-specific authorization proof | A specific request was allowed/denied under a recorded identity/scope |
| P5 | Independent review of complete permission graph | Acceptance of exact permission receipt and limitations |

P4 successful GET does not prove unrelated endpoints are inaccessible. A complete least-privilege claim requires the full scope manifest and role ceiling, not only a positive test.

## 3. GitHub authority mapping

### 3.1 Principal identity and repository authority

Required evidence:
- authenticated GitHub principal ID and login as descriptive context;
- repository immutable ID and canonical full_name;
- organization/user owner identity;
- repository collaborator permission for the principal where visible;
- organization membership/role where relevant;
- fine-grained token or GitHub App installation permission manifest;
- installation repository allowlist;
- token expiry/revocation metadata.

GitHub documentation states a PAT can access only what the token owner can access, further restricted by token permissions. A token cannot grant the user additional access. Fine-grained PATs can be limited to one user/organization and selected repositories. Prefer a GitHub App for a long-lived integration where the use case supports it.

### 3.2 GH-SRC — source reader

Candidate minimum:
- repository Metadata: read;
- Contents: read;
- repository allowlist: exactly the selected repository;
- no write permission.

Permitted evidence:
- repository metadata;
- branch/ref, commit, tree and blob reads;
- workflow/migration source bytes at the pinned commit.

Prohibited:
- Contents write;
- Workflows write;
- Pull requests write;
- Administration write;
- Actions write;
- Secrets/Variables read;
- Deployments write;
- organization administration.

The currently connected GitHub principal was previously observed with connector-visible push=true. It must not be represented as a least-privilege read-only collector. A separate credential or owner-sanitized export is required.

### 3.3 GH-POLICY — branch policy and CI metadata

Candidate permissions by endpoint:
- Actions: read for workflow run/job metadata;
- Administration: read only if classic branch protection detail is required and principal already has adequate repository authority;
- Rulesets: read or Metadata read only where the exact endpoint supports it;
- Metadata: read.

Critical limitations:
- GitHub's fine-grained permission reference shows Actions read includes workflow run/job endpoints and log endpoints. The credential cannot be assumed to distinguish metadata from raw logs. Collector endpoint allowlist must forbid logs/artifacts by default; if that residual capability is unacceptable, use owner-sanitized run metadata or leave CI claims PARTIAL.
- Classic branch protection GET requires Administration read and repository admin-level authority as specified by the endpoint. Do not grant admin authority merely for evidence collection. If unavailable, use owner-sanitized export or keep REP-007 PARTIAL/NOT_VISIBLE.
- Ruleset list/detail and active branch rules are different endpoint families. Their permission/visibility requirements must be recorded per endpoint.
- The current GitHub fine-grained permission reference includes some read endpoints for environment secrets/variables. Do not add Secrets or Variables permissions to this profile.
- A successful repository Metadata GET does not prove all ruleset/organization policy visibility.

### 3.4 GitHub permission receipt

Required fields:
- principal_id;
- repository_id;
- organization_id where relevant;
- credential_kind (APP_INSTALLATION or FINE_GRAINED_PAT);
- credential_ref (opaque non-secret ID);
- repository_allowlist;
- permission_manifest with exact permission/access pairs;
- principal_role_evidence_ref;
- app installation ID and selected repository IDs if applicable;
- expiration/revocation status;
- API version;
- observation timestamp;
- limitations and endpoint allowlist;
- evidence class and reviewer status.

Never store token, private key, app secret, webhook secret or installation token.

## 4. Render authority mapping

### 4.1 Workspace principal and scoped API key

Render scoped API keys:
- are limited to one workspace;
- can be assigned fine-grained permissions per resource type;
- cannot exceed the creating member's role;
- can be revoked immediately;
- are shown in full only once and are secret credentials.

Required authority evidence:
- authenticated Render principal/account ID;
- workspace ID and organization identity;
- member role in that workspace;
- API key non-secret ID/name/reference;
- selected workspace scope;
- per-resource permission matrix;
- creator and observation time;
- expiry/revocation status if exposed;
- owner attestation that key scope is the intended one.

Do not use classic keys with access across every workspace for this inventory.

### 4.2 Unsafe global Read only preset

Render documentation's global Read only preset grants read access to every applicable resource. The fine-grained permission table confirms that Read may expose:
- service environment variable and secret-file values;
- workflow environment variables and secret-file contents;
- environment-group variable and secret-file values;
- Postgres connection strings and credentials;
- service logs, metrics and events.

Therefore **do not select the global Read only preset** for this evidence task.

Create a new key only after explicit owner approval, start from Clear all and add only the specific non-sensitive permissions required.

### 4.3 Candidate Render profile

| Resource permission | Candidate access | Reason | Prohibited |
|---|---|---|---|
| Services — view service/config | Read | service identity/config metadata | service create/update/delete |
| Deployment information | Read | deploy IDs/status/history | trigger/cancel/rollback |
| Projects/environments | Read only if required | exact environment mapping | create/update/move/protected-env changes |
| Environment groups — view group metadata | Read | group IDs/name/linkage | group variable/secret-file values |
| Environment variables and secret files | NONE | key names only from a separate safe tool/export | all value/content reads and writes |
| Environment-group variables/secret files | NONE | group key names require owner-sanitized export | all value/content reads and writes |
| Postgres instances/config | NONE unless owner-approved metadata is needed | no DB credentials/connection details | connection string/password read |
| Monitoring/logs | NONE by default | logs may contain secrets/PII | raw logs/export settings unless separate review |
| Workflows/secrets/task runs | NONE by default | workflow config may contain secrets | workflow secrets, task execution |
| Audit logs | separate org audit-log key only if required | audit evidence | no mutation; org-wide scope needs explicit approval |

If the selected Render API key cannot separate service config read from environment value read, do not use it for service config; use a sanitized owner export or mark affected claims PARTIAL. The permission table must be checked at key-creation time because provider permissions can evolve.

### 4.4 Render permission receipt

Required:
- principal/account ID;
- workspace_id;
- member role;
- scoped API key non-secret reference;
- permission manifest by resource type/action;
- selected workspace scope;
- evidence of no env/group-env/Postgres credential value read permission;
- no write/run permissions;
- created/observed/revoked times where available;
- owner-sanitized permission export digest;
- reviewer check.

A key that has the environment-variable Read permission is disqualified from the current no-secret-value acquisition scope even if the collector promises not to call that endpoint.

## 5. Supabase Management API authority mapping

### 5.1 Principal and scoped PAT

Supabase scoped PAT:
- is scoped to selected organizations, projects and permissions;
- narrows the user's existing authority and never grants more than the user role;
- may have a custom expiry;
- is preferable to a legacy/full-access PAT;
- is a secret credential and must never enter evidence/logs.

Required:
- principal/account identity;
- organization/project membership and role evidence;
- PAT non-secret reference/type;
- exact organization/project allowlist;
- permission scope matrix;
- expiry and revocation state;
- token scope digest and observation time.

### 5.2 Candidate Management API profile

| Scope | Candidate access | Endpoint/use | Explicit exclusion |
|---|---|---|---|
| Projects (account-wide) | Read only only if required for discovery | list projects | prefer one project scope once owner confirms |
| Project settings | Read only | project metadata/detail | all project setting writes |
| Migrations | Read only | migration history list/get | apply/rollback/upsert/patch migration |
| Connection pooling | Read only only if needed | pooler config | update config |
| Database config | Read only only if needed | non-secret config metadata | password/config writes |
| Organization settings/members | Read only only if owner authority mapping requires it | org role/member metadata | member role changes/invitations |
| Database | NONE for general execute_sql/query tools in no-row phase | metadata via owner export or separately restricted DB role | arbitrary SQL/read of application rows |
| API keys/API key secrets | NONE | no key material needed | project API keys/secrets reads |
| Auth config/signing keys | NONE | no auth secret/config required | JWT signing keys, auth secrets |
| Environment secrets | NONE | no values required | project env secret read |
| Edge function secrets | NONE | no values required | secret values |
| Logs | NONE by default | possible user/secret data | raw logs unless separately redacted and approved |
| Project/branch writes | NONE | no creation, pause, restore, deploy, merge or branch mutation | all mutation endpoints |

The Supabase PAT documentation lists Project settings Read and Migrations Read as distinct scopes. It also lists Database Read-only tools such as execute_sql, which can still expose application rows. Therefore a no-row-data evidence profile must not automatically grant Database Read-only. Migration history should use Migrations Read only; project metadata should use Project settings Read only; catalog/security evidence should use owner-sanitized exports or a separately reviewed custom database role.

### 5.3 Organization role and PAT scope

Supabase token scope cannot exceed the principal's organization/project role. Record both:
- principal's role/permissions;
- token's selected scope.

Do not infer project ownership from ability to call one read endpoint. If the principal role is Read-Only, token scopes cannot make it Owner/Admin. If the PAT is legacy/full-access, it is not accepted as least-privilege for this task.

### 5.4 Database SQL role is a separate credential domain

A Management API PAT is not the same as a PostgreSQL login role.

If a catalog-only database role is later approved, inspect:
- rolcanlogin, rolsuper, rolcreatedb, rolcreaterole, rolreplication, rolbypassrls;
- direct and inherited role memberships;
- ownership of schemas/tables/views/functions;
- PUBLIC grants;
- SELECT/USAGE/EXECUTE privileges;
- SECURITY DEFINER functions and callable paths;
- default privileges;
- RLS enabled/forced and policy coverage.

Reject:
- postgres;
- service_role;
- supabase_read_only_user;
- pg_read_all_data;
- pg_write_all_data;
- any role inheriting equivalent broad access;
- any role with BYPASSRLS or application-row SELECT.

A role with no direct table grants may still inherit them or execute a SECURITY DEFINER function that reads sensitive rows. Effective privilege closure is mandatory.

### 5.5 Supabase permission receipt

Required:
- principal ID;
- organization/project IDs;
- organization/project role;
- PAT type (SCOPED or LEGACY);
- permission scopes and access level;
- exact project allowlist;
- expiry/revocation;
- excluded scopes (API key secrets, Auth signing keys, env secrets, Database arbitrary SQL, application rows);
- migration/project endpoint allowlist;
- authority evidence and method refs;
- no token material;
- database role evidence as a separate receipt if DB access is later approved.

## 6. Provider permission proof matrix

| Proof dimension | GitHub | Render | Supabase Management API | Supabase SQL role |
|---|---|---|---|---|
| Human principal | GitHub user/App owner identity | Render account principal | Supabase account principal | DB login role is not human identity |
| Resource scope | repository/org installation | one workspace | selected org/project | one database/project |
| Principal role ceiling | repo/org role | workspace member role | org/project role | role attributes/membership |
| Credential scope | App installation permissions or fine-grained PAT | per-resource scoped key permissions | scoped PAT permission matrix | SQL grants/role membership |
| Secret-value exclusion | no Secrets/Variables permission | no env/group-env/Postgres credential read | no API key secrets/Auth/env secret read | no app-row SELECT or secret table access |
| Write exclusion | no write permissions | no service/deploy/env/workflow write/run | no migration apply/rollback/project writes | no DDL/DML/EXECUTE |
| Endpoint proof | accepted permission header + exact endpoint response | per-resource key permission matrix | scope table + exact endpoint requirement | catalog privilege graph + deny tests |
| Residual risk | Actions read can expose logs | Read preset exposes secrets; key scope must be granular | Database read-only includes query tools | role inheritance and SECURITY DEFINER |
| Status if hidden | PARTIAL/NOT_VISIBLE | PARTIAL/NOT_VISIBLE | PARTIAL/NOT_VISIBLE | PARTIAL/NOT_EVALUATED |

## 7. Authority receipt structure

Each provider authority receipt includes:
- authority_receipt_id;
- identity_attestation_ref;
- owner_confirmation_ref;
- provider and account/resource IDs;
- principal ID and role;
- credential reference/type;
- declared permission set;
- effective permission set;
- explicit denied/prohibited permission set;
- endpoint allowlist;
- scope/permission digest;
- source endpoint/export and API version;
- observed_at, expires_at and revocation source;
- evidence class;
- limitations;
- reviewer result.

The receipt must distinguish:
- declared credential scopes;
- principal's maximum role;
- effective intersection;
- tested endpoint result;
- untested endpoint capability.

A successful read request is only one endpoint test, not a full permission attestation.

## 8. Least-privilege acceptance rules

A provider permission profile is ACCEPTED only if:
1. exact principal identity is authenticated;
2. provider account/resource IDs match owner confirmation;
3. provider role ceiling is evidenced;
4. credential type/scope and resource allowlist are evidenced;
5. effective permission intersection is computed;
6. all required read endpoints are permitted;
7. secret-value and mutation permissions are absent;
8. endpoint-level residual capabilities are documented;
9. expiry/revocation can be checked at point of use;
10. independent reviewer accepts the permission receipt digest.

If the exact least-privilege profile cannot expose a required field:
- do not grant broader permission automatically;
- obtain an owner-sanitized export through an approved process;
- or keep the claim PARTIAL/NOT_VISIBLE and gate OPEN.

## 9. Provider-specific gate mapping

| Gate/claim | Required permission evidence |
|---|---|
| G0 / REP-001–004 | GitHub metadata/contents read for exact repository; owner confirmation |
| G3 / REP-007–010 | separate GitHub policy profile; Administration read only if already authorized; ruleset/active-rule visibility |
| G4 / REP-009, CI-003, candidate RND-011, DB-007/008 | provider principal role + credential scope + effective permission intersection |
| G5 / EVI-001–008 | verifier has no provider credentials; sandbox isolation receipt |
| G6 / DB-004–012 | Supabase Project settings/Migrations read; metadata-only exports; separately approved SQL role if required |
| G9 / EVI-001–007 | permission receipt and export provenance included in evidence package |
| G11 / EVI-004/005 | reviewer identity/authority independent from collector |
| G12 / EVI-006 | owner action approval, not provider read credential |
| G13 | recheck all relevant provider role/credential expiry/revocation and scope digests |

## 10. Proposed findings

- PERM001 — principal identity not separated from credential identity.
- PERM002 — credential scope not resource-limited.
- PERM003 — effective permission ceiling not computed.
- PERM004 — provider principal role exceeds or is unknown relative to requested permission.
- PERM005 — GitHub connected principal with push permission used as read-only collector.
- PERM006 — GitHub Actions read scope includes unapproved logs/artifacts capability.
- PERM007 — GitHub Administration read requested without owner/admin authority.
- PERM008 — Render global Read only preset used despite secret-value exposure.
- PERM009 — Render API key not limited to one confirmed workspace.
- PERM010 — Render env/group-env/Postgres credential read permission present.
- PERM011 — Render write/run/deploy permission present.
- PERM012 — Supabase legacy/full-access PAT used.
- PERM013 — Supabase Database Read-only granted despite arbitrary query/app-row exposure.
- PERM014 — Supabase API key secrets/Auth signing keys/env secrets read scope present.
- PERM015 — Supabase PAT scope exceeds exact project allowlist.
- PERM016 — SQL role inherits broad privileges or BYPASSRLS.
- PERM017 — SQL role can SELECT protected application relations.
- PERM018 — SQL role can reach protected data through views/functions/SECURITY DEFINER.
- PERM019 — successful endpoint request misrepresented as complete permission proof.
- PERM020 — hidden permission/role treated as absent or safe.
- PERM021 — credential expiry/revocation not checked at point of use.
- PERM022 — cross-provider authority inferred from one provider's role.

## 11. Acceptance tests

Future tests only; no tests or fixtures created.

### GitHub
- fine-grained PAT scoped to exact repo cannot access a second repo;
- principal lacks admin role and cannot read classic branch protection; claim remains PARTIAL;
- Actions read can access run logs, but collector policy rejects log endpoints;
- source reader lacks Contents write, Workflows write and Pull requests write;
- no Secrets/Variables permission is granted;
- permission header and exact endpoint requirements are recorded.

### Render
- scoped API key cannot access a second workspace;
- global Read only preset is rejected for this task;
- service/deploy read works while env/group-env/Postgres credential read is absent;
- member role ceiling limits key even if permission selection requests more;
- API key revoked immediately invalidates later reads;
- no verified direct-service key-name-only endpoint exists; the env-var endpoint returns values, so both direct and group key names require owner-sanitized exports;
- linked group metadata does not imply group key-name visibility.

### Supabase
- scoped PAT cannot access an unselected project;
- legacy/full-access PAT is rejected;
- Project settings Read only and Migrations Read only work independently;
- Database Read-only exposes execute_sql and is therefore not accepted for no-row collection without a restricted SQL role;
- API key secrets/Auth signing keys/env secret scopes remain absent;
- PAT cannot exceed user's organization/project role;
- SQL role membership closure detects inherited pg_read_all_data/service_role/postgres privileges;
- SECURITY DEFINER path to protected data blocks DB-008;
- exact role cannot SELECT any enumerated protected relation.

### General
- principal role and credential scopes are intersected, not unioned;
- missing role visibility produces PARTIAL;
- successful endpoint response cannot prove all other endpoints denied;
- provider permission expiry/revocation invalidates G4/G13;
- no secret/token value is present in receipts.

## 12. Open decisions and blockers

1. Owner confirms exact provider principals/accounts/workspaces/projects.
2. Decide GitHub App versus fine-grained PAT and exact repo/Actions/policy scopes.
3. Determine whether branch protection Administration read is already authorized; otherwise use owner export/PARTIAL.
4. Decide whether GitHub Actions read residual log capability is acceptable under endpoint allowlist.
5. Confirm Render member role and create a workspace-scoped key only after scope approval; never use global Read only preset.
6. Determine safe Render direct key-name and owner-sanitized group-key export boundary.
7. Confirm Supabase account role and use scoped PAT, not legacy/full-access.
8. Keep Supabase Database Read-only scope out of no-row-data acquisition unless a separate restricted SQL role is approved.
9. Decide owner-sanitized Supabase exports versus direct metadata role; no direct DB access is authorized.
10. Define final permission evidence schemas and role-mapping policy versions.
11. Add candidate RND-011/permission claim and reconcile G4.
12. No provider credential creation or scope change is authorized by this document.

## 13. Current state and change boundary

- Documentation-only provider authority and least-privilege matrix.
- No GitHub, Render or Supabase principal/account/resource queried.
- No token/API key/database role created, inspected, changed or revoked.
- No secret values, environment values, application rows or credentials accessed.
- No source, schema, code, dependency, test, fixture, workflow, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Research references

- GitHub fine-grained PAT permission matrix and endpoint requirements: https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens
- GitHub PAT scope and principal permission ceiling: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
- GitHub branch protection endpoint permission: https://docs.github.com/en/rest/branches/branch-protection
- Render scoped API keys and per-resource permissions: https://render.com/docs/api-keys
- Render fine-grained API key availability: https://render.com/changelog/fine-grained-api-keys-now-generally-available
- Supabase scoped PAT permission matrix and token scope semantics: https://supabase.com/docs/guides/platform/personal-access-tokens
- Supabase Management API authentication: https://supabase.com/docs/reference/api/introduction
- Supabase PostgreSQL role hierarchy and inherited grants: https://supabase.com/docs/guides/database/postgres/roles
- PostgreSQL predefined roles including pg_read_all_data: https://www.postgresql.org/docs/current/predefined-roles.html
- Supabase RLS and service_role bypass: https://supabase.com/docs/guides/database/postgres/row-level-security

## 15. Next batch

**Batch 563 — D-01 G1-A Provider Permission Drift, Credential Rotation and Point-of-Use Revalidation Protocol.**

- Define credential/role scope change detection and revocation monitoring.
- Specify rotation, expiry, key replacement and safe invalidation of evidence packages.
- Define G4/G13 point-of-use revalidation for GitHub, Render, Supabase PAT and SQL roles.
- Specify how permission changes invalidate dependent claims and gate states.
- Documentation-only; no credential creation/rotation, provider access or implementation changes.
