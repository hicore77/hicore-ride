#!/bin/bash
# 0.516.0 Feedback-SQL an einer echten, frischen Postgres-Datenbank prüfen (Supabase-Nachbau: auth.users, auth.uid(), Rollen, storage).
# Spielt konto.sql, welten.sql, freigabe.sql und zweimal feedback.sql ein, dann Rechte, Grenzen und Postfach. Aufruf (als root): bash tfbk_sql.sh
B=/usr/lib/postgresql/16/bin; D=$(mktemp -d /tmp/fbkpg.XXXX); R=$(cd "$(dirname "$0")/../.." && pwd); PORT=54329; chown postgres "$D"
su postgres -c "$B/initdb -D $D/d -A trust -E UTF8 >/dev/null && $B/pg_ctl -D $D/d -o '-p $PORT -k $D -c listen_addresses=' -l $D/log -w start >/dev/null" || exit 1
Q(){ psql -h "$D" -p $PORT -U postgres -d postgres -v ON_ERROR_STOP=1 -qAt "$@"; }
trap 'su postgres -c "$B/pg_ctl -D $D/d -m immediate stop >/dev/null"; rm -rf "$D"' EXIT
Q <<'S' || exit 1
create role anon; create role authenticated; create role service_role;
create schema auth; create schema storage; grant usage on schema public, auth to anon, authenticated;
create table auth.users(id uuid primary key default gen_random_uuid(), email text, created_at timestamptz default now());
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.jwt.claim.sub', true),'')::uuid $$;
create table storage.buckets(id text primary key, name text, public boolean, file_size_limit bigint, allowed_mime_types text[]);
create table storage.objects(id uuid default gen_random_uuid(), bucket_id text, name text, owner uuid); alter table storage.objects enable row level security;
create function storage.foldername(n text) returns text[] language sql immutable as $$ select string_to_array(n,'/') $$;
-- wie bei Supabase: neue Tabellen und Funktionen gehen erst einmal an alle Rollen
alter default privileges in schema public grant all on tables to anon, authenticated, service_role;
alter default privileges in schema public grant execute on functions to anon, authenticated, service_role;
alter default privileges in schema public grant all on sequences to anon, authenticated, service_role;
insert into auth.users(id,email) values ('00000000-0000-0000-0000-00000000000a','chef@test.de'),('00000000-0000-0000-0000-00000000000b','berta@test.de');
S
for f in konto welten freigabe feedback feedback; do sed 's/DEINE-SPIEL-EMAIL@beispiel.de/chef@test.de/' "$R/supabase/$f.sql" > "$D/x.sql"; Q -f "$D/x.sql" >"$D/out" 2>"$D/err" || { echo "FEHLER beim Einspielen von $f.sql"; cat "$D/err"; exit 1; }; done
echo "OK   alle SQL-Dateien eingespielt, feedback.sql zweimal, Kontrollzeile: $(tail -1 "$D/out")"
F=0; A=00000000-0000-0000-0000-00000000000a; BE=00000000-0000-0000-0000-00000000000b
Q -c "insert into auth.users(id,email) values ('00000000-0000-0000-0000-00000000000c','neu@test.de'); insert into public.profiles(id,name) values ('$BE','Berta')"; C=00000000-0000-0000-0000-00000000000c
as(){ local u=$1 r=$2; shift 2; psql -h "$D" -p $PORT -U postgres -d postgres -qAt -v ON_ERROR_STOP=1 -c "set request.jwt.claim.sub='$u'; set role $r;" -c "$*" 2>&1; }
t(){ local n=$1 want=$2 got; shift 2; got=$("$@"); if [[ "$got" == "$want" || "$got" == $want ]]; then echo "OK   $n"; else echo "FEHLER $n · erwartet: $want · bekommen: $got"; F=1; fi; }
t 'Mitglied darf senden' '' as $BE authenticated "select from public.feedback_send('fehler', E'  Hier ruckelt es\nam See  ', '[[\"Version\",\"0.516.0\"]]')"
t 'noch 19 übrig' 19 as $BE authenticated 'select public.feedback_left()'
t 'wartendes Konto darf nicht senden' '*nicht freigegeben*' as $C authenticated "select public.feedback_send('idee','Hallo Welt','[]')"
t 'wartendes Konto: 0 übrig' 0 as $C authenticated 'select public.feedback_left()'
t 'ohne Anmeldung nicht aufrufbar' '*permission denied*' as '' anon "select public.feedback_send('idee','Hallo Welt','[]')"
t 'ohne Anmeldung kein Postfach' '*permission denied*' as '' anon 'select * from public.admin_feedback()'
t 'Mitglied liest die Tabelle nicht' '*permission denied*' as $BE authenticated 'select * from public.feedback'
t 'Mitglied schreibt nicht direkt' '*permission denied*' as $BE authenticated "insert into public.feedback(user_id,kind,body) values ('$BE','lob','direkt')"
t 'Admin liest die Tabelle auch nicht direkt' '*permission denied*' as $A authenticated 'select * from public.feedback'
for x in 'admin_feedback()' "admin_feedback_read('{1}')" 'admin_feedback_done(1,true)' 'admin_feedback_del(1)'; do t "Mitglied: $x gesperrt" '*keine Admin-Rechte*' as $BE authenticated "select public.$x"; done
t 'unbekannte Art' '*art unbekannt*' as $BE authenticated "select public.feedback_send('spam','Hallo Welt','[]')"
t 'leerer Text' '*text fehlt*' as $BE authenticated "select public.feedback_send('lob',E' \n ','[]')"
t 'zu langer Text' '*text zu lang*' as $BE authenticated "select public.feedback_send('lob',repeat('x',2001),'[]')"
t '2000 Zeichen gehen' '' as $BE authenticated "select from public.feedback_send('lob',repeat('ä',2000),'[]')"
t 'zu große Gerätedaten werden weggelassen' '' as $BE authenticated "select from public.feedback_send('idee','Riesige Angaben',jsonb_build_array(repeat('x',5000)))"
t 'Admin sieht 3, neueste oben, Text beschnitten, Name und E-Mail' 'idee|[]|Berta|berta@test.de;lob|[]|Berta|berta@test.de;fehler|[["Version", "0.516.0"]]|Berta|berta@test.de' as $A authenticated "select string_agg(kind||'|'||info||'|'||name||'|'||email,';') from public.admin_feedback()"
t 'Zeilenumbruch bleibt, Rand weg' 'Hier ruckelt es/am See' as $A authenticated "select replace(body,E'\n','/') from public.admin_feedback() where kind='fehler'"
as $A authenticated "select public.admin_feedback_read('{1,3}')" >/dev/null; t 'gelesen gemerkt' 2 as $A authenticated 'select count(*) from public.admin_feedback() where read_at is not null'
as $A authenticated "select public.admin_feedback_done((select max(id) from public.admin_feedback()),true)" >/dev/null
t 'erledigt steht hinten und gilt als gelesen' 'idee|true' as $A authenticated "select kind||'|'||(read_at is not null) from public.admin_feedback() offset 2"
as $A authenticated "select public.admin_feedback_done((select max(id) from public.admin_feedback()),false)" >/dev/null; t 'wieder geöffnet' 0 as $A authenticated 'select count(*) from public.admin_feedback() where done_at is not null'
as $A authenticated 'select public.admin_feedback_del(1)' >/dev/null; t 'gelöscht' 2 as $A authenticated 'select count(*) from public.admin_feedback()'
for i in $(seq 1 18); do as $BE authenticated "select public.feedback_send('lob','Nummer $i','[]')" >/dev/null; done
t 'Tagesgrenze' '*tagesgrenze*' as $BE authenticated "select public.feedback_send('lob','Nummer 21','[]')"
Q -c "update public.feedback set created_at=now()-interval '25 hours'"; t 'am nächsten Tag wieder 20' 20 as $BE authenticated 'select public.feedback_left()'
as $BE authenticated 'select public.delete_my_account()' >/dev/null; t 'Konto gelöscht: Meldungen weg' 0 as $A authenticated 'select count(*) from public.admin_feedback()'
exit $F
