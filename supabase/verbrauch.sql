-- Hicore Ride 0.595.0: Verbrauch im Blick behalten (Admin-Seite, Reiter „Verbrauch“)
-- Einmal im Supabase-Dashboard ausführen: SQL Editor › New query › alles einfügen › Run.
-- Nichts zu ändern. Darf mehrfach ausgeführt werden, die Zählung bleibt erhalten. Setzt konto.sql, welten.sql und freigabe.sql voraus (is_admin, is_approved).
--
-- usage_day: je Tag EINE Zeile für alle zusammen (Nachrichten, Datenverkehr). Kein Name, kein Konto, keine Fahrt.
--   Nötig, weil Supabase und GitHub diese Zahlen nur in ihren eigenen Übersichten zeigen; das Spiel zählt deshalb selbst mit.
-- usage_add(): Ein Spielgerät meldet, was seit der letzten Meldung dazukam. Nur freigegebene Konten, je Meldung gedeckelt.
-- admin_usage(): alles für die Anzeige, nur für den Admin. Dateien und Datenbank misst der Server selbst.

create table if not exists public.usage_day (
  day date primary key,
  msgs bigint not null default 0,      -- Realtime-Nachrichten (gesendet und empfangen, wie Supabase sie zählt)
  sb_bytes bigint not null default 0,  -- Datenverkehr aus Supabase
  web_bytes bigint not null default 0  -- Datenverkehr der Spielseite (GitHub Pages)
);
alter table public.usage_day enable row level security;
revoke all on public.usage_day from anon, authenticated;

create or replace function public.usage_add(p_msgs bigint, p_sb bigint, p_web bigint)
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  m bigint := least(greatest(coalesce(p_msgs, 0), 0), 1000000);
  s bigint := least(greatest(coalesce(p_sb, 0), 0), 1000000000);
  w bigint := least(greatest(coalesce(p_web, 0), 0), 2000000000);
begin
  if auth.uid() is null or not public.is_approved() then
    raise exception 'verbrauch: konto nicht freigegeben';
  end if;
  insert into public.usage_day as u (day, msgs, sb_bytes, web_bytes) values ((now() at time zone 'utc')::date, m, s, w)
  on conflict (day) do update set msgs = u.msgs + excluded.msgs, sb_bytes = u.sb_bytes + excluded.sb_bytes, web_bytes = u.web_bytes + excluded.web_bytes;
end;
$$;
revoke execute on function public.usage_add(bigint, bigint, bigint) from public, anon;
grant execute on function public.usage_add(bigint, bigint, bigint) to authenticated;

create or replace function public.admin_usage()
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  v_tag date := (now() at time zone 'utc')::date;
begin
  if not public.is_admin() then
    raise exception 'keine Admin-Rechte';
  end if;
  return jsonb_build_object(
    'heute', v_tag,
    'db', pg_catalog.pg_database_size(pg_catalog.current_database()),
    'konten', (select count(*) from public.app_users u where u.status = 'frei'),
    'dateien', (select jsonb_build_object(
        'b', coalesce(sum(o.g), 0), 'n', count(*),
        'fit', coalesce(sum(o.g) filter (where o.art = ''), 0), 'nfit', count(*) filter (where o.art = ''),
        'sich', coalesce(sum(o.g) filter (where o.art = 'sicherung'), 0), 'video', coalesce(sum(o.g) filter (where o.art = 'video'), 0))
      from (select coalesce((x.metadata->>'size')::bigint, 0) as g, case when x.name like '%/%/%' then split_part(x.name, '/', 2) else '' end as art from storage.objects x) o),
    'tage', (select coalesce(jsonb_agg(jsonb_build_array(v_tag - d.day, d.msgs, d.sb_bytes, d.web_bytes) order by d.day desc), '[]'::jsonb)
      from public.usage_day d where d.day > v_tag - 30)
  );
end;
$$;
revoke execute on function public.admin_usage() from public, anon;
grant execute on function public.admin_usage() to authenticated;

-- Dem Server die neuen Funktionen sofort bekannt machen
notify pgrst, 'reload schema';

-- Kontrolle: Größe der Datenbank und der Dateien in MB
select round(pg_database_size(current_database()) / 1e6, 1) as datenbank_mb,
       (select round(coalesce(sum((metadata->>'size')::bigint), 0) / 1e6, 1) from storage.objects) as dateien_mb;
