-- RLS checks for 0001_init.sql. Run as: begin; <0001_init.sql>; <this file>; rollback;  (V2-0367; leaves nothing behind)
-- RLS checks (run after 0001_init.sql; everything inside one transaction, rolled back)
insert into auth.users (id, email) values
  ('00000000-0000-0000-0000-00000000000a', 'owner@test.invalid'),
  ('00000000-0000-0000-0000-00000000000b', 'other@test.invalid');
insert into public.photos (id, owner, source, status) values
  ('P_DONE', '00000000-0000-0000-0000-00000000000a', 'upload', 'done'),
  ('P_QUEUED', '00000000-0000-0000-0000-00000000000a', 'upload', 'queued'),
  ('P_ARCH', null, 'archive', 'done');
insert into public.photo_private (photo_id, original_name, exif_lat, exif_lng) values ('P_DONE', 'x.jpg', 13.5, 120.9);
insert into public.detections (photo_id, label, box_x, box_y, box_w, box_h, det_conf, filter, filter_conf, health) values
  ('P_DONE', 'D01', .1, .1, .1, .1, .9, 'CORAL', .9, 'LC'),
  ('P_QUEUED', 'D01', .1, .1, .1, .1, .9, 'CORAL', .9, 'LC'),
  ('P_ARCH', 'D01', .1, .1, .1, .1, .9, 'CORAL', .9, 'DC');
create temp table r (who text, check_name text, value text) on commit drop;
grant all on r to anon, authenticated;

-- signed out
set local role anon;
insert into r select 'anon', 'photos visible', string_agg(id, ',' order by id) from public.photos;
insert into r select 'anon', 'detections visible', count(*)::text from public.detections;
insert into r select 'anon', 'stations', count(*)::text from public.stations;
reset role;

-- owner
set local role authenticated;
set local request.jwt.claims = '{"sub":"00000000-0000-0000-0000-00000000000a","role":"authenticated"}';
insert into r select 'owner', 'photos visible', string_agg(id, ',' order by id) from public.photos;
insert into r select 'owner', 'private rows', count(*)::text from public.photo_private;
with u as (update public.detections set corrected = 'DC' where photo_id = 'P_DONE' returning 1)
  insert into r select 'owner', 'correct own', count(*)::text from u;
with u as (update public.detections set corrected = 'LC' where photo_id = 'P_ARCH' returning 1)
  insert into r select 'owner', 'correct archive', count(*)::text from u;
with u as (update public.photos set station_id = 'giant-clam' where id = 'P_DONE' returning 1)
  insert into r select 'owner', 'station own', count(*)::text from u;
reset role;

-- other signed-in user
set local role authenticated;
set local request.jwt.claims = '{"sub":"00000000-0000-0000-0000-00000000000b","role":"authenticated"}';
insert into r select 'other', 'photos visible', string_agg(id, ',' order by id) from public.photos;
insert into r select 'other', 'private rows', count(*)::text from public.photo_private;
with u as (update public.detections set corrected = 'PB' where photo_id = 'P_DONE' returning 1)
  insert into r select 'other', 'correct others', count(*)::text from u;
with u as (update public.photos set station_id = 'sapangan' where id = 'P_DONE' returning 1)
  insert into r select 'other', 'station others', count(*)::text from u;
reset role;

insert into r select 'check', 'corrected value + stamp', corrected::text || ' ' || (corrected_at is not null)::text
  from public.detections where photo_id = 'P_DONE';

-- forbidden client writes must fail with permission errors
create function pg_temp.try(who text, sub text, sql text) returns void language plpgsql as $$
begin
  execute format('set local role %I', case when who = 'anon' then 'anon' else 'authenticated' end);
  perform set_config('request.jwt.claims', format('{"sub":"%s","role":"authenticated"}', sub), true);
  begin
    execute sql;
    reset role;
    insert into r values (who, sql, 'ALLOWED');
  exception when others then
    reset role;
    insert into r values (who, sql, 'blocked: ' || sqlstate);
  end;
end $$;
select pg_temp.try('anon', '', 'insert into public.photos (id) values (''X'')');
select pg_temp.try('anon', '', 'update public.detections set corrected = ''DC''');
select pg_temp.try('owner', '00000000-0000-0000-0000-00000000000a', 'update public.photos set status = ''done'' where id = ''P_QUEUED''');
select pg_temp.try('owner', '00000000-0000-0000-0000-00000000000a', 'update public.detections set health = ''DC'' where photo_id = ''P_DONE''');
select pg_temp.try('owner', '00000000-0000-0000-0000-00000000000a', 'delete from public.photos where id = ''P_DONE''');
select pg_temp.try('owner', '00000000-0000-0000-0000-00000000000a', 'insert into public.detections (photo_id, label, box_x, box_y, box_w, box_h, det_conf, filter, filter_conf) values (''P_DONE'',''D99'',0,0,0,0,0,''CORAL'',0)');
select who, check_name, value from r;
