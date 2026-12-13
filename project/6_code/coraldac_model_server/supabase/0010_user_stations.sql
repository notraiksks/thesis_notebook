-- V2-0481 (Rai, 2026-11-26): signed-in users can create a monitoring station when their photos are not within 1 km of one
-- (choices: any signed-in user creates; only the creator renames / changes the depth, and deletes it only while it has no photos;
-- the creator gives a name and a depth in metres). The 6 survey stations (created_by null) stay read-only.
-- Clients may write only name, depth_m, lat, lng (insert) and name, depth_m (update); site and Deep/Shallow are set by the trigger
-- (Deep from 6 m, between the survey's shallow 3.5-4 m and deep 7.5-8 m stations).

alter table public.stations
  add column created_by uuid default auth.uid() references auth.users (id) on delete set null;
alter table public.stations
  alter column id set default ('st-' || substr(replace(gen_random_uuid()::text, '-', ''), 1, 10)),
  add constraint stations_name_length check (char_length(btrim(name)) between 3 and 60),
  add constraint stations_depth_range check (depth_m is null or depth_m between 0 and 60),
  add constraint stations_user_depth check (created_by is null or depth_m is not null);
create unique index stations_name_unique on public.stations (lower(btrim(name)));

create or replace function public.stations_fill() returns trigger
language plpgsql set search_path = '' as $$
begin
  new.name := btrim(new.name);
  if new.created_by is not null then
    new.site := new.name;
    new.depth := case when new.depth_m >= 6 then 'Deep' else 'Shallow' end;
  end if;
  return new;
end $$;
create trigger stations_fill before insert or update on public.stations
  for each row execute function public.stations_fill();

-- "has photos" must see every photo (also other users' unfinished ones), so it is checked outside the caller's RLS
create or replace function public.station_has_photos(sid text) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.photos where station_id = sid);
$$;
revoke all on function public.station_has_photos(text) from public, anon;
grant execute on function public.station_has_photos(text) to authenticated;

grant insert (name, depth_m, lat, lng) on public.stations to authenticated;
grant update (name, depth_m) on public.stations to authenticated;
grant delete on public.stations to authenticated;

create policy stations_create on public.stations for insert to authenticated
  with check (created_by = (select auth.uid()));
create policy stations_creator_update on public.stations for update to authenticated
  using (created_by = (select auth.uid())) with check (created_by = (select auth.uid()));
create policy stations_creator_delete on public.stations for delete to authenticated
  using (created_by = (select auth.uid()) and not public.station_has_photos(id));

-- new stations appear on every open map without a reload
alter publication supabase_realtime add table public.stations;
