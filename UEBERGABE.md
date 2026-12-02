# Hicore Ride: Übergabe (aktueller Stand)

Stand: 02.12.2026. Online (main): **0.56.0** (Einbahnstraßen aus OSM, Netzverkehr: Autos fahren nur im echten Straßennetz). Davor 0.55.0 (Straßenbild normaler Häuser Dresdner/Äußere Weberstraße), 0.54.0 (Kreuzungen als Asphaltfläche), 0.53.0 (Amtsgericht Lessingstraße 1), 0.52.0 (Dresdner/Äußere Weberstraße: zwei Eckvillen, Eckhaus Ä. W. 70, gelbe Klinkerfabrik), 0.51.0 (Theodor-Körner-Allee), 0.50.1 (Treppe Polizeirevier endet vor der Straße), 0.50.0 (Ottokarplatz). Davor 0.49.0 (Stadtbad, Eckbau Milchstraße), 0.48.0 (Weberkirche, Sankt Jakob, Villen Dr.-Brinitzer-Straße, Fußgängerampel entschärft).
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
| **0.56.0** | **Einbahnstraßen neu aus OSM (384 Wege, auch Nebenstraßen und Kreisel), Netzverkehr: Autos fahren frei im ganzen befahrbaren Netz statt an der Fahrerroute, kein Gegenverkehr auf dem Ring, kein Auftauchen/Verschwinden in Sicht** |
| 0.55.0 | **Straßenbild Dresdner Straße/Äußere Weberstraße West: Putzfarben, Dächer, Sockel je Abschnitt, 21 Einzelhäuser nach Heikos Bildern, Mansarddach mit Gauben, Putzbänder, DDR-Block mit Treppenhaus-Streifen** |
| 0.54.0 | **Kreuzungen als zusammenhängende Asphaltfläche mit ausgerundeten Ecken, Nebenstraßen/Pflaster/Bankett enden am Rand, kleine Verkehrsdreiecke als Sperrfläche** |

**0.54.0 Kreuzungen als Asphaltfläche** (Heiko 01.12. ca. 21:10, 2 Spiel-Screenshots + 5 Apple-Karten-Luftbilder als Anschauung: Straßenbänder liefen ineinander/übereinander, Gras-/Pflasterzwickel, Pflasterstreifen quer über die andere Straße)
- `jpBuild` (Block `/*JPALGO*/` in `src.html`, auch von `tests/jp_algo.js` geladen): je Netzknoten mit ≥3 Kanten (oder Knick >30°, nicht in Kreiseln) eine Fläche aus den Fahrbahnrändern der Arme; Ecke = Schnitt der Randlinien, ausgerundet (Bordradius 6 m ab 6 m Breite, sonst 4,5 m; Tangente höchstens 14 m), Rückzug je Arm höchstens 30 m bzw. 48 % der Kante. `JP.cut` = Rückzug je Kante/Ende.
- `jpFaces`: umschlossene Flächen zwischen Netzkanten; Sperrfläche (weiße 45°-Schraffur, `jpTexture('sperr')`), wenn < 400 m² oder mittlere Breite (2A/Umfang) < 6 m, kein OSM-Baum (`ZGTREES`) darin, keine Kreisel-Insel. 15 Stück, z. B. Theaterring/Goethestraße; das große Dreieck am Klienebergerplatz (1.100 m², Breite 10 m) bleibt Wiese.
- Querstraßen (`XR`) enden 0,5 m in der Fläche (`jpTrim`), letzte 3 m flach; Hauptband läuft durch, ist in Flächen ohne Markierung (plain). Fläche 2 cm unter den Bändern, polygonOffset nach hinten. Höhe fein (2,5-m-Zellen, `jpH`): nie über der Hauptstrecke (deren Höhe ist geglättet und lag bis 34 cm tiefer als das Netz); liegt die Hauptstrecke am Knoten tiefer, sinkt die Fläche und Querstraßen laufen auf 12 m darauf zu (`JP.dy`, max. 6 cm).
- Gelände (`terrainH` → `jpCapH`, 15 cm unter der Fläche, 4 m weicher Rand), Bankett/Böschung des Hauptkorridors, Grasstreifen der Querstraßen, Pflaster-/Splittstreifen, Gras, Hecken/Zäune weichen der Fläche; Pflasterrütteln nicht auf Flächen.
- Kosten: 179 Kreuzungsflächen + 15 Sperrflächen, Rechenzeit 40–65 ms einmalig beim Bauen, 2 Netze statt 1 (alter runder Fleck entfällt) = +1 Zeichenaufruf, ca. 18.000 + 1.900 Dreiecke (vorher 3.600 im Fleck), Texturen 2× 512×1024 (Canvas, ca. 5,6 MB GPU mit Mipmaps). Alt: `window.OLD_JPATCH` (alles wie vorher), `OLD_JPFINE` (grobe Dreiecke).
- Prüfen: `node tjp.js` (Anzahl, Gelände nie über der Fläche, Fläche nie über dem Hauptband, Netzfläche = Polygonfläche, `OUT=…` Lageplan), `node tjpdump.js` + `node tjpplan.js` + `python3 ../werkzeuge/jp_bild.py plan.json bild.png 90 1500 [gameplan.json]` (Draufsicht alt/neu). tjun 33 (Basis), tamp/tow/terr2 ohne Fehler.
- Ungeprüft am iPad: Optik (Lippen zwischen Band und Fläche?, Texturrichtung, Schraffur), FPS. Nicht im Spielnetz: Töpferberg/Bahnhofstraße und Ottokarplatz-Nebenstraßen (Straßen fehlen im Netz). Noch nicht: Verkehrsinseln mit Bord, Abbiegepfeile/Haltelinien aus OSM je Spur, Schraffur an Fahrbahnteilern.

**0.56.0 Einbahnstraßen und Netzverkehr** (Heiko 02.12. 06:36: auf dem Ring wieder Gegenverkehr, Autos biegen in nicht vorhandene Straßen und verschwinden/tauchen auf, Einbahnstraßen prüfen, z. B. Dresdner Straße auswärts / Äußere Weberstraße einwärts zweispurig)
- Ursache: Die Ring-Daten waren richtig (alle Ring-Kanten Einbahn gegen den Uhrzeigersinn). Der alte Verkehr hing an der Fahrerroute (`TRAFFIC.act` in Routen-Koordinaten): Gegenverkehr fuhr die Route entgegen, Autos am Routenende/beim Umplanen (`remap`, `offR`) und Querverkehr (`xact`) wurden gelöscht und neu gesetzt.
- `quelle/zg2/ow.bin` neu aus der OSM-API (Sandbox, 02.12.2026): 384 Einbahn-Wege ohne Zufahrten/Fußgängerzonen, Kreisel inklusive, `oneway=-1` umgedreht, mit Spurzahl. Gilt jetzt im ganzen Gebiet (draußen 85 % Deckung nötig) und auch für Nebenstraßen `s` in `gnRG` (`E.ow`, `E.lanes`). Getrennte Richtungsfahrbahnen (gegenläufiger Einbahn-Weg bis 14 m daneben an ≥30 % der Stellen) bleiben Straße mit Gegenverkehr (`dual`, alt `OLD_OWDUAL`). Alt gesamt: `window.OLD_OWALL`. Draußen (Dörfer) gibt es dadurch echte Einbahn-Schleifen (z. B. Auf der Heide, Oberer Viebig, Bahnhofstraße/Zur Felsenmühle): `tturn` meldet 61 statt 45 Kehrtwenden im Rückweg nach dem Abbiegen, `tjun` 32 (Basis 33).
- Netzverkehr (`TRAFFIC.nv*`, nur Graph-Welten): je Auto ein eigener Pfad über `GN.rg` (Straßen `r` + befahrbare Nebenstraßen `s` Klasse 20–25 ab 2,6 m), zufällige erlaubte Abbiegungen (keine Kehrtwende, Sackgassen selten, dort parken), Kurven gerundet, Haltelinien aus `AMP.sl`, Knoten-Belegung als Vorfahrt, Einbahn mit ≥2 Spuren nutzt beide Spuren. Entstehen/Verschwinden nur außer Sicht (Ring 380–620 m in der Stadt, 700–1000 m draußen, nicht im Blickkegel). Dichte Stadt 12, Ort 8, Land 3–4. Fahrer-Funktionen (Windschatten, Überholen, Hupen, Ampelstau, Polizei/Blitzer) über `nvToAct`/`nvFromAct`. Alt: `window.OLD_NETCARS` (alter Routenverkehr), `NO_NVROUTE` (keine Spawns bevorzugt auf der Route).
- Fahrer: Abbiege-Angebote und Rückweg nur in erlaubter Richtung (`canGo`), `tests/towturn.js`: 57 Abbiegungen von der Runde, 0 Verstöße; Runde/Gegenrunde 0.
- Prüfen: `SIM=400 ORT=ring|land|beide node tnv.js` (Geisterfahrer, Einbahn, Sprünge, Lücken, sichtbares Entstehen/Verschwinden, Abstand Auto–Auto/Fahrer, ms je Schritt), `node tnetdump.js` (Netz als JSON), `towturn.js`. Ergebnis: Geisterfahrer/Einbahn/Sprünge/Lücken/Auto-Auto 0, Kosten ca. 0,1–0,3 ms je Bild. Abstand zum Fahrer selten <1,6 m (Testfahrer fährt über Rot an wartenden Autos rechts vorbei; Auto biegt neben ihm ein), rechte Spur mehrspuriger Einbahnstraßen 0,35 m zur Mitte versetzt. Achtung: bei mehreren parallelen Läufen laden die Automodelle manchmal nicht („modelle fehlen“, dann 0 Autos), einzeln wiederholen.
- Ungeprüft am iPad: FPS mit 12 Autos in der Stadt, Dichte, Polizei/Blitzer, Ampelstau mit Netzautos. Querverkehr an Ampeln kommt jetzt aus dem Netz statt aus `xact`.

**0.55.0 Straßenbild normaler Häuser** (Heiko 01.12. 11:14, 16 Apple-Karten-Bilder `/mnt/project-files/strassenzuege/`, nur Anschauung; Zuordnung über OSM-Hausnummern, OSM-API in der Sandbox)
- `SB_PROF` (Profile), `SB_ZONE` (je Straßenname Ankerpunkte, Haus nimmt den nächsten Anker ≤130 m, wenn die nächste Netzkante ≤34 m diese Straße ist), `SB_HAUS` (Einzelhäuser: OSM-Schwerpunkt im Grundriss), `sbProf(b)` neben `zgKern`; angewendet in `gtHousesGen`. Profilfelder: `pal` Wandfarben, `rk`/`rc` Dachdeckung/-farbe, `so` Sockel (Zelle 31), `eg` Wohn-EG statt Laden (ALT), `band` Putzband je Geschoss (Zelle 16/19 geteilt), `tr` Treppenhaus-Streifen, `mans` Mansarddach mit Gauben (eigener Dachzweig, `NO_SBMANS`), `t` Typ, `f`/`fill` Flachdach/Höhe nur wenn keine Quelle, `fill2` Mindest-Traufe. Alt: `window.OLD_SBILD`.
- Abschnitte Dresdner Straße: Ring–Nr. 28 `gz` (Ocker/Beige/Weiß, dunkler Schiefer), Nr. 32–42 + Tongasse 2 `zeile` (1920er: Lachs + graugrüne Brüstungsbänder, rote Ziegel), Nr. 17–50 `gz46` (Grau-Violett, Hellgrün, Weiß), Nr. 52–56 `ddr`, westlich `gzw` (Beige, höherer Sockel); Äußere Weberstraße nur Westende (x<3400) `gzw`. Einzelhäuser u. a. Nr. 16 ocker, Nr. 30 + Seitenflügel und Nr. 46/48 Mansarddach, Nr. 21 hellgrün, DDR-Block 52–56 und 23–25a (ohne LoD2: Traufe 12 m geschätzt), Nr. 88 Sandsteinsockel, Nr. 42 Walmdach + Traufe 11 m (LoD2 hatte nur Hoftrakt), Supermarkt Tongasse/gelber Flachbau, Prüfstelle Nr. 9, Schnellrestaurant Ä. W. 83 (war 3-geschossiger Altbau, jetzt dunkler Flachbau 4,6 m), Markt am Parkplatz weiß. Keine Namen/Logos.
- Kosten (7 Kacheln 3000–4400/−5700–−5250): Dreiecke 112.900 → 117.300 (+3,9 %), gleiche Zeichenaufrufe, keine Texturen, Bauzeit unverändert. `node tsbild.js` (Zuordnung, Dreiecke alt/neu, `OUT=…` Export) + `python3 ../werkzeuge/strassenbild_bild.py export.json bild.png KAMERA` (Prüfbild mit Atlas ohne GPU). `terr2`: none.
- Übertragbar auf weitere Straßen: Anker + Profil eintragen, Einzelhäuser per OSM-Hausnummer. Ungeprüft am iPad: Farben (Gamma: Tönungen wirken heller als gedacht), Mansarddächer, FPS an der Dresdner Straße. Äußere Weberstraße Richtung Ring hat noch kein Profil (keine Bilder).

**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.

**iPad-Ergebnis Versuch Sonneninsel 0.37.x** (Heiko 30.11. 19:05, Bluefy, Mittel): leistungsneutral (alt und neu je 30 FPS, CPU 7,6 bzw. 7,5 ms, Basis 58/57 FPS, GPU-Gelände 60 vs. altes Netz 59 FPS), Bluefy nimmt ASTC. Kosten neu: Laden ca. 1,3 s länger (Transcoder-Start), Startruck 265 statt 132 ms. Heiko: Optik gleich bis besser, Fahrt gefühlt flüssiger, weniger bis keine Ruckler beim Nachladen. Entscheidung: zuerst Speicher-Ballast ohne neue Technik (0.38.0), dann KTX2 UASTC für Datei-/GLB-Texturen in Zittau; GPU-Gelände vorerst nicht übertragen.

## 6. Nächste Schritte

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
