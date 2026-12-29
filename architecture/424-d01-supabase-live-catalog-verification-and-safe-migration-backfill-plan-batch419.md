# D-01 Supabase Live Catalog Verification Checklist and Safe Migration/Backfill Plan — Batch 419

**Document ID:** MINDLOOM-ARCH-424  
**Research batch:** 419  
**Status:** IN_RESEARCH / DRAFT — live-catalog verification and migration plan; no live DB query or migration applied  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 416–423  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

Repository migrations are not proof of the deployed Supabase catalog. Before changing voice jobs or introducing a durable queue, compare:
- repository migration files;
- Supabase migration ledger;
- live table/column/constraint/index definitions;
- live roles, grants, RLS and policies;
- function definitions, owners, security mode and EXECUTE grants;
- actual data counts and expiry state.

No Supabase database connector is available in this workflow, so this batch does not query the live project. It provides read-only SQL for an authorized operator to run in the Supabase SQL Editor or trusted read-only database session.

The safe migration plan is additive, staged and reversible at the application level. Existing rows with NULL user_id must not be assigned an owner by inference. They remain inaccessible to owner-filtered API access and should expire/clean up under the approved retention policy.

## 2. Preflight safety

Before running any query:
- use a read-only session/role where possible;
- do not run UPDATE/DELETE/ALTER/CREATE during catalog inspection;
- do not export raw job IDs, user IDs, payloads, results or provider content;
- return aggregate counts and schema metadata only;
- redact project identifiers if reports leave the operational team;
- preserve query timestamp, database version and migration ledger digest;
- do not paste service-role keys or database passwords into query text or reports.

All queries in Sections 3–8 are SELECT-only.

## 3. Database and migration ledger verification

### 3.1 Database version and environment

```sql
select
  current_database() as database_name,
  current_user as executing_role,
  current_setting('server_version') as postgres_version,
  now() at time zone 'utc' as checked_at_utc;
```

Do not include connection strings or secrets in the report.

### 3.2 Applied migration ledger

```sql
select version, name
from supabase_migrations.schema_migrations
order by version;
```

Compare with the exact migration filenames in the pinned repository commit. Classify:
- applied in DB and present in repo;
- applied in DB but missing from repo;
- present in repo but not applied;
- duplicate/edited migration version;
- failed/partial migration state.

A mismatch blocks migration until reconciled. Never assume the repository's latest migration is deployed.

## 4. Live schema, grants and RLS

### 4.1 Voice job columns and constraints

```sql
select
  column_name,
  data_type,
  is_nullable,
  column_default
from information_schema.columns
where table_schema = 'public'
  and table_name = 'voice_generation_jobs'
order by ordinal_position;
```

```sql
select
  conname,
  contype,
  pg_get_constraintdef(oid) as definition,
  convalidated
from pg_constraint
where conrelid = 'public.voice_generation_jobs'::regclass
order by conname;
```

### 4.2 Indexes and RLS

```sql
select indexname, indexdef
from pg_indexes
where schemaname = 'public'
  and tablename = 'voice_generation_jobs'
order by indexname;
```

```sql
select
  c.relname,
  c.relrowsecurity,
  c.relforcerowsecurity
from pg_class c
join pg_namespace n on n.oid = c.relnamespace
where n.nspname = 'public'
  and c.relname = 'voice_generation_jobs';
```

```sql
select
  schemaname, tablename, policyname, permissive,
  roles, cmd, qual, with_check
from pg_policies
where schemaname = 'public'
  and tablename = 'voice_generation_jobs'
order by policyname;
```

### 4.3 Effective table grants

```sql
select
  grantee, privilege_type, is_grantable
from information_schema.role_table_grants
where table_schema = 'public'
  and table_name = 'voice_generation_jobs'
order by grantee, privilege_type;
```

Also inspect column-level grants for result/payload/lease fields if present. A table-level grant may override the intent of a narrow column grant.

## 5. Roles and function security

### 5.1 Roles and memberships

```sql
select rolname, rolcanlogin, rolsuper, rolcreatedb,
       rolcreaterole, rolreplication, rolbypassrls
from pg_roles
order by rolname;
```

```sql
select
  parent.rolname as granted_role,
  member.rolname as member_role,
  m.admin_option
from pg_auth_members m
join pg_roles parent on parent.oid = m.roleid
join pg_roles member on member.oid = m.member
order by granted_role, member_role;
```

Do not grant membership in privileged roles to a worker identity without an explicit threat review.

### 5.2 Relevant functions

```sql
select
  n.nspname as schema_name,
  p.proname as function_name,
  pg_get_function_identity_arguments(p.oid) as arguments,
  pg_get_userbyid(p.proowner) as owner,
  p.prosecdef as security_definer,
  p.proconfig as function_settings,
  p.proacl as function_acl
from pg_proc p
join pg_namespace n on n.oid = p.pronamespace
where p.proname in (
  'consume_rate_limit',
  'enqueue_job',
  'claim_next_job',
  'heartbeat_job',
  'complete_job',
  'fail_job',
  'request_cancel',
  'expire_job'
)
order by schema_name, function_name, arguments;
```

The query is designed to find both existing and future queue functions; absence is a valid result.

### 5.3 Function EXECUTE grants

```sql
select
  n.nspname as schema_name,
  p.proname as function_name,
  pg_get_function_identity_arguments(p.oid) as arguments,
  coalesce(grantee.rolname, 'PUBLIC') as grantee,
  privilege_type
from pg_proc p
join pg_namespace n on n.oid = p.pronamespace
cross join lateral aclexplode(coalesce(p.proacl, acldefault('f', p.proowner))) acl
left join pg_roles grantee on grantee.oid = acl.grantee
where p.proname in (
  'consume_rate_limit',
  'enqueue_job',
  'claim_next_job',
  'heartbeat_job',
  'complete_job',
  'fail_job',
  'request_cancel',
  'expire_job'
)
order by schema_name, function_name, grantee, privilege_type;
```

Inspect the exact function body separately in a restricted review when necessary. Never assume that a function is safe because its name sounds narrow.

## 6. Data-state aggregate verification

### 6.1 Voice job status/ownership/expiry counts

```sql
select
  status,
  (user_id is null) as owner_missing,
  (expires_at <= now()) as expired,
  count(*) as row_count
from public.voice_generation_jobs
group by status, owner_missing, expired
order by status, owner_missing, expired;
```

### 6.2 Result-size profile

```sql
select
  count(*) filter (where result is not null) as rows_with_result,
  max(pg_column_size(result)) as max_result_bytes,
  percentile_cont(0.50) within group (order by pg_column_size(result))
    filter (where result is not null) as p50_result_bytes,
  percentile_cont(0.95) within group (order by pg_column_size(result))
    filter (where result is not null) as p95_result_bytes
from public.voice_generation_jobs;
```

Do not select result JSON itself. This query reports size only.

### 6.3 Rate-limit table migration residue

```sql
select
  n.nspname as schema_name,
  c.relname as table_name,
  c.reltuples::bigint as estimated_rows,
  c.relrowsecurity
from pg_class c
join pg_namespace n on n.oid = c.relnamespace
where c.relname = 'api_rate_limits'
  and n.nspname in ('public', 'private')
order by n.nspname;
```

Estimated row counts are approximate. Confirm live function dependencies before any cleanup of public.api_rate_limits.

## 7. Verification report and stop rules

The operator report must include:
- checked_at_utc and database version;
- exact repository commit/tree;
- applied migration list digest;
- live table/column/constraint/index fingerprint;
- role and membership fingerprint;
- grants/RLS/policy fingerprint;
- function owner/security/search_path/ACL fingerprint;
- aggregate job counts by state/owner_missing/expired;
- result-size distribution;
- public/private rate-limit table existence and function dependency;
- mismatches and reviewer decision.

Stop if:
- expected table/column is missing;
- live migration ledger differs unexpectedly;
- owner column is nullable when policy requires non-null for new jobs;
- unexpected role has DML or function EXECUTE;
- service_role/secret key appears outside trusted server;
- RLS disabled or policies/grants differ from reviewed state;
- function is SECURITY DEFINER with privileged owner or unsafe search_path;
- unknown function can mutate job state;
- there are active jobs that cannot be safely migrated;
- payload/result data cannot be reconciled with retention/ownership.

## 8. Legacy row policy

The ownership migration explicitly leaves existing rows with NULL user_id and notes they are inaccessible through owner-filtered API.

Rules:
- never infer user_id from job UUID, IP, timestamp, browser session or nearby records;
- do not expose legacy rows to authenticated users;
- count rows only, not raw identifiers, in the preflight report;
- allow expired rows to be removed under the approved retention policy;
- for unexpired rows, either retain inaccessible until expiry or use an independently verified ownership mapping with a reviewed evidence trail;
- if no reliable owner mapping exists, do not backfill; expire/delete according to policy;
- record aggregate cleanup counts and preserve only the minimum audit metadata required.

Before making user_id NOT NULL, prove all retained rows have valid owners or move legacy rows to a separate inaccessible archive with its own retention decision.

## 9. Safe additive migration/backfill sequence

### Stage 0 — Read-only preflight
- run all catalog/data aggregate queries;
- compare applied migrations with repository;
- capture backup/restore point and exact row counts;
- verify no active job is in an ambiguous processing state;
- owner/security approval before any mutation.

### Stage 1 — Additive schema
- add new nullable queue fields and transition-event table;
- add idempotency and claim/lease indexes;
- create narrow RPCs and role grants;
- keep existing four status values and API path operational;
- no destructive column removal.

### Stage 2 — Shadow validation
- generate static report and compare legacy job shape to new model;
- exercise RPCs in staging with synthetic jobs;
- verify role/grant/RLS behavior;
- do not execute production jobs through both paths.

### Stage 3 — Controlled dual compatibility
- new API path writes required durable payload reference and job metadata through enqueue RPC;
- legacy rows remain read-only/owner-filtered;
- do not dual-execute one job in old and new worker paths;
- compare state/availability reports without invoking duplicate handlers.

### Stage 4 — Worker cutover
- enable one worker class at a time;
- claim through RPC and validate lease/registry/build digest;
- verify completion, cancellation and expiry;
- keep kill switch disabled for all other classes.

### Stage 5 — Revoke direct mutation
- inventory all remaining direct service_role DML callers;
- move each caller to narrow RPC;
- revoke direct DML on voice job table from runtime roles only after caller migration is proven;
- retain audited operator recovery path.

### Stage 6 — Constraint tightening
- validate owner IDs, status invariants and required fields;
- apply NOT NULL/check/unique constraints after backfill/cleanup evidence;
- preserve legacy history according to retention policy.

### Stage 7 — Cleanup
- remove obsolete public rate-limit table only after live function/dependency/catalog proof and backup;
- remove old job fields only after compatibility window closes and rollback plan no longer needs them;
- no cleanup by assumption.

## 10. Rollback and forward-fix rules

- Prefer additive migrations; avoid destructive rollback of schema objects after data is written.
- Roll back application routing/worker flags to the last compatible version.
- Keep old schema fields until new worker/API version is stable and data reconciliation passes.
- If a new RPC fails, stop new enqueue/claim; preserve existing jobs and payload references.
- Do not restore old direct service_role DML as an unreviewed emergency workaround.
- If migration partially applies, inspect live catalog and migration ledger before retrying; do not blindly rerun DDL.
- Backups must be tested for restoration and deletion tombstone reapplication.

## 11. Findings

| ID | Severity | Finding |
|---|---|---|
| LIVE419-01 | BLOCKER | repository migration files do not prove live database catalog state |
| LIVE419-02 | HIGH | legacy NULL-owner rows must not be assigned owners by inference |
| LIVE419-03 | HIGH | live role/function ACLs and SECURITY DEFINER owners must be checked before queue RPC rollout |
| LIVE419-04 | HIGH | result-size and expiry aggregates are required before deciding whether JSON result storage is acceptable |
| LIVE419-05 | HIGH | public.api_rate_limits may be obsolete but cannot be dropped without live dependency evidence |
| LIVE419-06 | MEDIUM | additive schema and app rollback are safer than destructive migration rollback |

## 12. Acceptance gates

- [ ] Read-only catalog verification completed by authorized operator.
- [ ] Applied migration ledger matches reviewed repository history.
- [ ] Live roles, memberships, grants, RLS and policies match the intended privilege matrix.
- [ ] Function owner, security mode, search_path and EXECUTE grants are reviewed.
- [ ] Job data counts/expiry/result-size profile are captured without exposing payloads.
- [ ] Legacy NULL-owner rows are not backfilled by inference.
- [ ] Backup/restore point exists and restore procedure is tested.
- [ ] Additive migration and staged cutover are approved.
- [ ] Direct service_role DML is revoked only after all callers are migrated.
- [ ] Public rate-limit table cleanup is based on live catalog proof.
- [ ] No live query, migration, schema or data change was performed by this batch.

## 13. Status and next batch

D-01 remains PENDING. A read-only live catalog checklist and staged additive migration/backfill plan are documented. The live Supabase project has not been queried in this workflow; repository migration evidence and deployed catalog state remain distinct until an authorized operator runs the checks.

No live database query, SQL, migration, backfill, RLS, grants, API, source, tests, PR, merge, activation or deployment changed.

**Next Batch 420 — D-01 API/Worker Service Identity, Secret Rotation and Credential Boundary Audit.**

- Map service-role/secret credentials across API, workers, CI and local environments.
- Define least-privilege worker identity and rotation without exposing credentials.
- Specify secret handling, environment separation and incident response.
- Audit current code references to SUPABASE_SERVICE_ROLE_KEY and provider secrets.
- Documentation-only; no credential access or rotation.
