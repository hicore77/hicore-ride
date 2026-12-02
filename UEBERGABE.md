# Hicore Ride: Übergabe (aktueller Stand)

Stand: 02.12.2026. Online (main): **0.60.2** (Strava-Plätze sauber freigeben). Davor 0.60.1 (Menü umsortiert, Browser-Hinweis je Gerät), 0.60.0 (Fahren nur mit freigegebenem Konto), 0.59.0 (einfachere Einstellungen, Prüfschalter nur für Admin), 0.58.0 (Welten nur für Admin), 0.57.0 (Fahrten automatisch zu Strava), 0.56.0 (Einbahnstraßen aus OSM, Netzverkehr), 0.55.0 (Straßenbild normaler Häuser Dresdner/Äußere Weberstraße), 0.54.0 (Kreuzungen als Asphaltfläche), 0.53.0 (Amtsgericht Lessingstraße 1), 0.52.0 (Dresdner/Äußere Weberstraße: zwei Eckvillen, Eckhaus Ä. W. 70, gelbe Klinkerfabrik), 0.51.0 (Theodor-Körner-Allee), 0.50.1 (Treppe Polizeirevier endet vor der Straße), 0.50.0 (Ottokarplatz). Davor 0.49.0 (Stadtbad, Eckbau Milchstraße), 0.48.0 (Weberkirche, Sankt Jakob, Villen Dr.-Brinitzer-Straße, Fußgängerampel entschärft).
Diese Datei ist bewusst kurz und enthält nur, was ein neuer Thread zum Weiterarbeiten braucht.
Alles Ältere (Entscheidungsgeschichte, frühere Versionen, Hardware-Details, Asset-Herkunft) steht in **`docs/ARCHIV.md`**. Nur bei Bedarf gezielt darin suchen (`grep`), nicht ganz lesen.

**Arbeitsweise seit 24.11.:** Ein Thread pro Schritt bzw. Version. Am Ende jeder Version diese Datei aktualisieren: Stand, Versionsnotizen (nur die letzten 3, ältere nach `docs/ARCHIV.md` verschieben), nächster Schritt. Ziel: höchstens ca. 200 Zeilen.

---

## 1. Worum es geht

- Zwift-ähnliches Indoor-Radspiel im Browser. Three.js r187 mit WebGPU (Rückfall WebGL 2), eine große HTML-Datei plus Datenpakete, Bluetooth über Web Bluetooth.
- Hauptwelt **Zittauer Gebirge**: echtes OSM-Straßennetz (ca. 180 km), echte Höhen, Kreuzungen, Kreisel, Verkehr, Bahn, Wahrzeichen, Wetter. Weitere Welten: Sonneninsel, Elbsandstein. Hügelland und Alpenpass sind seit 0.24.5 ausgeblendet (Hicore 26.11.), Code bleibt.
- Zielgruppe: Hicore selbst und Freunde (Multiplayer über Supabase Realtime). Später eventuell öffentlich, Abo-Idee nicht entschieden.
- Bleibt im Browser (Entscheidung 19.11.). Keine Markenlogos, keine Google-/Esri-Bilder, kein Nachbau fremder Spiele.
- Hauptgerät: **iPad Air M1**, Bluetooth nur in der App **Bluefy**. Watt/Kadenz über Stages-Powermeter, Puls über Wahoo TICKR X. Elite Drivo (Name „DR“, Firmware 026) hat kein FTMS, liefert echte Watt/Kadenz über Cycling Power (seit 0.25.1 in Bluefy verbindbar); Steigung steuert seit 0.25.3 den Widerstand über Elites Kanal (kein ERG).

## 2. Links

- Spiel: https://hicore77.github.io/hicore-ride/webgpu-spiel/
- Vorschau-Bilder: https://hicore77.github.io/hicore-ride/vorschau/
- Repo: https://github.com/hicore77/hicore-ride (öffentlich, Branch `main`)
- Supabase (Multiplayer): `https://snpmmskruuzqrvvsdztz.supabase.co`, nur der publishable Key steht im Code.
- Notion: „Hicore – KI-Wissensbackup & Kontextarchiv“, Seite 04 = Hicore Ride. Ergebnisse dort nachtragen.

## 3. Hicores Regeln (immer gültig)

**Kommunikation**
- Anrede „Hicore“, Deutsch, du, kurz, direkt, Ergebnisse zuerst. Schwächen offen ansprechen.
- Bilder nicht in den Thread, sondern auf die **Vorschau-Seite** (`vorschau/`, nummeriert, neuester Abschnitt oben).
- Links immer komplett klein (`hicore-ride`).
- Er testet abends am iPad, schreibt oft per Sprache (Tippfehler wie „Polyheaven“, „Fixfield“ = Higgsfield).

**Geld und Freigaben**
- Nie automatisch nachkaufen. Higgsfield (seit 27.11. Ultra, 3.000 Credits/Monat): bis 100 Credits je Aufgabe ohne Rückfrage, danach immer Verbrauch und Restguthaben nennen; darüber erst Kosten nennen und fragen. Stand 29.11.: 2.692 Credits.
- Senden, Buchen, Kaufen, Löschen nur mit Zustimmung. Keine Secrets ins Repo (Gemini-Schlüssel bleibt im Browser, Mapillary-Token in der Higgsfield-Sandbox).

**Arbeitsweise**
- Selbstständig abarbeiten, nach jeder Änderung testen, dann veröffentlichen.
- Neue Version = Versionsnummer im Menü, Commit, Vorschaubilder. Schema 0.x.y (kleine Schritte 0.12.1, größere 0.13.0).
- Riskante Grafikumstellungen **umschaltbar** bauen, alt bleibt erhalten.
- Modell: Hicore bleibt bei Opus.

**Straßennetz** (für jede neue Straße, Kreuzung, jeden Kreisel)
- Straßen enden genau im Kreuzungspunkt, Entscheidung erst dort, kein Sprung beim Umschalten.
- Kreisel = eigene Ringstraße, gegen den Uhrzeigersinn, nie abkürzen.
- Fahrlinie immer rechts auf der Fahrbahn. Kreuzungen genau eine Höhe, keine Höhensprünge.
- Danach `tturn`, `tjump` (`RBP=32`), `tjun` und eine Draufsicht.
- Sackgassen sichtbar, aber ohne Abbiegehinweis (außer Lausche, Hochwald). Seit 0.15.0 sind Wege befahrbar (je nach Rad).
- Pflicht-Straßentests laufen mit `window.GADJ='R'` auf dem reinen Straßennetz (in den Tests gesetzt). Für Wege: `twjun.js`.

**Optik, Ton, Verkehr**
- Straßenrand feines Gras, innerorts Pflaster/Splitt. Dachüberstände ca. 25 cm. Bäume nur, wo sie real stehen.
- Jedes reale Haus nur einmal. Higgsfield-3D nur für markante Bauten, sonst Hausbaukasten. Kein Türkis bei Umgebindehäusern.
- Kein Ketten-/Freilaufgeräusch. Geräusche nur mit sichtbarem Anlass.
- Verkehr außerorts 80–100, innerorts 40–50 km/h, keine Unfälle, Überholer warten oder brechen ab.
- Segment-Bestzeiten nur mit echtem Trainer, nie im Demo-Modus.

## 4. Architektur, Build, Tests, Veröffentlichen

**Code** (alles im Repo):
- `quelle/gpu/src.html`: der gesamte Spielcode (ca. 6.900 sehr lange Zeilen). Nur gezielt mit `grep -n` suchen, nie ganz lesen.
- `quelle/build_gpu.py` baut `quelle/gpu/index.html`, `gpu/data/`, `gpu/props/`.
- `quelle/gpu/three187gpu.js`: three-Bundle (aus `entry_gpu.js`, esbuild).
- Weltdaten Zittau unter `quelle/zg2/` (y in der Welt = Höhe über NN minus 300 m), Texturen `texjpg/` und `texjpg_ph/`, Modelle `props/`, Geräusche `sfx/`.
- Veröffentlichtes Spiel: `webgpu-spiel/`. Vorschau: `vorschau/`. Root-`index.html` ist das alte r128-Spiel (eingefroren).

**Wichtige Stellen in `src.html`**
- `gpuFx()`: baut aus Material-Markierungen TSL-Knoten (Gelände, Straße nass, Wind, Überblendung, Schnee).
- `snowKind()` / `SNOW`-Uniforms: Schnee je Materialart (siehe Abschnitt 5).
- **Wichtig (gelernt in 0.12.0):** Normale TSL-Uniforms (`GU`) werden auf unbewegten Meshes (Gelände, Häuser, Straßen) nach dem ersten Kompilieren nicht mehr aktualisiert. Werte, die sich zur Laufzeit ändern, mit `GUR()` anlegen (renderGroup) und nach Änderung `GURtouch()` aufrufen. `WET` und `SNOW` laufen schon so. `WIND.t` auf dem Gelände vermutlich noch betroffen.
- In `gpuFx` liefert `normalWorld` im colorNode keine brauchbaren Werte, dort `normalWorldGeometry` nehmen.
- `ATMO` (Tageszeit, Wetter, Regen, Flocken, Blitze), `RWX` (echtes Wetter über Open-Meteo), Menüs `#tod`, `#wx`, `#snow`, `#snowRd`.

**Bauen und testen**
```bash
cd quelle && python3 build_gpu.py
cd tests
node terr2.js        # Seitenfehler, muss "none" ausgeben (liefert quelle/gpu über serve.js aus, kein eigener Server nötig)
node tturn.js; RBP=32 node tjump.js; node tjun.js   # nach Straßenänderungen (brauchen Server auf 127.0.0.1:8765)
W=dolo KM=5 V=11 PRE='window.__SKIP=100' node truck.js   # Ruckler: Zeit/Upload je Bild beim Abfahren (0.36.0)
W=dolo KM=1.2 V=12 RND=2 node truck.js                    # dazu jedes 2. Bild zeichnen und neue Pipelines listen (async false = Haken), 0.36.1
node tlatewarm.js                                          # neues Objekt 30 m voraus: darf keine synchrone Pipeline erzeugen (0.36.1)
node tamp.js; node tow.js; node tblitz.js; node tfix452.js                                  # Ampeln (Anlagen, Halten, Stau, Querverkehr, Kosten) und Einbahn (0.45.0)
python3 ../werkzeuge/ringbau_bild.py weber bild.png 255 8 55   # Prüfbild Ring-Gebäude ohne GPU (RB_GEO; Namen: park ring6 turn theater hs polizei gym bhf weber jakob tb24 db4 villen)
node tsbild.js; node tringbau.js; node tbrems.js; node tstrasse.js                            # Ring-Gebäude (Netze, Kachel-Kästen weg) / Bremsgründe Theaterring→Töpferberg (0.48.0)
OUT=plan.json node tampplan.js                             # Lageplan der Ampeln als JSON für Draufsichten (0.45.0)
W=zittau GFX=0.5 IPAD=1 node tktxmem.js                    # Grafikspeicher je Textur/Herkunft am See, IPAD=1 wie am iPad (0.37.0/0.38.0)
START=0 node timpdepth.js; START=0 WGPU=1 node timpdepth.js   # Bildbaum-Atlas zeilenweise vs. alt gleich? (0.38.0, ohne Fahrt je ca. 5 min)
CFG='[["name","wx","snow","snowRd","tod"]]' PL='["Jonsdorf"]' OUT=… node tsnow.js   # Schnee-Renderbilder
OUT=… MODES=rut,forest,gravel,path,top PL=Jonsdorf SN=keine node tways.js   # Wege-Kontrollbilder (0.14.0)
```
- Alle Cloud-Tests laufen mit `?gl=1` (WebGL 2, Software-Rendering, 10–25 min je Lauf, im Hintergrund starten). Echtes WebGPU nur auf Hicores iPad.
- Im Cloud-Container ließ sich am 24.11. kein eigener `python3 -m http.server` starten (vom Auto-Modus abgelehnt). Deshalb `tests/serve.js`: Playwright liefert die Dateien über `page.route` direkt aus. Umgestellt sind terr2, tturn, tjump, tjun sowie die neuen tperf, tcar, ttree, tkreuz; ältere Tests lassen sich genauso umstellen.
- Blockiert aus der Cloud: github.io, Open-Meteo, Poly Haven, Overpass. Weg dorthin: Higgsfield-Sandbox (`sandbox_exec`).

**Veröffentlichen**
```bash
cp quelle/gpu/index.html webgpu-spiel/
rm -rf webgpu-spiel/data webgpu-spiel/props && cp -r quelle/gpu/data quelle/gpu/props webgpu-spiel/
# Version in src.html ("Version 0.x.y Beta"), Bilder nach vorschau/ + Eintrag oben in vorschau/index.html
# commit + push auf main; Pages aktualisiert sich nach 1–2 Minuten
```

## 5. Aktueller Stand

**Letzte Versionen**

| Version | Inhalt |
|---|---|
| **0.60.0** | **Fahren nur mit Konto, neue Konten erst nach Freigabe durch den Admin (Konto-Fenster „Admin: Konten“)** |
| 0.59.0 | **Einfachere Einstellungen: Prüf-, Versuchs- und Diagnoseschalter nur für den Admin, für alle anderen Standardwerte; Gruppenfahrt nur angemeldet** |
| 0.58.0 | **Welten freischalten: Admin sieht alle Welten, alle anderen nur die freigegebenen (Start Sonneninsel), Freigabe im Konto-Fenster** |

**0.60.2 Strava-Plätze** (Heiko 02.12. 19:37: wird beim Löschen eines Nutzers ein Strava-Platz frei?): Strava zählt nur verbundene Sportler (max. 10), frei wird ein Platz erst durch `oauth/deauthorize`. Fehler bis 0.60.1: „Trennen“ schickte das gespeicherte, oft abgelaufene Token (gilt 6 h), Strava lehnte still ab, der Sportler blieb verbunden. Jetzt Edge Function `deauth()`: erst Token erneuern, dann abmelden, dann `strava_links` löschen. Neu `admin_strava` (Liste) und `admin_disconnect` (fremde Verbindung trennen), beide nur Admin (`app_admins`); `start` nur für freigegebene Konten (`app_users`, fehlt die Tabelle = frei). Spiel: „Admin: Konten“ zeigt „Strava: n von 10 Plätzen belegt“, je Konto „· Strava“ und „Strava trennen“; Sperren/Ablehnen trennt automatisch. Konto löschen im Spiel trennte schon vorher. Achtung: ein Konto direkt im Supabase-Dashboard löschen löscht nur die Tokens (Cascade), der Strava-Platz bleibt belegt, deshalb vorher „Strava trennen“. Die Funktion muss Heiko im Dashboard neu einfügen (`/mnt/project-files/admin/strava-funktion.ts`). Test: `tstrava.js` Teil 1 jetzt 29.

**0.60.1 Menü umsortiert** (Heiko 02.12. 19:20–19:27): Handy-Fernbedienung und Trainer-Einstellungen (Schwierigkeit, Watt-Glättung, Watt-Korrektur) im Reiter Geräte; Einstellungsseite „Training“ nur noch Bots + Trainingsmodus; Seite „Welt“ aufgelöst: Badegäste/FKK als Kasten `zgOpts` im Reiter Welt, nur bei gewähltem Zittauer Gebirge (`renderWorlds`), „Alle Welten freischalten“ (Admin) darunter. Bluetooth-Hinweis `btHint()` nur ohne Web Bluetooth: iPhone/iPad → Bluefy, Android → Chrome, sonst (Mac/Windows) → Chrome oder Edge.

**0.60.0 Fahren nur mit freigegebenem Konto** (Heiko 02.12. 18:37/18:39: neue Nutzer erst nach seinem OK; anmelden Pflicht, „sonst kann jeder mit dem Link fahren und farmen“)
- Server `supabase/freigabe.sql` (auch `/mnt/project-files/admin/freigabe.sql`, einmal im SQL Editor, nichts einzutragen): `app_users` (wartet/frei/abgelehnt, RLS ohne Regeln + revoke), Trigger `app_users_new` auf `auth.users` (neues Konto = wartet), beim ersten Lauf alle bestehenden Konten = frei. Funktionen `is_approved()`, `my_status()` (admin/frei/wartet/abgelehnt), `admin_users()`, `admin_set_user(uid, st)` (nur Admin, nicht sich selbst). RLS: Profil anlegen/ändern, Fahrt anlegen, Bestzeiten, FIT hochladen nur mit `is_approved()`. Geprüft in lokaler Postgres 16 mit nachgebautem auth/storage (zweimal ausführbar, Sperren greifen).
- Spiel `GATE` nach `ADMUI` in `src.html`: ohne Anmeldung/Freigabe Klasse `gated` am Menü (Losfahren-Zeile weg), Kasten `gateBox` mit Text und „Anmelden oder registrieren“ bzw. „Erneut prüfen“; `start()` bricht ab. Konto-Fenster: Hinweis `accGate`, Strava und Fahrten (`accFull`, `accFull2`) ausgeblendet, kein Abgleich (`pushProf`, `sync`, `bestPush`, `flushQ` prüfen `GATE.can()`), keine Gruppenfahrt. Admin: Abschnitt „Admin: Konten“ (`accUsr`) mit Freigeben/Ablehnen/Sperren, Konto-Knopf zeigt „· n neu“ (Abruf beim Login, Konto-Fenster, Menü).
- Kein Aussperren: Admin über `WA.admin`-Merker immer frei; Status je Konto in `hicoreRide.appr`, Freigegebene fahren bei Serverausfall weiter; `my_status` fehlt (SQL nicht ausgeführt) = Anmeldung reicht.
- Nur Oberflächensperre, Daten öffentlich (Heiko bekannt). Keine Benachrichtigung per Mail (bräuchte Mailversand in Supabase), nur der Hinweis am Konto-Knopf.
- Heiko 02.12. ca. 19:35 MEZ: SQL ausgeführt, klappte. Test mit Testkonto und abgemeldet steht aus.
- Cloud-Tests: auf 127.0.0.1/localhost ist die Sperre aus (sonst bräuchten alle Tests ein Konto), `window.GATE_TEST=1` schaltet sie dort ein. Alt: `window.OLD_GATE`. Prüfen: `node tests/tfrei.js` 15/15; `tadm` 22/22, `twa` 19/19, `tstrava` ok, `tacc` bis auf „Doppelte Registrierung: Hinweis“ (schon auf 0.59.0 so: späte Abgleich-Meldung überschreibt den Hinweis, Zeitproblem im Test). `tacc`/`tstrava` setzen jetzt `SHOW_ADMIN=1` (Code per E-Mail ist Admin-Knopf).

**0.59.0 Einfache Einstellungen** (Heiko 02.12. 18:32: normale Nutzer nur Trikot, Welt, Grafik und ein paar kleine Dinge; Prüfsachen nur für ihn)
- `ADMUI` direkt nach `WA` in `src.html`, gleiche Erkennung wie 0.58.0 (`WA.admin`; Tabelle fehlt = alles sichtbar). Elemente mit `class="admOnly"` sind für Nicht-Admins per CSS (`body:not(.isAdm)`) ausgeblendet, nichts gelöscht.
- Nur Admin: Texturen komprimiert, Versuch Sonneninsel, Bodentexturen, Bloom, Auflösung automatisch, „Alle Welten freischalten“, KI-Schlüssel (Gemini), Bluetooth-Protokoll im Reiter Geräte, „Ohne Trainer testen“ („Losfahren“ ohne Trainer startet ohnehin die Simulation), „Code per E-Mail“ im Anmeldefenster, Leistungstest durch Antippen der FPS-Anzeige, CPU/Ruckler/Prozent in der FPS-Anzeige, „Grafik: WebGPU …“ in der Kopfzeile.
- Für alle: Welt, Tageszeit/Wetter/Schnee, Fahrrad, Gruppenfahrt, Handy-Fernbedienung, Datenquellen, Geräte, Gewicht/Trikot, Training (Schwierigkeit, Watt-Glättung, Watt-Korrektur, Bots, **Trainingsmodus**, von „Welten“ hierher verschoben), Grafikqualität, FPS-Anzeige (für Nicht-Admins ohne gespeicherten Wert aus), Anzeige-Schalter, Ton, Seite „Welt“ (Badegäste, FKK), Konto, Strava.
- Nicht-Admins bekommen die Standardwerte (komprimiert an, Versuch alt, Poly Haven, Bloom an, Auflösung automatisch an, nicht alles freigeschaltet); gespeicherte Werte bleiben unangetastet, der Admin bekommt sie zurück (`ADMUI.force`, auch nach Profilabgleich). `TEX_NEU`, `VERS`, `KZ` lesen localStorage nur für den Admin, URL-Parameter wirken für alle.
- Gruppenfahrt (Heiko 18:37) nur angemeldet: Kasten `mpBox` erst nach Anmeldung, `MP.allowed()`, automatisches Wiederbeitreten wartet bis 20 s auf die Anmeldung, Abmelden verlässt den Raum. Nur Oberfläche (Realtime-Kanäle sind öffentlich). Alt: `window.OLD_MPANY`.
- Testen: `window.SHOW_ADMIN=1`, alt: `window.OLD_ADMUI`. Prüfen: `node tests/tadm.js` (Besucher, Nutzer, Admin, Neuladen, Abmelden, ohne Tabelle, SHOW_ADMIN), 22/22 ok; `twa.js` 19/19, `terr2` ohne neue Fehler.
- Offen: Heiko prüft am iPad und sortiert einzelne Punkte um.

**0.58.0 Welten freischalten** (Heiko 02.12. 17:07: Admin sieht alle Welten, alle anderen nur die Sonneninsel; er schaltet weitere frei)
- Server `supabase/welten.sql` (einmal im SQL Editor, Heiko trägt dort seine Spiel-E-Mail ein): `app_admins` (RLS ohne Regeln + revoke, nur im SQL Editor beschreibbar), `is_admin()` (security definer, nur für sich selbst), `world_access` (world, open; lesen anon+authenticated, schreiben nur `is_admin()`). Start: nur `insel` offen.
- Spiel: `WA` neben `wVis` in `src.html`. `wVis` = nicht `hidden` **und** `WA.ok` (Admin, oder Welt offen). Freigaben per REST mit publishable Key beim Start (`WA.load`), Admin per `rpc('is_admin')` bei jedem Kontowechsel (`ACC.ui` → `WA.check`). Zwischenspeicher `hicoreRide.wacc` (offene Welten) und `hicoreRide.wadm` (Konto-ID des Admins, gilt nur, solange dieselbe Sitzung gespeichert ist): ohne Server bleibt Heiko Admin, neue Besucher sehen nur die Sonneninsel. Tabelle fehlt (404/PGRST205) = alle Welten wie vorher, damit sich vor dem SQL niemand aussperrt. Ersatzwelt `wFallback()` (Sonneninsel), umgestellt wird nur im Menü, nie während Laden/Fahrt. Nicht-Admins sehen „Weitere Welten sind in Vorbereitung.“
- Konto-Fenster: Abschnitt „Admin: Welten“ (nur Admin) mit Haken je Welt, schreibt sofort in `world_access`; letzte offene Welt lässt sich nicht abhaken.
- Grenzen: nur Oberflächensperre, Weltdaten liegen öffentlich auf GitHub Pages (Heiko informiert). Multiplayer-Räume sind nicht an Welten gebunden (Fahrer in gesperrten Welten erscheinen nur als „in anderer Welt“). Keine Welt-URL-Parameter vorhanden. Tests setzen `selWorld` direkt und sind nicht betroffen; zum Ausprobieren `window.SHOW_ALL_WORLDS=1`, alt `window.OLD_WACC`.
- Heiko 02.12. 18:30: SQL ausgeführt, in Bluefy angemeldet erscheint „Admin: Welten“ (Sonneninsel offen), alle vier Welten sichtbar. Gegentest abgemeldet steht aus.
- Prüfen: `node tests/twa.js` (Supabase nachgebaut: ohne Tabelle, Besucher, Nutzer, Admin, Freigabe, gefälschter Merker, Server weg, Abmelden), 19/19 ok. `terr2` meldet in der Cloud jetzt `ERR_TUNNEL_CONNECTION_FAILED` (Freigaben-Abruf bei Supabase ist aus der Cloud gesperrt), sonst keine Fehler.

**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.

**iPad-Ergebnis Versuch Sonneninsel 0.37.x** (Heiko 30.11. 19:05, Bluefy, Mittel): leistungsneutral (alt und neu je 30 FPS, CPU 7,6 bzw. 7,5 ms, Basis 58/57 FPS, GPU-Gelände 60 vs. altes Netz 59 FPS), Bluefy nimmt ASTC. Kosten neu: Laden ca. 1,3 s länger (Transcoder-Start), Startruck 265 statt 132 ms. Heiko: Optik gleich bis besser, Fahrt gefühlt flüssiger, weniger bis keine Ruckler beim Nachladen. Entscheidung: zuerst Speicher-Ballast ohne neue Technik (0.38.0), dann KTX2 UASTC für Datei-/GLB-Texturen in Zittau; GPU-Gelände vorerst nicht übertragen.

## 6. Nächste Schritte

00000000000000000000000. 0.60.0 Freigabe: `supabase/freigabe.sql` von Heiko am 02.12. ca. 19:35 MEZ ausgeführt (klappte), Freigabe ist aktiv. Offen: Heiko prüft abgemeldet (nur Anmelden) und mit einem Testkonto (wartet → freigeben). Später möglich: Mail an Heiko bei neuer Anmeldung (Supabase-Webhook/Edge Function + Mailversand).
0000000000000000000000. 0.59.0 Einstellungen: Heiko prüft am iPad (angemeldet als Admin alles da? abgemeldet einfach?) und sagt, was umsortiert werden soll.
000000000000000000000. 0.58.0 Welten: SQL ausgeführt, Admin am iPad bestätigt (02.12. 18:30). Offen: Gegentest abgemeldet (nur Sonneninsel). Später bei Bedarf: Freigabe pro Person, echter Schutz der Weltdaten (Daten hinter Anmeldung) erst bei Verkauf.
00000000000000000000. 0.57.0 Strava: läuft bei Heiko (02.12.). Später: Mitfahrer als Strava-Sportler (max. 10), offizielle Strava-Button-Grafik, evtl. Fahrtname wählbar.
0000000000000000. Ring-Gebäude weiter (Heiko 01.12., je eine Version, Vorlagen in `/mnt/project-files/ottokarplatz/` und `/mnt/project-files/ring2/`): (a) Blitzer und (b) Haberkornplatz erledigt mit 0.47.0 (offen: Lückenhaus zwischen Töpferberg 6 und 2/4 ist Kachel-Kasten). (c) Dr.-Brinitzer-Straße erledigt mit 0.48.0, Stadtbad und Eckbau Milchstraße mit 0.49.0, (d) Ottokarplatz mit 0.50.0, (e) Theodor-Körner-Allee mit 0.51.0. Straßenbild-Landmarken Dresdner/Äußere Weberstraße mit 0.52.0. Amtsgericht mit 0.53.0. Straßenbild normaler Häuser Dresdner Straße mit 0.55.0. Als Nächstes: Heikos iPad-Fahrt Dresdner Straße (Wiedererkennung, FPS) und Entscheidung, ob Äußere Weberstraße Richtung Ring und Marktplatz genauso behandelt werden (Bilder nötig). Danach 0.46.0/0.47.0 nach Heikos iPad-Urteil korrigieren. Heiko 01.12. 10:28: läuft am iPad flüssig, an gebauten und neuen Gebäuden gern mehr Details (schrittweise, Kosten je Version nennen, zuerst wo es die Wiedererkennung erhöht).
000000000000000000. 0.56.0 am iPad: Ring fahren (nur gegen den Uhrzeigersinn, beide Spuren), Dresdner/Äußere Weberstraße, Autos biegen überall ab und tauchen nicht sichtbar auf/verschwinden? FPS in der Kernstadt. Fehlende/falsche Einbahnstraßen melden.
00000000000000000. Straßenbild normaler Häuser: erledigt mit 0.55.0 (Abschnitt 5). Weitere Straßen = Einträge in `SB_ZONE`/`SB_HAUS`.

000000000000000. 0.45.0–0.45.2 am iPad (Zittau, Mittel, Bluefy): Blitzer Töpferberg (Säule sichtbar und an der richtigen Stelle? Heiko kennt den echten Standort), Fenster und Polizei, Trainingsmodus, Verkehrsdichte Kernstadt und FPS dort. Ring fahren (kein Gegenverkehr, Autos auch links), Ottokarplatz und andere Ampelkreuzungen ansehen (Masten rechts/links/Ausleger, Lampen hell genug?, Haltelinien), bei Rot halten und bei Grün anfahren, Querverkehr glaubwürdig?, FPS/CPU in Zittau Mitte mit vorher (9–13 ms) vergleichen. Heiko fragen, welche Ampelkreuzungen er kennt, die fehlen (OSM hat 20 Anlagen im Spielnetz). Mögliche Folgen: fehlende Straßen ins Netz (Friedensstraße/Brückenstraße, Bahnhofstraße), Fußgänger an Überwegen, Linksabbieger/Pfeile, Ring-Markierung als Einbahn (Leitlinie statt Mittellinie).

0000000000000. Heiko 30.11. 21:43: ganze Welt Zittauer Gebirge vollständig nach OSM (jedes Gebäude, Bäume, Sträucher, Hecken, Zäune, Verkehrsschilder, Laternen, Papierkörbe …), erfundene Deko raus, konsequent zu Ende führen, je Schritt Zahlen OSM/Spiel/fehlt. Gebäude erledigt (0.41.0), Infrastruktur-Objekte (0.42.0), Bäume/Hecken/Zäune/Deko (0.43.0). Haustypen nach Quellen erledigt (0.44.0). Weiter: Heikos iPad-Urteil zu 0.41–0.44 (Häuser, FPS am See und in Zittau Mitte); mögliche Folgen: Mansarddach und Bürgerhaus-Fassade für die Zittauer Altstadt (Barock), Polen aus BDOT10k, LoD2-Dachrichtung (First quer) übernehmen, echte Gebäudeteile (Anbauten) statt ein Rechteck je Grundriss; Mapillary (Schlüssel fehlt). Nebenbei: Büsche nah als dunkle Kugeln mit abstehenden Blattflächen (nicht neu durch 0.38/0.39, Büsche sind weder GLB noch KTX2).

000000000000. 0.39.0 am iPad (Bluefy, Mittel): Laden einmal mit „Texturen komprimiert“ an und einmal aus (Neuladen), Leistungstest-Zeile „Texturen komprimiert“ und Ladezeit-Hinweis ablesen; Wahrzeichen, Autos (Lackfarben, Rücklichter), Züge, Fahrer/Trikot, Feldwege, Sandsteinfelsen sehen aus wie vorher? Danach mögliche kleine Posten: photoTex 1:1 (ortsrand, zobelag, 12 MB → 3 MB) ebenfalls als KTX2, Rider-GLB-Bilder (teilen Normalen-Slot, ausgelassen), Zittau-Objekt-Atlas vorab als KTX2 bauen (21 MB → 5 MB), Dateigröße senken (nur Zittau-Modelle laden, oder ETC1S für kleine Figuren).
00000000000. 0.38.0 am iPad (Zittau am See und Jonsdorf, Mittel, Bluefy): sieht alles aus wie vorher (Bildbäume ab ca. 60 m, Zielbögen, Straßen, Gruft/Kelchsteine/Hochwald)? Laden/Startruck im Leistungstest. Danach nächster Schritt: KTX2 UASTC für Datei-/GLB-Texturen in Zittau (Wahrzeichen, Fahrzeuge, Wegeatlas, Figuren; Transcoder-Start ca. 1,3 s beachten, evtl. erst bei Bedarf laden). Weitere kleine Posten: Wertungs-Startschilder (11× 512x320), doppelte photoTex (ortsrand, zobelag), grassDetailTexture mehrfach.
0000000000. Versuch Sonneninsel: erledigt, Ergebnis siehe Abschnitt 5.
000000000. 0.36.1 am iPad (Dolomiten und Zittau, Mittel, Bluefy): Haken bei km 0,32 weg? Weniger „Shader +n“ im Ruckler-Protokoll (FPS-Anzeige antippen, Liste + Zeile „Im Hintergrund übersetzt“ fotografieren)? Tauchen Objekte sichtbar verzögert auf? Danach gezielt: Startruck (erstes Bild nach Startwahl vorab zeichnen), Erst-Uploads verteilen, Skelett-Tiere vorwärmen.
00000000. 0.32.3 von Heiko am iPad bestätigt (29.11. 21:47, „alles super am Seeufer“). 0.34.2/0.34.3 am iPad: Blätter am Hang nicht mehr waagerecht? Ufer jetzt ca. 40° (Heikos Wunsch), passt das? Bäume/Sträucher weiter nicht im Wasser?
00000000. 0.32.1/0.34.4 am iPad: „⟳ Grafik“ mehrmals während der Fahrt tippen, bleiben Flächen schwarz? Hinweis-Text? (Dauer, Fahrt läuft weiter?); bei echtem Einfrieren `localStorage['hicoreRide.gfxLog']` bzw. Hinweis-Text notieren. Bei weiteren Ausfällen Texturen senken (siehe 0.32.1).
0000000. 0.31.0/0.32.0 am iPad: CPU-ms am See auf Mittel mit vorher (11–12 ms) vergleichen; Schwimmer, Umdrehen, Läufer glaubwürdig? Falls zu teuer: `ZAN_WALK`/Anzahl senken oder `NO_ZANIM`.
000000. 0.30.0 am iPad: FKK-Strand (gegenüber Captain Hook) und Nordstrand ansehen, Figuren glaubwürdig? Schweben/versinken? FPS auf Mittel am See. Mögliche Verbesserungen: Handtücher unter Liegenden, mehr Posen/Körper, Gesichter feiner (Kopf hat schon doppelte Texturfläche).
00000. 0.29.1 am iPad: August-Bebel-Straße Richtung Olbersdorf mit MTB/Gravel rechts zum See abbiegen, Kreisel Pethau „Zum See“ bis Captain Hook; fehlen noch Abzweige? Danach evtl. Parkplatzgassen/Zufahrten am See aus OSM ergänzen (fehlen bewusst).
0000. 0.29.0 am iPad: nah an Bäume heranfahren (Blattadern sichtbar?), wegfahren (Übergang zu Bildbäumen ab ca. 60 m unsichtbar?), FPS auf Mittel.
000. 0.28.0 am iPad: FPS/CPU-Anzeige auf Mittel am See und in Jonsdorf mit 0.27.0-Werten vergleichen (vorher 8,8–10 ms am See), Strand/Camping/Schilder/Ampeln unverändert? Danach Blätter-Nahdetail.
00. Zittau 0.27.0: Heikos iPad-Urteil (FPS am See auf Mittel, Strand/Camping/Parkplätze, fehlt etwas?). Danach nächster Schritt laut Gedächtnis: Texturatlas, dann Blätter-Nahdetail. Weitere Originaltreue Zittau: Baumarten/Sträucher, Zäune aus OSM (barrier=fence), Spielgeräte genauer.
0. Dolomiten: Heikos iPad-Urteil zu 0.35.0 (Felswände, Lärche, FPS) und 0.34.0 (siehe Abschnitt 5) und zu 0.26.0/0.26.1 (FPS auf Mittel, Tiere, Bach, Kehren). Offen: Kühe mit Glocken auch in Zittau, Gipfelnamen, Kapellen, Holzzäune, Balkone-Bug, Bachufer zackig?, schräger Baumstamm bei km 0,47 der Abfahrt, Durchlass (Wasser unter der Straße durch statt Mauer mit Rohr). Danach Nahdetail nach Entfernung (Rinde/Gras/Fassaden), Licht/Atmosphäre, Bäche Boite/Cordevole türkis mit Rauschen.

1. Hicores Rückmeldung zu 0.13.0 und 0.14.0 (iPad).
1a. 0.19.8 am iPad prüfen: Absteigen/Aufsteigen über den Sattel natürlich? Schultern Gravel (0.19.7) hat Hicore bestätigt. Gabeln 0.19.5 (Gravel starr, MTB federt genug/zu viel?), Treppe Oybin Kammstraße frei (0.19.2). Aus 0.19.1 noch offen: Tschechien-Bäume (FPS, Optik südlich der Lausche), Treppen (Böschung/Erdrampe).
2. Poly-Haven-Paket **Stufe 2** (freigegeben): white_plaster_02, beige_wall_001, weathered_brown_planks, old_stone_wall, clay_roof_tiles_02, roof_slates_03, sandstone_cracks oder mossy_sandstone, bark_brown_02 oder pine_bark. Über die Sandbox holen, umschaltbar, Vergleichsbilder.
3. Grashalme nur ca. 20–30 m um den Fahrer.
1e. 0.23.0 testen: Spiel am iPad, 📱 oben rechts, QR mit dem Handy scannen; Abbiegen per Pfeil, Wenden, Gesten, Werte am Handy. Danach Ideen: „Ride On“, Karte am Handy, Lenker-Knöpfe.
1d. 0.22.0 am iPad prüfen: Hirsch/Reh (Kammstraße Oybin–Lückendorf) laufen/galoppieren natürlich? Weidetiere, Autos beim Überholen (Lenken, Wanken, Blinker), Räder rund, Ruckler beim Nachladen weniger? FPS unverändert?
1c. 0.21.0 am iPad prüfen (Hicore 25.11.: läuft wesentlich flüssiger) (Chrome und Bluefy): FPS am Waldrand/im Wald, fällt der Wechsel 3D ↔ Bild auf (ca. 50–60 m), Bäume von oben/Berg, Ruckler noch da? Falls Übergang sichtbar: `impR` größer, Atlas 256 → 384 px.
1b. 0.20.0 am iPad prüfen (Chrome und Bluefy): FPS-Anzeige ablesen (FPS, „max 30“, Prozent, CPU ms) an Start, im Ort, im Wald; Bäume/Wald unverändert? Stromsparmodus aus. Je nach CPU-Wert nächster Schritt: CPU hoch → weitere Zeichenaufrufe bündeln (Fahrer, Deko, Häuser); CPU niedrig → Grafiklast (Blattkarten-Bäume, Schatten, Nachbearbeitung).
4. Leistung Teil 3 nur bei Bedarf: Modelle nach Bedarf laden (Rad-Verschmelzen seit 0.16.0, Wald-Bündeln seit 0.20.0 erledigt).
5. Später: dezente Farbauswahl je Rad (über `BIKE_COLS`), Laufmodus (RSC/FTMS) auf demselben Netz.
6. Treppen: erledigt in 0.18.0. Mögliche Verfeinerung: echte Zwischenpodeste, Treppen-Zählung aus Luftbild, Mitspieler tragen sichtbar.
7. Konten erledigt (0.24.0). Mögliche Folgen: Bestenliste je Bergwertung unter Freunden (Leserecht `segment_bests` für angemeldete), FTP für Trainingszonen/W/kg nutzen, Easter Eggs, später Abo.
