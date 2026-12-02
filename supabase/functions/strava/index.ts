// Hicore Ride 0.57.0: Strava-Verbindung und Fahrten-Upload (Supabase Edge Function "strava")
// 0.60.2: Trennen erneuert vorher ein abgelaufenes Token (sonst blieb der Sportler bei Strava verbunden und belegte einen der 10 Plätze),
//         Admin kann Verbindungen anderer Konten aufheben (admin_strava, admin_disconnect), Verbinden nur mit freigegebenem Konto.
//
// Einrichten (Supabase-Dashboard): Edge Functions › Deploy a new function › Via Editor, Name "strava",
// diesen Text einfügen, Deploy. Danach in den Einstellungen der Funktion "Verify JWT" AUS
// (die Funktion prüft die Anmeldung selbst; der Rücksprung von Strava kommt ohne Anmeldung an).
// Secrets (Edge Functions › Secrets): STRAVA_CLIENT_ID, STRAVA_CLIENT_SECRET.
// SUPABASE_URL und SUPABASE_SERVICE_ROLE_KEY stellt Supabase selbst bereit.
// Tabellen: supabase/strava.sql.
//
// Ablauf: Spiel (angemeldet) → {a:"start"} → Strava-Login-Adresse mit Einmal-Kennung (state)
// → Strava leitet auf handy/strava.html → {a:"finish", state, code} → Tokens in strava_links.
// Nach der Fahrt: Spiel lädt FIT wie bisher in den Bucket "fit" → {a:"upload", ride} → Funktion
// holt die Datei selbst und schickt sie an Strava. Das Client Secret und die Strava-Tokens
// verlassen den Server nie.
//
// Bewusst ohne Imports (nur fetch), damit sie im Dashboard-Editor ohne Weiteres läuft und
// sich in Node testen lässt (quelle/tests/tstrava.js).

const env = (k: string) => (globalThis as any).Deno?.env?.get(k) ?? "";
const SB_URL = () => env("SUPABASE_URL").replace(/\/$/, "");
function svcKey(): string {
  const k = env("SUPABASE_SERVICE_ROLE_KEY");
  if (k) return k;
  try { const j = JSON.parse(env("SUPABASE_SECRET_KEYS") || "{}"); return j.default || Object.values(j)[0] || ""; } catch (_) { return ""; }
}
const STRAVA = "https://www.strava.com";
const CB_OK = /^https:\/\/hicore77\.github\.io\/|^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?\//;

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const out = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { ...CORS, "Content-Type": "application/json" } });
class Fehler extends Error { code: string; status: number; constructor(code: string, msg: string, status = 400) { super(msg); this.code = code; this.status = status; } }

// ---- Supabase (Service-Schlüssel, umgeht RLS) ----
function sbH(extra: Record<string, string> = {}) { const k = svcKey(); return { apikey: k, Authorization: "Bearer " + k, ...extra }; }
async function rest(method: string, path: string, body?: unknown, prefer?: string) {
  const h: Record<string, string> = sbH({ "Content-Type": "application/json" });
  if (prefer) h.Prefer = prefer;
  const r = await fetch(SB_URL() + "/rest/v1/" + path, { method, headers: h, body: body === undefined ? undefined : JSON.stringify(body) });
  const t = await r.text();
  if (!r.ok) {
    if (/strava_|does not exist|schema cache|column/i.test(t)) throw new Fehler("db", "Datenbank für Strava fehlt (supabase/strava.sql im SQL Editor ausführen).", 500);
    throw new Fehler("db", "Datenbankfehler " + r.status + ": " + t.slice(0, 200), 500);
  }
  return t ? JSON.parse(t) : null;
}
async function userFrom(req: Request): Promise<{ id: string }> {
  const a = req.headers.get("authorization") || "";
  const tok = a.replace(/^Bearer\s+/i, "");
  if (!tok || tok.startsWith("sb_")) throw new Fehler("auth", "Nicht angemeldet.", 401);
  const r = await fetch(SB_URL() + "/auth/v1/user", { headers: { apikey: env("SUPABASE_ANON_KEY") || svcKey(), Authorization: "Bearer " + tok } });
  if (!r.ok) throw new Fehler("auth", "Anmeldung abgelaufen. Bitte im Spiel neu anmelden.", 401);
  const u = await r.json();
  if (!u || !u.id) throw new Fehler("auth", "Nicht angemeldet.", 401);
  return u;
}

// ---- Strava ----
function cfg() {
  const id = env("STRAVA_CLIENT_ID"), sec = env("STRAVA_CLIENT_SECRET");
  if (!id || !sec) throw new Fehler("cfg", "Strava-Schlüssel fehlen in Supabase (Edge Functions › Secrets: STRAVA_CLIENT_ID, STRAVA_CLIENT_SECRET).", 500);
  return { id, sec };
}
async function stravaToken(params: Record<string, string>) {
  const { id, sec } = cfg();
  const r = await fetch(STRAVA + "/oauth/token", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams({ client_id: id, client_secret: sec, ...params }) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || !j.access_token) {
    const m = JSON.stringify(j).slice(0, 200);
    if (r.status === 400 || r.status === 401) throw new Fehler(params.grant_type === "refresh_token" ? "relink" : "strava", params.grant_type === "refresh_token" ? "Strava-Verbindung abgelaufen oder widerrufen. Bitte neu verbinden." : "Strava hat die Anmeldung abgelehnt (" + m + "). Client-ID/Secret prüfen.", 400);
    throw new Fehler("strava", "Strava antwortet nicht (" + r.status + ").", 502);
  }
  return j;
}
async function link(uid: string) {
  const rows = await rest("GET", "strava_links?select=*&user_id=eq." + uid);
  return rows && rows[0] || null;
}
async function accessToken(uid: string): Promise<string> {
  const L = await link(uid);
  if (!L) throw new Fehler("nolink", "Nicht mit Strava verbunden.", 400);
  if (+L.expires_at > Date.now() / 1000 + 300) return L.access_token;
  let j;
  try { j = await stravaToken({ grant_type: "refresh_token", refresh_token: L.refresh_token }); }
  catch (e) { if (e instanceof Fehler && e.code === "relink") await rest("DELETE", "strava_links?user_id=eq." + uid); throw e; }
  await rest("PATCH", "strava_links?user_id=eq." + uid, { access_token: j.access_token, refresh_token: j.refresh_token || L.refresh_token, expires_at: j.expires_at, updated_at: new Date().toISOString() });
  return j.access_token;
}
// Verbindung bei Strava aufheben (gibt den Sportler-Platz frei) und Tokens löschen
async function deauth(uid: string): Promise<boolean> {
  const L = await link(uid);
  if (!L) return false;
  let tok = L.access_token;
  try { tok = await accessToken(uid); } catch (_) { /* widerrufen: dann ist der Platz schon frei */ }
  try { await fetch(STRAVA + "/oauth/deauthorize", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams({ access_token: tok }) }); } catch (_) { /* egal */ }
  await rest("DELETE", "strava_links?user_id=eq." + uid);
  return true;
}
async function isAdmin(uid: string): Promise<boolean> {
  try { const r = await rest("GET", "app_admins?select=user_id&user_id=eq." + uid); return !!(r && r.length); } catch (_) { return false; }
}
// Freigegeben? (supabase/freigabe.sql). Fehlt die Tabelle, gilt jedes Konto als frei.
async function approved(uid: string): Promise<boolean> {
  if (await isAdmin(uid)) return true;
  try { const r = await rest("GET", "app_users?select=status&user_id=eq." + uid); return !!(r && r[0] && r[0].status === "frei"); } catch (_) { return true; }
}
async function sapi(tok: string, method: string, path: string, body?: BodyInit) {
  const r = await fetch(STRAVA + "/api/v3" + path, { method, headers: { Authorization: "Bearer " + tok }, body });
  const j = await r.json().catch(() => ({}));
  return { r, j };
}
const actFromErr = (e: string) => { const m = /activities\/(\d+)/.exec(e || ""); return m ? +m[1] : null; };

// Upload-Antwort von Strava in den Fahrt-Datensatz übernehmen
async function noteUpload(uid: string, ride: string, j: any) {
  const err = j.error ? String(j.error) : "";
  const dup = /duplicate/i.test(err);
  const act = j.activity_id || (dup ? actFromErr(err) : null);
  const st = act ? (dup ? "duplicate" : "done") : err ? "error" : "processing";
  const row: Record<string, unknown> = { strava_status: st, strava_error: st === "error" ? err.replace(/<[^>]+>/g, "").slice(0, 300) : null };
  if (j.id) row.strava_upload_id = j.id;
  if (act) row.strava_activity_id = act;
  await rest("PATCH", "rides?id=eq." + ride + "&user_id=eq." + uid, row);
  return { status: st, activity: act, upload: j.id || null, error: row.strava_error };
}
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

// ---- Aktionen ----
async function handle(req: Request, b: any) {
  const a = String(b.a || "");
  if (a === "ping") {
    const c = { url: !!SB_URL(), service: !!svcKey(), client_id: !!env("STRAVA_CLIENT_ID"), secret: !!env("STRAVA_CLIENT_SECRET"), tables: false };
    try { await rest("GET", "strava_links?select=user_id&limit=1"); c.tables = true; } catch (_) { /* fehlt */ }
    return out({ ok: c.url && c.service && c.client_id && c.secret && c.tables, ...c });
  }
  if (a === "finish") {
    // Rücksprung von Strava (handy/strava.html), ohne Anmeldung: state verbindet ihn mit dem Konto
    const state = String(b.state || ""), code = String(b.code || ""), scope = String(b.scope || "");
    if (!/^[A-Za-z0-9_-]{16,80}$/.test(state)) throw new Fehler("state", "Ungültiger Rücksprung. Bitte im Spiel erneut „Mit Strava verbinden“ tippen.");
    const rows = await rest("GET", "strava_states?select=*&state=eq." + state);
    const S = rows && rows[0];
    if (!S) throw new Fehler("state", "Dieser Strava-Rücksprung ist schon benutzt oder unbekannt. Im Spiel nachsehen, ob die Verbindung steht, sonst erneut verbinden.");
    await rest("DELETE", "strava_states?state=eq." + state);
    if (Date.now() - Date.parse(S.created_at) > 30 * 60e3) throw new Fehler("state", "Zu lange gewartet (über 30 Minuten). Bitte im Spiel erneut verbinden.");
    if (b.error) throw new Fehler("denied", "Strava-Zugriff wurde nicht erlaubt.");
    if (!/activity:write/.test(scope)) throw new Fehler("scope", "Bei Strava muss „Aktivitäten hochladen“ erlaubt werden. Bitte erneut verbinden und den Haken setzen.");
    const j = await stravaToken({ grant_type: "authorization_code", code });
    const at = j.athlete || {};
    await rest("POST", "strava_links?on_conflict=user_id", {
      user_id: S.user_id, athlete_id: at.id || null, athlete_name: [at.firstname, at.lastname].filter(Boolean).join(" ") || null,
      access_token: j.access_token, refresh_token: j.refresh_token, expires_at: j.expires_at, scope, updated_at: new Date().toISOString(),
    }, "resolution=merge-duplicates,return=minimal");
    return out({ ok: true, name: [at.firstname, at.lastname].filter(Boolean).join(" "), ret: S.ret || null });
  }

  const u = await userFrom(req);
  if (a === "status") {
    const L = await link(u.id);
    return out({ linked: !!L, name: L && L.athlete_name || null, athlete: L && L.athlete_id || null });
  }
  if (a === "start") {
    if (!(await approved(u.id))) throw new Fehler("wartet", "Dein Konto ist noch nicht freigegeben.", 403);
    const { id } = cfg();
    const cb = String(b.cb || ""), ret = String(b.ret || "");
    if (!CB_OK.test(cb)) throw new Fehler("cb", "Ungültige Rücksprung-Adresse.");
    const raw = crypto.getRandomValues(new Uint8Array(24));
    const state = btoa(String.fromCharCode(...raw)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
    await rest("DELETE", "strava_states?created_at=lt." + new Date(Date.now() - 3600e3).toISOString());
    await rest("POST", "strava_states", { state, user_id: u.id, ret: CB_OK.test(ret) ? ret.slice(0, 500) : null }, "return=minimal");
    const q = new URLSearchParams({ client_id: id, redirect_uri: cb, response_type: "code", approval_prompt: "auto", scope: "activity:write", state });
    return out({ url: STRAVA + "/oauth/authorize?" + q });
  }
  if (a === "disconnect") {
    await deauth(u.id);
    return out({ ok: true });
  }
  if (a === "admin_strava" || a === "admin_disconnect") {
    if (!(await isAdmin(u.id))) throw new Fehler("admin", "Keine Admin-Rechte.", 403);
    if (a === "admin_strava") {
      const rows = await rest("GET", "strava_links?select=user_id,athlete_name");
      return out({ links: (rows || []).map((r: any) => ({ user_id: r.user_id, name: r.athlete_name || null })) });
    }
    const uid = String(b.uid || "");
    if (!/^[0-9a-f-]{36}$/i.test(uid)) throw new Fehler("uid", "Ungültiges Konto.");
    return out({ ok: true, removed: await deauth(uid) });
  }
  if (a === "upload" || a === "check") {
    const ride = String(b.ride || "");
    if (!/^[0-9a-f-]{36}$/i.test(ride)) throw new Fehler("ride", "Ungültige Fahrt.");
    const rows = await rest("GET", "rides?select=*&id=eq." + ride + "&user_id=eq." + u.id);
    const R = rows && rows[0];
    if (!R) throw new Fehler("ride", "Fahrt nicht im Konto gefunden (noch nicht hochgeladen?).", 404);
    if (R.strava_activity_id) return out({ status: R.strava_status || "done", activity: R.strava_activity_id, upload: R.strava_upload_id });
    const tok = await accessToken(u.id);
    let res;
    if (a === "check" || (R.strava_upload_id && R.strava_status === "processing" && !b.force)) {
      if (!R.strava_upload_id) return out({ status: R.strava_status || "none" });
      const { r, j } = await sapi(tok, "GET", "/uploads/" + R.strava_upload_id);
      if (r.status === 401) throw new Fehler("relink", "Strava-Verbindung widerrufen. Bitte neu verbinden.", 400);
      res = await noteUpload(u.id, ride, j);
    } else {
      const f = await fetch(SB_URL() + "/storage/v1/object/fit/" + (R.fit_path || u.id + "/" + ride + ".fit"), { headers: sbH() });
      if (!f.ok) throw new Fehler("fit", "FIT-Datei der Fahrt nicht gefunden.", 404);
      const fit = new Uint8Array(await f.arrayBuffer());
      const fd = new FormData();
      fd.append("file", new Blob([fit], { type: "application/octet-stream" }), "hicore-ride-" + ride.slice(0, 8) + ".fit");
      fd.append("data_type", "fit");
      fd.append("name", "Hicore Ride" + (R.world_name ? ": " + R.world_name : ""));
      fd.append("description", "Indoor gefahren in Hicore Ride" + (R.km ? " · " + (+R.km).toFixed(1).replace(".", ",") + " km" : "") + (R.elev_m ? " · " + R.elev_m + " hm" : ""));
      fd.append("sport_type", "VirtualRide");
      /* 0.64.0: kein trainer=1 mehr. Strava blendet bei Trainer-Fahrten die Karte in der Detailansicht aus; VirtualRide ohne das Kennzeichen zeigt sie wie bei Zwift und zählt trotzdem als virtuelle Fahrt. */
      fd.append("external_id", "hicore-ride-" + ride);
      const { r, j } = await sapi(tok, "POST", "/uploads", fd);
      if (r.status === 401) { throw new Fehler("relink", "Strava lehnt den Zugriff ab. Bitte neu verbinden (Haken „Aktivitäten hochladen“ setzen).", 400); }
      if (r.status === 429) throw new Fehler("limit", "Strava-Limit erreicht. In 15 Minuten erneut versuchen.", 429);
      if (!r.ok) throw new Fehler("strava", "Strava-Upload fehlgeschlagen (" + r.status + "): " + JSON.stringify(j).slice(0, 200), 502);
      res = await noteUpload(u.id, ride, j);
    }
    // kurz auf die Verarbeitung warten (Strava braucht meist wenige Sekunden)
    for (const w of [1500, 2500, 4000]) {
      if (res.status !== "processing" || !res.upload || b.nowait) break;
      await sleep(w);
      const { j } = await sapi(tok, "GET", "/uploads/" + res.upload);
      res = await noteUpload(u.id, ride, j);
    }
    return out(res);
  }
  throw new Fehler("a", "Unbekannte Aktion.");
}

export async function serve(req: Request): Promise<Response> {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return out({ error: "Nur POST." }, 405);
  let b: any = {};
  try { b = await req.json(); } catch (_) { /* leer */ }
  try { return await handle(req, b); }
  catch (e) {
    if (e instanceof Fehler) return out({ error: e.message, code: e.code }, e.status);
    console.error(e);
    return out({ error: "Serverfehler: " + String((e as Error)?.message || e).slice(0, 200), code: "x" }, 500);
  }
}

(globalThis as any).Deno?.serve?.(serve);
