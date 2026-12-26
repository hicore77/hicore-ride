-- Hicore Ride 0.296.0: Bestenliste für Sprints und Bergwertungen über alle Konten
-- Einmal im Supabase-Dashboard ausführen: SQL Editor › New query › alles einfügen › Run.
-- Darf mehrfach ausgeführt werden. Setzt konto.sql, welten.sql und freigabe.sql voraus (segment_bests, profiles, is_admin, is_approved, app_users).
--
-- segment_efforts: jede gültige Wertungsfahrt (nur echter Trainer/Powermeter + Puls, prüft das Spiel). Jeder sieht nur seine eigenen Zeilen.
-- seg_board(): Gesamtliste einer Wertung = beste Zeit je freigegebenem Konto (aus segment_efforts und den bisherigen segment_bests), mit Name aus profiles.
--   Gibt nur Name, Platz und Zeit heraus (keine E-Mail, keine Konto-ID). Nur für freigegebene Konten aufrufbar.
-- seg_my_leads(): in welchen Wertungen die eigene Bestzeit gesamt auf Platz 1 liegt (dafür darf man das Sprint-/Bergtrikot wählen).

create table if not exists public.segment_efforts (
  id bigint generated always as identity primary key,
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  world text not null check (char_length(world) <= 32),
  seg text not null check (char_length(seg) <= 32),
  t real not null check (t > 1 and t < 36000),
  at timestamptz not null default now()
);
create index if not exists segment_efforts_board on public.segment_efforts (world, seg, t);
create index if not exists segment_efforts_user on public.segment_efforts (user_id, world, seg, t);
alter table public.segment_efforts enable row level security;
drop policy if exists "wertung lesen" on public.segment_efforts;
drop policy if exists "wertung anlegen" on public.segment_efforts;
create policy "wertung lesen" on public.segment_efforts for select to authenticated using ((select auth.uid()) = user_id);
create policy "wertung anlegen" on public.segment_efforts for insert to authenticated with check ((select auth.uid()) = user_id and public.is_approved());
grant select, insert on public.segment_efforts to authenticated;

create or replace function public.seg_board(p_world text, p_seg text, p_n int default 5)
returns table (rk int, name text, t real, me boolean, total int)
language plpgsql
stable
security definer
set search_path = ''
as $$
begin
  if not public.is_approved() then
    raise exception 'Konto nicht freigegeben';
  end if;
  return query
    with z as (
      select e.user_id, e.t from public.segment_efforts e where e.world = p_world and e.seg = p_seg
      union all
      select b.user_id, b.t from public.segment_bests b where b.world = p_world and b.seg = p_seg
    ), b as (
      select z.user_id, min(z.t) as t from z
      where exists (select 1 from public.app_users u where u.user_id = z.user_id and u.status = 'frei')
         or exists (select 1 from public.app_admins a where a.user_id = z.user_id)
      group by z.user_id
    ), r as (
      select b.user_id, b.t, (rank() over (order by b.t))::int as rk, (count(*) over ())::int as total from b
    )
    select r.rk, coalesce(nullif(trim(p.name), ''), 'Fahrer')::text, r.t, r.user_id = auth.uid(), r.total
    from r left join public.profiles p on p.id = r.user_id
    where r.rk <= greatest(1, least(coalesce(p_n, 5), 20)) or r.user_id = auth.uid()
    order by r.rk, r.t;
end;
$$;
revoke execute on function public.seg_board(text, text, int) from public, anon;
grant execute on function public.seg_board(text, text, int) to authenticated;

create or replace function public.seg_my_leads()
returns table (world text, seg text)
language plpgsql
stable
security definer
set search_path = ''
as $$
begin
  if not public.is_approved() then
    return;
  end if;
  return query
    with z as (
      select e.user_id, e.world, e.seg, e.t from public.segment_efforts e
      union all
      select b.user_id, b.world, b.seg, b.t from public.segment_bests b
    ), ok as (
      select z.* from z
      where exists (select 1 from public.app_users u where u.user_id = z.user_id and u.status = 'frei')
         or exists (select 1 from public.app_admins a where a.user_id = z.user_id)
    ), best as (
      select ok.world, ok.seg, min(ok.t) as t from ok group by ok.world, ok.seg
    )
    select distinct ok.world, ok.seg from ok join best on best.world = ok.world and best.seg = ok.seg
    where ok.user_id = auth.uid() and ok.t <= best.t + 0.005;
end;
$$;
revoke execute on function public.seg_my_leads() from public, anon;
grant execute on function public.seg_my_leads() to authenticated;
