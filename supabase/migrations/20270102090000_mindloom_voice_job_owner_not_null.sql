-- Enforce the owner invariant after the ownership migration has been applied.
-- Fail with an actionable error before changing the schema if legacy ownerless rows remain.
DO $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM public.voice_generation_jobs
    WHERE user_id IS NULL
  ) THEN
    RAISE EXCEPTION USING
      ERRCODE = '23502',
      MESSAGE = 'Cannot enforce NOT NULL on public.voice_generation_jobs.user_id: existing rows have no owner.';
  END IF;
END
$$;

ALTER TABLE public.voice_generation_jobs
  ALTER COLUMN user_id SET NOT NULL;
