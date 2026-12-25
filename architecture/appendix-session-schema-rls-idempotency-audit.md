# Supplemental Appendix — Learning Session Schema, RLS & Idempotency Migration Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Session Schema and RLS Compatibility  
**Document ID:** MINDLOOM-SESSION-RLS-APPENDIX  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — repository migration audit; live database introspection not available  
**Parent documents:** 00–46, especially canonical contract baseline 40 and owner approval brief 42  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** exact session/event grants and policies present in repository migrations, schema gaps, idempotency column/index requirements and PostgREST response projection compatibility.  
**Change type:** Documentation only. No migration, database, API, policy, test or deployment changed.

---

## 0. Executive findings

1. The repository migrations do not contain the original CREATE TABLE definitions for learning_sessions or activity_events. The complete live column list and all baseline constraints cannot be reconstructed from the committed migrations alone.
2. The RLS hardening migration grants authenticated SELECT on learning_sessions and INSERT on selected learning_sessions columns; it also grants UPDATE on status/completed_at.
3. That migration creates learning_sessions INSERT and UPDATE policies scoped to auth.uid() = student_id. It does not create a SELECT policy in the inspected migration. A pre-existing live policy may exist, but it is not established by the repository migration history.
4. The lesson_content migration adds a JSONB object check and a pg_column_size ceiling of 262,144 bytes, then grants authenticated INSERT on lesson_content.
5. The activity_events migration grants authenticated INSERT on user_id/event_type/subject/resource_key/metadata and creates an INSERT policy scoped to auth.uid() = user_id. It does not grant authenticated SELECT in the inspected hardening migration.
6. The session insert uses return=representation with no select projection, so if permitted it can return the full row, including lesson_content.
7. No request_id/idempotency column or unique index is present in the inspected migrations.
8. An idempotency migration must update column-level INSERT grants; adding a column alone is insufficient.
9. The smallest likely design is a nullable UUID request_id plus a unique partial index on (student_id, request_id), with a request fingerprint to detect reuse of the same key for a different payload. This remains conditional on live schema/RLS inspection.
10. Do not create a migration until the live Supabase schema, policies, grants and PostgREST version are captured.

---

## 1. Repository migration inventory

Inspected:
- 20261216041131_mindloom_rls_access_hardening.sql;
- 20261216041230_mindloom_admin_foreign_key_indexes.sql;
- 20261216043000_mindloom_general_subject_sessions.sql;
- 20261216043500_mindloom_persist_lesson_content.sql;
- 20261216050000_mindloom_assessment_mastery_pipeline.sql.

The migration inventory does not include the original CREATE TABLE statements for learning_sessions or activity_events. Therefore this document distinguishes repository-confirmed grants/policies from live-schema facts that remain unknown.

---

## 2. learning_sessions access confirmed by migration

The RLS hardening migration performs:
- REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
- GRANT SELECT ON learning_sessions TO authenticated;
- GRANT INSERT on student_id, subject, topic_key, topic_title, level, status;
- GRANT UPDATE on status, completed_at;
- creates INSERT policy with auth.uid() = student_id;
- creates UPDATE policy with auth.uid() = student_id in USING and WITH CHECK.

The lesson_content migration then:
- adds lesson_content jsonb NOT NULL DEFAULT {};
- checks jsonb_typeof(lesson_content) = object;
- checks pg_column_size(lesson_content) <= 262144;
- grants authenticated INSERT on lesson_content.

### 2.1 Unknown from repository migrations

- complete column list and defaults;
- exact primary/foreign keys;
- all unique constraints and indexes;
- whether RLS is enabled in the base schema;
- SELECT policy definition;
- whether SELECT is restricted to owner rows;
- exact PostgREST schema cache state;
- existing triggers/defaults;
- current live migration application state.

The API's own-session read endpoints suggest that a working SELECT path exists in the deployed project, but the corresponding policy is not present in the inspected repository migration set. Do not assume its exact predicate.

---

## 3. activity_events access confirmed by migration

The hardening migration:
- grants authenticated INSERT on user_id, event_type, subject, resource_key and metadata;
- creates INSERT policy with auth.uid() = user_id;
- does not grant authenticated SELECT in that migration;
- does not create an event idempotency key or unique event constraint in the inspected migration set.

The current lesson_started event is telemetry after the session insert. It should remain best-effort unless a product requirement explicitly makes it transactional.

No authenticated SELECT is needed for the current return=minimal activity event insert.

---

## 4. Idempotency migration requirements

### 4.1 Candidate columns

Add only after live schema review and owner approval:
- request_id: server-generated correlation ID, not the idempotency key;
- idempotency_key: optional bounded client token, exact type/TTL pending approval;
- request_fingerprint: stable digest of canonical request/schema versions.

Nullable fields preserve compatibility with existing rows and legacy clients.

### 4.2 Candidate unique index

If permanent deduplication is approved, create a unique partial index over the approved scope columns plus idempotency_key, with predicate idempotency_key IS NOT NULL. If a finite TTL is required, do not assume a simple unique index provides expiry; design a cleanup/claim table or another explicit expiration mechanism. PostgreSQL unique indexes allow multiple NULL values, preserving legacy rows.

### 4.3 Fingerprint behavior

Server computes a stable request fingerprint from canonical request fields and relevant schema/prompt versions. It must not store raw secrets or access tokens.

On retry:
- same approved idempotency scope + idempotency_key + same fingerprint → return the existing session;
- same approved idempotency scope + idempotency_key + different fingerprint → conflict, do not overwrite;
- different idempotency scope + same idempotency_key → independent key space.

Do not include transient provider/model diagnostics in the fingerprint.

### 4.4 Column-level grants

Because the hardening migration uses column-level INSERT grants, the migration must explicitly grant INSERT on idempotency_key and request_fingerprint to authenticated if these columns are written with the user token. request_id generation/storage must follow the approved server-side trust boundary.

If a fingerprint is computed server-side but inserted using the user token, its column grant is still required.

Do not grant authenticated UPDATE on lesson_content or request_fingerprint merely to make an upsert convenient. Prefer INSERT ... ON CONFLICT DO NOTHING followed by an owner-scoped SELECT, or a carefully reviewed RPC.

---

## 5. Narrow session response

Current API:
- POST /rest/v1/learning_sessions;
- Prefer: return=representation;
- no select query parameter.

Candidate:
- POST /rest/v1/learning_sessions?select=id,started_at,status;
- Prefer: return=representation.

This should return only the fields required by the frontend and avoid echoing lesson_content.

Before adopting:
- verify PostgREST supports the selected projection for insert representation in the deployed version;
- verify authenticated SELECT privilege/RLS permits the returned fields;
- test the actual response shape in a staging project;
- do not use service_role to bypass owner RLS merely to return a session ID.

If a narrow representation cannot be used safely, use a reviewed RPC that returns a minimal record while respecting the user's identity.

---

## 6. RPC vs PostgREST upsert

### Option A — PostgREST insert with conflict-ignore

Advantages:
- smaller migration;
- uses existing table/RLS;
- no new database function.

Risks:
- duplicate conflict may return no representation;
- a second owner-scoped SELECT may be needed;
- conflict/fingerprint mismatch needs explicit handling.

### Option B — SECURITY INVOKER RPC

A database function can:
1. insert session with ON CONFLICT DO NOTHING;
2. select the matching owner row;
3. compare request fingerprint;
4. return minimal session metadata;
5. commit atomically.

Advantages:
- deterministic idempotent behavior in one transaction;
- can return a narrow shape;
- can make duplicate handling explicit.

Risks:
- function EXECUTE grants and RLS behavior need careful review;
- schema/function privileges add complexity;
- function must use a safe search_path and SECURITY INVOKER;
- do not use SECURITY DEFINER unless separately justified and audited.

Recommendation: prefer PostgREST insert-ignore plus owner-scoped select if it can be made correct and simple. Use SECURITY INVOKER RPC only if the response/idempotency semantics cannot be implemented safely with the existing API.

---

## 7. activity_events idempotency

Do not add an event unique key for the first slice unless telemetry duplication has a concrete consequence.

Initial policy:
- session persistence is idempotent;
- activity event is best-effort;
- event failure is logged and does not fail lesson delivery;
- a duplicate lesson_started event is tolerated.

If future analytics requires exactly-once events, introduce an event_id/outbox design with a separate review. Do not make this a prerequisite for a correct lesson.

---

## 8. Required live Supabase pre-migration evidence

Before any SQL change, capture from the connected project:
- columns and types for learning_sessions;
- primary/foreign keys;
- all unique constraints and indexes;
- RLS enabled state;
- all policies on learning_sessions;
- grants for authenticated/service_role;
- columns/types/constraints for activity_events;
- all activity_events policies and grants;
- PostgREST version/schema cache status;
- whether all repository migrations have been applied.

If live introspection cannot be performed, request the schema/policy export. Do not guess.

---

## 9. Required migration tests

- existing legacy session inserts still work without request_id;
- authenticated user cannot insert another user's student_id;
- authenticated user cannot read another user's session;
- same request_id/same fingerprint returns same session;
- same request_id/different fingerprint returns conflict;
- different request_id creates new session;
- request_id NULL rows do not conflict;
- only required insert columns are granted;
- no unintended UPDATE/DELETE privileges are added;
- return projection excludes lesson_content;
- activity event failure does not roll back session or fail lesson delivery;
- guest route does not write a learning_sessions row;
- JSONB lesson_content cap remains enforced;
- RLS and grant behavior is verified using an actual authenticated user token, not service_role.

---

## 10. Conclusions and next batch

The repository proves column-level grants and INSERT/UPDATE policies, but not the complete base schema or SELECT policy. A safe idempotency migration cannot be finalized from the repository alone.

**Next batch:** prepare a live-schema evidence checklist/query pack for an authorized Supabase owner to run, and audit the API's response projection requirements. Then finalize a minimal migration proposal with rollback. No database or code change until the live evidence is available and the owner approves.

**Current conclusion:** a nullable request_id plus a unique partial index is the likely minimal idempotency mechanism, but it depends on live schema/RLS facts. The current PostgREST return=representation should be narrowed so the full lesson_content is not echoed to the client.


## 11. Canonical baseline alignment

Document 40 is the canonical contract baseline:
- request_id is server-generated correlation/evidence identity;
- idempotency_key is a separate optional client token;
- scope, TTL and duplicate-response semantics require owner approval;
- QuantityEvidence uses start_codepoint/end_codepoint;
- display_state and persistence_state use the canonical enums in document 40.

This document is a supplemental repository migration/RLS audit only. It does not define the canonical API contract and does not authorize a migration. The original file number 38 is retained by the canonical schema document. This file is a supplemental appendix and does not create a new numbered batch.


## 12. Read-only live Supabase schema evidence query pack

Run these metadata queries in the authorized Supabase SQL Editor before proposing any migration. They inspect schema/policies/grants; they do not read learner lesson content.

### 12.1 Confirm target tables and columns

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
  AND table_name IN ('learning_sessions', 'activity_events')
ORDER BY table_name, ordinal_position;
```

### 12.2 Constraints and foreign keys

```sql
SELECT
  c.relname AS table_name,
  con.conname AS constraint_name,
  con.contype AS constraint_type,
  pg_get_constraintdef(con.oid) AS definition
FROM pg_constraint con
JOIN pg_class c ON c.oid = con.conrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname IN ('learning_sessions', 'activity_events')
ORDER BY c.relname, con.conname;
```

### 12.3 Indexes and uniqueness

```sql
SELECT
  schemaname,
  tablename,
  indexname,
  indexdef
FROM pg_indexes
WHERE schemaname = 'public'
  AND tablename IN ('learning_sessions', 'activity_events')
ORDER BY tablename, indexname;
```

### 12.4 RLS enabled/forced state

```sql
SELECT
  n.nspname AS schema_name,
  c.relname AS table_name,
  c.relrowsecurity AS rls_enabled,
  c.relforcerowsecurity AS rls_forced
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname IN ('learning_sessions', 'activity_events');
```

### 12.5 Policies

```sql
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
  AND tablename IN ('learning_sessions', 'activity_events')
ORDER BY tablename, policyname;
```

### 12.6 Table and column grants

```sql
SELECT
  grantee,
  table_name,
  privilege_type,
  is_grantable
FROM information_schema.role_table_grants
WHERE table_schema = 'public'
  AND table_name IN ('learning_sessions', 'activity_events')
ORDER BY table_name, grantee, privilege_type;
```

```sql
SELECT
  grantee,
  table_name,
  column_name,
  privilege_type,
  is_grantable
FROM information_schema.column_privileges
WHERE table_schema = 'public'
  AND table_name IN ('learning_sessions', 'activity_events')
ORDER BY table_name, grantee, column_name, privilege_type;
```

### 12.7 Effective privilege checks

```sql
SELECT
  has_table_privilege('authenticated', 'public.learning_sessions', 'SELECT') AS sessions_select,
  has_table_privilege('authenticated', 'public.learning_sessions', 'INSERT') AS sessions_insert_table_level,
  has_table_privilege('authenticated', 'public.activity_events', 'INSERT') AS events_insert_table_level,
  has_column_privilege('authenticated', 'public.learning_sessions', 'lesson_content', 'INSERT') AS lesson_content_insert,
  has_column_privilege('authenticated', 'public.activity_events', 'metadata', 'INSERT') AS event_metadata_insert;
```

### 12.8 Candidate identity columns and lesson size constraint

```sql
SELECT
  column_name,
  data_type,
  is_nullable,
  column_default
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name = 'learning_sessions'
  AND column_name IN (
    'request_id',
    'idempotency_key',
    'request_fingerprint',
    'student_id',
    'lesson_content'
  )
ORDER BY column_name;
```

```sql
SELECT
  con.conname,
  pg_get_constraintdef(con.oid) AS definition
FROM pg_constraint con
JOIN pg_class c ON c.oid = con.conrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname = 'learning_sessions'
  AND con.contype = 'c';
```

### 12.9 Triggers

```sql
SELECT
  c.relname AS table_name,
  t.tgname AS trigger_name,
  pg_get_triggerdef(t.oid) AS definition
FROM pg_trigger t
JOIN pg_class c ON c.oid = t.tgrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname IN ('learning_sessions', 'activity_events')
  AND NOT t.tgisinternal
ORDER BY c.relname, t.tgname;
```

### 12.10 Migration history availability

```sql
SELECT to_regclass('supabase_migrations.schema_migrations') AS migration_history_table;
```

If the table exists and the operator is authorized to inspect it:

```sql
SELECT version, name
FROM supabase_migrations.schema_migrations
ORDER BY version;
```

### 12.11 Authenticated RLS read test

Prefer testing with a real staging user JWT through the PostgREST API. If the SQL environment permits role/claim simulation, use a read-only transaction with a synthetic staging user:

```sql
BEGIN;
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claim.sub', '<STAGING_USER_UUID>', true);
SELECT auth.uid() AS simulated_user_id;
SELECT id, student_id, status
FROM public.learning_sessions
WHERE student_id = auth.uid()
LIMIT 5;
ROLLBACK;
```

Do not use a production user's UUID or write test rows in production. SQL role simulation is not a substitute for an actual HTTP request with a staging user's JWT.

### 12.12 PostgREST projection test

In staging only, use a test session and the user's JWT to verify that an insert representation can return a narrow projection such as id, started_at and status. Never log or paste the JWT. Verify that lesson_content is absent from the response body.

---

## 13. Evidence return checklist

The owner should return:
- query outputs for 12.1–12.10;
- confirmation whether RLS simulation was possible;
- PostgREST narrow projection test result;
- deployed migration list;
- no learner lesson content or access tokens.

After this evidence is available, update the migration proposal. If the live SELECT policy differs from the repository assumptions, reconcile it before any idempotency change.
