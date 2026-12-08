# Hicore Ride: Übergabe (aktueller Stand)

Stand: 08.12.2026. Online (main): **0.137.0** (Ladeumbau Zittau Schritt 2: Netz vorberechnet, Welt bauen ca. −1,8 s, bitgleich). Davor 0.136.0 (Schritt 1: −90 MB Speicher), 0.135.0 (Abschluss „Sonneninsel-Neuerungen ins Zittauer Gebirge“, 0.130.0–0.135.0: Wind/Rinde, 50 Autos, Felsen, Holzzäune, Grasstreifen, Wellenwasser auf allen Seen/Teichen, Feldtraktor, Menschen/Hunde an Wohnhäusern; Heikos iPad-Urteil offen, danach Übertragung auf die übrigen Welten).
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
- Nie automatisch nachkaufen. Higgsfield (seit 27.11. Ultra, 3.000 Credits/Monat): bis 100 Credits je Aufgabe ohne Rückfrage, danach immer Verbrauch und Restguthaben nennen; darüber erst Kosten nennen und fragen. Stand 08.12. mittags: 1.489 Credits (nach 0.119.0, Angler 9,6).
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
OUT=ordner node tzaun.js; OUT=ordner TAG=alt PRE='window.OLD_HZ=1' node tzaun.js   # 0.108.0 Holzzäune Sonneninsel: Felder, Dreiecke, größte Lücke zwischen Feld und Pfahl (0), Speicher, Bildzeit, Bilder nah/Straße/weit/Pfahl
I0=0 I1=49 SIDE=1 OUT=ordner node tn50.js; PRE="window.__W='insel'" N=1 node tfz72mem.js   # 0.112.0 neue Automodelle (Radkästen 0.117.0): Bild je Typ vorn/hinten/seitlich (VW/VH Größe, LI=0 Lichter aus); Vorrat/Dreiecke/Texturen je Welt
RD=g_breite B=gravel node tmenuh.js; PRE='window.OLD_WAYYFIX=1' node tmenuh.js   # 0.129.2 Weghöhen nach Menü-Zugriff: Runde + alle Wegkanten gegen das Gelände (Grenze 5 m), muss OK ausgeben
AT='[-1957,-4694]' node sitzung.js; cp thike_snip.js /tmp/sess/in/h.js   # 0.130.1 Wanderer weichen aus: alt gegen neu (Abstand, m/s seitlich, Drehrate, Zeitreihe); vorher cp -r webgpu-spiel/figuren quelle/gpu/
W=insel node sitzung.js; cp trd_snip.js /tmp/sess/in/r.js; OUT=bild.png node trdbild.js   # 0.124.0 Runden Sonneninsel: je Runde 2 Umläufe simuliert (Sprünge, Kreuzungen, Plan), Verlassen-Fälle; Bild der Rundenauswahl. Schnipsel erst nach BEREIT kopieren
W=insel node sitzung.js; cp tvlb_snip.js /tmp/sess/in/a.js   # 0.121.0/0.123.0 (VLB.st.rassen; tvlb_jagd_snip.js spielt eine Spitz-Jagd ohne Zeichnen durch) Leben an den Villen: Hund/Mensch je Grundstück, aktive Modelle, Bellen-Zuordnung (AMB.houses v); vlbOut=()=>true im Schnipsel zeigt alle Menschen
W=insel node sitzung.js; cp tsee_snip.js /tmp/sess/in/x.js   # 0.102.0 See Sonneninsel: Lage/Größe, Dreiecke, Modus, Wellenstärke, nichts hängt unter der Brücke (vorhang 0); Bilder über window._camFix, window.SEE_A=0..1 setzt die Wellenstärke; alt PRE="localStorage.setItem('hicoreRide.see','alt')", ohne See PRE='window.OLD_SEE=1'
W=zittau node tbauteile.js; W=zittau node sitzung.js; cp tspeicher_snip.js /tmp/sess/in/s.js; cp tdaten_snip.js /tmp/sess/in/d.js   # 08.12.: Weltaufbau je Bauteil ohne Überschneidung + JS-Heap Menü/Fahrt; Geometrie je Gruppe/Entfernung; CPU-Daten je globalem Objekt (Plan docs/STREAMING_PLAN.md)
W=zittau AFTER=tnetpre_snip.js node tstartprobe.js; PRE='window.OLD_NETPRE=1;window.OLD_ZWGROW=1' W=zittau AFTER=tnetpre_snip.js node tstartprobe.js   # 0.137.0: 25 Prüfsummen (ZW, Wegenetz, Split, Wurzeln, Adjazenz, Wegpunkte, Treppen, SIDE_IDX, WAYS_H, Kreuzungsflächen), müssen gleich sein; Feld pre = „eingesetzt (side, rg)“
node tnetpre_bau.js   # 0.137.0: quelle/zg2/netpre.bin neu erzeugen (echter Weltstart Zittau mit window.NETPRE_REC=1), danach build_gpu.py. Nötig nach jeder Änderung an Funktionen in NETPRE.FN oder an Zittau-Daten
W=zittau AFTER=tschritt1_snip.js node tstartprobe.js   # 0.136.0 Ladeumbau: Prüfsummen Gewässer/Gelände/zsRoad/Wegpunkte/Seen + LOADT + Heap; alt/neu per PRE vergleichen, müssen gleich sein
W=insel node tlade.js        # Ladeprotokoll: Dateien/MB je Phase (Menü/Start/Fahrt), PRE='window.SHOW_ADMIN=1' zeigt den LDP-Kasten (0.61.2/0.62.0)
node tnvyld.js; PRE='window.OLD_NVYLD=1' node tnvyld.js   # 0.97.0: Netzautos achten Vorfahrt des Fahrers (Auto im Knoten mit Fahrer, hält vor Linie, Zeichen-Zuordnung)
node tvorfahrt.js; node tfahrt68.js; node tschild.js; node teier.js; OUT=… node tautos.js   # 0.68.0: Vorfahrt achten (PRE='window.OLD_YIELD=1' = alt), Menü/Abfragen/Wenden/Testfahrt mit echter Bildschleife, Schilder auf Fahrbahn/Kreuzung (ganze Karte), Eiern nach dem Überholen, Bild aller Autotypen und Farben
W=zittau OUT=bild.jpg OCC=1 node tcld.js; W=insel WXS='[["mittag","sonne"],["nachm","regen"]]' node tcld.js   # 0.70.0 Wolken: Statistik Sonne verdeckt (2 h Zeitraffer ohne Zeichnen), Wetterarten, Bilder; PRE='window.OLD_CLDMOVE=1' = alt
W=dolo AT='[3370,-2980]' node sitzung.js; cp tdl88_snip.js /tmp/sess/in/x.js   # 0.93.0 Dolomiten-Bäche: Spiegel je Bach, Stufen, Hindernisse an Straßen, Deko-Dreiecke; alt PRE='window.OLD_DL88=1'
AT='[1629,-7474]' node sitzung.js; cp tfluss84_snip.js /tmp/sess/in/x.js   # 0.87.0 Flüsse: Richtung/Spiegel/Mündungen/Wehre/Hindernisse je Linie; alt PRE='window.OLD_ZF84=1'
OUT=ordner AT='[1629,-7474]' VIEWS=fluss,bruecke,bach,oben,teich node tfluss.js   # 0.71.0 Flüsse/Bäche/Teiche: Zahlen, Wege über Fluss ohne Brücke, Bauzeit je Zelle, Bilder; PRE='window.OLD_ZGFLUSS=1' = ohne
PRE='window.RARE_T0=5;window.RARE_DT=25' SIM=300 node tnv.js; node tfz72ton.js; N=3 node tfz72mem.js; PRE='window.__NAH=1;window.__SP=3.6;window.__FZ=7' N=4 TYPES=veh_sport,veh_v8,veh_mrenn,veh_mchop OUT=ordner node tfz72.js   # 0.72.0 Fahrzeuge: Netzverkehr mit seltenen Fahrzeugen im Zeitraffer (Zeile n72: gesehen, Höchsttempo, Schräglage), Motorklang-Weg, Vorrat (Bauzeit, Dreiecke, Texturen; PRE='window.OLD_CARS72=1' = alt), Nahbilder je Typ
node tunter.js; ALL=1 OUT=ordner node tunter.js; VIEWS='[["name",x,y,z,tx,ty,tz]]' OUT=ordner node tunter.js   # 0.73.0 Bahnunterführungen: Zahlen, lichte Höhe, Steigung, Knoten, Viadukte; ALL=1 = Draufsicht jeder Rahmenbrücke; PRE='window.OLD_UF=1' = ohne
node tschild78.js; OUT=liste.json node tschild78.js   # 0.78.0 Schilder nach OSM: Zahlen (Tafeln, Zeichen, Ortstafeln; auf Fahrbahn/Kreuzungsfläche, falsch herum), OUT = alle Tafeln mit Zielen; alt PRE='window.OLD_SCH78=1'. Daten neu holen: werkzeuge/osm_schilder.py (in der Higgsfield-Sandbox, Overpass + OSM-API)
node tsbr.js; OUT=ordner AT='[1440,-7366]' VIEWS='[["name",x,y,z,tx,ty,tz]]' node tsbr.js   # 0.77.0 Straßenbrücken (SBR): lichte Höhe, Steigung, Knoten, Talboden, Pfeiler, Nebenstraßen ohne Stufe, Bilder; alt PRE='window.OLD_SBR=1'
OUT=ordner AT='[3914,-5509]' VIEWS='[["name",x,y,z,tx,ty,tz]]' node tgruen.js; OUT=ordner AT='[-4195,-4955]' UFER=4 node tgruen.js   # 0.76.0 Innenstadt-Grün/Mandau-Ufer: Zahlen (befestigt in der Altstadt, Bäume im Straßenraum, Ufermauer-km, Geländer auf Fahrbahn), Bilder; PRE='window.OLD_ZGPAVE=1' = alt
node tzufok.js   # 0.75.1 geprüfte Asphalt-Zufahrten außerorts (ZUF_OK): Fahrt „Zum Feierabendheim“ → Hörnitzer Straße ohne Wende; PRE entfällt, alt = window.OLD_ZUFOK
node tasph.js   # 0.75.0 Rennrad auf Asphalt: Hinweise alt/neu, neu angebotene km je Art, in jede neu angebotene Kante abbiegen (wie twjun)
node tbs.js; PRE='window.OLD_BSTR=1' node tbs.js; AT='[4222,-5884]' node sitzung.js   # 0.74.0 Bergstraße/Eisenbahnstraße: Zahlen, nichts auf der Fahrbahn; sitzung.js = Spiel offen halten, JS-Schnipsel aus /tmp/sess/in/*.js (spart die Ladezeit je Versuch)
node teinord2.js; CARS=1 node teinord2.js; OUT=bild.jpg NODE=22077 BACK=25 node teinord2bild.js   # 0.98.0 Einordnen nach Abbiegespuren: jede Zufahrt mit turn:lanes × jede Ausfahrt, Spur 60/40/20/10 m vor dem Knoten gegen den passenden Pfeil; CARS = Netzautos an 4 Kreuzungen; Bild Fahrer vor Linksabbiegen; alt PRE='window.OLD_TL98=1'
node teinord.js; ON=1 node teinord.js; CARS=1 node teinord.js; OUT=bild.jpg node teinordbild.js   # 0.69.0 Einordnen: Spurverlauf des Fahrers vor 10 Ring-Kreuzungen (ohne/mit Verkehr), aus welcher Spur Netzautos abbiegen, Bild; PRE='window.OLD_EINORD=1' = alt
node tamp.js; node tow.js; node tblitz.js; node tfix452.js                                  # Ampeln (Anlagen, Halten, Stau, Querverkehr, Kosten) und Einbahn (0.45.0)
python3 ../werkzeuge/ringbau_bild.py weber bild.png 255 8 55   # Prüfbild Ring-Gebäude ohne GPU (RB_GEO; Namen: park ring6 turn theater hs polizei gym bhf weber jakob tb24 db4 villen … guetchen mhkirche bhfz bhfbus ssb wturm hbeh bhf28 bhf21 robur)
AT='[5085,-5965]' node sitzung.js; cp tbhb_snip.js /tmp/sess/in/x.js   # 0.81.0 Bahnbrücken Schillerstraße: Netze bhb_*, nichts auf einer Fahrbahn, lichte Höhe, Schmalspur auf der Brücke; alt window.OLD_BHB
AT='[4640,-5960]' node sitzung.js; cp tbhf_snip.js /tmp/sess/in/x.js   # 0.80.0 Bahnhofsviertel: 7 Gebäude + Bussteig-Dächer gebaut, Kästen weg, nichts auf einer Fahrbahn (alle Kanten), Abstand zum Schmalspurgleis
AT='[1411,-7230]' node sitzung.js; cp tmh_snip.js /tmp/sess/in/x.js   # 0.79.0 Gütchen/Dorfkirche: gebaut, Kästen weg, nichts auf einer Fahrbahn (alle Kanten); Bilder über window._camFix
node tsbild.js; node tringbau.js; node tbrems.js; node tstrasse.js                            # Ring-Gebäude (Netze, Kachel-Kästen weg) / Bremsgründe Theaterring→Töpferberg (0.48.0)
AT='[5512,-5425]' node sitzung.js; cp tblink_snip.js /tmp/sess/in/x.js   # 0.84.0 Blinken je Kreuzungsdurchfahrt (Zeitraffer, window.__BLOLD=1 alt); tlampen_snip.js (TI_ ersetzen) → python3 ../werkzeuge/lampen_pruef.py k*.json, lampen_bild.py bild.png k*.json
AT='[5373,-5300]' node sitzung.js; MK85.stat im Schnipsel   # 0.86.0 Markierungen/Kreuzungsflächen Nebenstraßen (lines, solid, arrows, patches); alt PRE='window.OLD_MK85=1'
AT='[5512,-5425]' node sitzung.js; cp tamp83_snip.js /tmp/sess/in/x.js; cp tamp83_plan_snip.js /tmp/sess/in/p.js; python3 ../werkzeuge/amp_plan.py /tmp/sess/out/p.json ordner   # 0.83.0 Ampeln: Bericht je OSM-Punkt (AMP.rep), Lagepläne je Anlage; alt PRE='window.OLD_AMP2=1'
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
# Nur wenn Netz-Code (NETPRE.FN: rgBuildWays, gtSideIdx, gnNear, mk85J, jpBuild, waysLayer, gnLC, gnRG …) oder Zittau-Daten geändert: cd quelle/tests && node tnetpre_bau.js && cd .. && python3 build_gpu.py
cp quelle/gpu/index.html webgpu-spiel/
rm -rf webgpu-spiel/data webgpu-spiel/props && cp -r quelle/gpu/data quelle/gpu/props webgpu-spiel/
# Version in src.html ("Version 0.x.y Beta"), Bilder nach vorschau/ + Eintrag oben in vorschau/index.html
# commit + push auf main; Pages aktualisiert sich nach 1–2 Minuten
```

## 5. Aktueller Stand

**Letzte Versionen**

| Version | Inhalt |
|---|---|
| **0.137.0** | **Ladeumbau Zittau Schritt 2: Netz vorberechnet, Welt bauen ca. −1,8 s (Cloud 9,9 → 8,1 s), alle Prüfsummen alt = neu.** Datei `quelle/zg2/netpre.bin` (gzip 1,3 MB, im Spiel `data/netpre.bin`, `NETPRE.load()` ab Seitenstart, vor Weltstart Zittau abgewartet): Wege-Topologie aus `rgBuildWays` (Knoten, geteilte Straßenkanten `rgSplit`, Wegkanten, Wurzelstellen; Treppen `rgStairEdge` weiter live) und Entscheidungen von `gtSideIdx` (Punkt auf Fahrbahn, Atlas-Schicht, Randpunkt). Nur bei Weltstart Zittau (Menü rechnet weiter live). **Schlüssel** = Quelltext der Funktionen in `NETPRE.FN` + Zittau-Daten: ändert sich etwas, rechnet das Spiel live (Ladeprotokoll „Netz vorberechnet: veraltet“) → dann `node tnetpre_bau.js` (siehe Abschnitt 4). Wasserspiegel `zwInit` ohne Datei per Wellenfront (`zwGrow`, 1,0 → 0,37 s). Alt `OLD_NETPRE`, `OLD_ZWGROW`. `HR_VER` (Ladeprotokoll, Geländehülle) stand seit 0.67.0 still, jetzt 0.137.0: **bei jeder Version mit „Version 0.x.y Beta“ mitändern.** Live bleiben bewusst (hängen am Gelände): Ampelgraph-Wegpunkthöhen (`ampGraph` → `rgPts` 0,38 s), Treppen; Flusslinien in `zfInit` (0,37 s) nicht angefasst. |
| **0.136.0** | **Ladeumbau Zittau Schritt 1: weniger Speicher, Ergebnisse bitgleich** (Plan `docs/STREAMING_PLAN.md`). Gewässer-Raster `ZW.lab/lvl/dep/near/sf/lx` als dünnes Blockraster `SGrid` (32×32-Blöcke nur wo Wasser; Zugriff nur noch `ZW.x.g(k)`, `.q4(ix,iz,o)`, `.xz(x,z)`, nie `ZW.x[k]`!), 81 → 12 MB, alt `OLD_ZWSPARSE`. `zsRoad` baut das 200-m-Zellenraster erst bei Abfrage je Zelle (gleiche Reihenfolge), alt `OLD_ZSRLAZY`; Wegpunkte dafür über `rgXZ` statt `E.P` (alt `OLD_ZSRXZ`). Startwahl-Kartenlayer `BM.rl` wird beim Weltstart freigegeben (alt `OLD_BMRL`). Cloud Zittau: JS-Heap nach Start 1.012 → 918 MB, Welt bauen gleich (Rauschen), Prüfsummen Gewässer/Gelände/zsRoad/Wegpunkte/Seen alt = neu (`W=zittau AFTER=tschritt1_snip.js node tstartprobe.js`, alt mit `PRE='window.OLD_ZWSPARSE=1;window.OLD_ZSRXZ=1;window.OLD_BMRL=1;window.OLD_ZSRLAZY=1'`). |
| **0.135.0** | **Zittau: Menschen und Hunde an passenden Wohnhäusern** (Villen-Logik VLB unverändert). `zgVlbLot` macht aus echten Häusern (Haustyp UMG/FACH/VILLA/ALTHAUS/SIED/NEU, nicht zgPaved, Vorgarten 4,5–22 m frei, nicht steil) ein Grundstück im Villen-Format; fester Zufall aus der Lage: ca. 40 % Hund, 45 % Mensch. `zgVlbScan` nur 230 m um den Fahrer (frei ab 330 m). Hundemodelle laden jetzt auch für Zittau (propNamesFor). Alt `OLD_ZGI_LEBEN`, Test `tests/tzgvlb_snip.js` (AT='[-3529,-188]'; Figuren in der Cloud: webgpu-spiel/figuren nach quelle/gpu kopieren, nicht einchecken). Cloud: Bildzeit gleich, Zeichenaufrufe +6. |

**0.90.0 Weinauallee** (Heiko 07.12., 37 Fotos Apple Karten nur Anschauung, Reihenfolge ab Schule Richtung Weinau, dann Gegenseite bis Lutherplatz; Thread „Weinauallee-Villen nachbauen“). Alt per `window.OLD_WA` (Kachel-Kästen, keine Straßenteile, Bäume wie vorher).
- Code: vor `function RB_GEO` globale Daten `WA_STR` (Achsen A = Südfahrbahn gerade Nummern, B = Nordfahrbahn, Bereiche, Grundstücke mit Zauntyp/Farbe/Hecke, Querschnitt Park 2,35–4,35 / Bord / Gehweg 4,55–6,3 / Zaun 6,45 m ab Achse), `waPieces`, `waInAllee`, `waParkAreas`. Block `0.90.0 Weinauallee` am Ende von RB_GEO: `waHaus(spec)` + Liste `WA` (je Haus Rahmen aus OSM-Grundriss, Maße lokal u entlang Straße, v=0 Straßenseite) + `wa_str` (Weltkoordinaten). `ringbau_bild.py wa_We4` zeigt ein Haus, `wa` alle. Gruppen über neues `F.gr` (zgRingBau nimmt `GR[name]||F.gr||name`): waW, waM, waE, waF, waN1, waN2, waS. 28 Kachel-Kästen per `ZG_NOBLD.push`.
- Längsparker: `zoInit` hängt `waParkAreas()` als Parkflächen Typ `wa` an (nur `zoPark`, Besetzung 0,62, Belag kommt aus RB_GEO). Linden: OSM-Baumreihen und Luftbild-Bäume im Mittelstreifen werden `linden2` mit 16–19 m.
- Geprüft: `tests/twa_snip.js` in `sitzung.js` (`AT='[5900,-5440]'`): 29 Teile gebaut, 0 Ecken auf Fahrbahn, Kästen weg; `tstrasse.js` (überspringt jetzt `wa_str`) nur alte BAD ott19 rs56 aw70 aw70b. +93.600 Dreiecke (Häuser 72.400, Straße 21.100). Bilder `vorschau/493`–`496`, `/mnt/project-files/weinauallee/`.
- Nicht gebaut: Schule Weinauallee 1 und Klinikum-Seite (0.88.0). Geschätzt: Höhen nach LoD2, Fensterachsen, Rückseiten, Türlagen, Zauntyp je Grundstück aus Fotos. Einfriedung nur zur Straße sichtbar (einseitige Flächen). **Heikos iPad-Urteil offen.**
**0.94.1 Einmündungen an Nebenstraßen-Kreuzungen** (Heiko 07.12., 3 iPad-Screenshots; Thread „Seitenwege ragen auf Hauptstraße beheben“). Alt `window.OLD_SIDEJP`.
- Prüfen: `AT='[5585,-5713]' node sitzung.js`, dann im Schnipsel `MK85J.inPatch` gegen alle `SIDE_IDX`-Punkte (0 Innenpunkte in Flächen, vorher Bänder quer durch jede Fläche); Bilder per `window._camFix` aus 90/45/18 m entlang `MK85J.J.list[i].arms[k].ux/uz`, Vorschau 507/508.
- Gilt nur für die MK85-Flächen (Nebenstraßen-Knoten ohne Hauptstraße). An Hauptstraßen-Kreuzungen (JP, 0.54.0) liegen Wege 4 cm über der Fahrbahn und gewinnen immer, dort springt nichts. In der Fläche liegt jetzt nur ihr Asphalt (dunkler als helle Wohnstraßen-Bänder). **Heikos iPad-Urteil offen.**
**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.

**iPad-Ergebnis Versuch Sonneninsel 0.37.x** (Heiko 30.11. 19:05, Bluefy, Mittel): leistungsneutral (alt und neu je 30 FPS, CPU 7,6 bzw. 7,5 ms, Basis 58/57 FPS, GPU-Gelände 60 vs. altes Netz 59 FPS), Bluefy nimmt ASTC. Kosten neu: Laden ca. 1,3 s länger (Transcoder-Start), Startruck 265 statt 132 ms. Heiko: Optik gleich bis besser, Fahrt gefühlt flüssiger, weniger bis keine Ruckler beim Nachladen. Entscheidung: zuerst Speicher-Ballast ohne neue Technik (0.38.0), dann KTX2 UASTC für Datei-/GLB-Texturen in Zittau; GPU-Gelände vorerst nicht übertragen.

## 6. Nächste Schritte

0. **Zittau-Übertragung 0.130–0.135 am iPad prüfen (Heiko):** Bäume im Wind, Autos, Felsen/Holzzäune, Grasstreifen, Wellen am Olbersdorfer See und an Teichen, Feldtraktor (nur an Äckern, z. B. Richtung Hirschfelde), Hunde/Menschen in Dörfern (Umgebinde-Dörfer). FPS Zittau Mittel gegen `?`-Schalter alt (`window.OLD_ZGINSEL=1`). **Danach laut Heiko (08.12. 13:29) dieselben Neuerungen in die übrigen Welten** (Dolomiten, Elbsandstein, Hügel/Pass), je Welt eigene Version; Ladeumbau Zittau läuft parallel (Heiko 08.12. 14:38: Übertragung nach Zittau zuerst, dann Umbau).
0. **Ladeumbau Zittau (Thread „Weltstart Zittau messen und Nachladen planen“, Plan `docs/STREAMING_PLAN.md` + Claude Doc mit Reiter „Oberlausitz und Deutschland“).** Heiko 08.12.: alles zusammenhängend, Region für Region (Ziel Oberlausitz + Liberec/Ještěd, langfristig Deutschland), Zittau-Umbau gleich skalierbar anlegen. Schritt 1 = 0.136.0, Schritt 2 = 0.137.0 (Netz vorberechnet, −1,8 s; mehr ging nicht offline, weil Treppen- und Wegpunkt-Höhen am Gelände hängen). Nächste Schritte je eigene Version mit Schalter alt/neu: Routing als Typed Arrays (−20 MB), evtl. Flusslinien `zfInit` vorberechnen (0,37 s), dann global → Kachel (Ring-Gebäude/Wahrzeichen, Treppen, Kreuzungen, Straßen-Netze, Parkautos, Nebenstraßen-Index `SIDE_IDX`/`WAYS_H` 79 MB), dann `zittau.js` erst bei Wahl. Danach Vorbereitung Erweiterung (UTM, R2, Netzstufen befahrbar/sichtbar, Haus-Baukasten) und Etappen Löbau/Görlitz → Liberec/Ještěd → Norden. In neuen Gebieten nur Straßen von Ort zu Ort befahrbar (Heiko 08.12.).

0. 0.129.1 (Heiko 08.12.: Menükarten alle gezeichnet wie Zittau, „mit Höhenprofil“): `tests/twmap_snip.js` zeichnet jetzt Flächen (Wiese/Wald/Wasser wie die alte Zittau-Kachel, Graph-Welten über `gnLC`/`gnForest`, sonst `landUse`/`terrainH`) + Schummerung aus `gdemH`/`terrainH` (Formelwelten 2× geglättet, sonst Streifen) für alle 6 Welten, auch Zittau (Bild statt live, Zahlen bleiben live). Kein Satellit mehr. Bei Weltänderungen Kacheln neu erzeugen (Weg siehe 0.128.1). Heikos iPad-Urteil offen.
0. 0.128.1 am iPad: Weltkacheln im Menü (jede Welt eigene Karte), in Sonneninsel/Elbsandstein auf die Minikarte tippen (Karte der Welt statt Zittau). 
0. 0.125.0 am iPad (Bluefy, Zittau): Startpunkt wählen mit Rennrad/Gravel/MTB, mit zwei Fingern zoomen (flüssig?), auf einem Weg starten (Startrunde sinnvoll?). Gravel: werden beim Fahren jetzt die richtigen Wege angeboten, fehlt etwas Fahrbares (Ort melden)? Stellschraube `okG` in `gnRG`.

Hinweis 0.122.0: FPS-Vergleiche „gegen Schalter alt“ gehen für die Sonneninsel-Neuerungen nur noch per URL/Konsole (`window.OLD_*`, siehe 0.122.0), nicht mehr im Menü.

0. **Runden je Welt (Thread „Feste und zufällige Runden je Welt anbieten“) abgeschlossen mit 0.128.0.** Offen nur Heikos iPad-Urteil zu 0.124/0.126/0.127/0.128: Runden fahren, Abbiegen/Verlassen verständlich, Runden sinnvoll (Ort melden, sonst Wegpunkte `w` in `RD_DEF.zittau` anpassen), Zufallsrunde schnell genug? Kreuzungsanzeige zeigt bei Zittau-Runden weiter jede Kreuzung mit Wahl (Plan vorgewählt), evtl. ausdünnen. Mehr Dolomiten-/Elbsandstein-Runden nur mit erweitertem Straßennetz (eigene Version auf Heikos Wunsch).
0. 0.121.0/0.123.0 am iPad (Sonneninsel, Mittel): an den Villen vorbeifahren und anhalten: Menschen glaubwürdig (Ort, Gehen, Größe)? Hunderassen (Größe, Gang, Fell), Bellruck im Takt des Tons? Spitz-Jagd (kommt bei ca. jeder 5.–10. Vorbeifahrt an Villa 3) zu oft/selten, zu lang, erschreckt er? FPS an den Villengruppen (`window.OLD_VLB=1` zum Vergleich). Stellschrauben `VLB_GLB` (rt/k), `jL`/`VLB.jc` in `vlbDog`. Stellschrauben in `vlbPlan` (Anteile 0,34/0,5), `vlbOut` (0,62 draußen), Maxima in `vlbStep`.
0. 0.119.0 am iPad (Sonneninsel): Feldtraktor ansehen/anhören (Feld liegt ca. 25–45 m neben der Runde, Lage je Sitzung zufällig): Modell, Egge, Furchenstreifen, Wenden, Staub, Klang aus der richtigen Richtung, Lautstärke? Stellschrauben `FTR` (W Bahnbreite, v/vT Tempo), Farbe `ftrMats`, Klang `ftrAudio` (11/(d+5), Tiefpass). Danach evtl. andere Welten (huegel, elbe, zittau haben auch `tractor` im `PROP_PLAN`).
0. 0.115.1 am iPad (Sonneninsel): Motorräder (selten, ca. alle 1–2 min ein seltenes Fahrzeug) sitzen Fahrer glaubwürdig, Größe passt? Andere Welten haben die alten Modelle mit Fahrer.
0. 0.113.0 am iPad (Sonneninsel, Mittel): Stämme/Äste von nah ansehen: Rinde zu dunkel/hell, Relief sichtbar, Äste knorrig genug oder zu wild? FPS im Wald gleich? Stellschrauben in `ezRed` (Block `KN`) und `ezBarkN` (normalScale, Tönung). Danach evtl. andere Welten.
0. 0.112.0 am iPad (Sonneninsel, Mittel): Autos von nah ansehen (anhalten, vorbeifahren lassen): Formen, Lack, Scheiben, Radkästen glaubwürdig? FPS/Ruckler beim Start gleich? Einzelne Modelle, die nicht gefallen, nennen lassen (Ersatz je ca. 10 Credits). Erst nach Heikos Urteil auf andere Welten übertragen (`carsNew`).
0. 0.111.0 am iPad (Sonneninsel, Mittel): Runde fahren, die 13 Villen ansehen (Gruppen bei km 0,27–0,32, 0,58–0,67, 1,34–1,41, 1,90–1,94): passt der Stil zur Insel, Farben zu hell/zu bunt, Gärten/Zäune/Zufahrten glaubwürdig, fehlen die alten Hofhäuser oder Tiere? FPS an den Gruppen gegen Schalter „Häuser Sonneninsel: alt“. Stellschrauben: Farben in `VL` (RB_GEO-Block 0.111.0), Abstand/Dichte `nS` und Gruppen in `vlaPlan`, Gartengröße `dims` (W/D), Zauntyp `st`.
0. 0.110.0 am iPad (Sonneninsel, Mittel): Bäume im Wind zu stark/zu schwach, FPS gleich? Stellschrauben `ezWT` (a1/a2) und Wetterstufen bei `WIND.k`. Danach evtl. andere Welten.
0. 0.105.0 am iPad (Elbsandstein, Dolomiten Cortina, Mittel): Laubbäume/Sträucher glaubwürdig, FPS wie vorher? Hecken haben weiter den alten Strauch (`_bushA`), EZ-Laub dort wäre eigene Version.
0. 0.104.0 am iPad (Sonneninsel, Mittel): Felsen neben der Runde von nah ansehen: glaubwürdig, zu dunkel/hell, zu viel/zu wenig Moos, zu klein/groß? FPS und Ruckler wie vorher? Danach Entscheidung, ob Elbsandstein/Hügelland (`fels_2`) und Zittau-Felsen (OSM, `gtRockList`) dasselbe Verfahren bekommen. Stellschrauben: Farben/Moos in `FLS_ART`, Größe `s=0.85+…` in `flsPlace`, Nahgrenze `FLS.near`.
0. 0.103.0 am iPad (Sonneninsel, Mittel): Autos von nah ansehen (an der Straße anhalten): Lack/Scheiben/Felgen glaubwürdig, zu blass oder zu glänzend? FPS mit vielen Autos nah gegen Schalter „Autos Sonneninsel: alt“? Danach auf alle Welten (`lackOn`: Weltprüfung raus). Formen: bei Wunsch einzelne Modelle neu erzeugen (Higgsfield/Tripo, 9 Credits je Modell).
0. 0.102.0/0.120.0 am iPad (Sonneninsel, Mittel): See jetzt groß genug? Steinufer, Strand, Angler (sitzt am Steinufer nahe der Brücke, ca. 35 m neben der Straße) glaubwürdig, FPS am See? Über die Seebrücke bei km 0,45 fahren, bei Sonne, Regen und Gewitter (oder echtem Wetter): Wellen glaubwürdig, zu stark/zu schwach, Schaum, Wasserfarbe, Brücke (Geländer, Pfeiler), FPS am See gegen vorher? Stellschrauben: Stärken je Wetter in `seeStep`, Wellen `SEE_WV` (Winkel, Länge, Steilheit), Höhe `amp` (0,62) und Farben in `seeWaterMat`, Seegröße `B`/`A0` in `seePlan`. Danach Entscheidung: Meer der Sonneninsel/Elbsandstein-Elbe ebenfalls mit Gerstner-Wellen? (Flüsse nicht, die brauchen Strömung.)
0. 0.101.0 abgenommen: Heiko 07.12. 22:25 am iPad Eichgraben → Lückendorf (viel Wald) „sehr flüssig“, gefällt ihm.
0. 0.116.0/0.115.0 am iPad (Sonneninsel, Mittel): Grasstreifen jetzt als Band 115 m voraus sichtbar, keine Büschel abseits auf der Wiese? Nur noch ca. 2 m Randstreifen (Fluffy-Gras, Büschel, Blumen im Wind), Wiese dahinter ohne dunkle Flecken, Streifen 100 m voraus sichtbar ohne Aufpoppen? FPS wie vorher? Blumen in Zittau/Dolomiten nicht zu wacklig (0.114.0)?
0. 0.108.0 am iPad (Sonneninsel, Mittel): an einem Weidezaun anhalten (z. B. km 2,1 rechts am Haus): Holz glaubwürdig, zu hell/zu grau/zu fleckig, Pfähle und Latten passend, Wechsel nah/fern (38 m) sichtbar? FPS gegen Schalter „Holzzäune Sonneninsel: alt“? Danach Entscheidung: andere Welten (Weidezäune über `plan.fence`: nur Weltprüfung in `hzOn` raus), Gartenzäune und Zittau-OSM-Holzzäune mit demselben Holzbild. Stellschrauben: Farben in `hzTex` (`cr/cg/cb`, Grau-Anteil `w`), Tönung in `hzPost`/`hzRail` (`b`), Nahgrenze `HZ.near`.
0. 0.107.0 am iPad: Rad von der Antriebsseite ansehen (Kamera seitlich/hinten): Schaltwerk und Umwerfer glaubwürdig, zu hell/zu dunkel, zu klein? Stellschrauben: Farben `M.swDark`/`M.swSilv`, Maße `B`/`T`/`Q`/`CP` (Schaltwerk) und `cage(...)` (Leitblech) im Block `0.107.0` in `bikeDrive`.
0. 0.99.0 am iPad (Sonneninsel): Sträucher glaubwürdig, zu dicht/zu dunkel, FPS?
0. 0.98.0 am iPad (Zittau): Kreuzungen mit Pfeilen fahren (z. B. Görlitzer/Leipziger Straße, Neusalzaer Straße, Äußere Weberstraße, Südstraße/Reitbahnstraße): wechselt der Fahrer rechtzeitig auf die Spur mit dem passenden Pfeil, auch bei „Links“ gewählt? Zu früh/zu spät? Autos ebenso? Kreuzung ohne Pfeile in OSM bleibt rechts (Ort melden, dann fehlt dort meist turn:lanes in OSM). Stellschrauben: Beginn `st` (50–160 m) in `lnTL`, Winkelgrenze 40 in `lnTLPick`, Versatz −0,25 in `lnPos`.
0. 0.97.0 am iPad (Zittau, Hauptstraße mit Einmündungen, z. B. Görlitzer/Äußere Oybiner Straße, Dörfer an der B96): warten Autos aus Nebenstraßen jetzt auf dich, halten sie an der richtigen Stelle (nicht zu weit hinten), warten sie zu lange/zu oft? Stoppschilder: halten Autos kurz? Offen: der Fahrer selbst wartet nur auf Autos von höherrangigen Straßen (kein rechts vor links für den Fahrer); Netzautos untereinander weiter nur „wer zuerst da ist“; Linksabbieger an Ampeln warten nicht auf Gegenverkehr.
0. 0.96.0: Heiko 07.12. 21:05 „sehen echt super aus“, am iPad kein Ruckeln. Zittau folgt mit 0.101.0, Elbsandstein offen. Stellschrauben in `ezRed` (Kartenzahl/-größe, Abschnitte), Farbe in `ezLeafM` (Faktor 1,2/1,12/1,02) und Tönung je Art im `Object.assign(TYPES,…)`.
0. 0.95.0/0.95.1 am iPad (Zittau, Mittel, Wiesen neben der Straße): Muster weg? Zonen zu stark/zu schwach, zu gelb? (Farben/Schwellen im Block `0.95.1` nach `gpt`) FPS unverändert? Stellschrauben: Filterradius `r` in `grassHP` (größer = mehr Fotostruktur), Fleckenstärke in `gpt`, Biegung `gpw` (0,9), Wellenstärke `kA` (0,4).
0. 0.94.1 am iPad (Zittau, Chrome/Bluefy): dieselbe Stelle wie auf den Screenshots fahren, enden Seitenstraßen jetzt von weitem und nah gleich am Rand? Ist die dunklere Kreuzungsfläche gegen helle Wohnstraßen störend (dann Farbe der Fläche an das Band angleichen)?
0. 0.88.0 am iPad (Zittau, Görlitzer Straße → Leipziger Straße → Weinauallee): Klinikum und Schule wiedererkennbar (Haus 1, Mauer mit Klinkerpfeilern, Einfahrt mit Pförtnerhaus, Haus 3/4 an der Weinauallee, Schule mit Dachreiter)? Steht etwas falsch oder zu nah an der Straße? FPS dort (+102.000 Dreiecke).
0. 0.90.0 am iPad (Zittau, Weinauallee vom Lutherplatz bis Weinauring, beide Fahrbahnen): Villen wiedererkennbar (Farben, Türme, Giebel, Gauben)? Einfriedungen, Gehwege, Parkstreifen, Linden passend? Welches Haus zuerst nachbessern? FPS dort (+94.000 Dreiecke).
0. 0.93.0 am iPad (Dolomiten, Mittel): Bäche nahe der Straße (z. B. Fluss bei x 3360/z −2976, Wildbach bei x 2548/z −2433): fließt alles bergab, Becken und Stufen glaubwürdig, zu viel/zu wenig Schaum und Gischt, Steine zu oft/zu selten? FPS an Bächen gegen vorher, Ruckler beim Nachladen der Deko?
0. 0.87.0 am iPad (Zittau, Mittel): Mandau in Mittelherwigsdorf (Wehr bei x 479/z −7841), Hainewalde/Großschönau (Steine), Neiße (Sohlrampen): fließt alles in eine Richtung, Wehre glaubwürdig, Steine/Büsche/Rutschungen zu oft/zu selten, Wasser zu grau/zu unruhig? FPS am Fluss gegen vorher.

0. Dolomiten-Orte (Thread „Dolomiten-Orte originalgetreu bauen“, abgeschlossen mit 0.94.0): 0.85.0 Gebäude, 0.91.0 Cortina + OSM-Objekte, 0.92.0 Ossario + Lagazuoi, 0.94.0 Dörfer. Liste der Orte mit Status in docs/DOLOMITEN_ORTE.md. Nicht eigens gebaut: Ciasa de ra Regoles, Kirchen/Türme ohne OSM-Eintrag haben Höhe nach Regel. Am iPad: FPS in Cortina und Dörfern, Kirchen/Campanili glaubwürdig?

0. Nächste Version (OSM-Abgleich Teil 2): Wegbeläge und Radwege. Stand OSM 07.12.: Wohnstraßen 163 km ohne Belag (157 km Asphalt, 12 km „paved“, 9 km Kopfsteinpflaster), Zufahrten 158 km ohne Belag; Radwege 27,5 km Weg mit Radfreigabe, 1,8 km eigene Radwege, ca. 8 km Radstreifen (cycleway:lane). Idee: Kopfsteinpflaster/Pflaster als Belag auf Straßen (auch Rollwiderstand), Radstreifen als Markierung, side2.bin um „Belag geschätzt“ ergänzen. Teil 3: fehlende/erfundene Gebäude (33.085 OSM-Gebäude gegen Spiel). Klein offen: Bäcker/ALDI an der Schillerstraße, Flügelwände der Stahlbrücke schräg.
0. 0.84.0 am iPad (Zittau, Ring und Netz): blinken Autos vor dem Abbiegen auf der richtigen Seite, im Kreisel nur beim Ausfahren rechts? Sitzen Scheinwerfer, Rücklichter und Blinker bei allen Typen (auch Polizei, Traktor, Bus, Motorräder) auf der Karosserie? Abweichung mit Fahrzeugtyp melden.
0. 0.86.0 + 0.89.0 am iPad (Zittau): ADAC-Kreuzung Rosa-Luxemburg-/Hammerschmiedtstraße und Görlitzer Straße fahren: Spuren, Pfeile, Sperrflächen glaubwürdig, Backsteinhaus/Fachwerkhaus/Halle und Bullig-Haus wiedererkennbar? FPS dort?
0. 0.83.0 am iPad (Zittau): Görlitzer Straße vom Lutherplatz bis zur Leipziger Straße und Brückenstraße/Hammerschmiedtstraße: Ampeln an der richtigen Stelle, Haltelinien, Ausleger, halten bei Rot? Fehlt noch eine echte Ampel (Ort melden): dann fehlt sie meist auch in OSM, Liste `docs/AMPELN.md`. FPS unverändert?
0. 0.82.0 am iPad (Zittau): Westpark-Stadion (Start am Westpark), Sportanlage Zittau-Süd, Weinau und ein großer Parkplatz (Kaufpark Mittelherwigsdorf): Beläge und Linien glaubwürdig, Tennis als Sandplatz richtig? Linien flimmern? FPS dort?
0. 0.81.0 am iPad (Zittau, Schillerstraße vom Bahnhof Richtung Leipziger Straße): Stahlbrücke und Bogenbrücke wiedererkennbar (Höhe, Farben, Geländer)? Fährt die Schmalspurbahn glaubwürdig über die Brücke?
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

000000000000000. 0.45.0–0.45.2 am iPad (Zittau, Mittel, Bluefy): Blitzer Töpferberg (Säule sichtbar und an der richtigen Stelle? Heiko kennt den echten Standort), Fenster und Polizei, Trainingsmodus, Verkehrsdichte Kernstadt und FPS dort. Ring fahren (kein Gegenverkehr, Autos auch links), Ottokarplatz und andere Ampelkreuzungen ansehen (Masten rechts/links/Ausleger, Lampen hell genug?, Haltelinien), bei Rot halten und bei Grün anfahren, Querverkehr glaubwürdig?, FPS/CPU in Zittau Mitte mit vorher (9–13 ms) vergleichen. Fehlende Ampeln erledigt mit 0.83.0 (28 Anlagen). Mögliche Folgen: Fußgänger an Überwegen, Linksabbieger/Pfeile, Ring-Markierung als Einbahn (Leitlinie statt Mittellinie).
