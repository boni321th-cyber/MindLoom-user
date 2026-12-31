# D-01 G1-A Provider Snapshot Identity, Freshness, Drift and Contradiction Adjudication — Batch 557

**Document ID:** MINDLOOM-ARCH-562  
**Research batch:** 557  
**Status:** IN_RESEARCH / DRAFT — snapshot/freshness and contradiction protocol; no provider access or implementation  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–561  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch defines how evidence from immutable Git objects and mutable GitHub, Render and Supabase resources is assigned a snapshot identity, evaluated for freshness, reconciled when observations drift and adjudicated when sources disagree.

The key decisions are:

1. **A snapshot is a typed identity, not a timestamp.** Commit/tree/blob, provider resource revision, ETag, deploy ID, migration history and database schema fingerprint are different anchors.
2. **Freshness is claim-specific.** No universal TTL can safely govern immutable source code, branch policy, deploy state, environment-key inventory and database security metadata.
3. **Latest observation does not automatically win.** Preserve every observation, evaluate source authority, scope and time interval, and classify conflict explicitly.
4. **ETag is a representation validator, not a universal content hash or atomic snapshot token.** A 304 response supports unchanged representation under the same request/authorization context, not proof that related resources remained unchanged.
5. **Supabase read-only role choice is security-critical.** Supabase documents that its built-in supabase_read_only_user reads every table through pg_read_all_data and bypasses RLS. That role is therefore not acceptable for a metadata-only evidence acquisition whose policy prohibits application-row access.
6. **Cross-provider evidence is interval-coherent only when the individual anchors and time windows support it.** GitHub commit equality and Render deploy commit equality link source/deploy identity; they do not prove runtime health or database migration equivalence.

No provider resource was queried and no owner approval or implementation is created by this batch.

## 2. Snapshot identity model

Every evidence record has one or more typed snapshot anchors. Do not collapse them into one generic revision string.

| Snapshot type | Identity fields | Mutability | What it establishes |
|---|---|---|---|
| GIT_OBJECT_SNAPSHOT | repository_id, commit_sha, tree_sha, path, Git blob object ID, raw SHA-256 | Immutable content-addressed objects | Exact source bytes at a commit/tree |
| GIT_REF_OBSERVATION | repository_id, ref name, resolved object ID, observed_at | Mutable pointer | What the ref resolved to at one observation |
| GITHUB_POLICY_OBSERVATION | repository_id, branch, endpoint/ruleset IDs, ETag/updated_at where available, observed interval | Mutable | Policy representation returned for scope/time |
| GITHUB_CI_OBSERVATION | workflow_run_id, run_attempt, head_sha, job IDs, status/conclusion, observed_at | Mutable lifecycle | CI run state at observation time |
| RENDER_SERVICE_OBSERVATION | workspace_id, service_id, updatedAt/config projection digest, observed interval | Mutable | Service configuration projection at observation |
| RENDER_DEPLOY_OBSERVATION | service_id, deploy_id, status, commit/image identity, updatedAt, observed_at | Mutable lifecycle | Deploy state at observation |
| RENDER_ENV_INVENTORY | service_id/group_id, source_kind, key-name set digest, updatedAt if exposed, observed interval | Mutable | Key-name inventory projection, not secret values |
| SUPABASE_PROJECT_OBSERVATION | project_ref, project/database identity, provider update/version fields, observed_at | Mutable | Project metadata at observation |
| SUPABASE_MIGRATION_HISTORY | project_ref, version/name set digest, observed_at | Append-oriented but visibility/provider semantics apply | Provider-reported migration history, not SQL checksum |
| SUPABASE_CATALOG_SNAPSHOT | project_ref, database identity, transaction/query-set ID, schema fingerprint, query interval | Mutable | Selected catalog projection at transaction/interval |
| SUPABASE_SECURITY_SNAPSHOT | project_ref, database identity, role/query-set digest, policy/grant fingerprint, query interval | Mutable | Selected security metadata projection |
| CONTROL_ARTIFACT_SNAPSHOT | artifact_id, content_digest, issuer, issued_at, status | Immutable artifact; authority may expire/revoke | Exact approval/review/receipt content and authority state |

A snapshot ID is derived from the canonical typed identity fields and versioned domain prefix. It must not be derived from a display name, mutable dashboard URL or timestamp alone.

## 3. Identity and anchor precedence

### 3.1 Source-code identity

For source-code claims, use this order:
1. raw file SHA-256 and exact bytes;
2. Git blob object ID and file mode/path;
3. tree SHA;
4. commit SHA;
5. branch/ref observation as context only.

A branch name is not an immutable source identity. If main advances during an audit, the pinned commit/tree remains the source baseline; a separate ref observation records the movement.

### 3.2 GitHub policy identity

Use repository ID + exact branch/ref + endpoint identity + ruleset IDs/source IDs + observation interval. An ETag or Last-Modified value is an optional representation validator.

Do not:
- use branch protection ETag as proof of all organization-level rules;
- treat repository ruleset list as equivalent to active rules for a branch;
- treat active rules as a complete list of disabled/evaluate rulesets;
- infer hidden bypass actors from a missing field;
- infer no policy change from a 304 response if the request URL, filters, API version or authorization scope changed.

### 3.3 Render identity

Use workspace_id + service_id + deploy_id/group_id as appropriate. Render service updatedAt is a resource-update anchor, not necessarily a deployment identity or exact effective runtime configuration fingerprint.

For deploys, preserve the provider deploy status exactly:
- created;
- queued;
- build_in_progress;
- update_in_progress;
- live;
- deactivated;
- build_failed;
- update_failed;
- canceled;
- pre_deploy_in_progress;
- pre_deploy_failed.

Do not map all non-failure statuses to success. The current/live status is time-sensitive and must be observed at a stated time.

### 3.4 Supabase identity

Use project_ref + database identity + query-set digest + observation interval. Migration history and live schema fingerprint are separate anchors. A migration version/name entry is not a content digest. A schema fingerprint covers only the exact catalog projection and query-set version.

## 4. Freshness policy

### 4.1 Freshness is a property of a claim

The claim registry must declare:
- required snapshot type(s);
- maximum age at decision time;
- maximum acquisition interval;
- anchor stability requirements;
- whether a before/after re-read is required;
- acceptable clock uncertainty;
- conflict policy;
- evidence class/method minimum.

No TTL is assigned in this batch because the appropriate windows depend on the claim's risk, provider mutability, decision impact and owner acceptance.

### 4.2 Proposed freshness classes

| Class | Example evidence | Default policy |
|---|---|---|
| F0 — Immutable | Git blob/tree/commit bytes | No time expiry while object identity and integrity remain verifiable |
| F1 — Slowly changing configuration | Repository metadata, Render service config | Claim-specific TTL plus revision/ETag revalidation where available |
| F2 — Security policy | Branch protection, rulesets, DB grants/RLS/policies | Short claim-specific TTL; recheck near any privileged decision |
| F3 — Operational state | Deploy live status, CI run status, health state | Very short TTL; observation time must be adjacent to decision |
| F4 — Sensitive inventory | Environment key names, service/group links | Short TTL; before/after anchor checks; no values |
| F5 — Database metadata | Migration history, schema/security catalog | TTL plus query-set identity and transaction/interval coherence |
| F6 — Authority | Owner approval, reviewer attestation, credential/approval revocation state | Expiry/revocation check at point of use; never rely only on issue time |

The class does not assign a numeric TTL. A TTL value must be an owner-approved claim policy and may differ by operation.

### 4.3 Freshness calculation

For an observation:
- age = decision_time − observed_at;
- uncertainty interval = [observed_at − clock_uncertainty, observed_at + clock_uncertainty];
- maximum age = claim policy TTL;
- maximum acquisition interval = claim policy bound.

Freshness is satisfied only if:
1. observation age is within the claim TTL after accounting for uncertainty;
2. the collection interval is within the maximum acquisition interval;
3. required anchors remain stable;
4. the source/permission profile still satisfies the claim;
5. no later contradictory observation invalidates the claim;
6. required revalidation has been performed at decision time.

If clock uncertainty makes the TTL boundary ambiguous, classify as PARTIAL/NOT_EVALUATED rather than rounding toward freshness.

## 5. Provider-specific drift detection

### 5.1 GitHub

**Immutable source**
- Pin repository_id, commit SHA, tree SHA, path and blob ID.
- Recompute raw SHA-256 from fetched bytes.
- Branch movement does not invalidate the pinned source snapshot.
- A changed blob under the same path is a new source identity, not a silent update.

**Mutable policy**
- Capture ETag/Last-Modified when returned.
- Conditional GET with If-None-Match/If-Modified-Since may return 304 if the selected representation has not changed.
- Keep URL, filters, API version, media type and authorization scope stable when reusing validators.
- 304 is evidence that the same representation is unchanged according to that endpoint; it is not a global snapshot lock.
- Re-fetch relevant ruleset/branch policy if permission profile, parent inclusion, branch name or endpoint scope changes.

**CI**
- Workflow run status may evolve from queued/in_progress to a terminal status.
- Preserve each observation; do not overwrite a prior state as if it never existed.
- A terminal conclusion is valid only for the exact run_attempt and head_sha.

### 5.2 Render

- Service updatedAt is a provider update timestamp; retain the exact field and observation time.
- Re-read service details and linked environment-group IDs before/after key-name inventory.
- Re-read deploy detail when status is operationally important; preserve deploy_id and updatedAt.
- A deploy may transition through created/queued/build/update states to live or failure/cancelled.
- If service configuration changes while a deploy is running, the deploy record and service record may refer to different effective revisions.
- Do not infer the current live deploy from a stale list page; retrieve the exact deploy and verify current status.
- If API does not provide ETag or immutable config revision, classify as interval observation; do not manufacture a strong validator.

### 5.3 Supabase

- Capture project_ref/database identity before and after catalog/security collection.
- Migration history endpoint observation and SQL catalog snapshot are separate records.
- Use a transaction with a documented isolation/read-only mode where supported; record the actual isolation and read-only state.
- A repeatable-read transaction can provide a consistent view for queries inside that transaction, but does not make a separate Management API request part of the same transaction.
- Re-run the approved metadata query set and compare schema fingerprints if the acquisition window is long or the claim requires drift detection.
- If schema fingerprint changes, retain both snapshots and mark the interval as drifted; do not overwrite the earlier record.
- A role that is described as read-only may still have broad SELECT visibility. Supabase documents its built-in supabase_read_only_user as reading every table through pg_read_all_data and bypassing RLS; this role must not be used for a no-application-row evidence policy.
- Prefer a narrowly scoped custom role or owner-sanitized metadata export. If the role cannot see all required catalog metadata without broader table access, record the limitation and leave the security/catalog claim PARTIAL. Do not silently widen access.

## 6. Snapshot coherence across providers

A cross-provider claim must define its coherence relation explicitly.

| Claim | Required coherence |
|---|---|
| GitHub source ↔ Render deploy source | Exact commit SHA equality; repo identity linkage; deploy observation time |
| GitHub workflow ↔ Render deploy | Exact commit SHA; workflow run_attempt/head_sha; deploy status and trigger |
| Render service ↔ environment groups | Service/group IDs stable across before/after observations; direct/group inventories separate |
| Supabase migration source ↔ provider history | Version/name comparison plus source Git blob digests; never imply remote SQL byte equality |
| Supabase migration history ↔ catalog | Same project/database identity and bounded observation interval; independent evidence types |
| Supabase catalog ↔ security | Same database identity; query-set versions and transaction intervals recorded |
| Owner approval ↔ action plan | Exact plan digest, target IDs, allowed operation set and unexpired approval |
| Action receipt ↔ postcondition | Exact operation ID and target; after-state anchor independently re-observed |

A cross-provider package can be coherent without being simultaneous if the claim permits interval observations and the time windows overlap within an approved bound. If it requires atomic state and providers do not offer a shared snapshot token, the claim is NOT PROVABLE by the available evidence.

## 7. Contradiction taxonomy

| Type | Example | Required handling |
|---|---|---|
| C1 — Direct value conflict | Same immutable field differs for same snapshot identity | Preserve both; REJECT or PARTIAL depending on claim criticality |
| C2 — Temporal transition | Deploy status queued then live | Preserve ordered observations; not a contradiction |
| C3 — Scope conflict | Repo ruleset list differs from branch active rules | Reconcile different scopes; do not collapse |
| C4 — Visibility conflict | One caller sees bypass actors, another does not | Treat as permission-dependent visibility; no negative inference |
| C5 — Source/provider divergence | Git migration file digest differs conceptually from provider migration version/name | Not directly comparable; no checksum claim |
| C6 — Anchor drift | Resource updatedAt or schema fingerprint changes during acquisition | Mark snapshot drift and invalidate affected dependent claims |
| C7 — Identity conflict | Same display name maps to different immutable resource IDs | Immutable IDs prevail; unresolved target is blocking |
| C8 — Authority conflict | Owner approval and reviewer attestation disagree | Separate authority domains; owner action remains blocked |
| C9 — Clock ambiguity | Event order cannot be established within uncertainty | Preserve partial order; no forced ordering |
| C10 — Completeness conflict | One source says full inventory while pagination/permissions are incomplete | Completeness claim blocked |

### 7.1 No last-write-wins

The adjudicator must never choose the latest record solely because its timestamp is later. First establish:
- same provider/resource identity;
- same endpoint/query semantics;
- same authorization/visibility;
- same snapshot type;
- comparable time semantics;
- valid freshness and clock uncertainty.

Only then can observations be ordered or interpreted as a state transition.

### 7.2 Source authority hierarchy

The hierarchy is claim-specific, not universal. Proposed defaults:
- immutable Git object bytes for source-content claims;
- provider API response for provider-managed resource state;
- owner confirmation for target intent, not provider state;
- read-only catalog/security evidence for database metadata, not migration SQL body;
- verifier receipt for what the verifier executed, not for external truth;
- reviewer attestation for independent review, not for owner authorization.

A source with higher authority for one claim may be irrelevant to another.

## 8. Invalidation and revalidation

When an anchor changes:
- mark the prior record superseded for current-state claims but retain it historically;
- invalidate dependent claim evaluations and linkage records;
- re-run only the affected acquisition plan if the source contract supports safe targeted revalidation;
- otherwise start a new complete run;
- never rewrite the old evidence record;
- preserve old and new package digests.

Revalidation matrix:

| Change | Revalidate |
|---|---|
| Git ref moves, pinned commit unchanged | Ref observation only; immutable source package remains valid |
| Pinned commit/tree/blob changes | Source inventory, source claims, source-to-deploy linkage |
| GitHub branch ruleset changes | Branch policy and dependent approval/release claims |
| GitHub caller permission changes | Bypass visibility and permission-dependent policy claims |
| Workflow run attempt changes | Exact CI run/job record and CI claim |
| Render service updatedAt/linkage changes | Service config and direct/group environment inventory |
| Render deploy status changes | Deploy state and health/release claims |
| Environment-group updatedAt/linkage changes | Environment key inventory and config linkage |
| Supabase migration history changes | Migration history alignment; catalog only if claim requires it |
| Supabase schema fingerprint changes | Catalog/security claims and dependent migration/coherence claims |
| DB role/permission profile changes | Catalog/security visibility and completeness claims |
| Owner approval expires/revokes | Action authorization immediately; evidence records remain unchanged |

## 9. Freshness and contradiction decision algorithm

1. Validate record schema, digest and provenance.
2. Resolve immutable resource identity.
3. Classify snapshot type and anchor strength.
4. Validate source/permission profile.
5. Compute observation interval and clock uncertainty.
6. Evaluate claim-specific TTL and maximum acquisition interval.
7. Check before/after anchors and provider revision/ETag.
8. Compare observations only within matching identity/scope semantics.
9. Classify difference as transition, scope difference, visibility difference, drift or direct conflict.
10. Invalidate dependent claims when required.
11. Emit COMPLETE/PARTIAL/REJECTED claim status with exact findings.
12. Preserve every original observation and decision receipt.

No automatic repair, overwrite or source-priority shortcut is permitted.

## 10. Proposed finding codes

- FSH001 — snapshot identity is incomplete or based on display name.
- FSH002 — immutable Git object digest mismatch.
- FSH003 — mutable ref presented as immutable source identity.
- FSH004 — freshness TTL missing from claim policy.
- FSH005 — observation exceeds claim-specific freshness window.
- FSH006 — clock uncertainty prevents freshness/order decision.
- FSH007 — ETag/Last-Modified reused with changed request/permission context.
- FSH008 — 304 interpreted as global snapshot consistency.
- FSH009 — provider anchor changed during acquisition.
- FSH010 — cross-provider coherence requirement is not met.
- FSH011 — direct conflict for same snapshot identity.
- FSH012 — source scope/permission mismatch treated as contradiction or absence.
- FSH013 — last-write-wins used without identity/scope reconciliation.
- FSH014 — dependent claim not invalidated after anchor change.
- FSH015 — read-only database role has broader data visibility than policy permits.
- FSH016 — prior observation overwritten rather than retained.
- FSH017 — owner/reviewer authority domains conflated.
- FSH018 — claim asserted from a source that does not establish that claim.

## 11. Acceptance tests

Future tests only; no tests or fixtures created.

### Snapshot identity
- same Git blob bytes at different commits produce same blob digest but distinct commit/tree context;
- same branch name resolves to different commits at different observations;
- branch moves while pinned source tree remains unchanged;
- ETag changes with representation and 304 preserves only the matching request representation;
- ETag is not treated as raw content SHA-256;
- Render service updatedAt changes without a deploy ID change;
- Render deploy transitions status while commit identity remains constant;
- Supabase migration history changes while schema fingerprint remains unchanged;
- schema fingerprint changes while migration history remains unchanged.

### Freshness
- immutable Git object does not expire by TTL;
- stale deploy state fails a release claim;
- fresh policy observation with wrong permission profile fails visibility prerequisite;
- clock uncertainty overlaps TTL boundary and yields PARTIAL;
- expired/revoked owner approval blocks action even when package digest is unchanged.

### Contradiction
- same resource/snapshot/field differing values blocks claim;
- sequential deploy states are classified as transitions;
- different GitHub ruleset scopes are not collapsed into conflict;
- hidden bypass actors are NOT_VISIBLE, not empty;
- display-name collision does not link resources;
- source migration digest is not compared as if it were remote SQL digest;
- conflicting provider snapshots remain retained and both are referenced.

### Supabase least privilege
- built-in supabase_read_only_user rejected for metadata-only policy because its documented role grants broad table read and bypasses RLS;
- custom restricted role has only approved metadata query permissions;
- if required metadata is hidden, record PARTIAL rather than broadening permissions;
- test proves no application table SELECT is issued.

## 12. Open decisions and blockers

1. Numeric freshness TTLs for each claim family.
2. Maximum clock uncertainty and acquisition interval per provider/claim.
3. Exact ETag and Last-Modified support for each selected endpoint.
4. Render service/deploy revision anchors available in the current API version.
5. Supabase transaction isolation and exact catalog query set.
6. Database role that provides sufficient metadata visibility without application-row access.
7. Policy for unresolved direct conflicts: PARTIAL versus REJECTED by claim criticality.
8. Source authority mapping and contradiction reviewer role.
9. Freshness revalidation requirements immediately before privileged actions.
10. Owner approval for all provider/DB access and trust boundaries.

## 13. Current state and change boundary

- Documentation-only snapshot/freshness/contradiction specification.
- No GitHub, Render or Supabase resource queried.
- No database role, credential, migration, export or application row accessed.
- No schema, query, code, dependency, test, fixture, workflow, branch, PR, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Research references

- GitHub REST conditional requests: ETag/Last-Modified and 304 semantics: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- GitHub REST pagination/stable-order behavior: https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api
- Render service object fields, including createdAt/updatedAt: https://api-docs.render.com/reference/service-fields
- Render deploy detail, lifecycle status, commit and timestamps: https://api-docs.render.com/reference/retrieve-deploy
- Render deploy status/trigger model: https://api-docs.render.com/reference/create-deploy
- Supabase PostgreSQL roles: supabase_read_only_user reads every table via pg_read_all_data, bypasses RLS and starts read-only: https://supabase.com/docs/guides/database/postgres/roles
- Supabase Management API project identity and scoped access: https://supabase.com/docs/reference/api/introduction
- RFC 3339 timestamp syntax and offset semantics: https://www.rfc-editor.org/rfc/rfc3339.html

## 15. Next batch

**Batch 558 — D-01 G1-A Claim-Specific Freshness Matrix, Evidence Entailment and Gate Evaluation Rules.**

- Convert snapshot/freshness rules into a claim-by-claim evidence matrix.
- Define exact minimum record types, evidence classes, method/permission prerequisites and independent checks for each claim family.
- Specify contradiction severity, missing-evidence handling and gate dependency propagation.
- Prevent one evidence record or signature from satisfying claims outside its authority.
- Documentation-only; no schemas, provider access, exports or implementation changes.
