# D-01 G1-A Permission Vocabulary Registry, Provider Adapter Conformance and Semantic Version Migration Rules — Batch 566

**Document ID:** MINDLOOM-ARCH-571  
**Research batch:** 566  
**Status:** IN_RESEARCH / DRAFT — canonical permission vocabulary and adapter specification; no adapter code or fixtures created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–570  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Batch 565 defines deterministic permission receipts. This batch proposes the canonical permission vocabulary, provider-specific mapping rules, adapter conformance requirements and version migration controls.

The key decision is **conservative capability mapping**:
- a provider permission maps to every capability it can expose, not only the endpoint the collector intends to call;
- a broad permission cannot be narrowed by an application-side endpoint allowlist alone;
- unknown permission names map to UNKNOWN and block least-privilege acceptance;
- a permission mapping must preserve raw provider names and the source API version;
- new provider/API vocabulary versions require explicit migration and conformance tests.

The vocabulary separates confidentiality, integrity and availability capabilities. READ is not automatically safe: reading logs, secret values, application rows or database credentials can violate the evidence policy without any write permission.

## 2. Canonical vocabulary registry proposal

### 2.1 Identity and metadata capabilities

| Canonical code | Meaning | Risk domain |
|---|---|---|
| IDENTITY_READ | Read provider principal/account identity metadata | Identity |
| RESOURCE_READ | Read resource identity and descriptive metadata | Confidentiality |
| CONFIG_READ | Read non-secret resource configuration | Confidentiality |
| SOURCE_READ | Read source code/configuration bytes | Confidentiality |
| POLICY_READ | Read branch/security/access policy metadata | Confidentiality |
| MEMBERSHIP_READ | Read membership/role assignments | Confidentiality |
| AUDIT_READ | Read provider audit event metadata | Confidentiality |
| METRICS_READ | Read non-sensitive usage/health metrics | Confidentiality |

### 2.2 Operational evidence capabilities

| Canonical code | Meaning | Risk domain |
|---|---|---|
| RUN_METADATA_READ | Read workflow/task/run metadata | Confidentiality |
| RUN_RESULT_READ | Read task/job outputs and result metadata | Confidentiality |
| LOG_READ | Read raw or structured logs | Confidentiality |
| ARTIFACT_READ | Download build/test/run artifacts | Confidentiality |
| DEPLOY_STATE_READ | Read deployment identity/status/history | Confidentiality |
| ENV_KEY_NAME_READ | Read environment key names and presence/secret flags only | Confidentiality |
| SECRET_VALUE_READ | Read environment variable/secret-file/secret value | Critical confidentiality |
| DB_CREDENTIAL_READ | Read database passwords/connection strings/credentials | Critical confidentiality |
| MIGRATION_HISTORY_READ | Read applied migration version/name history | Confidentiality |
| DB_METADATA_READ | Read schema/catalog metadata without application rows | Confidentiality |
| SQL_READ | Execute/read arbitrary SQL query results | Critical confidentiality |
| APP_ROW_READ | Read application/student/lesson/assessment rows | Critical confidentiality |
| FUNCTION_BODY_READ | Read server/function source bodies | Confidentiality |
| API_KEY_SECRET_READ | Read API keys, signing keys or service credentials | Critical confidentiality |
| STORAGE_OBJECT_READ | Read object/storage contents | Confidentiality |

### 2.3 Mutation and control capabilities

| Canonical code | Meaning | Risk domain |
|---|---|---|
| SOURCE_WRITE | Write repository/source content | Integrity |
| POLICY_WRITE | Change branch protection/rulesets/security policy | Integrity |
| MEMBERSHIP_WRITE | Change roles/memberships | Integrity |
| CONFIG_WRITE | Change service/project configuration | Integrity |
| ENV_VALUE_WRITE | Set/update/delete environment values/secrets | Integrity |
| MIGRATION_WRITE | Apply/patch/rollback/upsert database migrations | Integrity |
| SQL_WRITE | Execute SQL that can mutate database state | Integrity |
| ROLE_ADMIN | Grant/revoke database/provider roles and privileges | Integrity |
| DEPLOY | Trigger or promote deployment | Integrity/Availability |
| ROLLBACK | Roll back/revert deployment or database state | Integrity/Availability |
| RUN_TASK | Trigger/cancel workflow/task/job | Integrity/Availability |
| RESOURCE_CREATE_DELETE | Create/delete/transfer/pause/restore provider resources | Integrity/Availability |
| SERVICE_DISRUPTION | Restart, suspend, scale or disable a service | Availability |

### 2.4 Composite and conditional capabilities

A provider permission may map to multiple canonical capabilities. Examples:
- GitHub Actions read maps RUN_METADATA_READ and may also map LOG_READ/ARTIFACT_READ if those endpoints are included in the permission.
- Render service Read maps RESOURCE_READ/CONFIG_READ and, where environment values are included by the provider permission matrix, SECRET_VALUE_READ.
- Render workflow Read may map RUN_METADATA_READ/RUN_RESULT_READ and workflow-secret value access.
- Supabase Database Read-only maps DB_METADATA_READ and SQL_READ/APP_ROW_READ where arbitrary read-only query execution is enabled.
- Supabase Project Environment Variables Read maps environment-value access if values are returned; Project Environment Secret Names Read maps ENV_KEY_NAME_READ only if the endpoint is name-only.
- Supabase API key, JWT signing secret and Edge Function secrets Read map API_KEY_SECRET_READ/SECRET_VALUE_READ.

Composite mapping is the union of every capability the permission enables, not the subset used by one collector execution.

## 3. Permission dimensions and atom model

A permission atom is:

- provider;
- raw_provider_permission;
- canonical_permission_code;
- provider_resource_type;
- resource_id/scope;
- action/access level;
- effect (ALLOW/DENY/CONDITIONAL/UNKNOWN);
- source (principal role, credential scope, resource ACL, organization policy, endpoint requirement);
- mapping_rule_id/version;
- API/version context;
- conditions and visibility;
- confidentiality/integrity/availability classification.

A permission may be:
- declared by a credential;
- inherited from a principal role;
- granted by a resource ACL;
- restricted by an organization policy;
- required by an endpoint.

Do not merge these source classes into one undifferentiated permission list.

## 4. Provider adapter mapping matrix

### 4.1 GitHub adapter

| Raw permission/role | Canonical mapping | Notes |
|---|---|---|
| Metadata: read | IDENTITY_READ, RESOURCE_READ | Repository metadata and resource identity |
| Contents: read | SOURCE_READ | Source bytes; no write |
| Contents: write | SOURCE_WRITE | Prohibited |
| Administration: read | POLICY_READ, MEMBERSHIP_READ where endpoint exposes | Branch protection detail; may require admin principal role |
| Administration: write | POLICY_WRITE, MEMBERSHIP_WRITE, RESOURCE_CREATE_DELETE | Prohibited |
| Rulesets: read | POLICY_READ | Preserve repo/org scope and parent visibility |
| Rulesets: write | POLICY_WRITE | Prohibited |
| Actions: read | RUN_METADATA_READ, RUN_RESULT_READ, LOG_READ, ARTIFACT_READ | Conservative mapping due run/job/log/artifact endpoint access |
| Actions: write | RUN_TASK, CONFIG_WRITE | Prohibited |
| Secrets/Variables: read | API_KEY_SECRET_READ/SECRET_VALUE_READ or ENV_KEY_NAME_READ only if endpoint contract is explicitly name-only | Default conservative mapping is sensitive read |
| Pull requests: write | SOURCE_WRITE/RESOURCE_CREATE_DELETE | Prohibited |
| Deployments: write | DEPLOY | Prohibited |

Rules:
- repository Metadata and Contents read are distinct permissions.
- Branch protection Administration read is not inferred from repository Metadata read.
- Ruleset list and active branch rules need separate endpoint mapping.
- Actions read must retain LOG_READ/ARTIFACT_READ residual capability even if the collector never downloads logs.
- If a permission mapping differs by GitHub App vs fine-grained PAT, maintain separate adapter profiles.

### 4.2 Render adapter

| Raw permission/action | Canonical mapping | Notes |
|---|---|---|
| View services/config | RESOURCE_READ, CONFIG_READ | Safe only if env values are excluded by permission selection |
| View environment variables/secret files | SECRET_VALUE_READ | Prohibited for current evidence scope |
| Create/update/delete services | CONFIG_WRITE, RESOURCE_CREATE_DELETE | Prohibited |
| View deployments | DEPLOY_STATE_READ | Read only |
| Trigger/cancel/rollback deploy | DEPLOY, ROLLBACK | Prohibited |
| View environment groups | RESOURCE_READ | Group metadata only |
| View environment-group variable/secret-file values | SECRET_VALUE_READ | Prohibited |
| Set environment-group variable/secret-file values | ENV_VALUE_WRITE | Prohibited |
| View Postgres credentials/connection info | DB_CREDENTIAL_READ | Prohibited |
| View workflow/task results | RUN_METADATA_READ, RUN_RESULT_READ | Logs/secret exposure assessed separately |
| View workflow secrets | SECRET_VALUE_READ | Prohibited |
| Run workflow task | RUN_TASK | Prohibited |
| Read workspace audit logs | AUDIT_READ | Separate org audit key and scope |

Rules:
- Render global Read only is a composite profile; do not map it to a safe generic READ.
- Start from Clear all and grant only approved resource-specific permissions.
- Service Read and environment-variable Read are distinct rows; the dedicated environment-variable Read permission maps to SECRET_VALUE_READ, not ENV_KEY_NAME_READ.
- A key's effective permission is capped by the creating member role.
- No verified Render key-name-only endpoint is currently mapped. Owner-sanitized export is a source evidence path, not a provider API permission atom.
- Render scoped key is bound to one workspace; classic key is broader and not accepted by default.

### 4.3 Supabase Management API adapter

| Raw scope | Canonical mapping | Notes |
|---|---|---|
| Project settings: Read only | RESOURCE_READ, CONFIG_READ | Project metadata |
| Project settings: Read and write | CONFIG_WRITE, RESOURCE_CREATE_DELETE, SERVICE_DISRUPTION | Prohibited |
| Migrations: Read only | MIGRATION_HISTORY_READ | Version/name history |
| Migrations: Read and write | MIGRATION_WRITE | Prohibited |
| Database: Read only | DB_METADATA_READ, SQL_READ, APP_ROW_READ | Conservative because read-only query/execute_sql is exposed |
| Database: Read and write | SQL_READ, APP_ROW_READ, SQL_WRITE, ROLE_ADMIN | Prohibited |
| Project Environment Variables: Read only | SECRET_VALUE_READ unless proven key-only | Prohibited |
| Project Environment Secret Names: Read only | ENV_KEY_NAME_READ | Only if endpoint returns names only |
| API keys: Read only | API_KEY_SECRET_READ | Prohibited |
| Data API JWT secret: Read only | API_KEY_SECRET_READ | Prohibited |
| Edge function secrets: Read only | SECRET_VALUE_READ | Prohibited |
| Logs: Read only | LOG_READ | Prohibited by default |
| Edge Functions: Read only | FUNCTION_BODY_READ | Source confidentiality |
| Organization settings: Read only | RESOURCE_READ, MEMBERSHIP_READ | Scope/role metadata only |
| Production branch Read and write | DEPLOY, RESOURCE_CREATE_DELETE, CONFIG_WRITE | Prohibited |

Rules:
- scoped PAT permissions are fixed at creation; changing scope requires replacement.
- principal role and PAT scope are both checked.
- legacy/full-access PAT maps to broad wildcard permissions and fails.
- Database Read-only is not metadata-only.
- endpoint mappings must be pinned to the current PAT scope matrix version.

### 4.4 PostgreSQL adapter

Map:
- role attributes to ROLE_ADMIN/SUPERUSER/BYPASSRLS capabilities;
- SELECT to SQL_READ and, for protected application relations, APP_ROW_READ;
- INSERT/UPDATE/DELETE/TRUNCATE to SQL_WRITE;
- CREATE/ALTER/DROP/ownership to ROLE_ADMIN or schema mutation;
- EXECUTE to function-specific capability, with SECURITY DEFINER path expansion;
- role membership to inherited capability edges;
- PUBLIC privileges to every applicable role;
- RLS policies to row-scope constraints only where their semantics are fully evaluated.

A role that can read metadata but not application rows must be proven against a complete relation inventory and all effective privilege paths. Unknown relations/roles produce UNKNOWN.

## 5. Adapter conformance requirements

Every adapter must provide:
- adapter_id/version;
- supported provider API versions;
- endpoint-to-permission mapping table;
- raw-to-canonical mapping table;
- composite capability expansion;
- unknown/unsupported permission behavior;
- principal-role mapping;
- credential-scope mapping;
- resource-scope mapping;
- deny/conditional policy semantics;
- evidence class and source provenance requirements;
- known visibility gaps;
- conformance fixture digest;
- independent review receipt.

### 5.1 Positive fixtures
- one fixture for each raw permission that maps to one canonical capability;
- one fixture for each composite permission;
- one fixture for each principal role and inheritance case;
- one fixture for resource-scoped and org-wide permissions;
- one fixture for condition/deny behavior.

### 5.2 Negative fixtures
- unknown raw permission;
- case-changed raw token;
- permission with ambiguous API version;
- credential scope broader than approved resource;
- role inherited from organization/team membership;
- secret-value capability hidden behind a composite Read;
- permission that allows write/run despite label "read only";
- permission endpoint unavailable;
- source record incomplete or stale;
- unknown provider version.

Expected behavior is UNKNOWN/BLOCKED, not nearest-match or silent ignore.

## 6. Semantic version and compatibility rules

### 6.1 Version dimensions

Maintain independent versions for:
- permission vocabulary;
- provider API contract;
- provider adapter;
- provider permission matrix;
- claim/gate policy;
- canonicalization/digest format.

Do not overload one version field to represent all six.

### 6.2 Compatibility classes

| Change | Compatibility | Required action |
|---|---|---|
| Add a new canonical permission code | Additive schema change, semantically unsafe for old adapters | Unknown until adapter maps it |
| Rename canonical code | Breaking | New major vocabulary version and migration |
| Split one code into multiple codes | Breaking semantic refinement | Recompute historical comparison only with source evidence |
| Merge codes | Breaking loss of precision | Preserve old raw atoms and migration provenance |
| Provider adds a permission | Potential privilege expansion | New adapter version; unknown until mapped |
| Provider changes endpoint requirement | Breaking for effective permission | Revalidate affected endpoint/claim/gate |
| Provider API version changes without semantic difference | Conditional | Conformance test and explicit adapter compatibility declaration |
| Provider API version changes with unknown behavior | Incomparable | G4/G13 blocked |
| Change JCS/digest domain | Breaking integrity format | New digest version; never silently rehash signed artifacts |
| Add field with default | Only safe if default is semantically neutral | Review and migration fixture |

### 6.3 Migration protocol
1. Freeze old vocabulary/adapter versions and their fixture digests.
2. Fetch new official provider permission/API docs.
3. Diff endpoint permission requirements and permission matrix.
4. Add raw tokens and candidate canonical mappings.
5. Add positive/negative conformance fixtures.
6. Run dual mapping on sanitized fixtures, not live credentials.
7. Review every newly added capability and residual risk.
8. Bump adapter/vocabulary versions.
9. Recompute permission receipts only from retained raw sanitized source evidence or new owner-approved exports.
10. Mark old receipts INCOMPARABLE if source fields are insufficient.
11. Re-evaluate affected claims/gates; no automatic promotion to SUPPORTED.
12. Obtain independent reviewer acceptance before the new adapter is used.

Never rewrite old signed permission artifacts in place.

## 7. Unknown and unsupported permission behavior

- Unknown raw token → canonical UNKNOWN.
- Unknown API version → adapter unsupported.
- Missing permission field → NOT_VISIBLE/NOT_RETURNED according to source.
- Unknown condition → UNKNOWN.
- Composite permission not fully mapped → UNKNOWN.
- Provider docs disagree or endpoint docs conflict → adapter status REVIEW_REQUIRED.
- Incomplete role inheritance → effective permission UNKNOWN.
- Unknown residual capability → least-privilege gate remains OPEN.

No fallback mapping to generic READ, ADMIN or "safe by default" is permitted.

## 8. Proposed findings

- VOC001 — raw permission has no canonical mapping.
- VOC002 — composite provider permission not fully expanded.
- VOC003 — adapter version missing or unsupported.
- VOC004 — provider API permission requirement changed.
- VOC005 — unknown permission treated as harmless read.
- VOC006 — provider raw token lost during normalization.
- VOC007 — principal role inheritance omitted.
- VOC008 — deny/conditional policy ignored.
- VOC009 — API-version compatibility asserted without conformance.
- VOC010 — vocabulary breaking change lacks major version.
- VOC011 — old signed receipt rewritten during migration.
- VOC012 — permission mapping changed without fixture/reviewer.
- VOC013 — GitHub Actions read residual log/artifact capability omitted.
- VOC014 — Render Read only composite profile treated as safe.
- VOC015 — Supabase Database Read-only treated as metadata-only.
- VOC016 — Supabase secret/API key scopes not mapped to sensitive read.
- VOC017 — PostgreSQL PUBLIC/inherited/SECURITY DEFINER path omitted.
- VOC018 — unknown permission/role/condition silently dropped.
- VOC019 — canonical permission set ordering unstable.
- VOC020 — claim/gate comparison crosses incompatible vocabulary versions.

## 9. Acceptance tests

Future tests only; no tests or fixtures created.

- every permission code has exact definition, risk domain and source;
- every provider permission maps to one or more canonical atoms;
- every composite permission expands to its full capability set;
- GitHub Actions read includes LOG_READ/ARTIFACT_READ residual capability;
- Render global Read only fails due secret-value capability;
- Supabase Database Read-only includes SQL_READ/APP_ROW_READ;
- Supabase Project Environment Secret Names maps only to ENV_KEY_NAME_READ when endpoint is verified name-only;
- unknown permission maps UNKNOWN and blocks G4;
- unknown API version cannot compare manifests;
- role membership and PUBLIC grants expand effective privilege set;
- SECURITY DEFINER path to protected data is detected;
- vocabulary split/rename requires breaking version migration;
- old signed receipt remains byte-identical after migration;
- adapter migration with incomplete source evidence marks INCOMPARABLE;
- conformance fixture digest and reviewer receipt are required for adapter release.

## 10. Open decisions and blockers

1. Freeze canonical vocabulary code list and exact definitions.
2. Freeze provider endpoint/API version matrix.
3. Verify exact current GitHub/Render/Supabase permission matrices at implementation time.
4. Decide whether provider permission adapters are part of D-01 core or separately versioned packages.
5. Define risk rating and residual capability acceptance policy.
6. Define PostgreSQL role/grant/function closure coverage.
7. Define adapter fixture corpus and independent reviewer.
8. Reconcile VOC001–VOC020 with global finding registry.
9. No provider credential or permission change is authorized by this document.

## 11. Current state and change boundary

- Documentation-only permission vocabulary and adapter conformance specification.
- No canonical vocabulary file, adapter, schema, fixture or evaluator created.
- No provider account/resource, credential, database role, secret or application row accessed.
- No source, dependency, test, workflow, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Research references

- GitHub fine-grained PAT permission matrix: https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens
- Render API key permission matrix: https://render.com/docs/api-keys
- Supabase scoped PAT permission matrix: https://supabase.com/docs/guides/platform/personal-access-tokens
- PostgreSQL predefined roles: https://www.postgresql.org/docs/current/predefined-roles.html
- PostgreSQL role membership and privilege semantics: https://www.postgresql.org/docs/current/role-membership.html
- RFC 8785 — JCS canonicalization: https://www.rfc-editor.org/rfc/rfc8785.html

## 13. Next batch

**Batch 567 — D-01 G1-A Permission Vocabulary Coverage Audit, Endpoint-to-Atom Exhaustiveness and Unknown-Scope Adversarial Catalogue.**

- Audit all currently selected provider endpoints against the canonical vocabulary.
- Identify any endpoint permission whose capability expansion is missing or under-specified.
- Define adversarial fixtures for composite read scopes, inherited roles, unknown API versions and permission changes.
- Prove every endpoint is either fully mapped or explicitly blocked/unsupported.
- Documentation-only; no adapter code, credentials, provider access or implementation changes.
