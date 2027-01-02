#!/bin/bash
# 0.595.0 supabase/verbrauch.sql an einer echten, frischen Postgres-Datenbank prüfen (Supabase-Nachbau wie tfbk_sql.sh): Rechte, Zählung, Deckel, Anzeige. Aufruf (als root): bash tvbr_sql.sh
B=/usr/lib/postgresql/16/bin; D=$(mktemp -d /tmp/vbrpg.XXXX); R=$(cd "$(dirname "$0")/../.." && pwd); PORT=54331; chown postgres "$D"
su postgres -c "$B/initdb -D $D/d -A trust -E UTF8 >/dev/null && $B/pg_ctl -D $D/d -o '-p $PORT -k $D -c listen_addresses=' -l $D/log -w start >/dev/null" || exit 1
Q(){ psql -h "$D" -p $PORT -U postgres -d postgres -v ON_ERROR_STOP=1 -qAt "$@"; }
trap 'su postgres -c "$B/pg_ctl -D $D/d -m immediate stop >/dev/null"; rm -rf "$D"' EXIT
Q <<'S' || exit 1
create role anon; create role authenticated; create role service_role;
create schema auth; create schema storage; grant usage on schema public, auth to anon, authenticated;
create table auth.users(id uuid primary key default gen_random_uuid(), email text, created_at timestamptz default now());
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.jwt.claim.sub', true),'')::uuid $$;
create table storage.buckets(id text primary key, name text, public boolean, file_size_limit bigint, allowed_mime_types text[]);
create table storage.objects(id uuid default gen_random_uuid(), bucket_id text, name text, owner uuid, metadata jsonb); alter table storage.objects enable row level security;
create function storage.foldername(n text) returns text[] language sql immutable as $$ select string_to_array(n,'/') $$;
-- wie bei Supabase: neue Tabellen und Funktionen gehen erst einmal an alle Rollen
alter default privileges in schema public grant all on tables to anon, authenticated, service_role;
alter default privileges in schema public grant execute on functions to anon, authenticated, service_role;
insert into auth.users(id,email) values ('00000000-0000-0000-0000-00000000000a','chef@test.de'),('00000000-0000-0000-0000-00000000000b','berta@test.de');
S
for f in konto welten freigabe verbrauch; do sed 's/DEINE-SPIEL-EMAIL@beispiel.de/chef@test.de/' "$R/supabase/$f.sql" > "$D/x.sql"; Q -f "$D/x.sql" >"$D/out" 2>"$D/err" || { echo "FEHLER beim Einspielen von $f.sql"; cat "$D/err"; exit 1; }; done
echo "OK   alle SQL-Dateien eingespielt, Kontrollzeile: $(tail -1 "$D/out")"
F=0; A=00000000-0000-0000-0000-00000000000a; BE=00000000-0000-0000-0000-00000000000b; C=00000000-0000-0000-0000-00000000000c
Q -c "insert into auth.users(id,email) values ('$C','neu@test.de')"
as(){ local u=$1 r=$2; shift 2; psql -h "$D" -p $PORT -U postgres -d postgres -qAt -v ON_ERROR_STOP=1 -c "set request.jwt.claim.sub='$u'; set role $r;" -c "$*" 2>&1; }
t(){ local n=$1 want=$2 got; shift 2; got=$("$@"); if [[ "$got" == "$want" || "$got" == $want ]]; then echo "OK   $n"; else echo "FEHLER $n · erwartet: $want · bekommen: $got"; F=1; fi; }
t 'Mitglied meldet' '' as $BE authenticated 'select from public.usage_add(100,2000,30000)'
t 'Admin meldet dazu' '' as $A authenticated 'select from public.usage_add(5,7,9)'
t 'eine Zeile für alle' '1|105|2007|30009' Q -c 'select count(*), sum(msgs), sum(sb_bytes), sum(web_bytes) from public.usage_day'
t 'Unsinn zählt nicht (negativ, leer)' '' as $BE authenticated 'select from public.usage_add(-5,null,-1)'
t 'Summe unverändert' '105|2007|30009' Q -c 'select msgs,sb_bytes,web_bytes from public.usage_day'
t 'wartendes Konto darf nicht melden' '*nicht freigegeben*' as $C authenticated 'select public.usage_add(1,1,1)'
t 'ohne Anmeldung nicht aufrufbar' '*permission denied*' as '' anon 'select public.usage_add(1,1,1)'
t 'ohne Anmeldung keine Anzeige' '*permission denied*' as '' anon 'select public.admin_usage()'
t 'Mitglied sieht die Anzeige nicht' '*keine Admin-Rechte*' as $BE authenticated 'select public.admin_usage()'
t 'Mitglied liest die Tabelle nicht' '*permission denied*' as $BE authenticated 'select * from public.usage_day'
t 'Mitglied schreibt nicht direkt' '*permission denied*' as $BE authenticated "insert into public.usage_day(day) values ('2020-01-01')"
Q -c "insert into storage.objects(bucket_id,name,metadata) values ('fit','$BE/1.fit','{\"size\":1000}'),('fit','$BE/2.fit','{\"size\":2000}'),('fit','$BE/sicherung/9.json.gz','{\"size\":50}'),('fit','$BE/video/v.mp4','{\"size\":700}'),('fit','$BE/3.fit',null);
 insert into public.usage_day values ((now() at time zone 'utc')::date-29,1,2,3),((now() at time zone 'utc')::date-30,4,5,6)"
t 'Dateien getrennt nach Fahrten, Sicherung, Video' '3750|5|3000|3|50|700' as $A authenticated "select concat_ws('|',d->>'b',d->>'n',d->>'fit',d->>'nfit',d->>'sich',d->>'video') from (select public.admin_usage()->'dateien' d) x"
t 'Tage: heute zuerst, 30 Tage, älter fehlt' '[[0, 105, 2007, 30009], [29, 1, 2, 3]]' as $A authenticated "select public.admin_usage()->'tage'"
t 'Datenbankgröße und Konten' 'true|2' as $A authenticated "select ((u->>'db')::bigint>1000000)||'|'||(u->>'konten') from (select public.admin_usage() u) x" 
t 'Deckel je Meldung' '' as $BE authenticated 'select from public.usage_add(99999999999,99999999999,99999999999)'
t 'höchstens 1 Mio., 1 GB, 2 GB' '1000105|1000002007|2000030009' Q -c "select msgs,sb_bytes,web_bytes from public.usage_day where day=(now() at time zone 'utc')::date"
Q -f "$D/x.sql" >/dev/null 2>"$D/err" || { echo 'FEHLER zweites Einspielen'; cat "$D/err"; F=1; }
t 'zweimal eingespielt: Zählung bleibt' 1000110 Q -c 'select sum(msgs) from public.usage_day'
t 'zweimal eingespielt: Rechte bleiben zu' '*permission denied*' as $BE authenticated 'select * from public.usage_day'
as $BE authenticated 'select public.delete_my_account()' >/dev/null; t 'Konto gelöscht: Summen bleiben, kein Verweis' 1000110 Q -c 'select sum(msgs) from public.usage_day'
exit $F
