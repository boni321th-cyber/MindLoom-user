# 105 — Supabase Queue Eligibility, Voice Schema & Read-Only Evidence Pack

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 102  
**Document ID:** MINDLOOM-SUPABASE-QUEUE-EVIDENCE-105  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — public platform research and read-only query pack; connected project not inspected  
**Parent documents:** 37, 38, 102, 104  
**Repository:** boni321th-cyber/MindLoom-user  
**Scope:** verify whether the actual Supabase project can support pgmq, capture voice job schema/RLS/grants/storage metadata, and determine safe migration prerequisites.  
**Change type:** Documentation only. No SQL executed against Supabase, no extension enabled, no queue created, no storage bucket changed, no application code changed.

---

## 0. Executive conclusion

Supabase Queues is a Postgres-native queue built on pgmq. The documented model is pull-based:
- producer writes a durable message;
- a consumer calls read/read_with_poll;
- the message is hidden for a visibility timeout;
- the consumer deletes or archives after successful processing;
- if the visibility timeout expires first, the message becomes visible again.

PGMQ provides set_vt to extend a message's visibility window and metrics functions for queue depth/age. This is a useful basis for a recoverable voice-job queue.

However:
- Supabase currently labels Queues as Public Alpha;
- queue storage does not execute the TTS job;
- Render Background Worker is not available on the free compute tier;
- Supabase Free resources are limited and projects can pause after inactivity;
- the actual connected Supabase project has not been introspected;
- the repository does not contain the original voice_generation_jobs CREATE TABLE migration.

Therefore **no queue migration can safely be finalized yet**. First collect the read-only metadata below from the actual Supabase project.

---

## 1. Current public platform evidence

### 1.1 Supabase Queues / PGMQ

Official docs:
- https://supabase.com/docs/guides/queues
- https://supabase.com/docs/guides/queues/pgmq
- https://supabase.com/docs/guides/queues/quickstart
- https://supabase.com/features/queues
- https://supabase.com/kb/faqs/database/postgres-as-message-queue

Current documented behavior:
- pull-based durable message queue;
- logged Basic Queue persists with Postgres;
- Unlogged Queue is transient and can lose messages after crash;
- read() hides a message for a visibility timeout;
- unacknowledged messages reappear after visibility timeout;
- set_vt() extends/resets visibility;
- delete() removes a successful message;
- archive() retains terminal messages for later inspection;
- metrics()/metrics_all() report queue length and oldest/newest message age.

The feature page currently labels Supabase Queues Public Alpha. This is an availability/stability caveat; verify exact project access and do not assume alpha guarantees match a mature production queue SLA.

### 1.2 PostgreSQL compatibility

Supabase Quickstart says pgmq is available on PostgreSQL 15.6.1.143 or later. The PGMQ project states support for PostgreSQL 15–18.

Do not infer the connected project's exact server version from migration files. Query it directly.

### 1.3 Render worker pricing constraint

Current Render docs:
- https://render.com/docs/service-types
- https://render.com/docs/compute-plans
- https://render.com/pricing

Render's service-type docs describe Background Workers as continuously running queue consumers. The current free compute allowance applies to free web services/other listed resources, not Background Worker services. The smallest listed worker compute plan is paid.

Implication: if the strict $0 constraint remains, a separate Render Background Worker cannot be assumed available. A durable Supabase queue still needs a consumer runtime. A consumer inside the existing web service is only a transitional shared-resource design, not true API/worker isolation.

### 1.4 Supabase Free plan constraints

Current pricing docs:
- https://supabase.com/pricing
- https://supabase.com/kb/faqs/platform/database-only-cost

The Free plan currently lists:
- 500 MB database;
- shared compute / 500 MB RAM;
- 5 GB egress;
- 1 GB file storage;
- projects pause after one week of inactivity;
- no automatic backups on Free.

The queue shares the same database capacity and compute with application data. The docs do not guarantee pgmq alpha availability for every existing Free project; verify in the actual dashboard/project.

---

## 2. Read-only metadata query pack

Run in the actual connected Supabase SQL Editor as an authorized project owner. These queries inspect metadata and queue metrics only. They do not create or modify extensions, queues, policies, rows or storage objects.

### 2.1 Server and extension versions

```sql
SELECT
  current_setting('server_version') AS postgres_version,
  current_setting('server_version_num') AS postgres_version_num,
  version() AS full_server_build;

SELECT
  e.extname,
  e.extversion,
  n.nspname AS extension_schema
FROM pg_extension e
JOIN pg_namespace n ON n.oid = e.extnamespace
WHERE e.extname IN ('pgmq', 'pg_cron', 'pg_net')
ORDER BY e.extname;
```

### 2.2 Queue schemas and queue tables

```sql
SELECT nspname
FROM pg_namespace
WHERE nspname IN ('pgmq', 'pgmq_public')
ORDER BY nspname;

SELECT
  table_schema,
  table_name,
  table_type
FROM information_schema.tables
WHERE table_schema = 'pgmq'
  AND (table_name LIKE 'q_%' OR table_name LIKE 'a_%')
ORDER BY table_name;
```

### 2.3 Queue metrics (only if pgmq exists)

```sql
SELECT *
FROM pgmq.metrics_all();
```

This returns queue names, queue length, oldest/newest message age and aggregate counters; it does not return message payloads.

Do not query raw queue messages for this readiness review.

### 2.4 Queue table RLS and grants

```sql
SELECT
  n.nspname AS schema_name,
  c.relname AS table_name,
  c.relrowsecurity AS rls_enabled,
  c.relforcerowsecurity AS rls_forced
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'pgmq'
  AND c.relkind IN ('r', 'p')
  AND (c.relname LIKE 'q_%' OR c.relname LIKE 'a_%')
ORDER BY c.relname;

SELECT
  grantee,
  table_schema,
  table_name,
  privilege_type
FROM information_schema.role_table_grants
WHERE table_schema = 'pgmq'
ORDER BY table_name, grantee, privilege_type;
```

Queue tables should not be directly exposed to browser roles. The server worker should be the only consumer. If pgmq_public is exposed through the Data API, inspect its functions and table RLS carefully.

### 2.5 Queue function inventory

```sql
SELECT
  routine_schema,
  routine_name,
  specific_name,
  data_type
FROM information_schema.routines
WHERE routine_schema IN ('pgmq', 'pgmq_public')
ORDER BY routine_schema, routine_name, specific_name;
```

This confirms which functions are installed/exposed without invoking them.

### 2.6 Voice job table columns

```sql
SELECT
  table_schema,
  table_name,
  column_name,
  ordinal_position,
  data_type,
  udt_name,
  is_nullable,
  column_default
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name = 'voice_generation_jobs'
ORDER BY ordinal_position;
```

### 2.7 Voice job constraints and indexes

```sql
SELECT
  con.conname,
  con.contype,
  pg_get_constraintdef(con.oid) AS definition
FROM pg_constraint con
JOIN pg_class c ON c.oid = con.conrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname = 'voice_generation_jobs'
ORDER BY con.conname;

SELECT
  indexname,
  indexdef
FROM pg_indexes
WHERE schemaname = 'public'
  AND tablename = 'voice_generation_jobs'
ORDER BY indexname;
```

### 2.8 Voice job RLS and policies

```sql
SELECT
  c.relname AS table_name,
  c.relrowsecurity AS rls_enabled,
  c.relforcerowsecurity AS rls_forced
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname = 'voice_generation_jobs';

SELECT
  schemaname,
  tablename,
  policyname,
  permissive,
  roles,
  cmd,
  qual,
  with_check
FROM pg_policies
WHERE schemaname = 'public'
  AND tablename = 'voice_generation_jobs'
ORDER BY policyname;
```

### 2.9 Voice job table/column grants

```sql
SELECT
  grantee,
  privilege_type,
  is_grantable
FROM information_schema.role_table_grants
WHERE table_schema = 'public'
  AND table_name = 'voice_generation_jobs'
ORDER BY grantee, privilege_type;

SELECT
  grantee,
  column_name,
  privilege_type,
  is_grantable
FROM information_schema.column_privileges
WHERE table_schema = 'public'
  AND table_name = 'voice_generation_jobs'
ORDER BY grantee, column_name, privilege_type;
```

### 2.10 Storage bucket metadata

```sql
SELECT
  id,
  name,
  public,
  file_size_limit,
  allowed_mime_types,
  created_at,
  updated_at
FROM storage.buckets
ORDER BY name;
```

This reads bucket metadata only. Do not list object paths or user audio objects for this architecture check.

### 2.11 Database size and relation sizes

```sql
SELECT pg_database_size(current_database()) AS database_size_bytes;

SELECT
  schemaname,
  relname,
  pg_total_relation_size(format('%I.%I', schemaname, relname)::regclass) AS total_relation_bytes
FROM pg_stat_user_tables
WHERE schemaname IN ('public', 'pgmq')
ORDER BY total_relation_bytes DESC
LIMIT 20;
```

The second query reports relation sizes, not row content. Confirm that the SQL Editor role can access the relevant statistics views.

---

## 3. Evidence required from the project owner

Return only sanitized metadata:
- PostgreSQL version/build;
- pgmq extension version or absent;
- pgmq/pgmq_public schema presence;
- queue table names and RLS flags;
- queue metrics (names/counts/ages only);
- installed queue function names;
- voice_generation_jobs columns/constraints/indexes/policies/grants;
- storage bucket metadata and configured file size limits;
- database size.

Do not paste:
- service-role keys;
- anon/auth tokens;
- connection strings;
- learner lesson content;
- audio base64;
- raw queue message payloads;
- private object paths.

If any query fails due permission, report the error and role used; do not bypass RLS or use service-role access from a browser.

---

## 4. Decision tree after metadata

### If pgmq is absent
- Do not create extension automatically.
- Confirm project PostgreSQL version and dashboard feature availability.
- Ask owner approval before enabling the extension.
- Review extension ownership, schema grants and migration rollback.

### If pgmq exists and is supported
- Confirm it is a logged Basic Queue, not Unlogged.
- Verify queue table RLS and no browser access.
- Prototype a tiny non-sensitive test message only after explicit approval.
- Validate read/visibility/set_vt/delete/archive semantics on a staging queue.
- Measure storage growth and queue polling cost.

### If pgmq exists but queue schema is exposed
- Stop before enqueue implementation.
- Revoke unsafe browser access or add strict policies through an approved migration.
- Verify queue functions are not executable by anon/authenticated.
- Ensure only the server-side consumer can read/ack messages.

### If voice_generation_jobs schema differs from repository assumptions
- Reconcile live schema and migration history first.
- Do not apply a guessed migration.
- Preserve owner filter and nullable legacy rows.
- Confirm actual PostgREST response fields.

### If Supabase Free storage/compute is near limits
- Do not queue audio bytes.
- Keep queue messages tiny (job ID + schema/version).
- Store audio externally or use bounded streaming.
- Apply queue archival/retention and job TTL.

---

## 5. Queue semantics to test in staging

After approval and only in a non-production queue:
1. Send one synthetic message.
2. Read with visibility timeout.
3. Verify a second consumer cannot read it during the visibility window.
4. Do not acknowledge; verify it reappears after expiry.
5. Extend visibility with set_vt and verify redelivery is delayed.
6. Delete a successful message.
7. Archive a terminal failure.
8. Inspect metrics_all queue length/age.
9. Restart the consumer after claim and verify redelivery.
10. Simulate provider success followed by worker crash before acknowledgement; confirm duplicate provider side effects are prevented or reconciled.

This is a staging test plan, not evidence that the connected project currently supports the behavior.

---

## 6. Key architecture caveats

- PGMQ guarantees message-delivery behavior within its visibility model, not exactly-once TTS billing.
- A queue does not execute messages; a consumer process is still required.
- Render's free web service can be used only as a shared-resource transitional consumer; it is not an isolated worker.
- Supabase Free project pausing and lack of automatic backups affect the durability/availability promise.
- Supabase Queues is currently Public Alpha; keep a provider abstraction around queue operations so the system can migrate if availability/semantics change.
- The actual Render workspace connected to ChatGPT is not the MindLoom deployment workspace; no Render target service metrics or deploy state were inspected.
- No Supabase connector is available in the current tool context; live database metadata was not queried by this assistant.

---

## 7. Readiness state

| Evidence | State |
|---|---|
| Supabase Queues public documentation | REVIEWED |
| pgmq API/visibility semantics | REVIEWED |
| Supabase Free plan constraints | REVIEWED |
| Render Background Worker free availability | REVIEWED |
| Actual connected Supabase PostgreSQL version | UNKNOWN |
| Actual pgmq extension availability/version | UNKNOWN |
| Actual voice_generation_jobs schema/RLS/grants | UNKNOWN |
| Actual Storage bucket limits | UNKNOWN |
| Staging queue behavior | NOT TESTED |
| Queue migration | NOT APPROVED |
| Worker consumer | NOT IMPLEMENTED |
| Voice job durability | NOT PROVEN |

**Final status:** IN_RESEARCH / DRAFT. The next safe step is read-only metadata collection from the actual Supabase project, followed by a staging-only queue semantics test after owner approval. No extension or queue should be enabled based on public documentation alone.
