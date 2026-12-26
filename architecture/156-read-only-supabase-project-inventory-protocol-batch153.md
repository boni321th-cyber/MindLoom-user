# 156 — Read-Only Supabase Project Inventory & Quota Verification Protocol (Batch 153)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 153 — live Supabase account inspection protocol  
**Document ID:** MINDLOOM-SUPABASE-READONLY-INVENTORY-156  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — query/runbook design only; no connected project inspection  
**Parent documents:** 151–155  
**Scope:** safe project identity, plan/quota, database/disk, schema, RLS, ACL, Storage metadata, backup and usage inspection without reading learner content or secrets.  
**Change type:** Documentation only. No Supabase connection, SQL query, database, Storage bucket, account, migration, test, code, merge or deployment changed.

---

## 0. Purpose and safety boundary

Batch 151 established that public Free-plan quotas cannot identify the user's actual Supabase project state. Batch 152 established that the audited repository has no production document upload/review API or Storage adapter. The next required evidence is a read-only inventory of the correct MindLoom Supabase project.

This document defines the inspection order and SQL query pack. It does not execute anything.

**Inspection is permitted only after the owner explicitly confirms the exact MindLoom Supabase project and authorizes read-only inspection.** The previously connected Render workspace is unrelated and must not be inspected.

### Hard prohibitions

- Do not ask the user to paste passwords, access tokens, service-role keys, secret keys or database connection strings into chat.
- Do not print secret values or environment-variable values.
- Do not query learner document contents, lesson content, private source text, auth user PII or personal uploads.
- Do not run INSERT, UPDATE, DELETE, TRUNCATE, CREATE, ALTER, DROP, GRANT, REVOKE, VACUUM, ANALYZE, extension installation or migration statements.
- Do not run `EXPLAIN ANALYZE`, invoke application RPCs, test uploads, create buckets or generate signed URLs.
- Do not modify `storage.*` tables. Supabase documents the Storage schema as read-only; all object mutations must use the Storage API.
- Do not execute a remote CLI test, dump, backup, restore or migration as part of this read-only pass.
- If project identity is ambiguous, stop before querying.

## 1. Evidence classes

Every inspected field must be recorded as one of:

| State | Meaning |
|---|---|
| `OBSERVED_LIVE` | Read directly from the confirmed project/dashboard/API during this inspection |
| `OBSERVED_REPOSITORY` | Found in the current Git branch, migration or source file |
| `PUBLIC_PLAN_REFERENCE` | Published provider documentation, not account-specific |
| `NOT_CONFIGURED` | Confirmed absent in the inspected scope |
| `UNKNOWN` | Not visible, not queried or permission denied |
| `CONFLICT` | Dashboard, API, repository or SQL evidence disagree |

Do not replace UNKNOWN with zero. For example, a missing Storage bucket listing due to insufficient permission is not proof that there are no buckets.

## 2. Inspection order

### Gate 0 — project identity

Before SQL:
1. Confirm the Supabase organization name and project display name with the owner.
2. Confirm the project reference from the dashboard URL or connected project selector.
3. Record the project region and project status.
4. Confirm that the connection is read-only or that the operator will execute SELECT-only queries.
5. Do not proceed if the connected project is not the intended MindLoom project.

Never record access tokens or database passwords.

### Gate 1 — plan and provider-level usage (dashboard/Management API)

These values are not fully derivable from SQL. Read the dashboard/official Management API metadata without exposing credentials:

| Item | Required evidence |
|---|---|
| Organization plan | Free / Pro / Team / Enterprise |
| Active project count | Actual count under the organization |
| Database quota | Current plan allowance |
| Database usage | Current per-project and organization usage |
| Physical disk usage | Disk utilization and read-only state |
| Compute | Compute size, RAM and connection limits |
| Storage quota | Total allowance and used bytes |
| Storage file-size limit | Global and per-bucket limit |
| Egress | Cached/uncached and total usage, billing-period reset |
| Auth MAU | Used and included quota |
| Edge Function usage | Used and included quota |
| Pause state | Active / paused / restoring / unknown |
| Backups | Automatic backup eligibility, last backup and retention |
| Spend/billing guard | Current plan spend cap and any overage setting |

Record the exact source and observation time. Public plan documentation is only a comparison baseline.

### Gate 2 — database identity and version

Read-only SQL:

```sql
select
  current_database() as database_name,
  current_user as execution_role,
  current_setting('server_version') as postgres_version;
```

This confirms the database session target and role, not the Supabase organization identity. Keep the project reference from Gate 0.

### Gate 3 — database size, extension and table footprint

```sql
select
  pg_database_size(current_database()) as database_bytes;
```

```sql
select
  extname as extension_name,
  extversion as extension_version
from pg_extension
order by extname;
```

```sql
select
  n.nspname as schema_name,
  c.relname as relation_name,
  c.relkind as relation_kind,
  pg_total_relation_size(c.oid) as total_bytes,
  pg_relation_size(c.oid) as heap_bytes,
  pg_indexes_size(c.oid) as index_bytes
from pg_class c
join pg_namespace n on n.oid = c.relnamespace
where c.relkind in ('r', 'm', 'p')
  and n.nspname not in ('pg_catalog', 'information_schema')
order by pg_total_relation_size(c.oid) desc
limit 100;
```

Do not infer physical disk or WAL usage from `pg_database_size`. Capture physical disk and WAL pressure from the Supabase dashboard/metrics. The database-size guide distinguishes the 500 MB Free database quota from the 2 GB physical disk and WAL.

### Gate 4 — RLS and policies

```sql
select
  n.nspname as schema_name,
  c.relname as table_name,
  c.relrowsecurity as rls_enabled,
  c.relforcerowsecurity as rls_forced
from pg_class c
join pg_namespace n on n.oid = c.relnamespace
where c.relkind in ('r', 'p')
  and n.nspname not in ('pg_catalog', 'information_schema')
order by n.nspname, c.relname;
```

```sql
select
  schemaname,
  tablename,
  policyname,
  permissive,
  roles,
  cmd,
  qual,
  with_check
from pg_policies
where schemaname not in ('pg_catalog', 'information_schema')
order by schemaname, tablename, policyname;
```

A table having RLS enabled does not prove the policy is correct. Review each policy against the intended principal/tenant/object ownership model. Do not query actual user rows.

### Gate 5 — object grants and default privileges

```sql
select
  table_schema,
  table_name,
  grantee,
  privilege_type,
  is_grantable
from information_schema.table_privileges
where table_schema not in ('pg_catalog', 'information_schema')
order by table_schema, table_name, grantee, privilege_type;
```

```sql
select
  d.defaclrole::regrole as object_owner,
  n.nspname as schema_name,
  d.defaclobjtype as object_type,
  d.defaclacl as default_acl
from pg_default_acl d
left join pg_namespace n on n.oid = d.defaclnamespace
order by d.defaclrole::regrole::text, n.nspname, d.defaclobjtype;
```

Record whether future tables/functions inherit privileges. An empty `pg_default_acl` result is not by itself proof of safe effective privileges; also record the database's default grants and role memberships.

### Gate 6 — function security and ACL metadata

```sql
select
  n.nspname as schema_name,
  p.proname as function_name,
  pg_get_function_identity_arguments(p.oid) as identity_arguments,
  pg_get_userbyid(p.proowner) as owner_name,
  p.prosecdef as security_definer,
  p.proconfig as function_settings,
  p.proacl as function_acl
from pg_proc p
join pg_namespace n on n.oid = p.pronamespace
where n.nspname in ('public', 'private')
order by n.nspname, p.proname;
```

This query returns metadata, not function bodies. Review any `SECURITY DEFINER` function, effective EXECUTE grants and constrained `search_path` separately. Do not invoke any function during this inventory.

### Gate 7 — Storage bucket metadata and aggregate object usage

Supabase's Storage schema contains metadata; the object bytes are held separately. Query only aggregate metadata and bucket configuration. Never select object names, metadata payloads, signed URLs or file contents.

```sql
select
  id as bucket_id,
  name as bucket_name,
  public as is_public,
  file_size_limit,
  allowed_mime_types
from storage.buckets
order by name;
```

```sql
select
  bucket_id,
  count(*) as object_count,
  sum(
    case
      when metadata->>'size' ~ '^[0-9]+$'
      then (metadata->>'size')::bigint
      else 0
    end
  ) as total_object_bytes,
  count(*) filter (where owner_id is null) as objects_without_owner_id,
  count(*) filter (where owner_id is not null) as objects_with_owner_id
from storage.objects
group by bucket_id
order by bucket_id;
```

Do not list individual object paths or user IDs in the report. The counts above do not prove the owner policies are correct; inspect `pg_policies` for `storage.objects`.

Supabase explicitly states that Storage object metadata and bytes have separate lifecycles and that direct SQL mutation of Storage schema records can leave inaccessible but billable objects. This protocol is SELECT-only.

### Gate 8 — backup state and recovery metadata

Use the dashboard/Management API only to record:
- backup feature eligibility for the confirmed plan;
- latest successful automatic backup timestamp, if available;
- backup retention window;
- export availability and last verified export;
- whether Storage objects have an independent backup;
- object inventory/hash reconciliation date;
- restore drill timestamp and result, if any.

Do not start a backup, export, restore or CLI operation in this read-only pass.

A database backup does not include Storage object bytes. Mark binary recovery UNKNOWN unless an independent object copy and successful reconciliation are evidenced.

## 3. Safe report format

The resulting report should contain only metadata:

| Category | Value | Evidence source | Observed at | Status | Notes |
|---|---|---|---|---|---|
| Project identity | Redacted display name/reference | Dashboard/project selector | UTC timestamp | OBSERVED_LIVE | No credentials |
| Plan | Actual plan | Billing | UTC timestamp | OBSERVED_LIVE | |
| DB quota/usage | Bytes | Billing + SQL | UTC timestamp | OBSERVED_LIVE | Separate quota from disk |
| Physical disk | Bytes/percent | Dashboard | UTC timestamp | OBSERVED_LIVE | WAL included per provider metric |
| Storage usage | Bytes/count | Dashboard + aggregate SQL | UTC timestamp | OBSERVED_LIVE | No object names |
| RLS | Table/policy summary | SQL | UTC timestamp | OBSERVED_LIVE | No learner rows |
| Default ACL | Role/object summary | SQL | UTC timestamp | OBSERVED_LIVE | |
| Backups | Eligibility/last backup | Dashboard | UTC timestamp | OBSERVED_LIVE | No dump content |
| Binary backup | Copy and hash reconciliation | Backup inventory | UTC timestamp | UNKNOWN until verified | |
| R2 | Bucket usage only if authorized | Cloudflare dashboard | UTC timestamp | UNKNOWN until connected | |

## 4. Stop conditions

Stop the inspection and report the blocker if:
- project identity cannot be verified;
- the connector has write permissions but no safe read-only mode and the user has not approved SELECT-only execution;
- a query would require reading learner or source content;
- the SQL role cannot read a metadata view;
- a result exposes secrets or private object paths;
- the actual project differs from the intended MindLoom project;
- a provider query requires enabling an extension, changing a setting or creating a bucket.

Do not broaden permissions to complete the audit.

## 5. Public documentation baseline (2026-12-26)

Current official references:
- Billing quotas: https://supabase.com/docs/guides/platform/billing-on-supabase
- Database size and Free disk/WAL behavior: https://supabase.com/docs/guides/platform/database-size
- Free project pausing: https://supabase.com/docs/guides/platform/free-project-pausing
- Database backups and Storage-object exclusion: https://supabase.com/docs/guides/platform/backups
- Storage schema read-only guidance: https://supabase.com/docs/guides/storage/schema/design
- Storage access control: https://supabase.com/docs/guides/storage/security/access-control

Public documentation is not a substitute for live account measurements. Plan limits and dashboard usage may change; record the actual observation timestamp.

## 6. Current execution status and next step

| Activity | State |
|---|---|
| Public quota research | COMPLETE for Batch 151 |
| Repository Supabase migration/source audit | COMPLETE for inspected files |
| Safe read-only query pack | SPECIFIED |
| Correct MindLoom Supabase project confirmed | UNKNOWN |
| Supabase connector available in this session | NOT CONNECTED |
| Live SQL executed | NONE |
| Storage bucket metadata inspected | NONE |
| Live plan/quota/backup inspected | NONE |
| Any account/database mutation | NONE |

The Supabase connector is not currently available in this session. The owner must connect the correct Supabase project and explicitly authorize read-only inspection before Gate 0–8 can be executed.

**Final status:** IN_RESEARCH / DRAFT. This document is a safe read-only inspection protocol, not a report of live project state. No SQL or account operation has been executed.
