-- V2-0381: stuck-job sweeper. Every 10 minutes: re-send photos left in "queued" (the first dispatch from the app failed or the
-- worker was asleep), put back photos stuck in "running" (worker killed), give up after 3 attempts, and close uploads that never
-- finished. Sends via pg_net to the Modal jobs URL; URL and shared secret come from Vault (names coraldac_jobs_url,
-- coraldac_shared_secret, stored by Rai). Without them the sweeper only does the bookkeeping.
-- (Applied 2026-11-13; pg_net landed in schema public -> security advisor WARN 0014, left as is: moving it needs a confirmed drop.)
create extension if not exists pg_net;
create extension if not exists pg_cron;

alter table public.photos add column if not exists last_dispatch_at timestamptz;

create or replace function public.sweep_jobs() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  url text;
  secret text;
  r record;
  sent int := 0;
begin
  select decrypted_secret into url from vault.decrypted_secrets where name = 'coraldac_jobs_url';
  select decrypted_secret into secret from vault.decrypted_secrets where name = 'coraldac_shared_secret';

  update public.photos set status = 'failed', error = 'Upload not completed.'
   where status = 'uploading' and created_at < now() - interval '1 hour';
  update public.photos set status = case when attempts >= 3 then 'failed'::public.photo_status else 'queued'::public.photo_status end,
         error = case when attempts >= 3 then 'Analysis did not finish after 3 attempts.' else error end
   where status = 'running' and updated_at < now() - interval '15 minutes';
  update public.photos set status = 'failed', error = 'Analysis did not start after 3 attempts.'
   where status = 'queued' and attempts >= 3;

  if url is null or secret is null then
    return jsonb_build_object('sent', 0, 'note', 'jobs URL or secret not in Vault');
  end if;

  for r in
    select id from public.photos
     where status = 'queued' and coalesce(last_dispatch_at, created_at) < now() - interval '5 minutes'
     order by created_at limit 20
  loop
    perform net.http_post(
      url := url,
      body := jsonb_build_object('photo_id', r.id),
      headers := jsonb_build_object('content-type', 'application/json', 'x-coraldac-secret', secret),
      timeout_milliseconds := 15000);
    update public.photos set last_dispatch_at = now() where id = r.id;
    sent := sent + 1;
  end loop;
  return jsonb_build_object('sent', sent);
end $$;

revoke all on function public.sweep_jobs() from public, anon, authenticated;

select cron.schedule('coraldac-sweep', '*/10 * * * *', 'select public.sweep_jobs()');
