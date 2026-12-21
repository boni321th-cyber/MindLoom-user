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

The earlier assessment migrations restricted five assessment/mastery tables and the learning-session table to
the original 13 subject IDs plus general, despite the registry containing
25 dedicated engines. Migration
supabase/migrations/20261222000000_mindloom_subject_taxonomy.sql expands all
five constraints to the 25 registered subject IDs plus general. A standard
unit test checks that this migration's allowlists remain synchronized with
the live GlobalCore subject registry. This is a source-contract check, not a
database execution test.

## Database verification blocker

The tracked Supabase migration directory currently begins with an access-
hardening migration that references pre-existing tables such as
student_profiles, learning_sessions, and activity_events. The repository does
not contain an earlier baseline migration that creates these tables. Therefore
a clean local Supabase stack cannot yet reproduce the hosted schema from the
tracked migrations alone. Running supabase start / db reset now would fail
before reaching the diagnostic migration; creating fake fixture tables would
hide this gap and is not an acceptable verification.

To complete real database verification, first restore the authoritative schema
baseline as versioned migrations (or obtain an authorized read-only schema
dump and reconcile it into migrations). The pgTAP assertions currently staged
under supabase/tests/database cover RLS/grants/FKs/constraints; execute them
against a clean local Supabase stack and run supabase db lint only after the
baseline is restored. A hosted schema comparison must remain read-only until
the user explicitly approves any mutation. No remote project was linked or
modified in this batch.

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

The subject taxonomy unit test verifies registry/migration consistency. It does
not prove that the SQL migration executes successfully or that the hosted
database has the same schema. A clean database migration test and a separate,
explicitly authorized read-only production preflight are still required.
