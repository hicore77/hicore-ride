# Hicore Ride: Übergabe (aktueller Stand)

Stand: 01.12.2026. Online (main): **0.47.0** (Haberkornplatz nachgebaut, Blitzer an echtem Standort Töpferberg 16). Davor 0.46.0 (markante Gebäude am Ring), 0.45.2 (Tankstellen, Hupen, Überholen).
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
| **0.47.0** | **Haberkornplatz: Polizeirevier, Theaterring 5, Eckhaus Bahnhofstraße 1 mit Turm, Häuserzeile Töpferberg 2–8; Blitzer an echtem Standort Töpferberg 16 mit Mast, Ausleger, Messkasten, Zaun** |
| 0.46.0 | **Markante Gebäude am Ring als eigene Modelle: Parkschule, Karl-Liebknecht-Ring 6, Hauptturnhalle, Gerhart-Hauptmann-Theater, Hochschule Haus Z I** |
| 0.45.2 | **23 Tankstellen aus OSM (Dach auf Stützen, Zapfinseln, Shop, Preismast, Farbe ohne Marke), Hupen nur bei echter Rotfahrt, Autos überholen auf zweispuriger Einbahn auch den stehenden Fahrer, Figur hört bei erzwungenem Halt auf zu treten** |

**0.47.0 Haberkornplatz und Blitzer Töpferberg 16** (Heiko 01.12., Vorlagen `/mnt/project-files/ring2/`, nur Anschauung)
- Neu in `RB_GEO`: Hilfen `frust` (n-Eck-Kegelstumpf: Turmdach, Kuppel), `bell` (Glockenhaube), `stepG` (Staffelgiebel passend zum Satteldach, mit Fialen), `mansard`, `mdorm` (Mansard-Gaube), `gzFac` (Gründerzeit-Fassade: Geschosse, Gesimse, Fensterreihen je Seite, Option `noG` ohne Erdgeschossfenster).
- Gebäude (OSM-Weg, Overture 2026-11-18 mit Adressen): Polizeirevier Haberkornplatz 2 (90050608; Riegel am Ring + Ostflügel im Rahmen 0.1577, schräger West-/Rückflügel als `polizei_w` im Rahmen −0.5312; Mittelrisalit mit 3 Rundbögen, Brüstung, Freitreppe, Staffelgiebel), **Theaterring 5** (49365901, laut OSM Christian-Weise-Gymnasium, nicht das Amtsgericht; das steht laut Adressdaten Lessingstraße 1, OSM 53060149, noch Kasten), Eckhaus Bahnhofstraße 1 (236134099, Klinker, Sandstein-EG mit Rundbögen, Eckturm achteckig mit Zeltdach), Töpferberg 2/4 gelb (236134108), Töpferberg 6 hellgrau (236134112), Töpferberg 8 creme (236134114). Heikos Foto „Theaterring und Bahnhofstraße“ zeigt Eckhaus + Zeile Töpferberg.
- Kachel-Kästen weg über `ZG_NOBLD` (6 Schwerpunkte). Netze: Gruppe d (Polizei, Theaterring 5) und e (Eckhaus + Zeile) je Wand + Glas = 4 Zeichenaufrufe, 27.000 Dreiecke (gesamt Ringbau 76.300), Bauzeit Ring gesamt 125 → 255 ms einmalig beim Weltaufbau. Keine Texturen. Fix: `zgRingBau` sammelte mit `push(...array)` → Stapelüberlauf bei großen Gruppen, jetzt Schleife.
- **Blitzer** (`BLITZ_AT`, Alt `OLD_BLITZPOS`): nächster Fahrbahnpunkt aller Töpferberg-Kanten zum Haus Töpferberg 16 (OSM 183090367), rechts bergab, Fahrtrichtung wie zur Ampel Dresdner Straße. Gemessen: Mast bei (4412,6/−5432,4), Straßenpunkt 21 m vor Hausmitte, Gefälle −6 %. Aussehen nach Foto IMG_3183: Vierkantmast 3,1 m, Ausleger zum Grundstück, grauer Messkasten mit Dach, zwei Fenster zum Verkehr, grüne Plakette; dahinter 14 m Holzlattenzaun mit Betonsockel/-pfosten, grauer Schaltkasten. 1 Netz (Farbe je Ecke, ca. 1.900 Dreiecke) + Blitz-Sprite statt 6 Netzen. `tblitz.js`: 50/54 km/h kein Blitz, 58 Blitz + Polizei, Training 62 Blitz ohne Polizei.
- Ungeprüft am iPad: Optik/Lage aller Neubauten, Blitzer-Lage (Heiko kennt den echten Platz), FPS am Haberkornplatz.

**0.46.0 Markante Gebäude am Ring** (Heiko 01.12. 10:28–10:47, Vorlagenbilder Apple Karten in `/mnt/project-files/ottokarplatz/`, nur Anschauung; Maßstab Wiedererkennung, nicht 1:1)
- `zgRingBau(g)` in `buildLandmarks`, Geometrie rein prozedural in `RB_GEO(TH)` zwischen `/*RB-BEGIN*/` und `/*RB-END*/` in `src.html` (ohne THREE, Baukasten: `walls`, `win` Fenster mit Faschen/Sprossen/Rundbogen, `row`, `band`, `rust` Bandrustika, `quoin` Eckquader, `hip` Walmdach auch abgeflacht, `gable` Satteldach, `flat`, `pedi` Ziergiebel, `spire`, `clock`, `door`, `dormer`). Lokaler Rahmen je Gebäude: u entlang der längsten OSM-Kante, v quer; Farben als Ecken-Farbe (sRGB-Hex → linear).
- Gebäude (OSM-Weg, Lage in Spielkoordinaten): Parkschule KLR 4 (180869344, Mitte 5019/−4870, Straße +u), KLR 6 (245036466, 5070/−4980, Ring an −v: Balkon mit Figuren, Wintergarten), Hauptturnhalle Theaterring 10 (77518101, 4916/−5453, Eingangsbau −u), Theater Theaterring 12 (36574630, 4864/−5503, Front +u zum Theaterring, Bühnenturm −u), Hochschule Haus Z I Hochwaldstraße 2 (32070049, langer Südflügel + gedrehter Nordteil an der Ecke Theodor-Körner-Allee, Mittelrisalit mit Giebel/Spitze). Die Apple-Beschriftung „Hochwaldstraße 1“ meint diesen Bau (Hochwaldstraße 1 in OSM ist ein kleines Haus gegenüber).
- Alte Kachel-Kästen weg über `ZG_NOBLD` (Schwerpunkte aus den Kacheln). Netze: je Gruppe (Parkschule+KLR 6, Turnhalle+Theater, Hochschule) Wand/Dach + Glas, dazu Schriftzug Theater (Leinwand-Textur 512×384) = 7 Zeichenaufrufe, wenn alles im Blick. 49.000 Dreiecke gesamt. Alt: `NO_RINGBAU`.
- Prüfbilder ohne GPU: `python3 werkzeuge/ringbau_bild.py park|ring6|turn|theater|hs bild.png [azimut höhe abstand]` (Z-Puffer in numpy, ca. 1 s). Test `tests/tringbau.js` (Netze da, Kachel-Kästen weg, Höhe zum Gelände).
- Ungeprüft am iPad: Optik, Lage/Ausrichtung, Höhen, FPS am Ring.

**0.45.2 Tankstellen, Hupen, Überholen, Stehen** (Heiko 01.12. 10:21 iPad-Test 0.45.1, 10:22 „blaue Tankstelle, keine Namen“)
- **Hupen** (Alt `OLD_XHORN`): Querautos sagten den Fahrerweg mit gleichbleibendem Tempo voraus und hupten auch, wenn er vor der Haltelinie hielt. Jetzt endet die Vorhersage an seiner Haltelinie, wenn er dort halten wird (`ampMustStop`, nicht im Trainingsmodus); Autos, die selbst vor Rot halten (`c._ms`), prüfen keinen Konflikt; Hupen nur, wenn der Fahrer rollt (> 1,2 m/s). Wartendes Auto bei Grün/Rot-Gelb darf hupen. Das Überhol-Hupen (Fahrer zieht an Auto vorbei) entfällt an Ampeln. Test `tests/tfix452.js`: Halt bei Rot = Querverkehr fließt, 0 Hupen; Rotfahrt im Trainingsmodus = Autos bremsen auf 0, eins hupt. Achtung Test: Ampeln laufen nach `Date.now()`, die Testschleife ist synchron, die Phase steht also fast still (je nach Laufzeit wechselnde Ergebnisse).
- **Überholen** (Alt `OLD_OWPASS`): auf Einbahn mit 2 Spuren wechselt ein Auto hinter dem Fahrer auf die linke Spur, wenn dort neben/vor ihm frei ist, auch wenn der Fahrer steht oder an Rot wartet; links stauen sie sich normal vor der Haltelinie.
- **Stehen an der Ampel** (Alt `OLD_HELDPEDAL`): Heiko fährt mit Trainer, Watt/Kadenz laufen weiter, das Spiel hält ihn aber an. Bei erzwungenem Halt (`AMP.brk` beim Abbremsen vor Rot, `AMP.wait`, `TRAFFIC.hold`, `ZSB.hold/holdS`) bekommt `animRider` Kadenz 0 und Watt 0, dann greift die vorhandene Stand-Pose (Fuß ab nach 0,5 s).
- **Tankstellen** (`ZG_FUEL`, `zgFuel`, `fuelRoofHit`, Alt `OLD_FUEL`, Pflaster `NO_FUELPAVE`): `werkzeuge/tankstellen.py places.parquet bld.parquet` (Overture 2026-11-18 Orte `basic_category=gas_station`, Gebäude `class=roof` bis 45 m; Holzhändler o. ä. ausgefiltert). 23 Stationen, 17 mit OSM-Dach (als gedrehtes Rechteck). Der Kachel-Kasten unter dem Dach entfällt (`bldDecode`). Gebaut: Dachkasten in Stationsfarbe mit weißer Linie und Untersicht, Stützen, Zapfinseln in einer Reihe zur Straße, bei breiten Dächern hinten weißer Shop, Pflaster bis 3 m ums Dach, blauer Preismast an der Straße mit Preistafel (gezeichnet, ohne Marke). Farbe nach Marke ohne Namen/Logo: Aral blau, bp/MOL/Benzina grün, Esso/Orlen/EuroOil rot, sonst neutral blau. Ein Netz (Farbe je Ecke) + Preistafeln = 2 Zeichenaufrufe für alle. Ohne OSM-Dach nur Zapfinsel + Mast. Prüfbild: Schrägansicht aus den Dreiecken (`tfix452.js` schreibt `fuel_tri.json`), weil Cloud-3D nur Himmel zeigt.
- Ungeprüft am iPad: Optik Tankstelle (Höhe, Lage Mast/Shop), Stand-Pose an der Ampel mit dem Drivo.

**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.

**iPad-Ergebnis Versuch Sonneninsel 0.37.x** (Heiko 30.11. 19:05, Bluefy, Mittel): leistungsneutral (alt und neu je 30 FPS, CPU 7,6 bzw. 7,5 ms, Basis 58/57 FPS, GPU-Gelände 60 vs. altes Netz 59 FPS), Bluefy nimmt ASTC. Kosten neu: Laden ca. 1,3 s länger (Transcoder-Start), Startruck 265 statt 132 ms. Heiko: Optik gleich bis besser, Fahrt gefühlt flüssiger, weniger bis keine Ruckler beim Nachladen. Entscheidung: zuerst Speicher-Ballast ohne neue Technik (0.38.0), dann KTX2 UASTC für Datei-/GLB-Texturen in Zittau; GPU-Gelände vorerst nicht übertragen.

## 6. Nächste Schritte

0000000000000000. Ring-Gebäude weiter (Heiko 01.12., je eine Version, Vorlagen in `/mnt/project-files/ottokarplatz/` und `/mnt/project-files/ring2/`): (a) Blitzer und (b) Haberkornplatz erledigt mit 0.47.0 (offen: Amtsgericht Lessingstraße 1 noch Kasten, Lückenhaus zwischen Töpferberg 6 und 2/4 ist Kachel-Kasten). Als Nächstes (c) Dr.-Brinitzer-Straße: Kirche (Name in OSM prüfen, Heiko vermutet Weberkirche), Pflegeheim mit Uhrgiebel Dr.-Brinitzer-Straße 2, Villen; Stadtbad Töpferberg/Milchstraße (gelber Klassizismus mit Säulenhalle und Turm); Eckbau Milchstraße (gelber Klinker); Haus in der Gabelung Töpferberg/Dresdner Straße; danach (d) Ottokarplatz (Schauburg, Hotel Schwarzer Bär, Eckhäuser mit Türmchen) und Theodor-Körner-Allee (Backstein-Fabrik, Fraunhofer, Hochschule). Danach 0.46.0/0.47.0 nach Heikos iPad-Urteil korrigieren.
00000000000000000. Straßenbild normaler Häuser (Heiko 01.12. 11:14–11:15, eigene spätere Version): Vorlagen `/mnt/project-files/strassenzuege/` (Dresdner Straße 10 Bilder, Äußere Weberstraße 6, Lesart in `LIESMICH.md` dort). Je Straße Farben, Geschosszahl, Dachform, Fassadenart ableiten, nicht jedes Haus einzeln; nur Sichtvorlage, keine Texturen/Marken. Kandidaten für eigene Modelle: zwei Prachtvillen Ecke Dresdner/Heinrich-Mann-Straße, Klinker-Eckhaus Äußere Weberstraße 72/Karlstraße, lange gelbe Klinkerfabrik Äußere Weberstraße 80.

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
