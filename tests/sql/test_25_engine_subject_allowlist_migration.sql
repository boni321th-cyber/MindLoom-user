-- Real PostgreSQL integration test for the subject allowlist migration.
-- Run via psql with ON_ERROR_STOP=1 against an empty disposable database.
\set ON_ERROR_STOP on

CREATE TABLE public.learning_sessions (
  subject text NOT NULL,
  CONSTRAINT learning_sessions_subject_check CHECK (subject = ANY (ARRAY[
    'mathematics','physics','chemistry','biology','geography','ict','statistics',
    'economics','bangla','english','electronics','astronomy','music','general'
  ]))
);
CREATE TABLE public.assessment_questions (
  subject text NOT NULL,
  CONSTRAINT assessment_questions_subject_check CHECK (subject = ANY (ARRAY[
    'mathematics','physics','chemistry','biology','geography','ict','statistics',
    'economics','bangla','english','electronics','astronomy','music','general'
  ]))
);
CREATE TABLE public.assessment_attempts (
  subject text NOT NULL,
  CONSTRAINT assessment_attempts_subject_check CHECK (subject = ANY (ARRAY[
    'mathematics','physics','chemistry','biology','geography','ict','statistics',
    'economics','bangla','english','electronics','astronomy','music','general'
  ]))
);
CREATE TABLE public.skill_mastery (
  subject text NOT NULL,
  CONSTRAINT skill_mastery_subject_check CHECK (subject = ANY (ARRAY[
    'mathematics','physics','chemistry','biology','geography','ict','statistics',
    'economics','bangla','english','electronics','astronomy','music','general'
  ]))
);
CREATE TABLE public.error_patterns (
  subject text NOT NULL,
  CONSTRAINT error_patterns_subject_check CHECK (subject = ANY (ARRAY[
    'mathematics','physics','chemistry','biology','geography','ict','statistics',
    'economics','bangla','english','electronics','astronomy','music','general'
  ]))
);
CREATE TABLE public.learning_recommendations (
  subject text NOT NULL,
  CONSTRAINT learning_recommendations_subject_check CHECK (subject = ANY (ARRAY[
    'mathematics','physics','chemistry','biology','geography','ict','statistics',
    'economics','bangla','english','electronics','astronomy','music','general'
  ]))
);

-- Apply the exact migration under test.
\ir ../../supabase/migrations/20261221090000_align_25_engine_assessment_subjects.sql

DO $$
DECLARE
  v_subject text;
  v_table text;
  v_subjects text[] := ARRAY[
    'astronomy','bangla','biology','chemistry','economics','electronics','english',
    'geography','ict','mathematics','music','physics','statistics','history',
    'computer_science','business_management','accounting_finance','psychology',
    'sociology_anthropology','political_science','philosophy_ethics','law',
    'engineering','health_sports_science','arts_design','general','science'
  ];
  v_tables text[] := ARRAY[
    'learning_sessions','assessment_questions','assessment_attempts',
    'skill_mastery','error_patterns','learning_recommendations'
  ];
BEGIN
  IF cardinality(v_subjects) <> 27 THEN
    RAISE EXCEPTION 'Expected 27 canonical subject values, got %', cardinality(v_subjects);
  END IF;
  FOREACH v_subject IN ARRAY v_subjects LOOP
    FOREACH v_table IN ARRAY v_tables LOOP
      EXECUTE format('INSERT INTO public.%I(subject) VALUES ($1)', v_table)
        USING v_subject;
    END LOOP;
  END LOOP;

  FOREACH v_table IN ARRAY v_tables LOOP
    BEGIN
      EXECUTE format('INSERT INTO public.%I(subject) VALUES ($1)', v_table)
        USING 'not_a_registered_subject';
      RAISE EXCEPTION 'Unknown subject unexpectedly accepted by %', v_table;
    EXCEPTION WHEN check_violation THEN
      NULL;
    END;
  END LOOP;

  -- The migration must validate every newly installed CHECK constraint.
  IF EXISTS (
    SELECT 1 FROM pg_constraint
    WHERE conname = ANY (ARRAY[
      'learning_sessions_subject_check','assessment_questions_subject_check',
      'assessment_attempts_subject_check','skill_mastery_subject_check',
      'error_patterns_subject_check','learning_recommendations_subject_check'
    ]) AND NOT convalidated
  ) THEN
    RAISE EXCEPTION 'A subject CHECK constraint remains unvalidated';
  END IF;
END;
$$;

SELECT '25-engine subject migration integration test: PASS' AS result;
