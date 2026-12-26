# Supabase Migration Governance and Read-Only Live Schema Verification Protocol

**Document ID:** MINDLOOM-ARCH-MIGRATION-216  
**Research batch:** 213  
**Status:** IN_RESEARCH / DRAFT — migration governance and verification procedure; no live database query performed  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

## 1. Executive finding

The repository contains timestamped Supabase SQL migrations, but the inspected GitHub workflows do not validate the entire migration chain:
- MindLoom core CI has a migration-validation job using disposable PostgreSQL 17;
- that job executes only the voice-generation-job ownership migration against a minimal fixture;
- it does not apply every migration in timestamp order;
- it does not assert the 25-subject constraint set, lesson_content policy, RLS/grants for the lesson persistence path or the proposed provenance column;
- no automatic remote database migration command was found in the inspected workflows.

The dependency audit workflow validates engine manifests and optional dependency adapters, not Supabase schema.

Therefore, the repository migration chain is the only evidence used in the previous subject-constraint finding. It is not evidence of the current live database schema. Before any repair, inspect the actual target project read-only and compare migration history, constraints, columns, RLS and grants.

## 2. CI migration-validation coverage gap

### 2.1 Current workflow evidence
.github/workflows/mindloom-tests.yml:
- runs unit-tests and web-build;
- has a migration-validation job using postgres:17;
- reads and executes only 20261223160045_mindloom_voice_job_ownership.sql;
- creates a minimal auth.users and voice_generation_jobs fixture;
- tests nullable legacy ownership, owner/expiry index, FK cascade and unknown-owner rejection.

It does not run all ten committed migrations. The test is useful for that voice migration but cannot prove the full Supabase schema is reproducible.

### 2.2 Required CI improvement (after approval)
Create a disposable Supabase-compatible Postgres fixture and apply all committed migrations in lexicographic timestamp order. The fixture must provide only the minimum required Supabase roles, auth schema/functions and referenced base tables. Prefer the Supabase CLI local stack when it is compatible with the project; otherwise keep a clearly documented SQL fixture.

Assertions should cover:
- all migrations apply cleanly from an empty database;
- all expected tables/columns/constraints exist;
- all 25 canonical subject values are accepted where appropriate;
- unknown subject values are rejected;
- RLS is enabled and policies enforce owner scope;
- authenticated and service_role column/table grants are correct;
- guest paths cannot write learner records;
- provenance JSONB type/size constraint is enforced;
- old lesson_content remains readable;
- rollback or forward-fix strategy is documented.

Do not use a hand-built partial fixture that omits the exact tables/roles/functions needed by the migrations and then claim full migration coverage.

## 3. Read-only live schema verification protocol

This protocol must be executed by an authorized project owner/operator with a read-only database connection. It is not executed by this research batch.

### 3.1 Confirm target identity
Record:
- expected Supabase project reference;
- database host/project environment (production vs staging);
- current database name and PostgreSQL version;
- current role and whether the session is read-only;
- timestamp of inspection.

Do not paste connection strings, passwords, service-role keys or access tokens into chat, logs or documentation.

### 3.2 Read-only transaction guard
Use a read-only transaction for all inspection SQL:

~~~sql
BEGIN READ ONLY;
-- metadata-only SELECT statements
ROLLBACK;
~~~

If the platform SQL editor does not preserve a read-only transaction, use a dedicated read-only role or an approved read-only connection. Do not execute ALTER, UPDATE, INSERT, DELETE, CREATE, DROP, GRANT or migration commands during this audit.

### 3.3 Migration history
Inspect the Supabase migration history table (commonly supabase_migrations.schema_migrations) and compare applied versions with the repository's timestamped migration files.

Output only:
- applied migration version identifiers;
- missing repository migration versions;
- applied versions absent from repository;
- ordering gaps or duplicate versions.

Do not dump application data.

### 3.4 Subject constraint definitions
Read pg_constraint and pg_get_constraintdef for:
- public.learning_sessions;
- public.assessment_questions;
- public.assessment_attempts;
- public.skill_mastery;
- public.error_patterns;
- public.learning_recommendations.

Compare actual subject CHECK constraints with the canonical 25 subject IDs plus general. The global science context is not a dedicated subject engine; decide explicitly whether it should be stored as general or separately supported.

Expected canonical subject IDs:
mathematics, physics, chemistry, biology, geography, ict, statistics, economics, bangla, english, electronics, astronomy, music, history, computer_science, business_management, accounting_finance, psychology, sociology_anthropology, political_science, philosophy_ethics, law, engineering, health_sports_science, arts_design.

### 3.5 Column and type inventory
Inspect information_schema.columns for:
- learning_sessions.lesson_content;
- any existing lesson_provenance / assurance / evidence columns;
- assessment tables and foreign-key columns.

Record column name, type, nullability, default and size constraints. Do not select lesson JSON bodies or learner PII.

### 3.6 RLS and policies
Inspect:
- pg_class.relrowsecurity and relforcerowsecurity for relevant tables;
- pg_policies for SELECT/INSERT/UPDATE/DELETE policies;
- owner-check expressions for learning_sessions;
- service-role-only access to rate-limit and admin tables.

Verify that the authenticated role cannot insert a session for a different student and cannot update another student's session.

### 3.7 Grants
Inspect information_schema.role_table_grants and column-level privileges for anon, authenticated and service_role. Confirm:
- authenticated has only intended learner-owned operations;
- lesson_content INSERT grant exists as expected;
- any proposed lesson_provenance INSERT grant is explicit;
- service_role access is not accidentally granted to anon/authenticated;
- no broad table grant overrides the intended column restrictions.

### 3.8 Aggregate data compatibility
Only after confirming read-only scope, run aggregate counts by subject on relevant tables. Do not return student IDs, emails, lesson content or raw question text.

Check:
- existing subject values outside the canonical list;
- row counts per subject;
- null/empty lesson_content counts;
- oversized lesson_content rows using pg_column_size only;
- orphaned session/assessment relationships.

This detects whether a constraint migration would reject historical data or whether existing rows already use aliases/legacy values.

### 3.9 Evidence artifact
Produce a sanitized schema-diff report:
- expected vs actual subject constraint values;
- applied migration versions;
- columns and constraints present/missing;
- RLS policy and grant differences;
- aggregate counts only;
- recommended migration, if any;
- explicit statement that no mutation occurred.

Never include credentials, raw personal data, full lesson content or source document bodies.

## 4. Decision tree after read-only inspection

- **Actual schema already supports all 25:** do not apply the subject repair migration. Update repository migration history/docs only if the difference is explained by an approved external migration.
- **Actual schema matches old 13-subject constraints and no incompatible historical values exist:** prepare one additive migration expanding all six relevant tables; test the full chain locally; obtain owner approval; apply to staging first.
- **Actual schema has legacy aliases or unknown subject values:** design a data reconciliation plan first. Do not add a new CHECK constraint until all rows have an explicit canonical mapping or quarantine decision.
- **Actual schema has RLS/grant drift:** treat it as a separate security migration; do not bundle it with capability metadata unless the rollback and review remain simple.
- **Actual migration history differs from repository:** stop and reconcile the migration source of truth before applying any file.

## 5. Provenance migration safety requirements

If approved after schema inspection:
- add a separate lesson_provenance JSONB object with schema version and bounded size;
- do not rewrite existing lesson_content rows to claim historical verification;
- backfill legacy provenance as unknown/unavailable;
- add authenticated INSERT column grant only if the API continues writing with the user's JWT;
- preserve RLS ownership checks;
- validate all metadata in API code before insert;
- cap serialized bytes before PostgREST request;
- avoid a GIN index until a real query pattern needs it;
- use staging migration and rollback test before production;
- keep guest lessons non-persistent.

## 6. Migration release process

1. Read-only inspect actual target schema.
2. Reconcile repository migration history and deployed migration history.
3. Author a single-purpose migration in a separate branch.
4. Apply all migrations to disposable PostgreSQL/Supabase local environment in timestamp order.
5. Run schema, RLS, grants and 25-subject integration tests.
6. Apply to staging with a backup/restore plan.
7. Verify API persistence and assessment paths in staging.
8. Obtain explicit production migration approval.
9. Apply to production through the approved migration tool/operator.
10. Verify post-migration constraints, policies and sample aggregate counts.
11. Record migration version, operator, timestamp and result.
12. Do not merge/deploy application code that requires the new schema before migration sequencing is approved.

## 7. Required CI tests

- full clean migration-chain apply;
- migration idempotency where intended;
- schema assertion for all 25 subjects on all relevant tables;
- rejection of unknown subject IDs;
- RLS owner isolation;
- column grant tests for lesson_content and lesson_provenance;
- guest no-persistence test;
- 256 KiB lesson_content cap test;
- provenance JSONB object and size cap test;
- legacy-row compatibility;
- assessment generation and submission for new subjects;
- migration rollback or forward-fix rehearsal.

The current voice ownership migration test remains useful and should stay, but it is not a substitute for the full chain.

## 8. Status and next work

No live database connection/query was performed. No migration was authored/applied in this batch. No source code, API, database, merge or deployment changed.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 214 — final completeness audit: reconcile all 25 subject engines, 108 effective subject declarations, 3 shared callables, router/validator/API/UI/database/voice/evidence/assessment/test layers and produce a final architecture readiness verdict with remaining owner decisions.
