-- V2-0474 (Rai, 2026-11-26): Modal is dropped (card declined); the analysis runs in a Colab notebook (webapp/serving/coraldac_worker.py)
-- that takes queued photos from the photos table itself. While it runs it stamps this table every 30 s; CoralDAC opens uploads only
-- while a stamp is fresh (lib/server/jobs.ts), so photos never wait for a worker that is not running.
-- Written and read only with the service role key (worker and Vercel server code): RLS on, no policies, no grants to visitors.
create table public.worker_heartbeat (
  id         text primary key,
  last_seen  timestamptz not null default now(),
  bundle     text,
  device     text
);
alter table public.worker_heartbeat enable row level security;
revoke all on table public.worker_heartbeat from anon, authenticated;
