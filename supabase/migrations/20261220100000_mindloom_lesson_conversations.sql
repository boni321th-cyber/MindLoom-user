-- Persistent, owner-scoped clarification conversations attached to an existing lesson.
-- No guest rows: guest lessons remain session-only in the browser.

CREATE TABLE public.lesson_conversations (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  student_id uuid NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  lesson_session_id uuid NOT NULL REFERENCES public.learning_sessions(id) ON DELETE CASCADE,
  created_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT lesson_conversations_id_student_unique UNIQUE (id, student_id),
  CONSTRAINT lesson_conversations_session_student_unique UNIQUE (lesson_session_id, student_id)
);

CREATE INDEX lesson_conversations_student_created_idx
  ON public.lesson_conversations (student_id, created_at DESC);

CREATE INDEX lesson_conversations_session_owner_idx
  ON public.lesson_conversations (lesson_session_id, student_id);

CREATE TABLE public.lesson_conversation_messages (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  conversation_id uuid NOT NULL,
  student_id uuid NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  role text NOT NULL CHECK (role IN ('user', 'assistant')),
  content text NOT NULL CHECK (char_length(content) BETWEEN 1 AND 12000),
  context jsonb,
  lesson_content jsonb,
  client_message_id uuid,
  reply_to_message_id uuid,
  created_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT lesson_conversation_messages_owner_fk
    FOREIGN KEY (conversation_id, student_id)
    REFERENCES public.lesson_conversations(id, student_id) ON DELETE CASCADE,
  CONSTRAINT lesson_conversation_messages_scope_unique
    UNIQUE (id, conversation_id, student_id),
  CONSTRAINT lesson_conversation_messages_reply_scope_fk
    FOREIGN KEY (reply_to_message_id, conversation_id, student_id)
    REFERENCES public.lesson_conversation_messages(id, conversation_id, student_id) ON DELETE CASCADE,
  CONSTRAINT lesson_conversation_messages_context_size_check
    CHECK (context IS NULL OR pg_column_size(context) <= 12000),
  CONSTRAINT lesson_conversation_messages_lesson_size_check
    CHECK (lesson_content IS NULL OR
      (jsonb_typeof(lesson_content) = 'object' AND pg_column_size(lesson_content) <= 262144)),
  CONSTRAINT lesson_conversation_messages_role_payload_check
    CHECK (
      (role = 'user' AND lesson_content IS NULL AND reply_to_message_id IS NULL
        AND client_message_id IS NOT NULL)
      OR
      (role = 'assistant' AND context IS NULL AND client_message_id IS NULL
        AND reply_to_message_id IS NOT NULL)
    )
);

CREATE INDEX lesson_conversation_messages_order_idx
  ON public.lesson_conversation_messages (conversation_id, created_at, id);

CREATE INDEX lesson_conversation_messages_student_idx
  ON public.lesson_conversation_messages (student_id, created_at DESC);

CREATE UNIQUE INDEX lesson_conversation_messages_client_id_unique
  ON public.lesson_conversation_messages (conversation_id, client_message_id)
  WHERE client_message_id IS NOT NULL;

CREATE UNIQUE INDEX lesson_conversation_messages_reply_unique
  ON public.lesson_conversation_messages (reply_to_message_id)
  WHERE reply_to_message_id IS NOT NULL;

ALTER TABLE public.lesson_conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.lesson_conversation_messages ENABLE ROW LEVEL SECURITY;

REVOKE ALL PRIVILEGES ON TABLE
  public.lesson_conversations,
  public.lesson_conversation_messages
FROM anon, authenticated;

GRANT SELECT, INSERT ON TABLE public.lesson_conversations TO authenticated;
GRANT SELECT, INSERT ON TABLE public.lesson_conversation_messages TO authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE
  public.lesson_conversations,
  public.lesson_conversation_messages
TO service_role;

CREATE SCHEMA IF NOT EXISTS private;

CREATE OR REPLACE FUNCTION private.owns_lesson_session(p_session_id uuid)
RETURNS boolean
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = ''
AS $
  SELECT EXISTS (
    SELECT 1
    FROM public.learning_sessions s
    WHERE s.id = p_session_id
      AND s.student_id = (SELECT auth.uid())
  );
$;

REVOKE ALL ON FUNCTION private.owns_lesson_session(uuid) FROM PUBLIC, anon, authenticated;
GRANT USAGE ON SCHEMA private TO authenticated;
GRANT EXECUTE ON FUNCTION private.owns_lesson_session(uuid) TO authenticated;

CREATE POLICY lesson_conversations_select_own
  ON public.lesson_conversations FOR SELECT TO authenticated
  USING ((SELECT auth.uid()) = student_id);

CREATE POLICY lesson_conversations_insert_own
  ON public.lesson_conversations FOR INSERT TO authenticated
  WITH CHECK (
    (SELECT auth.uid()) = student_id
    AND (SELECT private.owns_lesson_session(lesson_session_id))
  );

CREATE POLICY lesson_messages_select_own
  ON public.lesson_conversation_messages FOR SELECT TO authenticated
  USING ((SELECT auth.uid()) = student_id);

CREATE POLICY lesson_messages_insert_own
  ON public.lesson_conversation_messages FOR INSERT TO authenticated
  WITH CHECK (
    (SELECT auth.uid()) = student_id
    AND role = 'user'
    AND reply_to_message_id IS NULL
    AND EXISTS (
      SELECT 1 FROM public.lesson_conversations c
      WHERE c.id = conversation_id AND c.student_id = (SELECT auth.uid())
    )
  );

COMMENT ON TABLE public.lesson_conversations IS
  'Authenticated student clarification threads attached to one owned learning session.';
COMMENT ON TABLE public.lesson_conversation_messages IS
  'Bounded user/assistant turns; assistant turns may retain the generated teaching board JSON.';
