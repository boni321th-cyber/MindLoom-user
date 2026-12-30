# D-01 G1-A Open Decision Resolution Research: GitHub Branch Protection, Render Environment-Group Visibility and Supabase Migration Provenance — Batch 546

**Document ID:** MINDLOOM-ARCH-551  
**Research batch:** 546  
**Status:** IN_RESEARCH / DRAFT — authoritative documentation research and decision update; no provider resource selected or accessed  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 535–550  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch researches DF-001–DF-006 using current GitHub, Render and Supabase documentation and the existing repository observations.

Resolved by specification:
- **DF-001:** a separate GitHub App installation with only read permissions is the preferred collector identity; the existing connector principal with `push=true` is not the collector.
- **DF-002:** branch protection and rulesets require different read paths. The branch-protection endpoint requires Administration read; the active-rules-for-branch endpoint can use Metadata read and includes repository/organization rulesets. Ruleset bypass actors are not returned to a read-only caller, so complete bypass review requires an owner-sanitized export rather than granting write to the collector.
- **DF-004:** Render environment-group metadata can be listed without reading values, but the available environment-group variable representation can include secret values. The current Render MCP tool returns only direct service key names and does not enumerate group variable names. Therefore linked-group key names require an owner-sanitized export or remain PARTIAL; no broad secret-value read is justified.
- **DF-006:** Supabase migration history is not a remote SQL checksum attestation. Use source blob digests, provider migration version/name/timestamp history, live schema fingerprint and a separate signed execution receipt.

Still requires owner/provider evidence:
- **DF-003:** exact Render workspace/service and account identity;
- **DF-005:** whether the owner prefers sanitized Supabase exports or separately provisions a metadata-only database role.

No provider account, workspace, environment group, Supabase project or database was accessed.

## 2. Decision register

| Decision | Result | Status | Evidence/owner action |
|---|---|---|---|
| DF-001 GitHub collector identity | separate read-only GitHub App installation is preferred | RESOLVED_BY_SPEC | owner/admin must provision and attest exact repository/permission scope |
| DF-002 branch protection visibility | use Metadata-read branch-rules endpoint + Administration-read classic protection endpoint; bypass actors need owner export | RESOLVED_BY_SPEC with visibility limitation | owner/admin provides bypass-actor export if required |
| DF-003 Render workspace/service | cannot identify from repository YAML or connected-account assumption | OWNER_DECISION_REQUIRED | owner confirms exact workspace and service IDs |
| DF-004 Render env-group key names | list group metadata safely; no key-only variable endpoint exposed by current connector; group variable retrieval may include values | RESOLVED_BY_SPEC / PROVIDER_EVIDENCE_REQUIRED | owner-sanitized key-name-only export or mark PARTIAL |
| DF-005 Supabase catalog path | sanitized schema/migration/security exports are preferred; metadata-only DB role is alternative | OWNER_DECISION_REQUIRED | owner chooses export or separately approved role |
| DF-006 migration provenance | source digests + remote version/name/timestamp history + schema fingerprint + signed execution receipt | RESOLVED_BY_SPEC | future migration runner must produce exact digest-bound receipt |

## 3. DF-001 — GitHub read-only collector identity

### 3.1 Preferred profile
Create a dedicated GitHub App installation or equivalent fine-grained identity scoped to the exact repository. Grant only:
- Metadata: read;
- Contents: read;
- Actions: read only if CI run metadata is required;
- Administration: read only if classic branch protection must be read.

No write permission is required for evidence acquisition. No Secrets or Variables permission is required. The current connector-visible principal has `push=true` and therefore must not be described as a read-only collector.

GitHub App installation tokens can be scoped to explicit repository IDs and permission subsets, and expire after one hour. The app's private key remains in a broker, not in the collector or chat. [GitHub installation access tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app).

### 3.2 Public repository option
The target repository is public, so many source and ruleset metadata endpoints can be read without authentication. This is a viable lowest-privilege option for public source metadata, subject to public rate limits and endpoint behavior. It does not provide all private/admin details and must not be used to infer unavailable settings.

### 3.3 Decision
DF-001 is resolved by design: use an unauthenticated public read where sufficient, otherwise a separate read-only GitHub App installation. Do not use the currently connected push-capable principal for the least-privilege acquisition identity.

## 4. DF-002 — GitHub branch protection and rulesets

GitHub exposes distinct endpoints:

### 4.1 Classic branch protection
`GET /repos/{owner}/{repo}/branches/{branch}/protection`
- fine-grained tokens require Administration repository permission: read;
- returns classic branch protection settings such as required status checks, pull request reviews, restrictions and admin enforcement;
- the previous connector request returned 403, so this detailed result remains NOT_EVALUATED.

Source: [GitHub protected branches REST API](https://docs.github.com/en/rest/branches/branch-protection).

### 4.2 Active rules applying to a branch
`GET /repos/{owner}/{repo}/rules/branches/{branch}`
- requires Metadata repository permission: read for fine-grained tokens;
- returns all active rules applying to the branch, including rules configured at repository or organization level;
- excludes rulesets in disabled or evaluate enforcement state;
- can be used without authentication for public resources.

Source: [GitHub rules REST API](https://docs.github.com/en/rest/repos/rules).

### 4.3 Ruleset enumeration
`GET /repos/{owner}/{repo}/rulesets`
- requires Metadata read or Rulesets read;
- includes parent-level rulesets by default when `includes_parents=true`;
- paginated; all pages must be retrieved;
- a list of rulesets is not the same as the evaluated active rules for one branch.

Source: [GitHub rulesets endpoint](https://docs.github.com/en/rest/repos/rules).

### 4.4 Bypass actor visibility
GitHub documents that the `bypass_actors` property is only returned when the caller has write access to the ruleset, to prevent leaking sensitive information. A read-only collector cannot independently enumerate all bypass actors through that response.

Decision:
- do not grant write permission to the collector merely to reveal bypass actors;
- request a sanitized owner/admin export of bypass actors and enforcement mode;
- if unavailable, mark bypass review PARTIAL and keep G3 open.

### 4.5 Correction to the earlier baseline interpretation
The earlier empty repository-rulesets response does not by itself prove that no active branch rules apply. The active-rules-for-branch endpoint was not queried in the earlier audit, and the classic branch-protection endpoint returned 403. Therefore:
- observed branch metadata `protected=false` remains a valid recorded field;
- empty ruleset list remains a point-in-time response;
- the complete active protection/ruleset state for main remains NOT_EVALUATED pending the exact read path and bypass-actor limitation.

## 5. DF-003 — Render workspace/service identity

Repository `render.yaml` only declares a service configuration. It does not identify the live workspace or prove the service exists.

Render API provides:
- workspace-scoped service listing;
- environment-group listing;
- project/environment metadata;
- service and deployment records.

The owner must identify the intended workspace first. Then the collector may enumerate candidate services in that workspace and match the service ID to the repository link/ref.

Sources:
- [Render API](https://render.com/docs/api)
- [Render API reference](https://api-docs.render.com/).

No service name may be used as a substitute for immutable service ID and owner-confirmed workspace ID.

Decision: DF-003 remains OWNER_DECISION_REQUIRED. No Render workspace has been selected.

## 6. DF-004 — Render environment-group visibility

### 6.1 Safe metadata
Render's list-environment-groups endpoint returns group metadata such as:
- group ID/name;
- owner/workspace ID;
- created/updated times;
- service links;
- environment ID.

It does not expose the variable key/value array in the documented list response. This is suitable for enumerating group identity and service linkage without reading values. [List environment groups](https://api-docs.render.com/reference/list-env-groups).

### 6.2 Direct service variables
The service environment-variable endpoint returns only variables directly attached to that service, not variables from linked environment groups. Its response schema includes `key` and `value`. The current Render MCP `list_environment_variables` tool is safer because its tool contract returns key names only, but it does not include linked group variables. [List service environment variables](https://api-docs.render.com/reference/get-env-vars-for-service).

### 6.3 Environment-group variables
Render's API permission model separates:
- view environment groups;
- view environment-group variable and secret-file values.

The latter is a sensitive read permission. Render's environment-group API responses may include `envVars` with `key` and `value`, and secret files with `name` and `content`; the response can omit these arrays when the caller lacks permission to read secret values. There is no verified key-name-only environment-group variable endpoint in the current connector inventory. [Render API key permissions](https://render.com/docs/api-keys) [Create/retrieve environment group response shape](https://api-docs.render.com/reference/create-env-group).

### 6.4 Safe decision
- list environment-group IDs, names, workspace ownership and service links using metadata-only permission;
- do not grant permission to view group variable/secret-file values just to inventory key names;
- obtain an owner-generated sanitized export containing key names and presence/secret booleans only;
- otherwise record the linked group identity but mark its key-name inventory PARTIAL.

This is a real limitation, not a reason to use a more privileged credential.

## 7. DF-005 — Supabase catalog access method

Preferred order:
1. owner-generated sanitized project overview and migration-history export;
2. owner-generated schema-only dump plus RLS/role/grant/function report;
3. if necessary, a separately approved metadata-only database role with no app-row SELECT, no BYPASSRLS and no elevated membership.

Reject the predefined broad read-only role if it grants `pg_read_all_data` or BYPASSRLS, because it can read application/student rows even though it cannot write.

Owner must decide:
- whether sanitized exports are sufficient;
- whether direct DB metadata inspection is necessary;
- who is authorized to provision the metadata-only role;
- whether the target project is production, staging or development.

DF-005 remains OWNER_DECISION_REQUIRED. No database access occurred.

## 8. DF-006 — Supabase migration provenance

### 8.1 What remote history proves
Supabase CLI migration status compares migration timestamps between local files and the remote migration history. The standard migration history is not a cryptographic attestation of the SQL bytes executed. [Supabase CLI migration list/status](https://supabase.com/docs/reference/cli/supabase-status) [Supabase database migrations](https://supabase.com/docs/guides/deployment/database-migrations).

### 8.2 Required evidence chain
For each future migration operation:
1. pin repository commit/tree;
2. enumerate exact migration files;
3. calculate SHA-256 of each source migration blob;
4. record migration version/name and digest in the approved action envelope;
5. run the supported migration command from that exact checkout;
6. record workflow/run/operation ID and exact command/tool version;
7. sign an execution receipt binding target project ref, commit SHA, migration version/name and source blob digest;
8. capture sanitized CLI result and provider operation outcome;
9. read remote migration version/name/timestamp history after execution;
10. compare live schema fingerprint, RLS/policy/grant/function state and application compatibility.

The signed execution receipt is the link between exact source bytes and the execution process. Remote migration history is corroborating evidence of applied version/timestamp; schema fingerprint is corroborating evidence of resulting database state.

### 8.3 Limits
- The receipt proves what the trusted executor claims it supplied to the migration runner, not independent provider-side byte storage.
- The provider history timestamp does not prove schema equality.
- The schema fingerprint does not prove migration lineage.
- The Git blob digest does not prove the file was applied.
- Strong provenance requires the receipt, provider history and live schema to agree.

No receipt writer or migration executor is implemented.

## 9. Updated decision register

| ID | Status | Next required proof |
|---|---|---|
| DF-001 | RESOLVED_BY_SPEC | owner provisions/attests read-only GitHub App or unauthenticated public reads |
| DF-002 | RESOLVED_BY_SPEC / PROVIDER_EVIDENCE_REQUIRED | active branch rules read; classic protection read or export; bypass actor export |
| DF-003 | OWNER_DECISION_REQUIRED | exact Render workspace/service IDs |
| DF-004 | PROVIDER_EVIDENCE_REQUIRED | metadata-only group list + owner-sanitized key-name export, else PARTIAL |
| DF-005 | OWNER_DECISION_REQUIRED | sanitized export vs metadata-only DB role decision |
| DF-006 | RESOLVED_BY_SPEC | future signed execution receipt + remote version/timestamp history + schema fingerprint |

## 10. Acceptance criteria

- [ ] GitHub source collector is separate and has no write permissions.
- [ ] Active rules for main are distinguished from classic branch protection.
- [ ] Ruleset bypass actors are not obtained by granting write to the collector.
- [ ] Empty repository ruleset response is not treated as proof of no active rules.
- [ ] Render workspace/service is owner-confirmed.
- [ ] Environment-group metadata is inventoried without secret-value read.
- [ ] Group key-name inventory is owner-sanitized or marked PARTIAL.
- [ ] Supabase migration version/timestamp, source blob digest and live schema are three distinct claims.
- [ ] Future migration receipt binds exact source digest to project ref and execution run.
- [ ] DF-003 and DF-005 remain explicitly unresolved pending owner decision.
- [ ] No provider resource, credential, environment group or database is accessed in this batch.

## 11. Current state

- Documentation-only open-decision research.
- DF-001 and DF-002 resolved by specification, subject to owner/provider evidence.
- DF-004 safe boundary resolved; key-name completeness still requires owner-sanitized export or remains PARTIAL.
- DF-003 and DF-005 require owner decisions.
- DF-006 provenance design resolved; no execution receipt implementation exists.
- No provider account, workspace, service, environment group, Supabase project or database accessed.
- No credential, source, workflow, branch, PR, merge or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Next batch

**Batch 547 — D-01 G1-A Evidence Gap Closure Plan, Owner-Supplied Export Contracts and Safe Resource Identity Confirmation.**

- Define sanitized export templates for Render environment groups and Supabase project/database metadata.
- Define owner confirmation format for Render workspace/service and Supabase project identity.
- Map each unresolved DF decision to exact evidence and accepted export format.
- Define how to validate exports without collecting secret values or application rows.
- Documentation-only; no export requested, no provider access and no credential.
