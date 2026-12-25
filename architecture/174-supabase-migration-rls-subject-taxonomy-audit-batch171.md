# 174 — Supabase Migration, RLS, Subject Taxonomy & API Persistence Audit (Batch 171)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 171 — repository-only database security and integration audit  
**Document ID:** MINDLOOM-SUPABASE-MIGRATION-RLS-174  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — migration and API source audit; live Supabase not inspected  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No SQL, database, migration, API code or deployment changed.

---

## 0. Executive decision

The repository contains ten Supabase migrations but no initial schema baseline. The migrations are therefore not sufficient to reproduce the full database from an empty project or prove live RLS/default ACL/Storage state.

The most important source-level integration defect is a subject taxonomy mismatch:
- API accepts 25 subject keys and persists the selected key into learning_sessions.
- Database CHECK constraints in the repository allow only the original 13 subjects plus general (14 values).
- The 12 new subject keys are therefore rejected by the database when an authenticated lesson attempts to create its learning session.
- The assessment tables and mastery/error/recommendation tables repeat the same 14-value constraint, so even if a session existed through another path, assessment persistence for those 12 subjects would fail.

Additional high-priority findings:
1. The RLS hardening migration creates policies but does not explicitly ENABLE ROW LEVEL SECURITY on the core student tables.
2. The same migration grants authenticated SELECT on six student tables but defines no SELECT policies in the repository for those tables. Existing policies may be in the untracked baseline/live project, but the repository cannot prove them.
3. No ALTER DEFAULT PRIVILEGES policy is present; future tables may receive default grants not covered by the one-time REVOKE.
4. The original public.api_rate_limits table remains after the RPC is replaced to use private.api_rate_limits; the private table has no cleanup/retention mechanism.
5. lesson_content has a 256 KiB JSONB size constraint, but the API does not preflight its serialized size.
6. An authenticated lesson is inserted before activity_events; if the second request fails, the API returns an error after the session row has already been committed, so client retries can create duplicate sessions.
7. Assessment question expiry has no repository cleanup job.
8. No Storage bucket/policy migration or pgTAP migration test is present.

Live database state remains unknown. These are repository findings and verification requirements, not claims about the current Supabase project.

---

## 1. Repository migration inventory

The main branch has ten migration files:
1. 20261216041131_mindloom_rls_access_hardening.sql
2. 20261216041230_mindloom_admin_foreign_key_indexes.sql
3. 20261216043000_mindloom_general_subject_sessions.sql
4. 20261216043500_mindloom_persist_lesson_content.sql
5. 20261216050000_mindloom_assessment_mastery_pipeline.sql
6. 20261216050500_mindloom_adaptive_recommendations.sql
7. 20261220000000_mindloom_api_rate_limits.sql
8. 20261222052619_mindloom_voice_generation_jobs.sql
9. 20261222090000_restore_private_api_rate_limit_rpc.sql
10. 20261223160045_mindloom_voice_job_ownership.sql

The supabase directory contains only migrations/. No schema.sql, initial CREATE TABLE baseline, config.toml or migration-specific pgTAP suite was found.

Consequences:
- the migrations reference core tables that are not created by any migration in this repository;
- a clean project cannot be reconstructed from these files alone;
- existing table definitions, original RLS state, policies, sequence ownership, grants and indexes may exist only in the live project or an external source;
- migration review cannot be treated as a complete database security audit.

---

## 2. P0 subject taxonomy mismatch

### 2.1 API subject set

api/index.py accepts and persists these 25 subjects:
- mathematics
- physics
- chemistry
- biology
- geography
- ict
- statistics
- economics
- bangla
- english
- electronics
- astronomy
- music
- history
- computer_science
- business_management
- accounting_finance
- psychology
- sociology_anthropology
- political_science
- philosophy_ethics
- law
- engineering
- health_sports_science
- arts_design

### 2.2 Database CHECK set

The migration subject constraints allow only:
- mathematics
- physics
- chemistry
- biology
- geography
- ict
- statistics
- economics
- bangla
- english
- electronics
- astronomy
- music
- general

The 12 omitted subjects are:
- history
- computer_science
- business_management
- accounting_finance
- psychology
- sociology_anthropology
- political_science
- philosophy_ethics
- law
- engineering
- health_sports_science
- arts_design

### 2.3 Impact on authenticated lesson persistence

api/index.py _create_lesson():
- accepts a non-general subject from the 25-subject API contract;
- assigns subject_value to that exact subject;
- POSTs a learning_sessions row with subject_value and lesson_content;
- the learning_sessions CHECK constraint only permits the 14 older values.

For an authenticated learner selecting one of the 12 new subjects, the database rejects the session insert. _sb_request raises an HTTP error, and the lesson endpoint propagates the error rather than returning the generated lesson with a successful save state.

Guest lessons do not use this authenticated persistence branch, so guest generation may still return a lesson while the signed-in persistence path fails.

### 2.4 Impact on assessments and learner model

The same 14-value subject CHECK is added to:
- assessment_questions;
- assessment_attempts;
- skill_mastery;
- error_patterns;
- learning_recommendations.

Thus the 12 new subjects cannot be persisted through the assessment/mastery pipeline either.

### 2.5 Required correction

Do not patch only learning_sessions. Create one reviewed subject taxonomy source and reconcile all five table constraints in a single migration:
- learning_sessions;
- assessment_questions;
- assessment_attempts;
- skill_mastery;
- error_patterns;
- learning_recommendations.

Include tests that attempt insert/update/assessment for every one of the 25 subject keys plus general. The taxonomy migration must not silently map new subjects to general.

---

## 3. RLS and grants — repository evidence gaps

### 3.1 Core table hardening migration

20261216041131:
- revokes all table privileges in public from anon/authenticated;
- grants SELECT to authenticated on student_profiles, learning_sessions, assessment_attempts, skill_mastery, error_patterns and learning_recommendations;
- grants selected INSERT/UPDATE columns on student_profiles and learning_sessions;
- grants INSERT columns on activity_events;
- creates INSERT/UPDATE policies for activity_events, student_profiles and learning_sessions.

It does not explicitly execute ALTER TABLE ... ENABLE ROW LEVEL SECURITY for those core tables.

It also does not create SELECT-own policies for the six tables receiving SELECT grants. Such policies may exist in the missing baseline or live project, but are not established by the repository migrations.

Two failure modes remain possible:
- if RLS is disabled, authenticated SELECT grants may permit cross-user reads and the INSERT/UPDATE policies are inert;
- if RLS is enabled but there are no existing SELECT-own policies, authenticated progress reads can return no rows.

This cannot be resolved from migration text alone.

### 3.2 Explicit RLS pattern in newer tables

The repository does explicitly enable RLS and revoke direct client access for:
- assessment_questions;
- public.api_rate_limits;
- private.api_rate_limits;
- voice_generation_jobs.

These tables are service-role-only through the reviewed migrations. That is a useful pattern to preserve.

### 3.3 Sequence and function ACL

The hardening migration revokes table privileges but does not explicitly revoke sequence privileges from anon/authenticated. It grants service_role usage/select on all public sequences.

The repository also does not provide a complete function ACL inventory or ALTER DEFAULT PRIVILEGES policy. Live inspection must cover:
- table ACL;
- sequence ACL;
- function EXECUTE ACL;
- schema USAGE/CREATE;
- default table/sequence/function privileges;
- RLS enabled/forced flags;
- policy command, role, USING and WITH CHECK expressions.

Do not infer future-object security from one-time table revokes.

---

## 4. Rate-limit migration drift and lifecycle

### 4.1 Two implementations

Migration 20261220000000 creates:
- public.api_rate_limits keyed by bucket/window_seconds/window_start;
- public.consume_rate_limit using that table;
- a random 2% cleanup of rows older than eight days.

Migration 20261222090000 then:
- creates private schema;
- creates private.api_rate_limits keyed by bucket/window_seconds;
- replaces public.consume_rate_limit to use the private table;
- sets search_path to pg_catalog, pg_temp;
- revokes execute from public/anon/authenticated;
- grants execute only to service_role.

This is a better private schema boundary, but the original public.api_rate_limits table and its index are not dropped by the later migration. It appears to become unused legacy storage after the function replacement.

### 4.2 Private table retention

private.api_rate_limits has no expires_at or cleanup function in the reviewed migrations. It stores one row per bucket/window_seconds pair.

If bucket cardinality grows with unique user/IP identities, the table can grow indefinitely. The request_count integer also increments on denied requests; the configured limit caps p_limit but not the counter itself.

Required:
- define bucket cardinality/identity policy;
- define safe cleanup or bounded retention;
- monitor row count and index bloat;
- decide whether to drop the unused public table after live usage verification;
- test fixed-window rollover and concurrent upsert behavior;
- define counter overflow handling.

Do not drop the public table until live project usage and dependencies are inspected.

---

## 5. Assessment pipeline security and lifecycle

Positive:
- assessment_questions has RLS enabled and no direct authenticated grant;
- API selects a question by both student_id and question_id before grading;
- API selects a session by both student_id and session_id before generating questions;
- record_assessment_result EXECUTE is revoked from public/anon/authenticated and granted to service_role;
- the function is SECURITY INVOKER, not SECURITY DEFINER;
- the API passes the authenticated user's ID rather than a client-supplied student ID.

Defense-in-depth gaps:
- record_assessment_result itself does not verify that p_question_id belongs to p_student_id before inserting assessment_attempts; the current API performs this check, but the RPC should still validate ownership/consistency if it remains a privileged data boundary.
- the function does not verify p_subject/topic/skill/difficulty match the question row.
- assessment_questions expires after one day, but no repository cleanup job is present.
- the query that reuses questions filters student_id, session_id, skill_key, submitted_at and expires_at; the migration only adds a student_id/created_at index. A purpose-built composite index may be required after query-plan inspection.
- response_time_ms and other base-table constraints cannot be fully reviewed because the base schema is missing.

---

## 6. Lesson persistence partial-failure behavior

api/index.py _create_lesson():
1. generates lesson;
2. POSTs learning_sessions with lesson_content;
3. if a row is returned, attaches session and saved=true;
4. POSTs activity_events;
5. returns the lesson.

These are two separate PostgREST requests, not one transaction.

If session insert succeeds but activity_events insert fails:
- the session row may already be committed;
- the activity request raises;
- the API returns an error instead of the successful lesson response;
- a client retry can create a second session unless an idempotency contract exists.

The learning_sessions lesson_content constraint is 262,144 bytes, but the API does not check serialized lesson size before insertion. Oversized lesson content can also make an otherwise generated lesson fail at persistence.

Required:
- decide whether activity logging is best-effort or part of a transactional operation;
- use an idempotency key for session creation/retry;
- preflight serialized lesson_content bytes against the database limit;
- if atomicity is required, use one transaction/RPC or an outbox pattern;
- never return a false saved status when the insert succeeded but the event failed.

---

## 7. Voice job ownership

Positive:
- voice_generation_jobs has RLS enabled;
- direct anon/authenticated privileges are revoked;
- service_role receives table access;
- the ownership migration adds user_id with FK to auth.users and ON DELETE CASCADE;
- API job creation writes authenticated user_id;
- polling filters by both job_id and user_id;
- worker updates reject any attempt to change user_id;
- old rows remain NULL and cannot be fetched through the owner-filtered API.

Remaining:
- user_id is nullable for legacy compatibility; new-row NOT NULL enforcement is not present;
- result/error JSONB have object-type checks but no byte-size constraint;
- audio base64 is stored in JSONB;
- expiry pruning runs during job creation, not through a dedicated scheduled cleanup;
- live Storage bucket/policy state is not present in migrations.

---

## 8. Required read-only live Supabase inspection

The repository cannot prove the current live state. When the correct project connection is available, inspect without mutation:

1. Confirm project reference, project name and region.
2. Compare all public/private tables with repository expectations.
3. For every core table, read relrowsecurity and relforcerowsecurity.
4. List all policies with command, roles, USING and WITH CHECK.
5. Read table, sequence and function ACLs.
6. Read default ACL entries for future tables, sequences and functions.
7. Inspect SECURITY DEFINER/INVOKER, function owner and search_path.
8. Inspect schemas' USAGE/CREATE privileges.
9. Inspect Storage buckets, object policies and public/private settings.
10. Inspect actual subject CHECK constraints on all six subject-bearing tables.
11. Inspect indexes and query plans for assessment and voice job queries.
12. Compare migration history with the actual applied migration list.
13. Inspect legacy public.api_rate_limits row count and dependencies before any cleanup decision.
14. Inspect expired assessment_questions and voice jobs, retention and cleanup behavior.

No SQL writes, DDL, policy changes, bucket changes or cleanup should be performed during this inspection.

---

## 9. Non-decisions

- No live Supabase project identity is asserted from the migration comment.
- No live RLS vulnerability is claimed without inspecting current table flags and policies.
- No policy, grant, default ACL or Storage configuration was changed.
- No migration was added or applied.
- No data cleanup was performed.
- No table or function was dropped.

**Final status: IN_RESEARCH / DRAFT.** The 25-vs-14 subject constraint mismatch is a source-confirmed integration defect for authenticated persistence. Core RLS/default ACL/Storage state remains a live verification blocker because the repository lacks the original schema baseline.


---

## 10. Official documentation cross-check (2026-12-25)

The repository findings above were cross-checked against current primary documentation:

- Supabase Row Level Security guide: https://supabase.com/docs/guides/database/postgres/row-level-security
  - RLS is a separate control from table grants.
  - A table in an exposed schema without RLS is accessible to any role that has the relevant grant.
  - Creating policies does not remove grants.
  - Supabase's recommended procedure is to enable RLS, set grants, write per-operation policies, and add pgTAP allow/deny tests for anon/authenticated.
- Supabase Securing your API guide: https://supabase.com/docs/guides/api/securing-your-api
  - Existing projects may grant broad default privileges on newly created public tables, sequences and functions.
  - Default privileges must be inspected and explicitly constrained; one-time revokes on current tables do not protect future objects.
  - Dashboard-created tables may enable RLS by default, but tables created through SQL Editor or other tools require explicit enablement. The missing initial schema means the repository cannot assume which creation path was used.
- Supabase Database Functions guide: https://supabase.com/docs/guides/database/functions
  - SECURITY INVOKER is the default and is preferred where possible.
  - SECURITY DEFINER functions require a pinned search_path and schema-qualified references.
- PostgreSQL ALTER DEFAULT PRIVILEGES: https://www.postgresql.org/docs/current/sql-alterdefaultprivileges.html
  - It controls privileges applied to objects created in the future; it does not alter privileges already assigned to existing objects.

These references strengthen the repository-only finding: the current migration's policy creation is not proof that core RLS is enabled, and absence of default-privilege policy leaves future-object access dependent on the live project's role defaults. This remains a live inspection requirement, not a claim that the current project is exposed.
