# Hicore Ride: Übergabe (aktueller Stand)

Stand: 29.11.2026. Online (main): **0.31.0** (bewegte Badegäste: Schwimmer, Umdrehen/Aufsetzen). Davor 0.30.0 (unbekleidete Badegäste), 0.29.1 (Zufahrten zum See). In Arbeit: 0.32.0 Läufer.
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
| **0.31.0** | **Bewegte Badegäste (MakeHuman, ein BatchedMesh): Schwimmer mit Brustzügen und Bugwelle, Liegende drehen sich um / setzen sich auf** |
| 0.30.0 | Unbekleidete Badegäste am Olbersdorfer See (FKK-Strand, teils oben ohne) aus MakeHuman-Daten (CC0), eigener Schalter |
| 0.29.1 | Zufahrten: Wegenden auf der Fahrbahn, Brücken, echte Schleifen (Zum See am Kreisel Pethau) werden ans Straßennetz angebunden; lose Wegenden auf Straßen 725 → 3 |
| 0.29.0 | Blätter-Nahdetail: alle Baumarten (Buche, Eiche, Birke, Ahorn, Linde, Esche, Obstbäume, Büsche, Kiefer, Fichte) mit Higgsfield-Zweigfotos als Blattkarten (1024 px), Detail nimmt über Mipmaps stufenlos ab |

**Kacheln/Rand (0.17.0):** Details (Datenquellen, `rand_auffuellen.py`, `kacheln.py`, `KC`/`kcTick`/`kcReady`, Felsen, Zäune, Wanderer `HIKE`, Tests `tkc`/`thike`) jetzt in `docs/ARCHIV.md`.

**Fahrgefühl auf Wegen (0.17.1):** Details (`WF`, `wayFeelStep`, Pfützen `WET.p`, Matsch, Test `twet`) jetzt in `docs/ARCHIV.md`.

**Echte Bäume aus Luftbild (0.17.2):** Details (Quellen, Kette `werkzeuge/chm_ausschnitt|dop_holen|dop_baeume|dop_einfuegen`, `gnDopW`, `NO_DOPT`, Test `tdop`) jetzt in `docs/ARCHIV.md`. Nächste Ausschnitte: gleiche Kette mit anderer bbox.

**Hotfix 0.17.3:** Details (Nahgras/Acker auf Wegen, `gfCell`, `NO_GFWAY`, Test `tgf`) jetzt in `docs/ARCHIV.md`.

**Treppen 0.18.0, Rennrad nur auf Straßen 0.18.1, echte Bäume/Wald/Äcker 0.19.0:** Details (`stairInit`, `STAIR`, `tstair`, `okS`, `dop_gebiet.py`, `dop_maske.png`, `NO_DOPT`) jetzt in `docs/ARCHIV.md`. Gut erreichbare Treppen: Jonsdorf Auf der Heide 9 Stufen (Weg-ID 41396618), Oybin Kammstraße (1209305178).

**Tschechien (0.19.1), Hotfix Zaun/Arm (0.19.2):** Details (ČÚZK-Orthofoto, `dop_gebiet.py ergaenzen cz`, `tstairfit`, `propOnWay`, `tprobe`, `tcarry`) jetzt in `docs/ARCHIV.md`. Achtung: Weg-ID 41396618 liegt in Jonsdorf, die Oybiner Treppe ist 1209305178.

**Schultern 0.19.3–0.19.8, Gabeln 0.19.5:** Details (`carryGripPar`, `carryBody`, `carryRig`, `taperLeg`, `forkStep`, Tests `tcarry`/`tdismount`/`tbike`, Schalter `OLD_CARRY*`, `OLD_DISMOUNT`, `OLD_GRAVELFORK`, `NO_FORKMOVE`) jetzt in `docs/ARCHIV.md`.

**Leistung 0.20.0–0.21.0** (Details 0.20.0–0.20.2 in `docs/ARCHIV.md`): Kachelwald gebündelt (`GT.w`, `OLD_GTW`), Baumschatten nur nah (`OLD_TREESH`), HUD sparsam (`OLD_HUD`), Leistungstest per Tipp auf FPS-Anzeige (`LTEST`), Messung `tests/tgpuperf.js`. iPad-Lesart: Chrome hängt an Pixeln, Bluefy an den Bäumen.
**Drivo 0.25.1–0.25.5:** Details (Bluefy-optionalServices als Text, Elite-Widerstand `[0x01, g*10+10]` auf 347b0010, Kadenz aus 0015 Byte 3, `bt-test.html`, Schalter `OLD_BTOPT`, `NO_ELITESLOPE`, `OLD_ELICAD`) jetzt in `docs/ARCHIV.md`.

**0.29.1 Zufahrten zum See** (Heiko 29.11. 14:02/14:24, iPad: an der August-Bebel-Straße kein Abzweig nach rechts zum See, egal ob Gravel oder MTB; am Kreisel Pethau fehlt die Zufahrt „Zum See“ zum Captain Hook, Autos drehen dort um)
- Befund: Daten fast vollständig. OSM-Abgleich (Overpass in der Sandbox, Skript lief nur dort): von 1.085 km Straßen der Kartenfläche fehlen in `side2.bin`/`zg_net.json` nur ca. 100 km `service` (55 km driveway, 31 km parking_aisle, 11 km private Zufahrten), echte Straßen < 1 km. Wege (`ways.bin`) am See: 19 von ca. 540 fehlen (meist kurz/privat), Gehwege (`footway=sidewalk`) bewusst weggelassen. Ursache war die Anbindung in `rgBuildWays`:
  1. Endet ein Weg genau auf der Fahrbahn und hat dort zusätzlich einen Wege-Knoten (Einmündung/Kreuzung eines anderen Wegs), entstand ein Stück unter 0,5 m, das in Schritt 7 wegfiel; das Wegende blieb lose (ganze Welt 602 Fälle). Jetzt werden beide Knoten zusammengelegt (`ALI`, `ST.merged`).
  2. Brücken (`fl&8`, v. a. Nebenstraßen über Mandau/Gräben) wurden nie angebunden, jetzt an ihren Enden.
  3. Schleifen (`E.a===E.b`) wurden nie geteilt. „Zum See“ ist im Netz eine 83-m-Schleife am Kreisel Pethau (Hin- und Rückweg getrennt), daran hing die ganze Zufahrt zum Captain Hook. Schleifen ab 40 m werden jetzt wie andere Straßen geteilt; kürzere und Anbindungen am Kreisel gehen auf den nächsten Straßenknoten bis 15 m (`rbNode`), sonst wie bisher nicht.
  4. Lose Wegenden bis 6 m neben der Fahrbahn (z. B. nach weggelassenem Gehweg) werden angebunden (`NREF`, `ST.snap`, 86 Stellen).
- Ergebnis: lose Wegenden auf Straßen 725 → 3, August-Bebel-Straße bietet zwischen Zittau und Olbersdorf 6 Abzweige rechts zum See (Pfad, Feldwege, Fußweg), Kreisel Pethau „Zum See“ links, von dort bis zum Parkplatz am Captain Hook. Alles alt: `window.OLD_ZUF`.
- Bewusst unverändert: Sackgassen ohne Weiterführung werden weiter nicht angeboten (`gOfferable`), Rennrad nur Asphalt (`okS`).
- Test `tests/tzuf.js` (lädt Zittau mit `BK`=mtb, `SP` Startpunkt, führt `EVF`-Dateien aus, keine Bilder). Abfragen: `tests/tzuf_ev/netz.js` (lose Wegenden auf der Fahrbahn zählen, Kreisel Pethau, August-Bebel-Straße), `tests/tzuf_ev/abzweige.js` (angebotene Abzweige entlang `NET.cur` über `gMakePend`, `MAXD`). Beispiel: `SP='{"x":3480,"z":-4610,"n":"T"}' EVF=tzuf_ev/abzweige.js node tzuf.js`. `tturn`/`tjump` 1073/1073 ok, Fehler 0; `terr2` none.
- Offen: Am Kreisel Pethau stehen viele Fußwege und zweimal „Zum See“ (beide Hälften der Schleife) zur Wahl; die Autos drehen dort wegen der Schleife um (Verkehr nicht angefasst).

**0.29.0 Blätter-Nahdetail** (Heiko 27.11. 22:11–22:16: nah fast Blattadern, weiter weg nur Blattform, in 20–50 m nur Grün; Übergänge dürfen nicht springen; Higgsfield-Zweigbilder nutzen)
- Befund: In Higgsfield lagen seit 21./22.11. ungenutzt ein Buchenzweig, ein Kiefernzweig und zwei ganze Bäume (Buche, Fichte, nur als Bild). Genutzt waren nur die Rindenfotos (`texjpg/eiche|birke|buche|kiefer.jpg`). Blattkarten waren bisher gezeichnet (`leafClusterTexture`, 512 px, Deckung ca. 0,2). Higgsfield-3D-Bäume wurden schon in 0.9.8 getestet und verworfen (`?baum3d=1`).
- Weg: kein zusätzliches Nahmodell, sondern bessere Blattkarten. Das Detail nimmt über die Mipmaps stufenlos ab (Blattadern → Blattform → Grün), also gibt es keine neue Stufe, die umspringen kann, und keine zusätzlichen Dreiecke (Bluefy hängt an den Bäumen). Fernkrone und Bild-Bäume (`impAtlas`) werden aus denselben Materialien gerendert und passen dadurch automatisch.
- Daten: `quelle/texjpg/laub_<art>.jpg` + `laub_<art>_a.jpg` (Alpha als Graustufen-JPEG) für buche, kiefer (21.11.), eiche, birke, ahorn, linde, esche, fichte (29.11., 4,5 Credits, Heiko hat zugestimmt; Fichte 1024×512). Zusammen ca. 3,5 MB Ladegröße. Freigestellt in der Higgsfield-Sandbox (weißer Hintergrund → Alpha, Kanten entmischt, Farbe in den Hintergrund ausgebreitet), übertragen als Graustufen-PNG, md5 geprüft.
- Spiel (Block „0.29.0“ vor `leafClusterTexture0`): `leafClusterTexture` mit globalem Zwischenspeicher `LEAF_TC` (vorher je `treeKit`-Aufruf neu erzeugt), `leafPhotoTexture`: Zweig verkleinert und um 45° gedreht in die Karte (Größe je Art `LEAF_SC`, Deckung wie die gezeichnete Karte der Art), Farbe kanalweise an die gezeichnete Karte angeglichen (Faktor 0,55–1,7, `LEAF_PH.log`), dann `coverageMips`. 1024 px ab Mittel, 512 auf Niedrig/Minimal (`leafHiRes`). Kiefer: Zweigfoto statt gezeichneter Laubblätter, 3,5× mehr Karten, kleinerer Kern. Fichtenzweig (`sprBoughM`, `sprPhotoCanvas`) Foto 1024×512. Gezeichnete Karten bleiben als Rückfall (512 px). Alles alt: `window.OLD_LEAFPH`; Fotos nur 512 px: `window.LEAF_LO`.
- Messung (`tatlas.js`, Zittau Start, Mittel): Zeichenaufrufe gleich, CPU render gleich (19,0 vs 19,1 ms), Texturen geschätzt +33 MB mit allen Arten (362 statt 329 MB Schätzung aller Szenentexturen; mit `LEAF_LO` ca. 25 MB weniger). Tests: `tests/tleaf2.js` (Baum einer Art isoliert vor Himmel, `KS`, `DS` Abstände zur Krone, `PRE`), `tests/tleaf.js` (Baum in der Welt, braucht Kacheln, langsam). Bilder vorschau/290_*. `terr2` none.
- Offen: Am iPad prüfen: Übergang nah/fern unsichtbar?, FPS auf Mittel, Ladezeit (+3,5 MB), Speicher (bei Abstürzen/Rucklern `LEAF_LO` als Standard für Mittel). Lärche/Zirbe (Dolomiten) nutzen weiter Kiefer.

**0.30.0 Unbekleidete Badegäste (FKK-Strand, oben ohne)** (Heiko 29.11. 13:55: Higgsfield lehnt ab, Filter nicht umgehen; freie CC0-Modelle, sonst selbst modellieren; 14:24 Entwurf „erstmal so nehmen“)
- Quelle: MakeHuman-Daten (github.com/makehumancommunity/makehuman, `makehuman/data`, CC0): Grundnetz hm08, Makro-Ziele, Skelett, Gewichte. Das Asset-Repo mit Hauttexturen/Haaren ist nicht erreichbar, deshalb Haut, Schambehaarung, Brustwarzen, Lippen, Haare, Brauen, Augen, Bikinihose selbst aus der 3D-Lage gemalt. Nur Erwachsene (Werkzeug lehnt < 18 ab), normale Strandposen.
- Werkzeug `quelle/werkzeuge/mh_basis.py` + `fkk_figuren.py` (`MH=<…>/makehuman/data python3 fkk_figuren.py quelle/props [vorschau]`, pip `fast-simplification`, `xatlas`): Makro-Ziele → Vereinfachung auf ca. 4.400 Dreiecke → Gewichte vom nächsten Originalpunkt → UV per xatlas (Kopf mit 2,6-facher Fläche) → Bemalen (erst exakte Pixel, dann 1,2 px Rand nur in leere Pixel, sonst Farbflecken aus Nachbarfeldern) → Pose (eigene Gelenkwinkel, lineares Skinning) → GLB. Eingebaute Vorschau (Software-Renderer).
- 11 Modelle `zs_fkk_{frau,mann}_{liegt,sitzt,steht}`, `zs_fkk_frau_bauch`, `zs_fkk_paar` (2 Materialien), `zs_oben_{liegt,bauch,sitzt}`; 6 Körper (Frau 29/56, Mann 33/58, oben ohne 34/48). Texturnamen `za:fkk_w`, `za:fkk_m`, `za:fkk_o` (je zwei Körper nebeneinander in 512²).
- Spiel: `ZO_FKK`, Schalter Einstellungen → Welten → `zgFkk` (Standard an, `ZO.fkkOn`, `NO_FKK` schaltet ab), Modelle nur bei an geladen. `zaGeo`: Texturen mit Namen `za:…` teilen ein Atlasfeld (3 Felder statt 11, Atlas hat 16). `zoBeach`: FKK-Fläche (OSM „FKK“ bei 2647/−4243) nur unbekleidet (liegend, Bauch, sitzend, Paar, stehend, im Wasser stehend), normaler Strand: 35 % der liegenden Frauen oben ohne. Fehlen die Modelle noch, bekleidete als Ersatz und Neubau nach dem Laden.
- Datenquellen im Menü und `docs/DATENQUELLEN.md`. Higgsfield: nichts verbraucht. Bilder vorschau/300_*. Atlas danach fast voll (15 von 16 Feldern am Nordstrand belegt): weitere texturierte Seemodelle fallen auf Einzelmeshes zurück (`ZA.bad`), dann Feldgröße oder zweiten Atlas erwägen. Nicht geprüft: FPS am iPad, Wirkung aus der Nähe auf dem iPad.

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

000000. 0.30.0 am iPad: FKK-Strand (gegenüber Captain Hook) und Nordstrand ansehen, Figuren glaubwürdig? Schweben/versinken? FPS auf Mittel am See. Mögliche Verbesserungen: Handtücher unter Liegenden, mehr Posen/Körper, Gesichter feiner (Kopf hat schon doppelte Texturfläche).
00000. 0.29.1 am iPad: August-Bebel-Straße Richtung Olbersdorf mit MTB/Gravel rechts zum See abbiegen, Kreisel Pethau „Zum See“ bis Captain Hook; fehlen noch Abzweige? Danach evtl. Parkplatzgassen/Zufahrten am See aus OSM ergänzen (fehlen bewusst).
0000. 0.29.0 am iPad: nah an Bäume heranfahren (Blattadern sichtbar?), wegfahren (Übergang zu Bildbäumen ab ca. 60 m unsichtbar?), FPS auf Mittel.
000. 0.28.0 am iPad: FPS/CPU-Anzeige auf Mittel am See und in Jonsdorf mit 0.27.0-Werten vergleichen (vorher 8,8–10 ms am See), Strand/Camping/Schilder/Ampeln unverändert? Danach Blätter-Nahdetail.
00. Zittau 0.27.0: Heikos iPad-Urteil (FPS am See auf Mittel, Strand/Camping/Parkplätze, fehlt etwas?). Danach nächster Schritt laut Gedächtnis: Texturatlas, dann Blätter-Nahdetail. Weitere Originaltreue Zittau: Baumarten/Sträucher, Zäune aus OSM (barrier=fence), Spielgeräte genauer.
0. Dolomiten: Heikos iPad-Urteil zu 0.26.1 abwarten (FPS auf Mittel mit neuem Bach und 9000 Fahrlinienpunkten, Kehren rund genug, noch Gelände auf der Straße an Nebenstraßen?, Bach-Optik, Pedal in Kurven; Zittau: Olbersdorfer See). Dann Texturatlas-Version (Tiere, Kleinobjekte, Fassaden, mit Messung) und Blatt-/Baumbilder aus Higgsfield prüfen. Aus 0.26.0 weiter offen: FPS mit Tieren, Tiere zu klein/groß, Flucht, Glocken-Lautstärke). Offene Tier-Ideen: Kühe mit Glocken auch in Zittau, Kleinobjekte (Heuharfen, Wegweiser Wanderwege, Bänke an Aussichtspunkten), Alpendohlen. Danach 0.25.6–0.25.8-Punkte (FPS auf Mittel, Himmel, Gras, Wald nahe der Straße echt oder Kegel?). Dann weiter Nahdetail nach Entfernung (Blätter/Rinde/Gras/Fassaden: nah Struktur, ab 20–30 m schlicht, weiche Übergänge), Licht/Atmosphäre, Wolken weniger gemalt, Wasser aus der Nähe prüfen; für alle Welten Texturen/Bewuchs gegen freie Alternativen prüfen (vorher/nachher messen). Kapellen; Lärche/Zirbe/Latschen, Alpenblumen; Bäche Boite/Cordevole/Codalonga türkis mit Rauschen; Gipfelnamen.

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
