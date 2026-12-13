-- V2-0471 (Rai, 2026-11-18): the part of each photo the models checked, so CoralDAC can shade the parts that were cut off.
-- [x0, y0, x1, y1] in 0..1 of the uploaded photo, written by the GPU worker (modal_app.py); null for photos analysed before this.
-- Apply BEFORE deploying the new worker: the worker writes this column and the photo would fail without it.
alter table public.photos add column analysed_region jsonb;

-- photo_summaries lists its columns, so the new one is added at the end (create or replace keeps the existing columns)
create or replace view public.photo_summaries with (security_invoker = true) as
select p.id, p.owner, p.source, p.status, p.station_id, p.lat, p.lng, p.location_source, p.taken_on, p.transect, p.quadrat,
       p.width, p.height, p.camera, p.model_version_id, p.error, p.created_at, p.done_at,
       pp.original_name,
       coalesce(c.lc, 0) as n_lc, coalesce(c.pb, 0) as n_pb, coalesce(c.dc, 0) as n_dc, coalesce(c.dca, 0) as n_dca,
       coalesce(c.others, 0) as n_others, coalesce(c.n, 0) as n_detections,
       p.analysed_region
from public.photos p
left join public.photo_private pp on pp.photo_id = p.id
left join lateral (
  select count(*) as n,
         count(*) filter (where k = 'LC') as lc, count(*) filter (where k = 'PB') as pb,
         count(*) filter (where k = 'DC') as dc, count(*) filter (where k = 'DCA') as dca,
         count(*) filter (where k = 'OTHERS') as others
  from (select coalesce(d.corrected::text,
                        case when d.filter = 'OTHERS' or d.health is null then 'OTHERS' else d.health::text end) as k
        from public.detections d where d.photo_id = p.id) f
) c on true;
