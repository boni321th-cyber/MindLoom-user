begin;

select plan(31);

select has_table('public', 'lesson_conversations',
  'lesson conversation table exists');
select has_table('public', 'lesson_conversation_messages',
  'lesson conversation message table exists');

select ok(
  (select c.relrowsecurity from pg_class c
   join pg_namespace n on n.oid = c.relnamespace
   where n.nspname = 'public' and c.relname = 'lesson_conversations'),
  'conversation table has row-level security enabled'
);
select ok(
  (select c.relrowsecurity from pg_class c
   join pg_namespace n on n.oid = c.relnamespace
   where n.nspname = 'public' and c.relname = 'lesson_conversation_messages'),
  'message table has row-level security enabled'
);

select ok(not has_table_privilege('anon', 'public.lesson_conversations', 'SELECT'),
  'anonymous role cannot read conversations');
select ok(not has_table_privilege('anon', 'public.lesson_conversation_messages', 'INSERT'),
  'anonymous role cannot insert messages');
select ok(has_table_privilege('authenticated', 'public.lesson_conversation_messages', 'SELECT'),
  'authenticated role can read its RLS-filtered messages');
select ok(has_table_privilege('authenticated', 'public.lesson_conversation_messages', 'INSERT'),
  'authenticated role can submit learner messages');
select ok(not has_table_privilege('authenticated', 'public.lesson_conversation_messages', 'UPDATE'),
  'authenticated role cannot rewrite conversation messages');
select ok(not has_table_privilege('authenticated', 'public.lesson_conversation_messages', 'DELETE'),
  'authenticated role cannot delete conversation messages');

select ok(exists (
  select 1 from pg_policies
  where schemaname = 'public'
    and tablename = 'lesson_conversation_messages'
    and policyname = 'lesson_messages_insert_own'
    and position('role = ''user''' in coalesce(with_check, '')) > 0
), 'client insert policy permits learner messages only');

select ok(exists (
  select 1 from pg_policies
  where schemaname = 'public'
    and tablename = 'lesson_conversations'
    and policyname = 'lesson_conversations_insert_own'
    and position('owns_lesson_session' in coalesce(with_check, '')) > 0
), 'conversation creation policy delegates to the owner-check function');

select ok(exists (
  select 1 from pg_proc p
  join pg_namespace n on n.oid = p.pronamespace
  where n.nspname = 'private' and p.proname = 'owns_lesson_session'
    and p.prosecdef
    and coalesce(array_to_string(p.proconfig, ','), '') like '%search_path=%'
), 'cross-table owner check is a pinned security-definer function');

select ok(exists (
  select 1 from pg_indexes
  where schemaname = 'public'
    and indexname = 'lesson_conversation_messages_order_idx'
), 'messages have a stable conversation-order index');

select ok(exists (
  select 1 from pg_indexes
  where schemaname = 'public'
    and indexname = 'lesson_conversation_messages_client_id_unique'
), 'client message IDs have a unique replay guard');

select ok(exists (
  select 1 from pg_constraint
  where conrelid = 'public.lesson_conversations'::regclass
    and conname = 'lesson_conversations_session_student_unique'
), 'a lesson owner can have only one persistent clarification thread per lesson');


select ok(exists (
  select 1 from pg_proc p
  join pg_namespace n on n.oid = p.pronamespace
  where n.nspname = 'public'
    and p.proname = 'submit_lesson_conversation_message'
    and p.prosecdef
    and coalesce(array_to_string(p.proconfig, ','), '') like '%search_path=%'
), 'atomic message submission is a pinned security-definer function');

select ok(not has_function_privilege(
  'anon',
  'public.submit_lesson_conversation_message(uuid,uuid,text,jsonb)',
  'EXECUTE'
), 'anonymous role cannot invoke atomic message submission');

select ok(has_function_privilege(
  'authenticated',
  'public.submit_lesson_conversation_message(uuid,uuid,text,jsonb)',
  'EXECUTE'
), 'authenticated role can invoke atomic message submission');

select ok(exists (
  select 1 from pg_proc p
  join pg_namespace n on n.oid = p.pronamespace
  where n.nspname = 'public'
    and p.proname = 'submit_lesson_conversation_message'
    and pg_get_functiondef(p.oid) like '%pg_advisory_xact_lock%'
    and pg_get_functiondef(p.oid) like '%consume_mindloom_free_tier_quota%'
), 'submission serializes retries and consumes quota inside the database transaction');


select has_table('public', 'lesson_generation_claims',
  'durable generation lease table exists');

select ok(
  (select c.relrowsecurity from pg_class c
   join pg_namespace n on n.oid = c.relnamespace
   where n.nspname = 'public' and c.relname = 'lesson_generation_claims'),
  'generation lease table has row-level security enabled'
);

select ok(not has_table_privilege(
  'authenticated', 'public.lesson_generation_claims', 'SELECT'
), 'clients cannot inspect private generation lease tokens');

select ok(not has_function_privilege(
  'anon',
  'public.claim_lesson_conversation_generation(uuid,integer)',
  'EXECUTE'
), 'anonymous role cannot acquire generation leases');

select ok(has_function_privilege(
  'authenticated',
  'public.claim_lesson_conversation_generation(uuid,integer)',
  'EXECUTE'
), 'authenticated role can acquire its own generation lease');

select ok(exists (
  select 1 from pg_proc p
  join pg_namespace n on n.oid = p.pronamespace
  where n.nspname = 'public'
    and p.proname = 'claim_lesson_conversation_generation'
    and p.prosecdef
    and coalesce(array_to_string(p.proconfig, ','), '') like '%search_path=%'
    and pg_get_functiondef(p.oid) like '%pg_advisory_xact_lock%'
    and pg_get_functiondef(p.oid) like '%lease_expires_at%'
), 'generation claim uses a pinned security-definer function with serialized expiring leases');

select ok(exists (
  select 1 from pg_proc p
  join pg_namespace n on n.oid = p.pronamespace
  where n.nspname = 'public'
    and p.proname = 'complete_lesson_conversation_generation'
    and p.prosecdef
    and coalesce(array_to_string(p.proconfig, ','), '') like '%search_path=%'
    and pg_get_functiondef(p.oid) like '%claim_token%'
    and pg_get_functiondef(p.oid) like '%INSERT INTO public.lesson_conversation_messages%'
), 'completion verifies its fencing token and persists the assistant reply in one transaction');

select ok(exists (
  select 1 from pg_proc p
  join pg_namespace n on n.oid = p.pronamespace
  where n.nspname = 'public'
    and p.proname = 'renew_lesson_conversation_generation'
    and p.prosecdef
    and coalesce(array_to_string(p.proconfig, ','), '') like '%search_path=%'
    and pg_get_functiondef(p.oid) like '%lease_expires_at >%'
), 'lease renewal is fenced and cannot revive an expired or superseded claim');

select ok(has_function_privilege(
  'authenticated',
  'public.renew_lesson_conversation_generation(uuid,uuid,integer)',
  'EXECUTE'
), 'authenticated role can renew its own live generation lease');

select ok(has_function_privilege(
  'authenticated',
  'public.complete_lesson_conversation_generation(uuid,uuid,text,jsonb)',
  'EXECUTE'
), 'authenticated role can complete only through the owner-checked RPC');

select ok(has_function_privilege(
  'authenticated',
  'public.release_lesson_conversation_generation(uuid,uuid)',
  'EXECUTE'
), 'authenticated role can release its own failed generation claim');

select * from finish();
rollback;
