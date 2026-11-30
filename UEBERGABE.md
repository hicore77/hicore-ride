# Hicore Ride: Übergabe (aktueller Stand)

Stand: 30.11.2026. Online (main): **0.36.0** (weniger Ruckler beim Nachladen, Ruckler-Protokoll). Davor 0.35.1 (kurveninneres Pedal oben), 0.35.0 (Dolomiten: Felswände unregelmäßiger, Lärche dichter), 0.34.4 (Grafik-Neustart ohne schwarze Flächen).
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
| **0.36.0** | **Nachladen ohne Ruckler: Kacheln pendeln nicht mehr in Kehren, Häuser/Fernsicht/Wald/Zäune/Seeobjekte in Zeitscheiben, Geländemaske 1 MB statt 4 MB, Ruckler-Protokoll** |
| 0.35.1 | Kurveninneres Pedal beim Rollen oben (war seit 0.26.1 seitenverkehrt), alle Welten und Räder |
| 0.35.0 | Dolomiten: Felswände ohne „Torten“-Schichtung (Höhenmodell-Stufen brechen ab, Schichtfugen im Shader und Panorama geneigt/gewellt/ungleich), Lärche dichter und unregelmäßiger, Fichtenkerne ungleich |

**0.36.0 Weniger Ruckler beim Nachladen** (Heiko 30.11. 08:57, iPad Bluefy Mittel, Dolomiten: stabil 30 FPS, aber „kleine Ruckler beim Nachladen“)
- Messung `tests/truck.js` (neu): fährt die Strecke Bild für Bild ohne Zeichnen ab (`W`, `D0`, `KM`, `V` m/s, `TOP`, `PRE` z. B. `window.__SKIP=100` oder alte Schalter, `window.__EV` Ausdruck am Ende), misst je Bild die Zeit je Funktion (umwickelt) und die zum Hochladen markierten Bytes (Puffer, Texturen, neue Meshes). Zeichnen/Shader sind in der Cloud nicht messbar.
- Befund Dolomiten (Pocol, 3 km): Kacheln „hinter“ dem Fahrer wurden in Kehren weggeworfen und eine Kehre später neu gebaut (Richtung aus den letzten 25 m kippte): 218 Neubauten statt ca. 40, jedes Mal Gelände, Häuser, Wald, Fernsicht, Maske. Dazu Häuser-Abschluss bis 29 ms + bis 10 MB neue Puffer in einem Bild, Fernsicht neu verteilen 5–18 ms (ca. 380-mal), Geländemaske 4 MB (Leinwand 1024² RGBA) je Kachelwechsel.
- Behoben (`gtStream`): Richtung aus ca. 300 m Fahrt (`GT.trl`), Kachel wird erst weggeworfen, wenn sie 25 s nicht gebraucht wurde (`t.lw`), höchstens 12 aufgehobene und zusammen ca. 24 MB Häuser (`t.hb`). Alt `OLD_GTKEEP`. Häuser (`gtHousesGen`): Abschluss in Teilen, Gruppe hängt früh in der Szene, je Teil ein Bild (`yield 'F'`, `GT.hj.grp`, `gtHjDrop`), alt `OLD_HSPLIT`. Fernsicht: `fvFillGen` rechnet in Zwischenpuffer `FV.sc` (2,5 ms je Bild, `FV_FMS`), übernimmt in einem Bild, alt `OLD_FVSLICE`. Maske: `terrainHoleMaterial(…,{m8})` R8-Datentextur, `gtMask` füllt Bytes (Randpixel nach Abdeckung), alt `OLD_GTMASK`. Wald öfter abgeben, Zäune als `gtFenceGen`, alt `OLD_FOYIELD`. Kachel-Abschluss Wege/Treppen getrennt, alt `OLD_GTFS2`. Zittauer Objekte (`zoBuildGen`, `ZO.job`, 3 ms je Bild), alt `OLD_ZOSLICE`.
- Ergebnis Cloud, 5 km mit 40 km/h, Mittel: Dolomiten Bilder über 8 ms 371 → 21, über 16 ms 19 → 1, Kachel-Neubauten 329 → 127, mittlere JS-Zeit 1,65 → 1,33 ms. Zittau 205 → 34 bzw. 9 → 0. Geometrie der Kacheln am Ende +4 bis +6 MB (aufgehobene Kacheln).
- Ruckler-Protokoll `RK` (vor `LTEST`): je Bild Teile (Verkehr, Tiere, Objekte, Baumstufen, Kachel-Arbeit `GT.wk`, Bach, Fernsicht, Zeichnen) und beim Zeichnen neu angelegte Shader/Texturen/Geometrien (`renderer.info.memory`). Kommt ein Bild > 45 ms nach dem vorigen, wird das vorige gemerkt (12). FPS-Anzeige zeigt „Ruckler n/min“, der Leistungstest (FPS-Anzeige antippen) listet sie oben. Aus `NO_RK`.
- Offen: Heikos iPad-Urteil (Ruckler seltener? „Ruckler n/min“ und Leistungstest-Liste als Bildschirmfoto). Verbleibende Cloud-Spitzen 10–15 ms: `zaBatch` (Zittauer Objekte, Atlas beim ersten Mal), `gtRockMesh`, `gtFinishStep` Normalen, selten `hudStack` (erzwingt Layout), GC. Steht im Protokoll oft „Shader +n“, wären Shader vorwärmen der nächste Hebel.

**0.35.1 Kurveninneres Pedal oben** (Heiko 30.11. 08:57, iPad-Screenshot Dolomiten bergab: Pedal falsch herum, gilt überall)
- Ursache: in `animRider` (Block `NO_COASTPEDAL`) war die Kurvenrichtung vertauscht. `me.turnAhead` (Kurswinkel `atan2(dx,dz)`) ist >0 bei Linkskurve; lokal +x am Rad = links, `crankAng` 0 = linkes Pedal unten. Jetzt Linkskurve → `crankAng` π. Rückwärtsfahrt war schon richtig (Winkeldifferenz bleibt gleich). Alt: `window.OLD_COASTSIDE`.
- Test `tests/tpedal.js` (OLD=1 für alten Stand): stärkste Links-/Rechtskurve der Zittau-Runde, beide Fahrtrichtungen, road/gravel/mtb, misst Rad-Pedal und Fuß der Figur in Weltlage. Neu 12/12 richtig, alt 12/12 falsch. `terr2` none.

**0.35.0 Dolomiten-Felswände unregelmäßiger** (Heiko 29.11. 21:53 nach iPad-Test 0.34.0: Hintergrundberge „zu sehr geschichtet“, „wie Torten“; Bäume verfeinern)
- Ursache (per Abschalten einzelner Teile im Bild geprüft): Hauptsächlich die ferne 75-m-Lage der Wandtextur (`DLWAND`, Poly Haven cliff_side, seitlich projiziert) im Dolomiten-Block von `gpuFx`: waagrechte Fugen in festem Abstand rund um jeden Berg, auf dem groben Ferngelände (480er Netz, ca. 87 m Zellen) am deutlichsten. Dazu die Wandstufen aus `dolo_terrassen.py` (jede Stufe lief rund um den Berg) und dieselbe Textur im Fernpanorama (350 m/1,4 km).
- Shader: ferne Lage mit eigener Höhe `yF` (Rauschen ±70 m auf ca. 900 m, ±45 m auf ca. 360 m, dazu `sin`-Verzerrung ±28 m = Fugen mal eng, mal weit), Stärke nur fleckig (`sMask` 0,22–0,8 statt 1,9 überall). Schichtbänder `bnd` stärker geneigt. Panorama: `Pp` ebenso (±210/±65 m, `sin` ±110 m). Geometrie-Band in `dlRockD` (11-m-Welle, ergab Moiré auf den Netzen) entfernt. Alles zurück mit `window.OLD_DLSTRATA`.
- Höhenmodell: `werkzeuge/dolo_terrassen.py` neu (alt mit `TERR_ALT=1`): Bänder stärker geneigt/gewellt, Wandstück sitzt je Stufe an anderer Stelle (ungleiche Abstände), Steilheit `K` je Massiv 2,8–4,6, jede Stufe bricht an anderen Stellen ab (`mf`), ganze Flanken fast ohne Stufen (`patch`). Danach `dolo_detail.py`, `build_gpu.py`. Anteil >70°: roh 0,34 %, 0.25.8 1,46 %, jetzt 1,10 %. Felsbrocken (`meta.json` blk) neu verteilt.
- Bäume (`treeKit`, alt `OLD_TREEIRR`): Lärche 24 statt 17 Quirle in ungleichen Abständen, 5–7 Äste, Längen streuen, je Quirl 2 kurze Innentriebe (ca. +60 % Ecken je Lärche, Zeichenaufrufe gleich). Fichte (alle Welten): Kernkegel ungleich hoch/breit, leicht versetzt, Rand ungleich gewellt.
- Bilder vorschau/350_* (Tofana, Lagazuoi, Lärche). `terr2` none, Dolomiten laden ohne Fehler. FPS am iPad ungeprüft (Fels-Shader: einige Rauschabfragen mehr je Pixel, keine Textur mehr).
- Offen: Heikos Urteil am iPad (Schichtung weg? zu unruhig? FPS auf Mittel). Falls zu unruhig: `sMask` höher bzw. `sin`-Verzerrung kleiner. Nahe Wandlage (9 m) unverändert.

**Leistung 0.20.0–0.21.0** (Details 0.20.0–0.20.2 in `docs/ARCHIV.md`): Kachelwald gebündelt (`GT.w`, `OLD_GTW`), Baumschatten nur nah (`OLD_TREESH`), HUD sparsam (`OLD_HUD`), Leistungstest per Tipp auf FPS-Anzeige (`LTEST`), Messung `tests/tgpuperf.js`. iPad-Lesart: Chrome hängt an Pixeln, Bluefy an den Bäumen.

**0.32.1 Grafik-Neustart ohne Fahrtabbruch** (Heiko 29.11. 18:32: in Olbersdorf Bild eingefroren, Zählung/Watt/Drivo-Widerstand liefen weiter)
- Ursache dieser Art: GPU-Gerät (WebGPU) bzw. WebGL-Kontext verloren, meist Speicherdruck. three.js setzt dann `renderer._isDeviceLost` und zeichnet still nichts mehr; `frame()` rechnet Logik, HUD, Aufzeichnung und `sendGrade` im selben rAF-Takt weiter. Bisher nur geloggt (WebGPU) bzw. Seite neu geladen (WebGL-Kontext, Fahrt weg).
- Block `GFXR` vor `HUDT`: `gfxHook` (hängt sich an `renderer.onDeviceLost`), `gfxLost` (max. 3 automatische Neustarts in 3 min, danach nur Hinweis), `gfxRestart` (altes Gerät freigeben, neue Leinwand mit denselben Zuhörern `canvas._ls`, neuer `WebGPURenderer`, Einstellungen übernehmen, `gpuSetup`, Bildatlas der Bäume neu `impAtlas(IMP.def,true)`, `pbrEnv`/`bikeEnv` neu, `warmShaders` max. 25 s, dann `GPU_READY`). Wächter (`setInterval` 200 ms): `renderer._isDeviceLost` prüfen; steht rAF länger als 1,5 s, rechnet er `frame(now,true)` (ohne Zeichnen) weiter und startet nach weiteren 8 s die Grafik neu; doppelte rAF-Ketten enden über gleichen Zeitstempel. 60 Zeichenfehler in Folge lösen ebenfalls aus. Knopf `bGfx` „⟳ Grafik“ in der unteren Leiste. Protokoll `localStorage['hicoreRide.gfxLog']`, aus: `window.NO_GFXAUTO`, `NO_GFXWARM`.
- `freeCv` (Leinwand-Texturen nach Upload auf 1×1) greift unter WebGPU nie: three r187 ruft `texture.onUpdate` im WebGPU-Renderer nicht auf. Die Leinwände bleiben also voll im Arbeitsspeicher (Vorteil: Neustart kann sie neu hochladen). PNG-Sicherung für den WebGL-Pfad ist eingebaut (`FREECV`, `gfxRestoreCv`), greift dort aber derzeit auch nicht.
- Blattfotos: `leafHiRes()` 1024 px nur noch ab „Hoch“ (`LEAF_HI` erzwingt), Mittel/Niedrig 512 px.
- Test `tests/tgfx.js` (Zittau, See, Sim 250 W): Kontextverlust → Neustart 7,3 s (Cloud), Knopf 7,1 s, Bildschleife gesperrt → Logik läuft weiter, Neustart 7,3 s; Bild danach gleich (Bäume-Bildatlas, Wasser, Figuren). Gibt auch Speicher aus.
- Speicher (three `renderer.info.memory`, Cloud, Mittel, Olbersdorfer See, 800×450): Texturen 446 MB, Geometrie ca. 115 MB, gesamt 564 MB. Größte Brocken: Wahrzeichen-Modelle (`landmarks`, 13 × 1024² ≈ 70 MB), Oybin-Berg 2 × 2048² ≈ 42 MB (auch 5 km entfernt geladen), Leinwand-Masken (u. a. 2048² Objekt-Atlas `zoatlas` 21 MB, mehrere 512×2048), Wege-Atlas 12 MB.
- **0.34.4** (Heiko 29.11. 21:45, Bild IMG_3104: nach „⟳ Grafik“ manchmal Straße, Fassaden, Dächer, Gelände schwarz, auch wenn vorher alles lief): in der Cloud (WebGL) nicht nachstellbar. Vermutung: am iPad (WebGPU) leben altes und neues Gerät kurz gleichzeitig, große Texturen werden angelegt, aber nicht befüllt (Speicher). Jetzt: `gfxRestart` wartet auf `device.lost` des alten Geräts (max. 2 s) plus Pause 1,2 s (`GFX_PAUSEMS`); `gfxHook` hängt sich auch an `renderer.onError` (`GFXR.errN`, Log „GPU-Fehler: …“). Nach Neustart 25 s Beobachtung (`gfxCheck`/`gfxErrSeen`): erster Fehler → nach 2,5 s `gfxTexAll()` (alle Texturen `needsUpdate`, nur einfache Objekte/Arrays durchlaufen, TSL-Knoten sind Proxys!), kommen danach weitere Fehler → `gfxRestart('retry')` mit 3 s Pause; bleibt es kaputt → Hinweis „Grafik unvollständig – Seite neu laden oder Grafikstufe senken“. Test `tgfx.js` mit `ONLYERR=1 ERRT=1` (künstlicher GPUOutOfMemoryError): Texturen neu (223) → zweiter Fehler → Retry-Neustart 9,7 s. Offen: am iPad bestätigen; Log `localStorage['hicoreRide.gfxLog']`.
- Offen: am iPad prüfen, ob Neustart klappt und wie lange er dauert; ob Einfrieren seltener wird. 0.32.2 hat die Wahrzeichen schon verkleinert (Messung Cloud: Texturen 459→416 MB, gesamt 579→535 MB, danach noch Burg Oybin). Nächste Hebel: ferne Wahrzeichen erst nahe laden, Leinwand-Masken (u. a. `zoatlas` 2048²).

- 0.21.0 Impostors (`IMP`, `impR` 60 m, `OLD_IMP`), Ruckler-Messung `tstutter2`, `upR`/`OLD_UPR`: Details in `docs/ARCHIV.md`. Poly Haven ist Standard.

**Ältere Versionen** (Details in `docs/ARCHIV.md`, per `grep` suchen): Kacheln/Rand (0.17.0); Fahrgefühl auf Wegen (0.17.1); Echte Bäume aus Luftbild (0.17.2); Hotfix 0.17.3; Treppen 0.18.0, Rennrad nur auf Straßen 0.18.1, echte Bäume/Wald/Äcker 0.19.0; Tschechien (0.19.1), Hotfix Zaun/Arm (0.19.2); Schultern 0.19.3–0.19.8, Gabeln 0.19.5; Drivo 0.25.1–0.25.5; 0.29.0 Blätter, 0.29.1 Zufahrten zum See; 0.31.0/0.32.0 Bewegte Badegäste; 0.30.0 Unbekleidete Badegäste; 0.27.0 Zittau originalgetreu (OSM-Objekte, Olbersdorfer See); 0.26.0 Tiere in den Dolomiten; 0.25.0–0.25.9 Dolomiten (Daten, Höhenmodell TINITALY, Fels, Himmel, Bäche, Häuser, Wegkreuze, Felsbrocken); Bluefy-Anmeldung 0.24.2; 0.23.1 Restpunkte, 0.23.2 Autoräder; Handy-Fernbedienung 0.23.0; Tiere und Autos 0.22.0.
Merkposten daraus: Dolomiten-Werkzeugkette `dolo_bau.py` → `dolo_terrassen.py` → `dolo_detail.py` → `build_gpu.py`, Test `tdolo.js` (`V`, `EV`, `EVB`, `EVN`, `NEAR`, `WAT2`, `SHR`). Treppen: Jonsdorf Auf der Heide 9 Stufen (Weg-ID 41396618), Oybin Kammstraße (1209305178). Handy-Seite: https://hicore77.github.io/hicore-ride/webgpu-spiel/handy/

**Offen / unsicher**
- 0.25.5 am iPad prüfen: Kadenz mit Drivo plausibel, geht beim Aufhören auf 0.
- 0.25.3 am iPad prüfen (Heiko 26.11.: „hat funktioniert“): Widerstand folgt der Steigung (Kammstraße, Lausche), Schwierigkeit-Regler wirkt, keine Aussetzer; Gefälle nur bis −1 % möglich.
- 0.25.1 am iPad prüfen: Trainersuche findet „DR“ (Stufe 1 Name), Watt/Kadenz im Spiel plausibel gegenüber Stages? Puls- und Stages-Suche weiter ok?
- 0.25.0 am iPad prüfen: Ladezeit Dolomiten, FPS mit Panorama (LITE/MINI kleiner), Felsfarbe, Steigungen Giau/Falzarego.
- 0.13.0 am iPad prüfen: Ladezeit-Meldung, Ruckler beim ersten Auto/Zug/Regen, FPS-Anzeige mit Prozent (Details 0.13.0 in docs/ARCHIV.md).
- 0.16.0 am iPad prüfen: Optik Gravel/MTB, Sitzhaltung, ob Farben direkt nach dem Radwechsel stimmen; Lenkerbreite/Flare/Hoods-Winkel ggf. in `GRAVEL_BAR` nachjustieren.
- 0.14.0 am iPad prüfen: Wege-Optik (Helligkeit, Grasnarbe, Waldboden), FPS mit den zusätzlichen Wegen.
- 0.18.0 am iPad prüfen: Treppen-Animation (Absteigen, Schultern, Drübertragen, MTB runter), Tempo auf Treppen, ob Stufen im Gelände versinken/schweben, FPS. FIT-Datei bei Strava auf den echten Straßen?
- 0.18.1 am iPad prüfen: Rennrad zeigt keine Feld-/Waldwege mehr, fehlt keine echte Straße?
- 0.17.3 am iPad prüfen: Feldwege frei, Äcker-Optik, FPS am Feld, Wackel-Phasen.
- 0.17.1 am iPad prüfen: Stärke des Wackelns (Gravel/MTB), Pfützen-Optik und Ausweichen, Matschbrocken sichtbar genug, Rutscher nicht zu oft; FPS mit dem neuen Wege-Shader. Pfützen starten bei Spielbeginn leer, auch wenn es schon lange regnet (echtes Wetter: Regen der letzten Stunden noch nicht ausgewertet).
- 0.19.0 am iPad prüfen: FPS mit Bäumen überall (v. a. Orte mit vielen Gartenbäumen, Felder), Ladezeit Kacheln, Sträucher, Acker-Farben, Waldwege dichter, Treppe Oybin Kammstraße (Zaun weg? Stufen sichtbar?), Schulter-Arm. Treppen über flachem Gelände: Stufen höchstens 40 cm Abweichung, deshalb teils halb im Boden; ggf. Gelände an Treppen anpassen.
- 0.17.0 am iPad prüfen: Ladezeit beim Start (Kacheln), Nachladen ohne Ruckler, Felswände (Jonsdorf/Oybin-Umgebung), Ränder Ost (Neiße) und Süd (Tschechien), Wanderer.
- 0.16.1 am iPad prüfen: Vorauswahl in Orten (Spitzkunnersdorf), ob dezente Abzweig-Hinweise reichen, Ruckler beim automatischen Neuberechnen, Optik der Einmündungen.
- Idee (Hicore 24.11.): Abbiegen über die Schaltgriffe der elektronischen Schaltung (links/rechts) wählen.
- 0.15.0 am iPad prüfen: Fahrgefühl Gravel/MTB, Ladezeit (+0,7 s), Wurzeln/Brücken.
- 0.24.5 am iPad prüfen: Sonneninsel Querwege links/rechts wählbar, nur noch 3 Welten in der Auswahl.
- 0.24.4 am iPad prüfen: Zäune quer über Straßen/Bahn weg? Fehlen jetzt sichtbar Zäune? Gras auf Pflaster weg, Handy-Pfeile bleiben stehen, Trikots.
- Konten bestätigt (Hicore 26.11., 19:47, Bluefy): Passwort-Login, Profil, Fahrt mit FIT und Bestzeit im Konto. Noch nicht real getestet: QR-Übergabe vom Handy, FIT-Download aus dem Konto in Bluefy.
- 0.23.2 am iPad prüfen: Räder im Radkasten, Einlenken beim Überholen und in Kurven, Kreisel-Gegenverkehr.
- 0.23.1 am iPad prüfen: Speichern in Bluefy (Teilen-Knopf, sonst „An Handy senden“), Dachschnee bei „viel“, Knirschen, Treppen/Wegenden. KI-Gespräch mit Figuren auf dem iPad unzuverlässig.
- Redmi Note 10 Pro stürzt ab (ruht). Häuserflackern auf „Hoch“ (Chrome iPad) unbestätigt.
- `tjun` meldet 33 Stellen (Stand 0.29.1; 31 davon schon in 0.29.0, 2 neu durch geteilte Schleifen: Knoten 47 Gegenrichtung, Knoten 60 S 139). Alle bekannt und unkritisch; Vergleich immer gegen den Vorstand laufen lassen (`ROOT=<anderer gpu-Ordner> node tjun.js`).

## 6. Nächste Schritte

000000000. 0.36.0 am iPad (Dolomiten und Zittau, Mittel, Bluefy): Ruckler beim Nachladen seltener? FPS-Anzeige zeigt „Ruckler n/min“; nach einer Fahrt FPS-Anzeige antippen, oberste Liste (Ursachen) fotografieren. Danach gezielt: viele „Shader +n“ → Shader vorwärmen; viele „Zeichnen“ mit „Geometrie +n“ → Hochladen weiter verteilen.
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
