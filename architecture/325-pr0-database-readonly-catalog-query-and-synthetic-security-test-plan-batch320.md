# PR0 Database Evidence Acquisition Plan, Read-Only Catalog Queries and Synthetic Security Test Design — Batch 320

**Document ID:** MINDLOOM-ARCH-325  
**Research batch:** 320  
**Status:** IN_RESEARCH / DRAFT — read-only evidence protocol and test design; no SQL executed  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 323 and 324

---

## 1. Executive result

This batch specifies how to close the database evidence gaps without modifying the live Supabase project.

The protocol uses:
1. a separately authorized, least-privilege read-only database connection;
2. read-only PostgreSQL catalog queries for tables, columns, constraints, indexes, RLS, policies, grants, functions, triggers and extensions;
3. a schema-only snapshot and remote migration-history comparison;
4. synthetic two-user tests in a disposable local Supabase/PostgreSQL environment;
5. evidence receipts that contain metadata and hashes, never learner rows, passwords, access tokens or service secrets.

No remote database connection was available or attempted. No SQL, migration, Supabase CLI, database setting, role, policy or data operation was executed.

## 2. Safe evidence acquisition boundary

### 2.1 Credential profile

The audit must not use:
- `SUPABASE_SERVICE_ROLE_KEY`;
- `SUPABASE_SECRET_KEY`;
- database owner/postgres credentials;
- a user JWT;
- any credential copied from `.env`, Render, Vercel or browser storage.

Use an existing read-only database role supplied through an explicitly approved secure channel. Do not create a new role as part of this research; role creation itself is a database mutation and requires separate authorization.

The read-only role should be able to:
- connect to the intended database;
- read required catalog views;
- inspect approved schema metadata and function definitions;
- read migration history metadata if granted.

It should not have:
- INSERT/UPDATE/DELETE/TRUNCATE;
- CREATE/ALTER/DROP;
- role membership changes;
- function execution privileges beyond unavoidable metadata helpers;
- access to learner row data.

If the platform does not permit a suitable read-only role, stop and request a controlled schema-only export from an authorized database administrator.

### 2.2 Session safeguards

Every catalog query session must:
- verify the target project/database identity before querying;
- begin a read-only transaction;
- set a bounded statement timeout;
- set a short lock timeout;
- avoid calling application RPC functions;
- query metadata only;
- end with ROLLBACK or transaction close;
- capture the effective database role and server version.

Example session envelope (not executed):

```sql
BEGIN READ ONLY;
SET LOCAL statement_timeout = '10s';
SET LOCAL lock_timeout = '2s';
-- approved SELECT-only catalog queries
ROLLBACK;
```

Do not query `auth.users`, learner tables, assessment answer rows, voice results or rate-limit bucket contents.

## 3. Read-only catalog query catalogue

The following query templates are intended for PostgreSQL 17-compatible Supabase databases. They are evidence templates only; validate column availability against the actual server version before execution.

### Q01 — Database and server identity

```sql
SELECT current_database() AS database_name,
       current_user AS effective_role,
       session_user AS session_role,
       current_setting('server_version') AS server_version,
       current_setting('transaction_read_only') AS transaction_read_only;
```

Acceptance:
- expected database/project identity is confirmed through an approved non-secret identifier;
- transaction_read_only is true;
- effective role is the approved read-only role.

Do not include hostnames, connection strings or credentials in the public report.

### Q02 — Relevant schemas and relation inventory

```sql
SELECT n.nspname AS schema_name,
       c.relname AS relation_name,
       c.relkind AS relation_kind,
       pg_get_userbyid(c.relowner) AS owner_name,
       c.relrowsecurity AS rls_enabled,
       c.relforcerowsecurity AS rls_forced,
       c.reloptions AS relation_options
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname IN ('public', 'private')
  AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
ORDER BY n.nspname, c.relname;
```

Do not assume `private` is an exposed schema. Include other application schemas discovered from the full tree or database configuration.

### Q03 — Columns, types, nullability and defaults

```sql
SELECT n.nspname AS schema_name,
       c.relname AS relation_name,
       a.attnum AS ordinal_position,
       a.attname AS column_name,
       format_type(a.atttypid, a.atttypmod) AS data_type,
       a.attnotnull AS not_null,
       a.attidentity AS identity_kind,
       a.attgenerated AS generated_kind,
       pg_get_expr(d.adbin, d.adrelid) AS default_expression
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
JOIN pg_attribute AS a ON a.attrelid = c.oid
LEFT JOIN pg_attrdef AS d
  ON d.adrelid = a.attrelid AND d.adnum = a.attnum
WHERE n.nspname IN ('public', 'private')
  AND c.relkind IN ('r', 'p', 'v', 'm')
  AND a.attnum > 0
  AND NOT a.attisdropped
ORDER BY n.nspname, c.relname, a.attnum;
```

### Q04 — Constraints and foreign-key relationships

```sql
SELECT n.nspname AS schema_name,
       c.relname AS relation_name,
       con.conname AS constraint_name,
       con.contype AS constraint_type,
       pg_get_constraintdef(con.oid, true) AS definition,
       con.convalidated AS validated
FROM pg_constraint AS con
JOIN pg_class AS c ON c.oid = con.conrelid
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname IN ('public', 'private')
ORDER BY n.nspname, c.relname, con.conname;
```

This must establish actual owner FKs, unique keys, status checks, question/session linkage and any ON DELETE behavior.

### Q05 — Index inventory

```sql
SELECT n.nspname AS schema_name,
       t.relname AS table_name,
       i.relname AS index_name,
       x.indisprimary AS is_primary,
       x.indisunique AS is_unique,
       x.indisvalid AS is_valid,
       pg_get_indexdef(x.indexrelid) AS index_definition
FROM pg_index AS x
JOIN pg_class AS t ON t.oid = x.indrelid
JOIN pg_class AS i ON i.oid = x.indexrelid
JOIN pg_namespace AS n ON n.oid = t.relnamespace
WHERE n.nspname IN ('public', 'private')
ORDER BY n.nspname, t.relname, i.relname;
```

### Q06 — RLS policies

```sql
SELECT schemaname,
       tablename,
       policyname,
       permissive,
       roles,
       cmd,
       qual,
       with_check
FROM pg_policies
WHERE schemaname IN ('public', 'private')
ORDER BY schemaname, tablename, policyname;
```

Compare this with Q02. Every table intended to hold private learner data must have an explicit RLS decision. A table with RLS enabled but no appropriate policy may be inaccessible; a table with RLS disabled may be exposed through grants.

### Q07 — Effective role and schema privileges

```sql
SELECT r.rolname AS role_name,
       n.nspname AS schema_name,
       has_schema_privilege(r.rolname, n.oid, 'USAGE') AS has_usage,
       has_schema_privilege(r.rolname, n.oid, 'CREATE') AS has_create
FROM pg_roles AS r
CROSS JOIN pg_namespace AS n
WHERE r.rolname IN ('anon', 'authenticated', 'service_role')
  AND n.nspname IN ('public', 'private')
ORDER BY r.rolname, n.nspname;
```

### Q08 — Effective table privileges

```sql
SELECT r.rolname AS role_name,
       n.nspname AS schema_name,
       c.relname AS relation_name,
       has_table_privilege(r.rolname, c.oid, 'SELECT') AS can_select,
       has_table_privilege(r.rolname, c.oid, 'INSERT') AS can_insert,
       has_table_privilege(r.rolname, c.oid, 'UPDATE') AS can_update,
       has_table_privilege(r.rolname, c.oid, 'DELETE') AS can_delete,
       has_table_privilege(r.rolname, c.oid, 'TRUNCATE') AS can_truncate
FROM pg_roles AS r
CROSS JOIN pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE r.rolname IN ('anon', 'authenticated', 'service_role')
  AND n.nspname IN ('public', 'private')
  AND c.relkind IN ('r', 'p', 'v', 'm')
ORDER BY r.rolname, n.nspname, c.relname;
```

Also inspect column-level grants and default privileges. The PostgreSQL `role_table_grants` view omits privileges inherited from PUBLIC, so it must not be used as the sole effective-privilege source.

### Q09 — Function definitions, owners and security attributes

```sql
SELECT n.nspname AS schema_name,
       p.proname AS function_name,
       pg_get_function_identity_arguments(p.oid) AS identity_arguments,
       pg_get_function_result(p.oid) AS result_type,
       l.lanname AS language_name,
       pg_get_userbyid(p.proowner) AS owner_name,
       p.prosecdef AS security_definer,
       p.provolatile AS volatility,
       p.proconfig AS function_settings,
       p.proacl AS raw_acl,
       pg_get_functiondef(p.oid) AS definition
FROM pg_proc AS p
JOIN pg_namespace AS n ON n.oid = p.pronamespace
JOIN pg_language AS l ON l.oid = p.prolang
WHERE n.nspname IN ('public', 'private')
ORDER BY n.nspname, p.proname, identity_arguments;
```

Before publishing definitions, redact any hard-coded credential-like material. A function body containing a secret is a separate security incident and must not be copied into the report.

### Q10 — Effective RPC EXECUTE privileges

```sql
SELECT r.rolname AS role_name,
       n.nspname AS schema_name,
       p.proname AS function_name,
       pg_get_function_identity_arguments(p.oid) AS identity_arguments,
       has_function_privilege(r.rolname, p.oid, 'EXECUTE') AS can_execute,
       p.prosecdef AS security_definer,
       pg_get_userbyid(p.proowner) AS owner_name,
       p.proconfig AS function_settings
FROM pg_roles AS r
CROSS JOIN pg_proc AS p
JOIN pg_namespace AS n ON n.oid = p.pronamespace
WHERE r.rolname IN ('anon', 'authenticated', 'service_role')
  AND n.nspname IN ('public', 'private')
ORDER BY r.rolname, n.nspname, p.proname, identity_arguments;
```

The query must include all overloads. A function name alone is not a complete identity.

### Q11 — Triggers

```sql
SELECT n.nspname AS schema_name,
       c.relname AS relation_name,
       t.tgname AS trigger_name,
       t.tgenabled AS enabled_state,
       pg_get_triggerdef(t.oid, true) AS definition
FROM pg_trigger AS t
JOIN pg_class AS c ON c.oid = t.tgrelid
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE NOT t.tgisinternal
  AND n.nspname IN ('public', 'private')
ORDER BY n.nspname, c.relname, t.tgname;
```

### Q12 — Extensions and relevant versions

```sql
SELECT e.extname AS extension_name,
       e.extversion AS extension_version,
       n.nspname AS extension_schema
FROM pg_extension AS e
JOIN pg_namespace AS n ON n.oid = e.extnamespace
ORDER BY e.extname;
```

### Q13 — Role security attributes

```sql
SELECT rolname,
       rolsuper,
       rolcreaterole,
       rolcreatedb,
       rolcanlogin,
       rolreplication,
       rolbypassrls
FROM pg_roles
WHERE rolname IN ('anon', 'authenticated', 'service_role')
ORDER BY rolname;
```

Do not query `pg_authid` password hashes or expose secret role credentials.

### Q14 — Default privileges

```sql
SELECT n.nspname AS schema_name,
       pg_get_userbyid(d.defaclrole) AS grantor_role,
       d.defaclobjtype AS object_type,
       d.defaclacl AS default_acl
FROM pg_default_acl AS d
LEFT JOIN pg_namespace AS n ON n.oid = d.defaclnamespace
WHERE n.nspname IN ('public', 'private')
   OR d.defaclnamespace = 0
ORDER BY schema_name, grantor_role, object_type;
```

### Q15 — Migration-history shape and versions

First inspect metadata columns; do not assume the migration-history schema version:

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'supabase_migrations'
  AND table_name = 'schema_migrations'
ORDER BY ordinal_position;
```

Then select only the available version/name/timestamp metadata columns. Never read migration history by executing functions or modifying the history table.

## 4. Query result validation and cross-checks

- Q02 relation set must reconcile with Q03–Q08.
- Every private learner table must have a documented RLS state and role privilege result.
- Every policy table must exist in Q02; every private table's policy state must be reviewed.
- Q04 foreign keys must reconcile with the owner model in Batch 319.
- Q05 must contain indexes supporting owner filters, expiry cleanup and assessment lookups.
- Q09 functions must reconcile with all API RPC names and every migration-defined function.
- Q10 must show backend-only RPCs are not executable by anon/authenticated.
- Q11 triggers must be included in state transition/immutability reasoning.
- Q14 defaults must not silently grant new public tables/functions broad privileges.
- Q15 remote versions must be compared to exact checked-in migration filenames and timestamps.
- Any permission-denied catalog query is a coverage gap, not an empty result.

## 5. Evidence redaction and receipt

Every evidence bundle must include:
- repository commit/tree SHA;
- exact query ID and query text SHA-256;
- database project reference in redacted or approved non-secret form;
- PostgreSQL version;
- Supabase CLI version if used;
- effective database role;
- read-only transaction confirmation;
- query start/end timestamps in a separate noncanonical receipt;
- output byte count and raw output SHA-256;
- row count per catalog query;
- any permission-denied or unsupported-column errors;
- reviewer and approval reference.

Never include:
- connection strings;
- passwords or API keys;
- JWTs;
- learner rows;
- email addresses;
- audio payloads;
- assessment answers;
- rate-limit bucket values;
- secret environment variable values.

Because the canonical JCS decision remains pending, do not claim the evidence receipt is a JCS canonical report. Preserve raw output bytes and their SHA-256; a later approved canonical report can reference those immutable artifacts.

## 6. Synthetic database test design

Tests must run only against a disposable local Supabase stack or isolated PostgreSQL database with the complete approved schema. No production row or production write is permitted.

### 6.1 Synthetic principals

- User A: `00000000-0000-4000-8000-00000000000a`
- User B: `00000000-0000-4000-8000-00000000000b`
- Admin C: `00000000-0000-4000-8000-00000000000c`
- Guest: no Auth identity.
- Service role: only inside isolated test harness.

These are reserved test-only UUIDs and must never be used in production.

### 6.2 Role/JWT simulation

Use the local Supabase test environment and supported JWT claim settings to test anon and authenticated roles. A representative test transaction may set the role and claims, then roll back.

```sql
BEGIN;
SET LOCAL ROLE authenticated;
SET LOCAL "request.jwt.claims" =
  '{"sub":"00000000-0000-4000-8000-00000000000a","role":"authenticated"}';
-- synthetic assertions only
ROLLBACK;
```

Do not treat a test that merely adds `WHERE user_id = ...` in application code as an RLS test. The request must execute under the intended database role and JWT claims.

### 6.3 Table authorization matrix

| Test ID | Principal | Operation | Data | Expected |
|---|---|---|---|---|
| DBT001 | User A | SELECT profile | A profile | allowed |
| DBT002 | User A | SELECT profile | B profile | no row |
| DBT003 | User A | INSERT profile | user_id=B | denied |
| DBT004 | User A | UPDATE profile owner | A → B | denied |
| DBT005 | User A | SELECT session | B session UUID | no row |
| DBT006 | User A | PATCH session | B session UUID | no row / denied |
| DBT007 | User A | INSERT activity | user_id=A | allowed |
| DBT008 | User A | INSERT activity | user_id=B | denied |
| DBT009 | Guest/anon | SELECT any learner table | any | denied |
| DBT010 | Authenticated | SELECT assessment_questions | any | denied |
| DBT011 | Authenticated | SELECT voice_generation_jobs | any | denied |
| DBT012 | Admin C | admin API | aggregate fields | allowed only with trusted app_metadata |
| DBT013 | User A | forged user_metadata.role=admin | admin API | denied |
| DBT014 | User A | direct RPC consume_rate_limit | any | denied |
| DBT015 | User A | direct RPC record_assessment_result | any | denied |
| DBT016 | Service role | authorized backend path | test row | allowed only as designed |

### 6.4 Assessment concurrency schedules

Use two independent database sessions and a single synthetic question.

**Schedule A — duplicate same answer**
1. Session 1 locks the question and begins submission.
2. Session 2 attempts the same question before Session 1 commits.
3. Session 1 commits.
4. Session 2 resumes and must observe submitted state and fail.

Expected: exactly one submitted transition and one mastery update.

**Schedule B — different answers**
- Session 1 submits option A; Session 2 submits option B concurrently.
- Only one transaction may commit; the other must return a conflict.
- Result must not depend on request arrival after the first transaction acquires the lock.

**Schedule C — rollback**
- Force an error after the question claim but before mastery update.
- The transaction must roll back both question state and mastery changes.

**Schedule D — expired question**
- Set expiry before transaction time.
- Submission must fail without any mastery/event update.

### 6.5 Rate-limit concurrency schedules

For configured limit N and one logical bucket:
- submit N+K requests concurrently across multiple DB connections;
- exactly N may be allowed within the same window;
- all others must be denied with bounded retry_after;
- repeat across window rollover;
- test two API instances using the same bucket;
- test invalid bucket/window/limit inputs.

No counter data should be visible to anon/authenticated roles.

### 6.6 Voice-job lifecycle tests

- owner A creates job; owner B cannot poll it;
- anonymous user cannot create or poll;
- user A cannot directly SELECT/UPDATE table;
- worker cannot change user_id;
- invalid status transition is rejected;
- completed job cannot return to processing;
- cleanup removes only expired jobs;
- cleanup does not remove a job at the expiry boundary if the comparison contract says it is still active;
- a worker update for unknown UUID affects zero rows;
- result/error payload size and shape are bounded.

### 6.7 Guest isolation tests

- guest lesson request without Authorization can generate lesson;
- guest request with malformed Authorization is rejected, not downgraded;
- guest path creates no student profile, session, activity event, assessment or voice job;
- guest IP rate limit is enforced according to trusted proxy configuration;
- user-supplied `student_id`, `user_id` and session IDs are ignored or rejected.

## 7. Test framework and isolation

Supabase documents pgTAP for database structure, RLS policies, functions and data integrity, with transaction rollback for test isolation. Application-level tests should also use the same Supabase client and JWT behavior as the browser/API.

Recommended future layers:
- **DB unit tests:** pgTAP assertions for tables, columns, constraints, indexes, policies, grants and function definitions.
- **DB role tests:** execute as anon/authenticated/service_role with synthetic JWT claims.
- **Concurrency tests:** independent sessions/transactions for RPC races.
- **API integration tests:** FastAPI TestClient with two synthetic users and service credentials confined to test fixtures.
- **Browser integration tests:** frontend requests against the local API and local Supabase environment.
- **Migration replay:** start from an empty disposable stack and apply the full migration set.

No new test files or CI workflows are created in this research batch.

## 8. Acceptance thresholds

- 100% of known tables and RPCs mapped to actual catalog objects or explicitly marked missing.
- 100% of learner tables have reviewed RLS state, policies and grants.
- Zero cross-user reads/writes in negative tests.
- Zero anon/authenticated direct calls to backend-only RPCs.
- Zero direct client reads of assessment answer fields or voice job results.
- Zero duplicate committed assessment submissions under concurrency.
- Rate-limit concurrency admits no more than configured N requests per bucket/window.
- Zero owner changes or invalid voice-job state transitions.
- Zero schema objects dependent on undocumented dashboard-only changes, unless explicitly approved as external dependencies.
- No secrets or learner data in evidence artifacts.

Any unexplained privilege, missing policy, failed query, unknown migration, unreviewed function or concurrency failure blocks database assurance.

## 9. Findings

- CAT001 — read-only catalog acquisition can establish schema metadata without reading learner records.
- CAT002 — PostgreSQL catalogs provide distinct evidence for relations, columns, constraints, indexes, policies, functions, triggers, extensions and default ACLs.
- CAT003 — `role_table_grants` omits PUBLIC-derived grants; effective privilege checks and ACL expansion are both required.
- CAT004 — function security review requires owner, SECURITY DEFINER, search_path and EXECUTE privileges for every overload.
- CAT005 — migration-history metadata must be compared with actual schema; timestamp parity alone is not schema parity.
- SYN001 — synthetic two-user and guest identities defined for isolated tests only.
- SYN002 — assessment, rate-limit and voice-job concurrency schedules defined.
- SYN003 — pgTAP plus app-level client tests are required; a TestClient-only test does not prove RLS.
- SAFE001 — no remote DB connection, SQL, Supabase CLI, migration, role, policy, row read/write or deployment operation was performed.

## 10. External technical references

- PostgreSQL 17 system catalog overview: https://www.postgresql.org/docs/17/catalogs-overview.html
- PostgreSQL 17 pg_class: https://www.postgresql.org/docs/17/catalog-pg-class.html
- PostgreSQL 17 privilege inquiry functions: https://www.postgresql.org/docs/17/functions-info.html
- PostgreSQL 17 role_table_grants: https://www.postgresql.org/docs/17/infoschema-role-table-grants.html
- Supabase database testing overview: https://supabase.com/docs/guides/local-development/testing/overview
- Supabase database testing: https://supabase.com/docs/guides/database/testing
- Supabase pgTAP: https://supabase.com/docs/guides/database/extensions/pgtap
- Supabase test CLI: https://supabase.com/docs/reference/cli/supabase-test

## 11. Next batch

**Batch 321 — PR0 Source Manifest Closure Decision, Database Evidence Blockers and Safe Handoff Criteria.**

- Reconcile the 61-file minimum with the frontend/migration/database evidence scope and identify the exact remaining unenumerated paths.
- Define when source manifest can be COMPLETE versus PARTIAL and what external schema evidence is needed.
- Consolidate DB, RLS, RPC, frontend subject, lockfile and Git tree blockers into a single gate matrix.
- Define no-go conditions and owner approval packet for a read-only evidence run.
- Documentation-only; no database access, SQL, tests, source, workflow, merge or deployment changes.
