create schema if not exists private;
revoke all on schema private from public, anon, authenticated;
grant usage on schema private to service_role;

create table if not exists private.api_rate_limits (
  bucket text not null,
  window_seconds integer not null check (window_seconds between 1 and 86400),
  window_start timestamptz not null,
  request_count integer not null check (request_count >= 1),
  primary key (bucket, window_seconds)
);
alter table private.api_rate_limits enable row level security;
revoke all on table private.api_rate_limits from public, anon, authenticated;
grant select, insert, update, delete on table private.api_rate_limits to service_role;

create or replace function public.consume_rate_limit(
  p_bucket text,
  p_window_seconds integer,
  p_limit integer
)
returns jsonb
language plpgsql
set search_path = pg_catalog, pg_temp
as $function$
declare
  v_window_start timestamptz;
  v_count integer;
  v_retry_after integer;
begin
  if p_bucket is null or length(p_bucket) < 1 or length(p_bucket) > 200
     or p_window_seconds is null or p_window_seconds < 1 or p_window_seconds > 86400
     or p_limit is null or p_limit < 1 or p_limit > 1000000 then
    raise exception 'Invalid rate limit arguments' using errcode = '22023';
  end if;

  v_window_start := to_timestamp(
    floor(extract(epoch from statement_timestamp()) / p_window_seconds) * p_window_seconds
  );

  insert into private.api_rate_limits as current_limit
    (bucket, window_seconds, window_start, request_count)
  values (p_bucket, p_window_seconds, v_window_start, 1)
  on conflict (bucket, window_seconds) do update
    set window_start = excluded.window_start,
        request_count = case
          when current_limit.window_start = excluded.window_start
            then current_limit.request_count + 1
          else 1
        end
  returning request_count into v_count;

  if v_count <= p_limit then
    return jsonb_build_object('allowed', true, 'retry_after', 0);
  end if;

  v_retry_after := greatest(
    1,
    ceil(extract(epoch from
      (v_window_start + make_interval(secs => p_window_seconds) - clock_timestamp())
    ))::integer
  );
  return jsonb_build_object('allowed', false, 'retry_after', v_retry_after);
end;
$function$;

revoke all on function public.consume_rate_limit(text, integer, integer) from public, anon, authenticated;
grant execute on function public.consume_rate_limit(text, integer, integer) to service_role;
