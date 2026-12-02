# Hicore Ride: Übergabe (aktueller Stand)

Stand: 03.12.2026. Online (main): **0.64.0** (neue Technik in allen Welten: komprimierte Fotos, feiner Boden), 0.63.5 (Dächer flackern auf Hoch/Ultra nicht mehr), 0.63.4 (Mitglieder-Standard Bloom aus), 0.63.3 (leere Welt auf Mac behoben), 0.63.0 (Gruppenfahrt synchron). Davor 0.62.0 (nur gewählte Welt laden), 0.61.2 (Mitglieder-Standard wie Heikos iPad-Werte, FPS nur Admin, Ladeprotokoll), 0.61.1 (Konto lädt beim Anmelden automatisch), 0.61.0 (Menü kompakter), 0.60.3 (Konten strikt getrennt), 0.60.2 (Strava-Plätze sauber freigeben), 0.60.1 (Menü umsortiert, Browser-Hinweis je Gerät), 0.60.0 (Fahren nur mit freigegebenem Konto), 0.59.0 (einfachere Einstellungen, Prüfschalter nur für Admin), 0.58.0 (Welten nur für Admin), 0.57.0 (Fahrten automatisch zu Strava), 0.56.0 (Einbahnstraßen aus OSM, Netzverkehr), 0.55.0 (Straßenbild normaler Häuser Dresdner/Äußere Weberstraße), 0.54.0 (Kreuzungen als Asphaltfläche), 0.53.0 (Amtsgericht Lessingstraße 1), 0.52.0 (Dresdner/Äußere Weberstraße: zwei Eckvillen, Eckhaus Ä. W. 70, gelbe Klinkerfabrik), 0.51.0 (Theodor-Körner-Allee), 0.50.1 (Treppe Polizeirevier endet vor der Straße), 0.50.0 (Ottokarplatz). Davor 0.49.0 (Stadtbad, Eckbau Milchstraße), 0.48.0 (Weberkirche, Sankt Jakob, Villen Dr.-Brinitzer-Straße, Fußgängerampel entschärft).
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
W=insel node tlade.js        # Ladeprotokoll: Dateien/MB je Phase (Menü/Start/Fahrt), PRE='window.SHOW_ADMIN=1' zeigt den LDP-Kasten (0.61.2/0.62.0)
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
| **0.64.0** | **Neue Technik in allen Welten: komprimierte Fotos (Dolomiten 26 → 6,5 MB, Zittau 21 → 5 MB), feiner Boden; Strava ohne Trainer-Kennzeichen** |
| **0.63.5** | **Dächer flackern auf Hoch/Ultra nicht mehr (Shader-Materialien nicht mehr ersetzt)** |
| **0.63.0** | **Gruppenfahrt synchron: Spur, Strecke, Laufzeit übertragen, echtes Überholen links, Windschatten, Trikot auch am Handy** |
| **0.62.0** | **Nur gewählte Welt laden: Modelle je Welt, Menü Sonneninsel 109 → 48 MB** |
| **0.61.2** | **Mitglieder-Standard = Heikos flüssige iPad-Werte, FPS-Anzeige nur Admin, Ladeprotokoll (Admin)** |
| **0.61.0** | **Menü kompakter: Kästen bündig, Wartehinweis oben, Geräte nebeneinander** |
| **0.60.3** | **Konten strikt getrennt: persönliche Daten je Konto, kein Übernehmen fremder lokaler Daten** |
| **0.60.0** | **Fahren nur mit Konto, neue Konten erst nach Freigabe durch den Admin (Konto-Fenster „Admin: Konten“)** |
| 0.59.0 | **Einfachere Einstellungen: Prüf-, Versuchs- und Diagnoseschalter nur für den Admin, für alle anderen Standardwerte; Gruppenfahrt nur angemeldet** |

**0.63.0 Gruppenfahrt synchron** (Heiko 02.12. 20:49–20:52, Handy + iPad mit zwei Konten: Mitfahrer „weit auseinander“, Überholen auf jedem Gerät seitenverkehrt, Trikot falsch; Wunsch: beide sehen dasselbe, jeder fährt rechts, der Schnellere schert aus und überholt links wie die Autos)
- Ursachen: (1) Spur nie übertragen, jeder Mitfahrer stand fest auf `+1,1 m` (= links, positive Spur ist links). (2) Position relativ zur eigenen Hauptrunde (`rt`-Schlüssel): anderer Startpunkt (`zgApplyStart` baut neue Hauptrunde, Schlüssel „start“) oder Wenden (Schlüssel „main,rev“ verstand `gRouteOfKey` nicht) = andere Strecke, km daneben. (3) Nur 1 Nachricht/s ohne Laufzeit. (4) Am Handy (`LITE`) bekamen Mitfahrer keine GLB-Figur, also kein Trikot. (5) Windschatten hinter Mitfahrern ohne Seiten-/Streckenprüfung.
- Jetzt (`MP` in `src.html`, ab `SEND:0.33`): 3 Nachrichten/s (sofort bei Spurwechsel), Felder `t` (Senderuhr), `a` (Echo → RTT/2 als Laufzeit, keine Uhrensynchronisation nötig), `ln`/`lt` (Spur jetzt/Ziel), `x,y,z,h` (Weltposition als Rückfall), `rs` (Streckenkennung). Strecke selbst als Kantenliste per Ereignis `r` (Hauptrunde ca. 0,6 KB), fehlt sie, fragt der Empfänger mit `rq` nach. `placeSync` rechnet bis „jetzt“ voraus und führt weich nach (Sprung erst ab 40 m), bei Streckenwechsel Umrechnung über die Weltposition (`gSnapDist`). `passFor` (in `TRAFFIC.step`, auch bei Verkehr aus): langsamerer Mitfahrer vor mir rechts → ausscheren wie bei Autos, neben mir → draußen bleiben. `draftFor`: Windschatten nur 1,6–6,5 m direkt dahinter, gleiche Richtung, gleiche Spur (±0,75 m). Mitfahrer-GLB auch am Handy (max. 2). `gRouteOfKey` versteht `main`/`rev`. Alt komplett: `window.OLD_MPSYNC`.
- Gemessen (`tests/tmpsync.js`, virtuelle Uhr, 60 s, Verzögerung ±20 %), Abweichung Mitfahrer angezeigt vs. echt, mittel/95 %: gleicher Start 100 ms alt 2,3/3,1 m → neu 0,12/0,28 m; 300 ms 3,7/4,7 → 0,22/0,62; 800 ms 7,9/10,6 → 0,53/1,4. Anderer Startpunkt alt ca. 3,2 km daneben → neu wie oben. Wenden alt bis 3,8 km → neu 0,2–0,7 m (kurz bis 15 m im Wendemoment bei 800 ms). Überhol-/Windschatten-Regeln 10/10. `tests/tmp2.js`: zwei echte Spielseiten über `fake_supabase.js`.
- Nicht synchron (bewusst): Bots und Autos sind je Gerät eigene Simulation, die sieht jeder anders. Supabase-Kontingent: 3 statt 1 Nachricht/s je Fahrer (Gratis-Tarif laut Supabase 2 Mio. Nachrichten/Monat, bei 2 Fahrern grob 40–90 Fahrstunden; nicht geprüft, welcher Tarif aktiv ist).

**0.63.3 Leere Welt auf Mac-Chrome und in der Cloud** (Heiko 02.12. 21:06–21:44 MacBook M1, Ladeprotokoll-Foto mit GPU-Fehler): `gpuCompile0` (0.36.1) setzt fürs Vorwärmen das Zwischenbild als Ziel; `compileAsync` stellt nach seinem `await` (`_finishPreCompile`) dieses Ziel wieder her und es blieb stehen. Danach zeichnete jedes Bild ins Zwischenbild (Dawn/Chrome: `Texture "output"` zugleich Ziel und Quelle, ganzer Befehlspuffer verworfen; ohne Bloom unsichtbar im Zwischenbild). Safari/Bluefy prüft nicht, darum lief das iPad. Fix: Ziel nach dem Vorwärmen zurück, `POST.gpuRender` setzt Ziel immer auf die Leinwand (alt `OLD_RTFIX`). **Cloud-Bilder mit `?gl=1` zeigen seitdem wieder die Welt.** 0.63.1 (Zwischenbild ohne Bloom, jetzt nur `&post0=1`) und 0.63.2 (Mitglieder Bloom aus nur `IS_MOBILE`, Ladeprotokoll mit Grafik/Adapter/Zeichenweg/GPU-Fehlern) waren der Weg dahin.

**0.64.0 Neue Technik in allen Welten** (Heiko 02.12. 22:15: Schalter behalten, „auf die neuen Welten übertragen“; über Nacht ohne Rückfrage)
- Schalter heißt jetzt „Neue Technik (alle Welten)“ (`vAll`, weiter `VERS.ktx`/`VERS.gter`, URL `&ktx=uastc&gter=2`). Mitglieder-Standard bleibt „neu“ (außer Handy). Alt (nur Sonneninsel): `window.OLD_VERSALL`.
- Komprimierte Fotos überall: `ktxOn(def)` statt `versOn`, `KTX_W` = Fotos je Welt (nur diese werden geladen/umgewandelt). Neu erzeugt mit `werkzeuge/ktx/ktx_bau.mjs` (`npm i` nötig): dolowand, dolofels, almgras, geroell, dolomit, bachbett, fels, pflaster, splitt, sand, asphalt, schotter (+ `ph_`). Gemessen (`tktxmem.js WGPU=1 IPAD=1 GFX=0.7 QS='&ktx=uastc&gter=2'`, alt mit `PRE='window.OLD_VERSALL=1'`): Dolomiten 30 Texturen 26 → 6,5 MB (Dateien 6,4 MB, Umwandeln 0,2 s), Zittau 31 Texturen 21 → 5,3 MB (4,6 MB, 0,1 s); Ladezeit im Rahmen der Streuung gleich.
- Feinstruktur des Bodens (Stufe 3 des Versuchs) auch auf dem Kachelgelände: `gtxFein` (gemeinsam mit `gtxFrag`), `feinOn(def)` setzt `GT.mat.userData.feinT`, in `gpuFx` hinter dem `GXF`-Zweig, Normale aus `normalWorldGeometry`. Leistungstest misst „Boden ohne Feinstruktur“ (`FEINU`). Aus: `window.NO_FEINT`.
- **Nicht übertragen: Geländenetz auf dem Grafikchip (CDLOD).** Es braucht eine Höhenkarte der ganzen Welt mit ca. 2 m Auflösung (Sonneninsel 2048², 2 km). Dolomiten/Zittau laden das Gelände kachelweise nach (500 m, 10-m-Netz), und Wege, Häuser, Zäune, Bäume stehen auf genau diesem 10-m-Netz (`terrMeshY`). Ein feineres GPU-Netz hieße 25-mal mehr Höhenabfragen je Fläche beim Nachladen und alle Objekte neu aufsetzen; am iPad war es auf der Sonneninsel leistungsneutral (60 vs. 59 FPS). Eigene große Version, nur wenn Heiko es ausdrücklich will.
- Strava-Karte fehlte in der Detailansicht (Heiko 02.12. 23:16, Zwift-FIT zum Vergleich): unsere FIT-Datei ist gleichwertig (cycling/virtual, GPS je Punkt); Unterschied war `trainer=1` beim Hochladen, Strava blendet dann die Karte aus. Zeile in `supabase/functions/strava/index.ts` entfernt. **Heiko muss die Funktion neu ausrollen** (Supabase › Edge Functions › strava, Code ersetzen, Deploy). Wirkt für neue Uploads.

**0.63.5 Flackernde Dächer auf Hoch/Ultra** (Heiko 02.12. 22:14, MacBook, Dolomiten): `pbrStd` wandelte auf Hoch/Ultra auch Shader-Materialien um (`MeshLambertNodeMaterial`: Dachschnee `roofSnowMat`, Fernberge `buildDoloPano`, Bergbach/Bachbett), weil three ihnen `isMeshLambertMaterial` mitkopiert. Ersatz war ein weißes Standardmaterial ohne Shader: Schneedecke immer sichtbar und genau in der Dachfläche (Z-Kampf = Flackern), Fernberge weiß, Bach ohne Wasserbild. Fix: Node-Materialien in `pbrStd` überspringen (alt `OLD_PBRNODE`). Messung `tests/tflim.js` (4 Bilder mit 5 mm Versatz, abweichende Bildpunkte): 330–470 → 50–95, Mittel 20–30. Ausgeschlossen wurden vorher: Tiefenpuffer (umgekehrter Tiefenpuffer zerlegt im WebGL-Rückfall das Bild, nicht weiterverfolgen), Relief-Karten, Schatten. Offen (Heiko, später): Nadelbäume wirken auf Hoch/Ultra gräulich, Mittel gefällt ihm besser; das MacBook M1 schafft Ultra.

**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.

**iPad-Ergebnis Versuch Sonneninsel 0.37.x** (Heiko 30.11. 19:05, Bluefy, Mittel): leistungsneutral (alt und neu je 30 FPS, CPU 7,6 bzw. 7,5 ms, Basis 58/57 FPS, GPU-Gelände 60 vs. altes Netz 59 FPS), Bluefy nimmt ASTC. Kosten neu: Laden ca. 1,3 s länger (Transcoder-Start), Startruck 265 statt 132 ms. Heiko: Optik gleich bis besser, Fahrt gefühlt flüssiger, weniger bis keine Ruckler beim Nachladen. Entscheidung: zuerst Speicher-Ballast ohne neue Technik (0.38.0), dann KTX2 UASTC für Datei-/GLB-Texturen in Zittau; GPU-Gelände vorerst nicht übertragen.

## 6. Nächste Schritte

0. 0.64.0 am iPad (Bluefy, Mittel) und MacBook: Dolomiten und Zittau fahren, FPS und Optik mit „Neue Technik“ neu gegen alt; Leistungstest-Zeile „Boden ohne Feinstruktur“. Wird es langsamer: `feinOn` für Mitglieder abschalten. Hoch/Ultra am Mac: Dächer ruhig? Strava-Funktion neu ausrollen, nächste Fahrt: Karte in der Detailansicht?
0. Später (Heiko 02.12.): Optik von Hoch/Ultra angehen, Nadelbäume wirken dort gräulich (Standardmaterial + Umgebungslicht), Mittel gefällt besser.
0000000000000000000000000. Gruppenfahrt 0.63.0: Heiko testet mit Handy + iPad (zwei Konten, gleicher Raum): fährt der andere rechts, schert er beim Überholen links aus, sehen beide dasselbe, Trikot richtig, Windschatten spürbar (Watt gleich, Tempo höher direkt dahinter)? Später möglich: Bots für alle gleich (ein Gerät rechnet sie), Mitfahrer auf der Minikarte.
000000000000000000000000. Ladezeit (0.62.0): Heiko fotografiert am iPad (Bluefy, Mittel) das Ladeprotokoll für Zittau (gleich nach Neuladen und nach 1 min im Menü). Ist „Welt bauen“ der Brocken: Aufbau Zittau beschleunigen (Häuser/Wald in Zeitscheiben erst nach dem ersten Bild, Shader-Vorwärmen kürzen, Start mit kleinerem Umkreis). Ist Herunterladen der Brocken: `zittau.js` nur für Zittau, Autos-Texturen kleiner, Fotos je Welt.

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
