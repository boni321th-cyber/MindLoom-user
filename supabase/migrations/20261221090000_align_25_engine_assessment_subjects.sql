-- Align persisted lesson and assessment subject values with GlobalCore's 25 engines.
-- Keep the two intentional shared-AI subjects (general, science) as well.
-- NOT VALID avoids the initial table scan; VALIDATE then checks historical rows
-- under PostgreSQL's lower-impact validation lock. Existing values are preserved.

ALTER TABLE public.learning_sessions
  DROP CONSTRAINT IF EXISTS learning_sessions_subject_check;
ALTER TABLE public.learning_sessions
  ADD CONSTRAINT learning_sessions_subject_check
  CHECK (subject = ANY (ARRAY[
    'astronomy',
    'bangla',
    'biology',
    'chemistry',
    'economics',
    'electronics',
    'english',
    'geography',
    'ict',
    'mathematics',
    'music',
    'physics',
    'statistics',
    'history',
    'computer_science',
    'business_management',
    'accounting_finance',
    'psychology',
    'sociology_anthropology',
    'political_science',
    'philosophy_ethics',
    'law',
    'engineering',
    'health_sports_science',
    'arts_design',
    'general',
    'science'
  ])) NOT VALID;
ALTER TABLE public.learning_sessions
  VALIDATE CONSTRAINT learning_sessions_subject_check;

ALTER TABLE public.assessment_questions
  DROP CONSTRAINT IF EXISTS assessment_questions_subject_check;
ALTER TABLE public.assessment_questions
  ADD CONSTRAINT assessment_questions_subject_check
  CHECK (subject = ANY (ARRAY[
    'astronomy',
    'bangla',
    'biology',
    'chemistry',
    'economics',
    'electronics',
    'english',
    'geography',
    'ict',
    'mathematics',
    'music',
    'physics',
    'statistics',
    'history',
    'computer_science',
    'business_management',
    'accounting_finance',
    'psychology',
    'sociology_anthropology',
    'political_science',
    'philosophy_ethics',
    'law',
    'engineering',
    'health_sports_science',
    'arts_design',
    'general',
    'science'
  ])) NOT VALID;
ALTER TABLE public.assessment_questions
  VALIDATE CONSTRAINT assessment_questions_subject_check;

ALTER TABLE public.assessment_attempts
  DROP CONSTRAINT IF EXISTS assessment_attempts_subject_check;
ALTER TABLE public.assessment_attempts
  ADD CONSTRAINT assessment_attempts_subject_check
  CHECK (subject = ANY (ARRAY[
    'astronomy',
    'bangla',
    'biology',
    'chemistry',
    'economics',
    'electronics',
    'english',
    'geography',
    'ict',
    'mathematics',
    'music',
    'physics',
    'statistics',
    'history',
    'computer_science',
    'business_management',
    'accounting_finance',
    'psychology',
    'sociology_anthropology',
    'political_science',
    'philosophy_ethics',
    'law',
    'engineering',
    'health_sports_science',
    'arts_design',
    'general',
    'science'
  ])) NOT VALID;
ALTER TABLE public.assessment_attempts
  VALIDATE CONSTRAINT assessment_attempts_subject_check;

ALTER TABLE public.skill_mastery
  DROP CONSTRAINT IF EXISTS skill_mastery_subject_check;
ALTER TABLE public.skill_mastery
  ADD CONSTRAINT skill_mastery_subject_check
  CHECK (subject = ANY (ARRAY[
    'astronomy',
    'bangla',
    'biology',
    'chemistry',
    'economics',
    'electronics',
    'english',
    'geography',
    'ict',
    'mathematics',
    'music',
    'physics',
    'statistics',
    'history',
    'computer_science',
    'business_management',
    'accounting_finance',
    'psychology',
    'sociology_anthropology',
    'political_science',
    'philosophy_ethics',
    'law',
    'engineering',
    'health_sports_science',
    'arts_design',
    'general',
    'science'
  ])) NOT VALID;
ALTER TABLE public.skill_mastery
  VALIDATE CONSTRAINT skill_mastery_subject_check;

ALTER TABLE public.error_patterns
  DROP CONSTRAINT IF EXISTS error_patterns_subject_check;
ALTER TABLE public.error_patterns
  ADD CONSTRAINT error_patterns_subject_check
  CHECK (subject = ANY (ARRAY[
    'astronomy',
    'bangla',
    'biology',
    'chemistry',
    'economics',
    'electronics',
    'english',
    'geography',
    'ict',
    'mathematics',
    'music',
    'physics',
    'statistics',
    'history',
    'computer_science',
    'business_management',
    'accounting_finance',
    'psychology',
    'sociology_anthropology',
    'political_science',
    'philosophy_ethics',
    'law',
    'engineering',
    'health_sports_science',
    'arts_design',
    'general',
    'science'
  ])) NOT VALID;
ALTER TABLE public.error_patterns
  VALIDATE CONSTRAINT error_patterns_subject_check;

ALTER TABLE public.learning_recommendations
  DROP CONSTRAINT IF EXISTS learning_recommendations_subject_check;
ALTER TABLE public.learning_recommendations
  ADD CONSTRAINT learning_recommendations_subject_check
  CHECK (subject = ANY (ARRAY[
    'astronomy',
    'bangla',
    'biology',
    'chemistry',
    'economics',
    'electronics',
    'english',
    'geography',
    'ict',
    'mathematics',
    'music',
    'physics',
    'statistics',
    'history',
    'computer_science',
    'business_management',
    'accounting_finance',
    'psychology',
    'sociology_anthropology',
    'political_science',
    'philosophy_ethics',
    'law',
    'engineering',
    'health_sports_science',
    'arts_design',
    'general',
    'science'
  ])) NOT VALID;
ALTER TABLE public.learning_recommendations
  VALIDATE CONSTRAINT learning_recommendations_subject_check;

