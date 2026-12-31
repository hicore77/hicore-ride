-- Hicore Ride 0.566.0: In die Räume der Gruppenfahrt kommen nur angemeldete, freigegebene Konten (der Server prüft es, nicht nur der Browser).
-- Einmal im Supabase-Dashboard ausführen: SQL Editor › New query › alles einfügen › Run.
-- Setzt freigabe.sql voraus (Funktion is_approved). Darf mehrfach ausgeführt werden. Es werden keine Daten geändert oder gelöscht.
-- Danach das Spiel auf allen Geräten einmal neu laden: Ab dann nutzt es die geschützten Kanäle („hp:…“) statt der offenen („hr:…“).
-- Zurück zum alten Verhalten: letzte Zeile dieser Datei (ohne die zwei Striche davor) ausführen und das Spiel neu laden.

-- Mitlesen (Nachrichten und Anwesenheit)
drop policy if exists "hicore gruppenfahrt lesen" on realtime.messages;
create policy "hicore gruppenfahrt lesen" on realtime.messages
  for select to authenticated
  using (realtime.messages.extension in ('broadcast','presence') and (select realtime.topic()) like 'hp:%' and (select public.is_approved()));

-- Senden
drop policy if exists "hicore gruppenfahrt senden" on realtime.messages;
create policy "hicore gruppenfahrt senden" on realtime.messages
  for insert to authenticated
  with check (realtime.messages.extension in ('broadcast','presence') and (select realtime.topic()) like 'hp:%' and (select public.is_approved()));

-- Schalter: Das Spiel fragt beim Öffnen, ob die geschützten Kanäle gelten
create or replace function public.raum_privat()
returns boolean
language sql
stable
set search_path = ''
as $$ select true; $$;
revoke execute on function public.raum_privat() from public, anon;
grant execute on function public.raum_privat() to authenticated;

-- create or replace function public.raum_privat() returns boolean language sql stable set search_path = '' as $$ select false; $$;
