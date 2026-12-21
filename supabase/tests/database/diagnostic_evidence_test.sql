BEGIN;
SELECT plan(19);

SELECT has_table('public', 'diagnostic_evidence', 'diagnostic evidence table exists');
SELECT has_column('public', 'diagnostic_evidence', 'evidence', 'JSONB evidence column exists');

SELECT ok(
  (SELECT relrowsecurity FROM pg_class WHERE oid = 'public.diagnostic_evidence'::regclass),
  'row-level security is enabled'
);

SELECT ok(NOT has_table_privilege('anon', 'public.diagnostic_evidence', 'SELECT'),
  'anon cannot read diagnostic evidence');
SELECT ok(NOT has_table_privilege('anon', 'public.diagnostic_evidence', 'INSERT'),
  'anon cannot insert diagnostic evidence');
SELECT ok(NOT has_table_privilege('anon', 'public.diagnostic_evidence', 'UPDATE'),
  'anon cannot update diagnostic evidence');
SELECT ok(NOT has_table_privilege('anon', 'public.diagnostic_evidence', 'DELETE'),
  'anon cannot delete diagnostic evidence');

SELECT ok(NOT has_table_privilege('authenticated', 'public.diagnostic_evidence', 'SELECT'),
  'authenticated role cannot read evidence directly');
SELECT ok(NOT has_table_privilege('authenticated', 'public.diagnostic_evidence', 'INSERT'),
  'authenticated role cannot insert evidence directly');
SELECT ok(NOT has_table_privilege('authenticated', 'public.diagnostic_evidence', 'UPDATE'),
  'authenticated role cannot update evidence directly');
SELECT ok(NOT has_table_privilege('authenticated', 'public.diagnostic_evidence', 'DELETE'),
  'authenticated role cannot delete evidence directly');

SELECT ok(has_table_privilege('service_role', 'public.diagnostic_evidence', 'SELECT'),
  'service_role can read evidence');
SELECT ok(has_table_privilege('service_role', 'public.diagnostic_evidence', 'INSERT'),
  'service_role can append evidence');
SELECT ok(NOT has_table_privilege('service_role', 'public.diagnostic_evidence', 'UPDATE'),
  'service_role cannot update evidence rows');
SELECT ok(NOT has_table_privilege('service_role', 'public.diagnostic_evidence', 'DELETE'),
  'service_role cannot directly delete evidence rows');

SELECT ok(EXISTS (
  SELECT 1 FROM pg_trigger
  WHERE tgrelid = 'public.diagnostic_evidence'::regclass
    AND tgname = 'diagnostic_evidence_no_update'
    AND NOT tgisinternal
), 'update-rejection trigger exists');

SELECT is((
  SELECT count(*)::integer FROM pg_constraint
  WHERE conrelid = 'public.diagnostic_evidence'::regclass AND contype = 'f'
), 3, 'student, session and question foreign keys exist');

SELECT ok(EXISTS (
  SELECT 1 FROM pg_indexes
  WHERE schemaname = 'public' AND tablename = 'diagnostic_evidence'
    AND indexname = 'diagnostic_evidence_student_session_created_idx'
), 'student/session evidence index exists');

SELECT ok(EXISTS (
  SELECT 1 FROM pg_indexes
  WHERE schemaname = 'public' AND tablename = 'diagnostic_evidence'
    AND indexname = 'diagnostic_evidence_subject_capability_created_idx'
), 'subject/capability evidence index exists');

SELECT * FROM finish();
ROLLBACK;
