-- Durable, owner-scoped generation leases prevent duplicate provider work for one learner message.
-- The completion RPC verifies the current fencing token and persists the assistant reply atomically.

CREATE TABLE public.lesson_generation_claims (
  user_message_id uuid PRIMARY KEY,
  conversation_id uuid NOT NULL,
  student_id uuid NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  claim_token uuid NOT NULL,
  status text NOT NULL CHECK (status IN ('active', 'completed')),
  lease_expires_at timestamptz NOT NULL,
  attempts integer NOT NULL DEFAULT 1 CHECK (attempts > 0),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT lesson_generation_claims_message_owner_fk
    FOREIGN KEY (user_message_id, conversation_id, student_id)
    REFERENCES public.lesson_conversation_messages(id, conversation_id, student_id)
    ON DELETE CASCADE
);

ALTER TABLE public.lesson_generation_claims ENABLE ROW LEVEL SECURITY;
REVOKE ALL PRIVILEGES ON TABLE public.lesson_generation_claims FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE public.lesson_generation_claims TO service_role;

CREATE OR REPLACE FUNCTION public.claim_lesson_conversation_generation(
  p_user_message_id uuid,
  p_lease_seconds integer DEFAULT 180
) RETURNS jsonb
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
  v_student_id uuid := auth.uid();
  v_message public.lesson_conversation_messages%ROWTYPE;
  v_claim public.lesson_generation_claims%ROWTYPE;
  v_token uuid;
  v_retry integer;
BEGIN
  IF v_student_id IS NULL THEN
    RAISE EXCEPTION 'authentication_required' USING ERRCODE = '28000';
  END IF;
  IF p_user_message_id IS NULL OR p_lease_seconds IS NULL OR p_lease_seconds NOT BETWEEN 30 AND 300 THEN
    RAISE EXCEPTION 'invalid_generation_claim' USING ERRCODE = '22023';
  END IF;

  PERFORM pg_advisory_xact_lock(
    hashtextextended('mindloom-generation:' || p_user_message_id::text, 0)
  );

  SELECT * INTO v_message
  FROM public.lesson_conversation_messages m
  WHERE m.id = p_user_message_id
    AND m.student_id = v_student_id
    AND m.role = 'user'
  FOR UPDATE;

  IF NOT FOUND THEN
    RAISE EXCEPTION 'message_not_found' USING ERRCODE = '42501';
  END IF;

  SELECT * INTO v_claim
  FROM public.lesson_generation_claims c
  WHERE c.user_message_id = p_user_message_id
    AND c.student_id = v_student_id
  FOR UPDATE;

  IF NOT FOUND THEN
    v_token := gen_random_uuid();
    INSERT INTO public.lesson_generation_claims (
      user_message_id, conversation_id, student_id, claim_token,
      status, lease_expires_at
    ) VALUES (
      p_user_message_id, v_message.conversation_id, v_student_id, v_token,
      'active', clock_timestamp() + make_interval(secs => p_lease_seconds)
    );
    RETURN jsonb_build_object(
      'status', 'acquired', 'claim_token', v_token,
      'lease_seconds', p_lease_seconds, 'attempt', 1
    );
  END IF;

  IF v_claim.status = 'completed' THEN
    RETURN jsonb_build_object('status', 'completed');
  END IF;

  IF v_claim.lease_expires_at > clock_timestamp() THEN
    v_retry := greatest(1, ceil(extract(epoch FROM
      (v_claim.lease_expires_at - clock_timestamp())))::integer);
    RETURN jsonb_build_object('status', 'busy', 'retry_after_seconds', least(v_retry, 10));
  END IF;

  v_token := gen_random_uuid();
  UPDATE public.lesson_generation_claims
  SET claim_token = v_token,
      lease_expires_at = clock_timestamp() + make_interval(secs => p_lease_seconds),
      attempts = attempts + 1,
      updated_at = clock_timestamp()
  WHERE user_message_id = p_user_message_id
    AND student_id = v_student_id;

  RETURN jsonb_build_object(
    'status', 'acquired', 'claim_token', v_token,
    'lease_seconds', p_lease_seconds, 'attempt', v_claim.attempts + 1
  );
END;
$$;

CREATE OR REPLACE FUNCTION public.renew_lesson_conversation_generation(
  p_user_message_id uuid,
  p_claim_token uuid,
  p_lease_seconds integer DEFAULT 180
) RETURNS jsonb
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $
DECLARE
  v_student_id uuid := auth.uid();
  v_renewed integer;
BEGIN
  IF v_student_id IS NULL THEN
    RAISE EXCEPTION 'authentication_required' USING ERRCODE = '28000';
  END IF;
  IF p_user_message_id IS NULL OR p_claim_token IS NULL
     OR p_lease_seconds IS NULL OR p_lease_seconds NOT BETWEEN 30 AND 300 THEN
    RAISE EXCEPTION 'invalid_generation_claim' USING ERRCODE = '22023';
  END IF;

  PERFORM pg_advisory_xact_lock(
    hashtextextended('mindloom-generation:' || p_user_message_id::text, 0)
  );

  UPDATE public.lesson_generation_claims
  SET lease_expires_at = clock_timestamp() + make_interval(secs => p_lease_seconds),
      updated_at = clock_timestamp()
  WHERE user_message_id = p_user_message_id
    AND student_id = v_student_id
    AND claim_token = p_claim_token
    AND status = 'active'
    AND lease_expires_at > clock_timestamp();

  GET DIAGNOSTICS v_renewed = ROW_COUNT;
  RETURN jsonb_build_object('renewed', v_renewed = 1);
END;
$;

CREATE OR REPLACE FUNCTION public.complete_lesson_conversation_generation(
  p_user_message_id uuid,
  p_claim_token uuid,
  p_content text,
  p_lesson_content jsonb
) RETURNS jsonb
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
  v_student_id uuid := auth.uid();
  v_message public.lesson_conversation_messages%ROWTYPE;
  v_claim public.lesson_generation_claims%ROWTYPE;
  v_assistant public.lesson_conversation_messages%ROWTYPE;
BEGIN
  IF v_student_id IS NULL THEN
    RAISE EXCEPTION 'authentication_required' USING ERRCODE = '28000';
  END IF;
  IF p_user_message_id IS NULL OR p_claim_token IS NULL
     OR p_content IS NULL OR char_length(btrim(p_content)) NOT BETWEEN 1 AND 12000
     OR p_lesson_content IS NULL OR jsonb_typeof(p_lesson_content) <> 'object'
     OR pg_column_size(p_lesson_content) > 262144 THEN
    RAISE EXCEPTION 'invalid_generation_result' USING ERRCODE = '22023';
  END IF;

  PERFORM pg_advisory_xact_lock(
    hashtextextended('mindloom-generation:' || p_user_message_id::text, 0)
  );

  SELECT * INTO v_message
  FROM public.lesson_conversation_messages m
  WHERE m.id = p_user_message_id
    AND m.student_id = v_student_id
    AND m.role = 'user'
  FOR UPDATE;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'message_not_found' USING ERRCODE = '42501';
  END IF;

  SELECT * INTO v_claim
  FROM public.lesson_generation_claims c
  WHERE c.user_message_id = p_user_message_id
    AND c.student_id = v_student_id
  FOR UPDATE;

  IF NOT FOUND OR v_claim.claim_token IS DISTINCT FROM p_claim_token
     OR v_claim.status <> 'active'
     OR v_claim.lease_expires_at <= clock_timestamp() THEN
    RETURN jsonb_build_object('status', 'stale_claim');
  END IF;

  SELECT * INTO v_assistant
  FROM public.lesson_conversation_messages m
  WHERE m.reply_to_message_id = p_user_message_id
    AND m.student_id = v_student_id
    AND m.role = 'assistant'
  LIMIT 1;

  IF NOT FOUND THEN
    INSERT INTO public.lesson_conversation_messages (
      conversation_id, student_id, role, content, lesson_content, reply_to_message_id
    ) VALUES (
      v_message.conversation_id, v_student_id, 'assistant', btrim(p_content),
      p_lesson_content, p_user_message_id
    )
    RETURNING * INTO v_assistant;
  END IF;

  UPDATE public.lesson_generation_claims
  SET status = 'completed',
      lease_expires_at = clock_timestamp(),
      updated_at = clock_timestamp()
  WHERE user_message_id = p_user_message_id
    AND student_id = v_student_id
    AND claim_token = p_claim_token;

  RETURN jsonb_build_object(
    'status', 'completed', 'assistant_message', to_jsonb(v_assistant)
  );
END;
$$;

CREATE OR REPLACE FUNCTION public.release_lesson_conversation_generation(
  p_user_message_id uuid,
  p_claim_token uuid
) RETURNS jsonb
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
  v_student_id uuid := auth.uid();
  v_released integer;
BEGIN
  IF v_student_id IS NULL THEN
    RAISE EXCEPTION 'authentication_required' USING ERRCODE = '28000';
  END IF;
  IF p_user_message_id IS NULL OR p_claim_token IS NULL THEN
    RAISE EXCEPTION 'invalid_generation_claim' USING ERRCODE = '22023';
  END IF;

  PERFORM pg_advisory_xact_lock(
    hashtextextended('mindloom-generation:' || p_user_message_id::text, 0)
  );

  UPDATE public.lesson_generation_claims
  SET lease_expires_at = clock_timestamp(),
      updated_at = clock_timestamp()
  WHERE user_message_id = p_user_message_id
    AND student_id = v_student_id
    AND claim_token = p_claim_token
    AND status = 'active';

  GET DIAGNOSTICS v_released = ROW_COUNT;
  RETURN jsonb_build_object('released', v_released = 1);
END;
$$;

REVOKE ALL ON FUNCTION public.claim_lesson_conversation_generation(uuid, integer)
  FROM PUBLIC, anon, authenticated;
REVOKE ALL ON FUNCTION public.renew_lesson_conversation_generation(uuid, uuid, integer)
  FROM PUBLIC, anon, authenticated;
REVOKE ALL ON FUNCTION public.complete_lesson_conversation_generation(uuid, uuid, text, jsonb)
  FROM PUBLIC, anon, authenticated;
REVOKE ALL ON FUNCTION public.release_lesson_conversation_generation(uuid, uuid)
  FROM PUBLIC, anon, authenticated;

GRANT EXECUTE ON FUNCTION public.claim_lesson_conversation_generation(uuid, integer)
  TO authenticated;
GRANT EXECUTE ON FUNCTION public.renew_lesson_conversation_generation(uuid, uuid, integer)
  TO authenticated;
GRANT EXECUTE ON FUNCTION public.complete_lesson_conversation_generation(uuid, uuid, text, jsonb)
  TO authenticated;
GRANT EXECUTE ON FUNCTION public.release_lesson_conversation_generation(uuid, uuid)
  TO authenticated;

COMMENT ON TABLE public.lesson_generation_claims IS
  'Owner-scoped expiring leases and fencing tokens for one AI generation per learner message.';
COMMENT ON FUNCTION public.complete_lesson_conversation_generation(uuid, uuid, text, jsonb) IS
  'Persists one assistant board and completes its generation claim atomically only for the current unexpired fencing token.';
