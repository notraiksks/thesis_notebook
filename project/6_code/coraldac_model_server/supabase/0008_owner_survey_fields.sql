-- V2-0475 (Rai, 2026-11-26): the uploader can set or correct the transect, quadrat number and survey date of their own upload on the
-- photo page (photos_owner_update already limits writes to the owner's own uploads; survey photos stay read-only).
-- Checks keep the values sane whoever writes them. Checked before: 0 of 1,797 rows break them.
grant update (transect, quadrat, taken_on) on public.photos to authenticated;
alter table public.photos
  add constraint photos_quadrat_range check (quadrat is null or quadrat between 1 and 999),
  add constraint photos_transect_length check (transect is null or length(transect) between 1 and 32),
  add constraint photos_taken_on_range check (taken_on is null or taken_on >= date '1990-01-01');
