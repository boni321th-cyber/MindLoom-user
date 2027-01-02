-- Shared fixed-window rate limiter for the public API (works across serverless instances).
CREATE TABLE IF NOT EXISTS public.api_rate_limits (
  bucket text NOT NULL CHECK (char_length(bucket) BETWEEN 1 AND 200),
  window_seconds integer NOT NULL CHECK (window_seconds BETWEEN 1 AND 604800),
  window_start timestamptz NOT NULL,
  hits integer NOT NULL DEFAULT 0 CHECK (hits >= 0),
  PRIMARY KEY (bucket, window_seconds, window_start)
);
ALTER TABLE public.api_rate_limits ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.api_rate_limits FROM anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.api_rate_limits TO service_role;
CREATE INDEX IF NOT EXISTS api_rate_limits_window_start_idx
  ON public.api_rate_limits(window_start);

CREATE OR REPLACE FUNCTION public.consume_rate_limit(
  p_bucket text, p_window_seconds integer, p_limit integer
) RETURNS jsonb
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = public, pg_temp
AS $$
DECLARE
  v_start timestamptz;
  v_hits integer;
BEGIN
  IF p_bucket IS NULL OR char_length(p_bucket) NOT BETWEEN 1 AND 200
     OR p_window_seconds IS NULL OR p_window_seconds NOT BETWEEN 1 AND 604800
     OR p_limit IS NULL OR p_limit < 1 THEN
    RAISE EXCEPTION 'invalid_rate_limit_arguments';
  END IF;
  v_start := to_timestamp(floor(extract(epoch FROM now()) / p_window_seconds) * p_window_seconds);
  INSERT INTO public.api_rate_limits AS r (bucket, window_seconds, window_start, hits)
  VALUES (p_bucket, p_window_seconds, v_start, 1)
  ON CONFLICT (bucket, window_seconds, window_start)
  DO UPDATE SET hits = r.hits + 1
  RETURNING r.hits INTO v_hits;
  IF random() < 0.02 THEN
    DELETE FROM public.api_rate_limits WHERE window_start < now() - interval '8 days';
  END IF;
  RETURN jsonb_build_object(
    'allowed', v_hits <= p_limit,
    'hits', v_hits,
    'limit', p_limit,
    'retry_after', GREATEST(1, ceil(extract(epoch FROM (v_start + make_interval(secs => p_window_seconds) - now())))::int)
  );
END;
$$;
REVOKE ALL ON FUNCTION public.consume_rate_limit(text,integer,integer)
  FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.consume_rate_limit(text,integer,integer)
  TO service_role;
