-- Make a learner message's quota debit and idempotent insert one transaction.
-- The advisory lock serializes concurrent retries with the same conversation/message key.
CREATE OR REPLACE FUNCTION public.submit_lesson_conversation_message(
  p_conversation_id uuid,
  p_client_message_id uuid,
  p_content text,
  p_context jsonb DEFAULT NULL
) RETURNS jsonb
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
  v_user_id uuid := auth.uid();
  v_existing public.lesson_conversation_messages%ROWTYPE;
  v_message public.lesson_conversation_messages%ROWTYPE;
  v_quota jsonb;
BEGIN
  IF v_user_id IS NULL THEN
    RAISE EXCEPTION 'authentication_required' USING ERRCODE = '28000';
  END IF;
  IF p_conversation_id IS NULL OR p_client_message_id IS NULL
     OR p_content IS NULL OR char_length(btrim(p_content)) NOT BETWEEN 1 AND 3000
     OR (p_context IS NOT NULL AND
         (jsonb_typeof(p_context) <> 'object' OR pg_column_size(p_context) > 12000)) THEN
    RAISE EXCEPTION 'invalid_lesson_message' USING ERRCODE = '22023';
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM public.lesson_conversations c
    WHERE c.id = p_conversation_id AND c.student_id = v_user_id
  ) THEN
    RAISE EXCEPTION 'conversation_not_found' USING ERRCODE = '42501';
  END IF;

  PERFORM pg_advisory_xact_lock(
    hashtextextended(p_conversation_id::text || ':' || p_client_message_id::text, 0)
  );

  SELECT * INTO v_existing
  FROM public.lesson_conversation_messages m
  WHERE m.conversation_id = p_conversation_id
    AND m.student_id = v_user_id
    AND m.client_message_id = p_client_message_id
    AND m.role = 'user'
  LIMIT 1;

  IF FOUND THEN
    IF v_existing.content IS DISTINCT FROM btrim(p_content)
       OR v_existing.context IS DISTINCT FROM p_context THEN
      RETURN jsonb_build_object('status', 'conflict');
    END IF;
    RETURN jsonb_build_object(
      'status', 'replayed',
      'message', to_jsonb(v_existing)
    );
  END IF;

  -- This RPC locks and increments both UTC counters. If the insert below fails,
  -- PostgreSQL rolls back the quota increment with the same transaction.
  v_quota := public.consume_mindloom_free_tier_quota('lessons', true);
  IF NOT coalesce((v_quota ->> 'allowed')::boolean, false) THEN
    RETURN jsonb_build_object('status', 'quota_denied', 'quota', v_quota);
  END IF;

  INSERT INTO public.lesson_conversation_messages (
    conversation_id, student_id, role, content, context, client_message_id
  ) VALUES (
    p_conversation_id, v_user_id, 'user', btrim(p_content), p_context, p_client_message_id
  )
  RETURNING * INTO v_message;

  RETURN jsonb_build_object(
    'status', 'inserted',
    'message', to_jsonb(v_message),
    'quota', v_quota
  );
END;
$$;

REVOKE ALL ON FUNCTION public.submit_lesson_conversation_message(uuid, uuid, text, jsonb)
  FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.submit_lesson_conversation_message(uuid, uuid, text, jsonb)
  TO authenticated;

COMMENT ON FUNCTION public.submit_lesson_conversation_message(uuid, uuid, text, jsonb) IS
  'Atomically serializes client message retries, consumes the authenticated lesson quota, and inserts one learner message.';
