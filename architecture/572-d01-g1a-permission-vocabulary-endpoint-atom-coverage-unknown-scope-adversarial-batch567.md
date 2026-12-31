# D-01 G1-A Permission Vocabulary Coverage Audit, Endpoint-to-Atom Exhaustiveness and Unknown-Scope Adversarial Catalogue — Batch 567

**Document ID:** MINDLOOM-ARCH-572  
**Research batch:** 567  
**Status:** IN_RESEARCH / DRAFT — endpoint-to-permission coverage audit; no adapters, fixtures or provider access  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–571  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch audits the selected GitHub, Render and Supabase acquisition endpoints against the Batch 566 canonical permission vocabulary.

The endpoint audit found three critical boundaries:

1. **GitHub Actions read is not a metadata-only permission.** The same permission covers workflow run/job metadata and log/artifact endpoints. If the no-raw-logs policy is absolute, an Actions-read credential has residual LOG_READ/ARTIFACT_READ capability and cannot be declared strict least-privilege without explicit residual-risk approval or an owner-sanitized export.
2. **Render environment variable endpoints are value-bearing.** The direct service environment-variable endpoint returns values; linked environment-group metadata omits envVars/secretFiles when the caller lacks permission to read values. Neither is a safe key-name-only inventory. Direct and group key names both require owner-sanitized exports.
3. **Supabase Database Read-only includes query execution.** It cannot be treated as catalog-only metadata access. Project settings and migration-history read scopes are separate; database metadata collection needs a restricted SQL role or owner-sanitized export.

The endpoint matrix below is exhaustive for the currently selected evidence scope, not for every endpoint offered by each provider. Any newly added endpoint must be registered before use.

## 2. Endpoint registry and conformance status

### 2.1 GitHub endpoint mapping

| Endpoint family | Required permission | Canonical atoms | Scope/visibility caveat | Current disposition |
|---|---|---|---|---|
| GET repository metadata | Metadata: read | IDENTITY_READ, RESOURCE_READ | Exact repo; private repo visibility follows principal role | ALLOW candidate |
| GET repo collaborators/permission | Metadata: read, subject to endpoint contract | MEMBERSHIP_READ | Does not by itself reveal every inherited organization role | PARTIAL until role graph |
| GET branch/ref | Contents/Metadata read per endpoint | RESOURCE_READ | Mutable ref; snapshot anchor required | ALLOW |
| GET commit/tree/blob/contents | Contents: read | SOURCE_READ | Pin commit/tree/blob; no write | ALLOW |
| GET classic branch protection | Administration: read | POLICY_READ | Requires adequate repo admin authority; do not escalate | OWNER EXPORT or PARTIAL |
| GET all repository rulesets | Metadata: read OR Rulesets: read | POLICY_READ | Includes repository ruleset list only; parent/org scope explicit | ALLOW candidate |
| GET active rules for branch | Metadata: read | POLICY_READ | Returns active rules; evaluate/disabled enforcement omitted | ALLOW candidate |
| GET repository rule suites | Administration: read OR Rulesets: read | POLICY_READ | Separate from ruleset configuration and active branch rules | CONDITIONAL |
| GET organization rulesets | Rulesets: read for org endpoint; org policy/role scope | POLICY_READ | Requires organization-level scope; parent inclusion and visibility explicit | OWNER EXPORT/PARTIAL if not visible |
| GET workflow runs | Actions: read | RUN_METADATA_READ | Same credential permission also exposes logs/artifacts | RESIDUAL CAPABILITY |
| GET workflow jobs/attempt jobs | Actions: read | RUN_METADATA_READ, RUN_RESULT_READ | Skipped/cancelled job states preserved | RESIDUAL CAPABILITY |
| GET workflow run/job logs | Actions: read | LOG_READ | Raw logs prohibited in this evidence scope | DO NOT CALL; residual permission remains |
| GET workflow artifacts | Actions: read | ARTIFACT_READ | Artifact may contain secrets/PII | DO NOT CALL; residual permission remains |
| GET branch rules active | Metadata: read | POLICY_READ | Not all configured disabled/evaluate rulesets | ALLOW candidate |
| GET repository secret/variable inventories | Actions/Secrets/Variables permission per endpoint | SECRET_VALUE_READ or ENV_KEY_NAME_READ only if proven name-only | Not needed for D-01 | EXCLUDE |

GitHub ruleset permission distinctions:
- Get all repository rulesets supports Metadata read or Rulesets read.
- Get rules for a branch requires Metadata read.
- List repository rule suites requires Administration read or Rulesets read.
- Classic branch protection requires Administration read.
Do not use a single generic "rulesets read" mapping for all endpoints.

**GITHUB Actions residual risk:** Actions read can read run/job metadata and log/artifact endpoints. Endpoint allowlisting prevents intended calls but does not remove credential capability. G4 cannot claim strict least privilege while this residual capability remains unapproved. Alternatives: owner-sanitized run/job metadata export or explicit risk acceptance bounded to the exact repo, credential and acquisition window.

### 2.2 Render endpoint mapping

| Endpoint/resource | Required scoped-key permission | Canonical atoms | Data/visibility | Current disposition |
|---|---|---|---|---|
| List services | Services: view services/config Read | RESOURCE_READ, CONFIG_READ | Service metadata; env value permission is a separate permission row | ALLOW candidate |
| Get service detail | Services: view services/config Read | RESOURCE_READ, CONFIG_READ | Confirm response projection does not include value-bearing env arrays under selected scope | ALLOW candidate |
| List deploys/get deploy | Deployment information Read | DEPLOY_STATE_READ | Deploy metadata/status/history | ALLOW candidate |
| List projects/environments | Projects and environments Read | RESOURCE_READ | Resource identity/config metadata | ALLOW candidate |
| List environment groups | Environment groups Read | RESOURCE_READ | Group metadata; envVars/secretFiles omitted without secret-value permission | ALLOW for metadata only |
| List service environment variables | Environment variables and secret files Read | SECRET_VALUE_READ | Returns values; linked groups excluded | DO NOT CALL |
| List group environment variables/secret files | Environment-group variables and secret files Read | SECRET_VALUE_READ | Values/content; no key-name-only projection | DO NOT CALL |
| View Postgres instance/config | Postgres instances Read | RESOURCE_READ, CONFIG_READ | DB metadata only | Conditional, only if claim requires |
| View Postgres credentials/connection details | Postgres credentials Read | DB_CREDENTIAL_READ | Passwords/connection strings | DO NOT GRANT/CALL |
| View service/workspace logs/events/metrics | Monitoring Read | LOG_READ, METRICS_READ | Logs may include secrets/PII | DO NOT GRANT/CALL by default |
| View workflows/task results | Workflows Read | RUN_METADATA_READ, RUN_RESULT_READ | Workflow metadata/results | Conditional |
| View workflow secrets | Workflow secrets Read | SECRET_VALUE_READ | Values/secret files | DO NOT GRANT/CALL |
| Run workflow task | Run workflow tasks Run | RUN_TASK | Triggers/cancels tasks | DO NOT GRANT |
| Trigger/cancel/rollback deploy | Run deployments | DEPLOY, ROLLBACK | Mutation/availability | DO NOT GRANT |
| Read workspace audit logs | Separate org audit-log key | AUDIT_READ | Org-wide audit surface | Separate approval only |

**Render environment-key decision:**
- The service env-var endpoint returns key/value objects and requires the environment-variable Read permission, which allows viewing values.
- The group list endpoint may omit envVars/secretFiles when the caller lacks permission to read values; omission is NOT_VISIBLE, not empty.
- No verified direct-service or group key-name-only endpoint exists in the current API evidence.
- Direct-service and linked-group key names require separate owner-sanitized exports with key names/presence/secret booleans only.
- If either export is unavailable, RND-006 or RND-007 remains PARTIAL/NOT_VISIBLE.
- Do not call value-bearing endpoints and then discard values; that still accesses prohibited secret material.

### 2.3 Supabase Management API endpoint mapping

| Scope/endpoint family | Required PAT scope | Canonical atoms | Data/visibility | Current disposition |
|---|---|---|---|---|
| GET project metadata/health | Project settings: Read only | RESOURCE_READ, CONFIG_READ | Project metadata | ALLOW candidate |
| List applied migration history | Migrations: Read only | MIGRATION_HISTORY_READ | Version/name history; no applied_at or remote SQL checksum unless exact endpoint exposes | ALLOW candidate |
| Get database metadata/OpenAPI/types | Database: Read only | DB_METADATA_READ | Metadata response | Conditional; verify endpoint semantics |
| Read-only query/execute_sql | Database: Read only | SQL_READ, APP_ROW_READ | Can return application rows | DO NOT GRANT/CALL in no-row scope |
| Project Environment Variables list | Project Environment Variables: Read only | SECRET_VALUE_READ | Value-bearing environment variable surface | DO NOT GRANT/CALL |
| Project Environment Secret Names list | Project Environment Secret Names: Read only | ENV_KEY_NAME_READ | Names only, if exact endpoint response remains name-only | Conditional |
| Project API keys | API keys: Read only | API_KEY_SECRET_READ | Key material | DO NOT GRANT/CALL |
| Data API JWT secret | Data API JWT secret: Read only | API_KEY_SECRET_READ | Signing secret | DO NOT GRANT/CALL |
| Edge Function secret list | Edge function secrets: Read only | SECRET_VALUE_READ | Secret values | DO NOT GRANT/CALL |
| Project logs/trace | Logs: Read only | LOG_READ | Potential secrets/user data | DO NOT GRANT/CALL by default |
| Edge Function body | Edge Functions: Read only | FUNCTION_BODY_READ | Source code | Not required for current D-01 |
| Organization/project members | Organization settings/role scopes | MEMBERSHIP_READ | Role evidence; endpoint scope must be exact | Conditional |
| Apply/patch/rollback/upsert migration | Migrations: Read and write | MIGRATION_WRITE | DB mutation | DO NOT GRANT |
| Production branch create/merge/push/deploy | Production branches: Read and write | SOURCE_WRITE, DEPLOY, RESOURCE_CREATE_DELETE | Mutation | DO NOT GRANT |

A scoped PAT can narrow to selected projects and permissions but cannot exceed the principal's current role. A legacy/full-access PAT maps to broad wildcard access and fails G4.

### 2.4 PostgreSQL role and query mapping

| Query/privilege | Canonical atoms | Required controls |
|---|---|---|
| System catalog metadata only | DB_METADATA_READ | approved query-set digest, exact role, read-only transaction, object allowlist |
| SELECT on application table | SQL_READ, APP_ROW_READ | prohibited |
| SELECT on view exposing application data | SQL_READ, APP_ROW_READ | prohibited; inspect view definition/ownership |
| EXECUTE SECURITY DEFINER function that reads app data | APP_ROW_READ, FUNCTION_BODY_READ as applicable | prohibited; call graph and owner privileges |
| SELECT through inherited pg_read_all_data | SQL_READ, APP_ROW_READ | prohibited; role membership closure |
| BYPASSRLS or service_role/postgres membership | APP_ROW_READ, ROLE_ADMIN | prohibited |
| DDL/DML/role grants | SQL_WRITE, ROLE_ADMIN | prohibited |

A database role with only direct catalog privileges is not accepted until inherited roles, PUBLIC, ownership, function execution and relation coverage are evaluated.

## 3. Claim-to-endpoint coverage

| Claims | Required endpoint/source | Coverage status |
|---|---|---|
| REP-001/002 | GitHub repository metadata | MAPPED |
| REP-003 | GitHub ref/commit/tree | MAPPED |
| REP-004/005/006 | GitHub Git objects/content | MAPPED |
| REP-007 | Classic branch protection | MAPPED BUT ADMIN-ROLE DEPENDENT |
| REP-008 | Repo/org rulesets and parent inclusion | MAPPED; ORG SCOPE MAY BE PARTIAL |
| REP-009 | GitHub credential permission manifest | MAPPED; requires owner/provider credential receipt |
| REP-010 | Active branch rules + classic protection | MAPPED; active rules do not include disabled/evaluate |
| CI-001 | Pinned workflow blob | MAPPED |
| CI-002 | Actions default permission policy | MAPPED |
| CI-003 | Effective run token permission | MAPPED BUT ACTIONS READ RESIDUAL LOG/ARTIFACT CAPABILITY |
| CI-004/005 | Workflow run/job endpoints | MAPPED BUT SAME RESIDUAL CAPABILITY |
| CI-006/007 | Test/benchmark receipts | NOT A PROVIDER PERMISSION ENDPOINT; requires independent run receipt |
| CI-008 | Audit coverage | NOT FULLY MAPPED; provider audit visibility/retention unresolved |
| RND-001 | Pinned render.yaml/config | MAPPED |
| RND-002/003/010 | Render workspace/service/project metadata | MAPPED; workspace role evidence separate |
| RND-004/005 | Deploy list/detail + current runtime confirmation | MAPPED; live revision requires separate health/runtime evidence |
| RND-006 | Owner-sanitized direct service key-name export | API ENDPOINT PROHIBITED; OWNER EXPORT REQUIRED |
| RND-007 | Owner-sanitized group key-name export | API metadata endpoint does not expose key-only inventory; OWNER EXPORT REQUIRED |
| RND-008 | Redaction scan/reviewer receipt | MAPPED AS LOCAL EVIDENCE |
| RND-009 | Sanitized runtime project-ref evidence | MAPPED; no env value read |
| DB-001/003 | Pinned config/migration source blobs | MAPPED |
| DB-002 | Supabase project metadata | MAPPED |
| DB-004 | Supabase migrations read scope | MAPPED |
| DB-005 | Catalog-only query set or owner export | PARTIAL until safe DB role/export is approved |
| DB-006–009 | Security catalog/role/privilege evidence | PARTIAL until exact DB role/query set and complete privilege closure approved |
| DB-010 | Function/schema metadata + migration history | MAPPED WITH LIMITED CATALOG PROJECTION |
| DB-011 | Pooler config + sanitized runtime config | MAPPED |
| DB-012 | Redaction and privacy receipt | MAPPED AS LOCAL EVIDENCE |
| LINK-001–006 | Paired source provider records + owner binding | MAPPED; dependent on source claims and identity |
| EVI-001/002/003 | Local digest/JCS/DSSE verification | MAPPED |
| EVI-004/005 | Trust/reviewer identity/authority | MAPPED BUT TRUST ROOT/REVIEWER POLICY OPEN |
| EVI-006 | Owner action approval | MAPPED; separate G12 |
| EVI-007 | Redaction receipt | MAPPED |
| EVI-008 | Complete bounded audit-surface evidence | NOT FULLY MAPPED; cannot claim global no-mutation |

## 4. Coverage result

Endpoint mapping is complete only for the selected endpoints and canonical actions listed above. It is not a proof of full provider permission closure because:
- GitHub Actions read has residual logs/artifacts;
- GitHub classic branch protection may require an admin principal;
- organization-level ruleset visibility can be incomplete;
- Render direct/group env key names are not safely exposed by current APIs;
- Render Monitoring and Postgres credentials permissions expose sensitive data;
- Supabase Database Read-only enables query execution;
- Supabase catalog/security visibility requires an approved safe role/export;
- audit evidence cannot prove actions outside its identity/surface/time scope.

**G4 status remains BLOCKED** until the owner accepts a permission profile with these residuals resolved or explicitly bounded and accepted where policy permits. A hard prohibition on secret/application-row access cannot be waived by ordinary risk acceptance.

## 5. Unknown-scope adversarial catalogue

| ID | Mutation/condition | Expected canonical result | Gate effect |
|---|---|---|---|
| U01 | GitHub API introduces new permission name | UNKNOWN | G4 OPEN |
| U02 | Actions read mapping omits logs/artifacts | conformance failure | G4 BLOCKED |
| U03 | Ruleset list permission differs from rule-suite permission | separate endpoint atoms | REP-008 PARTIAL until both mapped |
| U04 | Classic branch protection 403 | NOT_VISIBLE | REP-007 PARTIAL |
| U05 | Parent ruleset omitted | visibility gap | REP-008 PARTIAL |
| U06 | Render service env endpoint returns key/value | SECRET_VALUE_READ | RND-006 API path rejected |
| U07 | Render group response omits envVars due missing secret read | NOT_VISIBLE | RND-007 PARTIAL |
| U08 | Render Read only preset selected | composite secret/log/credential capability | G4 BLOCKED |
| U09 | Render Monitoring Read added | LOG_READ | G4 BLOCKED under no-log policy |
| U10 | Render Postgres credentials Read added | DB_CREDENTIAL_READ | G4 BLOCKED |
| U11 | Supabase Database Read-only added | SQL_READ + APP_ROW_READ | G4/G6 BLOCKED |
| U12 | Supabase Environment Variables Read added | SECRET_VALUE_READ | G4 BLOCKED |
| U13 | Supabase secret names endpoint starts returning values | mapping changes to SECRET_VALUE_READ | adapter invalidated |
| U14 | Supabase PAT scope is Legacy/full-access | wildcard scope | G4 BLOCKED |
| U15 | SQL role inherits pg_read_all_data | APP_ROW_READ | DB-008 REFUTED |
| U16 | SQL role has SECURITY DEFINER path to app data | APP_ROW_READ | DB-008 REFUTED |
| U17 | Provider endpoint is not in endpoint registry | UNSUPPORTED | acquisition blocked |
| U18 | Provider API version changed | INCOMPARABLE until adapter review | G4 OPEN |
| U19 | Source export has no permission manifest | NOT_EVALUATED | G4 OPEN |
| U20 | Credential can call prohibited endpoint despite collector allowlist | residual capability | owner/security decision; no strict least-privilege claim |

## 6. Corrective actions from this audit

- **CA-013:** Replace any Render direct-service key-name API claim with owner-sanitized export requirement. Documents 560, 561, 563, 567 and 571 updated to state the endpoint returns values and must not be called under the no-secret scope.
- **CA-014:** Treat GitHub Actions read as residual LOG_READ/ARTIFACT_READ capability; require owner-sanitized run metadata or explicit residual-risk decision.
- **CA-015:** Pin GitHub endpoint permission separately for repository rulesets, active branch rules and rule suites; do not collapse into one "Rulesets read" permission.
- **CA-016:** Exclude Render Monitoring Read, Postgres credentials Read, workflow secret Read and all env/group-env value Read from current collector profile.
- **CA-017:** Exclude Supabase Database Read-only, Project Environment Variables Read, API key secrets, JWT signing keys, Edge Function secrets and Logs from no-row/no-secret profile.
- **CA-018:** Mark DB-005/006/007/008/009 PARTIAL until a safe owner-approved metadata export or restricted SQL role proves complete visibility.
- **CA-019:** Require a source receipt for every endpoint/permission mapping and retain unknown permission atoms.
- **CA-020:** Require G4 to fail when endpoint registry, provider API version or permission adapter is unknown/incompatible.

## 7. Acceptance requirements

- [ ] Every endpoint in the acquisition plan appears in the endpoint registry.
- [ ] Every endpoint has exact provider/API version, permission requirement, canonical atoms and visibility caveats.
- [ ] Every provider permission is expanded to its complete capability set.
- [ ] No endpoint with SECRET_VALUE_READ, DB_CREDENTIAL_READ, APP_ROW_READ, SQL_WRITE or mutation capabilities is called under the current evidence scope.
- [ ] GitHub Actions residual LOG_READ/ARTIFACT_READ is explicitly resolved before G4.
- [ ] GitHub branch policy endpoints have separate permission mappings.
- [ ] Render direct/group key names use owner-sanitized exports only.
- [ ] Supabase catalog/security claims remain partial until safe role/export is approved.
- [ ] Unknown/new provider permissions block rather than default to READ.
- [ ] Every claim/gate has a complete endpoint/evidence source or an explicit PARTIAL/NOT_EVALUATED outcome.
- [ ] Independent reviewer approves endpoint registry and canonical atom mapping.

## 8. Current state and change boundary

- Documentation-only endpoint coverage audit and unknown-scope catalogue.
- Corrected Documents 560, 561, 563, 567 and 571 to prohibit direct Render env-variable endpoint use for key-name extraction; owner-sanitized exports are required for both direct and group keys.
- No provider endpoint was called; no GitHub/Render/Supabase account, credential, database role, environment value, secret or application row accessed.
- No adapter, vocabulary file, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 9. Research references

- GitHub repository rulesets and active branch rules: https://docs.github.com/en/rest/repos/rules
- GitHub rule suites: https://docs.github.com/en/rest/repos/rule-suites
- GitHub fine-grained PAT endpoint permissions: https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens
- Render API key permission matrix: https://render.com/docs/api-keys
- Render direct service env-var endpoint returns environment variables: https://api-docs.render.com/reference/get-env-vars-for-service
- Render environment group list and omitted envVars/secretFiles behavior: https://api-docs.render.com/reference/list-env-groups
- Supabase scoped PAT permission matrix: https://supabase.com/docs/guides/platform/personal-access-tokens
- Supabase Management API authentication: https://supabase.com/docs/reference/api/introduction
- PostgreSQL predefined roles: https://www.postgresql.org/docs/current/predefined-roles.html

## 10. Next batch

**Batch 568 — D-01 G1-A Evidence Export Sanitization, Owner-Supplied Manifest and Redaction Receipt Conformance Protocol.**

- Define owner-sanitized export format for GitHub Actions metadata, Render direct/group key names and Supabase catalog/security metadata.
- Specify pre-export and post-export redaction, field allowlists, source authenticity and completeness.
- Define export attestation, digest and reviewer conformance.
- Ensure no provider secret values, database rows, logs or private credentials are transferred.
- Documentation-only; no exports requested, credentials or provider access.
