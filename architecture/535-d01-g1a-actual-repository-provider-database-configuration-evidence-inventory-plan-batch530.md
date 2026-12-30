# D-01 G1-A Actual Repository, Provider and Database Configuration Evidence Inventory Plan — Batch 530

**Document ID:** MINDLOOM-ARCH-535  
**Research batch:** 530  
**Status:** IN_RESEARCH / DRAFT — read-only evidence inventory and baseline observations; no credentials inspected, no provider/database mutation, no implementation  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Application root tree:** `a14be715cb0614d1564bf00812a373df8ab0809e`  
**Documentation branch:** `docs/mindloom-architecture-plan`  
**Parent:** Documents 530–534  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch turns the G1-A readiness blockers into a concrete, read-only evidence acquisition plan and records the repository facts that could be observed without accessing secrets or changing provider state.

The central rule is:

> A repository declaration, connector-visible permission, provider metadata response, database catalog result, and live production behavior are different evidence classes. None may be silently substituted for another.

A Render Blueprint file cannot prove the Render service currently uses that Blueprint. A Supabase migration file cannot prove that migration has been applied to the target project. A GitHub workflow's YAML permission block cannot prove the repository-wide default token policy or the effective permissions of an already-running job. A successful read request cannot prove the connected credential is read-only.

The inventory is split into:
1. repository identity and immutable baseline;
2. GitHub effective access, rules and Actions;
3. Render workspace/service configuration;
4. Supabase project, database and migration state;
5. cross-provider linkage and environment ownership;
6. runtime and security evidence;
7. safe capture, redaction and closure.

This is an inventory plan plus bounded source observations. It does not authorize token inspection, secrets retrieval, database queries, branch creation, code changes, workflow dispatch, deployment or provider configuration changes.

## 2. Evidence classes and confidence

| Class | Evidence | What it proves | What it does not prove |
|---|---|---|---|
| E0 | Source declaration | What the pinned repository declares | Provider has applied it |
| E1 | Public/provider metadata | Returned public metadata at observation time | Hidden settings or credential scope |
| E2 | Authenticated read-only provider response | The connected principal could read that resource | That the credential is technically read-only |
| E3 | Effective permission attestation | Exact principal/token/app permissions and resource scope | Runtime isolation or business authorization |
| E4 | Runtime configuration evidence | Active service/release/DB configuration at a time | Correct behavior under concurrency |
| E5 | Controlled behavioral evidence | Measured access, transaction, isolation or failure behavior | Untested paths or future configuration |
| E6 | Independent reviewer acceptance | Reviewer accepted exact evidence digests and scope | Owner authorization for later actions |

Evidence must record both its class and its limitations. No status may be raised from E0/E1 to E3/E4 based on assumptions.

### 2.1 Required provenance fields

Every evidence item must include:
- evidence_id;
- provider and account/workspace/project identity, with secrets and personal identifiers redacted;
- resource type and stable resource ID where safe;
- exact observation method/API endpoint or UI export;
- source ref, commit SHA or provider revision;
- observed_at UTC timestamp;
- collector identity/mechanism;
- response status and pagination completeness;
- raw evidence digest and canonical sanitized evidence digest;
- redaction policy/version;
- evidence class E0–E6;
- what it proves and explicit non-claims;
- reviewer and review status.

Never store raw tokens, passwords, database connection strings, JWTs, private keys, secret values, user records, student data, or unrestricted environment dumps in the evidence package.

## 3. Repository baseline — observed read-only facts

Repository: `boni321th-cyber/MindLoom-user`.

Observed through the connected GitHub read interface:
- repository visibility: public;
- default branch: `main`;
- current `main` commit: `9fc8cbb210a758fcd88481487e007f64ad81f6ac`;
- commit date: 2026-12-28T07:27:48Z;
- root tree: `a14be715cb0614d1564bf00812a373df8ab0809e`;
- branch metadata reports `protected=false`;
- repository rulesets endpoint returned an empty array;
- repository metadata returned connector-visible permissions `admin=false`, `maintain=false`, `push=true`, `triage=true`, `pull=true`.

These are point-in-time connector observations, not an attestation of the user's own account or the exact underlying token scopes.

### 3.1 Access-control limitations observed

- The GitHub branch-protection read endpoint returned HTTP 403, `Resource not accessible by integration`.
- The GitHub Actions repository-permissions endpoint could not be retrieved through the current connector path (request rejected as unsupported/invalid URL).
- The empty rulesets response is evidence for the endpoint response visible to this connector; it does not prove that no organization-level control exists outside the response scope.
- A branch metadata field `protected=false` is a meaningful warning, but the protection endpoint failure means detailed effective policy remains NOT EVALUATED.
- Connector repository metadata showing `push=true` describes the connector-visible principal's repository role. It does not disclose the app installation's complete effective endpoint permissions or prove an acquisition-only read-only identity.

**Finding D01-REPO-001 — main has no protection flag in observed metadata.** Severity HIGH; owner/repository policy review required.  
**Finding D01-REPO-002 — effective credential permissions are not attested.** Severity CRITICAL; G4 remains OPEN.  
**Finding D01-REPO-003 — detailed branch protection could not be read.** Severity HIGH; do not infer the absent policy details.

### 3.2 Current workflow source inventory

Two workflow files were observed at the frozen main baseline:

| Path | Blob SHA | Declared workflow permissions | Key behavior |
|---|---|---|---|
| `.github/workflows/engine-dependency-audit.yml` | `688c8f23cd1b8a0296d63dfbbb82e0487b03f478` | `contents: read` | Python 3.12/3.13 engine dependency audit and optional adapter smoke matrix |
| `.github/workflows/mindloom-tests.yml` | `3e0199e343747893346564d20b847d38127bf20b` | `contents: read`, `actions: read` | unit tests, disposable PostgreSQL migration validation, browser build/e2e, manually dispatched topic benchmark |

Important workflow observations:
- Both files declare narrow workflow-level `GITHUB_TOKEN` permissions.
- `mindloom-tests.yml` has a `workflow_dispatch` input for an optional prior benchmark run ID.
- Its topic-benchmark job requires `GROQ_API_KEY` and executes live model-aware benchmarks across 25 subject contexts.
- The migration-validation job starts a disposable PostgreSQL 17 service and applies the voice-job ownership migration in CI; this is a CI fixture, not proof of production database state.
- No workflow was dispatched in this batch.

The YAML permission declarations are E0 source evidence only. Effective repository Actions defaults, organization policy, event-specific token permissions, reusable workflow permissions, third-party action behavior and actual job token permissions remain to be inspected separately. GitHub documents that `GITHUB_TOKEN` is a job-specific GitHub App installation token and that workflow/job `permissions` narrows its granted scopes; this must be checked against the actual repository and event context, not assumed from source alone. [GitHub GITHUB_TOKEN documentation](https://docs.github.com/en/actions/concepts/security/github_token) [Workflow permission syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).

### 3.3 Repository-declared deployment and environment configuration

Observed `render.yaml` blob SHA: `02f46afd35cf1c6254127a2d6b5ea41846ce4f02`.

It declares:
- a Render Python web service named `mindloom-api`;
- plan `free`;
- build command `pip install -r requirements.txt`;
- start command `uvicorn api.index:app --host 0.0.0.0 --port $PORT`;
- health path `/api/health`;
- Python version `3.12.0`;
- environment key names including `GROQ_API_KEY`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, and `MINDLOOM_ALLOWED_ORIGINS`.

The source `.env.example` blob SHA is `7b8d4ec4b5e01f1ea3e43c68acebd4549df34bed`. It distinguishes browser-safe publishable configuration from server-side service-role configuration and labels the service-role key as server-only. It also documents rate-limit mode and proxy-hop settings.

These declarations are not proof of:
- an existing Render workspace/service with this name;
- which GitHub repository/ref the live service is connected to;
- whether auto-deploy is enabled;
- whether the live service follows this exact YAML;
- whether each environment variable is set directly or inherited from an environment group;
- the actual values or secret versions;
- whether the Supabase project URL resolves to the intended production project;
- whether the service-role key is valid, rotated, restricted or exposed elsewhere.

Render's environment-variable list API returns only variables attached directly to a service and excludes variables inherited from linked environment groups. A complete inventory must inspect both service-level names and linked groups, without retrieving secret values. [Render environment variable API](https://api-docs.render.com/reference/get-env-vars-for-service) [Render environment configuration](https://render.com/docs/configure-environment-variables).

## 4. Supabase and PostgreSQL source observations

The repository contains a `supabase/migrations/` directory with ten migration files at the frozen main tree. This proves the source tree contains migration files, not that all ten are applied to a live Supabase project.

Observed migration/source facts:
- `20261216041131_mindloom_rls_access_hardening.sql` contains grants/revokes and ownership policies for student-related tables. Its header comment says it was applied to project `qegzcuofhstbywalmvxw` on 2026-12-16; this is an E0 claim inside source, not independent provider evidence.
- `20261220000000_mindloom_api_rate_limits.sql` creates `public.api_rate_limits`, enables RLS, revokes public/anon/authenticated access and grants service-role access. It defines `public.consume_rate_limit` with an upsert-based fixed-window counter.
- `20261222090000_restore_private_api_rate_limit_rpc.sql` creates a `private` schema/table and replaces `public.consume_rate_limit` so the RPC writes to `private.api_rate_limits`. It restricts function execution to `service_role`.
- `20261223160045_mindloom_voice_job_ownership.sql` is referenced in the current workflow as a migration applied to disposable PostgreSQL 17 in CI.
- `.env.example` still describes counters as stored in Supabase via `public.consume_rate_limit`, which is the RPC name; the actual backing table changed from `public.api_rate_limits` to `private.api_rate_limits` in the later migration. The comment should be interpreted as a function reference, not proof that the current counter table is in `public`.

### 4.1 Database inventory requirements

For the real target Supabase project, an authorized read-only inventory must capture:

**Project identity and state**
- project ref/ID, organization/workspace ownership, region, project status and observed time;
- production/staging/development classification;
- whether the project ref matches the repository's declared `SUPABASE_URL`;
- database engine/version and extension inventory;
- compute/plan tier and backup/PITR configuration, if exposed.

**Schema and object inventory**
- schemas and table names only at first pass;
- table owner and grants for anon/authenticated/service_role and custom roles;
- RLS enabled/forced flags;
- policy names, command, roles, USING and WITH CHECK definitions;
- views/materialized views and security-invoker/definer properties;
- functions/procedures, language, volatility, SECURITY DEFINER/INVOKER, owner, search_path and EXECUTE grants;
- indexes, constraints, foreign keys, unique constraints and triggers;
- sequences and default privileges;
- extensions and installed versions.

**Migration state**
- exact migration filenames and checksums in Git;
- provider migration history entries and applied timestamps;
- missing, extra, failed or manually applied migrations;
- schema drift between migration-derived expectation and live catalog;
- whether a migration has been applied to the correct environment.

**Security**
- database role names and attributes only; never role passwords or connection strings;
- roles with SUPERUSER, CREATEROLE, CREATEDB, BYPASSRLS or elevated membership;
- grants to anon/authenticated/service_role;
- RLS policy coverage and tables without expected RLS;
- exposed schemas/functions through Data API;
- secrets/key rotation metadata, but never secret values.

Supabase documentation explicitly warns that service-role/secret keys bypass RLS and must never be exposed to browsers or customers. The actual RLS policy/grant matrix must therefore be inspected rather than inferred from the presence of migration SQL. [Supabase RLS guide](https://supabase.com/docs/guides/database/postgres/row-level-security).

### 4.2 Connection and pooling inventory

If the target database is Supabase Postgres:
- identify whether the application uses direct, session-pooler or transaction-pooler connection mode;
- record host/port/username mode without capturing password;
- identify application-side pool size and lifecycle;
- verify SSL mode;
- verify prepared-statement behavior for transaction pooling;
- inspect max connections and observed saturation metrics;
- verify that serverless clients are reused appropriately.

Supabase's connection guide notes that connection strings differ by mode and that transaction pooling has specific client requirements; a connection string or environment key name alone is insufficient to establish correct pooling behavior. [Supabase Postgres connection guide](https://supabase.com/docs/guides/database/connecting-to-postgres).

No Supabase connection was opened, no SQL was run and no migration was applied in this batch.

## 5. Provider/account separation and cross-linkage

GitHub, Render and Supabase are separate trust domains. Their connected accounts must not be assumed to represent the same owner, project or deployment.

Create an explicit linkage table:

| Link | Required proof | Common false assumption |
|---|---|---|
| GitHub repo → Render service | Render service's linked repo ID/URL and branch/ref | `render.yaml` name proves the service exists |
| Render service → deployed commit | successful deploy record with commit SHA and environment | latest main commit equals deployed commit |
| Render service → environment group | linked group IDs and direct/inherited variable names | service env listing is complete |
| Render service → Supabase project | runtime variable name plus sanitized project ref match | same variable name means same target |
| Supabase project → migration state | provider migration history and live schema | migration file exists so it was applied |
| CI → production DB | explicit connection target and secret provenance | disposable CI PostgreSQL equals production |
| Frontend → API | Vercel project/branch/env and API base URL | local `.env.example` proves deployed frontend target |

Cross-provider linkage is only accepted if both endpoints are independently identified and the relationship is provider-attested or directly observed in a safe configuration response.

## 6. Read-only acquisition methods and tool boundaries

### 6.1 GitHub
Allowed for this inventory:
- repository metadata, default branch and immutable commit/tree;
- branch metadata, rulesets and active branch rules where connector permissions permit;
- workflow files, workflow runs, job summaries and artifacts metadata;
- repository contents and commit diffs;
- connector-visible permission metadata.

Not allowed in this phase:
- creating branches/refs, pushing files, changing rulesets/protection, rerunning/cancelling workflows, changing Actions permissions, reading secrets, changing repository access, or merging/deploying.

The current connector's permission endpoint coverage is incomplete. A 403/unsupported endpoint is recorded as NOT EVALUATED, never as "no policy".

### 6.2 Render
Read-only inventory can use:
- `list_workspaces` to enumerate accessible workspaces;
- `list_services(mode="compact")` to identify candidate services without dumping all configuration;
- `get_service` for the one owner-confirmed service;
- `list_environment_variables` for key names only (does not include linked environment groups);
- `list_postgres_instances` and `get_postgres` for Render Postgres resources;
- service/deploy history and metrics only when the exact service/workspace is confirmed.

Important limits:
- the selected Render workspace must be confirmed before using workspace-scoped operations;
- do not select a workspace based only on a matching service name;
- never call secret-value endpoints or update environment variables;
- Render Postgres read-only SQL is not a substitute for Supabase access when the production database is Supabase-hosted;
- the connected Render account may be distinct from the account/project the user intends to audit. Confirm resource identity before any account-specific inventory.

### 6.3 Supabase
No Supabase connector is available in the currently discovered tool inventory. The repository source and official documentation can be inspected without project credentials. Actual project catalog, migration history, RLS policies and runtime key state require a separate authorized read-only Supabase access path or owner-provided sanitized exports.

Do not use a Render Postgres query tool against a Supabase-hosted database. Do not request or store service-role keys in chat.

### 6.4 Direct database inspection safety
When authorized database access becomes available:
- use a dedicated read-only database role with catalog/schema visibility only;
- begin with transaction `READ ONLY`;
- set statement and lock timeouts;
- run only allowlisted catalog queries;
- prohibit SELECT from student/application data tables;
- prohibit DDL, DML, function invocation and SECURITY DEFINER function execution;
- record query text, role, database identity, transaction mode, result row count and digest;
- abort on unexpected permission escalation or target mismatch.

A successful `SELECT` does not prove the role is read-only. The role's attributes, memberships and grants must be independently inspected. No query may be used to probe secrets or retrieve application/student data.

## 7. Evidence acquisition sequence

| Step | Resource | Required evidence | Gate | Current status |
|---|---|---|---|---|
| INV-01 | GitHub repository | repo ID, visibility, default branch, main SHA/tree | G0 | PARTIAL — observed |
| INV-02 | GitHub branch policy | active rules, branch protection, parent rulesets | G3 | PARTIAL — protected=false, rulesets empty; detailed endpoint 403 |
| INV-03 | GitHub connected principal | installation/app identity and exact permission set | G4/G1 | NOT EVALUATED |
| INV-04 | GitHub Actions | workflow files, repository defaults, event/job token permissions, run policy | G4/G5 | PARTIAL — YAML only |
| INV-05 | Render workspace | owner-confirmed workspace identity | G0/G4 | NOT EVALUATED |
| INV-06 | Render service | service ID, linked repo/ref, runtime, region, plan, autoDeploy, health path | G0/G4 | E0 only — render.yaml |
| INV-07 | Render environment | direct key names, linked groups, required-key presence, no values | G4/G5 | NOT EVALUATED |
| INV-08 | Render deployment | deployed commit, status, timestamp, environment and logs metadata | G0/G8 | NOT EVALUATED |
| INV-09 | Supabase project | exact project ref, owner/org, region/status/plan | G0/G4 | E0 only — source declares URL/ref |
| INV-10 | Supabase migrations | provider history, applied versions, drift | G6 | NOT EVALUATED |
| INV-11 | Supabase catalog | schemas, roles, grants, RLS, policies, functions, constraints | G6 | E0 only — source migrations |
| INV-12 | Supabase runtime | pool mode, DB version, connections, backups, resource metrics | G5/G6 | NOT EVALUATED |
| INV-13 | Cross-provider link | repo→service→commit→DB target mapping | G0/G6/G8 | NOT EVALUATED |
| INV-14 | Independent verification | sanitized evidence package and digest review | G9/G11 | NOT STARTED |

## 8. Evidence redaction and handling

Never capture:
- API tokens, OAuth tokens, GitHub App private keys or installation tokens;
- Render API keys, environment variable values, secret files or environment group secret values;
- Supabase service-role/secret keys, JWT signing keys, database passwords or full connection URIs;
- student identifiers, lesson content, assessment answers or activity records;
- raw logs that may contain authorization headers, cookies, signed URLs or PII.

Permitted sanitized data:
- key names and presence booleans;
- resource IDs only where required for cross-reference and approved for the evidence package;
- project ref and region if not sensitive under the owner's policy;
- role names and privilege flags;
- schema/table/function names and policy definitions after review for sensitive literals;
- commit SHA, tree SHA, workflow file SHA and deployment commit SHA;
- status, timestamp, counts and cryptographic digests.

For environment variables, evidence should use a tuple:
`(key_name, source=direct|group|blueprint, present=true|false, secret=true|false, value_captured=false)`.

For every redacted item, retain a redaction marker and reason. Do not hash low-entropy secrets and publish the digest; such hashes can leak guesses. Secret material must be excluded, not merely hashed.

## 9. Stop conditions and failure classification

Stop the inventory immediately if:
- the workspace/project/service identity does not match the user-approved target;
- a tool unexpectedly returns secret values or student/application data;
- the available credential appears to have write permissions beyond the approved documentation-only scope;
- provider output suggests a destructive or irreversible operation is needed to inspect state;
- a read endpoint is unavailable and an alternative would require privileged access not approved;
- the baseline changes during evidence acquisition;
- pagination is incomplete or provider response is truncated;
- evidence provenance cannot be tied to an exact resource and timestamp.

Classify:
- `OBSERVED`: direct, timestamped provider response;
- `SOURCE_DECLARED`: repository/config declaration only;
- `PARTIAL`: some but not all required fields acquired;
- `NOT_EVALUATED`: no valid evidence path;
- `CONFLICT`: sources disagree;
- `STALE`: evidence predates a changed baseline/config;
- `REDACTED`: evidence intentionally omitted;
- `FAILED`: integrity or safety gate violated.

No status is upgraded because the user says "allow" or because a file says a migration was applied. Approval to continue research is not the same as G12 owner approval for an external action.

## 10. Current evidence snapshot and findings

| Item | Observation | Evidence class | Confidence |
|---|---|---|---|
| Repository visibility | Public | E1 | High for API observation |
| Default branch | main | E1 | High |
| Main commit | 9fc8cbb210a758fcd88481487e007f64ad81f6ac | E1 | High |
| Main protected flag | false | E1 | High for branch metadata |
| Repository rulesets | [] | E1 | Limited to connector response scope |
| Detailed branch protection | 403 from integration | NOT EVALUATED | None |
| Connector-visible repo role | push/pull/triage true; admin/maintain false | E2-like metadata | Not token-scope proof |
| Workflow declarations | contents:read and contents:read/actions:read | E0 | High for pinned YAML |
| Live benchmark secret | GROQ_API_KEY referenced in workflow | E0 | Existence/value not proven |
| Render plan | free in render.yaml | E0 | Not live plan proof |
| Supabase project ref | qegzcuofhstbywalmvxw in source URL/comment | E0 | Not live project identity proof |
| Supabase migration history | ten files in repository | E0 | Not applied-state proof |
| Production DB schema/RLS | unknown | NOT EVALUATED | None |
| Render service identity/deploy | unknown | NOT EVALUATED | None |
| Cross-provider deployment linkage | unknown | NOT EVALUATED | None |

Findings:
- **D01-REPO-001:** main has no protection flag in observed branch metadata — HIGH.
- **D01-REPO-002:** exact connected credential permissions are not attested — CRITICAL.
- **D01-REPO-003:** detailed branch protection could not be read — HIGH.
- **D01-CI-001:** workflow YAML permissions are narrow but effective runtime token permissions are not measured — HIGH.
- **D01-CI-002:** manual topic benchmark references a live Groq secret; dispatch and secret scope require a separate controlled approval — HIGH.
- **D01-RENDER-001:** render.yaml is source-declared only; live service linkage, deploy and environment groups unknown — HIGH.
- **D01-DB-001:** migration files and comments do not prove production migration state — CRITICAL.
- **D01-DB-002:** service-role key is declared server-side; actual presence, scope, rotation and exposure status unknown — CRITICAL.
- **D01-LINK-001:** GitHub→Render→Supabase resource chain has no provider-attested cross-link evidence — HIGH.

## 11. Readiness impact

- G0: repository identity and main baseline have a current read-only observation; provider-side resource baseline remains open.
- G1: owner identity/approval mechanism NOT EVALUATED.
- G3: main protection status is concerning; branch policy decision remains open.
- G4: exact GitHub/Render/Supabase credential permissions NOT ATTESTED.
- G5: verifier isolation and numeric resource limits NOT MEASURED.
- G6: production DB state, RLS, migrations and transaction behavior NOT EVALUATED.
- G8: live deployment linkage and recovery evidence NOT EVALUATED.
- G9: complete sanitized evidence package NOT CREATED.
- G11: independent review NOT STARTED.
- G12: owner approval event ABSENT.

<badge color="warning">NOT READY FOR IMPLEMENTATION</badge>

The repository source baseline is verified, but provider/database runtime evidence is incomplete. No external action can be inferred from this inventory.

## 12. Acceptance criteria

- [ ] Every evidence item has provenance, class, timestamp, scope and redaction record.
- [ ] Repository SHA/tree and provider resources are tied to immutable IDs.
- [ ] GitHub connector permissions are distinguished from token/app effective scopes.
- [ ] Branch protection and rulesets are checked without treating inaccessible endpoints as empty.
- [ ] Render service-level variables and environment-group variables are inventoried without values.
- [ ] Render deploy commit is compared with current GitHub main SHA.
- [ ] Supabase project identity is independently confirmed.
- [ ] Migration history is reconciled with the exact ten source migration files.
- [ ] Database role, grant, RLS, policy, function and constraint inventories are read-only.
- [ ] CI disposable PostgreSQL is not confused with production Supabase.
- [ ] Cross-provider links are directly attested.
- [ ] No token, password, secret value, student data or production row data is collected.
- [ ] No branch, source, workflow, environment, database or deployment mutation occurs.
- [ ] G1-A remains blocked until all hard gates and explicit owner approval close.

## 13. Current state

- Documentation-only evidence inventory plan plus read-only source/provider metadata observations.
- No Render workspace/service was selected or inspected.
- No environment variable values or names were read from a live Render service.
- No Supabase project was accessed; no SQL or migration operation was performed.
- No GitHub token or secret was inspected; no workflow was dispatched.
- No branch, source code, test, permission, database, PR, merge or deployment was changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Next batch

**Batch 531 — D-01 G1-A Evidence Acquisition Decision Matrix and Minimal-Privilege Read-Only Collection Protocol.**

- Convert INV-01–INV-14 into a strict ordered acquisition runbook.
- Map each evidence field to the least-privileged endpoint/tool and the required permission.
- Define which provider reads can be performed through the current connectors and which require owner-supplied exports or separately approved access.
- Define baseline drift detection, pagination completeness and evidence signing.
- Keep provider reads separate from action authority; no secret access or mutation.
- Documentation-only; no actual workspace selection, database access, token inspection or provider mutation.
