# Hicore Ride: Übergabe (aktueller Stand)

Stand: 07.12.2026. Online (main): **0.80.0** (Zittau Bahnhofsviertel: Bahnhof, Schmalspurbahnhof, Wasserturm, Terrasse, Eckhaus Bahnhofstraße 28, Villa Nr. 21, Robur-Werk), 0.79.0 (Mittelherwigsdorf: Gaststätte „Zum Gütchen“ und Dorfkirche mit Kirchhofmauer), 0.78.0 (Zittau: Wegweiser als gelbe Tafeln mit echten Zielen und km, Verkehrszeichen aus OSM an der richtigen Seite, Ortstafeln zweiseitig), 0.77.0 (Straßenbrücken: B96 über die Hauptstraße in Mittelherwigsdorf, B178 über die Straße darunter; Fahrer fährt unten durch), 0.76.0 (Zittau: Innenstadt befestigt statt grün, Mandau-Ufer mit Mauer, Geländer und Pflaster), 0.75.1 (Straße „Zum Feierabendheim“ Richtung Hörnitz durchgängig, geprüfte Asphalt-Zufahrten außerorts fürs Rennrad frei), 0.75.0 (Rennrad biegt in alles Asphaltierte ab, Traktor-Räder drehen sich), 0.74.1 (echte Motoraufnahmen für Sportwagen, V8-Coupé, Rennmaschine und Chopper), 0.74.0 (Zittau: Eisenbahnstraße mit bewachsener Böschung und Bruchsteinmauer, Bergstraße mit Häusern Nr. 1, 1a, 18/20, Zäunen, Gehwegen, Radstreifen, Spiegel), 0.73.0 (Zittau: Bahnunterführungen, Straße taucht unter der Bahn durch, Stützwände, Rahmenbrücken, Bruchstein-Viadukte), 0.72.0 (12 weitere Autotypen, selten Sportwagen, V8-Coupé und zwei Motorräder mit eigenem Motorklang), 0.71.0 (Zittau: Flüsse, Bäche, Gräben und Teiche aus OSM), 0.69.1 (Rad-Details: Sattel, Hebel, Kette), 0.69.0 (Einordnen auf mehrspurigen Einbahnstraßen, Kopf beim Wenden weniger weit), 0.68.0 (Zittau: Verkehr realistischer, Vorfahrt achten, Wenden mit Schulterblick, Menü ohne Halt, Sicherheitsabfragen), 0.67.1 (Dolomiten: Rücken nordöstlich von Cortina wie die Gipfel dahinter), 0.67.0 (Dolomiten: Fernberge schroffer), 0.66.1 (Version + Zustand der Geländehülle im Ladeprotokoll), 0.66.0 (Weltaufbau Dolomiten kürzer), 0.65.1 (Startvorlauf), 0.65.0 (Schatten günstiger bis Mittel), 0.64.1 (Zeichenfehler-Protokoll), 0.64.0 (neue Technik in allen Welten: komprimierte Fotos, feiner Boden), 0.63.5 (Dächer flackern auf Hoch/Ultra nicht mehr), 0.63.4 (Mitglieder-Standard Bloom aus), 0.63.3 (leere Welt auf Mac behoben), 0.63.0 (Gruppenfahrt synchron). Davor 0.62.0 (nur gewählte Welt laden), 0.61.2 (Mitglieder-Standard wie Heikos iPad-Werte, FPS nur Admin, Ladeprotokoll), 0.61.1 (Konto lädt beim Anmelden automatisch), 0.61.0 (Menü kompakter), 0.60.3 (Konten strikt getrennt), 0.60.2 (Strava-Plätze sauber freigeben), 0.60.1 (Menü umsortiert, Browser-Hinweis je Gerät), 0.60.0 (Fahren nur mit freigegebenem Konto), 0.59.0 (einfachere Einstellungen, Prüfschalter nur für Admin), 0.58.0 (Welten nur für Admin), 0.57.0 (Fahrten automatisch zu Strava), 0.56.0 (Einbahnstraßen aus OSM, Netzverkehr), 0.55.0 (Straßenbild normaler Häuser Dresdner/Äußere Weberstraße), 0.54.0 (Kreuzungen als Asphaltfläche), 0.53.0 (Amtsgericht Lessingstraße 1), 0.52.0 (Dresdner/Äußere Weberstraße: zwei Eckvillen, Eckhaus Ä. W. 70, gelbe Klinkerfabrik), 0.51.0 (Theodor-Körner-Allee), 0.50.1 (Treppe Polizeirevier endet vor der Straße), 0.50.0 (Ottokarplatz). Davor 0.49.0 (Stadtbad, Eckbau Milchstraße), 0.48.0 (Weberkirche, Sankt Jakob, Villen Dr.-Brinitzer-Straße, Fußgängerampel entschärft).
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
- Nie automatisch nachkaufen. Higgsfield (seit 27.11. Ultra, 3.000 Credits/Monat): bis 100 Credits je Aufgabe ohne Rückfrage, danach immer Verbrauch und Restguthaben nennen; darüber erst Kosten nennen und fragen. Stand 05.12. abends: 2.030 Credits (0.72.0 hat 168 verbraucht, von Heiko vorab freigegeben).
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
W=dolo D=300 IPAD=1 GFX=0.7 SHOT=bild.png node tschatten.js   # was zeichnet der Schattendurchlauf (Objekte/Dreiecke je Art) gegen das Hauptbild; PRE='window.OLD_SHFILT=1' = alter Filter (0.65.0)
W=dolo IPAD=1 GFX=0.7 QS='&ktx=uastc&gter=2' node tbauprof.js; node tbauzeit.js; node tgnnear.js; node thuelle.js   # Weltaufbau: CPU-Profil je Funktion, Zeit „Welt bauen“, gnNear neu gegen alt, gemerkte Geländehülle bitgleich
W=dolo IPAD=1 GFX=0.7 node tvorlauf.js   # was kommt in den ersten 40 Bildern der Fahrt neu dazu (Kacheln, Objekte, Geometrien); PRE='window.OLD_PREROLL=1' = ohne Vorlauf (0.65.1)
W=dolo STACK=200 IPAD=1 GFX=0.7 QS='&ktx=uastc&gter=2' node tstack.js; node tgfxerr.js   # Stapeltiefe beim Zeichnen mit kleinem JS-Stapel (W0=insel: vorher andere Welt) / Zeichenfehler-Notiz (0.64.1)
W=insel node tlade.js        # Ladeprotokoll: Dateien/MB je Phase (Menü/Start/Fahrt), PRE='window.SHOW_ADMIN=1' zeigt den LDP-Kasten (0.61.2/0.62.0)
node tvorfahrt.js; node tfahrt68.js; node tschild.js; node teier.js; OUT=… node tautos.js   # 0.68.0: Vorfahrt achten (PRE='window.OLD_YIELD=1' = alt), Menü/Abfragen/Wenden/Testfahrt mit echter Bildschleife, Schilder auf Fahrbahn/Kreuzung (ganze Karte), Eiern nach dem Überholen, Bild aller Autotypen und Farben
W=zittau OUT=bild.jpg OCC=1 node tcld.js; W=insel WXS='[["mittag","sonne"],["nachm","regen"]]' node tcld.js   # 0.70.0 Wolken: Statistik Sonne verdeckt (2 h Zeitraffer ohne Zeichnen), Wetterarten, Bilder; PRE='window.OLD_CLDMOVE=1' = alt
OUT=ordner AT='[1629,-7474]' VIEWS=fluss,bruecke,bach,oben,teich node tfluss.js   # 0.71.0 Flüsse/Bäche/Teiche: Zahlen, Wege über Fluss ohne Brücke, Bauzeit je Zelle, Bilder; PRE='window.OLD_ZGFLUSS=1' = ohne
PRE='window.RARE_T0=5;window.RARE_DT=25' SIM=300 node tnv.js; node tfz72ton.js; N=3 node tfz72mem.js; PRE='window.__NAH=1;window.__SP=3.6;window.__FZ=7' N=4 TYPES=veh_sport,veh_v8,veh_mrenn,veh_mchop OUT=ordner node tfz72.js   # 0.72.0 Fahrzeuge: Netzverkehr mit seltenen Fahrzeugen im Zeitraffer (Zeile n72: gesehen, Höchsttempo, Schräglage), Motorklang-Weg, Vorrat (Bauzeit, Dreiecke, Texturen; PRE='window.OLD_CARS72=1' = alt), Nahbilder je Typ
node tunter.js; ALL=1 OUT=ordner node tunter.js; VIEWS='[["name",x,y,z,tx,ty,tz]]' OUT=ordner node tunter.js   # 0.73.0 Bahnunterführungen: Zahlen, lichte Höhe, Steigung, Knoten, Viadukte; ALL=1 = Draufsicht jeder Rahmenbrücke; PRE='window.OLD_UF=1' = ohne
node tschild78.js; OUT=liste.json node tschild78.js   # 0.78.0 Schilder nach OSM: Zahlen (Tafeln, Zeichen, Ortstafeln; auf Fahrbahn/Kreuzungsfläche, falsch herum), OUT = alle Tafeln mit Zielen; alt PRE='window.OLD_SCH78=1'. Daten neu holen: werkzeuge/osm_schilder.py (in der Higgsfield-Sandbox, Overpass + OSM-API)
node tsbr.js; OUT=ordner AT='[1440,-7366]' VIEWS='[["name",x,y,z,tx,ty,tz]]' node tsbr.js   # 0.77.0 Straßenbrücken (SBR): lichte Höhe, Steigung, Knoten, Talboden, Pfeiler, Nebenstraßen ohne Stufe, Bilder; alt PRE='window.OLD_SBR=1'
OUT=ordner AT='[3914,-5509]' VIEWS='[["name",x,y,z,tx,ty,tz]]' node tgruen.js; OUT=ordner AT='[-4195,-4955]' UFER=4 node tgruen.js   # 0.76.0 Innenstadt-Grün/Mandau-Ufer: Zahlen (befestigt in der Altstadt, Bäume im Straßenraum, Ufermauer-km, Geländer auf Fahrbahn), Bilder; PRE='window.OLD_ZGPAVE=1' = alt
node tzufok.js   # 0.75.1 geprüfte Asphalt-Zufahrten außerorts (ZUF_OK): Fahrt „Zum Feierabendheim“ → Hörnitzer Straße ohne Wende; PRE entfällt, alt = window.OLD_ZUFOK
node tasph.js   # 0.75.0 Rennrad auf Asphalt: Hinweise alt/neu, neu angebotene km je Art, in jede neu angebotene Kante abbiegen (wie twjun)
node tbs.js; PRE='window.OLD_BSTR=1' node tbs.js; AT='[4222,-5884]' node sitzung.js   # 0.74.0 Bergstraße/Eisenbahnstraße: Zahlen, nichts auf der Fahrbahn; sitzung.js = Spiel offen halten, JS-Schnipsel aus /tmp/sess/in/*.js (spart die Ladezeit je Versuch)
node teinord.js; ON=1 node teinord.js; CARS=1 node teinord.js; OUT=bild.jpg node teinordbild.js   # 0.69.0 Einordnen: Spurverlauf des Fahrers vor 10 Ring-Kreuzungen (ohne/mit Verkehr), aus welcher Spur Netzautos abbiegen, Bild; PRE='window.OLD_EINORD=1' = alt
node tamp.js; node tow.js; node tblitz.js; node tfix452.js                                  # Ampeln (Anlagen, Halten, Stau, Querverkehr, Kosten) und Einbahn (0.45.0)
python3 ../werkzeuge/ringbau_bild.py weber bild.png 255 8 55   # Prüfbild Ring-Gebäude ohne GPU (RB_GEO; Namen: park ring6 turn theater hs polizei gym bhf weber jakob tb24 db4 villen … guetchen mhkirche bhfz bhfbus ssb wturm hbeh bhf28 bhf21 robur)
AT='[4640,-5960]' node sitzung.js; cp tbhf_snip.js /tmp/sess/in/x.js   # 0.80.0 Bahnhofsviertel: 7 Gebäude + Bussteig-Dächer gebaut, Kästen weg, nichts auf einer Fahrbahn (alle Kanten), Abstand zum Schmalspurgleis
AT='[1411,-7230]' node sitzung.js; cp tmh_snip.js /tmp/sess/in/x.js   # 0.79.0 Gütchen/Dorfkirche: gebaut, Kästen weg, nichts auf einer Fahrbahn (alle Kanten); Bilder über window._camFix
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
| **0.80.0** | **Zittau Bahnhofsviertel: Empfangsgebäude (heller Putzbau, Mittelbau mit Uhr, Bogengänge, Eckpavillons) mit Bussteig-Dächern, Schmalspurbahnhof (rotes Ziegeldach, Holzvorbau, Bahnsteigdach), runder Backstein-Wasserturm Gellertstraße, Terrassenmauer mit Torbau, rotes Eckhaus Bahnhofstraße 28 mit Doppelspitzturm, Villa Bahnhofstraße 21, Robur-Werk Eisenbahnstraße** |
| **0.79.0** | **Mittelherwigsdorf: Gaststätte „Zum Gütchen“ an der B96/Kirchsteg (rotbrauner Putz, Giebel mit Schriftzug, Saalteil mit Vordach, heller Anbau, Pflaster) und Dorfkirche (weißer Saalbau, Chor, Turm an der Nordseite mit grüner Kupferhaube und Zifferblättern, Kirchhofmauer mit Pforte an der Berggasse)** |
| **0.78.0** | **Zittauer Gebirge: 111 gelbe Wegweiser-Tafeln vor Kreuzungen (Ziele je Richtung mit km, aus OSM-Zielangaben und dem Straßennetz), 144 Verkehrszeichen aus OSM mit Blickrichtung und rechts der Fahrbahn (Vorfahrt achten, Stopp, Tempo, Verbote …), 60 Ortstafeln zweiseitig (vorn Ort + Kreis, hinten nächster Ort + durchgestrichener Name), Pfosten verdeckt** |
| **0.77.0** | **Straßenbrücken: B96 läuft in Mittelherwigsdorf auf einer Betonbrücke (Stahlgeländer, Gehwege, Stützen) über die Hauptstraße, der Fahrer fährt unten durch; zweite Stelle B178 ebenso; Damm an den Rampen** |
| **0.76.0** | **Zittau: in der Kernstadt Gehweg/Hof/Pflaster statt grünem Boden und Grasstreifen, keine Luftbild-Bäume im Straßenraum, keine Nadelbäume in der Stadt; Flussufer im Ort als Bruchsteinmauer mit Geländer und Pflasterstreifen bis zur Straße** |
| **0.75.1** | **Mittelherwigsdorf: „Zum Feierabendheim“ führt mit dem Rennrad durchgehend bis zur Hörnitzer Straße (vorher Wende auf der Wiese); 6 in OSM geprüfte Asphalt-Verbindungen außerorts freigegeben (1,2 km)** |
| **0.75.0** | **Rennrad: Abbiegen in alles Asphaltierte (Feld-/Wirtschaftswege, Radwege, Geh-/Radwege, verkehrsberuhigte Straßen, Zufahrten als Verbindung, Sackgassen ab 100 m); Traktor: ganzes Rad mit Stollenreifen dreht sich** |
| **0.74.1** | **Sportwagen, V8-Coupé, Rennmaschine und Chopper klingen nach echten Motoraufnahmen (Freesound, CC0) statt nach erzeugten Geräuschen; zum Anhören auf der Vorschau-Seite** |
| **0.74.0** | **Zittau: Eisenbahnstraße mit 4–5 m hoher bewachsener Böschung, Bruchstein-Stützmauer mit grünem Netz, Parkstreifen und Pflasterrinne; Bergstraße mit Haus Nr. 1, Nachbarhaus, Nr. 18/20, Straßenbild der übrigen Häuser, Zäunen, Mauern, Gehwegen, Radstreifen und Verkehrsspiegel** |
| **0.73.0** | **Zittauer Gebirge: 40 Bahnunterführungen (Straße/Weg senkt sich unter die Bahn, geneigte Beton-Stützwände mit Geländer, Rahmenbrücke mit Warnbalken und Höhenschild), Gleis an Brücken waagerecht statt im Tal, 5 Bruchstein-Bogenviadukte (Feierabendheim, Neißeviadukt …), Bahndamm** |
| **0.72.0** | **Verkehr: 10 weitere Autotypen (Crossover, Stadtflitzer, Elektro-Limousine, Pick-up, Kleinbus, Kastenwagen, Geländewagen, Oberklasse, Roadster, Oldtimer); selten ein Sportwagen (schneller, kräftiger Klang), ein V8-Coupé (Blubbern) und zwei Motorräder mit Fahrer (Rennmaschine hochdrehend, Chopper blubbernd), die sich in die Kurve legen** |
| **0.71.0** | **Zittauer Gebirge: Mandau, Landwasser, Neiße (60 km), 517 km Bäche und Gräben, 526 Teiche/Becken aus OSM; Flussbett mit Ufern und fließendem Wasser, Brücken an Hauptstraßen, Durchlässe an Bächen, Karte und Wasserrauschen** |
| **0.70.0** | **Wolken ziehen mit dem Wind, Wolkenfelder und Lücken wechseln, ab und zu schiebt sich eine Wolke vor die Sonne (Licht und Schatten gedimmt); Regen schwillt an und ab; alle Welten** |
| **0.69.1** | **Rad-Details: Sattel als geformte Schale ohne Streben darunter, Brems-/Schalthebel und Griffkörper aus einem geschwungenen Stück, Kette schmal und einfarbig, Zähne feiner** |
| **0.69.0** | **Einordnen: vor dem Linksabbiegen und an Gabelungen auf mehrspurigen Einbahnstraßen (Ring) in die passende Spur, Fahrer und Autos; Kopf beim Wenden nur noch ca. 70 Grad** |
| **0.68.0** | **Zittau: 5 neue Autotypen, weniger Transporter, echte Lackfarben, kein Eiern nach dem Überholen, Schilder runter von Fahrbahn und Kreuzung, Vorfahrt achten, Wenden mit Schulterblick, Menü hält die Fahrt nicht an, Abfrage vor Beenden/Grafik, Testfahrten zählen nicht** |
| **0.67.1** | **Dolomiten-Fernpanorama: Fels heller und ruhiger, Schichtbänder (Rücken wie die Gipfel dahinter)** |
| **0.67.0** | **Dolomiten-Fernpanorama: Grate/Rinnen in der Geometrie, Pfeiler, Risse und heller Dolomit im Shader (Rücken nordöstlich von Cortina)** |
| **0.66.0** | **Weltaufbau Dolomiten kürzer: Straßensuche schneller, Geländehülle wird auf dem Gerät gemerkt (Cloud 13,2 → 11,8 s, ab dem zweiten Start 6,5 s)** |
| **0.65.1** | **Startvorlauf: Ladebildschirm bleibt, bis die Kacheln am Startpunkt gebaut sind und das Bild ruhig läuft** |
| **0.64.0** | **Neue Technik in allen Welten: komprimierte Fotos (Dolomiten 26 → 6,5 MB, Zittau 21 → 5 MB), feiner Boden; Strava ohne Trainer-Kennzeichen** |
| **0.63.5** | **Dächer flackern auf Hoch/Ultra nicht mehr (Shader-Materialien nicht mehr ersetzt)** |
| **0.63.0** | **Gruppenfahrt synchron: Spur, Strecke, Laufzeit übertragen, echtes Überholen links, Windschatten, Trikot auch am Handy** |
| **0.62.0** | **Nur gewählte Welt laden: Modelle je Welt, Menü Sonneninsel 109 → 48 MB** |
| **0.61.2** | **Mitglieder-Standard = Heikos flüssige iPad-Werte, FPS-Anzeige nur Admin, Ladeprotokoll (Admin)** |
| **0.61.0** | **Menü kompakter: Kästen bündig, Wartehinweis oben, Geräte nebeneinander** |
| **0.60.3** | **Konten strikt getrennt: persönliche Daten je Konto, kein Übernehmen fremder lokaler Daten** |
| **0.60.0** | **Fahren nur mit Konto, neue Konten erst nach Freigabe durch den Admin (Konto-Fenster „Admin: Konten“)** |
| 0.59.0 | **Einfachere Einstellungen: Prüf-, Versuchs- und Diagnoseschalter nur für den Admin, für alle anderen Standardwerte; Gruppenfahrt nur angemeldet** |

**0.80.0 Bahnhofsviertel Zittau** (Heiko 05.12.: 9 Fotos Bahnhof, Schmalspurbahnhof, Wasserturm, Terrasse, Eckhaus, Villa, Fabrik Eisenbahnstraße; verkleinert in `/mnt/project-files/bahnhofsviertel/` f00–f08, nur Anschauung). Alt per `window.NO_RINGBAU`.
- Lage aus OSM (Higgsfield-Sandbox, OSM-API `map?bbox`): Bahnhof `bhfz` = Weg 90050593; Schmalspurbahnhof `ssb` = 100873149; Wasserturm `wturm` = 90050602 (Gellertstraße); Terrasse `hbeh` = 104181817 (Hochbehälter mit Torbau); Eckhaus `bhf28` = 245044941 (Bahnhofstraße 28); Villa `bhf21` = 244549319 (Apple Karten zeigt „Bahnhofstraße 24“, das ist der Kamerastandort gegenüber; die Villa ist Nr. 21, Westseite); Fabrik `robur` = 102008549 (Eisenbahnstraße, Südseite der Straße).
- Code: Block „0.80.0 Bahnhofsviertel“ am Ende von `RB_GEO` (Gruppen `p`, `q`, `r`), neue Helfer `colm` (Säule), `balu` (Balustrade), `dent` (Zahnfries), `ob` (Kasten an einer beliebig gedrehten Seite; `fb` kann nur achsparallele Seiten). `bhfbus` = 6 Bussteig-Dächer am Vorplatz (OSM-Grundrisse, quer verschoben, bis Stützen neben den Busspuren des Spielnetzes stehen). 15 Kachel-Kästen über `ZG_NOBLD` entfernt. +44.600 Dreiecke.
- Geprüft: `tests/tbhf_snip.js`: 0 bodennahe Ecken auf einer Fahrbahn (alle Netzkanten), Kästen weg, Bahnsteigdach 2,7 m neben der Schmalspur-Gleismitte; `terr2`, `tringbau`, `tstrasse`. Der Bahnhof steht über 4 Fußwegen des Netzes (Wege durchs Gebäude, wie vorher der Kasten). Bilder `vorschau/453`–`458`.
- Annahmen/Grenzen: Wasserturm 1,2 m nach Süden gerückt und Radius 11,0 statt 11,7 m (Gellertstraße ist im Spiel breiter); Nordflügel Eckhaus 0,8 m kürzer (Zufahrt); Höhen, Fensterzahlen, Rückseiten geschätzt; Robur nur der Hauptblock (zweiter Block 102008555 und gelbes Haus Bahnhofstraße 29 bleiben Kästen); keine Stellwerke, kein Zaun/Banner an der Schmalspurbahn, keine Stahltreppe an der Terrasse. iPad-FPS am Bahnhof ungemessen. **Heikos iPad-Urteil offen.**
- Vorarbeit Bahnbrücken (nächste Version): Schillerstraße heißt im Spielnetz „Oststraße“ (Kanten k 1905/1904), Kreuzung Arndt-/Goethestraße bei (5073, −5919); Stahlbrücke OSM 560411124 um (5080, −5938): Normalspur liegt dort schon 5,6 m über der Straße, die Schmalspur (`ZSB.lines` li 0, OSM 290563142) aber auf Straßenhöhe und muss angehoben werden; Bogenbrücke OSM 560411127 bei (5099, −6040); Bäcker Leipziger Straße 82 bei (5132, −6007); ALDI-Gebäude in OSM nicht gefunden. Fotos f09–f12.
**0.79.0 Mittelherwigsdorf Wahrzeichen** (Heiko 06.12.: Gaststätte „Zum Gütchen“ an der B96-Brücke und die Kirche an der Berggasse, Fotos `/mnt/project-files/mittelherwigsdorf/`, nur Anschauung). Alt per `window.NO_RINGBAU` (alle prozeduralen Gebäude).
- Lage aus OSM (über die Higgsfield-Sandbox, OSM-API `map?bbox`): Gütchen = Weg 298322274, Eingang „Zittauer Straße 6“ (Apple Karten beschriftet die Stelle mit „Zittauer Straße 13“, das ist laut OSM das Haus am Kirchhof); Kirche = Weg 298322285, Zittauer Straße 15. Der Turm steht laut Fotos und Grundriss an der Nordseite zwischen Schiff und Chor (der OSM-Punkt „bell_tower“ liegt nur in der Gebäudemitte).
- Code: zwei Blöcke am Ende von `RB_GEO` (`guetchen`, `mhkirche`, Gruppe `o`), neue Helfer `sgn` (Schildfläche mit eigener Textur, `F.s3`, Textur `guetchenSignTex`), `pave` (Pflaster in Feldern auf dem Gelände), `wallW` (Mauer entlang einer Weltlinie, Krone folgt dem Gelände). Alte Kachel-Kästen über `ZG_NOBLD` entfernt. +4.900 Dreiecke, 3 Zeichenaufrufe, Bauzeit aller Ring-Gebäude ca. 0,5 s wie vorher.
- Geprüft: `tests/tmh_snip.js` (Schnipsel für `sitzung.js`): 0 bodennahe Ecken auf einer Fahrbahn (alle Kanten des Netzes, auch Nebenstraßen; `tstrasse.js` kennt nur das Hauptnetz), Kästen weg; Pflaster liegt gewollt unter dem Pflasterweg am Gütchen. Prüfbilder ohne GPU: `python3 werkzeuge/ringbau_bild.py guetchen bild.png 55 9 60` bzw. `mhkirche … 150 6`. Keine Seitenfehler. Bilder `vorschau/450`–`452`.
- Annahmen/Grenzen: Längen der drei Abschnitte an der B96 (10/15/16 m), Lage des Eingangs, Rückseite und flache Anbauten geschätzt; Kirche: Höhen (Traufe 8 m, Turm 39 m), Fensterzahl, Westvorhalle, Südseite geschätzt; Kirchhofmauer nur an der Berggasse (Nord- und Ostseite), 1,5 m hoch statt der echten hohen Stützmauer (Gelände im Spiel ist dort flacher); Grabmale und die großen Fichten nicht ergänzt (es stehen die Bäume aus den Daten). Nicht gebaut: Bruchsteinmauer und Schilder 3,5 t/Halteverbot an der B96-Brücke (braucht zwei neue Zeichenarten in `schDraw`). **Heikos iPad-Urteil offen.**
**0.78.0 Schilder, Ortstafeln, Wegweiser nach OSM** (Heiko 05.12.: Schilder teils nicht vor der Kreuzung, falsche Blickrichtung, komisch montiert; Ortstafel = zwei Tafeln Rücken an Rücken, Pfosten verdeckt; Wegweiser zeigen überall falsche Ziele, Fotos Schenkstraße Mittelherwigsdorf). Alt per `window.OLD_SCH78`.
- Ursachen: Die alten Pfeilwegweiser rieten das Ziel (geradeaus bis zum ersten Ort); OSM-Zielangaben (`destination`) wurden 70 m vor dem ENDE des getaggten Wegs gezeigt, also an der falschen Kreuzung; bei Vorfahrt achten/Stopp ging die OSM-Richtung (forward/backward) verloren; bei Ortstafeln standen die Pfosten hinter der Rückseite.
- Daten: `quelle/zg2/schilder.json` (39 KB, im Datenpaket als `window.ZGSCH`): 153 Verkehrszeichen mit Fahrtrichtung und Seite, 99 Ortstafel-Punkte mit Richtung, 140 Zielangaben (Wege + `destination_sign`-Relationen), 214 Orte mit Lage/Einwohnern. Erzeugt mit `werkzeuge/osm_schilder.py` in der Higgsfield-Sandbox (Overpass oft überlastet, Elternwege über die OSM-API).
- Code: Block `/*SCH78-BEGIN*/…/*SCH78-END*/` in `src.html`. `schData` (Orte aufs Netz gelegt, gewichteter kürzester Weg B < S < K), `schTables` (Tafel `tw` je Zufahrt einer Kreuzung mit B-/S-Straße oder OSM-Ziel: OSM-Ziel wenn vorhanden, sonst nächste Stadt als Fernziel + bis zu 2 nähere Orte; Pfeil aus dem Winkel, bei Doppelkreuzungen über beide Knoten; 15–36 m vor dem Knoten, rechts, nie auf Fahrbahn/Kreuzungsfläche), `schVz` (Zeichen `vz` rechts der Fahrtrichtung, mehrere an einem Pfosten), `schDraw` (16 Zeichenarten auf Leinwand), `schBuild`. Ortstafeln in `gnSigns`/`buildSign`: Lage und Richtung aus OSM, zwei Tafeln mit den Pfosten dazwischen, Kopfzeile („Hochschulstadt“), Unterzeile („Kreis Görlitz“, Ortsteile „Stadt Zittau“/„Gemeinde …“ über `SCH_SUB`), Rückseite nächster Ort mit km. Die alten Vorfahrt-/Stopp-Objekte (`ZO`) und der einfache Vorwegweiser 70 m vor Wegende entfallen, Spur-Vorwegweiser bleiben.
- Zahlen (`tests/tschild78.js`, ganze Karte): 111 Tafeln (59 mit OSM-Ziel, 386 Zeilen), 144 Zeichen, 60 Ortstafeln (alt 63 Pfeilwegweiser, 52 Ortstafeln); 0 auf Fahrbahn, 0 auf Kreuzungsfläche, 0 falsch herum. Bilder `vorschau/447`–`449`.
- Grenzen: 34 Zeilen ohne km (Ort außerhalb des Netzes, z. B. Liberec); die direkte Straße Mittelherwigsdorf → Hainewalde fehlt im Hauptnetz, Hainewalde steht dort deshalb nicht auf der Tafel; „nächster Ort“ auf der Ortstafel ist manchmal ein Ortsteil (Pethau); Tafeln nur an Kreuzungen mit B-/S-Straße oder OSM-Ziel; wo OSM kein Vorfahrtzeichen hat, steht keins (keine Regel-Ergänzung); Straßennummern (B 96) nicht auf der Tafel; der Abbiegehinweis im Bild (`destInfo`) nutzt noch die alte Ziel-Logik. **Heikos iPad-Urteil offen.**


**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.

**iPad-Ergebnis Versuch Sonneninsel 0.37.x** (Heiko 30.11. 19:05, Bluefy, Mittel): leistungsneutral (alt und neu je 30 FPS, CPU 7,6 bzw. 7,5 ms, Basis 58/57 FPS, GPU-Gelände 60 vs. altes Netz 59 FPS), Bluefy nimmt ASTC. Kosten neu: Laden ca. 1,3 s länger (Transcoder-Start), Startruck 265 statt 132 ms. Heiko: Optik gleich bis besser, Fahrt gefühlt flüssiger, weniger bis keine Ruckler beim Nachladen. Entscheidung: zuerst Speicher-Ballast ohne neue Technik (0.38.0), dann KTX2 UASTC für Datei-/GLB-Texturen in Zittau; GPU-Gelände vorerst nicht übertragen.

## 6. Nächste Schritte

0. Nächste Version 0.81.0: Bahnbrücken Schiller-/Arndtstraße (genietete Stahlträgerbrücke auf Betonwiderlagern über der Kreuzung, Sandstein-Bogenbrücke Richtung Leipziger Straße, Bäcker/ALDI), Vorarbeit siehe 0.80.0. Danach großer OSM-Abgleich (Radwege, Wegbeläge, Sportplätze, Parkplätze).
0. 0.80.0 am iPad (Zittau, Start am Bahnhof): Bahnhof, Schmalspurbahnhof, Wasserturm, Terrasse mit Eckhaus, Villa Nr. 21 und Robur-Werk wiedererkennbar (Farben, Proportionen, Türme)? Steht etwas falsch oder zu nah an der Straße? FPS am Bahnhofsvorplatz.
0. 0.79.0 am iPad (Zittau, Start Mittelherwigsdorf): „Zum Gütchen“ an der Ecke Kirchsteg/B96 und die Kirche von der Berggasse wiedererkennbar (Farben, Proportionen, Turmhaube, Schriftzug lesbar)? Stimmt die Aufteilung der Straßenseite (Giebelhaus, Saalteil mit Eingang, heller Anbau)? Mauer zu hoch/zu niedrig? FPS dort. Danach: Bahnhofsviertel Zittau (Fotos siehe Projektgedächtnis „warteschlange“) → OSM-Abgleich.
0. 0.78.0 am iPad (Zittau): Schenkstraße/Hainewalder Straße Mittelherwigsdorf und Neusalzaer Straße: stimmen Ziele, Pfeile und km auf den gelben Tafeln mit den echten überein (Abweichung mit Ort melden)? Stehen Zeichen vor der Kreuzung und schauen zum Ankommenden? Ortstafeln vorn/hinten richtig? FPS unverändert? 
0. 0.77.0 am iPad (Zittau): Mittelherwigsdorf Hauptstraße bergauf, fährt man unter der B96-Brücke durch, passt die Brücke zu den Fotos (Höhe, Geländer, Stützen)? Auch einmal auf der B96 über die Brücke fahren (Rampen, Damm, Einmündungen).
0. Klein, offen aus 0.77.0/0.79.0: an der B96-Brücke Bruchsteinmauer mit Hecke an der Hauptstraße und Schilder 3,5 t/Halteverbot (Fotos `/mnt/project-files/b96-bruecke/`); am Kirchhof Grabmale und Fichten.
0. 0.76.0 am iPad (Zittau, Mittel): Innenstadt (Altstadt im Ring, Dresdner Straße): noch Grün am Wegesrand, wo keins ist (Ort melden)? Fehlen jetzt Bäume, die es gibt, oder stehen noch falsche? Mandau in Hainewalde/Mittelherwigsdorf/Zittau: Mauer, Geländer, Pflaster passend, irgendwo zu viel oder zu wenig (Ort melden)?
0. 0.75.1 am iPad (Zittau, Rennrad): „Zum Feierabendheim“ am Wichernhaus vorbei nach Norden, kommt man ohne Wende auf die Hörnitzer Straße? Weitere Straßen, die plötzlich enden, mit Ort melden.
0. 0.75.0 am iPad (Zittau, Rennrad): kommt an Asphaltwegen, Radwegen und Wohnstraßen jetzt ein Abbiegehinweis, fehlt noch eine Straße (Ort melden)? Sind es im Ort zu viele Hinweise? Traktor: drehen die Räder, eiern sie? Offen: Nebenstraßen ohne Belagsangabe gelten als Asphalt (side2.bin kennt kein „geschätzt“), Belag-Abgleich gehört zum großen OSM-Abgleich.
0. 0.74.1: Klänge auf der Vorschau-Seite anhören, dann im Spiel (Zittau, ca. alle 1–3 min kommt eins der vier Fahrzeuge): Sportwagen kräftig genug, V8 leicht blubbernd, Rennmaschine nicht zu schrill, Chopper wie eine Harley? Lautstärke, Tonhöhe beim Vorbeifahren? Am iPad-Lautsprecher zu dünn?
0. 0.74.0 am iPad (Zittau, Mittel): Eisenbahnstraße vom Bahnhof bergab (Böschung hoch und dicht genug, Mauer mit Netz, FPS) und Bergstraße (Nr. 1, Nachbarhaus, Nr. 18/20 wiedererkennbar, Zäune, Radstreifen, Spiegel)?
0. 0.73.0 am iPad (Zittau, Mittel): Unterführung Eisenbahnstraße → Bergstraße (Rahmen, Wand, Steigung) und „Zum Feierabendheim“ (Viadukt, Bögen über Straße und Mandau) wie in echt? Andere Unterführungen: Wände zu hoch/zu lang, Rampen zu steil, Löcher im Boden (Ort melden)? FPS dort.
0. 0.72.0 am iPad (Mittel, Zittau und Dolomiten): neue Autos glaubwürdig (Größe, Lack, Räder)? Kommen Sportwagen, V8 und Motorräder ab und zu (ca. alle 1–3 min eins), zu oft/zu selten? Klang siehe 0.74.1. Schräglage der Motorräder? FPS und Ladezeit unverändert (+11 MB beim Laden)? Stellschrauben: `snd` je Typ, `rareUsed` (Abstand), `vf`/`vfU`.
0. 0.71.0 am iPad (Zittau, Mittel): Mandau/Landwasser in Mittelherwigsdorf, Neiße, Bäche und Teiche glaubwürdig (Breite, Ufer, Wasserfarbe, Brücken, Durchlässe)? FPS am Fluss, Ladezeit (ca. +1 s)? Fehlende oder falsche Gewässer melden. Offen aus Heikos großem OSM-Abgleich (05.12. 19:55): Radwege, Wegbeläge, fehlende und erfundene Gebäude, Sportplätze, Parkplätze.
0. 0.69.1 am iPad: Sattel, Hebel, Kette und Kettenblatt jetzt glaubwürdig (Rennrad, Gravel, MTB)? Hände an den Griffen in Ordnung?
0. 0.69.0 am iPad (Zittau, Ring): vor dem Linksabbiegen rechtzeitig links? Gabelungen (Töpferberg/Dresdner Straße, K.-L.-Ring/Hammerschmiedtstraße) passend? Wechsel zu früh/zu spät/zu ruckartig nach dem Abbiegen? Autos ordnen sich ein? Kopf beim Wenden jetzt natürlich?
0. 0.68.0 am iPad (Zittau, Mittel): stehen noch Schilder auf Kreuzungen (Ort melden)? Autos nach dem Überholen ruhig? Neue Autotypen und Farben, FPS in der Kernstadt? Vorfahrt achten an Einmündungen (bremst nur, wenn wirklich ein Auto kommt; zu oft/zu selten?), Blick links/rechts, Wenden mit Schulterblick, Menü während der Fahrt, Abfragen. Offen: Vorfahrt gilt nur gegenüber Netzautos, nicht gegenüber Bots/Mitfahrern.
0. 0.66.0 am iPad (Dolomiten, Mittel): Ladeprotokoll zweimal ablesen (erster Start nach dem Update, dann Seite neu laden und zweiter Start): „Welt bauen“ vorher 13,3 s; steht beim zweiten „Geländehülle gemerkt“? Danach Entscheidung Dateien dauerhaft zwischenspeichern (Cache 0 MB, 6,4 s Warten).
0. 0.65.1 am iPad (Mittel, Dolomiten und Zittau): Start ruhiger? Leistungstest-Zeile „Startvorlauf“ und Ruckler-Liste. Schattenkanten aus 0.65.0 in Ordnung? (FPS-Gewinn bestätigt: 36 → 54, später 60; Details 0.65.0 in `docs/ARCHIV.md`, Schalter `OLD_SHFILT`.)
0. 0.64.1 (Details `docs/ARCHIV.md`): Tritt „Fehler beim Zeichnen“ wieder auf (Standbild, dann „Grafik neu gestartet“), Leistungstest fotografieren (Zeile „Zeichenfehler … Stapel“ = `Name@Zeile:Spalte` der `webgpu-spiel/index.html` dieser Version). Offen: Datum ins Grafik-Protokoll, Neustart fiel zweimal auf WebGL statt WebGPU.
0. 0.64.0 am iPad (Bluefy, Mittel) und MacBook: Dolomiten und Zittau fahren, FPS und Optik mit „Neue Technik“ neu gegen alt; Leistungstest-Zeile „Boden ohne Feinstruktur“. Wird es langsamer: `feinOn` für Mitglieder abschalten. Hoch/Ultra am Mac: Dächer ruhig?
0. Später (Heiko 02.12.): Optik von Hoch/Ultra angehen, Nadelbäume wirken dort gräulich (Standardmaterial + Umgebungslicht), Mittel gefällt besser.
0000000000000000000000000. Gruppenfahrt 0.63.0: Heiko testet mit Handy + iPad (zwei Konten, gleicher Raum): fährt der andere rechts, schert er beim Überholen links aus, sehen beide dasselbe, Trikot richtig, Windschatten spürbar (Watt gleich, Tempo höher direkt dahinter)? Später möglich: Bots für alle gleich (ein Gerät rechnet sie), Mitfahrer auf der Minikarte.
000000000000000000000000. Ladezeit (0.62.0): Heiko fotografiert am iPad (Bluefy, Mittel) das Ladeprotokoll für Zittau (gleich nach Neuladen und nach 1 min im Menü). Ist „Welt bauen“ der Brocken: Aufbau Zittau beschleunigen (Häuser/Wald in Zeitscheiben erst nach dem ersten Bild, Shader-Vorwärmen kürzen, Start mit kleinerem Umkreis). Ist Herunterladen der Brocken: `zittau.js` nur für Zittau, Autos-Texturen kleiner, Fotos je Welt.

00000000000000000000000. 0.60.0 Freigabe: `supabase/freigabe.sql` von Heiko am 02.12. ca. 19:35 MEZ ausgeführt (klappte), Freigabe ist aktiv. Offen: Heiko prüft abgemeldet (nur Anmelden) und mit einem Testkonto (wartet → freigeben). Später möglich: Mail an Heiko bei neuer Anmeldung (Supabase-Webhook/Edge Function + Mailversand).
0000000000000000000000. 0.59.0 Einstellungen: Heiko prüft am iPad (angemeldet als Admin alles da? abgemeldet einfach?) und sagt, was umsortiert werden soll.
000000000000000000000. 0.58.0 Welten: SQL ausgeführt, Admin am iPad bestätigt (02.12. 18:30). Offen: Gegentest abgemeldet (nur Sonneninsel). Später bei Bedarf: Freigabe pro Person, echter Schutz der Weltdaten (Daten hinter Anmeldung) erst bei Verkauf.
00000000000000000000. 0.57.0 Strava: läuft bei Heiko (02.12.). Später: Mitfahrer als Strava-Sportler (max. 10), offizielle Strava-Button-Grafik, evtl. Fahrtname wählbar.
0000000000000000. Ring-Gebäude weiter (Heiko 01.12., je eine Version, Vorlagen in `/mnt/project-files/ottokarplatz/` und `/mnt/project-files/ring2/`): (a) Blitzer und (b) Haberkornplatz erledigt mit 0.47.0 (offen: Lückenhaus zwischen Töpferberg 6 und 2/4 ist Kachel-Kasten). (c) Dr.-Brinitzer-Straße erledigt mit 0.48.0, Stadtbad und Eckbau Milchstraße mit 0.49.0, (d) Ottokarplatz mit 0.50.0, (e) Theodor-Körner-Allee mit 0.51.0. Straßenbild-Landmarken Dresdner/Äußere Weberstraße mit 0.52.0. Amtsgericht mit 0.53.0. Straßenbild normaler Häuser Dresdner Straße mit 0.55.0. Als Nächstes: Heikos iPad-Fahrt Dresdner Straße (Wiedererkennung, FPS) und Entscheidung, ob Äußere Weberstraße Richtung Ring und Marktplatz genauso behandelt werden (Bilder nötig). Danach 0.46.0/0.47.0 nach Heikos iPad-Urteil korrigieren. Heiko 01.12. 10:28: läuft am iPad flüssig, an gebauten und neuen Gebäuden gern mehr Details (schrittweise, Kosten je Version nennen, zuerst wo es die Wiedererkennung erhöht).
000000000000000000. 0.56.0 am iPad: Ring fahren (nur gegen den Uhrzeigersinn, beide Spuren), Dresdner/Äußere Weberstraße, Autos biegen überall ab und tauchen nicht sichtbar auf/verschwinden? FPS in der Kernstadt. Fehlende/falsche Einbahnstraßen melden.

000000000000000. 0.45.0–0.45.2 am iPad (Zittau, Mittel, Bluefy): Blitzer Töpferberg (Säule sichtbar und an der richtigen Stelle? Heiko kennt den echten Standort), Fenster und Polizei, Trainingsmodus, Verkehrsdichte Kernstadt und FPS dort. Ring fahren (kein Gegenverkehr, Autos auch links), Ottokarplatz und andere Ampelkreuzungen ansehen (Masten rechts/links/Ausleger, Lampen hell genug?, Haltelinien), bei Rot halten und bei Grün anfahren, Querverkehr glaubwürdig?, FPS/CPU in Zittau Mitte mit vorher (9–13 ms) vergleichen. Heiko fragen, welche Ampelkreuzungen er kennt, die fehlen (OSM hat 20 Anlagen im Spielnetz). Mögliche Folgen: fehlende Straßen ins Netz (Friedensstraße/Brückenstraße, Bahnhofstraße), Fußgänger an Überwegen, Linksabbieger/Pfeile, Ring-Markierung als Einbahn (Leitlinie statt Mittellinie).

0000000000000. Heiko 30.11. 21:43: ganze Welt Zittauer Gebirge vollständig nach OSM (jedes Gebäude, Bäume, Sträucher, Hecken, Zäune, Verkehrsschilder, Laternen, Papierkörbe …), erfundene Deko raus, konsequent zu Ende führen, je Schritt Zahlen OSM/Spiel/fehlt. Gebäude erledigt (0.41.0), Infrastruktur-Objekte (0.42.0), Bäume/Hecken/Zäune/Deko (0.43.0). Haustypen nach Quellen erledigt (0.44.0). Weiter: Heikos iPad-Urteil zu 0.41–0.44 (Häuser, FPS am See und in Zittau Mitte); mögliche Folgen: Mansarddach und Bürgerhaus-Fassade für die Zittauer Altstadt (Barock), Polen aus BDOT10k, LoD2-Dachrichtung (First quer) übernehmen, echte Gebäudeteile (Anbauten) statt ein Rechteck je Grundriss; Mapillary (Schlüssel fehlt). Nebenbei: Büsche nah als dunkle Kugeln mit abstehenden Blattflächen (nicht neu durch 0.38/0.39, Büsche sind weder GLB noch KTX2).

000000000000. 0.39.0 am iPad (Bluefy, Mittel): Laden einmal mit „Texturen komprimiert“ an und einmal aus (Neuladen), Leistungstest-Zeile „Texturen komprimiert“ und Ladezeit-Hinweis ablesen; Wahrzeichen, Autos (Lackfarben, Rücklichter), Züge, Fahrer/Trikot, Feldwege, Sandsteinfelsen sehen aus wie vorher? Danach mögliche kleine Posten: photoTex 1:1 (ortsrand, zobelag, 12 MB → 3 MB) ebenfalls als KTX2, Rider-GLB-Bilder (teilen Normalen-Slot, ausgelassen), Zittau-Objekt-Atlas vorab als KTX2 bauen (21 MB → 5 MB), Dateigröße senken (nur Zittau-Modelle laden, oder ETC1S für kleine Figuren).
00000000000. 0.38.0 am iPad (Zittau am See und Jonsdorf, Mittel, Bluefy): sieht alles aus wie vorher (Bildbäume ab ca. 60 m, Zielbögen, Straßen, Gruft/Kelchsteine/Hochwald)? Laden/Startruck im Leistungstest. Danach nächster Schritt: KTX2 UASTC für Datei-/GLB-Texturen in Zittau (Wahrzeichen, Fahrzeuge, Wegeatlas, Figuren; Transcoder-Start ca. 1,3 s beachten, evtl. erst bei Bedarf laden). Weitere kleine Posten: Wertungs-Startschilder (11× 512x320), doppelte photoTex (ortsrand, zobelag), grassDetailTexture mehrfach.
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
