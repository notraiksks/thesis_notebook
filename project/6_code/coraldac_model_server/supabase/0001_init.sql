-- CoralDAC database, migration 0001 (V2-0367, 2026-11-12).
-- No curator (V2-0361): uploads count once analysed; sign-in only to upload; the uploader alone corrects a class,
-- assigns a station or deletes their photo. Deletes go through the app's API route (service role) so the R2 objects
-- are removed too. Results (status, detections) are written only by the GPU worker with the service role key, which
-- bypasses RLS. Exact EXIF GPS stays in photo_private (owner only).

-- ---------- types ----------
create type public.photo_status as enum ('uploading', 'queued', 'running', 'done', 'failed');
create type public.health_class as enum ('LC', 'PB', 'DC', 'DCA');
create type public.final_class as enum ('LC', 'PB', 'DC', 'DCA', 'OTHERS');

-- ---------- tables ----------
create table public.stations (
  id         text primary key,
  name       text not null,
  site       text not null,
  depth      text not null check (depth in ('Deep', 'Shallow')),
  depth_m    numeric,
  lat        double precision not null check (lat between -90 and 90),
  lng        double precision not null check (lng between -180 and 180),
  created_at timestamptz not null default now()
);

create table public.model_versions (
  id          text primary key,              -- bundle id (MANIFEST sha prefix)
  detector    text not null,
  filter      text not null,
  classifier  text not null,
  config_hash text,                          -- final_stage2_gray_b20.json config_hash
  active      boolean not null default false,
  created_at  timestamptz not null default now()
);
create unique index model_versions_one_active on public.model_versions (active) where active;

create table public.photos (
  id               text primary key default gen_random_uuid()::text,  -- archive photos keep their file stem
  owner            uuid references auth.users (id) on delete cascade,  -- null for the example archive
  source           text not null default 'upload' check (source in ('archive', 'upload')),
  status           public.photo_status not null default 'uploading',
  station_id       text references public.stations (id) on delete set null,
  lat              double precision check (lat between -90 and 90),   -- shown location (station or manual), not raw EXIF
  lng              double precision check (lng between -180 and 180),
  location_source  text not null default 'none' check (location_source in ('station', 'exif', 'manual', 'none')),
  taken_on         date,
  transect         text,
  quadrat          integer,
  width            integer,
  height           integer,
  camera           text,
  original_key     text,                     -- R2 key, private bucket
  display_key      text,                     -- R2 key, display copy
  thumb_key        text,
  model_version_id text references public.model_versions (id),
  seconds          real,                     -- worker time for this photo
  attempts         integer not null default 0,
  error            text,
  created_at       timestamptz not null default now(),
  updated_at       timestamptz not null default now(),
  done_at          timestamptz
);
create index photos_status_idx on public.photos (status);
create index photos_owner_idx on public.photos (owner);
create index photos_station_idx on public.photos (station_id);

create table public.photo_private (
  photo_id      text primary key references public.photos (id) on delete cascade,
  original_name text,
  sha256        text,
  exif_lat      double precision,
  exif_lng      double precision
);

create table public.detections (
  id            uuid primary key default gen_random_uuid(),
  photo_id      text not null references public.photos (id) on delete cascade,
  label         text not null,               -- "D01", order in the photo
  box_x         real not null,               -- [x, y, w, h] normalised 0..1
  box_y         real not null,
  box_w         real not null,
  box_h         real not null,
  det_conf      real not null,
  filter        text not null check (filter in ('CORAL', 'OTHERS')),
  filter_conf   real not null,
  p_others      real,
  health        public.health_class,         -- null when filter = OTHERS
  health_conf   real,
  p_lc          real,
  p_pb          real,
  p_dc          real,
  p_dca         real,
  mask_fallback boolean not null default false,
  mask          jsonb,                       -- polygon [[x, y], ...] in 0..1
  corrected     public.final_class,          -- uploader's correction
  corrected_at  timestamptz,
  unique (photo_id, label)
);
create index detections_photo_idx on public.detections (photo_id);

-- ---------- triggers ----------
create function public.touch_updated_at() returns trigger
language plpgsql set search_path = '' as $$
begin
  new.updated_at := now();
  return new;
end $$;
create trigger photos_touch before update on public.photos
  for each row execute function public.touch_updated_at();

create function public.stamp_correction() returns trigger
language plpgsql set search_path = '' as $$
begin
  if new.corrected is distinct from old.corrected then
    new.corrected_at := case when new.corrected is null then null else now() end;
  end if;
  return new;
end $$;
create trigger detections_stamp before update on public.detections
  for each row execute function public.stamp_correction();

-- ---------- privileges (column level) ----------
-- Clients (anon, authenticated) read through RLS; the only client writes are the two owner edits below.
revoke all on public.stations, public.model_versions, public.photos, public.photo_private, public.detections
  from anon, authenticated;
grant select on public.stations, public.model_versions, public.photos, public.detections to anon, authenticated;
grant select on public.photo_private to authenticated;
grant update (station_id, lat, lng, location_source) on public.photos to authenticated;
grant update (corrected) on public.detections to authenticated;

-- ---------- row level security ----------
alter table public.stations       enable row level security;
alter table public.model_versions enable row level security;
alter table public.photos         enable row level security;
alter table public.photo_private  enable row level security;
alter table public.detections     enable row level security;

create policy stations_read on public.stations for select to anon, authenticated using (true);
create policy model_versions_read on public.model_versions for select to anon, authenticated using (true);

-- finished photos are public; the owner also sees their own photos in every state
create policy photos_read on public.photos for select to anon, authenticated
  using (status = 'done' or owner = (select auth.uid()));
create policy photos_owner_update on public.photos for update to authenticated
  using (owner = (select auth.uid()) and source = 'upload')
  with check (owner = (select auth.uid()) and source = 'upload');

create policy photo_private_owner_read on public.photo_private for select to authenticated
  using (exists (select 1 from public.photos p
                 where p.id = photo_private.photo_id and p.owner = (select auth.uid())));

create policy detections_read on public.detections for select to anon, authenticated
  using (exists (select 1 from public.photos p
                 where p.id = detections.photo_id
                   and (p.status = 'done' or p.owner = (select auth.uid()))));
create policy detections_owner_correct on public.detections for update to authenticated
  using (exists (select 1 from public.photos p
                 where p.id = detections.photo_id and p.owner = (select auth.uid()) and p.source = 'upload'))
  with check (exists (select 1 from public.photos p
                 where p.id = detections.photo_id and p.owner = (select auth.uid()) and p.source = 'upload'));

-- ---------- realtime ----------
alter publication supabase_realtime add table public.photos, public.detections;

-- ---------- seed: the 6 survey stations (from webapp/CoralDAC/lib/data/demo-archive.json, ids as lib/archive.ts) ----------
insert into public.stations (id, name, site, depth, depth_m, lat, lng) values
  ('coral-garden-d', 'Coral Garden · Deep', 'Coral Garden', 'Deep', 7.5, 13.51937, 120.95555),
  ('coral-garden-s', 'Coral Garden · Shallow', 'Coral Garden', 'Shallow', 4, 13.51937, 120.95555),
  ('giant-clam', 'Giant Clam · Shallow', 'Giant Clam', 'Shallow', 3.5, 13.51382, 120.95979),
  ('harka-piloto-d', 'Harka Piloto · Deep', 'Harka Piloto', 'Deep', 8, 13.43851, 121.21941),
  ('harka-piloto-s', 'Harka Piloto · Shallow', 'Harka Piloto', 'Shallow', 3.5, 13.43857, 121.21936),
  ('sapangan', 'Sapangan · Deep', 'Sapangan', 'Deep', 8, 13.53176, 120.95441);
