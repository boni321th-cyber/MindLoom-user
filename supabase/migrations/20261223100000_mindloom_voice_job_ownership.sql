-- Bind every newly-created voice job to its verified Supabase Auth owner.
-- Existing rows intentionally remain NULL and are inaccessible through the owner-filtered API.
alter table public.voice_generation_jobs
  add column if not exists user_id uuid references auth.users(id) on delete cascade;

create index if not exists voice_generation_jobs_owner_expiry_idx
  on public.voice_generation_jobs (user_id, expires_at);
