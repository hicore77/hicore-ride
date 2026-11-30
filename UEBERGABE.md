# Hicore Ride: Übergabe (aktueller Stand)

Stand: 30.11.2026. Online (main): **0.37.1** (ein Schalter alt/neu), davor **0.37.0** (Versuch Sonneninsel: KTX2-Texturen und Gelände auf dem Grafikchip, umschaltbar, Standard aus). Davor 0.36.1 (Shader im Hintergrund übersetzen), 0.36.0 (weniger Ruckler beim Nachladen).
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
| **0.37.0** | **Versuch Sonneninsel (nur dort, Standard aus): Fotos als KTX2 (ETC1S/UASTC), Gelände als CDLOD auf dem Grafikchip mit Höhenkarte, optional Feinstruktur im Shader; Speichermessung Zittau** |
| 0.36.1 | Shader im Hintergrund übersetzen: richtiges Bildziel, neue Objektarten bis zum fertigen Übersetzen ausgeblendet, Übersetzungen nacheinander; 1,8-s-Haken bei km 0,32 weg |
| 0.36.0 | Nachladen ohne Ruckler: Kacheln pendeln nicht mehr in Kehren, Zeitscheiben, Geländemaske 1 MB statt 4 MB, Ruckler-Protokoll |

**0.37.0 Versuch Sonneninsel** (Heiko 30.11. 12:05: „weniger Speicher, mehr Detail wie Unreal“ auf der Sonneninsel testen)
- Schalter (seit 0.37.1 einer, Heiko 30.11. 18:39 „überfordert“): Einstellungen › Grafik › „Versuch Sonneninsel“ `vAll` alt/neu (neu = UASTC + Gelände Grafikchip + Feinstruktur). Einzelstufen nur noch per URL. Gespeichert in `localStorage['hicoreRide.vers']`, per URL `&ktx=uastc&gter=2`. Wirkt nur auf der Sonneninsel (`versOn`), Zittau/Dolomiten unverändert. Wechsel baut die Insel beim nächsten Start neu (`VERS.sig`). Zahlen: `versInfo()` am Ende des Leistungstests; dort zusätzlich A/B „Gelände: altes Netz“ und „GPU ohne Feinstruktur“.
- KTX2: `quelle/ktx/{etc1s,uastc}/*.ktx2` aus `werkzeuge/ktx/ktx_bau.mjs` (ktx2-encoder MIT, jpeg-js BSD; einmalig `npm i`), Transcoder `quelle/basis/` (three r187, Apache-2.0, 57 KB JS + 527 KB WASM), Hauptthread ohne Worker (`ktxPrep`, `ktxTex` in `photoTex` und `grassDetailTexture`). Zielformat nach `renderer.hasFeature`: ASTC > ETC2 > BC. Cloud: 14 Texturen 10,7 → 1,3 MB (ETC1S), Transcoder-Start 0,4 s, Umwandeln 52 ms; PSNR ETC1S 27–35 dB (sichtbar weicher), UASTC 34–49 dB, UASTC-Dateien ca. 3,3× JPG-Größe. three `info` zählt komprimierte Texturen falsch (1 B), daher eigene Zählung `KTXV.bytes`.
- GPU-Gelände (`GTX`, `gtxBake/gtxSel/gtxUpdate/gtxFrag`): CDLOD (Strugar), Blatt 32 m, 7 Stufen, Morph im Vertex-Shader, Höhenkarte HalfFloat 1024² (Hoch 2048²), Farbe+luk RGBA8, Normalen je Pixel aus der Höhenkarte. `terrainMeshH` liefert `gtxH`. Cloud: Backen 0,27 s, Geometrie 2,3 → ~0 MB, Karten 7,3 MB, ~14k statt 40k Ecken, Höhenfehler zu `terrainH` 0,64 cm mittel / 16 cm max (altes Netz 62 cm max), am Straßenloch 0,5 cm max.
- Speicher Zittau am See (Cloud, Mittel, `tests/tktxmem.js`): three-Texturen 396–413 MB. Davon an Materialien 256–280 MB (Leinwände 160–184, Dateien/GLB 84, Fotos 12), Rest 161 MB außerhalb der Szene: Bildbaum-Atlas 37 MB + dessen Tiefenpuffer 28 MB (unnötig), 5 GLB-Texturen 1536² 60 MB hochgeladen aber nicht in der Szene, Rest-Hausatlas 2048² 21 MB, 6× Asphalt 512×2048 32 MB. Insel: Lochmaske 2048² RGBA 16 MB (R8 reicht, −12 MB).
- WebGPU (SwiftShader, `WGPU=1`): UASTC → ASTC 4×4, 2,7 MB statt 10,7 MB, Transcoder-Start 0,28 s. Dort je Bild GPUValidationError „Texture output“ (Nachbearbeitung), tritt genauso ohne Versuch auf, also älter; am iPad bisher unauffällig, evtl. Ursache der leeren Cloud-Bilder.
- Nicht in der Cloud messbar: Bluefy-Formate (ASTC erwartet), FPS/CPU am iPad, Optik (Cloud-Bilder zeigen derzeit nur Himmel/Grün, auch auf main; Ursache offen).
- Tests: `tests/tvers.js` (QS, versInfo, Höhenabgleich, WGPU=1 für SwiftShader-WebGPU), `tests/tktxmem.js` (Texturspeicher nach Herkunft).

**0.36.1 Shader im Hintergrund übersetzen** (Heiko 30.11. 11:59, iPad-Ruckler-Protokoll: bis 1,8 s „Zeichnen“ bei km 0,32 mit Shader +4, Start 231 ms, viele 45–113 ms; „schon wesentlich besser als vorher“)
- Ursachen (Cloud, `truck.js RND=2` listet jede neue Pipeline, `async false` = Bild hält an): (1) Vorwärmen kompilierte für die Leinwand, gezeichnet wird aber über die Nachbearbeitung ins Zwischenbild → `gpuCompile` setzt das Ziel `POST.sp.renderTarget` (wie `PassNode.compileAsync`), alt `OLD_WARMPASS`. (2) Fernes (> 1,5 km) wurde nie vorgewärmt, z. B. Schilderpfosten (`signMerge`), die aus 2,5 km im Bild sind = die 1,8-s-Stelle. Jetzt: ohne Texturen sofort mit vorwärmen, mit Texturen auf `LW.far`, `lwFar` prüft je Bild 40 davon und kompiliert sie (ohne Ausblenden), sobald < 1,5 km oder im erweiterten Blickfeld, alt `OLD_WARMFAR`. (3) `setInterval(pbrApply)` passte Materialien neuer Objekte erst bis 2,5 s später an → jedes neue Objekt wurde zweimal übersetzt; jetzt `pbrApply` sofort in `lateWarm`, alt `OLD_PBRNOW`. (4) Zwei gleichzeitige `compileAsync` brechen in three ab („_precompilationState is null“) → `gpuCompile` reiht ein (`_gcQ`, je Lauf höchstens 20 s).
- Unterwegs: Hook auf `Object3D.add` sammelt Neues (`LW.q`, ab Beginn des Vorwärmens), `lateWarm()` direkt vor dem Zeichnen baut je unbekannter Material-/Geometrie-Art einen Stellvertreter und kompiliert asynchron. Objekte dieser Art bleiben unsichtbar, bis die Pipeline fertig ist (`lwHide` überdeckt `visible`, merkt Setzen des Spiels, höchstens 6 s `LW_MS`), sonst würde das Zeichnen im selben Bild synchron übersetzen. Aus `NO_LATEWARM`, nur Ausblenden aus `NO_LWHIDE`. Zähler im Leistungstest unter der Ruckler-Liste („Im Hintergrund übersetzt …“, `LW.ok/to/err`).
- Ergebnis Cloud (WebGL-Rückfall, jedes 2. Bild gezeichnet): Dolomiten 1,2 km ab Start 6 synchrone Pipelines → 0–3 (Rest: Startbild, ein Material während laufender Übersetzung, Schattenbild von Tieren mit Skelett), Strecke km 0,2–0,35 keine mehr. Zittau 2 km: 3–4 (Wahrzeichen bei km 0,7 wenn das Übersetzen in der Cloud länger als 6 s dauert, Tiere mit Skelett). CPU je Bild für `lateWarm`/`lwFar` im Mittel 0,01–0,03 ms. Kein Mehrspeicher außer Stellvertretern (teilen Geometrie/Material).
- Offen/nicht in der Cloud prüfbar: echtes WebGPU am iPad (Pipeline-Schlüssel hängt dort zusätzlich am Bildformat/Samples, ist über das Ziel abgedeckt), Aufblenden neuer Objekte sichtbar? Startruck (Textur +29, Geometrie +92 im ersten Bild nach dem Start an anderer Stelle als beim Laden) und Erst-Uploads nicht angefasst. Skelett-Tiere (Schattenbild) nicht vorgewärmt.

**0.36.0 Weniger Ruckler beim Nachladen** (Heiko 30.11. 08:57, iPad Bluefy Mittel, Dolomiten: stabil 30 FPS, aber „kleine Ruckler beim Nachladen“)
- Messung `tests/truck.js` (neu): fährt die Strecke Bild für Bild ohne Zeichnen ab (`W`, `D0`, `KM`, `V` m/s, `TOP`, `PRE` z. B. `window.__SKIP=100` oder alte Schalter, `window.__EV` Ausdruck am Ende), misst je Bild die Zeit je Funktion (umwickelt) und die zum Hochladen markierten Bytes (Puffer, Texturen, neue Meshes). Zeichnen/Shader sind in der Cloud nicht messbar.
- Befund Dolomiten (Pocol, 3 km): Kacheln „hinter“ dem Fahrer wurden in Kehren weggeworfen und eine Kehre später neu gebaut (Richtung aus den letzten 25 m kippte): 218 Neubauten statt ca. 40, jedes Mal Gelände, Häuser, Wald, Fernsicht, Maske. Dazu Häuser-Abschluss bis 29 ms + bis 10 MB neue Puffer in einem Bild, Fernsicht neu verteilen 5–18 ms (ca. 380-mal), Geländemaske 4 MB (Leinwand 1024² RGBA) je Kachelwechsel.
- Behoben (`gtStream`): Richtung aus ca. 300 m Fahrt (`GT.trl`), Kachel wird erst weggeworfen, wenn sie 25 s nicht gebraucht wurde (`t.lw`), höchstens 12 aufgehobene und zusammen ca. 24 MB Häuser (`t.hb`). Alt `OLD_GTKEEP`. Häuser (`gtHousesGen`): Abschluss in Teilen, Gruppe hängt früh in der Szene, je Teil ein Bild (`yield 'F'`, `GT.hj.grp`, `gtHjDrop`), alt `OLD_HSPLIT`. Fernsicht: `fvFillGen` rechnet in Zwischenpuffer `FV.sc` (2,5 ms je Bild, `FV_FMS`), übernimmt in einem Bild, alt `OLD_FVSLICE`. Maske: `terrainHoleMaterial(…,{m8})` R8-Datentextur, `gtMask` füllt Bytes (Randpixel nach Abdeckung), alt `OLD_GTMASK`. Wald öfter abgeben, Zäune als `gtFenceGen`, alt `OLD_FOYIELD`. Kachel-Abschluss Wege/Treppen getrennt, alt `OLD_GTFS2`. Zittauer Objekte (`zoBuildGen`, `ZO.job`, 3 ms je Bild), alt `OLD_ZOSLICE`.
- Ergebnis Cloud, 5 km mit 40 km/h, Mittel: Dolomiten Bilder über 8 ms 371 → 21, über 16 ms 19 → 1, Kachel-Neubauten 329 → 127, mittlere JS-Zeit 1,65 → 1,33 ms. Zittau 205 → 34 bzw. 9 → 0. Geometrie der Kacheln am Ende +4 bis +6 MB (aufgehobene Kacheln).
- Ruckler-Protokoll `RK` (vor `LTEST`): je Bild Teile (Verkehr, Tiere, Objekte, Baumstufen, Kachel-Arbeit `GT.wk`, Bach, Fernsicht, Zeichnen) und beim Zeichnen neu angelegte Shader/Texturen/Geometrien (`renderer.info.memory`). Kommt ein Bild > 45 ms nach dem vorigen, wird das vorige gemerkt (12). FPS-Anzeige zeigt „Ruckler n/min“, der Leistungstest (FPS-Anzeige antippen) listet sie oben. Aus `NO_RK`.
- Offen: Heikos iPad-Urteil (Ruckler seltener? „Ruckler n/min“ und Leistungstest-Liste als Bildschirmfoto). Verbleibende Cloud-Spitzen 10–15 ms: `zaBatch` (Zittauer Objekte, Atlas beim ersten Mal), `gtRockMesh`, `gtFinishStep` Normalen, selten `hudStack` (erzwingt Layout), GC. Steht im Protokoll oft „Shader +n“, wären Shader vorwärmen der nächste Hebel.

## 6. Nächste Schritte

0000000000. 0.37.0 am iPad (Sonneninsel, Mittel, Bluefy): Versuch an/aus vergleichen (FPS, CPU-ms, Leistungstest-Kasten mit versInfo fotografieren), Optik KTX ETC1S vs UASTC, Geländeübergänge/Straßenrand. Danach Entscheidung: (a) schnelle Speichergewinne ohne neue Technik in Zittau (Tiefenpuffer Bildbaum-Atlas, ungenutzte GLB-Texturen, Rest-Hausatlas, Lochmaske R8), (b) KTX2 UASTC für Datei/GLB-Texturen in Zittau, (c) GPU-Gelände auf Zittau/Dolomiten übertragen.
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
