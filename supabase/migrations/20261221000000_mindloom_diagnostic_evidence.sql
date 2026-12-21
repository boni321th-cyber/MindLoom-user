-- Diagnostic evidence: no direct UPDATE/DELETE for application roles; account cleanup cascades.
CREATE TABLE IF NOT EXISTS public.diagnostic_evidence (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  student_id uuid NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  session_id uuid REFERENCES public.learning_sessions(id) ON DELETE SET NULL,
  question_id uuid REFERENCES public.assessment_questions(id) ON DELETE SET NULL,
  subject text NOT NULL CHECK (char_length(subject) BETWEEN 1 AND 64),
  topic_key text NOT NULL CHECK (char_length(topic_key) BETWEEN 1 AND 120),
  capability_id text CHECK (capability_id IS NULL OR char_length(capability_id) BETWEEN 1 AND 120),
  engine_version text CHECK (engine_version IS NULL OR char_length(engine_version) <= 64),
  evidence_type text NOT NULL CHECK (evidence_type IN
    ('initial_response','hypothesis_generated','probe_executed','oracle_validation','diagnosis_updated')),
  validation_status text NOT NULL DEFAULT 'unverified'
    CHECK (validation_status IN ('unverified','independently_validated','rejected','inconclusive')),
  evidence jsonb NOT NULL CHECK (jsonb_typeof(evidence) = 'object' AND pg_column_size(evidence) <= 65536),
  created_at timestamptz NOT NULL DEFAULT now()
);
ALTER TABLE public.diagnostic_evidence ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.diagnostic_evidence FROM PUBLIC, anon, authenticated, service_role;
GRANT SELECT, INSERT ON public.diagnostic_evidence TO service_role;
CREATE INDEX IF NOT EXISTS diagnostic_evidence_student_session_created_idx
  ON public.diagnostic_evidence(student_id, session_id, created_at DESC);
CREATE INDEX IF NOT EXISTS diagnostic_evidence_subject_capability_created_idx
  ON public.diagnostic_evidence(subject, capability_id, created_at DESC);
CREATE OR REPLACE FUNCTION public.reject_diagnostic_evidence_update()
RETURNS trigger LANGUAGE plpgsql SET search_path = public, pg_temp AS $$
BEGIN RAISE EXCEPTION 'diagnostic_evidence rows cannot be updated'; END;
$$;
DROP TRIGGER IF EXISTS diagnostic_evidence_no_update ON public.diagnostic_evidence;
CREATE TRIGGER diagnostic_evidence_no_update BEFORE UPDATE
  ON public.diagnostic_evidence FOR EACH ROW
  EXECUTE FUNCTION public.reject_diagnostic_evidence_update();
