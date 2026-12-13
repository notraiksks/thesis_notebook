-- V2-0383: pg_net out of schema public (security advisor 0014). The extension is not relocatable, so it is dropped and
-- created again in schema extensions. Its functions stay in schema net (net.http_post), so public.sweep_jobs() is unchanged.
-- Checked before: request queue empty, nothing depends on the extension. Applied 2026-11-13.
drop extension if exists pg_net;
create extension pg_net with schema extensions;
