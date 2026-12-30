# D-01 G1-A Evidence Acquisition Decision Matrix and Minimal-Privilege Read-Only Collection Protocol — Batch 531

**Document ID:** MINDLOOM-ARCH-536  
**Research batch:** 531  
**Status:** IN_RESEARCH / DRAFT — acquisition runbook and permission design; no credential creation or provider inspection performed  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 531–535  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Batch 530 identified a critical mismatch: the currently connected GitHub principal has connector-visible `push=true`, so it is not a least-privilege read-only acquisition identity. The current Render MCP connection can expose safe environment-variable names through a purpose-built tool, but the Render account/workspace must be confirmed because the user's connected Render account may be distinct from the intended production account. No Supabase connector is available; the Supabase project and database state remain unverified.

This batch defines an acquisition protocol with separate credentials and scopes:

1. **GitHub static-source reader:** repository-scoped Contents read + Metadata read; no write.
2. **GitHub policy/CI reader:** separate, repository-scoped read-only permission profile for Rulesets, Actions and Administration-read where needed; no write, no Secrets permission.
3. **Render inventory reader:** one owner-confirmed workspace; read-only service/deploy/metrics permissions; exclude environment-variable/secret-value read where possible. Use only a tool contract that returns variable names, not values.
4. **Supabase catalog reader:** prefer owner-supplied sanitized catalog/migration exports. If direct access is essential, use a separately reviewed metadata-only role that cannot read application/student tables, cannot bypass RLS and has no inherited elevated role.
5. **Evidence verifier:** offline, deterministic and unable to access provider credentials.

No single credential should span all providers. A provider read capability is not owner approval for an external action.

## 2. Least-privilege principles

### 2.1 Separate acquisition identity from action identity
- Acquisition credentials are read-only and scoped to the minimum resource set.
- Action credentials do not exist in the acquisition environment.
- No credential can both inspect secrets and write/deploy unless a separately approved workflow explicitly requires it.
- The evidence verifier receives sanitized exports only; it never receives provider credentials.
- No token is copied into a chat, evidence document, repository file or workflow artifact.

### 2.2 Split sensitive read permissions
"Read-only" does not mean "safe to disclose":
- GitHub Actions read access can expose workflow logs/artifacts; logs may accidentally contain secrets.
- GitHub Administration read can reveal repository policy and protection metadata; it must be isolated from ordinary source scanning.
- Render service/environment configuration read can expose environment-variable and secret-file values. Render documents environment variables and secret files as a separate permission category from service configuration.
- Supabase's predefined `supabase_read_only_user` is not appropriate for a no-student-data inventory: Supabase documents that it can read every table and bypasses RLS.

### 2.3 Deny by default
For every provider, permissions not explicitly required are denied. In particular:
- GitHub Contents: no write;
- GitHub Workflows: no write;
- GitHub Actions: no write/rerun/cancel;
- GitHub Administration: read only if branch-protection inspection requires it; never write;
- GitHub Secrets/Variables: no read;
- Render environment variables/secret files: no value-read permission;
- Render service/deploy: no create/update/delete/deploy/rollback;
- Supabase: no service-role key, no postgres/admin role, no bypass-RLS role, no application-row SELECT;
- database: no DDL/DML, function execution or arbitrary SQL.

## 3. Evidence acquisition decision matrix

| INV | Evidence target | Preferred acquisition | Minimum scope/permission | Sensitive-read boundary | If unavailable |
|---|---|---|---|---|---|
| INV-01 | Repository identity, default branch, commit/tree | GitHub repository metadata + commit/tree GET | Metadata read; Contents read as needed | No collaborator secrets | Public metadata plus owner confirmation |
| INV-02 | Branch protection | GitHub protected-branch GET | Administration read | Do not read/write policy history unless separately justified | Owner-supplied sanitized export; keep PARTIAL |
| INV-03 | Rulesets | Repository rulesets GET | Rulesets read or Metadata read, endpoint permitting | Do not change rules | Sanitized Dashboard export |
| INV-04 | GitHub credential identity/scopes | GitHub App installation/token permission manifest | Read-only app installation permission attestation | Never retrieve token/private key | Owner-provided permission screen/export |
| INV-05 | Actions policy and runs | Actions permission GET + workflow/run metadata GET | Actions read; repository policy endpoints may require separate Administration read | No secrets endpoints; logs only after redaction plan | Workflow YAML is E0 only |
| INV-06 | Render workspace | list workspaces and owner confirmation | Workspace read | Do not enumerate unrelated workspaces after target chosen | Owner confirms exact workspace ID |
| INV-07 | Render service config | list services compact, then get_service | Service read in one workspace | Exclude env values, secret files, write scopes | Sanitized service config export |
| INV-08 | Render variable names | purpose-built key-name-only inventory | Tool returns names only; direct API read scope must not expose values | Values always omitted; linked groups inventoried separately | Owner provides names/presence booleans |
| INV-09 | Render deployment commit/status | list deploys/get deploy | Deploy read | No trigger/redeploy/rollback | Owner export of latest successful deploy metadata |
| INV-10 | Supabase project identity | Dashboard project overview export | Project/database metadata read | No keys/passwords | Owner provides sanitized project ref/region/status |
| INV-11 | Supabase migration history | provider migration-history export/read-only catalog query | Metadata-only database access | No application rows | Owner supplies CLI/dashboard history export |
| INV-12 | Supabase schema/RLS/roles/functions | catalog-only query or sanitized schema dump | Metadata-only role; no BYPASSRLS, no app-table SELECT | Never use broad read-only role that reads all tables | Sanitized schema/catalog export |
| INV-13 | Runtime/pooling/backup metrics | provider metrics/config metadata | Metrics/config read | No connection strings or user data | Owner-provided sanitized settings/metrics |
| INV-14 | Cross-provider linkage | independently captured repo/service/deploy/project refs | Read-only on each side | No secret values | Manual owner attestation with digests |
| INV-15 | Evidence integrity | offline verifier | No provider credential | Sanitized evidence only | Reject incomplete package |

## 4. GitHub permission profile

GitHub fine-grained PAT and GitHub App permissions are endpoint-specific. The documented permission table distinguishes read from write and identifies endpoints requiring additional permission sets. A safe inventory should not use the currently connected principal as a proxy for a least-privilege collector because Batch 530 observed connector-visible `push=true`.

### 4.1 Profile GH-SRC — static repository reader

Target: exactly `boni321th-cyber/MindLoom-user`.

Candidate minimum:
- Metadata: read;
- Contents: read.

Use for:
- repository metadata;
- commit/tree/blob/contents reads;
- workflow YAML source as repository content;
- branch metadata.

Explicitly omit:
- Contents write;
- Workflows write;
- Pull requests write;
- Issues write;
- Administration write;
- Secrets/Variables;
- Deployments write;
- Actions write.

This profile is not intended to inspect effective branch-protection policy or workflow run permissions.

### 4.2 Profile GH-POLICY — policy and CI metadata reader

Separate from GH-SRC. Candidate minimum, only for exact endpoints:
- Actions: read;
- Rulesets: read (or Metadata read where the endpoint supports it);
- Administration: read only for protected-branch details.

Endpoint examples:
- `GET /repos/{owner}/{repo}/actions/permissions`;
- `GET /repos/{owner}/{repo}/actions/permissions/workflow`;
- `GET /repos/{owner}/{repo}/actions/workflows`;
- `GET /repos/{owner}/{repo}/actions/runs`;
- `GET /repos/{owner}/{repo}/branches/{branch}/protection`;
- `GET /repos/{owner}/{repo}/rulesets`.

Do not add:
- Actions write (rerun/cancel/approve);
- Administration write (change branch protection or repository settings);
- Secrets or Variables permissions;
- Workflows write (push/update workflow files).

The branch-protection GET endpoint specifically requires Administration repository permissions (read). The repository rulesets GET endpoint can use Rulesets read or Metadata read depending on endpoint. This is why branch policy inspection should use a distinct read-only profile, not a broad all-permissions token. [GitHub protected branches](https://docs.github.com/en/rest/branches/branch-protection) [GitHub rulesets](https://docs.github.com/en/rest/repos/rules) [Fine-grained PAT permissions](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens).

### 4.3 GH-POLICY log safety
- Prefer run metadata, job summaries and artifact metadata.
- Do not fetch raw logs by default.
- If raw logs are essential, process them in a restricted redaction environment; never persist unredacted output.
- Do not download benchmark artifacts containing learner inputs or generated model traces without separate approval.
- Never call workflow_dispatch, rerun, cancel, approve, or pending-deployment actions in this evidence phase.

### 4.4 Credential attestation
The owner or GitHub App administrator must provide:
- credential type (GitHub App installation token or fine-grained PAT);
- repository allowlist;
- permission name/access-level manifest;
- expiration and rotation metadata;
- installation/repository scope;
- evidence that no write permissions are granted;
- observation timestamp.

Do not request the token value. A successful GET is not proof that all other write scopes are absent.

## 5. Render permission profile

Render supports API keys scoped to a workspace and per-resource permissions. The workspace member's role caps the permissions a key can receive. Render documents a "Read only" option, but environment variables and secret files have a separate read permission that can expose values. Therefore the broad "Read only" preset is not automatically safe for this inventory. [Render API keys and permissions](https://render.com/docs/api-keys).

### 5.1 Profile RD-SVC — service/deployment metadata
For the single confirmed workspace:
- Services: Read;
- Deploys: Read;
- Metrics/log metadata: Read only if required;
- Environment groups: Read only if values are not returned by the chosen tool.

Do not grant:
- service create/update/delete;
- deploy trigger/rollback;
- environment variable/secret-file value read;
- environment variable write;
- workflow run/execute;
- workspace administration.

### 5.2 Environment variable names only
The current Render MCP tool contract for `list_environment_variables` states it returns key names only and never values, and excludes variables inherited from linked environment groups. This is safer than granting general API permission to view environment-variable values.

Required collection:
1. service-level key names from the key-name-only tool;
2. environment-group IDs linked to the service;
3. group variable names through a tool/export that does not expose values;
4. source (direct vs inherited), presence boolean and secret boolean;
5. no value, partial value, hash or length of secret value.

If linked-group key names cannot be safely enumerated, mark the inventory PARTIAL. Do not use the general Render "view environment variables and secret files" permission just to discover names.

### 5.3 Account separation
The user has previously distinguished the connected Render account from the GitHub-connected account. Therefore:
- do not assume the selected Render workspace is the MindLoom production workspace;
- do not infer ownership from a service name;
- require the owner to identify the target workspace;
- stop if the connector returns a different account/project or ambiguous resources.

No workspace is selected by this batch.

## 6. Supabase/PostgreSQL permission profile

### 6.1 Reject broad read-only role for this task
Supabase documents `supabase_read_only_user` as a login role that reads every table via `pg_read_all_data`, bypasses RLS and starts transactions read-only. That is read-only in the mutation sense, but it can still expose student/application data. It is therefore rejected for this no-row-data inventory. [Supabase Postgres roles](https://supabase.com/docs/guides/database/postgres/roles).

### 6.2 Preferred option: owner-generated sanitized exports
The safest initial Supabase path is:
- project overview with project ref, region, version and plan;
- migration history export;
- schema-only dump;
- RLS/policy definitions;
- role/grant/default-privilege report;
- function metadata and EXECUTE grants;
- index/constraint/trigger catalog report;
- redacted connection-pool/backup/metrics settings.

The owner reviews exports for sensitive literals before providing them. No credentials are shared.

### 6.3 Alternative: metadata-only database role
Only if direct database inspection is explicitly approved and the owner provisions a dedicated role:
- LOGIN only for the audit window;
- NOSUPERUSER;
- NOCREATEDB;
- NOCREATEROLE;
- NOREPLICATION;
- NOBYPASSRLS;
- no membership in `postgres`, `service_role`, `supabase_read_only_user`, `pg_read_all_data`, `pg_write_all_data`, or any elevated/custom role;
- no SELECT on application/student tables or views that expose those rows;
- no EXECUTE on application functions, SECURITY DEFINER functions or external-effect functions;
- only reviewed catalog/schema metadata access;
- explicit short expiry and owner-controlled revocation.

A role name containing "read_only" is not sufficient evidence. Inspect `rolsuper`, `rolcreatedb`, `rolcreaterole`, `rolreplication`, `rolbypassrls`, memberships, inherited privileges, schema grants and object grants. Supabase documents that roles inherit privileges through membership, so effective grants must be evaluated, not just direct grants. [Supabase role hierarchy](https://supabase.com/docs/guides/database/postgres/roles).

### 6.4 Database session guardrails
For every authorized catalog-only session:
- begin a transaction with `READ ONLY`;
- set a bounded `statement_timeout`;
- set a bounded `lock_timeout`;
- use a fixed allowlist of catalog SELECT statements;
- no multi-statement input;
- no arbitrary user-supplied SQL;
- no application table reads;
- no function invocation;
- no EXPLAIN ANALYZE;
- no temporary table creation;
- close the connection after the approved query set.

PostgreSQL read-only transactions reject DML and DDL classes of commands, but this does not make arbitrary SELECT safe or prevent disclosure of rows. Database-role restrictions and query allowlists remain mandatory. [PostgreSQL SET TRANSACTION](https://www.postgresql.org/docs/current/sql-set-transaction.html).

### 6.5 Supabase service-role key
The application service-role key is never an audit credential. It is not to be copied, decoded, tested, or used for catalog inspection. Supabase warns that secret/service-role keys bypass RLS and must not be exposed to customers or browser code. [Supabase RLS guide](https://supabase.com/docs/guides/database/postgres/row-level-security).

## 7. Ordered acquisition runbook

### Phase 0 — Scope and baseline
1. Freeze target repo, expected main SHA and root tree.
2. Confirm repository identity and owner.
3. Confirm target provider account/workspace/project identities independently.
4. Record exact scope allowlist and prohibited operations.
5. Capture before-state baseline and timestamp.

### Phase 1 — GitHub source and repository metadata
1. Use GH-SRC only.
2. Fetch repository metadata, main ref, commit, tree and required files.
3. Record exact SHA and response completeness.
4. Re-fetch main SHA at end of collection.
5. If main changed, mark dependent evidence STALE and restart affected source inventory.

### Phase 2 — GitHub policy and CI
1. Use GH-POLICY only after its permission manifest is attested.
2. Read branch protection and rulesets.
3. Read repository Actions permissions/default workflow token policy.
4. Read workflow list, run metadata, job summaries and artifact metadata.
5. Do not fetch logs, artifacts or secrets unless a separately reviewed requirement proves necessity.
6. Do not dispatch, rerun, cancel or approve workflows.

### Phase 3 — Render account/resource mapping
1. Confirm workspace with owner before enumerating.
2. List services in compact mode.
3. Match the exact service to the repository link.
4. Read service configuration and deployment metadata.
5. Read key names only; inspect linked environment groups without values.
6. Compare latest successful deployed commit with the frozen GitHub main SHA.
7. Stop if workspace or linked repo is not the approved target.

### Phase 4 — Supabase identity and migration state
1. Confirm project ref and environment with owner.
2. Compare ref with repository `SUPABASE_URL` declaration.
3. Acquire provider migration history export.
4. Compare each migration filename/checksum to the frozen source tree.
5. Capture schema-only/RLS/role/grant exports.
6. Do not open application data tables or invoke functions.

### Phase 5 — Cross-provider consistency
1. Confirm GitHub repository identity.
2. Confirm Render linked repo and deployed commit.
3. Confirm Render environment's Supabase project ref without reading key values.
4. Confirm Supabase project identity and migration state.
5. Build directed linkage graph with evidence IDs on every edge.
6. Mark any edge inferred from names alone as UNPROVEN.

### Phase 6 — Independent evidence verification
1. Validate every source hash and provider resource ID.
2. Validate pagination completeness and timestamps.
3. Verify no secret value or application row entered the evidence package.
4. Verify source commit did not drift.
5. Generate canonical sanitized evidence manifest and digest.
6. Obtain independent reviewer signature over exact package digest.

## 8. Pagination, completeness and drift controls

### 8.1 Pagination
For every paginated provider API:
- record page/cursor sequence;
- record returned item count per page;
- continue until the provider explicitly returns no next cursor or empty terminal page;
- reject duplicate cursor loops;
- reject silent truncation;
- include total pages/items and terminal cursor state in the evidence receipt.

### 8.2 HTTP/error interpretation
- 200 with complete result: OBSERVED.
- 200 with partial/truncated body: PARTIAL.
- 401/403: NOT EVALUATED due authentication/permission boundary.
- 404: distinguish not found from provider masking behavior; corroborate resource identity.
- 429/5xx: retry only safe GET within a bounded policy; record attempts and response headers.
- Empty list: valid only when the endpoint's scope, permissions and pagination are proven complete.
- Connector unsupported endpoint: NOT EVALUATED, never "no policy".

### 8.3 Drift
Capture:
- GitHub main SHA/tree before and after;
- Render service/deploy revision and timestamp before and after;
- Supabase project/schema/migration revision before and after.

If a resource changes during collection:
- do not merge evidence from different snapshots into one "current" package;
- mark affected records STALE;
- re-acquire a coherent snapshot;
- preserve old evidence for audit history without treating it as current.

## 9. Evidence package and signing

Proposed package:
- `manifest.json`: evidence IDs, provider/resource IDs, source SHA/revisions, timestamps, page counts, class, redaction policy and digest;
- `github/`: source metadata, workflow YAML hashes, policy metadata;
- `render/`: sanitized workspace/service/deploy metadata and key-name presence map;
- `supabase/`: sanitized project/migration/schema/catalog exports;
- `links.json`: provider-to-provider relationship edges and evidence references;
- `findings.json`: unresolved, conflicting, stale or failed evidence;
- `review.json`: reviewer identity, package digest, decision and timestamp.

Canonicalization must be deterministic (RFC 8785 JSON Canonicalization Scheme or a separately specified equivalent). The digest is computed over canonical sanitized package content, excluding the signature envelope. A reviewer signature must bind:
- package digest;
- repository commit/tree;
- evidence schema version;
- acquisition scope;
- collection start/end time;
- reviewer identity and decision.

Do not hash or publish secret values. Low-entropy secret hashes can leak guesses; secret values must never enter the package.

## 10. Acquisition readiness gates

| Gate | Requirement | Status |
|---|---|---|
| AR0 | Owner confirms exact provider accounts/workspaces/projects | OPEN |
| AR1 | GitHub read-only collector permissions attested | OPEN; current connector-visible role has push=true |
| AR2 | Render workspace and read-only scope confirmed | OPEN |
| AR3 | Render secret-value read excluded from collector | OPEN |
| AR4 | Supabase metadata-only export or role approved | OPEN |
| AR5 | Supabase role proven non-bypass and no app-row SELECT | OPEN |
| AR6 | Scope allowlist and prohibited actions frozen | OPEN |
| AR7 | Baseline drift protocol ready | DESIGN ONLY |
| AR8 | Evidence redaction and canonical manifest verifier ready | DESIGN ONLY |
| AR9 | Independent reviewer assigned | OPEN |

No acquisition may begin against a different workspace/project because its name looks familiar. No credential may be broadened merely to avoid a 403.

## 11. Findings and decisions

- **D01-ACQ-001 — current GitHub connector is not a read-only acquisition identity:** connector-visible repository metadata reports `push=true`. Use a separate read-only identity for future evidence collection. Severity CRITICAL.
- **D01-ACQ-002 — GitHub branch protection needs Administration read:** do not grant Administration write. Isolate this permission from the source reader. Severity HIGH.
- **D01-ACQ-003 — Actions read can expose logs/artifacts:** restrict default collection to metadata and summaries. Severity HIGH.
- **D01-ACQ-004 — Render general environment read exposes secret values:** use key-name-only MCP contract or owner-sanitized export; do not grant general env/secret read. Severity CRITICAL.
- **D01-ACQ-005 — Supabase predefined read-only role bypasses RLS and can read every table:** reject it for this inventory. Severity CRITICAL.
- **D01-ACQ-006 — PostgreSQL READ ONLY is not data confidentiality:** it blocks writes, not sensitive SELECT; enforce role and query allowlists. Severity CRITICAL.
- **D01-ACQ-007 — provider accounts are separate trust domains:** require owner confirmation for each resource identity. Severity HIGH.

## 12. Acceptance criteria

- [ ] Every provider uses a separate scoped acquisition identity.
- [ ] GitHub source reader has no write permission.
- [ ] GitHub policy/CI reader has only the required read scopes; no Secrets/Variables.
- [ ] Branch protection uses Administration read only, not write.
- [ ] Actions logs/artifacts are not collected by default.
- [ ] Render service/deploy reads are scoped to one owner-confirmed workspace.
- [ ] Render secret-value read is excluded.
- [ ] Render environment key-name evidence accounts for linked groups or remains PARTIAL.
- [ ] Supabase broad read-only/bypass-RLS role is rejected.
- [ ] Supabase metadata-only role has no app-row SELECT and no elevated membership.
- [ ] Database session uses READ ONLY, timeouts and catalog allowlist.
- [ ] No service-role key, password, token or secret value is collected.
- [ ] Pagination and baseline drift are proven.
- [ ] Evidence package is canonical, redacted and independently reviewed.
- [ ] No provider action, branch creation, workflow dispatch, source edit, database mutation or deployment occurs.

## 13. Current state

- Documentation-only minimal-privilege acquisition protocol.
- No new credential created, scoped, inspected or rotated.
- No Render workspace selected or queried.
- No Supabase project accessed and no database query executed.
- No GitHub workflow dispatched; no logs/artifacts/secrets retrieved.
- No provider settings, repository permissions, source code, tests, branches, PRs, database or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Next batch

**Batch 532 — D-01 G1-A Provider Evidence Schema, Canonical Manifest and Integrity Verification Protocol.**

- Define machine-verifiable schemas for repository, GitHub policy/CI, Render and Supabase evidence.
- Specify required/optional fields, provenance links, redaction markers and evidence-class constraints.
- Define canonical serialization, digest boundaries and signature verification.
- Define schema evolution, duplicate/conflict handling and stale evidence rules.
- Documentation-only; no verifier implementation, provider access or signing key creation.
