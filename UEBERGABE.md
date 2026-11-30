# Hicore Ride: Übergabe (aktueller Stand)

Stand: 30.11.2026. Online (main): **0.40.0** (fehlende OSM-Gebäude rund um den Olbersdorfer See, Diagnose-Balken nur noch bei echtem Startabbruch). Davor 0.39.0 (Modell- und Dateitexturen als KTX2 UASTC, Schalter „Texturen komprimiert“, Standard an), 0.38.0 (weniger Grafikspeicher in Zittau).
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
| **0.40.0** | **521 fehlende OSM-Gebäude rund um den Olbersdorfer See (Haus am See, HYVA, Garagen, Hochschule …); Diagnose-Balken nur bei echtem Startabbruch, einmal** |
| 0.39.0 | Texturen komprimiert: alle GLB-Farbtexturen + Wegeatlas, Trikot, Haut, Sandstein als KTX2 UASTC (iPad ASTC); See WebGPU-Weg Texturen 310 → 253 MB |
| 0.38.0 | Weniger Grafikspeicher Zittau: Bildatlas-Tiefenpuffer weg, Zielbögen und Asphalt nicht mehr mehrfach, 6 Wahrzeichen 512 px; am See mit iPad-Einstellungen Texturen 366 → 284 MB |

**0.40.0 Gebäude am See, Diagnose-Balken** (Heiko 30.11. 21:12: rechts vom Schotterweg am Nordostufer fehlen Wohnhäuser, Haus am See, HYVA; gelber Balken bei jedem Neuladen)
- Ursache Gebäude: Im alten Kerngebiet (`OB` in `werkzeuge/kacheln.py`, 14.615–14.8175 / 50.7945–50.9665) kommen die Gebäude nur aus der alten Liste `zg2/bld.b64`, Overture wurde dort nicht ergänzt. OSM-Abgleich: rund um den See fehlten 546 von 3.047 Gebäuden; im ganzen Kerngebiet fehlen laut Overture 2026-11-18 ca. 13.600 OSM-Gebäude (+2.400 Microsoft-ML, +2.000 Esri), alt vorhanden ca. 28.000.
- Neu `werkzeuge/osm_gebaeude.py KURZ.json`: trägt fehlende Gebäude in den Gebäudeblock der Kacheln nach (nur innerhalb OB, nur wenn ≤ 30 % Überdeckung mit vorhandenen und Mittelpunkt in keinem), Typ nach OSM-Tags (Halle 5 für industrial/warehouse > 200 m²), Höhe aus height/building:levels; Liste `zg2/osm_gebaeude.json`. Idempotent; **nach jedem neuen Lauf von kacheln.py erneut ausführen**. Eingabe-Kurzformat `[[id,{tags},[ring]],…]` mit Weltkoordinaten; aus Overture: Parquet (`overture_holen.py release/2026-11-18.0/theme=buildings/type=building/ …`) umwandeln, Overpass war am 30.11. überlastet.
- 0.40.0 enthält nur den See-Ausschnitt (50.878–50.904 / 14.76–14.80, OSM direkt, 521 Gebäude, 8 Kacheln). Prüfung `tests/tbldsee.js` (Geometrie je nachgetragenem Gebäude; `EVAL=` für eigene Abfragen). Haus am See, Nachbarhaus (3 Geschosse) und HYVA erzeugen Geometrie. Treppen (23/23) und Stege (4/4) am See waren schon in den Daten.
- Diagnose-Balken: GPU-Verlust beim Verlassen/Neuladen überschrieb den Start-Merker; jetzt `hicoreRide.gpuLost` (`gpuLostMark`), „Menü bereit“ zählt nicht als Abbruch, `pagehide` setzt ok, Balken je Meldung nur einmal (`diagSeen`), 15 s. Anzeige `diagInfo()` im Leistungstest. Alt `OLD_DIAGBAR`. Test `tests/tdiag.js`.
- Leistungstest KTX2: statt „fertig nach“ jetzt „alles vor der Fahrt“ bzw. „während der Fahrt n Bilder x ms“ (`KZ.tl`); Hinweis, wenn der Schalter auf etwas anderem steht als aktiv (`kzPend`). Cloud `tests/tkzlate.js`: alle 62–63 Umwandlungen vor Fahrtbeginn bis auf `zs_anim` (9 ms).
- Heikos Leistungstests 0.39.0 (30.11. 21:19/21:25, beide mit KTX2 an): Ruckler am See vor allem „Objekte“ (Strand-Zellen), CPU 11–13 ms wie am 29.11. nach den Badegästen; Vergleich mit Schalter aus steht aus.
- Ungeprüft: Optik am iPad (Cloud-Bilder nur Himmel/Grün), Ladezeit der 8 Kacheln (+ca. 40 KB).

**0.39.0 Texturen komprimiert (KZ)** (Schritt 2 nach dem Sonneninsel-Versuch, Heiko 30.11. 19:10: gleiches Aussehen, weniger Speicher)
- Werkzeug `quelle/werkzeuge/ktx/ktx_glb.mjs` (`node ktx_glb.mjs 4`, je 1024er-Bild ca. 25 s, Vorhandenes wird übersprungen): Farbbilder aller GLB (`props/`, `rider.glb`, `bframe/frame.glb`) und Dateien (Wegeatlas, Trikots `jer/`, Haut `rtex/base2.jpg`, `sandfoto` gespiegelt wegen flipY) → `quelle/ktx/z/<schlüssel>.ktx2` + `liste.json`. Schlüssel GLB = `g<Bytes>_<FNV-1a>` der eingebetteten JPG-Bytes (gleiche Bilder nur einmal), Dateien `f_<name>`. Ausgenommen: Modelle des Zittau-Objekt-Atlas (`ZA.names`, werden in Leinwand gemalt), Normalen-/Rauheitskarten. Fahrzeuge `px:1`. Neue Modelle/Bilder: Werkzeug erneut laufen lassen, sonst bleibt für sie einfach das JPG.
- Spiel: `build_gpu.py` schreibt `window.KTX_Z`. `KZ`-Block hinter `ktxTex`: GLTFLoader-Erweiterung `kzPlugin` (an `GLTFLoader.prototype.parse` gehängt, gilt für jede Loader-Instanz) erkennt das Bild, lädt die KTX2-Datei statt das JPG zu entpacken, Transcoder `ktxModule()` (jetzt gemeinsam mit dem Versuch, Hauptthread), gleiche Texturobjekte je Schlüssel geteilt. Wahrzeichen-Grenzen: `kzCap` lässt Mip-Stufen weg (nur exakte Halbierungen: Fahrzeuge bleiben 1536 komprimiert = 3 MB statt 1024er-Bild 5,3 MB). Fahrzeuge: kleines 256er-Bild `userData.pxImg` für Lackfarbe/Rücklichter (`texPx`). `KZ_READY` (Wegeatlas, Haut, Sandstein) wird vor dem Weltaufbau abgewartet. Kein Format (z. B. WebGL-Rückfall ohne BPTC) → alles wie bisher.
- Schalter: Einstellungen › Grafik › „Texturen komprimiert“ (`kzSel`, `localStorage['hicoreRide.ktxz']`, gilt nach Neuladen), URL `&ktxz=0|1`, alt `window.OLD_KTXZ`. Leistungstest zeigt `kzInfo()` (Anzahl, MB vorher/nachher, Transcoder-Start, Umwandeln, fertig nach).
- Messung `tests/tktxmem.js` (neu `WGPU=1` = echter WebGPU-Weg mit SwiftShader, kann ASTC; der WebGL-Rückfall in der Cloud hat kein passendes Format; neue Felder `gpuTexMB` = korrigierte Summe, `kz`, `load`, `rk`). See, Mittel, iPad-Kennung, WebGPU: Texturen **309,9 → 252,6 MB**, gesamt 447,7 → ca. 390 MB; 62 Texturen 51 statt 204 MB. Ladezeit Cloud: Modelle fertig 2,5 → 3,7 s, aber Zeit bis Fahrt 16,8 → 16,3 s (Weltaufbau dominiert); Transcoder-Start 0,7–1,2 s, Umwandeln ca. 1 s, parallel zum Laden.
- Kosten: Dateien 60 MB zusätzlich beim allerersten Laden (UASTC ca. 4,5× JPG-Größe, alle Modelle werden beim Start geladen), danach Browser-Speicher. Repo +2× 72 MB.
- Ungeprüft (nur iPad): Optik (Cloud-Bilder nur Himmel/Grün), Ladezeit/Startruck in Bluefy, erstes Laden über WLAN.

**0.38.0 Weniger Grafikspeicher in Zittau** (Schritt 1 nach dem Sonneninsel-Versuch, ohne neue Technik, Heiko/Koordinator 30.11. abends)
- Messung `tests/tktxmem.js` (neu: `IPAD=1` setzt iPad-Kennung, dann gelten wie am iPad Autos/Züge 1024 px; Liste `gruppen` zeigt mehrfach vorhandene Texturen). Olbersdorfer See, Mittel, Cloud. Mit iPad-Einstellungen: three-Texturen **366,5 → 283,8 MB**, gesamt 483 → 401 MB. Ohne iPad-Kennung (Autos 1536 px): 388 → 337 MB vor dem Wahrzeichen-Teil.
- (1) Bildatlas der Bäume (`impAtlas`, 2048x3584) behielt seinen Tiefenpuffer (28 MB), gebraucht nur beim Zeichnen. Jetzt `impRows`: Zeile für Zeile in ein Ziel 2048x256 mit Tiefe, Farbe per `copyTextureToTexture` in den Atlas ohne Tiefe (Pixelzeile 0 = unten unter WebGL, oben unter WebGPU), Mipmaps nach der letzten Zeile. Pixelvergleich alt/neu `tests/timpdepth.js` (auch `WGPU=1`): WebGL je Zeile 10–377 von 2,1 Mio. Bytes verschieden (Randpixel), WebGPU (SwiftShader) 10–626 Bytes, Zeilenlage stimmt; Kiefer und Büsche haben zufällige Blatttexturen (alt/alt genauso verschieden). Alt `OLD_IMPDEPTH`. Gilt auch für Neuaufbau nach Grafik-Neustart.
- (2) Zielbögen der Wertungen: je Ziel eine eigene 2048x256-Textur (11 in Zittau, 29 MB), jetzt je eine für Sprint und Berg (`SEG._archT`), alt `OLD_ARCHTEX`.
- (3) `asphaltTexture(mode)` malte bei jedem Aufruf neu (6 Texturen je 5,3 MB), jetzt eine je Art und Weltaufbau (`ASPH_C`, geleert in `buildWorld`), alt `OLD_ASPHC`.
- (4) Gruft, Kelchsteine, Hochwaldturm, Hochwald-Turm/-Baude, Jonsdorfer Quelle stehen nicht in `LANDMARKS` und hatten deshalb unter „Hoch“ noch 1024 px; jetzt 512 px wie alle Wahrzeichen seit 0.32.2 (`LM_CAP2`, alt `OLD_LMCAP2`, voll weiterhin `LM_HI`).
- Kein Ballast mehr: der „Rest-Hausatlas“ aus der 0.37.0-Messung ist der normale Hausatlas (nur noch nicht gezeichnet), die 1536er-Autotexturen sind im Test nur unbenutzt, weil der Verkehr aus ist (am iPad ohnehin 1024 px). Größte Posten jetzt: Bildbaum-Atlas 37 MB, Zittau-Objekt-Atlas 21 MB, Hausatlas 21 MB, Asphalt 3×5,3, Wegeatlas 12 MB, Figur Lausche 3×5,3 MB, Wertungsschilder 11×0,8 MB.
- Nicht in der Cloud prüfbar: Optik am iPad (Cloud-Bilder zeigen nur Himmel/Grün), Wirkung auf Ladezeit/Startruck (erwartet: leicht besser, weniger Hochladen).

**iPad-Ergebnis Versuch Sonneninsel 0.37.x** (Heiko 30.11. 19:05, Bluefy, Mittel): leistungsneutral (alt und neu je 30 FPS, CPU 7,6 bzw. 7,5 ms, Basis 58/57 FPS, GPU-Gelände 60 vs. altes Netz 59 FPS), Bluefy nimmt ASTC. Kosten neu: Laden ca. 1,3 s länger (Transcoder-Start), Startruck 265 statt 132 ms. Heiko: Optik gleich bis besser, Fahrt gefühlt flüssiger, weniger bis keine Ruckler beim Nachladen. Entscheidung: zuerst Speicher-Ballast ohne neue Technik (0.38.0), dann KTX2 UASTC für Datei-/GLB-Texturen in Zittau; GPU-Gelände vorerst nicht übertragen.

## 6. Nächste Schritte

0000000000000. Heiko 30.11. 21:43: ganze Welt Zittauer Gebirge vollständig nach OSM (jedes Gebäude, Bäume, Sträucher, Hecken, Zäune, Verkehrsschilder, Laternen, Papierkörbe …), erfundene Deko raus, konsequent zu Ende führen, je Schritt Zahlen OSM/Spiel/fehlt. Reihenfolge: 0.41.0 alle fehlenden Gebäude (Overture-OSM, ca. 13.600; Messung Speicher/Ladezeit, bei Risiko Heiko fragen), dann Objektarten, dann Deko entfernen. Nebenbei: Büsche nah als dunkle Kugeln mit abstehenden Blattflächen (nicht neu durch 0.38/0.39, Büsche sind weder GLB noch KTX2).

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
