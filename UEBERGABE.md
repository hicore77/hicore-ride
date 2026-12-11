# Hicore Ride: Übergabe (aktueller Stand)

Stand: 11.12.2026. Online (main): **0.214.0** (Normalspurgleis Zittau nicht mehr unter dem Gelände) auf **0.213.0** (Fensterlicht Erker/Eckräume, mehr Weihnachtslichter) auf **0.212.0** (Fensterlicht nachts Sonneninsel). Ältere Versionen: `docs/ARCHIV.md`.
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
- Nie automatisch nachkaufen. Higgsfield (seit 27.11. Ultra, 3.000 Credits/Monat): bis 100 Credits je Aufgabe ohne Rückfrage, danach immer Verbrauch und Restguthaben nennen; darüber erst Kosten nennen und fragen. Stand 09.12. ca. 23:30 MEZ: 741 Credits (0.175.0 Wildwechsel 29,25).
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
W=dolo IPAD=1 GFX=0.7 QS='&ktx=uastc&gter=2' node tbauprof.js; node tbauzeit.js; node tgnnear.js; node thuelle.js; node thuelle_bau.js   # 0.195.0 thuelle_bau = Hülle Dolomiten neu vorberechnen; Weltaufbau: CPU-Profil je Funktion, Zeit „Welt bauen“, gnNear neu gegen alt, gemerkte Geländehülle bitgleich
W=zittau node tbauc.js; SEQ=o,n,n,o NOCHK=1 W=zittau node tbauc.js   # 0.204.0 gemerkte Bauteile (BAUC): bitgleich mit BAUC_CHECK, Zeiten alt/neu
OUT=/tmp/c.jpg node tculv.js; N=4 OUT=/tmp/b.jpg node tbalk.js   # 0.208.0 Kastendurchlässe Dolomiten (Zahlen + Bilder je Querung), Balkone aus der Nähe
W=dolo IPAD=1 GFX=0.7 node tvorlauf.js   # was kommt in den ersten 40 Bildern der Fahrt neu dazu (Kacheln, Objekte, Geometrien); PRE='window.OLD_PREROLL=1' = ohne Vorlauf (0.65.1)
W=dolo STACK=200 IPAD=1 GFX=0.7 QS='&ktx=uastc&gter=2' node tstack.js; node tgfxerr.js   # Stapeltiefe beim Zeichnen mit kleinem JS-Stapel (W0=insel: vorher andere Welt) / Zeichenfehler-Notiz (0.64.1)
OUT=ordner node tzaun.js; OUT=ordner TAG=alt PRE='window.OLD_HZ=1' node tzaun.js   # 0.108.0 Holzzäune Sonneninsel: Felder, Dreiecke, größte Lücke zwischen Feld und Pfahl (0), Speicher, Bildzeit, Bilder nah/Straße/weit/Pfahl
I0=0 I1=49 SIDE=1 OUT=ordner node tn50.js; PRE="window.__W='insel'" N=1 node tfz72mem.js   # 0.112.0 neue Automodelle (Radkästen 0.117.0): Bild je Typ vorn/hinten/seitlich (VW/VH Größe, LI=0 Lichter aus); Vorrat/Dreiecke/Texturen je Welt
RD=g_breite B=gravel node tmenuh.js; PRE='window.OLD_WAYYFIX=1' node tmenuh.js   # 0.129.2 Weghöhen nach Menü-Zugriff: Runde + alle Wegkanten gegen das Gelände (Grenze 5 m), muss OK ausgeben
AT='[-1957,-4694]' node sitzung.js; cp thike_snip.js /tmp/sess/in/h.js   # 0.130.1 Wanderer weichen aus: alt gegen neu (Abstand, m/s seitlich, Drehrate, Zeitreihe); vorher cp -r webgpu-spiel/figuren quelle/gpu/
W=insel node sitzung.js; cp trd_snip.js /tmp/sess/in/r.js; OUT=bild.png node trdbild.js   # 0.124.0 Runden Sonneninsel: je Runde 2 Umläufe simuliert (Sprünge, Kreuzungen, Plan), Verlassen-Fälle; Bild der Rundenauswahl. Schnipsel erst nach BEREIT kopieren
W=insel node sitzung.js; cp tww_snip.js /tmp/sess/in/w.js   # 0.175.0 Wildwechsel Sonneninsel: Waldstellen der Runde, je Art eine Querung ohne Zeichnen (kleinster Abstand Fahrer–Tier); Bilder mit PRE-Variablen im Schnipsel WW_SHOT='reh'|'sau'|'fuchs', WW_SHT (s), WW_BACK (m), WW_TOP=1; alt PRE='window.OLD_WILD=1'
node truderlogik.js; OUT=/tmp/rud CAMS=0,1,5 WAIT=8 node trudern.js   # 0.176.0 Ruderwelt: PM5/FTMS-Pakete, Ziel/Zwischenzeiten/Wenden; Bilder je Kamera (?sim=1)
OUT=/tmp/rp VIEW=seite,vorn PH=0,0.3,0.55 node truderpose.js   # Ruderer-Pose je Schlagphase
TS=0.15 CAM='[0.5,1.5,5.2,0.3,0.25,1.8,45]' node tspritz.js; node tzusch.js; V='[[0,2,0,300,20,140,55]]' Q='&wx=bedeckt' node tblick.js   # 0.183.0 Spritzer (Zeitlupe), Zuschauer, Ansichten/Wetter
W=insel node sitzung.js; cp tvlb_snip.js /tmp/sess/in/a.js   # 0.121.0/0.123.0 (VLB.st.rassen; tvlb_jagd_snip.js spielt eine Spitz-Jagd ohne Zeichnen durch) Leben an den Villen: Hund/Mensch je Grundstück, aktive Modelle, Bellen-Zuordnung (AMB.houses v); vlbOut=()=>true im Schnipsel zeigt alle Menschen
W=insel node sitzung.js; cp tsee_snip.js /tmp/sess/in/x.js   # 0.102.0 See Sonneninsel: Lage/Größe, Dreiecke, Modus, Wellenstärke, nichts hängt unter der Brücke (vorhang 0); Bilder über window._camFix, window.SEE_A=0..1 setzt die Wellenstärke; alt PRE="localStorage.setItem('hicoreRide.see','alt')", ohne See PRE='window.OLD_SEE=1'
W=zittau node tbauteile.js; W=zittau node sitzung.js; cp tspeicher_snip.js /tmp/sess/in/s.js; cp tdaten_snip.js /tmp/sess/in/d.js   # 08.12.: Weltaufbau je Bauteil ohne Überschneidung + JS-Heap Menü/Fahrt; Geometrie je Gruppe/Entfernung; CPU-Daten je globalem Objekt (Plan docs/STREAMING_PLAN.md)
W=zittau node sitzung.js; cp tzk_snip.js /tmp/sess/in/z.js; cp tzkfahrt_snip.js /tmp/sess/in/f.js; cp trbkeys_snip.js /tmp/sess/in/r.js   # 0.141.0 Kacheln: alle Kacheln = Gesamtbau (Prüfsummen), Kamerafahrt (Abstand beim Erscheinen, längstes Stück), Bauplatz-Tabelle RB_KEYS neu
W=zittau AFTER=tnetpre_snip.js node tstartprobe.js; PRE='window.OLD_NETPRE=1;window.OLD_ZWGROW=1' W=zittau AFTER=tnetpre_snip.js node tstartprobe.js   # 0.137.0: 25 Prüfsummen (ZW, Wegenetz, Split, Wurzeln, Adjazenz, Wegpunkte, Treppen, SIDE_IDX, WAYS_H, Kreuzungsflächen), müssen gleich sein; Feld pre = „eingesetzt (side, rg)“
node tnetpre_bau.js   # 0.137.0: quelle/zg2/netpre.bin neu erzeugen (echter Weltstart Zittau mit window.NETPRE_REC=1), danach build_gpu.py. Nötig nach jeder Änderung an Funktionen in NETPRE.FN oder an Zittau-Daten
W=zittau AFTER=tschritt1_snip.js node tstartprobe.js   # 0.136.0 Ladeumbau: Prüfsummen Gewässer/Gelände/zsRoad/Wegpunkte/Seen + LOADT + Heap; alt/neu per PRE vergleichen, müssen gleich sein
OUT=ordner NR=2 node tgfxinsel.js; TESTFMT=1 node tgfxinsel.js; W=zittau node tgfxreload.js   # 0.138.0 Grafik-Neustart Sonneninsel (Texturen x/y im Protokoll, TESTFMT = Formatwechsel nachstellen), Handybild + Seite neu laden mit Fortsetzung
W=insel node sitzung.js; cp tseg_snip.js /tmp/sess/in/s.js   # 0.139.0 Wertungen nur am Stück: je Runde Starts/Ziele/Abbrüche/Hinweise, Fehlfälle mitten hinein/umdrehen/ganz (Schnipsel erst nach BEREIT kopieren); alt PRE='window.OLD_SEGPOS=1'
ROOT=/tmp/site PORT=8766 node tswserver.js &   W=dolo node tsw.js   # 0.192.0 Dauer-Cache: 3 Starts mit einem Browserprofil gegen Pages-Nachbau (ETag, max-age); /tmp/site/webgpu-spiel = Kopie von quelle/gpu (index, sw.js, data, props) + webgpu-spiel/figuren
W=insel node tlade.js        # Ladeprotokoll: Dateien/MB je Phase (Menü/Start/Fahrt), PRE='window.SHOW_ADMIN=1' zeigt den LDP-Kasten (0.61.2/0.62.0)
node tnvyld.js; PRE='window.OLD_NVYLD=1' node tnvyld.js   # 0.97.0: Netzautos achten Vorfahrt des Fahrers (Auto im Knoten mit Fahrer, hält vor Linie, Zeichen-Zuordnung)
node tvorfahrt.js; node tfahrt68.js; node tschild.js; node teier.js; OUT=… node tautos.js   # 0.68.0: Vorfahrt achten (PRE='window.OLD_YIELD=1' = alt), Menü/Abfragen/Wenden/Testfahrt mit echter Bildschleife, Schilder auf Fahrbahn/Kreuzung (ganze Karte), Eiern nach dem Überholen, Bild aller Autotypen und Farben
OUT=ordner [RAY=1] [LAGEN='[["bedeckt","wolken",0.6,0.3]]'] CAMH=25 node twk.js   # 0.153.0 Wolkenhimmel Sonneninsel: Zeitraffer je Wetter + Bild je Lage (nur 2 Bilder je Lauf, sonst Geräteverlust in SwiftShader); alt PRE='window.OLD_WK=1'
W=zittau OUT=bild.jpg OCC=1 node tcld.js; W=insel WXS='[["mittag","sonne"],["nachm","regen"]]' node tcld.js   # 0.70.0 Wolken: Statistik Sonne verdeckt (2 h Zeitraffer ohne Zeichnen), Wetterarten, Bilder; PRE='window.OLD_CLDMOVE=1' = alt
W=dolo AT='[3370,-2980]' node sitzung.js; cp tdl88_snip.js /tmp/sess/in/x.js   # 0.93.0 Dolomiten-Bäche: Spiegel je Bach, Stufen, Hindernisse an Straßen, Deko-Dreiecke; alt PRE='window.OLD_DL88=1'
AT='[1629,-7474]' node sitzung.js; cp tfluss84_snip.js /tmp/sess/in/x.js   # 0.87.0 Flüsse: Richtung/Spiegel/Mündungen/Wehre/Hindernisse je Linie; alt PRE='window.OLD_ZF84=1'
OUT=ordner AT='[1629,-7474]' VIEWS=fluss,bruecke,bach,oben,teich node tfluss.js   # 0.71.0 Flüsse/Bäche/Teiche: Zahlen, Wege über Fluss ohne Brücke, Bauzeit je Zelle, Bilder; PRE='window.OLD_ZGFLUSS=1' = ohne
W=insel SIM=300 node traser.js; W=zittau PRE='window.__ST=0.55' SIM=700 node traser.js   # 0.147.0/0.151.0 Raser + Überholen (ovN, oppMin, riderHit): je Raser Höchsttempo, Tempo beim Vorbeiziehen, Seitenabstand, Gegenverkehr nah, Kollisionen, Rotfahrten (window.__TRAIL=1 Verlauf; alt PRE='window.OLD_RASER=1')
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
OUT=/tmp/rg.json node trgsch.js; WHAT=ort NEAR='[-14924,-43187]' OUT=/tmp/b node trgschbild.js   # 0.209.0 Ampeln/Schilder Region: Zahlen + Listen, Kontrollbild (amp/tw/ort/blau/vz)
OUT=/tmp/zt.json node trgzt.js   # 0.210.0 Abbiegespuren Region: Wege am Netz, Pfeile, Einordnen je Zufahrt (ZG=1 Zittau)
TOD=nacht K=1 OUT=/tmp/fl node tfenster.js; TOD=abend …; JZ=winter PRE='window.XMAS_FORCE=1' …   # 0.212.0 Fensterlicht Sonneninsel: Räume/an je Villa, Bild auf Villa K; alt PRE='window.OLD_FL=1'
node trgobj.js; WHAT=park NEAR='[-4550,-26700]' OUT=/tmp/o node trgobj.js   # 0.211.0 Region-Objekte: Zahlen Löbau (RGO.st, ZO-Zellen, Laternen, Heap), Bilder park/halt/tank/zaun/leit/nacht (ANG Blickwinkel)
```
- Alle Cloud-Tests laufen mit `?gl=1` (WebGL 2, Software-Rendering, 10–25 min je Lauf, im Hintergrund starten). Echtes WebGPU nur auf Hicores iPad.
- Im Cloud-Container ließ sich am 24.11. kein eigener `python3 -m http.server` starten (vom Auto-Modus abgelehnt). Deshalb `tests/serve.js`: Playwright liefert die Dateien über `page.route` direkt aus. Umgestellt sind terr2, tturn, tjump, tjun sowie die neuen tperf, tcar, ttree, tkreuz; ältere Tests lassen sich genauso umstellen.
- Blockiert aus der Cloud: github.io, Open-Meteo, Poly Haven, Overpass. Weg dorthin: Higgsfield-Sandbox (`sandbox_exec`).

**Veröffentlichen**
```bash
# Nur wenn Netz-Code (NETPRE.FN: rgBuildWays, gtSideIdx, gnNear, mk85J, jpBuild, waysLayer, gnLC, gnRG …) oder Zittau-Daten geändert: cd quelle/tests && node tnetpre_bau.js && cd .. && python3 build_gpu.py
# 0.195.0 Geländehülle Dolomiten: wenn Gelände-/Netzfunktionen geändert (Schlüssel BAUPRE.key über dlHull/terrainH/dlRockD/gnData/gdemH transitiv): cd quelle/tests && node thuelle_bau.js (baut danach selbst). Ohne neue Datei rechnet das Spiel live und merkt sie sich.
# 0.208.0 Nach region_rad.py-Neulauf: python3 quelle/werkzeuge/rad_anschluss.py (5 Radweg-Anschlüsse), danach tnetpre_bau.js + build
cp quelle/gpu/index.html webgpu-spiel/
rm -rf webgpu-spiel/data webgpu-spiel/props && cp -r quelle/gpu/data quelle/gpu/props webgpu-spiel/
rm -rf webgpu-spiel/rudern && cp -r quelle/gpu/rudern webgpu-spiel/   # 0.176.0 Ruderwelt (Quelle quelle/rudern/)
cp quelle/gpu/sw.js webgpu-spiel/   # 0.192.0 Service Worker (Dauer-Cache); nur nötig, wenn sw.js geändert wurde
# Version in src.html ("Version 0.x.y Beta"), Bilder nach vorschau/ + Eintrag oben in vorschau/index.html
# commit + push auf main; Pages aktualisiert sich nach 1–2 Minuten
```

## 5. Aktueller Stand

**Letzte Versionen**

| Version | Inhalt |
|---|---|
| **0.214.0** | **Normalspurgleis Zittau nicht mehr unter dem Gelände** (Heiko 11.12. 12:39: „Regionalzüge teilweise zu tief im Gleisbett“). Ursache nicht die Fahrplanzüge (Zughöhe = Schienenkopf, in Region und Zittau gemessen), sondern `ZSB.heights()`: Normalspurlinien (`g==='s'`) lagen nach Glättung/Zwillingsgleis-Angleich stellenweise bis 0,45 m unter `terrainH` (z. B. 230 m westlich Bahnhof Zittau, x 1170–1460), Schienen + Räder im Gras. Neu `ZSB.dbUp(l)` am Ende von `heights()`: Schienenkopf ≥ 0,12 m über Gelände, Anhebung läuft über 40 m aus, nicht an Brücke/Deck/Bahnübergang/Zone (`OLD_DBTIEF`). Messung `tests/tzughoehe.js` (Fahrweg gegen Gelände; ZSB-Punkte zu tief 9.297 → 200, alle < 0,4 m), `tests/tzugstrahl.js` (Strahl auf gezeichnetes Gleis), Bild `tests/tzugseite.js` (PX/PZ, ALT=1), Vorschau 724. **Offen:** 12 Einzelstellen im Regionsnetz RBN (Fahrweg 0,2–6 m unter `terrainH`, meist 1 Punkt; 60 m bei Kette 1096 nahe x 17460/z −32650, vermutlich Tunnel/Straßendamm) nicht angefasst. |
| **0.213.0** | **Fensterlicht: Erker/Eckfenster = ein Raum; mehr Weihnachtslichter** (Heiko 11.12. 12:36/12:37). Räume in `flBuild` jetzt in drei Stufen (Paare sortiert, Union mit Größengrenze): Erker/Türmchen (Flächen 20–65° zueinander, <2,6 m), Eckfenster um eine Außenecke (65–100°, <2,7 m, Prüfung `cv`: das andere Fenster liegt hinter der eigenen Fensterebene, also keine Innenecke), Reihe in derselben Fassade (<3,3 m, höchstens 3); Raum höchstens 5 Fenster. 623 Fenster → 383 Räume (63 Erker-, 93 Eck-, 84 Reihen-Verbindungen, `FL.st`). Alt `window.OLD_FLROOM`. Weihnachten (`xmasBuild`, alt `window.OLD_XMAS2`): Stern 68 % der Häuser, 82 % der Häuser 1–3 geschmückte Fenster, Tanne 30 %, Lichterkette an der Remisen-Traufe (55 %, `vlaLW(l,l.du±2,42,l.rv−0,2)`, Höhe Boden+2,72), Kette um die Haustür (40 %; Türen aus RB_GEO `door()` → `window._rbDoor` → `VLA.door`, nur Tür zur Straße). Lichter 478 → ca. 1.070 Instanzen in einem Netz. Test `tests/tfenster.js` (neu `PRE='window.__REM=1'` Kamera auf Remise, `DUMP=` Fensterliste mit Raum). Vorschau 721–723. |
| **0.212.0** | **Fensterlicht nachts Sonneninsel** (Heiko 11.12.: ab und zu Licht in verschiedenen Fenstern/Räumen, schon in der Dämmerung). Block `FL` hinter `xmasReset` (flWant/flBuild/flStep/flReset), Fenster aus `VLA.win` (RB_GEO `win()` → `window._rbWin`, jetzt auch ohne Weihnachten). Fenster gleicher Villa/Fassade/Höhe (±0,6 m) im Abstand <3,3 m = ein Raum (623 Fenster → 457 Räume). Leuchtfläche je Fenster 3 mm vor dem Glas-Mittelpunkt (zwischen Glas 0,025 und Rahmen/Sprossen 0,035/0,04, Sprossen verdecken sie), additiv, 4 Raumbilder (`flTex`: Deckenlampe, Vorhänge, Stehlampe, gedämpft) = 4 InstancedMeshes + 1 Schein (`lampTex`), zusammen 5 Zeichenaufrufe. Helligkeit `flF()` = clamp((0,8−hi)/0,4) (Abend 0,45, Nacht 1); Anteil `flShare` 0,1+0,22·f (Abend ~20 %, Nacht ~32 %), bei „Echte Tageszeit“ 1–5 Uhr ×0,4, 23/0 Uhr ×0,7, 5–8 Uhr ×0,8. Wechsel: alle 15–40 s ein Raum aus, ein anderer an, Überblendung 2 s; große Sprünge (Tageszeit gewechselt) setzen feste Reihenfolge je Raum (`r.u<p`). Weihnachtsfenster (`w.xm`, XMAS.glow) bekommen kein zweites Licht. Admin „Fensterlicht nachts Sonneninsel“ (`flSel`, hicoreRide.fl neu/alt, wirkt sofort), alt `window.OLD_FL`. Test `tests/tfenster.js` (TOD, JZ, K, PRE, OUT). Vorschau 718–720. |

**Busse: Kinder am Heckfenster sind Überraschung (Heiko 09.12. 17:20/17:21, nur manchmal):** nie in Spielertexten/Vorschau verraten. Fahrer 6,5–34 m hinter einem Bus gleicher Richtung → je Begegnung 28 % Los (`window.BUS_KIDS=1` erzwingt), 1–2 Kinder (WALK, Größe 0,6) stehen auf der Rückbank und winken dem Fahrer zu.

**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.


## 6. Nächste Schritte
0. **0.212.0/0.213.0 am iPad (Sonneninsel, abends und nachts, Mittel; Winter für Weihnachten):** Erker/Eckzimmer leuchten zusammen? Weihnachtslichter jetzt genug, nicht zu viel (Fenster, Remise, Haustür)? Licht in einzelnen Fenstern dezent genug, zu viele/zu wenige Räume, Farbe warm genug, Wechsel ruhig? FPS gegen Admin „Fensterlicht: alt“. Stellschrauben: `flShare` (Anteil), `flF` (ab wann), Farben `FL_COL`, Stärke in `flStep` (1,2/1,08/0,9, Schein 0,16). Danach auf Heikos Urteil Übertragung ins Dreiländereck: dort gibt es keine Fensterliste (Häuser aus Kacheln) → eigener Weg nötig, z. B. Fensterraster im Hausshader per Hash je Fenster.
0. **0.209.0 am iPad (Dreiländereck, Mittel):** Görlitz Innenstadt (Ampeln, auch Fußgängerampeln), Löbau/Bautzen (Wegweiser an Kreuzungen lesbar, Entfernungen plausibel), Ortseingänge sorbischer Orte (z. B. Malschwitz/Malešecy) und in Polen/Tschechien (blaue Wegweiser). Ladezeit Dreiländereck gegen 0.208.0 (Schilderbau ca. +0,5 s am iPad geschätzt), FPS in Görlitz. Fehlende Ampeln/Schilder mit Ort melden (fehlt etwas, fehlt es meist in OSM). 0.210.0: Pfeile auf Zufahrten in Görlitz/Bautzen, ordnet sich der Fahrer beim Abbiegen richtig ein? 0.211.0: Parkplätze mit Autos, Haltestellen mit Wartenden, Tankstellen und Zäune/Leitplanken in Löbau/Bautzen/Görlitz, FPS und Ladezeit gegen 0.210.0 (zittau.js +430 KB). Auftrag Dreiländereck Teil 1–4 damit erledigt; nächster Schritt mit Heiko klären.
0. **0.208.0 am iPad (Dolomiten, Mittel):** Durchlass an der Runde (z. B. Anzeige km 0,47 in Cortina): Wasser läuft sichtbar unter der Straße durch? Balkone in Cortina vor den Fenstern ok? Lärchen dichter/unregelmäßiger, FPS im Lärchenwald (Giau/Falzarego) gegen `window.OLD_LARCH2=1`.
0. **0.205.0/0.207.0 am iPad (Dreiländereck, Sommer + Sonne):** Traktoren mit Anhänger, Kutsche (außerorts), Reiter auf Wiesen/Feldrändern, Mähdrescher auf Acker voraus (kommt nur, wo echte Äcker an der Strecke liegen). Stehen Pferde/Mähdrescher glaubwürdig (nicht im Wald, auf Wegen, an Häusern)? FPS.
0. **0.204.0 am iPad:** Ladeprotokoll 2. Start: Zeile „Gemerkte Bauteile“ (wie viele eingesetzt, ms gerechnet), Welt bauen gegen 1. Start.
0. **0.202.0 am iPad (Sonneninsel Winter, abends/nachts):** Weihnachtsbeleuchtung dezent genug? Sterne zu klein? Danach Dreiländereck.
0. **0.200.0 am iPad (nachts, Mittel):** Laternen dicht genug/zu dicht? Lichtfleck/Schein zu hell? FPS in Orten. Radler bergauf ok?

0. **0.206.0 am iPad (Zittau/Dreiländereck/Görlitz):** mit „Echte Tageszeit“ oder Morgen an den Bahnhof Zittau (gegen 7:00 stehen RE2/RB65 und fahren ab), Schmalspurbahnhof Zittau (Dampfzug z. B. 9:07 Mo–Fr), Bahnübergang an einer Strecke (Schranke schließt rechtzeitig?), Görlitz Postplatz (Straßenbahn). Wirkt die Häufigkeit echt? Züge an falscher Stelle/auf falschem Gleis melden (Ort, Uhrzeit). Danach evtl. eigene Modelle je Linie (trilex, ODEG, ČD, Dampfzug-Wagen), Feiertage.
0. **0.201.0 am iPad (Dreiländereck/Zittau):** Busse jetzt selten genug? Mit „Echte Tageszeit“ oder z. B. Morgen durch Zittau fahren (Hauptverkehrszeit), auf dem Land über eine Stunde kaum ein Bus. Fahrgäste im Bus glaubwürdig (Anzahl, Figuren)?
0. **0.199.0 am iPad:** Herbstlaub (Sonneninsel Herbst) zufällig genug? Radler seltener, Leute in Vorgärten, Kleidungsfarben.
0. **0.198.0 am iPad (Dreiländereck/Hainewalde, Sonneninsel, Mittel):** Baumgruppen jetzt glaubwürdig unterschiedlich? Zu viele kleine/zu große? Obstbäume bei Häusern (zu viele/zu wenige), Früchte und Fallobst im Sommer sichtbar? Zapfen am Rand im Nadelwald erkennbar, nicht schwebend/versunken? FPS gegen `window.OLD_TGROW=1`. Stellschrauben: Anteile in `tgSize`, Obst-Anteil 0,27 in `tgFruitAt`, Zapfen 0,22/Fallobst 0,45 in `litCones`/`litFruit`.
0. **0.194.0 am iPad (Dreiländereck, Mittel):** jede Jahreszeit einmal wählen, auch Elbsandstein/Dolomiten: Laub, Winterbäume, Schnee, ziehende Schauer, neuer Wolkenhimmel (verdeckt er ferne Berge?), FPS und Ruckler gegen vorher (alt per `window.OLD_SZALL=1`, `OLD_WKALL=1`). 0.196.0: durch mehrere Dörfer fahren, wirkt jedes Dorf etwas anders, zu viel/zu wenig los (Radler!)? Nächste Version **Dreiländereck Teil 2b**: Landleben (Mähdrescher auf gnLC-Äckern, Reiter, Kutsche, Anhänger), Winterszenen WSZ in Dörfern, Wildwechsel; danach Ampeln/Verkehrsführung/Schilder/Wegweiser der Region (Overture infra).
0. **0.181.0 am iPad (Sonneninsel, Winter):** Schneemänner in Vorgärten/Wiesen mit Kindern (je Fahrt woanders), Rodelhang, Schneehaufen/Wälle, Winterkleidung der Leute, Schneefall-Tage (lange Phasen), Schnee auf dem Fahrer (Kamera wechseln, ca. 10 min Schneefall, dann Abschütteln), Rinde nur oben/windseitig weiß. FPS gegen Admin alt (`OLD_WSZ` usw.). Danach evtl. andere Welten.
0. **0.176.0 Ruderwelt mit echtem PM5 (iPad Bluefy, Heiko 10.12. nachmittags):** Kopplung (Suche Stufe 1 PM5), Züge = Ruderschläge synchron? Distanz/Tempo wie am PM5-Display? FPS Mittel/Hoch? 0.183.0: Spritzer realistisch, Ruderanzug, Wetter, Zuschauer (FPS/Speicher gegen `?altzusch=1`), Pinch-Zoom? Danach: weitere Boote/Welten (Fluss mit kleinerem Boot, großer See mit Gondel-Ruderboot), Startauswahl Hicore E-Games (Rad/Laufen/Rudern/Skilanglauf), FIT-Export/Strava fürs Rudern.
0. **0.177.0/0.174.0 am iPad (Sonneninsel):** Überholabstand jetzt passend (ca. 1 m / Autos 1,5 m), Warten bei Gegenverkehr, Radler bleiben sichtbar? 30 Figuren abwechslungsreich, keine Doppelten nebeneinander? Radlerbeine rund? Fahrer/Autos weichen Radlern/Fußgängern sichtbar aus, kein Durchfahren? Katzen ruhig im Trab? Bei Regen Schirme/Capes/Gummistiefel stimmig? FPS gegen Admin „Alltagsfiguren: alt“.
0. **0.172.2/0.185.0 am iPad (alle Welten):** keine grünen Kugelbüsche mit bunten Kugeln mehr (Straßenrand, Wiesen)? Klee am Straßenrand nicht mehr eiförmig? Villen-Vorgärten Sonneninsel: gefallen die Blühsträucher (Farben, Größe, Anzahl)? Ggf. auf Zittau-Villen übertragen.
0. **0.169.0 am iPad:** Sonneninsel Herbst und Winter wählen, Fahrer von der Seite/hinten ansehen (Kamera wechseln): Arm-/Beinlinge und Jacke glaubwürdig, zu grau/zu schwarz, Bund/Kragen sauber? Bots ebenso. 0.171.0: bei Regen (Wetter Regen oder Herbst-Schauer) gut 1 min warten, Griff in die Tasche und Anziehen ansehen, nach dem Regen Ausziehen. Stellschrauben: Farben `warm`/`jc` in `KLEID.setup`, Temperaturgrenzen in `KLEID.want`.
0. **0.168.0 am iPad (Sonneninsel, Mittel):** an den Villen und am Bankett vorbeifahren und anhalten: wirken Fegen, Gartenarbeit, Biotonne, Ballspiel, Schaukel, Haltestellen-Grüppchen natürlich? Schaut niemand mehr dauernd her? Spaziergänger/Omi/Pärchen/Familie/Radler/Katzen zu oft, zu selten? FPS gegen „Alltag am Straßenrand: alt“. Danach Zittau (Schalter „alle“ ist schon da) und andere Welten. Mehr Figuren: erledigt mit 0.174.0 (30).
0. **0.166.0 am iPad (Dreiländereck, Neißetal-Runde bis St. Marienthal):** Kloster wiedererkennbar (Kirche, Kreuzkapelle, Konvent, Klosterhof mit Brunnen)? Steht etwas falsch, fehlt Wichtiges (z. B. Beamtenhaus, Mühle)? FPS am Kloster. Fotos oder Hinweise gehen in eine Folgeversion.
0. **0.165.0 am iPad (Sonneninsel, Sommer):** große Felder mit Fahrgassen glaubwürdig? Mähdrescher (60 % der Fahrten bei Sommer/Sonne), Reiter am Feldrain, Traktor mit Güllefass/Strohhänger, Kutsche bei Häusern (selten). FPS gegen „Landleben Sonneninsel: alt“. Danach: **Wildwechsel im Wald** (Reh/Wildschweinrotte/Fuchs, höchstens einmal je Fahrt, zufällige Waldstelle, Überraschung), Zittau mit echten Feldgrenzen erst nach Heikos Urteil.
0. **0.164.0 am iPad (Zittau Stadt, z. B. Linie 1 Richtung Bahnhof):** Bus hält vor dir an der Haltestelle (Warnblinker, Türen, Fahrgäste), du wartest dahinter; Optik Bus (Scheiben, Front/Heck), FPS mit Bus in der Nähe. Danach entscheiden: Busse auch im Dreiländereck (braucht Ortsstraßen im Netz), Busbuchten bauen.
0. **0.163.0/0.167.0/0.170.0 am iPad (Sonneninsel, Mittel):** jede Jahreszeit einmal wählen: Frühling (hellgrün, lichter, Blüten), Herbst (bunt, Wiese fahl, Nebel-/Regenfelder abschnittsweise), Winter (kahle Laubbäume, Schnee auf Ästen/Dächern/Feldern, Straße frei), Sommer wie bisher. FPS gegen „Jahreszeiten Sonneninsel: alt“. Stellschrauben `SZN.DAYS` (Anteile cl/fs/fn/fx), `szFx` (Verwerfen `thr`, Herbstfarben Y/O/R/B, Blüten `blK`). Zum Durchschauen: Konsole `window.SZN_DAY=1` vor Fahrtstart. Dazu 0.167.0: Felder (Sommer reif/gelb, Herbst Stoppeln und Furchen, Frühling junge Saat, Raps blüht), Herbstlaub auf der Straße und Blätterwirbel beim Fahren, im Winter kein Traktor. Stellschrauben `szLeaf` (Dichte d0, Größe), Feld-Umschlüsselung im LU-Block (`hF`-Schwellen). Übertragung auf andere Welten erst nach Heikos Urteil.
0. **0.162.0/0.164.1 am iPad (Dreiländereck):** Rennrad-Runde Berzdorfer See (ganz auf dem Seerundweg), Neißetal bis St. Marienthal, Talsperre Bautzen (auch Rennrad); Radwegweiser lesbar, neben dem Weg? Fehlende Radwege/Anschlüsse mit Ort melden. Nächste Version: **Kloster St. Marienthal als Wahrzeichen** (Heiko 09.12., Higgsfield erlaubt, Kosten vorher nennen).
0. **0.161.0 am iPad (Zittau Stadt + Land, Kopfhörer):** Auto von hinten kommen lassen: erst ab ca. 80–100 m leise, deutlich ab 40 m? Zu spät/zu leise? Aussetzer im Motorklang weg? In der Stadt keine Schmetterlinge, wenig Vögel; im Dorf an Wiesen einige. Stellschrauben `sndFall` (L 70, m), `faunaHab` (Schwellen inn 0,7 / s4 0,5, bf 8/2).
0. **0.160.0 am iPad:** große Karte rauszoomen (Städte/Kleinstädte), bei Löbau/Görlitz hineinzoomen (Dörfer, Stadtteile kursiv), Minikarte unterwegs. Zu voll/zu leer? Stellschrauben `ORTE_ST` (Schwellen je Rang). Heikos Hinweis 09.12.: Brücke in Löbau (IMG_3472, unklar ob über Bahn) gehört zum Eisenbahn-/Brückenthema.
0. **0.159.0 am iPad (Dreiländereck):** Bahnhof Löbau, Görlitz, ein Bahnübergang mit Schranke (Zug abwarten), Bahnbrücke/Einschnitt; FPS und Ruckler beim Nachladen an Bahnknoten. Nächster Schritt der Warteschlange (Heiko 09.12. 09:27): **3 Ampeln/Verkehrsführung/Schilder/Wegweiser** der Region (Overture infra: 258 Ampeln, Stop/Vorfahrt), dann 4 Parkplätze/Laternen/Haltestellen/Tankstellen/Zäune, 5 Häuser näher am Original, danach Netz-Aufteilung Grob/Fein.
0. **0.156.0 am iPad (Dreiländereck):** Görlitz Zittauer Straße ab Weinhübel stadteinwärts (rechte Fahrbahn, 2 Spuren, keine Engstelle mehr), Großhennersdorf geradeaus nach Oberseifersdorf (K 8610). 0.157.0: Straßenbahn Görlitz ansehen (Zittauer Straße, Postplatz, Demianiplatz), FPS in Görlitz-Mitte. Weiter offen aus 0.154.0: Speicher lange Fahrt am iPad. **Heikos Reihenfolge (09.12. 09:25–09:28): Dreiländereck fertig bauen, alles was Zittau hat:** ~~Straßenbahn Görlitz~~ (0.157.0) → ~~Gewässer~~ (0.158.0; am iPad: Neiße Görlitz, Berzdorfer See, Spree-Wehr Bautzen, Talsperre) → Eisenbahnnetz mit Brücken/Unterführungen → Ampeln, Verkehrsführung, Schilder, Wegweiser, Ortstafeln → Parkplätze, Laternen, Haltestellen, Tankstellen, Zäune, Leitplanken → Häuser näher am Original. Netz-Aufteilung Grobnetz/Feinnetz (Deutschland) erst danach.
0. **0.153.0/0.155.0 am iPad (Sonneninsel, Mittel):** Wolken ansehen (0.155.0: wirken Quellwolken unter Decke noch aufgeklebt?), Wetter Sonne und Wolken (Lagen wechseln alle 7–15 min von selbst; zum Durchschauen per Konsole `window.WK_LAGE='bedeckt'` usw.). Glaubwürdig, zu grau/zu hell, Schäfchen zu regelmäßig? FPS gegen „Wolken Sonneninsel: alt“. Sonnenstrahlen kommen selten und sind dezent (in der Cloud nur als warmer Schein sichtbar, Strahlenbündel am iPad ungeprüft). Stellschrauben: Lagen `WK.LG`, Auswahl `WK.POOL`, Strahlen `rays` (0,6) und `rayNext`. Erst nach Heikos Urteil auf andere Welten (`wkOn`: Weltprüfung raus; Dolomiten haben Fotohimmel).
0. **0.151.0 am iPad (Zittau außerorts, Sonneninsel):** überholen schnelle Autos Traktor/Kolonnen und dich glaubwürdig, nie mit Gegenverkehr knapp, Seitenabstand zu dir ausreichend? Stellschrauben in `ovAct`/`nvOv` (Sichtweite, Abbruchreserve 3,5 s), `rG` (Seitenabstand).
0. **0.147.0 am iPad (Zittau außerorts, Sonneninsel):** kommen zufällig alle 4–10 min Sportwagen/Rennmaschinen schnell von hinten vorbei, Tempo glaubwürdig, Seitenabstand, Klang/Doppler? Stellschrauben: `rasV` (Tempo), `rasUsed`/`rasDue` (Abstand 240–600 s), `aL` in `rasCap` (Kurven).
0. **0.146.1 am iPad (Zittau, Fernwald, jetzt Standard):** Übergang fern → nah weich genug (kein plötzliches Auftauchen mehr)? FPS Mittel. Zone per `fwFade` verschiebbar. Gesehen, nicht angefasst: von oben (Berg) ist der Wald ab 280 m lückig (Minikronen nur an Detailbaum-Stellen, Boden scheint durch). 0.149.0: Dolomiten ebenso (Lärche/Zirbe bleibt), dort iPad-FPS Mittel offen.
0. 0.145.0/0.145.1 am iPad (Zittau): parkende Autos (auch Felgen/Räder wie fahrende) (Weinauallee, Wanderparkplatz Lückendorf an der Kammstraße, Olbersdorfer See) einfarbig? Kein Auto mehr im Grünstreifen zwischen Parkplatz und Straße?
0. 0.140.0 am iPad (Olbersdorfer See): Pumptrack wiedererkennbar? Haus am Plattenweg weg? Parkplatz beim Kameradrehen immer voll? Pumptrack befahrbar machen nur auf Heikos Wunsch (eigene Version: Strecke ins Wegenetz, Höhenprofil aus `ptHeights`).
0. 0.139.1 am iPad (Zittau): auf Hauptstraßen an schrägen Einmündungen von weitem heranfahren, ragt noch eine Ecke der Nebenstraße auf die Fahrbahn? Asphalt der Nebenstraße geht ohne Schotter/Pflaster bis an die Fahrbahn? Bei Fehlern Ort (km oder Straßenname) nennen.
0. 0.139.0 am iPad (Sonneninsel und Zittau): Sprint/Bergwertung von vorn fahren (Zeit startet an der Startlinie, endet am Zielbogen), einmal aus einer Seitenstraße mitten hinein (kein Hinweis, keine Zeit), einmal in der Wertung wenden (Anzeige verschwindet). Offen: gegenläufige Runden ohne eigene Wertungen (bei Wunsch eigene Bögen für die Gegenrichtung).
0. **Zittau-Übertragung 0.130–0.135 am iPad prüfen (Heiko):** Bäume im Wind, Autos, Felsen/Holzzäune, Grasstreifen, Wellen am Olbersdorfer See und an Teichen, Feldtraktor (nur an Äckern, z. B. Richtung Hirschfelde), Hunde/Menschen in Dörfern (Umgebinde-Dörfer). FPS Zittau Mittel gegen `?`-Schalter alt (`window.OLD_ZGINSEL=1`). **Danach laut Heiko (08.12. 13:29) dieselben Neuerungen in die übrigen Welten** (Dolomiten, Elbsandstein, Hügel/Pass), je Welt eigene Version; Ladeumbau Zittau läuft parallel (Heiko 08.12. 14:38: Übertragung nach Zittau zuerst, dann Umbau).
0. **Ladeumbau Zittau (Plan `docs/STREAMING_PLAN.md` + Claude Doc mit Reiter „Oberlausitz und Deutschland“).** Heiko 08.12.: Zittauer Gebirge erst komplett in Kacheln, testen, dann Görlitz/Löbau/Bautzen; alles zusammenhängend Region für Region. Stand 0.144.0: Schritt 1 (0.136.0 Speicher), 2 (0.137.0 Netz vorberechnet), 3 (0.141–0.144 Kachel-Verwalter `ZK`: Hauptstraßen, Kreuzungen, Kreisel, Ring-Bauten, Wahrzeichen, Seen, Markierungen, Gleise, Wegbrücken) fertig; Nebenstraßen/Wege/Häuser/Wald (GT 500 m), Flüsse (ZF), OSM-Objekte (ZO) waren schon Kacheln. Bewusst global mit Grund: Grobnetz/Routing (Runden, Zufallsrunde), Fernsicht-Gelände und Fernhäuser, Berge mit Bauten (Oybin, Hochwaldturm, Hainfelsen; weit sichtbar), Ampeln/Blitzer/Tankstellen/Kelchsteine (Logik, klein), Unterführungen und Bergstraße (ihre Daten braucht Gelände/Gras überall, Netz je ca. 1 MB), Parkautos (Instanzen, Kacheln sparen nichts), Bahnübergänge/-brücken/Einschnitt (Logik/Gelände). Werkzeug für neue Regionen: `quelle/werkzeuge/region_kacheln.py` (OSM → 1-km-Kacheln in Zittau-Koordinaten, Netzstufe befahrbar/gezeichnet nach Heikos Regel, Häuser mit Höhe/Dach, Wasser, Orte; merkt fertige Teilflächen, aus der Claude-Cloud ist Overpass gesperrt → Higgsfield-Sandbox). Region Nord (Thread „Löbau, Görlitz und Bautzen anschließen“) läuft: 0.148.0 Straßennetz + Höhen + Boden + Fernsicht. Weiter in dieser Reihenfolge: (2) gezeichnete Ortsstraßen/Autobahn aus `/tmp/rn_drawn.json` (Funktion `netz`, neu erzeugen) ohne Ecke an der Fahrbahn + Häuser als Pakete (KCH2, Baukasten LoD2-Form + 12–15 Oberlausitz-Stile, Heiko 20:09), (3) Gewässer (Berzdorfer See, Talsperre Bautzen mit Wellen wie Olbersdorfer See, Teiche, Flüsse, Bäche, Gräben), (4) Eisenbahn mit Brücken/Unterführungen/Bahnübergängen (erledigt 0.159.0), (5) Ampeln, Tankstellen, Ortstafeln/Wegweiser, Fernhäuser/-wald regional. Bewusst offen in 0.148.0: B178 Nord und K8610 hängen nur über Zittauer Nebenstraßen an (Zittauer Hauptnetz endet dort mitten in der Stadt, Knoten 17/191); Polen östlich der Neiße ist mit drin (Overture), Entscheidung Zgorzelec offen; Kreuzungsflächen/Markierungen der Region kommen aus den normalen Kacheln (kein Extra-Code). Quellen für Vorlagen: Mapillary (Token nur Sandbox `mly/tok`), Panoramax (Görlitz ca. 250 Fotos), Wikimedia Commons für Wahrzeichen (Heiko 08.12. 21:30); in Datenquellen eintragen, sobald genutzt. Danach Etappen Liberec/Ještěd → Norden. In neuen Gebieten nur Straßen von Ort zu Ort befahrbar (Heiko 08.12.).
Hinweis 0.122.0: FPS-Vergleiche „gegen Schalter alt“ gehen für die Sonneninsel-Neuerungen nur noch per URL/Konsole (`window.OLD_*`, siehe 0.122.0), nicht mehr im Menü.
0. **0.192.0 am iPad (Bluefy und Chrome, Dolomiten oder Dreiländereck):** Ladeprotokoll beim ersten Start nach dem Update und nach Neuladen beim zweiten Start fotografieren. Zeile „Dauer-Cache“: steht „aktiv“ (Service Worker) oder „nicht verfügbar · Cache über die Seite“ (App erlaubt keinen)? „Dauer-Cache Start“ beim 2. Start fast nur Treffer? „Warten auf Dateien“ vorher 6,4 s. Bluetooth (Trainer, Puls) unverändert? Nächster Hebel danach: weitere Teile des Weltaufbaus vorberechnen/merken (wie Geländehülle HULLC, netpre.bin), Welt bauen Dolomiten 13,3 s.
0. Später (Heiko 02.12.): Optik von Hoch/Ultra angehen, Nadelbäume wirken dort gräulich (Standardmaterial + Umgebungslicht), Mittel gefällt besser.
