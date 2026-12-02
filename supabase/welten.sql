-- Hicore Ride 0.58.0: Welten freischalten. Der Admin sieht alle Welten, alle anderen nur die freigeschalteten.
-- Einmal im Supabase-Dashboard ausführen: SQL Editor › New query › alles einfügen › Run.
-- Darf mehrfach ausgeführt werden (legt nur an, was fehlt).
--
-- VORHER EINE STELLE ÄNDERN: ganz unten bei "HIER" die E-Mail-Adresse deines Spielkontos eintragen
-- (die Adresse, mit der du im Spiel unter 👤 angemeldet bist). Sie steht danach nur in der Datenbank, nicht im Spielcode.

-- Wer Admin ist. Der Browser kommt an diese Tabelle nicht heran (RLS ohne Regeln, keine Rechte).
-- Eintragen geht nur hier im SQL Editor, deshalb kann sich niemand selbst zum Admin machen.
create table if not exists public.app_admins (
  user_id uuid primary key references auth.users(id) on delete cascade,
  created_at timestamptz not null default now()
);
alter table public.app_admins enable row level security;
revoke all on public.app_admins from anon, authenticated;

-- Fragt der angemeldete Nutzer "bin ich Admin?", antwortet nur ja/nein für sich selbst.
create or replace function public.is_admin()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (select 1 from public.app_admins a where a.user_id = auth.uid());
$$;
revoke execute on function public.is_admin() from public, anon;
grant execute on function public.is_admin() to authenticated;

-- Welche Welten für alle sichtbar sind. Lesen darf jeder (auch ohne Anmeldung), ändern nur der Admin.
create table if not exists public.world_access (
  world text primary key check (char_length(world) <= 16),
  open boolean not null default false,
  updated_at timestamptz not null default now(),
  updated_by uuid default auth.uid()
);
alter table public.world_access enable row level security;
drop policy if exists "welten lesen" on public.world_access;
drop policy if exists "welten anlegen" on public.world_access;
drop policy if exists "welten aendern" on public.world_access;
create policy "welten lesen" on public.world_access for select to anon, authenticated using (true);
create policy "welten anlegen" on public.world_access for insert to authenticated with check ((select public.is_admin()));
create policy "welten aendern" on public.world_access for update to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));
revoke all on public.world_access from anon, authenticated;
grant select on public.world_access to anon, authenticated;
grant insert, update on public.world_access to authenticated;

-- Start: nur die Sonneninsel ist für alle offen (später im Spiel unter 👤 › Admin: Welten änderbar)
insert into public.world_access (world, open) values
  ('insel', true), ('zittau', false), ('dolo', false), ('elbe', false)
on conflict (world) do nothing;

-- HIER deine Spiel-E-Mail zwischen die Hochkommas schreiben:
insert into public.app_admins (user_id)
select id from auth.users where lower(email) = lower('DEINE-SPIEL-EMAIL@beispiel.de')
on conflict do nothing;

-- Kontrolle: muss genau eine Zeile mit deiner E-Mail zeigen. Leer = Adresse falsch geschrieben oder Konto gibt es nicht.
select u.email as admin from public.app_admins a join auth.users u on u.id = a.user_id;
