# Hicore Ride: Übergabe (aktueller Stand)

Stand: 01.12.2026. Online (main): **0.45.0** (Ampeln nach OSM, die wirklich schalten; kein Gegenverkehr auf Einbahnstraßen). Davor 0.44.0 (Häuser nach echten Quellen), 0.43.0 (Bäume/Hecken/Zäune nach OSM).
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
node tamp.js; node tow.js                                  # Ampeln (Anlagen, Halten, Stau, Querverkehr, Kosten) und Einbahn (0.45.0)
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
| **0.45.0** | **Ampeln: 20 Anlagen aus OSM (71 Signalpunkte) mit Haltelinien und Signalen rechts/oben/links, abgestimmte Phasen; Fahrer, Bots, Autos halten bei Rot, Stau, Querverkehr; Einbahn: kein Gegenverkehr, zweispurig beide Spuren, kein Wenden gegen Einbahn** |
| 0.44.0 | Häuser nach Quellen: Trauf-/Firsthöhe und Dachform aus LoD2 Sachsen (40.279 Gebäude), Typ aus Denkmalliste/Wikidata (4.766, davon 3.429 Umgebindehäuser einzeln), Baujahr aus Zensus-2022-Gitter, Tschechien aus RÚIAN (11.576); Pult-/Walm-/Zeltdächer; Gründerzeit-Fassade |
| 0.43.0 | Bäume/Hecken/Gebüsch/Obstwiesen/Zäune mit OSM abgeglichen und ergänzt, 1,4 km Leitplanken, Luftbild-Bäume Oststreifen (136.000 Bäume, 21.000 Sträucher), erfundene Deko Zittau raus (Zufallszäune/-hecken, Steigungsschilder, Jagdszene), Stützmauern nicht mehr doppelt** |

**0.45.0 Ampeln und Einbahnstraßen** (Heiko 01.12. 09:01–09:03: auf dem Ring kamen Autos entgegen; Ampelanlagen an großen Kreuzungen links/rechts/oben, jede Straße an einer Ampelkreuzung mit Signal, alle Ampeln sollen funktionieren, Autos und Fahrer halten bei Rot)
- **Einbahn-Ursache:** `TRAFFIC.spawn` erzeugte Gegenverkehr (kind<0.5) ohne Blick auf `E.ow`. Strecke und Routing waren schon richtig (Runde/Gegenrunde nutzen keine Einbahn falsch herum, `tests/tow.js`). Jetzt (Alt `window.OLD_OWCARS`): `TRAFFIC.owAt(d)`/`owFree(a,b)` über `gEdgeAt`; Gegenverkehr nur, wenn zwischen Fahrer und Auto keine Einbahn liegt, sonst vorausfahrendes Auto; Gegenverkehr auf einer Einbahnkante wird entfernt (nach Abbiegen/remap); zweispurige Einbahn (`E.lanes>=2`): 45 % der Autos links (`c.lane`, `bLat`), Linksfahrer bremsen nicht hinter dem Fahrer; kein Parken auf Einbahn. Wenden auf Einbahn verweigert (Hinweis), nach dem Wenden biegt `gOwFix` vor der ersten falsch befahrenen Einbahn ab (Alt `OLD_OWTURN`); `gTurn`-Automatik folgt nur erlaubten Kanten. Einbahn-Erkennung selbst unverändert (nur Zittau-Kern, `ZGOW`, 135 Kanten).
- **Ampel-Daten:** alle OSM-Knoten `highway=traffic_signals` und `crossing=traffic_signals` im Gebiet (Overpass über die Higgsfield-Sandbox, 01.12.2026, ohne Fußwege/Zufahrten/Bahn): 71 Punkte als `ZG_AMP` im Code (x, z, S=Kreuzungssignal/F=Fußgänger). Vorher 30 Punkte nur Kreuzungssignale (`ZG_SIG`, bleibt für `OLD_AMP`).
- **Anlagen (`ampBuild`):** Punkte bis 32 m Abstand = eine Anlage. Mit Kreuzungssignal: alle Netzknoten (≥ 3 Arme) bis 30 m gehören dazu, jede Zufahrt, auf der man zum Knoten fahren darf, bekommt Haltelinie (vor einem dort gemappten Signal/Überweg, sonst halbe Querstraßenbreite + 2,5 m), Signal rechts, Ausleger über der Mitte der eigenen Spuren, links zusätzlich bei Einbahn-Hauptzufahrt (Ring). Nur Fußgängersignale: je Fahrtrichtung Haltelinie 4 m davor, rechts, auf Hauptstraßen (B/S, mehrspurig) Ausleger, Einbahn-Hauptstraße links. Ergebnis 20 Anlagen (13 Kreuzungen, 7 Fußgängerampeln), 47 Haltelinien, 327 Lampen. Ottokarplatz: Zirkusallee (Ring, links/rechts/oben), Südstraße und Reitbahnstraße (rechts/oben). Nicht gebaut, weil die Straße im Spielnetz fehlt: Friedensstraße/Brückenstraße (5118,−4383), Bahnhofstraße (4650,−5946).
- **Phasen:** Zufahrten nach Richtung zu Achsen (gegenüber/parallel bis 40°, wichtigste Straße zuerst, höchstens 3). Hauptachse 24 s grün (B-Straße) bzw. 20 s, weitere 14 s, je 3 s gelb, 2 s alles rot (davon 1 s rot-gelb). Fußgängerampel: 28 s grün, 17 s rot. Uhr `Date.now()` (alle Mitfahrer gleich), Versatz je Anlage. `ampStK(I,ax,t)`.
- **Wirkung:** Haltelinien je Strecke (`ampRoute`, je `pts` einmal, Raster 60 m; `f` in Streckenrichtung, `b` Gegenrichtung), `ampNext(d,dir,max)`, `ampMustStop(n,v,o)` (Gelb: halten, wenn mit 3,2 m/s² möglich, sonst durchfahren; Rot: nur durchfahren, wenn selbst 6 m/s² nicht reichen; Entscheidung je Ampel gemerkt). Fahrer `ampRider` (vor `ZSB.hold` im Physik-Schritt): weich bremsen bis 1,2 m vor die Linie bzw. hinter wartende Autos, Hinweis „Rot – warten“; Einstellung „An roten Ampeln halten (Zittau)“ (`ampHalt`, Standard an). Bots ebenso. Autos (Alt `OLD_AMPCAR`) halten mit der Front 1,3 m vor der Linie, überholen vor Rot nicht; Abstand zum Vordermann neu mit ca. 2,5 m Standlücke statt 12 m (Alt `OLD_CARGAP`); der Fahrer schert an wartenden Autos nicht mehr links aus.
- **Querverkehr** (`TRAFFIC.xStep`, Alt `NO_XTR`): bis 230 m vor einer Ampelkreuzung alle 2,5–6 s ein Auto auf einer Zufahrt einer anderen Achse, 170 m vor der Kreuzung, fährt geradeaus (an Einmündungen abbiegend) bis 150 m danach; hält bei Rot, staut sich, nie in den Fahrer; endet der Weg auf der Fahrerstrecke, fährt es als normales Streckenauto weiter (`xHand`). Höchstens 3, eigene Liste `xact`, Ton wie die anderen.
- **Darstellung:** Masten+Ausleger, Gehäuse+Blenden, Haltelinien je ein zusammengeführtes Netz, Lampen ein `InstancedMesh` mit Farbe je Lampe (`ampTick` ändert nur bei Phasenwechsel). 4 Zeichenaufrufe statt 14 (alte Ampeln je Material). Lageplan zum Prüfen: `AMP_DBG=1` + `tests/tampplan.js` (Draufsichten auf der Vorschau-Seite).
- **Gemessen** (`tests/tamp.js`, Cloud): Aufbau 25 ms einmalig, Haltelinien einer Strecke 4,5 ms je Streckenwechsel, Lampen umschalten 18 µs, `ampNext` 0,4 µs, Querverkehr 2,5 µs je Bild. Test: 0 von 60 Gegenverkehr-Autos auf dem Ring, Spuren 30/30, Wenden auf dem Ring verweigert, Fahrer steht 1,2 m vor der Linie, zwei Autos 1,4 m vor der Linie und 2,5 m dahinter, fahren bei Grün an; 3 Querautos stauen sich bei Rot, keins fährt bei Rot über die Linie. `terr2` ohne Fehler.
- **Ungeprüft:** Optik am iPad (Cloud-Bilder nur Himmel/Wiese), FPS in Zittau Mitte (zusätzliche Kosten oben sehr klein, Querverkehr = bis 3 Autos mehr). Fußgängerampeln schalten fest im Takt (in echt oft Anforderung per Knopf). Keine Fußgänger, keine Abbiegepfeile/Linksabbieger-Phasen, Straßenmarkierung des Rings unverändert.

**0.44.0 Häuser wie am echten Ort** (Heiko 30.11. 21:58/22:00: Zittau Altbau/Gründerzeit, keine Umgebinde in Zittau; Haustypen nach Quellen statt Zufall)
- Werkzeug `werkzeuge/haus_quellen.py ROHDATEN` (Rohdaten `zg2/haus_quellen.tar.xz` entpacken; `ZAEHLEN=1` nur Statistik; idempotent; **nach kacheln.py/osm_gebaeude.py erneut ausführen**). Schreibt in den Gebäudeblock der Kacheln: `k` Bit 0–3 Klasse, 4–8 Haustyp (`HCODE`), 9–11 Dach (1 flach, 2 Sattel, 3 Walm, 4 Krüppelwalm→Walm, 5 Pult, 6 Zelt, 7 Misch), 12–14 Baujahrklasse; bei Dach>0 ist `h` gepackt (Bit 0–9 Firsthöhe dm, 10–15 Traufhöhe 0,5 m). Holen der Rohdaten (Sandbox): `werkzeuge/haus_quellen_sandbox/LIESMICH.md`.
- Quellen (alle offen, kommerziell erlaubt, im Spiel unter Datenquellen und in `docs/DATENQUELLEN.md`): LoD2 Sachsen (GeoSN, dl-de/by-2-0, 102 CityGML-Kacheln, 61.341 Gebäudeteile), Zensus 2022 100-m-Gitter Baujahr + Gebäudetyp (dl-de/by-2-0), Kulturdenkmale über Wikidata (CC0; Sachsen 5.258 Objekte, 4.376 liegen in einem Spiel-Grundriss), RÚIAN Tschechien (ČÚZK, CC BY 4.0; Geschosse, Nutzung, Baujahr, Holzbauweise; 32 Gemeinden, 36.389 Objekte).
- Regeln: Denkmal-Art entscheidet (Umgebindehaus, Mietshaus → Gründerzeit/Altbau, Villa, Fachwerk, Faktorenhaus, Scheune, Gasthof). Sonst Höhe (LoD2/RÚIAN-Geschosse) + Baujahr (Denkmal, RÚIAN, sonst Ziehung aus der Zensus-Verteilung der 100-m-Zelle): ab ca. 3 Geschossen Gründerzeit (vor 1919) bzw. Wohnblock/Platte, darunter vor 1919 „altes Haus“, 1919–48 Siedlung, 1949–78 EW58, 1979–90 EW65, ab 1991 Neubau. Umgebinde ohne Denkmaleintrag nur noch geschätzt (20 % der alten, gestreckten Dorfhäuser; tschechische Holzhäuser vor 1919 immer). Häuser ganz ohne Quelle (Polen, Teile der Microsoft-/Esri-Gebäude, ca. 10.000) laufen über den alten Zufall, aber mit 80 % weniger Umgebinde.
- Ergebnis: Garage 17.529, altes Haus 13.915, ohne Typ 10.056, Siedlung 5.781, Schuppen 5.156, Neubau 3.978, Umgebinde 3.924, Wohnblock 3.096, Gründerzeit 2.760, EW65 1.958, EW58 1.642, Halle 893, Scheune 489, Fachwerk 180, Platte 164, Villa 153. Kernstadt Zittau: 1 Umgebinde (Denkmal).
- Spiel: `bldDecode` entpackt, `htFromCode` wählt den Haustyp, Höhe über tiefstem Geländepunkt (`E=gmin+Traufe`, First → Dachneigung), Dachform aus LoD2 (neu: Pultdach), Fernsicht mit Traufhöhe/Flachdach. Atlaszelle 16 (Altbau-Obergeschosse) als Gründerzeit mit Lisenen, Gesims, Faschen, Verdachungen (alt `OLD_GZFAS`). Alles alt: `window.OLD_HTSRC`.
- Gemessen (`tests/tbldcost.js`, 1,2 km): Zittau Mitte Geometrie 51,9 → 46,4 MB, Bau 558 → 590 ms; See 21,1 → 17,8 MB, 262 → 220 ms; Jonsdorf 10,8 → 9,4 MB, 157 → 135 ms; `terr2` ohne Fehler. Mehr Flachdächer = weniger Ecken. Draufsichten der Haustypen auf der Vorschau-Seite.
- Was die Quellen nicht hergeben: Fassadenfarbe, Fenster, Balkone, Dachfarbe (bleiben geschätzt; in OSM fast nie eingetragen); Mansarddächer stehen in LoD2 Zittau praktisch nie (meist „Mischform“, dann Satteldach); Baujahr ohne Denkmal/RÚIAN ist je Haus nur aus der Zellverteilung gezogen. Polen (BDOT10k hätte Geschosse) nicht eingebaut.
- Ungeprüft: Optik und FPS am iPad (Cloud-Bilder nur Himmel/Grün).

**0.43.0 Bäume und Zäune wie in echt, erfundene Deko raus** (Heiko 30.11. 21:43/21:45: jeder Baum, Strauch, Zaun; erfundene Deko weg; Luftbilder nutzen)
- Abgleich mit OSM (Overture 2026-11-18, `werkzeuge/baeume_abgleich.py land.parquet infra.parquet landuse.parquet`, `ZAEHLEN=1` nur zählen, idempotent, Zahlen in `zg2/baum_abgleich.json`). Vorher im Spiel / in OSM: Einzelbäume 2.528/2.624, Baumreihen 37,4/39,3 km, Hecken 63,0/64,7 km, Gebüsch 314/396 ha, Obstwiesen 21,8/26,2 ha, Zäune 121,4/121,5 km, Mauern und Stützmauern vollständig, Leitplanken 0/1,4 km, Stadtmauer 0/0,15 km. Ergänzt: 96 Bäume, 127 Baumreihen-Bäume, 557 Heckenstücke, 14.888 Sträucher, 922 Obstbäume, 1,4 km Leitplanken (neuer Zauntyp 4 in `gtFenceGen`, darf näher an die Fahrbahn), Stadtmauer als Mauer. Danach alles ≥ 97 %.
- Oststreifen x 6.000–10.600 (Zittau-Ost, Hrádek, Porajów, Sieniawka, Turów) lag außerhalb der Luftbild-Erkennung von 0.19.0 (dort nur OSM-Bäume, Wald aus WorldCover). Neu erkannt in der Higgsfield-Sandbox (`REG=6000,-14000,12000,8000 python3 dop_gebiet.py chm|alle|ergaenzen 800 cz,pl|packen`, Meta-CHM direkt von S3): 136.000 Bäume, 21.000 Sträucher, eingetragen mit `werkzeuge/dop_ost.py zg2/dop_ost.bin` (OSM-Bäume haben Vorrang). Luftbild-Maske `zg2/dop_maske.png` jetzt 2.200 × 2.200 (x −10.000…12.000), Wald/Acker dort also auch aus dem Luftbild.
- Erfundene Deko in Zittau entfernt (Alt `window.OLD_ZGDEKO`): Zufalls-Weidezäune, Jägerzäune und Hecken an der Strecke (`buildFencesHedges`), Steigungsschilder vor Anstiegen, Jagdszene (Jeep + Jäger am Waldrand). Stützmauern waren seit 0.42.0 doppelt (Kacheln + ZO), ZO-Teil weg (Alt `OLD_ZOSTM`).
- Bewusst geblieben: Polizeikontrolle (Spielfunktion), Weidetiere/Hoftiere, Leitpfosten alle 50 m außerorts auf der Strecke (in echt Pflicht, nicht in OSM), Gras/Blumen am Wegrand, Waldfüllung innerhalb echter Waldflächen (Stellen und Arten im Wald sind nicht einzeln erfasst), Nachbauten nach Heikos Wunsch (Quelle, Parkbucht, Gruft …). Gelbe Pfeilwegweiser (Standort erfunden) nach Heikos Wahl nur noch an Kreuzungen mit Bundes-/Staatsstraße (Kante c ≤ 1): 71 → 64 (die meisten standen schon dort), Alt `window.OLD_JWALL`.
- Gemessen (`tests/tforcost.js`, Kachelwald 1,2 km): Zittau-Mitte 6.816 → 6.838 Pflanzen, Bau 377 → 386 ms; Olbersdorf 15.883 → 17.888, 267 → 314 ms; Hrádek 7.093 → 5.767 (weniger Zufallswald, dafür echte Einzelbäume), 145 → 278 ms; Zittau-Ost 14.299 → 13.410, 340 → 401 ms (größte Zelle 66 ms, läuft in Zeitscheiben). `terr2` ohne Fehler. Ungeprüft: Optik und FPS am iPad (Cloud-Bilder nur Himmel/Grün).

**iPad-Ergebnis Versuch Sonneninsel 0.37.x** (Heiko 30.11. 19:05, Bluefy, Mittel): leistungsneutral (alt und neu je 30 FPS, CPU 7,6 bzw. 7,5 ms, Basis 58/57 FPS, GPU-Gelände 60 vs. altes Netz 59 FPS), Bluefy nimmt ASTC. Kosten neu: Laden ca. 1,3 s länger (Transcoder-Start), Startruck 265 statt 132 ms. Heiko: Optik gleich bis besser, Fahrt gefühlt flüssiger, weniger bis keine Ruckler beim Nachladen. Entscheidung: zuerst Speicher-Ballast ohne neue Technik (0.38.0), dann KTX2 UASTC für Datei-/GLB-Texturen in Zittau; GPU-Gelände vorerst nicht übertragen.

## 6. Nächste Schritte

00000000000000. 0.45.0 am iPad (Zittau, Mittel, Bluefy): Ring fahren (kein Gegenverkehr, Autos auch links), Ottokarplatz und andere Ampelkreuzungen ansehen (Masten rechts/links/Ausleger, Lampen hell genug?, Haltelinien), bei Rot halten und bei Grün anfahren, Querverkehr glaubwürdig?, FPS/CPU in Zittau Mitte mit vorher (9–13 ms) vergleichen. Heiko fragen, welche Ampelkreuzungen er kennt, die fehlen (OSM hat 20 Anlagen im Spielnetz). Mögliche Folgen: fehlende Straßen ins Netz (Friedensstraße/Brückenstraße, Bahnhofstraße), Fußgänger an Überwegen, Linksabbieger/Pfeile, Ring-Markierung als Einbahn (Leitlinie statt Mittellinie).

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
