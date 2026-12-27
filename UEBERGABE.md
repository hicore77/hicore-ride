# Hicore Ride: Übergabe (aktueller Stand)

Stand: 27.12.2026. Online (main): **0.360.1** (Regenjacke bis 45 km/h) auf **0.360.0** (ruhige Feldkanten in den anderen Welten) auf **0.359.1** (vorberechnete Geländedaten erneuert) auf **0.359.0** (Trikottaschen, Bots ziehen Regenjacke an und aus) auf **0.358.0** (echte Waldwege in allen Welten mit Wegen). Ältere Versionen: `docs/ARCHIV.md`.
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
- Nie automatisch nachkaufen. Higgsfield (seit 27.11. Ultra, 3.000 Credits/Monat): bis 100 Credits je Aufgabe ohne Rückfrage, danach immer Verbrauch und Restguthaben nennen; darüber erst Kosten nennen und fragen. Stand 26.12. ca. 16:15 MEZ: 177,43 Credits (Heiko lud 200 nach; Figuren 0.291/0.293/0.296 zusammen 90).
- Senden, Buchen, Kaufen, Löschen nur mit Zustimmung. Keine Secrets ins Repo (Gemini-Schlüssel bleibt im Browser, Mapillary-Token in der Higgsfield-Sandbox).

**Arbeitsweise**
- Selbstständig abarbeiten, nach jeder Änderung testen, dann veröffentlichen.
- Neue Version = Versionsnummer im Menü, Commit, Vorschaubilder. Schema 0.x.y (kleine Schritte 0.12.1, größere 0.13.0). Nach 0.99.0 geht es mit 0.100.0 weiter, nicht 1.0.0 (Heiko 07.12.2026).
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
- Jedes reale Haus nur einmal. Higgsfield-3D nur für markante Bauten, sonst Hausbaukasten. Kein Türkis bei Umgebindehäusern. Umgebindehäuser haben nie ein Flachdach; nennt die Quelle ein Flachdach, ist es kein Umgebinde (Heiko 12.12.).
- Kein Ketten-/Freilaufgeräusch. Geräusche nur mit sichtbarem Anlass.
- Verkehr außerorts 80–100, innerorts 40–50 km/h, keine Unfälle, Überholer warten oder brechen ab.
- Segment-Bestzeiten und Bestenliste zählen nur mit echtem Trainer/Powermeter **und laufendem Puls** die ganze Wertung über, nie im Testmodus (Heiko 26.12.). Im Testmodus wird die Bestenliste trotzdem gezeigt („Test, zählt nicht“).
- **Bergregel (Heiko 26.12.):** Bergwertungen gehen vom niedrigsten zum höchsten Punkt, mindestens 90 % der Strecke bergauf. **Zielbogen:** ein Sprint hat für beide Richtungen denselben Bogen, nur der Start liegt auf der anderen Seite.

## 4. Architektur, Build, Tests, Veröffentlichen

**Code** (alles im Repo):
- `quelle/gpu/src.html`: der gesamte Spielcode (ca. 6.900 sehr lange Zeilen). Nur gezielt mit `grep -n` suchen, nie ganz lesen.
- `quelle/build_gpu.py` baut `quelle/gpu/index.html`, `gpu/data/`, `gpu/props/`.
- Seit 0.352.0 nimmt der Bau Kommentare und Einrückungen aus der Programmdatei (`quelle/js_klein.py`). `src.html` bleibt die Quelle, Zeilennummern in Fehlermeldungen gelten für die gebaute `index.html`. Die Schlüssel von `netpre.bin` und `huelle_dolo.bin` hängen am Funktionstext: nach Änderungen an Netz- oder Geländefunktionen beide neu erzeugen, Prüfung im Ladeprotokoll („eingesetzt“ statt „veraltet“).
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
DIR=/tmp/h1 JZ=sommer node thalt.js &   # 0.304.0 Sonneninsel mit angehaltener Bildschleife (nach „BEREIT“ in log.txt: thalt_lib_snip.js, dann z. B. tspar_snip.js oder tanfahrt_snip.js (0.308.0 Anfahrt je Baumart, Umriss je Entfernung) nach DIR/in/ kopieren): Dreiecke/Aufrufe/Speicher an 4 Stellen; alt PRE='window.OLD_SPAR=1'; mit Bots PRE="window.__BOTS='3'", Radtyp `window.__BIKE`, Tageszeit per localStorage `hicoreRide.tod`
W=insel node tlade.js        # Ladeprotokoll: Dateien/MB je Phase (Menü/Start/Fahrt), PRE='window.SHOW_ADMIN=1' zeigt den LDP-Kasten (0.61.2/0.62.0)
# Alle weiteren Prüf-Skripte (rund 75, je Thema mit Aufruf und altem Schalter): docs/TESTS.md, dort gezielt mit grep suchen und neue Skripte eintragen
```
- Alle Cloud-Tests laufen mit `?gl=1` (WebGL 2, Software-Rendering, 10–25 min je Lauf, im Hintergrund starten). Echtes WebGPU nur auf Hicores iPad.
- Im Cloud-Container ließ sich am 24.11. kein eigener `python3 -m http.server` starten (vom Auto-Modus abgelehnt). Deshalb `tests/serve.js`: Playwright liefert die Dateien über `page.route` direkt aus. Umgestellt sind terr2, tturn, tjump, tjun sowie die neuen tperf, tcar, ttree, tkreuz; ältere Tests lassen sich genauso umstellen.
- Blockiert aus der Cloud: github.io, Open-Meteo, Poly Haven, Overpass. Weg dorthin: Higgsfield-Sandbox (`sandbox_exec`).

**Veröffentlichen**
```bash
# Nur wenn Netz-Code (NETPRE.FN: rgBuildWays, gtSideIdx, gnNear, mk85J, jpBuild, waysLayer, gnLC, gnRG …) oder Zittau-Daten geändert: cd quelle/tests && node tnetpre_bau.js && cd .. && python3 build_gpu.py
# 0.195.0 Geländehülle Dolomiten: wenn Gelände-/Netzfunktionen geändert (Schlüssel BAUPRE.key über dlHull/terrainH/dlRockD/gnData/gdemH transitiv): cd quelle/tests && node thuelle_bau.js (baut danach selbst). Ohne neue Datei rechnet das Spiel live und merkt sie sich.
# 0.359.1 Im Schlüssel stecken auch aufgerufene Hilfsfunktionen (0.355.0 änderte Bäche der Sächsischen Schweiz, danach waren huelle_dolo.bin und die Schilder in netpre.bin ungültig). Darum nach JEDER Änderung an Gelände, Gewässern oder Netz prüfen: cd quelle/tests && W=dolo AFTER=tschluessel_snip.js node tstartprobe.js, dann W=zittau. Muss „eingesetzt“ und schilder „ok“ zeigen.
# 0.208.0 Nach region_rad.py-Neulauf: python3 quelle/werkzeuge/rad_anschluss.py (5 Radweg-Anschlüsse), danach tnetpre_bau.js + build
cp quelle/gpu/index.html webgpu-spiel/
rm -rf webgpu-spiel/data webgpu-spiel/props && cp -r quelle/gpu/data quelle/gpu/props webgpu-spiel/
rm -rf webgpu-spiel/rudern && cp -r quelle/gpu/rudern webgpu-spiel/   # 0.176.0 Ruderwelt (Quelle quelle/rudern/)
cp quelle/gpu/sw.js webgpu-spiel/   # 0.192.0 Service Worker (Dauer-Cache); nur nötig, wenn sw.js geändert wurde
# Version in src.html ("Version 0.x.y Beta"), Bilder nach vorschau/ + Eintrag oben in vorschau/index.html
# commit + push auf main; Workflow „Seite veröffentlichen“ (.github/workflows/pages.yml) stellt die Seite in 2–4 Minuten online
```
Pages veröffentlicht seit 12.12.2026 per GitHub Action (Settings › Pages › Source = „GitHub Actions“), nur `index.html`, `webgpu-spiel/`, `vorschau/`, `webgpu-test/` (~394 MB statt ~740 MB). `quelle/`, `docs/`, `supabase/`, `UEBERGABE.md` bleiben im Repo, sind aber nicht mehr unter github.io abrufbar. Neuer öffentlicher Ordner → in der Liste in `pages.yml` eintragen. Laufzeit greift nirgends auf `quelle/` zu (geprüft: Menü, Sonneninsel, Zittau, Dolomiten, Handy-, Login-, Strava-Seite ohne 404).

## 5. Aktueller Stand

**Letzte Versionen**

| Version | Inhalt |
|---|---|
| **0.360.1** | **Regenjacke: Umziehen in der Ebene bis 45 statt 35 km/h, bergab weiter bis 30** (Heiko 27.12. 13:57: „bitte auf, mach mal 45 km/h ändern, oder? 40?“; 45, weil 250 W rund 40 km/h ergeben). Nur `JK2.V=[30,45]`. Gemessen (Sonneninsel, simuliert, 150/200/250/300 W): an nach 63 s Regen, aus nach 40 s trocken (150 W: 59 s), höchstens 45 km/h. Sächsische Schweiz, 302 Stellen mit 200 W: an keiner der 54 Stellen mit mehr als 4 % Gefälle (bis 79 km/h) fängt er an. |
| **0.360.0** | **Ruhige Feldkanten in den anderen Welten, fest** (Heiko 27.12. 12:57 zur Kante aus 0.354.0: „sieht auf jeden Fall besser aus“). (1) Sächsische Schweiz + ERZTALER: Feldgrenzen kamen aus dem 10-m-Raster mit Zufallsversatz (Zacken); `saxFeldTex` glättet jetzt bis 500 m neben den Straßen (Nummer + Anteil, RG statt R), der Shader-Block SAXFELD mittelt 4 Zellen (4 statt 5 Rasterzugriffe, kein Rauschen). Speicher +2 bis +9 MB, Ladezeit Cloud ERZTALER 40 +0,4 s. Alt: `OLD_FELDZACK`. (2) Dreiländereck, Sächsische Schweiz, Dolomiten: Grünstreifen war schnurgerade, jetzt `xrWelle` (alt `OLD_XRWELLEW`). |
| **0.359.1** | **Dolomiten und Dreiländereck laden wieder mit vorberechneten Daten, Aussehen unverändert.** Seit 0.355.0 passten die Geländehülle der Dolomiten und die Schilder in `netpre.bin` nicht mehr zum Schlüssel, der erste Start rechnete sie neu. Beide Dateien neu erzeugt. Neue Prüfung `tests/tschluessel_snip.js` (siehe „Veröffentlichen“). |

**Busse: Kinder am Heckfenster sind Überraschung (Heiko 09.12. 17:20/17:21, nur manchmal):** nie in Spielertexten/Vorschau verraten. Fahrer 6,5–34 m hinter einem Bus gleicher Richtung → je Begegnung 28 % Los (`window.BUS_KIDS=1` erzwingt), 1–2 Kinder (WALK, Größe 0,6) stehen auf der Rückbank und winken dem Fahrer zu.

**Rast auf der Bank und Kaffeepause am Café sind Überraschung (Heiko 26.12.):** nie in Spielertexten, Menü oder Vorschau verraten, auch kein Hinweis beim Pausieren. Das Haus selbst darf man zeigen.

**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.


## 6. Nächste Schritte
0. **0.360.0 am Mac/iPad (Sächsische Schweiz, ERZTALER, Dreiländereck):** Feldgrenzen und Randstreifen natürlich genug? FPS gleich? Glättung: Glockengewicht 5.12 in `saxFeldTex`.
0. **0.359.0 am iPad (alle Welten, mit Bots, Regen an, nach gut 1 min aus):** Taschen und Beule groß genug, zu groß? Hineinfahren in den zweiten Ärmel und Einstecken jetzt echt? Ruckelt es, wenn Bots sich in der Nähe umziehen? Ist die Grenze 45/30 km/h (0.360.1) richtig? Stellschrauben: Beule `0.040` in `TASCHE.hoch` (danach `jacke_alles.sh`, der Stoff stößt an die Tasche), Tempo `JK2.V`, Zahl der Bots `KLEID.BOTJK`, Wartezeit `KLEID.RAIN_OFF`, Bewegung `JK2.AN`/`AUS` (danach `jacke_alles.sh`).
0. **0.358.0 am iPad (Dreiländereck, Dolomiten, Sächsische Schweiz, Wald und Feld):** Waldwege und Einfahrten überall so gut wie im ERZTALER? Wegarten (Schotter, Erde, Grasweg, Pfad) gut unterscheidbar? FPS wie vorher, vor allem mit MTB/Gravel im Dreiländereck auf Waldwegen? Stellschrauben: `wgnArt` (Belag), `WGN_STEIN` (Farbton), in `wgnCol` Spurabstand `gw` 0,7 m, Grasnarbe `dicht`.
0. **0.357.0 am iPad (auf die Bank setzen bzw. im Café, 10–50 s warten):** Greift und liest er natürlich, zu oft oder zu selten, zu lang? Handy groß genug zu erkennen? Stellschrauben: Uhr in `HDY.vor` (9–20 s, 22–50 s, 45–120 s, Dauer 6,5–12,5 s), Tempo `HDY.W`. Offen: Bots rasten auf Bänken bisher nicht, nur am Café.
0. **Kopfsteinpflaster (0.356.0) von Heiko am 27.12.2026 abgenommen, so lassen.** Nicht geprüft: Pflaster am Café und Ufer der Sonneninsel, ERZTALER 60/80/100 einzeln. Stellschrauben: `PFL.k`, `pflZeile`.
0. **0.355.0 am Mac/iPad (Sächsische Schweiz, Runde „Cunnersdorf und Krippen“, km 16–18):** Straßenrand und Gehweg jetzt richtig, Bach daneben echt genug? Noch eine Stelle, an der die Straße über dem Gelände liegt (Foto mit Kilometer)? Stellschrauben: Bachtiefe `L-1.6` in `saxUferH`, Wasserhöhe `-0.85` in `saxBachY`.
0. **0.354.0 am Mac/iPad (Sonneninsel, Querstraßen):** Übergang zum Feld jetzt richtig, oder noch zu wellig bzw. zu gerade? Stellschraube: die drei Stärken in `xrWelle` (0,32/0,24/0,07 m).
0. **0.352.0 am iPad (Sonneninsel, danach eine andere Welt):** Alles wie vorher (Autos, Leute, Hunde, Geräusche)? Bleibt eine Fläche länger als einen Moment unscharf (Konsole `KZF.nach`, `KZF.err`)? Kommt ein Geräusch beim ersten Mal hörbar zu spät? Läuft eine lange Fahrt (30+ min) ohne Absturz? Danach „⟳ Grafik“ einmal testen. Startet das Dreiländereck jetzt schneller (Ladeprotokoll „Netz vorberechnet: eingesetzt“)?
0. **0.351.0 am iPad/MacBook (ERZTALER, Sächsische Schweiz um Königstein, Dreiländereck):** Treppen und Geländer jetzt echt genug, Geländer zu oft oder zu selten? Noch ein Haus mit falschem Dach (bitte Foto mit Kilometer)? FPS in Orten gegen vorher. Stellschrauben: Geländer ab Stufenzahl und Stufenmaß in `khTreppe`, Sichtweiten `KH_TEIL`. Offen: kein Schnee auf Vordächern, Gauben und Stufen.
0. **0.350.0 am iPad/Mac (alle Welten, Regen):** Gischt jetzt immer hinter dem Hinterrad, auch in Kurven und Richtung Norden? Menge und Höhe richtig? Stellschrauben in `GIS.step`: Menge `14+10*WET.s`, Höhe `up`, Anteil Hinterrad 0,87; Wölkchen in `GIS.wolke`. Neu hinter Autos in den Straßennetz-Welten: zu viel? Offen: Bots und Mitspieler haben keine Gischt.
0. **0.347.0 am iPad (Dreiländereck, Sächsische Schweiz, Dolomiten, ERZTALER):** Sieht alles aus wie vorher, auch beim schnellen Umsehen und Wenden (fehlt am Bildrand etwas, ploppt ferner Wald auf)? FPS und Grafikspeicher im Leistungstest gegen vorher, besonders ERZTALER-Allee bei km 2,4 und Dolomiten; die Ersparnis ist in der Cloud nur in Dreiecken und Speicher messbar. Bleibt Luft, wäre der nächste Schritt der Baumradius (3D-Bäume weiter weg) oder die Schattenauflösung.
0. **0.343.0 am Mac/iPad (Sächsische Schweiz, ERZTALER, Dreiländereck):** Straßenrand jetzt gut? Flackert noch etwas, und wenn ja, wo (Welt, Ort, Foto)? Folgeversionen anderer Threads: gemeinsames Geländematerial für den Randstreifen (Wegrandpflanzen-Thread, ersetzt `OLD_RANDFARBE`), Waldwege samt braunen Keilen an Einmündungen, auffällige Häuser in der Sächsischen Schweiz (Häuser-Thread).
0. **0.342.0 am iPad (Dreiländereck, dann übrige Welten):** Ruckelt es beim Losfahren noch? Wenn ja: Foto vom Ladeprotokoll (Zeile „Startvorlauf“ mit „Regler vorab“) und von „Letzte Ruckler“. Erster Start je Welt dauert einmalig 2–10 s länger (Regler misst).
0. **0.341.0 am iPad (Sonneninsel, an mehreren Hunden stehen bleiben):** Klingt jeder Hund gleichbleibend und passend zur Größe, Dobermann tief genug, Spitz nicht zu schrill? Stellschrauben in `bellHz`: 340 (alle tiefer/höher), 1,1 (Abstand groß zu klein).
0. **0.338.0 am iPad (Dolomiten):** Straßenrand auf der Alm und im Tal gut, Alpenblumen erkennbar, Menge richtig? FPS gegen `window.OLD_DOLOGRAS=1` (neuer Weltstart). Stellschrauben: `WRP_ALP`, `WRP_MAHD`, `WRP_DICHTE`. Aufgefallen, nicht angefasst: dunkle, gestreckte Felswand direkt an der Straße bei km 45,3 mit gemalten Blütenpunkten darauf.
0. **0.337.0 am iPad (Dreiländereck, ERZTALER, Dolomiten):** FPS und Ruckler gegen vorher (Leistungstest)? Zittert nichts fern vom Start (Talsperre Bautzen, ERZTALER)? Lärchenfarbe in den Dolomiten gut? Kommt die Pause an einer Bank ohne Umweg durch Zaun oder Hecke aus? **Nicht übertragen:** Einmündungen und Abbiegebogen 0.305.0 (nur Welten mit `cross`; Kachelwelten haben eigene Kreuzungsflächen `jpBuild`), Straßenränder Querstraßen (laufen seit 0.253.0 überall), GPU-Gelände (Kachelgelände 10-m-Netz), Seebrücke/Eis, Café, uralte Eiche, Villen-Fensterbilder (Häuser: 0.336.0).
0. **0.336.0 am iPad (Sächsische Schweiz, Elbsandstein, Dreiländereck, ERZTALER, Dolomiten):** Häuser, Fenster und Zäune so gut wie auf der Sonneninsel? FPS in Zittau (viele Häuser, Shader je Bildpunkt teurer, in der Cloud nicht messbar) gegen `OLD_KH`. Laden die Dolomiten jetzt zuverlässig? Stellschrauben: Anteil Blumenkästen `K.kast` (0,42, Dolomiten 0,78), Sichtweiten in `KH_TEIL`, Dachton in `khDach`. Offen: kein Schnee auf Vordächern, Gauben und Stufen.
0. **0.335.0 am iPad (Sächsische Schweiz, Elbsandstein, Dreiländereck, ERZTALER):** Pflanzen am Straßenrand so gut wie auf der Sonneninsel, passen Arten und Menge (Wald, Acker, Ort)? Ploppt etwas auf, auch nach dem Abbiegen? FPS gegen `window.OLD_WRPWELT=1` (neuer Weltstart). Stellschrauben: `WRP_DICHTE`, `WRP_LAND`, `WRP_LEB`, Sichtweite `WRP.E`.
0. **0.334.0 am iPad (Sonneninsel, Regen und Winter):** Jacken, Capes und Schirme der Leute gut? Sticht irgendwo etwas durch? Weniger Ruckler, wenn Leute auftauchen (Foto „Letzte Ruckler“)?
0. **0.333.0/0.339.0:** Bis auf Bloom, Auflösung automatisch, FPS-Anzeige und Winterwetter auslösen, alle nur Admin, gibt es keine Versuchsschalter mehr. Heiko 27.12. 10:30 zu allem bisher: „hat mir alles gefallen“; einzeln nicht genannt hat er Alltagsfiguren anderer Herkunft, Herbstlaub am Boden, Straßenschnee. iPad-Bildrate der Mitglieder und Handys nicht gemessen. Vergleiche „alt gegen neu“ nur noch per `window.OLD_*` (nicht am iPad).
0. **0.332.0 am iPad (Admin, Sächsische Schweiz und Elbsandstein):** FPS und Ruckler (Leistungstest). Bäume, Schatten auf Wiese und Straße, Hecken gut? Tauchen beim Fahren Bäume plötzlich auf? Seit 0.333.0 für alle gleich, keine Schalter mehr.
0. **0.331.0 am iPad (Dolomiten, Dreiländereck, Sächsische Schweiz):** Laufen Kühe, Gämsen, Rehe, Hunde, Katzen, Reiterpferde dort so gut wie auf der Sonneninsel, auch am Hang? FPS gleich?
0. **0.330.0 am iPad (alle Welten, 3, 6 oder 12 Bots):** Begegnungen zu oft oder zu selten (Cloud, Sonneninsel, 12 Bots: etwa alle 40 s einer entgegen; 3 Bots deutlich seltener)? Ruckler je Minute mit 12 Bots gegen 0 Bots? Stellschrauben: `BOTF.R` (Umkreis), Anteil entgegen `n/3` in `verteil`/`streu`.
0. **0.329.0 am iPad (Sonneninsel, 6 Bots):** eine Runde fahren, dann FPS-Anzeige antippen und Foto der Liste „Letzte Ruckler“ + FPS-Anzeige. Grafik über 33 ms bei wenig CPU = Grafikkarte zu voll (dann Last senken: Laub, Schatten, Auflösung 90 %); Grafik und CPU klein = Aussetzer kommt von außen (Browser, Bluetooth). Ploppen Leute oder Hunde sichtbar auf?
0. **0.326.0 am iPad (alle Welten, 3 oder 6 Bots):** Wirken die Radfahrerinnen aus der Nähe und von vorn natürlich (Gesicht, Zopf, Schultern)? Stellschrauben: `def` in `BOTG.fem`, `BOTG.HAIR`, `BOTG.KIT`.
0. **0.323.1 am iPad (alle Welten, 3 bis 6 Bots, mit Autos):** Fahren Bots sauber am Rand, wirken Überholen und Einscheren natürlich, zu oft/zu selten? Warten Autos zu lange hinter der Gruppe? Ruckler je Minute mit und ohne Bots (0 Bots gegen 6 Bots, gleiche Strecke). Stellschrauben in `BOTF.step`/`altRiderPlan`.
0. **0.322.0 am iPad (Sonneninsel):** CPU je Bild gegen vorher (18 ms, 30 FPS am 26.12. 22:09, Bluefy, Herbst, Nacht), Leistungstest-Zeile „ohne Schnellweg“ gegen „Basis“, Ruckler je Minute. Bleibt irgendwo etwas kurz stehen oder in alter Farbe (Autos, Blinker, Schilder)? Dann `FASTR_ALLE` in anderen Welten prüfen. Weitere Kandidaten: Bäume 256 Zeichenaufrufe (je Art eigenes Material), Felsen 48, Figur 31.000 Dreiecke im Schatten.
0. **0.320.0/0.325.0 am iPad (Sonneninsel, Runde mit Querweg Nord, Café rechts nach ca. 450 m Querweg):** Heiko 26.12. 23:29: „echt gut gemacht“, bemängelt waren Absteigen, steifes Gehen (Bank-Thread) und Hand/Trinken/Bezahlen (0.325.0). Offen: sein Urteil zu Griff, Trinken, Bezahlen (Tempo `CAF_ZE`, `CAF_TRD`), Häufigkeit der Einkehr (`R()<0.2`, `L.bT` in `cafBots`), FPS am Café gegen `window.OLD_CAFE=1` (neuer Weltstart). In Gegenrichtung liegt das Café links gegenüber.
0. **0.319.0 am iPad (alle Welten, Nacht):** Autos hell und weit genug, Fernlicht nicht zu grell, blenden sie rechtzeitig ab? Laub dunkel genug? Reflektoren zu schwach/stark? FPS mit mehreren Autos nachts (in der Cloud nicht messbar)? Stellschrauben: `ALK.step` Teppich `t` 0,62 Nacht/0,36 Dämmerung/0,13 Tag, Luftkegel 0,4/0,15, Schein von Weitem `hb*min(11,0.8+r*0.05)`, Abblendabstand `hbD`; Laub 0,4 in `wayFeelFx`; Pfosten `RFL.step`. Offen: Verkehrsschilder werfen noch kein Licht zurück, Alltagsradler (`CYR`) haben keine Lampen.
0. **0.318.0/0.327.0 am iPad (Sonneninsel, neben einer Straßenbank Pause drücken, km 0,3 / 0,73 / 0,97 rechts, 1,16 / 1,35 / 1,45 / 1,88 links):** Absteigen, Gehen, Schieben, Sitzhaltungen, Hals und Bank jetzt natürlich? FPS an der Bank? Kamera beim Sitzen gut? Danach andere Welten (`RAST.bank` in addProps und `PBANK.setz` nur `insel`). Offen: kleiner lila Fleck am Handrücken des Handschuhs (alle Figuren, schon vor 0.318.0, nicht im Farbbild der `rider.glb`).
0. **0.317.0 am iPad (alle Welten, 3 bis 6 Bots):** Sehen die Bots aus wie du, Kleidung gut unterscheidbar, Übergang der Stufen bei ca. 8 und 24 m unsichtbar? FPS mit 6 Bots gegen vorher (`window.OLD_BOTFIG=1`)? Stellschrauben: Entfernungen `BOTG.lod`, Farben/Muster `BOTG.KIT`, Radmix `BOTG.typ`. Offen: Bots mit Regenjacken-Geste (heute nur Einblenden).
0. **0.315.0/0.321.0/0.324.0 am iPad (Sonneninsel, am besten Sommer und Frühling):** Optik von Heiko am 26.12. 23:44 abgenommen, seitdem für alle; Bild von 23:43 im Stand: 30 FPS (max 30), CPU 10 ms. Offen: Ploppt beim Fahren noch etwas auf, und wenn ja, wie weit vorn und was (Gras, Blüten, Halme)? Menge jetzt richtig? Stellschrauben: Mindestbreite 0,38 in `wrpNodes`, Übergänge `WRP.D`, Sichtweite `WRP.E`, Menge `(2.6+R()*3.0)/dens` in `buildVerge`, Artenanteile `WRP_W`, Stöcke `WRP_HO`.
0. **0.312.1 am iPad (alle Welten, Nacht/Abend/Regen):** Rücklicht, Lichtfleck und Kegel jetzt hell und breit genug? Stellschrauben in `BKL.step`: Rücklicht `lr.emissiveIntensity` 2,0 und `sr.opacity` 0,8, Lampe 2,8/0,95, Kegel in der Luft `beam.opacity` 0,32, Breite `bw` in `BKL.one`; Straßenfleck `ATMO.apply` 6,2 (Nacht) bzw. 2, `l.angle`/`l.target`. Offen: Alltagsradler (`CYR`) haben noch keine Lampen. Beobachtet (Cloud, live umgeschaltet, nicht neu): bei Nacht + Nebel stehen ferne Bäume hellgrau vor dunklem Himmel.
0. **0.306.0 am iPad (Sonneninsel, Villen an der Runde):** abgenommen 27.12. 00:14 („sehen super aus“), seit 0.333.0 fest für alle. Feinheiten: Putz rau genug oder zu rau, Fenster (Spiegelung, Gardinen, Pflanzen) glaubwürdig, Blumenkästen zu viele? Rauch im Herbst/Winter dezent genug? Stellschrauben: Putzrelief `HX_TAB` Zeile 1 (Wert 1.0), Spiegelung `F=mix(float(0.24)…` in `hxGlas`, Rauch `hxHeat`, Anteil Blumenkästen in `hxBoxen`.
0. **0.304.0 am iPad (Sonneninsel):** Verschwindet am Bildrand nichts beim schnellen Kamerawechsel? Sparpaket danach auf andere Welten.
0. **0.311.0 am iPad (Sonneninsel):** Wirken Kronen, Wiese und Randstreifen echter, zu dunkel unter den Bäumen, zu grelles Gegenlicht? Stellschrauben in `LL`: `sh` Lichtflecken im Schatten 0,5, `tr` Durchleuchten 0,8, `fs` gegen die Sonne 1,4, `cn` Kartenneigung 0,65, `wi` Wiese 1; `jt` Streuung je Zweig 0,5, `ko` Kontrast im Zweigfoto 1.
0. **0.316.0 am iPad (Sonneninsel):** Leistungstest-Zeilen „Feste Bilder“ und „Fernbilder Bäume“ müssen „komprimiert“ sagen (sonst Grund in Klammern), Grafikspeicher und FPS gegen vorher. Sehen Straße, Bögen, Schilder, Fahrer und ferne Bäume unverändert aus? Danach `texKompW` und `impKomp` für alle Welten.
0. **0.313.0 am iPad (Sonneninsel, Winter und Nebel):** Ferne kahle Bäume jetzt wie nahe, kein Sprung bei ca. 110 bis 135 m? Kronenränder ruhig, flimmert nichts? FPS gleich? Himmel bei Regen, Schnee, Nebel stimmig? Danach `dunHz` für alle Welten, `impA2c` mit den Fernfarben in andere Welten.
0. **Fernfarben (0.311.0):** Heiko 26.12. 21:20: „sieht schon recht realistisch aus und nicht so sprunghaft … gefällt mir schon richtig gut“. Als eigene Version auf die anderen Welten übertragen (Zittau, Dolomiten, Erzgebirge: Bildbaum färbt dort im Herbst noch ohne Baumart; `IMP.sp` für `!bvE` füllen und `SPT`-freie Helligkeit prüfen).
0. **0.308.0 am iPad (Sonneninsel):** Stehen die Bäume beim Heranfahren jetzt von Weitem fertig da (Übergang bei ca. 135 bis 110 m)? Auch im Winter?
0. **0.303.0 am iPad:** Gehen die Leute flüssig (auch Wanderer, Läufer, Kinder), Schäferhund hinten aufrecht genug? Stellschraube `hr:0.11` in `ANIM_J.hund_sch`. Heiko 26.12. zu 0.300.0: „schon wesentlich besser … Pferd super geworden“.
0. **0.297.0/0.299.0 (Heiko):** `bestenliste.sql` laut Heiko am 26.12. ausgeführt, Antwort der echten Datenbank noch unbestätigt (Testfahrt: keine Zeile „Server:“ in der Liste). Dann mit Trainer + Pulsgurt beide Richtungen: Zeit gespeichert, Platz/Name richtig, Trikot nur nach Sieg? Entscheidung offen: Bergregel auf die anderen Welten (Liste `docs/BERGWERTUNGEN.md`), Bestenliste/Gegenrichtung auf alle Welten (`SEGRK_ALLE`; Graph-Welten brauchen für die Gegenrichtung einen eigenen Weg über `SEG.geo`).
0. **0.305.0 am iPad (Sonneninsel, Querstraßen):** Abbiegen in beide Richtungen natürlich? Einmündungen sauber, auch bei Regen/Schnee/Herbst? Rand ohne Pflanzen jetzt richtig, unregelmäßig genug? Abstand zum Rand (0.302.0) gut?
0. **0.307.0/0.310.0 am iPad:** Hecken Weinauallee ok, auch im Winter? Quaderkern noch in `buildFencesHedges` (Dolomiten, Elbsandstein).
0. Offen aus 0.292.0: Eichenstamm „noch ein bisschen echter“ (z. B. Rinde am Wurzelanlauf, Furchen, Brettwurzeln).
0. Heikos Hinweis zu den Bäumen (26.12.): die neuen, unregelmäßigen Nadelbäume gefallen ihm, evtl. Anteil der perfekten alten Fichte senken. Uralte Eiche: Stellschrauben in `ueePlant`/`uralteiche`.
0. **0.291.0/0.293.0/0.296.0 am iPad (Sonneninsel, seit 0.333.0 für alle):** Fallen die sechs neuen Figuren auf (Gesichter, Größe, Kleidung)? Kein ausdrückliches Urteil von Heiko.
0. **0.290.0 am iPad (Sonneninsel, Runde mit Querweg Nord oder Süd):** Alltagsradler und Spaziergänger überall auf dem Asphalt/Boden? Wirkt es mit halb so vielen Leuten richtig (Stellschraube Faktor 2 bei `SPZ.t`/`CYR.t`)? Spaziergänger immer mit demselben Hund?
0. **0.288.0 am iPad (Sonneninsel):** Wirken die Bäume jetzt verschiedener (manche schief, breiter/schmaler, 4. Form)? Zu viel/zu wenig Schiefstand? Stellschrauben in `bwLean`: Anteile 0,6/0,93, Neigung 0,03/0,05/0,07.
0. **0.287.0 am iPad (Sonneninsel, alle vier Jahreszeiten über Menü › Jahreszeit):** Wirken die Bäume abwechslungsreicher (3 Formen je Art, Kiefer neu)? Blüten/Kätzchen im Frühling, Früchte im Sommer/Herbst an den Obstbäumen in den Villengärten und an Hasel/Holunder zu sehen, zu groß/zu klein/zu viele? Stellschrauben: Teile je Art `D` in `treeKit` (n, z, Farbe), Sichtweite `BV_DR` (35 m), Blattmenge großer Varianten `lf(k,kc)`. Danach auf Heikos Urteil: andere Welten (Mischungen `GT.mixLo/mixHi`, Bildbaum dort je Art).
0. **0.286.0/0.289.0 am iPad (Admin, Welt › Runden › Osterzgebirge › ERZTALER RTF 40/60/80/150 km):** 150er: Ladezeit/Grafikspeicher (größte Datei, 29.500 Häuser), stört die doppelte Durchfahrt Oberbärenburg–Dönschten? Startet jede Runde, Ladezeit, FPS? Strecke glaubwürdig (Klingenberg, Frauenstein, Schmiedeberg, Dippoldiswalde)? Start in Kurort Hartha: 40er/60er fahren wie im GPX ein Stück hin und am Ende auf derselben Straße zurück, stört das?
0. **0.285.0 (Heiko):** Wo genau war die Brücke von km 3,52 (Runde/Start)? Falls nicht Talsperre Bautzen: Stelle melden, dann gezielt nachsehen. Talsperre Bautzen: unter der großen Brücke jetzt frei durch?
0. **0.284.0 am Mac/iPad (Dreiländereck, Herbst, Waldweg wie Heikos Bild 21.12.):** Laub jetzt durcheinander, ohne Raster? Zu viel/zu wenig, Blätter zu groß/klein, Farben? Stellschrauben in `szLeaf3`: Dichte `drift.mul(3.6).add(0.5)`, Blattlänge `0.22*szb`, Lagen-Anteile 1,2/1,32/0,96. FPS sollte gleich sein.
0. **0.260.0 Runden-Welt Osterzgebirge am iPad (Admin):** Reiter Welt › Karte „Runden“ › Sachsen › Osterzgebirge › ERZTALER RTF 100 km. Startet, wie lange, FPS, Grafikspeicher (Leistungstest)? Strecke/Höhen glaubwürdig (Kamm Cínovec, Tharandt bis 16 %)? Wald am Kamm zu dünn? **0.261.0:** Erzgebirgshäuser glaubwürdig (Fachwerk/Bretter/Schiefer, Farben, Gauben), zu viele/zu wenige Fachwerkhäuser, Kirchen? **Nächste Versionen im selben Strang:** Busse nach Fahrplan + Weißeritztalbahn (Freital–Dippoldiswalde–Kurort Kipsdorf; Runde quert sie in Dippoldiswalde/Schmiedeberg), Wahrzeichen an der Strecke (Burg Frauenstein, Pinge/Bergbau Altenberg, Bobbahn, Huthäuser, Steinrücken, Advent Schwibbögen), Alltag in den Orten (`altOn` heute nur Sonneninsel/zittau), Runden 40/60/80 km (0.286.0) und 150 km (0.289.0) gebaut; 200/230 offen (reichen bis ins böhmische Becken und Müglitztal: Auszug/Gelände-/Nahbild-Ausdehnung prüfen wie bei der 150er, siehe 0.289.0). Daten neu: `python3 quelle/werkzeuge/erz_overture.py <ordner>` (braucht GPX-Ordner `<ordner>/gpx/` aus dem Veranstalter-ZIP, Host radteam-tharandterwald.de seit 25.12. in der Umgebung freigegeben) dann `RUNDE=… erz_bau.py <ordner>`; DEM/WorldCover/Sentinel-Dateinamen stehen im Kopf von `erz_bau.py` (S3). **Regel Heiko 13.12. 23:10:** in Runden-Welten nur die Strecke befahrbar, Nebenstraßen nur sichtbar. Hintergrund: `docs/STREAMING_PLAN.md` Abschnitt „Runden-Welten“.
0. **Zittau-Teil ausdünnen: entschieden „nicht umbauen“ (Heiko 13.12.).** Messung 12.12. (nur Cloud, kein Umbau): Wenn in Welt `zittau` nur Haupt- und Verbindungsstraßen (OSM bis unclassified) befahrbar wären, Nebenstraßen nur gezeichnet und Wege ohne Haus weg: Knoten 38.749 → 2.521, Heap nach Start −116 MB (Stadt) bzw. −138 MB (Oybin) von ca. 1 GB, Welt bauen ca. −1 s von ~10 s, Download −2,3 MB, Ruckler leicht weniger, **Grafikspeicher unverändert** (Texturen/Häuser/Wald bleiben). Nur Wege unbefahrbar: Heap bloß −13 bis −25 MB. Kosten: Gravel/MTB ohne Wege, Startkarte 0.125, Rennrad-Asphalt 0.75, Bergstraße/Eisenbahnstraße 0.74, 4 von 24 Ampelanlagen, 231 Einbahnkanten. Nächster Hebel fürs iPad: Grafikspeicher direkt (Texturen, Häuser, Wald).

0. **Ladeumbau Zittau (Plan `docs/STREAMING_PLAN.md` + Claude Doc mit Reiter „Oberlausitz und Deutschland“).** Heiko 08.12.: Zittauer Gebirge erst komplett in Kacheln, testen, dann Görlitz/Löbau/Bautzen; alles zusammenhängend Region für Region. Stand 0.144.0: Schritt 1 (0.136.0 Speicher), 2 (0.137.0 Netz vorberechnet), 3 (0.141–0.144 Kachel-Verwalter `ZK`: Hauptstraßen, Kreuzungen, Kreisel, Ring-Bauten, Wahrzeichen, Seen, Markierungen, Gleise, Wegbrücken) fertig; Nebenstraßen/Wege/Häuser/Wald (GT 500 m), Flüsse (ZF), OSM-Objekte (ZO) waren schon Kacheln. Bewusst global mit Grund: Grobnetz/Routing (Runden, Zufallsrunde), Fernsicht-Gelände und Fernhäuser, Berge mit Bauten (Oybin, Hochwaldturm, Hainfelsen; weit sichtbar), Ampeln/Blitzer/Tankstellen/Kelchsteine (Logik, klein), Unterführungen und Bergstraße (ihre Daten braucht Gelände/Gras überall, Netz je ca. 1 MB), Parkautos (Instanzen, Kacheln sparen nichts), Bahnübergänge/-brücken/Einschnitt (Logik/Gelände). Werkzeug für neue Regionen: `quelle/werkzeuge/region_kacheln.py` (OSM → 1-km-Kacheln in Zittau-Koordinaten, Netzstufe befahrbar/gezeichnet nach Heikos Regel, Häuser mit Höhe/Dach, Wasser, Orte; merkt fertige Teilflächen, aus der Claude-Cloud ist Overpass gesperrt → Higgsfield-Sandbox). Region Nord (Thread „Löbau, Görlitz und Bautzen anschließen“) läuft: 0.148.0 Straßennetz + Höhen + Boden + Fernsicht. Weiter in dieser Reihenfolge: (2) gezeichnete Ortsstraßen/Autobahn aus `/tmp/rn_drawn.json` (Funktion `netz`, neu erzeugen) ohne Ecke an der Fahrbahn + Häuser als Pakete (KCH2, Baukasten LoD2-Form + 12–15 Oberlausitz-Stile, Heiko 20:09), (3) Gewässer (Berzdorfer See, Talsperre Bautzen mit Wellen wie Olbersdorfer See, Teiche, Flüsse, Bäche, Gräben), (4) Eisenbahn mit Brücken/Unterführungen/Bahnübergängen (erledigt 0.159.0), (5) Ampeln, Tankstellen, Ortstafeln/Wegweiser, Fernhäuser/-wald regional. Bewusst offen in 0.148.0: B178 Nord und K8610 hängen nur über Zittauer Nebenstraßen an (Zittauer Hauptnetz endet dort mitten in der Stadt, Knoten 17/191); Polen östlich der Neiße ist mit drin (Overture), Entscheidung Zgorzelec offen; Kreuzungsflächen/Markierungen der Region kommen aus den normalen Kacheln (kein Extra-Code). Quellen für Vorlagen: Mapillary (Token nur Sandbox `mly/tok`), Panoramax (Görlitz ca. 250 Fotos), Wikimedia Commons für Wahrzeichen (Heiko 08.12. 21:30); in Datenquellen eintragen, sobald genutzt. Danach Etappen Liberec/Ještěd → Norden. In neuen Gebieten nur Straßen von Ort zu Ort befahrbar (Heiko 08.12.).
0. **Strava-Quellzeile „Hicore Ride“ (Heiko 14.12.):** geprüft, ohne Strava geht es nicht. Strava zeigt die Zeile (Symbol + „Zwift“/„WHOOP“) nur für Geräte aus seiner eigenen Zuordnungsliste. FIT: nur mit ANT+-Herstellernummer (gibt es nur für zahlende ANT+-Mitglieder); TCX/GPX: eindeutiger Creator-Name + Antrag über das Formular „Device Mapping“ in developers.strava.com/docs/uploads. Unser FIT schreibt schon `manufacturer 255` + `product_name 'Hicore Ride'` (file_id, device_info), das ignoriert Strava. Name/Beschreibung kommen an. Heiko 14.12. entschieden: Antrag erst beim öffentlichen Start (zusammen mit offizieller Strava-Button-Grafik).
0. Später (Heiko 02.12.): Optik von Hoch/Ultra angehen, Nadelbäume wirken dort gräulich (Standardmaterial + Umgebungslicht), Mittel gefällt besser.
