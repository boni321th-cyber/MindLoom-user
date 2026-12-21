-- The learning-session subject allowlist must match the same engine registry.
ALTER TABLE public.learning_sessions
  DROP CONSTRAINT IF EXISTS learning_sessions_subject_check;
ALTER TABLE public.learning_sessions
  ADD CONSTRAINT learning_sessions_subject_check
  CHECK (subject = ANY (ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]));

-- Keep every assessment/mastery table aligned with the 25 registered subject engines.
-- "general" remains supported by the shared Global AI context.
ALTER TABLE public.assessment_attempts
  DROP CONSTRAINT IF EXISTS assessment_attempts_subject_check;
ALTER TABLE public.assessment_attempts
  ADD CONSTRAINT assessment_attempts_subject_check
  CHECK (subject = ANY (ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]));

ALTER TABLE public.skill_mastery
  DROP CONSTRAINT IF EXISTS skill_mastery_subject_check;
ALTER TABLE public.skill_mastery
  ADD CONSTRAINT skill_mastery_subject_check
  CHECK (subject = ANY (ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]));

ALTER TABLE public.error_patterns
  DROP CONSTRAINT IF EXISTS error_patterns_subject_check;
ALTER TABLE public.error_patterns
  ADD CONSTRAINT error_patterns_subject_check
  CHECK (subject = ANY (ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]));

ALTER TABLE public.learning_recommendations
  DROP CONSTRAINT IF EXISTS learning_recommendations_subject_check;
ALTER TABLE public.learning_recommendations
  ADD CONSTRAINT learning_recommendations_subject_check
  CHECK (subject = ANY (ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]));

ALTER TABLE public.assessment_questions
  DROP CONSTRAINT IF EXISTS assessment_questions_subject_check;
ALTER TABLE public.assessment_questions
  ADD CONSTRAINT assessment_questions_subject_check
  CHECK (subject = ANY (ARRAY['mathematics', 'physics', 'chemistry', 'biology', 'geography', 'ict', 'statistics', 'economics', 'bangla', 'english', 'electronics', 'astronomy', 'music', 'history', 'computer_science', 'business_management', 'accounting_finance', 'psychology', 'sociology_anthropology', 'political_science', 'philosophy_ethics', 'law', 'engineering', 'health_sports_science', 'arts_design', 'general']::text[]));

COMMENT ON CONSTRAINT assessment_questions_subject_check ON public.assessment_questions
  IS 'Allows the 25 registered subject engines plus the shared general context.';
