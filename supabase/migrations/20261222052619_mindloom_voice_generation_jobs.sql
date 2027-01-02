
create table if not exists public.voice_generation_jobs (
  id uuid primary key,
  status text not null check (status in ('queued', 'processing', 'completed', 'failed')),
  result jsonb,
  error jsonb,
  created_at timestamptz not null default now(),
  expires_at timestamptz not null default (now() + interval '10 minutes'),
  constraint voice_generation_jobs_result_object
    check (result is null or jsonb_typeof(result) = 'object'),
  constraint voice_generation_jobs_error_object
    check (error is null or jsonb_typeof(error) = 'object')
);

create index if not exists voice_generation_jobs_expiry_idx
  on public.voice_generation_jobs (expires_at);

alter table public.voice_generation_jobs enable row level security;
revoke all on table public.voice_generation_jobs from anon, authenticated;
grant all on table public.voice_generation_jobs to service_role;
