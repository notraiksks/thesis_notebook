-- V2-0480 (Rai: "optimize our web app", 2026-11-26): every photo's class counts are stored on the photo row and kept current by
-- triggers on detections, so photo_summaries no longer counts 41,798 detections (each checked by RLS) on every request.
-- Why: the view took ~160 ms warm as anon and sometimes passed anon's 3 s statement_timeout on the free instance ("canceling
-- statement due to statement timeout", 12 times on 2026-11-26) -> HTTP 500 -> the app showed "Could not load" / "Photo not found".
-- Counting rule unchanged (0003): the uploader's correction first, else OTHERS when the filter said OTHERS or there is no health.

alter table public.photos
  add column n_lc integer not null default 0,
  add column n_pb integer not null default 0,
  add column n_dc integer not null default 0,
  add column n_dca integer not null default 0,
  add column n_others integer not null default 0,
  add column n_detections integer not null default 0;

create or replace function public.refresh_photo_counts(ids text[]) returns void
language sql security definer set search_path = '' as $$
  update public.photos p
     set n_lc = c.lc, n_pb = c.pb, n_dc = c.dc, n_dca = c.dca, n_others = c.others, n_detections = c.n
    from (
      select i.id,
             count(f.k) as n,
             count(*) filter (where f.k = 'LC') as lc, count(*) filter (where f.k = 'PB') as pb,
             count(*) filter (where f.k = 'DC') as dc, count(*) filter (where f.k = 'DCA') as dca,
             count(*) filter (where f.k = 'OTHERS') as others
        from unnest(ids) as i(id)
        left join lateral (
          select coalesce(d.corrected::text,
                          case when d.filter = 'OTHERS' or d.health is null then 'OTHERS' else d.health::text end) as k
            from public.detections d where d.photo_id = i.id) f on true
       group by i.id
    ) c
   where p.id = c.id
     and (p.n_lc, p.n_pb, p.n_dc, p.n_dca, p.n_others, p.n_detections) is distinct from (c.lc, c.pb, c.dc, c.dca, c.others, c.n);
$$;
revoke all on function public.refresh_photo_counts(text[]) from public, anon, authenticated;

-- statement-level triggers: the worker inserts a photo's 40 colonies in one statement -> one recount for that photo
create or replace function public.detections_counts_ins() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  perform public.refresh_photo_counts(array(select distinct photo_id from new_rows));
  return null;
end $$;
create or replace function public.detections_counts_del() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  perform public.refresh_photo_counts(array(select distinct photo_id from old_rows));
  return null;
end $$;
create or replace function public.detections_counts_upd() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  perform public.refresh_photo_counts(array(select photo_id from new_rows union select photo_id from old_rows));
  return null;
end $$;
revoke all on function public.detections_counts_ins(), public.detections_counts_del(), public.detections_counts_upd()
  from public, anon, authenticated;

create trigger detections_counts_ins after insert on public.detections
  referencing new table as new_rows for each statement execute function public.detections_counts_ins();
create trigger detections_counts_del after delete on public.detections
  referencing old table as old_rows for each statement execute function public.detections_counts_del();
create trigger detections_counts_upd after update on public.detections
  referencing old table as old_rows new table as new_rows for each statement execute function public.detections_counts_upd();

-- fill in the existing photos
select public.refresh_photo_counts(array(select id from public.photos));

-- same columns, names and types as before (0006), now read from the photo row
create or replace view public.photo_summaries with (security_invoker = true) as
select p.id, p.owner, p.source, p.status, p.station_id, p.lat, p.lng, p.location_source, p.taken_on, p.transect, p.quadrat,
       p.width, p.height, p.camera, p.model_version_id, p.error, p.created_at, p.done_at,
       pp.original_name,
       p.n_lc::bigint as n_lc, p.n_pb::bigint as n_pb, p.n_dc::bigint as n_dc, p.n_dca::bigint as n_dca,
       p.n_others::bigint as n_others, p.n_detections::bigint as n_detections,
       p.analysed_region
from public.photos p
left join public.photo_private pp on pp.photo_id = p.id;
