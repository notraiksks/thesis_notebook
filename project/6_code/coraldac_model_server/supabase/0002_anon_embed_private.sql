-- V2-0373: the app's photo list embeds photo_private(original_name); signed-out visitors need the table privilege for the embed
-- to work. RLS has no policy for anon on photo_private, so they still get no rows (checked: 0 rows as anon).
grant select on public.photo_private to anon;
