# Diagnostic runtime and database verification

## Evidence and diagnostic safety boundary

The 25 registered subject engines currently expose reviewed-source retrieval
capabilities (domain_query and knowledge_search). Retrieval can provide
evidence passages, but it cannot establish whether a learner's reasoning or
answer is correct. These capabilities are therefore not marked diagnostic_safe.
The runtime must fail closed when no independently reviewed diagnostic
capability is available.

No domain-specific independent oracle adapters are registered yet. Do not label
any generated result as independently validated, and do not present an
AI-generated probe as a graded diagnostic item. Model self-grading is prohibited.

The next implementation stage must add a real capability and an independently
maintained oracle together, with source provenance, versioning, adversarial
tests, and measured error rates. A subject name or generic source lookup is not
evidence of a domain oracle.

## Learner-facing probe lifecycle

The learner-facing answer/grade lifecycle is not implemented in this batch.
A future implementation must enforce this order:

1. Generate a candidate probe from a live capability contract.
2. Execute only a capability that has undergone a documented safety review.
3. Independently validate the answer key and grading rule with a separate oracle.
4. Present only a validated probe to the learner.
5. Record the learner's response exactly once, with ownership and expiry checks.
6. Update diagnosis only from the accumulated independent evidence; never update
   mastery from an unvalidated probe.

Until those conditions exist, the current assessment remains the only graded
learner interaction. A wrong answer remains unresolved and requests more
evidence; it is not a misconception label.

## Diagnostic evidence table

Migration
supabase/migrations/20261221000000_mindloom_diagnostic_evidence.sql creates a
provenance-bearing evidence table. RLS is enabled. Direct table privileges are
revoked from anon, authenticated, and service_role, then only SELECT and INSERT
are granted to service_role. UPDATE is blocked by a trigger; direct DELETE is
not granted. Foreign-key cascades remain available for account/session/question
cleanup and are not described as immutable retention.

Student-facing reads, if added later, must use an authenticated API that
filters by the verified Auth user id. The table currently has no direct
authenticated read policy.

## Assessment subject taxonomy

The earlier assessment migrations restricted five assessment/mastery tables to
the original 13 subject IDs plus general, despite the registry containing
25 dedicated engines. Migration
supabase/migrations/20261222000000_mindloom_subject_taxonomy.sql expands all
five constraints to the 25 registered subject IDs plus general. This is a schema
compatibility fix, not evidence of diagnostic accuracy.

## Safe database verification

A local Supabase project configuration and pgTAP tests are included:

~~~
supabase start
supabase db lint --local --fail-on error
supabase test db
~~~

Starting the local stack applies the repository migrations to an isolated
local database. The tests check diagnostic evidence table structure, RLS,
role privileges, update protection, foreign keys, indexes, and all 26 allowed
assessment subject IDs. CI runs the same migration/lint/test sequence.

For a hosted project, first inspect the migration history and schema through
read-only commands. supabase db push --dry-run --remote only previews pending
migrations; it does not apply them. Do not run supabase db push --remote,
supabase db reset --remote, or any production mutation without explicit
approval and a verified backup/rollback plan. This repository batch does not
link to or mutate a hosted database, and does not apply any migration remotely.

## Research references

- Supabase, Testing your database:
  https://supabase.com/docs/guides/database/testing
- Supabase, Testing Row Level Security policies:
  https://supabase.com/docs/guides/database/postgres/testing-row-level-security
- Supabase CLI, db lint and db push:
  https://supabase.com/docs/reference/cli/introduction
- PostgreSQL, CREATE TRIGGER:
  https://www.postgresql.org/docs/current/sql-createtrigger.html

## Verification boundary

CI must prove that migrations apply to a clean local Supabase database and that
pgTAP assertions pass. This does not prove the hosted database has the same
migration history or schema. A separate, explicitly authorized read-only
production preflight is required before any remote migration.
