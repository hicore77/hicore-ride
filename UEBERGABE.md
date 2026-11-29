# Hicore Ride: Übergabe (aktueller Stand)

Stand: 29.11.2026. Online (main): **0.34.4** (Grafik-Neustart ohne schwarze Flächen). Davor 0.34.3 (Seeufer höchstens ca. 40° steil), 0.34.2 (Blätter am Hang geneigt), 0.34.1 (Knöpfe oben rechts nach unten, Vollbild-Knopf), 0.34.0 (Dolomiten: Lärche und Zirbe, Wegweiser, Bänke, Brunnentröge, Heuharfen, Alpenblumen, Alpendohlen). Davor 0.33.1 (Knopfreihe aufgeräumt), 0.33.0 (Höhenprofil klein, Abbiegeleiste unten).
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
| **0.34.4** | **Grafik-Neustart (⟳ Grafik) ohne schwarze Flächen: altes GPU-Gerät erst freigeben lassen, GPU-Fehler zählen, bei Fehlern alle Texturen neu hochladen, notfalls zweiter Neustart mit Pause, sonst Hinweis. Details unter 0.32.1.** |
| 0.34.3 | Seeufer flacher (Heiko: „40 Grad reichen“): neue Uferform `zwHsoft` über Uferabstand `zwSD` (Felder `ZW.sf`/`ZW.lx` aus `zwInit`), Land höchstens 0,62 m/m zum Wasser, unten bis 3,5 m Tiefe, ab 28 m ausgeblendet, Straßen ausgenommen, Uferdamm unter Wegen bleibt. Gemessen (terrainMeshH, ±20 m ums Ufer am Olbersdorfer See): max. 75° → 43°, über 50°: 229 → 0 Punkte; Wege unter Wasser 0. Regler `ZW_SLOPE`, alt `OLD_ZWSOFT`. Test `thang` (HM=m). |
| 0.34.2 | Gelandete wehende Blätter legen sich an die Hangneigung (`LEAVES.tilt`, alt `OLD_LEAFTILT`), Test `tleaftilt`. |
| 0.34.1 | Oben rechts frei: ✋ Gesten unten in der Reihe (🎥, ✋, Wenden, Pause, ⋯), 📱/Tasten/⛶ Vollbild im ⋯-Feld, 👁 Anzeige unten links; Minikarte/Profil/Fahrerliste in die Ecke |
| 0.34.0 | Dolomiten belebt: Lärche und Zirbe nach Höhe, CAI-Wegweiser, Bänke an Aussichtspunkten, Brunnentröge, Heuharfen, Alpenblumen (Wegrand + Wiesen), Alpendohlen mit Rufen |
| 0.33.1 | Knopfreihe unten rechts: sichtbar Kamera, Wenden, Pause, ⋯ (auf Höhe der Abbiegeleiste); ERG, ⟳ Grafik, Menü, Beenden im Aufklappfeld |

**0.34.0 Dolomiten belebt** (Auftrag aus Abschnitt 6 Punkt 0, Heiko 29.11.: „mach, wie es am besten ist“)
- Bäume: `treeKit` hat neu `larch` (Stamm + Zweigkarten, keine dunkle Kernkrone, Textur `larchBoughM` gezeichnet 256×128, ab Hoch 512×256) und `zirbe` (`decid('pine',…)` mit Kiefernzweig-Foto, säulige dunkle Krone). Nur in den Dolomiten gebaut: `DL_TREEK` = Fichte, Lärche, Zirbe, Kiefer/Birke (Rückfall), bushA/B (Latschen). `GT.mixD(h)` mischt nach Meereshöhe (<1.500 m Fichte 72 %, bis 1.800 m Fichte/Lärche, bis 1.950 m Lärche mit Zirbe, darüber Lärche/Zirbe). Bildatlas der Bild-Bäume dort 6 statt 14 Zeilen (ca. 22 MB weniger), `impAtlas` zeichnet beim Weltwechsel neu (`IMP.dl`). Minikrone Lärche = Kegel. Alt: `OLD_DLTREES`. Cloud: Nahbäume werden im Software-Renderer nicht gebaut, Einzelbaum prüfen mit `W=dolo KS=larch,zirbe DS=5,16 node tleaf2.js`.
- Kleinobjekte: `dlKlein()` hängt sich in das Wegkreuz-Mesh (`buildDoloShrines`, 1 Zeichenaufruf für alles): CAI-Wegweiser an Einmündungen von Wegen/Nebenstraßen (`ZGSIDE`, max. 34) und auf den 2 Pässen, Bänke dort, wo das Gelände hinter dem Platz weit abfällt (max. 16), Brunnentröge auf Almwiesen 1.450–2.250 m (max. 9), Heuharfen unter 1.650 m (max. 7; in den Dolomiten eher selten, Heiko hatte sie gewünscht). Liste `window.DLKLEIN` (Stand: 26/10/7/5). Aus: `NO_DLKLEIN`.
- Alpenblumen: Wegrand (`buildVerge`) mit Enzian, Arnika, Glockenblume, Trollblume, Edelweiß, Silberwurz, Klee, Schafgarbe (`bloomTexture`, gleiche Artenzahl wie vorher); Wiesen: `dlBlumenNode` im Gelände-Shader (Almgras-Maske, Punkte bis 40 m, fleckige Dichte), auch auf dem Grasstreifen an der Straße. Aus: `NO_DLBLUMEN`.
- Alpendohlen: der Starenschwarm aus `buildFauna` ist in den Dolomiten ein Trupp von 16 Dohlen (Mittel; Niedrig 10) über 1.750 m, kreist 60–110 m seitlich, segelt meist; Rufe `sfx/dl_dohle.mp3` (Higgsfield Mirelo, 1 Credit) alle 18–48 s. Alt: `OLD_DLDOHLE`.
- Messung `tatlas.js` (Cortina-Start, Mittel, Cloud): Zeichenaufrufe 547 → 533, Material-Texturen 158,6 → 158,4 MB, dazu Bildatlas −22 MB; CPU-Renderzeit Cloud 7,0 → 8,1 ms (Cloud schwankt stark, am iPad prüfen). Prüfbilder vorschau/340_*.
- Offen: Heikos iPad-Urteil (FPS am Giau/Falzarego auf Mittel, Lärchen glaubwürdig?, Blumen zu viel/zu wenig?, Dohlen sichtbar?). Nicht gemacht: Kühe mit Glocken in Zittau, Gipfelnamen, Holzzäune, Kapellen.

**0.33.0 HUD-Umbau** (Heiko 29.11. 17:47): Klasse `body.hl2` (gesetzt in `applyHud`, alt: `window.OLD_HUDLAY`). CSS-Block direkt nach `.ctrl{…}`, Handy-Teil in `@media (max-width:700px)`, Handy quer in `@media (max-height:520px) and (min-width:701px)` (Profil unten rechts neben der Leiste). `#junc` sitzt per CSS unten (`bottom:16px`, `display:flex` über `jDisp()`), ist nicht mehr im `hudStack`; „Danach“ (`.j2`) ohne Zieltext. Profil `.prof` 190×46 px unter `#mmap` (Handy 104×32 über der Minikarte), Beschriftung kurz („13,1 km · 247 Hm“), Punkte kleiner. `.board` nur mit Mitfahrern (`body.solo`). Test `thud.js` prüft jetzt auch `.prof`, `.ctrl`, `.board`, `#mmap`, `.side` auf Überlappung, `XV=844x390,820x1180` für weitere Fenstergrößen. Bilder vorschau/330_*. Offen: Heikos Urteil am iPad; bei vielen Abzweigen (5+) wird die Leiste breit, ggf. Knöpfe kürzen.

**0.33.1 Knöpfe** (Heiko 29.11. 19:52–19:55, „Kamera drauf lassen“, „HUD ordentlich aufräumen“): `ctlMore()` nach `bPause.onclick` verschiebt `bErg`, `bGfx`, `bMenu`, `bEnd` in `#ctlMore` (IDs/Handler bleiben), neuer Knopf `#bMore` „⋯“, Klasse `body.cm2`. Ab 1000 px Breite `.ctrl` unten (`bottom:16px`), Abbiegeleiste dann höchstens `100vw − 520px`; schmaler darüber (88 px, Handy 108 px). Fahrerliste bleibt allein aus, mit Bots/Mitfahrern unter dem Profil (Einstellung „Fahrerliste rechts“). `thud.js`: `MORE=1` (Bild aufgeklappt), `BOTS=3`. Bilder vorschau/331_*.

**0.34.1** (Heiko 29.11. 20:07): Klasse `body.cm3`, alles in `ctlMore()`. Wichtig: `$()` findet nur Elemente im Dokument, also Texte setzen, bevor Knöpfe ins noch lose `#ctlMore` wandern. Vollbild `#bFull`: `requestFullscreen({navigationUI:'hide'})` bzw. `webkitRequestFullscreen`, `window.FSOK` = Browser meldet Unterstützung, sonst Meldung „Vollbild erlaubt dieser Browser nicht“. Bluefy am iPad ungeprüft. `#bHud` bleibt außerhalb von `.ctrl`, weil „nur oben“/„aus“ die Knopfreihe ausblenden; Handy hochkant oben rechts, Handy quer oben links neben den Kacheln. `#gestMenu` öffnet über der Reihe. Abbiegeleiste ab 1100 px leicht links der Mitte (`left:calc(50vw - 40px)`, höchstens `100vw − 720px`), 1000–1099 px Knöpfe darüber. Bilder vorschau/341_*.

**Kacheln/Rand (0.17.0):** Details (Datenquellen, `rand_auffuellen.py`, `kacheln.py`, `KC`/`kcTick`/`kcReady`, Felsen, Zäune, Wanderer `HIKE`, Tests `tkc`/`thike`) jetzt in `docs/ARCHIV.md`.

**Fahrgefühl auf Wegen (0.17.1):** Details (`WF`, `wayFeelStep`, Pfützen `WET.p`, Matsch, Test `twet`) jetzt in `docs/ARCHIV.md`.

**Echte Bäume aus Luftbild (0.17.2):** Details (Quellen, Kette `werkzeuge/chm_ausschnitt|dop_holen|dop_baeume|dop_einfuegen`, `gnDopW`, `NO_DOPT`, Test `tdop`) jetzt in `docs/ARCHIV.md`. Nächste Ausschnitte: gleiche Kette mit anderer bbox.

**Hotfix 0.17.3:** Details (Nahgras/Acker auf Wegen, `gfCell`, `NO_GFWAY`, Test `tgf`) jetzt in `docs/ARCHIV.md`.

**Treppen 0.18.0, Rennrad nur auf Straßen 0.18.1, echte Bäume/Wald/Äcker 0.19.0:** Details (`stairInit`, `STAIR`, `tstair`, `okS`, `dop_gebiet.py`, `dop_maske.png`, `NO_DOPT`) jetzt in `docs/ARCHIV.md`. Gut erreichbare Treppen: Jonsdorf Auf der Heide 9 Stufen (Weg-ID 41396618), Oybin Kammstraße (1209305178).

**Tschechien (0.19.1), Hotfix Zaun/Arm (0.19.2):** Details (ČÚZK-Orthofoto, `dop_gebiet.py ergaenzen cz`, `tstairfit`, `propOnWay`, `tprobe`, `tcarry`) jetzt in `docs/ARCHIV.md`. Achtung: Weg-ID 41396618 liegt in Jonsdorf, die Oybiner Treppe ist 1209305178.

**Schultern 0.19.3–0.19.8, Gabeln 0.19.5:** Details (`carryGripPar`, `carryBody`, `carryRig`, `taperLeg`, `forkStep`, Tests `tcarry`/`tdismount`/`tbike`, Schalter `OLD_CARRY*`, `OLD_DISMOUNT`, `OLD_GRAVELFORK`, `NO_FORKMOVE`) jetzt in `docs/ARCHIV.md`.

**Leistung 0.20.0–0.21.0** (Details 0.20.0–0.20.2 in `docs/ARCHIV.md`): Kachelwald gebündelt (`GT.w`, `OLD_GTW`), Baumschatten nur nah (`OLD_TREESH`), HUD sparsam (`OLD_HUD`), Leistungstest per Tipp auf FPS-Anzeige (`LTEST`), Messung `tests/tgpuperf.js`. iPad-Lesart: Chrome hängt an Pixeln, Bluefy an den Bäumen.
**Drivo 0.25.1–0.25.5:** Details (Bluefy-optionalServices als Text, Elite-Widerstand `[0x01, g*10+10]` auf 347b0010, Kadenz aus 0015 Byte 3, `bt-test.html`, Schalter `OLD_BTOPT`, `NO_ELITESLOPE`, `OLD_ELICAD`) jetzt in `docs/ARCHIV.md`.

**0.29.0 Blätter, 0.29.1 Zufahrten zum See:** Details (`LEAF_PH`, `OLD_LEAFPH`, `LEAF_LO`, `tleaf2`; `OLD_ZUF`, `rgBuildWays`, `tzuf.js` mit `tzuf_ev/`) jetzt in `docs/ARCHIV.md`.

**0.32.3 Seeufer, Karte, Abbiegehinweise, Wegbrücken** (Heiko 29.11. 17:43 und 18:32, iPad, Olbersdorfer See und Olbersdorf)
- Gewässer kommen aus ESA WorldCover (10-m-Zellen, `ZW`/`zwInit`), nicht aus OSM-Umrissen. Uferwege liegen oft genau am Zellrand und wurden mit der Seemulde abgesenkt. Jetzt: Wegstücke in Wassernähe als Index (`ZW.ws`, `zwWayD`), unter Wegen bleibt das Gelände in `zwH` mindestens 0,45 m über dem Spiegel (voll bis 4 m neben dem Wegrand, bis 12 m ausgeblendet). Wegpunkte unter Wasser 24 → 0 (`tests/tkarte.js` STAT). Alt: `OLD_ZWWAY`.
- `zwWet(x,z,m)`: Punkt sichtbar im Wasser (min. aus `terrainH` und 10-m-Netz `terrMeshY` unter Spiegel+0,3). Genutzt im Kachelwald (Wald- und OSM-/Luftbildbäume, Sträucher, Zähler `GT.wetN`, `GT.dopN.wet`) und in `inPond()` (Gras, Felsen, Zäune, Deko). Alt: `OLD_ZWWET`. In der Cloud wird der Wald am See nicht gebaut, die Wirkung auf Bäume ist dort nicht als Bild prüfbar.
- Striche neben Feldwegen: die Böschung (`gtSideMesh`, Schürze bei angehobenen Wegen) lief am ganzen Wegstück mit, sobald es irgendwo angehoben war, als 10 cm schmaler (im Wald brauner) Streifen am Wegrand. Jetzt nur, wo der Weg ≥ 0,12 m über dem Gelände liegt. Alt: `OLD_SKIRTALL`.
- Karte: `mapLayers()` zeichnet einmal je Welt Wege (`ways.bin`, Feld-/Schotter-/Radwege durchgezogen, Pfade/Fußwege gestrichelt), Nebenstraßen (`side2.bin`), Wasser (Zellen aus `ZW`), Strände/Parkplätze/Camping (`ZGOBJ`) als Path2D je 1-km-Feld; `mapPaint()`. Große Karte: Grund liegt in `BM.base` und wird nur bei Verschieben/Zoomen neu gemalt (Cloud 28 ms), der 500-ms-Takt malt nur Strecke/Pfeil. Minikarte: Hintergrund in `MM.bg` (3,6 km), neu erst nach 700 m; vorher wurde das ganze Netz alle 250 ms gezeichnet, also eher weniger CPU als vorher. Alt: `OLD_MAPWAYS`.
- Abbiegehinweise (`gHideOpt` in `gMakePend`): nie Fußwege (ways c 12), Treppen (15), Gehwege (side c 9); an Kreiseln (25 m) mit jedem Rad nur Hauptnetz; Rennrad zusätzlich ohne Wege, Zufahrten, verkehrsberuhigte Bereiche (side c ≥ 5). Kreisel Olbersdorf (Oybiner/Bertsdorfer Straße, 1374/−1666): Rennrad 7 → 3 Möglichkeiten. Befahrbarkeit unverändert, geplante Route wird nie ausgeblendet. Alt: `OLD_OPTHIDE`. Test: `SP='{"x":3480,"z":-4610,"n":"T"}' BK=road PRE='window.MAXD=9000' EVF=tzuf_ev/abzweige.js node tzuf.js`.
- Wegbrücken (`buildWayBridges`): seit 0.29.1 reichen angebundene Brücken bis zum Straßenknoten. Teile auf der Fahrbahn (+0,8 m) werden abgeschnitten, Stücke quer über die Straße ohne echte Höhe (< 4,5 m) fallen weg (`window.WBCLIP` zählt). Alt: `OLD_WBCLIP`.
- Offen: Heikos iPad-Urteil (Ufer, Karte lesbar?, Abbiegehinweise jetzt richtig dosiert?, Brücken Olbersdorf). Wasserkanten auf der Karte sind treppig (10-m-Zellen); genauer ginge es mit OSM-Wasserflächen über die Sandbox.

**0.32.1 Grafik-Neustart ohne Fahrtabbruch** (Heiko 29.11. 18:32: in Olbersdorf Bild eingefroren, Zählung/Watt/Drivo-Widerstand liefen weiter)
- Ursache dieser Art: GPU-Gerät (WebGPU) bzw. WebGL-Kontext verloren, meist Speicherdruck. three.js setzt dann `renderer._isDeviceLost` und zeichnet still nichts mehr; `frame()` rechnet Logik, HUD, Aufzeichnung und `sendGrade` im selben rAF-Takt weiter. Bisher nur geloggt (WebGPU) bzw. Seite neu geladen (WebGL-Kontext, Fahrt weg).
- Block `GFXR` vor `HUDT`: `gfxHook` (hängt sich an `renderer.onDeviceLost`), `gfxLost` (max. 3 automatische Neustarts in 3 min, danach nur Hinweis), `gfxRestart` (altes Gerät freigeben, neue Leinwand mit denselben Zuhörern `canvas._ls`, neuer `WebGPURenderer`, Einstellungen übernehmen, `gpuSetup`, Bildatlas der Bäume neu `impAtlas(IMP.def,true)`, `pbrEnv`/`bikeEnv` neu, `warmShaders` max. 25 s, dann `GPU_READY`). Wächter (`setInterval` 200 ms): `renderer._isDeviceLost` prüfen; steht rAF länger als 1,5 s, rechnet er `frame(now,true)` (ohne Zeichnen) weiter und startet nach weiteren 8 s die Grafik neu; doppelte rAF-Ketten enden über gleichen Zeitstempel. 60 Zeichenfehler in Folge lösen ebenfalls aus. Knopf `bGfx` „⟳ Grafik“ in der unteren Leiste. Protokoll `localStorage['hicoreRide.gfxLog']`, aus: `window.NO_GFXAUTO`, `NO_GFXWARM`.
- `freeCv` (Leinwand-Texturen nach Upload auf 1×1) greift unter WebGPU nie: three r187 ruft `texture.onUpdate` im WebGPU-Renderer nicht auf. Die Leinwände bleiben also voll im Arbeitsspeicher (Vorteil: Neustart kann sie neu hochladen). PNG-Sicherung für den WebGL-Pfad ist eingebaut (`FREECV`, `gfxRestoreCv`), greift dort aber derzeit auch nicht.
- Blattfotos: `leafHiRes()` 1024 px nur noch ab „Hoch“ (`LEAF_HI` erzwingt), Mittel/Niedrig 512 px.
- Test `tests/tgfx.js` (Zittau, See, Sim 250 W): Kontextverlust → Neustart 7,3 s (Cloud), Knopf 7,1 s, Bildschleife gesperrt → Logik läuft weiter, Neustart 7,3 s; Bild danach gleich (Bäume-Bildatlas, Wasser, Figuren). Gibt auch Speicher aus.
- Speicher (three `renderer.info.memory`, Cloud, Mittel, Olbersdorfer See, 800×450): Texturen 446 MB, Geometrie ca. 115 MB, gesamt 564 MB. Größte Brocken: Wahrzeichen-Modelle (`landmarks`, 13 × 1024² ≈ 70 MB), Oybin-Berg 2 × 2048² ≈ 42 MB (auch 5 km entfernt geladen), Leinwand-Masken (u. a. 2048² Objekt-Atlas `zoatlas` 21 MB, mehrere 512×2048), Wege-Atlas 12 MB.
- **0.34.4** (Heiko 29.11. 21:45, Bild IMG_3104: nach „⟳ Grafik“ manchmal Straße, Fassaden, Dächer, Gelände schwarz, auch wenn vorher alles lief): in der Cloud (WebGL) nicht nachstellbar. Vermutung: am iPad (WebGPU) leben altes und neues Gerät kurz gleichzeitig, große Texturen werden angelegt, aber nicht befüllt (Speicher). Jetzt: `gfxRestart` wartet auf `device.lost` des alten Geräts (max. 2 s) plus Pause 1,2 s (`GFX_PAUSEMS`); `gfxHook` hängt sich auch an `renderer.onError` (`GFXR.errN`, Log „GPU-Fehler: …“). Nach Neustart 25 s Beobachtung (`gfxCheck`/`gfxErrSeen`): erster Fehler → nach 2,5 s `gfxTexAll()` (alle Texturen `needsUpdate`, nur einfache Objekte/Arrays durchlaufen, TSL-Knoten sind Proxys!), kommen danach weitere Fehler → `gfxRestart('retry')` mit 3 s Pause; bleibt es kaputt → Hinweis „Grafik unvollständig – Seite neu laden oder Grafikstufe senken“. Test `tgfx.js` mit `ONLYERR=1 ERRT=1` (künstlicher GPUOutOfMemoryError): Texturen neu (223) → zweiter Fehler → Retry-Neustart 9,7 s. Offen: am iPad bestätigen; Log `localStorage['hicoreRide.gfxLog']`.
- Offen: am iPad prüfen, ob Neustart klappt und wie lange er dauert; ob Einfrieren seltener wird. 0.32.2 hat die Wahrzeichen schon verkleinert (Messung Cloud: Texturen 459→416 MB, gesamt 579→535 MB, danach noch Burg Oybin). Nächste Hebel: ferne Wahrzeichen erst nahe laden, Leinwand-Masken (u. a. `zoatlas` 2048²).

**0.31.0/0.32.0 Bewegte Badegäste:** Details (`bade_anim.py`, `zs_anim.glb`, Block `ZAN`, `zanOn`, `ZAN_WALK`, `NO_ZANIM`, Test `tzan`) jetzt in `docs/ARCHIV.md`.

**0.30.0 Unbekleidete Badegäste:** Details (MakeHuman-Quelle, `mh_basis.py`, `fkk_figuren.py`, `ZO_FKK`, `zgFkk`, `NO_FKK`, Atlas fast voll) jetzt in `docs/ARCHIV.md`.

**0.27.0 Zittau originalgetreu (OSM-Objekte, Olbersdorfer See):** Details (`osm_objekte.py`, `ZO`/`zoInit`/`zoStep`, `zgBad`, `OLD_ZGPROPS`, Test `tzo`) jetzt in `docs/ARCHIV.md`.

**0.26.0 Tiere in den Dolomiten:** Details (`buildDoloFauna`, `dlFaunaStep`, `DLF`, Yeti, Töne `dl_*`, `NO_DLFAUNA`) jetzt in `docs/ARCHIV.md`.

**0.25.0–0.25.9 Dolomiten (Daten, Höhenmodell TINITALY, Fels, Himmel, Bäche, Häuser, Wegkreuze, Felsbrocken):** Details jetzt in `docs/ARCHIV.md` (Werkzeugkette `dolo_bau.py` → `dolo_terrassen.py` → `dolo_detail.py` → `build_gpu.py`, Test `tdolo.js` mit `V`, `EV`, `EVB`, `EVN`, `NEAR`, `WAT2`, `SHR`).

**Bluefy-Anmeldung 0.24.2:** Details (`ACC.blu`, `ACC.handStart`, Kanal `hl:CODE`, `ACC.give`, Test `thlogin`) jetzt in `docs/ARCHIV.md`.


**0.23.1 Restpunkte, 0.23.2 Autoräder:** Details (`twend`, `OLD_STAIRFLOAT`, Dachschnee `SNOWCAP`, `saveSheet`, `steerStep2`, `OLD_WHEELS`, `OLD_CARSTEER`) jetzt in `docs/ARCHIV.md`.

**Handy-Fernbedienung 0.23.0:** Details (Seite `quelle/handy/`, Kanal `hc:CODE`, `CMP`, `NO_CMP`, Test `thandy` mit `fake_supabase.js`) jetzt in `docs/ARCHIV.md`. Online: https://hicore77.github.io/hicore-ride/webgpu-spiel/handy/

**Tiere und Autos 0.22.0:** Details (`ANIM_CFG`, Gangarten, `deerStep`, `blinkStep`, `wheelGeo`, `gtFinishStep`, Test `tanim`) jetzt in `docs/ARCHIV.md`.

- 0.21.0 Impostors (`IMP`, `impR` 60 m, `OLD_IMP`), Ruckler-Messung `tstutter2`, `upR`/`OLD_UPR`: Details in `docs/ARCHIV.md`. Poly Haven ist Standard.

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

00000000. 0.32.3 von Heiko am iPad bestätigt (29.11. 21:47, „alles super am Seeufer“). 0.34.2/0.34.3 am iPad: Blätter am Hang nicht mehr waagerecht? Ufer jetzt ca. 40° (Heikos Wunsch), passt das? Bäume/Sträucher weiter nicht im Wasser?
00000000. 0.32.1/0.34.4 am iPad: „⟳ Grafik“ mehrmals während der Fahrt tippen, bleiben Flächen schwarz? Hinweis-Text? (Dauer, Fahrt läuft weiter?); bei echtem Einfrieren `localStorage['hicoreRide.gfxLog']` bzw. Hinweis-Text notieren. Bei weiteren Ausfällen Texturen senken (siehe 0.32.1).
0000000. 0.31.0/0.32.0 am iPad: CPU-ms am See auf Mittel mit vorher (11–12 ms) vergleichen; Schwimmer, Umdrehen, Läufer glaubwürdig? Falls zu teuer: `ZAN_WALK`/Anzahl senken oder `NO_ZANIM`.
000000. 0.30.0 am iPad: FKK-Strand (gegenüber Captain Hook) und Nordstrand ansehen, Figuren glaubwürdig? Schweben/versinken? FPS auf Mittel am See. Mögliche Verbesserungen: Handtücher unter Liegenden, mehr Posen/Körper, Gesichter feiner (Kopf hat schon doppelte Texturfläche).
00000. 0.29.1 am iPad: August-Bebel-Straße Richtung Olbersdorf mit MTB/Gravel rechts zum See abbiegen, Kreisel Pethau „Zum See“ bis Captain Hook; fehlen noch Abzweige? Danach evtl. Parkplatzgassen/Zufahrten am See aus OSM ergänzen (fehlen bewusst).
0000. 0.29.0 am iPad: nah an Bäume heranfahren (Blattadern sichtbar?), wegfahren (Übergang zu Bildbäumen ab ca. 60 m unsichtbar?), FPS auf Mittel.
000. 0.28.0 am iPad: FPS/CPU-Anzeige auf Mittel am See und in Jonsdorf mit 0.27.0-Werten vergleichen (vorher 8,8–10 ms am See), Strand/Camping/Schilder/Ampeln unverändert? Danach Blätter-Nahdetail.
00. Zittau 0.27.0: Heikos iPad-Urteil (FPS am See auf Mittel, Strand/Camping/Parkplätze, fehlt etwas?). Danach nächster Schritt laut Gedächtnis: Texturatlas, dann Blätter-Nahdetail. Weitere Originaltreue Zittau: Baumarten/Sträucher, Zäune aus OSM (barrier=fence), Spielgeräte genauer.
0. Dolomiten: Heikos iPad-Urteil zu 0.34.0 (siehe Abschnitt 5) und zu 0.26.0/0.26.1 (FPS auf Mittel, Tiere, Bach, Kehren). Offen: Kühe mit Glocken auch in Zittau, Gipfelnamen, Kapellen, Holzzäune, Balkone-Bug, Bachufer zackig?, schräger Baumstamm bei km 0,47 der Abfahrt, Durchlass (Wasser unter der Straße durch statt Mauer mit Rohr). Danach Nahdetail nach Entfernung (Rinde/Gras/Fassaden), Licht/Atmosphäre, Bäche Boite/Cordevole türkis mit Rauschen.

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
