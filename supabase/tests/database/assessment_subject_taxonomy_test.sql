BEGIN;
SELECT plan(6);

SELECT ok((
  SELECT bool_and(position(quote_literal(s.subject) IN pg_get_constraintdef(c.oid)) > 0)
  FROM pg_constraint c
  CROSS JOIN unnest(ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]) AS s(subject)
  WHERE c.conrelid = 'public.assessment_attempts'::regclass
    AND c.conname = 'assessment_attempts_subject_check'
), 'assessment attempts allow all 25 engines and general');

SELECT ok((
  SELECT bool_and(position(quote_literal(s.subject) IN pg_get_constraintdef(c.oid)) > 0)
  FROM pg_constraint c
  CROSS JOIN unnest(ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]) AS s(subject)
  WHERE c.conrelid = 'public.skill_mastery'::regclass
    AND c.conname = 'skill_mastery_subject_check'
), 'skill mastery allows all 25 engines and general');

SELECT ok((
  SELECT bool_and(position(quote_literal(s.subject) IN pg_get_constraintdef(c.oid)) > 0)
  FROM pg_constraint c
  CROSS JOIN unnest(ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]) AS s(subject)
  WHERE c.conrelid = 'public.error_patterns'::regclass
    AND c.conname = 'error_patterns_subject_check'
), 'error patterns allow all 25 engines and general');

SELECT ok((
  SELECT bool_and(position(quote_literal(s.subject) IN pg_get_constraintdef(c.oid)) > 0)
  FROM pg_constraint c
  CROSS JOIN unnest(ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]) AS s(subject)
  WHERE c.conrelid = 'public.learning_recommendations'::regclass
    AND c.conname = 'learning_recommendations_subject_check'
), 'learning recommendations allow all 25 engines and general');

SELECT ok((
  SELECT bool_and(position(quote_literal(s.subject) IN pg_get_constraintdef(c.oid)) > 0)
  FROM pg_constraint c
  CROSS JOIN unnest(ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]) AS s(subject)
  WHERE c.conrelid = 'public.assessment_questions'::regclass
    AND c.conname = 'assessment_questions_subject_check'
), 'assessment questions allow all 25 engines and general');


SELECT ok((
  SELECT bool_and(position(quote_literal(s.subject) IN pg_get_constraintdef(c.oid)) > 0)
  FROM pg_constraint c
  CROSS JOIN unnest(ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]) AS s(subject)
  WHERE c.conrelid = 'public.learning_sessions'::regclass
    AND c.conname = 'learning_sessions_subject_check'
), 'learning sessions allow all 25 engines and general');

SELECT * FROM finish();
ROLLBACK;

