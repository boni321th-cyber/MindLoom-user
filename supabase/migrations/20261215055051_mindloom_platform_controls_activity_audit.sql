-- MindLoom platform controls and privacy-minimised activity telemetry.
create table if not exists public.platform_settings (
  setting_key text primary key check (setting_key ~ '^[a-z][a-z0-9_.-]{1,79}$'),
  setting_value jsonb not null,
  description text not null default '',
  updated_at timestamptz not null default now(),
  updated_by uuid references auth.users(id) on delete set null
);

create table if not exists public.activity_events (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  event_type text not null check (event_type in (
    'login','logout','lesson_started','lesson_completed',
    'assessment_started','assessment_submitted','practice_completed',
    'feature_used','error_reported'
  )),
  subject text,
  resource_key text,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  constraint activity_events_metadata_object check (jsonb_typeof(metadata) = 'object'),
  constraint activity_events_metadata_size check (pg_column_size(metadata) <= 4096)
);
create index if not exists activity_events_created_at_idx on public.activity_events(created_at desc);
create index if not exists activity_events_user_created_idx on public.activity_events(user_id, created_at desc);
create index if not exists activity_events_type_created_idx on public.activity_events(event_type, created_at desc);

create table if not exists public.admin_audit_log (
  id bigint generated always as identity primary key,
  admin_user_id uuid references auth.users(id) on delete set null,
  action text not null,
  target_key text not null,
  before_value jsonb,
  after_value jsonb,
  created_at timestamptz not null default now()
);
create index if not exists admin_audit_log_created_at_idx on public.admin_audit_log(created_at desc);

alter table public.platform_settings enable row level security;
alter table public.activity_events enable row level security;
alter table public.admin_audit_log enable row level security;

-- Authenticated students may append only events attributed to their own verified uid.
drop policy if exists activity_events_insert_own on public.activity_events;
create policy activity_events_insert_own on public.activity_events
for insert to authenticated with check (auth.uid() = user_id);
-- No client-side SELECT/UPDATE/DELETE policies: admin reads and settings writes
-- are performed only by the private server using the Supabase secret key.
