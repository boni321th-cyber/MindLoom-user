
-- Remove broad default grants that bypass row-level protections.
REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA public FROM anon, authenticated;

-- Anonymous clients receive no direct table access.
-- Authenticated students can read only their own rows through existing RLS policies.
GRANT SELECT ON TABLE
  public.student_profiles,
  public.learning_sessions,
  public.assessment_attempts,
  public.skill_mastery,
  public.error_patterns,
  public.learning_recommendations
TO authenticated;

-- Profile writes are limited to safe profile fields.
GRANT INSERT (user_id, display_name, grade_level, preferred_language)
  ON TABLE public.student_profiles TO authenticated;
GRANT UPDATE (display_name, grade_level, preferred_language)
  ON TABLE public.student_profiles TO authenticated;

-- Students may create and update only their own learning-session records.
GRANT INSERT (student_id, subject, topic_key, topic_title, level, status)
  ON TABLE public.learning_sessions TO authenticated;
GRANT UPDATE (status, completed_at)
  ON TABLE public.learning_sessions TO authenticated;

-- Students may append only their own activity events; they cannot read or rewrite audit history.
GRANT INSERT (user_id, event_type, subject, resource_key, metadata)
  ON TABLE public.activity_events TO authenticated;

-- Raw assessments, mastery, error patterns, recommendations and admin controls
-- are writable only by trusted server-side service-role workflows.
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO service_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO service_role;

-- Admin-only tables have no client grants at all.
REVOKE ALL PRIVILEGES ON TABLE public.admin_audit_log, public.platform_settings
  FROM anon, authenticated;

-- Fix the per-row auth.uid() evaluation warning and keep ownership enforcement.
DROP POLICY IF EXISTS activity_events_insert_own ON public.activity_events;
CREATE POLICY activity_events_insert_own
  ON public.activity_events
  FOR INSERT
  TO authenticated
  WITH CHECK ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS student_profiles_insert_own ON public.student_profiles;
CREATE POLICY student_profiles_insert_own
  ON public.student_profiles
  FOR INSERT
  TO authenticated
  WITH CHECK ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS learning_sessions_insert_own ON public.learning_sessions;
CREATE POLICY learning_sessions_insert_own
  ON public.learning_sessions
  FOR INSERT
  TO authenticated
  WITH CHECK ((SELECT auth.uid()) = student_id);

DROP POLICY IF EXISTS learning_sessions_update_own ON public.learning_sessions;
CREATE POLICY learning_sessions_update_own
  ON public.learning_sessions
  FOR UPDATE
  TO authenticated
  USING ((SELECT auth.uid()) = student_id)
  WITH CHECK ((SELECT auth.uid()) = student_id);
