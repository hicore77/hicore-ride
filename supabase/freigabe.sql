-- Hicore Ride 0.60.0: Fahren nur mit freigegebenem Konto. Neue Konten warten, bis der Admin sie freigibt.
-- Einmal im Supabase-Dashboard ausführen: SQL Editor › New query › alles einfügen › Run.
-- Setzt konto.sql und welten.sql voraus (Tabellen profiles/rides/segment_bests, Funktion is_admin).
-- Darf mehrfach ausgeführt werden. Nichts zu ändern: der Admin steht schon in app_admins.
-- Alle Konten, die es beim ersten Ausführen schon gibt, gelten als freigegeben.

-- Status je Konto: wartet / frei / abgelehnt. Der Browser kommt nicht direkt heran (RLS ohne Regeln, keine Rechte).
create table if not exists public.app_users (
  user_id uuid primary key references auth.users(id) on delete cascade,
  email text,
  status text not null default 'wartet' check (status in ('wartet','frei','abgelehnt')),
  created_at timestamptz not null default now(),
  decided_at timestamptz
);
alter table public.app_users enable row level security;
revoke all on public.app_users from anon, authenticated;

-- Bestehende Konten: freigegeben (nur wer noch keinen Eintrag hat)
insert into public.app_users (user_id, email, status, created_at, decided_at)
select id, email, 'frei', coalesce(created_at, now()), now() from auth.users
on conflict (user_id) do nothing;

-- Neues Konto (E-Mail oder Google): automatisch "wartet"
create or replace function public.app_users_new()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
  insert into public.app_users (user_id, email, status) values (new.id, new.email, 'wartet')
  on conflict (user_id) do nothing;
  return new;
end;
$$;
drop trigger if exists app_users_new on auth.users;
create trigger app_users_new after insert on auth.users
  for each row execute function public.app_users_new();

-- Darf der angemeldete Nutzer speichern? (Admin immer)
create or replace function public.is_approved()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select public.is_admin()
      or exists (select 1 from public.app_users u where u.user_id = auth.uid() and u.status = 'frei');
$$;
revoke execute on function public.is_approved() from public, anon;
grant execute on function public.is_approved() to authenticated;

-- Eigener Status fürs Spiel: admin / frei / wartet / abgelehnt
create or replace function public.my_status()
returns text
language sql
stable
security definer
set search_path = ''
as $$
  select case
    when public.is_admin() then 'admin'
    else coalesce((select u.status from public.app_users u where u.user_id = auth.uid()), 'wartet')
  end;
$$;
revoke execute on function public.my_status() from public, anon;
grant execute on function public.my_status() to authenticated;

-- Admin: alle Konten mit Status (wartende zuerst)
create or replace function public.admin_users()
returns table (user_id uuid, email text, status text, created_at timestamptz, is_admin boolean)
language plpgsql
stable
security definer
set search_path = ''
as $$
begin
  if not public.is_admin() then
    raise exception 'keine Admin-Rechte';
  end if;
  return query
    select u.user_id, coalesce(a.email, u.email)::text, u.status, u.created_at,
           exists (select 1 from public.app_admins m where m.user_id = u.user_id)
    from public.app_users u left join auth.users a on a.id = u.user_id
    order by (u.status = 'wartet') desc, u.created_at desc
    limit 500;
end;
$$;
revoke execute on function public.admin_users() from public, anon;
grant execute on function public.admin_users() to authenticated;

-- Admin: Konto freigeben / ablehnen (sich selbst nicht)
create or replace function public.admin_set_user(uid uuid, st text)
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  if not public.is_admin() then
    raise exception 'keine Admin-Rechte';
  end if;
  if st not in ('wartet','frei','abgelehnt') then
    raise exception 'unbekannter Status';
  end if;
  if uid = auth.uid() then
    raise exception 'eigenes Konto nicht änderbar';
  end if;
  update public.app_users set status = st, decided_at = now() where user_id = uid;
end;
$$;
revoke execute on function public.admin_set_user(uuid, text) from public, anon;
grant execute on function public.admin_set_user(uuid, text) to authenticated;

-- Speichern im Konto nur mit Freigabe (Profil, Fahrten, Bestzeiten, FIT-Dateien). Lesen und Löschen eigener Daten bleibt.
drop policy if exists "profil anlegen" on public.profiles;
drop policy if exists "profil aendern" on public.profiles;
create policy "profil anlegen" on public.profiles for insert to authenticated
  with check ((select auth.uid()) = id and (select public.is_approved()));
create policy "profil aendern" on public.profiles for update to authenticated
  using ((select auth.uid()) = id) with check ((select auth.uid()) = id and (select public.is_approved()));

drop policy if exists "fahrt anlegen" on public.rides;
create policy "fahrt anlegen" on public.rides for insert to authenticated
  with check ((select auth.uid()) = user_id and (select public.is_approved()));

drop policy if exists "bestzeit anlegen" on public.segment_bests;
drop policy if exists "bestzeit aendern" on public.segment_bests;
create policy "bestzeit anlegen" on public.segment_bests for insert to authenticated
  with check ((select auth.uid()) = user_id and (select public.is_approved()));
create policy "bestzeit aendern" on public.segment_bests for update to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id and (select public.is_approved()));

drop policy if exists "fit hochladen" on storage.objects;
create policy "fit hochladen" on storage.objects for insert to authenticated
  with check (bucket_id = 'fit' and (storage.foldername(name))[1] = (select auth.uid())::text and (select public.is_approved()));

-- Kontrolle: Anzahl Konten je Status (beim ersten Mal alle "frei")
select status, count(*) from public.app_users group by status order by status;
