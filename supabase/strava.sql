-- Hicore Ride 0.57.0: Strava-Verbindung je Konto und Upload-Status je Fahrt
-- Einmal im Supabase-Dashboard ausführen: SQL Editor › New query › alles einfügen › Run.
-- Darf mehrfach ausgeführt werden. Setzt konto.sql voraus (Tabelle rides).
--
-- Die Strava-Schlüssel (Tokens) liegen in strava_links. Die Tabelle hat Row Level Security
-- ohne eine einzige Regel und keine Rechte für anon/authenticated: das Spiel im Browser kann sie
-- weder lesen noch ändern. Nur die Edge Function "strava" (Service-Schlüssel) kommt heran.

create table if not exists public.strava_links (
  user_id uuid primary key references auth.users(id) on delete cascade,
  athlete_id bigint,
  athlete_name text,
  access_token text not null,
  refresh_token text not null,
  expires_at bigint not null,
  scope text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.strava_links enable row level security;
revoke all on public.strava_links from anon, authenticated;

-- Einmal-Kennungen für den Rücksprung von Strava (state), gelten 30 Minuten
create table if not exists public.strava_states (
  state text primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  ret text,
  created_at timestamptz not null default now()
);
alter table public.strava_states enable row level security;
revoke all on public.strava_states from anon, authenticated;

-- Upload-Status je Fahrt (schreibt nur die Edge Function, das Spiel liest ihn mit)
alter table public.rides add column if not exists strava_upload_id bigint;
alter table public.rides add column if not exists strava_activity_id bigint;
alter table public.rides add column if not exists strava_status text;
alter table public.rides add column if not exists strava_error text;

grant select, insert, update, delete on public.strava_links to service_role;
grant select, insert, update, delete on public.strava_states to service_role;
grant select, update on public.rides to service_role;
