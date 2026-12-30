-- Hicore Ride: Feedback aus dem Spiel mit Postfach für den Admin
-- Einmal im Supabase-Dashboard ausführen: SQL Editor › New query › alles einfügen › Run.
-- Nichts zu ändern. Darf mehrfach ausgeführt werden, vorhandene Meldungen bleiben erhalten.
-- Setzt konto.sql, welten.sql und freigabe.sql voraus (profiles, is_admin, is_approved).
--
-- Schreiben: nur freigegebene Konten, höchstens 20 Meldungen je Konto in 24 Stunden.
-- Lesen, abhaken, löschen: nur der Admin. Der Browser kommt nicht direkt an die Tabelle, alles läuft über die Funktionen unten.
-- Löscht jemand sein Konto, verschwinden auch seine Meldungen.

create table if not exists public.feedback (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  kind text not null check (kind in ('fehler','idee','lob')),
  body text not null check (char_length(body) between 1 and 2000),
  info jsonb not null default '[]'::jsonb,
  created_at timestamptz not null default now(),
  read_at timestamptz,
  done_at timestamptz
);
create index if not exists feedback_user_time on public.feedback (user_id, created_at desc);
alter table public.feedback enable row level security;
revoke all on public.feedback from anon, authenticated;

-- Wie viele Meldungen darf der angemeldete Nutzer heute noch schicken? (0 = Konto nicht freigegeben oder Grenze erreicht)
create or replace function public.feedback_left()
returns int
language sql
stable
security definer
set search_path = ''
as $$
  select case when public.is_approved()
    then greatest(0, 20 - (select count(*) from public.feedback f where f.user_id = auth.uid() and f.created_at > now() - interval '24 hours'))::int
    else 0 end;
$$;
revoke execute on function public.feedback_left() from public, anon;
grant execute on function public.feedback_left() to authenticated;

-- Meldung abschicken. p_info: Liste aus Paaren [["Version","0.516.0"], …], die das Spiel dem Absender vorher zeigt.
create or replace function public.feedback_send(p_kind text, p_text text, p_info jsonb default '[]'::jsonb)
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_uid uuid := auth.uid();
  v_text text := btrim(coalesce(p_text, ''), E' \t\r\n');
  v_info jsonb := coalesce(p_info, '[]'::jsonb);
begin
  if v_uid is null or not public.is_approved() then
    raise exception 'feedback: konto nicht freigegeben';
  end if;
  if p_kind is null or p_kind not in ('fehler','idee','lob') then
    raise exception 'feedback: art unbekannt';
  end if;
  if char_length(v_text) < 3 then
    raise exception 'feedback: text fehlt';
  end if;
  if char_length(v_text) > 2000 then
    raise exception 'feedback: text zu lang';
  end if;
  if jsonb_typeof(v_info) <> 'array' or char_length(v_info::text) > 4000 then
    v_info := '[]'::jsonb;
  end if;
  -- je Konto nacheinander, damit die Tagesgrenze auch bei gleichzeitigen Aufrufen hält
  perform pg_advisory_xact_lock(hashtextextended('feedback:' || v_uid::text, 0));
  if public.feedback_left() < 1 then
    raise exception 'feedback: tagesgrenze';
  end if;
  insert into public.feedback (user_id, kind, body, info) values (v_uid, p_kind, v_text, v_info);
end;
$$;
revoke execute on function public.feedback_send(text, text, jsonb) from public, anon;
grant execute on function public.feedback_send(text, text, jsonb) to authenticated;

-- Admin: Postfach (offene zuerst, je neueste oben)
create or replace function public.admin_feedback()
returns table (id bigint, name text, email text, kind text, body text, info jsonb, created_at timestamptz, read_at timestamptz, done_at timestamptz)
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
    select f.id, coalesce(nullif(btrim(p.name), ''), 'Fahrer')::text, a.email::text, f.kind, f.body, f.info, f.created_at, f.read_at, f.done_at
    from public.feedback f
    left join public.profiles p on p.id = f.user_id
    left join auth.users a on a.id = f.user_id
    order by (f.done_at is not null), f.created_at desc, f.id desc
    limit 300;
end;
$$;
revoke execute on function public.admin_feedback() from public, anon;
grant execute on function public.admin_feedback() to authenticated;

-- Admin: angezeigte Meldungen als gelesen merken
create or replace function public.admin_feedback_read(p_ids bigint[])
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  if not public.is_admin() then
    raise exception 'keine Admin-Rechte';
  end if;
  update public.feedback f set read_at = now() where f.id = any(p_ids) and f.read_at is null;
end;
$$;
revoke execute on function public.admin_feedback_read(bigint[]) from public, anon;
grant execute on function public.admin_feedback_read(bigint[]) to authenticated;

-- Admin: erledigt abhaken oder wieder öffnen
create or replace function public.admin_feedback_done(p_id bigint, p_done boolean)
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  if not public.is_admin() then
    raise exception 'keine Admin-Rechte';
  end if;
  update public.feedback f set done_at = case when p_done then now() end, read_at = coalesce(f.read_at, now()) where f.id = p_id;
end;
$$;
revoke execute on function public.admin_feedback_done(bigint, boolean) from public, anon;
grant execute on function public.admin_feedback_done(bigint, boolean) to authenticated;

-- Admin: Meldung endgültig löschen
create or replace function public.admin_feedback_del(p_id bigint)
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  if not public.is_admin() then
    raise exception 'keine Admin-Rechte';
  end if;
  delete from public.feedback f where f.id = p_id;
end;
$$;
revoke execute on function public.admin_feedback_del(bigint) from public, anon;
grant execute on function public.admin_feedback_del(bigint) to authenticated;

-- Dem Server die neuen Funktionen sofort bekannt machen
notify pgrst, 'reload schema';

-- Kontrolle: zeigt eine Zeile mit der Anzahl der Meldungen (beim ersten Mal 0)
select count(*) as meldungen from public.feedback;
