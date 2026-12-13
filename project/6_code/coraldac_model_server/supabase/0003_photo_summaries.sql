-- V2-0381 (speed): one row per photo with its class tally, so lists, the map and the stations load without every colony.
-- security_invoker: the view runs as the visitor, so the RLS of photos / detections / photo_private applies unchanged.
-- Final class = the uploader's correction, else OTHERS when the filter rejected it (or no health class), else the model's class.
create view public.photo_summaries with (security_invoker = true) as
select p.id, p.owner, p.source, p.status, p.station_id, p.lat, p.lng, p.location_source, p.taken_on, p.transect, p.quadrat,
       p.width, p.height, p.camera, p.model_version_id, p.error, p.created_at, p.done_at,
       pp.original_name,
       coalesce(c.lc, 0) as n_lc, coalesce(c.pb, 0) as n_pb, coalesce(c.dc, 0) as n_dc, coalesce(c.dca, 0) as n_dca,
       coalesce(c.others, 0) as n_others, coalesce(c.n, 0) as n_detections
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

grant select on public.photo_summaries to anon, authenticated;
