# D-01 G1-A Provider-Specific EvidenceRecord Field Contracts and Export-to-Schema Mapping — Batch 555

**Document ID:** MINDLOOM-ARCH-560  
**Research batch:** 555  
**Status:** IN_RESEARCH / DRAFT — provider field contract and provenance mapping; no schema files or exports created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–559  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch maps the provider-specific EvidenceRecord families from Batch 553 to documented acquisition surfaces and the common field contract from Batch 554.

The key design outcomes are:

1. **GitHub:** repository identity, Git tree/source anchors, branch protection, rulesets and Actions runs are separate evidence surfaces. Classic branch protection and rulesets are not interchangeable. A missing bypass-actor list cannot be recorded as an empty list because GitHub documents permission-dependent visibility.
2. **Render:** workspace, service, deploy, environment-group linkage and direct service variables are separate API inventories. Group metadata can be listed without reading values, but no verified key-name-only group-variable endpoint exists in the current connector/API evidence. Group key names require an owner-sanitized export or the group-key claim remains PARTIAL. Never collect values.
3. **Supabase:** Management API project metadata and migration history are distinct from SQL/catalog/security observations. The documented migration-history endpoint returns version and name; it does not establish a migration SQL checksum or an applied-at timestamp. Catalog/security evidence requires a separately authorized, read-only metadata query/export contract.
4. **Completeness:** every provider acquisition records endpoint/API version, exact resource scope, permission profile, pagination state, observation time and visibility limitations. A successful HTTP response is not proof that every requested field was visible.
5. **Data minimization:** no secret values, secret hashes, database rows, learner records, raw logs or unrestricted request/response bodies enter the evidence package.

This is a specification-only batch. No provider account was queried, no export was requested, and no schema or code was created.

## 2. Provider evidence acquisition model

Every provider record must be produced from a declared acquisition plan:

1. Resolve and confirm immutable target resource identity.
2. Select the documented read endpoint(s) and required read permissions.
3. Capture provider/API version and authenticated permission profile without storing credentials.
4. Fetch all pages with bounded page size, cursor validation and retry budget.
5. Record raw response artifact digest only after approved redaction; do not retain unbounded raw bodies.
6. Project an allowlist of schema fields; discard secrets and unrelated fields.
7. Record field availability, pagination completeness, resource anchor and limitations.
8. Validate provider-specific cross-field invariants.
9. Link the record to its source export, query-set or Git object evidence.
10. Emit a sanitized record and redaction receipt.

A provider error, permission denial, omitted field, inaccessible parent-level policy or incomplete cursor chain must not be silently converted into an empty collection.

## 3. GitHub evidence mapping

### 3.1 REPOSITORY record

Primary acquisition surfaces:
- repository metadata endpoint;
- branch/ref and commit/tree endpoints;
- Git tree/blob endpoints for immutable source evidence.

Required fields:
- provider = GITHUB;
- repository_id as immutable numeric ID serialized as a string;
- canonical full_name as descriptive locator;
- visibility;
- default_branch;
- archived/disabled state where returned;
- observed_ref;
- commit_sha and tree_sha for a frozen source snapshot;
- path_set_digest and tree_truncated;
- pagination_complete;
- API version and observed_at.

Rules:
- repository_id is the resource identity; full_name can change after rename/transfer.
- branch name is a mutable pointer, not a source snapshot.
- record the resolved commit SHA and tree SHA, not only main or a branch name.
- tree truncation means the inventory is PARTIAL; do not infer missing paths are absent.
- Git blob object IDs and independently computed SHA-256 of raw bytes remain separate fields.
- For source files, preserve path, mode, Git object ID, raw byte length and SHA-256; do not normalize line endings before hashing.

### 3.2 GITHUB_POLICY record

Policy surfaces must be kept distinct:

| Surface | What it can establish | Required limitation |
|---|---|---|
| Classic branch protection | Classic protected-branch settings for an exact branch | Endpoint permission and 404 semantics must be recorded |
| Repository rulesets | Repository ruleset metadata and configuration | Parent inclusion flag and enforcement state required |
| Branch active rules | Rules that actively apply to a named branch, including applicable repository/organization sources | Evaluate/disabled rules are not returned |
| Ruleset bypass actors | Bypass actor identities/modes when visible | GitHub only returns bypass_actors to callers with write access to the ruleset |

Required fields:
- repository_id, full_name and exact branch/ref;
- branch_metadata_protected where returned;
- classic_protection_status: PRESENT, NOT_FOUND, NOT_VISIBLE, NOT_EVALUATED or ERROR;
- classic_protection_fields as a typed allowlisted projection;
- ruleset IDs, source_type, source, target, enforcement, conditions and rules;
- includes_parents flag and targets filter;
- active branch rules and source metadata;
- bypass_actor_visibility: VISIBLE, REDACTED/NOT_VISIBLE, NOT_RETURNED or NOT_EVALUATED;
- permission_profile_ref;
- pagination state and observed_at.

Critical interpretation:
- HTTP 404 for classic branch protection does not by itself prove branch unprotected; record endpoint result, branch existence, permission and product applicability separately.
- A ruleset list with includes_parents=false cannot support a claim about all inherited organization rules.
- Branch active-rules endpoint omits rulesets with evaluate or disabled enforcement; this is a documented endpoint behavior, not a complete inventory of all configured rulesets.
- An absent bypass_actors field must not be serialized as an empty array.
- A visible bypass actor list still needs exact endpoint/permission provenance.
- Never infer required review, status checks, force-push restrictions or bypass policy from repository visibility or UI screenshots alone.

### 3.3 GITHUB_CI record

Primary acquisition surfaces:
- workflow run listing/get endpoints;
- workflow file content at the exact source commit;
- job and check-run detail endpoints where needed.

Required fields:
- repository_id;
- workflow_path and workflow blob SHA;
- workflow_run_id and run_attempt;
- job_id/name for job-level evidence;
- head_sha and event_type;
- status and conclusion as separate provider fields;
- created/updated/run_started/run_completed timestamps only where returned;
- workflow permission declaration digest;
- effective token permission evidence reference only where an authorized endpoint exposes it;
- pagination/filter parameters and observed_at.

Rules:
- status and conclusion are not interchangeable. A run can be queued/in_progress without conclusion.
- A successful run must be tied to exact head_sha, workflow file blob, run_attempt and relevant jobs.
- Listing workflow runs is paginated; record per_page/page or cursor and prove terminal pagination.
- GitHub documents per_page maximum 100 for workflow runs; store the requested limit and all page receipts.
- A run-level success does not prove every workflow/job was executed if jobs were skipped or filtered.
- A workflow's declared permissions are not proof of the token's effective permissions in every execution context.
- Never store raw logs, secrets, token values or complete job environment.

### 3.4 GitHub source-to-evidence traceability

| Evidence field | Source evidence | Claim use |
|---|---|---|
| repository_id/full_name | repository metadata response | Target identity |
| commit_sha/tree_sha | exact ref/commit/tree response | Immutable source snapshot |
| path_set_digest/tree_truncated | complete tree listing | Source inventory completeness |
| classic protection | exact branch protection endpoint | Classic policy claim |
| ruleset metadata | ruleset listing/detail with includes_parents | Ruleset configuration claim |
| active branch rules | branch active-rules endpoint | Effective rules for named branch |
| bypass visibility | exact ruleset detail + caller permission evidence | Bypass visibility limitation |
| workflow_run_id/head_sha/conclusion | exact workflow run response | CI result claim |
| workflow blob SHA | Git blob at head commit | Workflow definition identity |

## 4. Render evidence mapping

### 4.1 RENDER_WORKSPACE record

Required fields:
- workspace_id;
- workspace_name as descriptive metadata;
- owner/account identity where returned and approved;
- service_ids;
- environment_group_ids;
- project/environment IDs if part of the selected API surface;
- pagination completeness and observed_at.

Rules:
- workspace identity is workspace_id, not workspace name.
- Record only IDs needed to establish ownership/linkage.
- A list of services is complete only when every cursor/page is consumed and the terminal condition is verified.
- If the API token cannot see a resource, record permission limitation; do not assert the resource does not exist.

### 4.2 RENDER_SERVICE record

Required fields:
- workspace_id;
- service_id;
- service_name/type;
- linked_repo_full_name and branch/ref where returned;
- runtime, region and plan where returned;
- service status/suspended state;
- service configuration revision or updated_at where exposed;
- environment/project IDs where applicable;
- direct_env_key_inventory_ref;
- linked_environment_group_ids;
- health-check path only if returned and required for a claim;
- observed_at.

Rules:
- service_id is immutable identity; name is descriptive.
- runtime, region and plan are provider-returned values; do not infer from source repository or deployment logs.
- A service's environment is assembled from direct service variables and linked groups; these inventories are separate.
- A linked group ID proves linkage only; it does not prove every group key is visible or effective.
- Service config update timestamp is not equivalent to deployment completion time.

### 4.3 RENDER_DEPLOY record

Required fields:
- workspace_id, service_id and deploy_id;
- commit_sha if deployment is linked to Git;
- deploy status;
- live/current marker only where provider returns an explicit state;
- created/started/completed timestamps only where exposed;
- previous_live_deploy_id if provider exposes it;
- trigger/source metadata where exposed;
- observed_at.

Rules:
- distinguish created, queued, build started, deploy started, live, failed, cancelled and completed provider states exactly as documented by the API version.
- Do not translate unknown status values into success.
- A deploy marked live at one observation can cease to be live later; preserve snapshot time.
- A successful deploy record is not an application health or correctness claim. Health requires a separate check and exact observation.
- Do not infer instance rollout completion if API does not expose per-instance state.

### 4.4 RENDER_ENV_NAMES record

The direct service environment-variable endpoint is sensitive because it returns environment variable values; it must not be called under the no-secret-value evidence scope. The linked environment-group list endpoint establishes group identity/linkage only. It may omit variable/secret-file arrays when the caller lacks permission to read values; this omission is NOT_VISIBLE, not an empty list. Neither endpoint is a safe key-name-only inventory.

Required fields per item:
- source_kind: DIRECT_SERVICE or LINKED_GROUP;
- service_id;
- environment_group_id for group-sourced entries;
- key_name;
- present = true;
- secret = provider-returned boolean;
- value_captured = false.

Rules:
- Render documents that listing a service's environment variables returns only variables belonging directly to that service and excludes variables from linked environment groups; the response includes variable values. Do not call this endpoint under the current no-secret-value evidence scope.
- The list-environment-groups endpoint exposes group metadata; its response omits envVars/secretFiles unless the caller has permission to read their values. It is not a key-name-only inventory.
- Do not call service/group variable endpoints with broader secret-value permissions merely to enumerate names.
- Direct-service and linked-group key names require separate owner-generated sanitized exports containing key names and presence/secret booleans only; otherwise each corresponding claim remains PARTIAL.
- Store no variable value, plaintext preview, value hash, length, prefix, suffix or reversible representation.
- Store secret-file names only if the provider exposes them and owner scope allows it; never capture contents.
- If a provider response unexpectedly includes values, discard them before logging, hashing, exception reporting or persistence.
- If either direct-service or group key-name export is unavailable, record NOT_VISIBLE/PARTIAL for that source; do not infer an empty environment.
- Duplicate key names across direct/group scopes must remain separate records with source identity. Effective precedence/override behavior must be established from provider documentation or a separately approved read-only observation; never assume it from list order.
- A key-name inventory is not proof of the runtime value, value precedence, deployment consumption or secret correctness.

### 4.5 Render export completeness

- Use cursor-based pagination exactly as documented for each endpoint.
- Record requested limit, every cursor transition, duplicate-cursor detection, page count and terminal cursor state.
- A cursor repeated without progress is a failure, not successful completion.
- Service env-variable API pagination is not used because it exposes values. Group metadata, services, deploys and workspaces have independent API pagination receipts. Owner-sanitized direct-service and group key-name exports each have separate export-attestation receipts, not provider API cursor receipts.
- Any endpoint failure or permission-limited linked group makes the combined environment inventory PARTIAL.
- Rate-limit response metadata may guide retry scheduling; do not retry indefinitely.

## 5. Supabase evidence mapping

### 5.1 SUPABASE_PROJECT record

Management API project listing/detail fields may include:
- project id and ref;
- organization id/slug where visible and approved;
- project name;
- region;
- creation time;
- status;
- database version and Postgres engine metadata;
- plan/compute details only where returned.

Rules:
- project_ref is the stable project selector; display name is not identity.
- Store organization identifiers only if needed for resource scope and approved.
- Never store access token, database password, connection URI with credentials or service-role key.
- Management API authentication uses a bearer token; the record contains only permission-profile reference and token class/scope metadata, never token material.
- A 401/403/429 response is an acquisition/permission/rate-limit state, not evidence that the project is absent.
- Record the API endpoint version and observation time.

### 5.2 SUPABASE_MIGRATIONS record

Documented Management API endpoint:
- GET /v1/projects/{ref}/database/migrations
- requires database:read OAuth scope or database_migrations_read permission for fine-grained tokens.
- documented response fields include version (required) and name (returned where available).

Source-side migration inventory:
- Git commit/tree SHA;
- migration path;
- filename/version;
- Git blob object ID;
- raw file SHA-256;
- file byte length.

Provider-side migration history:
- project_ref;
- version;
- name where returned;
- observed_at for when the evidence was collected;
- migration-history endpoint response digest;
- pagination/completeness state if endpoint behavior requires it.

Important limitations:
- The documented response does not establish an applied_at timestamp; do not invent one.
- The endpoint response does not establish a remote SQL checksum; do not add or infer remote_checksum.
- Version/name equality does not prove SQL body equality.
- A source migration blob digest is a digest of local Git bytes, not provider-side applied SQL.
- Missing source files, extra remote versions or version/name conflicts must be reported as separate sets.
- Do not apply migrations or issue SQL mutation commands during evidence acquisition.

### 5.3 SUPABASE_CATALOG record

Catalog evidence is a separate read-only database metadata acquisition, not inferred from project listing or migration history.

Required fields:
- project_ref and environment;
- database identity and schema names;
- object inventory by approved class (tables, views, materialized views, functions, triggers, indexes, sequences, policies);
- object identity and schema-qualified name;
- object counts;
- exact query_set_id and query_set_digest;
- database role/permission profile reference;
- transaction/read-only assertion;
- query start/completion timestamps;
- schema_fingerprint algorithm/version;
- visibility limitations;
- application_rows_captured = false.

Rules:
- Query only system catalogs and explicitly approved metadata views.
- No SELECT from application tables, no sample rows, no user content, no student/lesson/assessment records.
- Use a read-only transaction and a database role with minimum catalog visibility needed.
- A catalog query may be incomplete if permissions hide objects; record visibility state and avoid claiming exhaustive schema coverage.
- Schema fingerprint must be computed from a canonical metadata projection with a versioned query set; do not hash raw query output that may contain unstable ordering.
- Query-set digest, output digest and schema fingerprint are distinct values.
- A schema fingerprint proves equality of the selected metadata projection, not semantic equivalence of all database behavior.

### 5.4 SUPABASE_SECURITY record

Approved metadata may include:
- roles and safe role attributes;
- role membership edges;
- schema/table/function grants;
- RLS enabled/forced flags;
- policy names, command, roles and safe predicate metadata where approved;
- SECURITY DEFINER/INVOKER function metadata;
- default privileges;
- extension/security-relevant configuration metadata;
- visibility limitations and query-set digest;
- application_rows_captured = false.

Rules:
- Never export password hashes, auth.users rows, user metadata, JWT secrets, service-role tokens or application data.
- Function definitions and policy expressions can contain embedded literals or sensitive information; collect only allowlisted metadata or redact under an approved reviewed policy.
- Do not treat RLS enabled as proof that every table is safe; record policy coverage and role grants separately.
- Distinguish role existence, role membership, object privileges, RLS activation and policy semantics.
- A catalog permission error must produce PARTIAL/NOT_VISIBLE, not an empty role/grant list.
- Do not run write probes or destructive security tests in this evidence phase.

## 6. Cross-provider LINKAGE record

Linkage requires exact endpoint records and an explicit relation proof.

Examples:
- GitHub repository full_name ↔ Render service linked_repo_full_name;
- GitHub commit SHA ↔ Render deploy commit SHA;
- Supabase project_ref ↔ owner-confirmed target project;
- Render service ↔ linked environment-group ID.

Required:
- source_evidence_id and target_evidence_id;
- source/target immutable resource IDs;
- relationship_type;
- exact shared identifier and normalization rule;
- proof_method and source field locators;
- observed interval;
- confidence/evidence class;
- limitations.

Rules:
- A repository URL string alone is not sufficient if canonical owner/name or repository ID is available.
- A commit SHA match links source and deployment identity, but does not prove deploy is live or healthy.
- A display-name match is weak corroboration only and cannot establish resource identity.
- Both endpoint records must be from a compatible snapshot interval; otherwise mark linkage stale/uncertain.
- No transitive linkage may be inferred without an explicit registered rule.

## 7. Export-to-schema field mapping matrix

| Provider record | Source surface | Core fields | Completeness anchor | Main claim |
|---|---|---|---|---|
| REPOSITORY | GitHub repository + Git objects | repository_id, full_name, visibility, default_branch, commit/tree, path set | exact tree SHA, pagination, tree_truncated | source identity |
| GITHUB_POLICY | Classic protection + rulesets + active branch rules | branch, rule IDs, enforcement, required checks/reviews, bypass visibility | permission profile, includes_parents, endpoint status | branch policy |
| GITHUB_CI | Workflow runs + jobs + workflow blob | run ID/attempt, head SHA, status/conclusion, workflow digest | terminal pagination, job set | CI evidence |
| RENDER_WORKSPACE | Workspaces/services/group inventory | workspace ID, service IDs, group IDs | terminal cursors per endpoint | target inventory |
| RENDER_SERVICE | Service detail | service ID/type, repo link, branch, runtime, region, plan | service response and observed revision | deployed service config |
| RENDER_DEPLOY | Deploy list/detail | deploy ID, commit SHA, status, lifecycle times | terminal cursor and explicit deploy state | deploy state |
| RENDER_ENV_NAMES | Owner-sanitized direct-service and group-key exports + group metadata | key name, source kind, group ID, secret flag, value_captured=false | separate export attestations; API cursor only for group metadata | environment key inventory |
| SUPABASE_PROJECT | Management API project list/detail | project ref, region, status, DB version | authenticated scope and project response | DB target identity |
| SUPABASE_MIGRATIONS | Management API migration history + Git migration files | version/name + source blob SHA/SHA-256 | provider response + source tree | migration history alignment |
| SUPABASE_CATALOG | Approved read-only catalog query set | schemas/objects/counts/fingerprint | query-set digest + permission visibility | live schema inventory |
| SUPABASE_SECURITY | Approved read-only security catalog query set | roles/grants/RLS/policies/function security | query-set digest + visibility | security configuration |
| LINKAGE | paired provider evidence | endpoint IDs, shared identifiers, proof method | endpoint snapshot intervals | cross-provider identity |

## 8. Permission and visibility contract

Every provider acquisition records:
- auth mechanism class (GitHub App/PAT/OAuth, Render API key, Supabase scoped PAT/OAuth or database role);
- requested scope/permission names, never credentials;
- actual authenticated principal ID where exposed and approved;
- endpoint-specific minimum permission;
- response status and safe provider error class;
- permission-profile digest or receipt;
- fields/objects that remain inaccessible.

Minimum principle:
- use read-only, least-privilege permissions;
- do not request write/admin permission merely to fill a schema field;
- if an endpoint requires stronger permissions for a field (e.g. GitHub ruleset bypass actor visibility), leave the field NOT_VISIBLE and the affected claim PARTIAL rather than escalating automatically;
- owner must explicitly approve any broader scope;
- no credential values or secret-bearing headers enter evidence, logs or reports.

## 9. Pagination, consistency and freshness

Each paginated source has its own pagination receipt:
- endpoint ID and API version;
- exact filters and resource scope;
- page/cursor count;
- requested page size;
- cursor digest (not raw cursor if sensitive);
- repeated-cursor detection;
- terminal-page/terminal-cursor confirmation;
- item count and duplicate identity count;
- retry count and rate-limit wait;
- start/end observation timestamps;
- anchor before/after where provider supports it.

A complete pagination receipt does not guarantee snapshot consistency if resources mutate during pagination. If the provider does not offer snapshot tokens:
- record collection interval;
- re-read stable resource anchors before/after;
- compare updated_at/revision tokens where available;
- if anchor drift occurs, mark affected record PARTIAL or STALE and repeat only under bounded retry policy;
- never merge pages from different acquisition runs into one COMPLETE snapshot.

Freshness policy is claim-specific. Immutable Git blob evidence has no provider freshness TTL, but mutable branch/policy/deploy/environment/database records do. TTLs must be set by the claim registry and owner-approved risk, not guessed in this batch.

## 10. Security and privacy rejection rules

Reject or quarantine exports containing:
- API tokens, passwords, service-role keys, JWT signing secrets or private keys;
- environment variable values or secret-file contents;
- database connection strings with embedded credentials;
- application table rows, auth user records, learner identifiers or lesson/assessment data;
- raw provider logs or request headers;
- unrestricted SQL/function bodies not approved for export;
- unredacted screenshots or files that may contain secret values.

Do not store hashes of detected secrets. The sanitized record should contain only detector class/count and redaction receipt references.

## 11. Provider-specific findings

Proposed provider finding families, subject to global registry reconciliation:

- PRV001 — provider endpoint/API version not recorded.
- PRV002 — resource identity is display-name-only.
- PRV003 — endpoint permission insufficient or unproven.
- PRV004 — pagination incomplete or cursor loop detected.
- PRV005 — provider snapshot anchor changed during acquisition.
- PRV006 — endpoint omits fields required for claimed completeness.
- PRV007 — GitHub classic protection endpoint status misinterpreted.
- PRV008 — GitHub ruleset parent inclusion/enforcement visibility incomplete.
- PRV009 — GitHub bypass actor visibility incorrectly treated as empty.
- PRV010 — workflow run status/conclusion conflated.
- PRV011 — Render direct env inventory incorrectly treated as linked-group inventory.
- PRV012 — Render environment value/secret-file content captured or retained.
- PRV013 — Render deploy accepted/queued state claimed as live/successful.
- PRV014 — Supabase migration timestamp/checksum invented from version/name.
- PRV015 — Supabase catalog/security evidence contains application rows.
- PRV016 — Supabase catalog/security permission visibility incomplete.
- PRV017 — source migration digest confused with provider-applied SQL checksum.
- PRV018 — cross-provider linkage relies on display name only.
- PRV019 — rate-limit/retry handling leaves acquisition incomplete.
- PRV020 — export includes unapproved sensitive field.

## 12. Provider mapping test catalogue

Future tests only; no fixtures created in this batch.

### GitHub
- repository rename preserves repository_id but changes full_name;
- truncated tree blocks COMPLETE;
- branch protection 404 is not automatically interpreted as unprotected;
- ruleset list with includes_parents=false cannot satisfy inherited policy claim;
- evaluate/disabled ruleset is not confused with active branch rule;
- bypass_actors omitted due permission becomes NOT_VISIBLE, not [];
- workflow run queued/in_progress has no fabricated conclusion;
- workflow run success with skipped required job does not imply all jobs succeeded;
- duplicate page/cursor or incomplete pagination blocks COMPLETE.

### Render
- direct env endpoint is not called because it returns values;
- linked group metadata is independently fetched and scoped;
- both direct and group key names come only from owner-sanitized exports or remain PARTIAL;
- duplicate key names across service/group remain distinct;
- unexpected values are discarded before logs/hash/errors;
- secret-file contents never captured;
- deploy queued/accepted is not live;
- missing cursor or inaccessible group makes environment inventory PARTIAL.

### Supabase
- project listing 401/403/429 is not interpreted as no project;
- migration endpoint version/name does not invent applied_at or remote_checksum;
- source migration SHA-256 is not represented as provider SQL checksum;
- catalog query reads metadata only;
- role/grant/RLS/policy inventories distinguish missing visibility from empty;
- no application table/auth user/lesson/student rows enter export;
- schema fingerprint changes only for the declared canonical metadata projection.

### Linkage
- exact repository link and commit SHA match produce distinct relation types;
- display-name-only match remains insufficient;
- endpoint time interval drift makes linkage PARTIAL/STALE;
- one missing endpoint record prevents a complete linkage claim.

## 13. Open decisions and implementation blockers

1. Exact GitHub API version and accepted endpoint list for the acquisition implementation.
2. Exact GitHub classic protection/ruleset permission profile available without owner privilege escalation.
3. Exact Render workspace/project/environment-group read scopes and pagination behavior for every required endpoint.
4. Whether Render API exposes only key-name metadata for every environment-group path; if not, require an owner-sanitized export that strips values before leaving the trusted boundary.
5. Exact Supabase project, migration, catalog and security export contracts.
6. Minimum database role and approved catalog query set; no owner approval for DB access exists in this batch.
7. Whether the Supabase catalog/security metadata export can be complete under a least-privilege role; unknown visibility must remain PARTIAL.
8. Provider-specific status enums and lifecycle mapping need pinned API schemas and conformance fixtures.
9. Snapshot consistency and claim-specific freshness TTLs need owner-approved values.
10. Sanitized provider examples and independent reviewer acceptance remain outstanding.

No provider access or owner export is authorized by this document.

## 14. Current state and change boundary

- Documentation-only provider mapping.
- No GitHub, Render or Supabase account resource was queried in this batch.
- No provider token, database password, environment value, secret file, student record or application row accessed.
- No schema, export, query, code, dependency, lockfile, test, fixture, workflow, branch, PR, merge, database or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Research references

- GitHub REST — repository rules and rulesets: https://docs.github.com/en/rest/repos/rules
- GitHub REST — classic branch protection and its Administration read permission: https://docs.github.com/en/rest/branches/branch-protection
- GitHub REST — workflow runs, status/conclusion and pagination: https://docs.github.com/en/rest/actions/workflow-runs
- Render API — services: https://api-docs.render.com/reference/list-services
- Render API — direct service environment variables and exclusion of linked-group variables: https://api-docs.render.com/reference/get-env-vars-for-service
- Render API — environment groups: https://api-docs.render.com/reference/list-env-groups
- Render API — deploys: https://api-docs.render.com/reference/list-deploys
- Render documentation — environment variables, secret files and environment groups: https://render.com/docs/configure-environment-variables
- Supabase Management API — authentication, scoped tokens and rate limits: https://supabase.com/docs/reference/api/introduction
- Supabase Management API — list projects: https://supabase.com/docs/reference/api/v1-list-all-projects
- Supabase Management API — list applied migration versions (version/name response): https://supabase.com/docs/reference/api/v1-list-migration-history

## 16. Next batch

**Batch 556 — D-01 G1-A Provider Export Intake, Pagination Receipt and Snapshot-Consistency Protocol.**

- Define exact normalized pagination receipt and provider cursor state machine.
- Specify retry/backoff/rate-limit behavior without mixing acquisition runs.
- Define snapshot anchor re-read and drift detection for GitHub, Render and Supabase.
- Establish export intake, quarantine, projection and retention boundaries.
- Documentation-only; no provider access, export, schema, code, credential or implementation changes.
