# Hicore Ride: Übergabe (aktueller Stand)

Stand: 26.12.2026. Online (main): **0.291.0** (3 Alltagsfiguren anderer Herkunft, Sonneninsel, nur Admin) auf **0.290.0** (Alltagsradler auf Querweg-Runden nicht mehr in der Fahrbahn, Leute am Straßenrand halbiert, Spaziergänger mit festem Hund) auf **0.289.0** (ERZTALER RTF 150 km als Runden-Welt, nur Admin). Ältere Versionen: `docs/ARCHIV.md`.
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
- Nie automatisch nachkaufen. Higgsfield (seit 27.11. Ultra, 3.000 Credits/Monat): bis 100 Credits je Aufgabe ohne Rückfrage, danach immer Verbrauch und Restguthaben nennen; darüber erst Kosten nennen und fragen. Stand 26.12. ca. 13:15 MEZ: 31,73 Credits (0.290.0 Figuren 45).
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
node tzittern.js   # 0.234.0 Zittern fern vom Ursprung: rider.glb + Kamera gemeinsam verschieben, flackernde Pixel je Bild alt/neu (OFFS, MODES, SAVE=ordner)
OUT=/tmp/c.jpg node tculv.js; N=4 OUT=/tmp/b.jpg node tbalk.js   # 0.208.0 Kastendurchlässe Dolomiten (Zahlen + Bilder je Querung), Balkone aus der Nähe
W=zittau IPAD=1 N=2 node tvollstart.js   # 0.254.0 Vollstart: Ladeschritt + Restzeit sekündlich, Startvorlauf (Kacheln/Shader/einschwingen), Schätzung gegen echt, Nachzügler in 60 Bildern, Grafikspeicher; N=2 = 2. Start mit gemerkten Dauern; alt PRE='window.OLD_VOLLSTART=1'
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
node tnetpre_bau.js   # 0.137.0 (+0.236.0 Abschnitt signs = gnSigns): quelle/zg2/netpre.bin neu erzeugen (echter Weltstart Zittau mit window.NETPRE_REC=1), danach build_gpu.py. Nötig nach jeder Änderung an Funktionen in NETPRE.FN oder an Zittau-Daten
W=zittau AFTER=tschritt1_snip.js node tstartprobe.js   # 0.136.0 Ladeumbau: Prüfsummen Gewässer/Gelände/zsRoad/Wegpunkte/Seen + LOADT + Heap; alt/neu per PRE vergleichen, müssen gleich sein
OUT=ordner NR=2 node tgfxinsel.js; TESTFMT=1 node tgfxinsel.js; W=zittau node tgfxreload.js   # 0.138.0 Grafik-Neustart Sonneninsel (Texturen x/y im Protokoll, TESTFMT = Formatwechsel nachstellen), Handybild + Seite neu laden mit Fortsetzung
W=insel node sitzung.js; cp tseg_snip.js /tmp/sess/in/s.js   # 0.139.0 Wertungen nur am Stück: je Runde Starts/Ziele/Abbrüche/Hinweise, Fehlfälle mitten hinein/umdrehen/ganz (Schnipsel erst nach BEREIT kopieren); alt PRE='window.OLD_SEGPOS=1'
ROOT=/tmp/site PORT=8766 node tswserver.js &   W=dolo node tsw.js   # 0.192.0 Dauer-Cache: 3 Starts mit einem Browserprofil gegen Pages-Nachbau (ETag, max-age); /tmp/site/webgpu-spiel = Kopie von quelle/gpu (index, sw.js, data, props) + webgpu-spiel/figuren
W=zittau MENU=0 BW=40 node tlade_netz.js; node tkzschlank.js; QS='&ktxz=0' node tkzschlank.js; OUT=/tmp/neu.json node tmeshopt.js   # 0.228.0/0.230.0 erster Start bei 40 Mbit/s nachstellen; Modelle: KTX in richtiger Größe bzw. Rückfall-JPG aus props/kzj_*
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
node tcyrpw.js; OUT=/tmp/cy/s node tcyrschieb.js; W=zittau OUT=/tmp/fw/a CAM='[0,60,-20,0,-40,1500]' node tfwszn.js   # 0.229.0 Alltagsradler Tempo/Schieben je Steigung (ohne Browser), Schiebe-Haltung (Bilder; vorher ln -s ../../webgpu-spiel/figuren quelle/gpu/figuren, vor Commit löschen), Fernwald Sommer/Herbst/Winter (szU direkt gesetzt)
ATS='[[-3529,-188],[-4973,-27243]]' KM=2 [OUT=/tmp/vg SHOT=3] node tvorgarten.js   # 0.247.0 Gartenplätze je Grundstück gegen Fahrbahnrand/Kreuzung/Platz/Weg/Haus/Wasser (alt Zufall vs. neu), Bilder mit erzwungener Gartenarbeit; alt PRE='window.OLD_VGARTEN=1'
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
# commit + push auf main; Workflow „Seite veröffentlichen“ (.github/workflows/pages.yml) stellt die Seite in 2–4 Minuten online
```
Pages veröffentlicht seit 12.12.2026 per GitHub Action (Settings › Pages › Source = „GitHub Actions“), nur `index.html`, `webgpu-spiel/`, `vorschau/`, `webgpu-test/` (~394 MB statt ~740 MB). `quelle/`, `docs/`, `supabase/`, `UEBERGABE.md` bleiben im Repo, sind aber nicht mehr unter github.io abrufbar. Neuer öffentlicher Ordner → in der Liste in `pages.yml` eintragen. Laufzeit greift nirgends auf `quelle/` zu (geprüft: Menü, Sonneninsel, Zittau, Dolomiten, Handy-, Login-, Strava-Seite ohne 404).

## 5. Aktueller Stand

**Letzte Versionen**

| Version | Inhalt |
|---|---|
| **0.294.0** | **Blätter Sonneninsel gedreht** (Heiko 26.12. 13:49 zur Eiche: Blätter „wie so ein Fächer … der immer gerade ist … immer in derselben Richtung“, flach). Jede Zweigkarte (zwei gekreuzte Zweigfotos, `leaf()` in `ezGrow`) bekommt bei `P.rl` eine Drehung um die eigene Achse 0–180° und Neigung bis ±20° (Euler YXZ), Zufall per Hash aus der Lage, also gleiches Baumgerüst und gleiche Zufallsfolge; keine zusätzlichen Dreiecke. Gilt für alle EZ-Bäume der Sonneninsel (inkl. Kiefer, Obst, Eiche), Bildatlas-Kennung +`r`. Schalter Admin `blrSel` (hicoreRide.blr), Mitglieder alt, `window.OLD_BLATTROT`. Cloud: keine Fehler, Baum-Dreiecke gleich. Heiko zur Eiche 0.292.0: „super so“, Stamm könnte noch echter wirken (offen). Vorschau 820. |
| **0.292.0** | **Uralte Eiche + Lebensbaumhecke Sonneninsel** (Heiko 26.12. 12:57 „eine schöne, riesengroße, knorrige, alte Eiche … mit riesigem Stammumfang“, 12:58 „bei 1, 2 Häusern eine … Lebensbaumhecke“; lobte dabei die neuen, nicht „gemalten“ Nadelbäume). Eiche: Typ `uralteiche` (EZ `oak_large` Saat 31337, 27 m, kurzer Stamm `radius[0]*2.4`, Äste `angle[1]=66`/`start[1]=0.4`, Wurzelanlauf per `oo.extra`), ein Exemplar per `ueePlant` (Wiese `lu.t===0`, 22–34 m neben der Strecke, Sichtachse frei, Umkreis 22 m geräumt; Cloud km 1,39 links), `rf=20` = 3D bis ca. 900 m, kein Bildbaum. Thuja: `l.thu` an Villen 1 und n/2+1 (`vlaBuild`), Säulen in `RB_GEN` statt Seiten-/Rückzaun. Schalter Admin `ueSel` (hicoreRide.uee), Mitglieder alt, `window.OLD_UREICHE`. Cloud: Baum-Dreiecke +1–4 %, Grafikspeicher ca. +13 MB, Weltstart gleich, keine Fehler. Test `quelle/tests/tue.js`, Vorschau 819. |
| **0.291.0** | **Alltagsfiguren anderer Herkunft, Sonneninsel** (Heiko 26.12. 12:55: „5, 6 weitere Nationen … asiatisch angehaucht, afrikanisch angehaucht“; Karte 12:59 „jetzt 3, später 3“ wegen Higgsfield-Guthaben). Neu `alltag_30` (ostasiatische Frau ~30, Parka), `alltag_31` (westafrikanischer Mann ~40, Jacke/Pullover), `alltag_32` (ältere indische Frau, Tunika/Strickjacke); in `ALT_NF` mit Merkmal `na`, dort schon vorgemerkt `alltag_33` (m e), `alltag_34` (w e), `alltag_35` (m a) – werden erst genommen, wenn die Datei existiert (`ALT_NFa` prüft `FIG_G`/`FIG_H`). Geplant für 33–35: arabischer Mann ~35, junge schwarze Frau mit Locken, vietnamesischer Mann ~65 (Bild-Prompts wie 30–32: Ganzkörper, A-Pose, frontal, weißer Grund). Nur Sonneninsel (`altNaOn`, `window.ALTNA_ALLE` = alle Welten), Admin-Schalter Grafik „Alltagsfiguren Herkunft Sonneninsel“ (`hicoreRide.altna`, Admin neu, Mitglieder alt, ab nächstem Weltstart; `altSet`-Schlüssel enthält `+na`), alt `window.OLD_ALTNA`. **Figuren-Weg (45 Credits für 3, Guthaben 76,73 → 31,73):** Higgsfield `gpt_image_2_6` (1) → `tripo_h3_1_image_to_3d` face_limit 20000 (9; Meshy-Standard wäre 38–44) → Sandbox: −90° um y drehen (Tripo schaut nach +x), auf 12.000 Dreiecke, Prüfbild Punktwolke von +z (Gesicht muss sichtbar sein) → `media_upload` → `3d_rigging` mit height_meters (5) → Sandbox: nur Farbtextur 512 px JPEG, metalness 0/roughness 0,6, ohne Tangenten, quantisiert → `media_upload` → lokal laden (Host d2ol7oe51mr4n9.cloudfront.net seit 26.12. freigegeben) → `webgpu-spiel/figuren/<n>.js` (Base64) + `SRC=/tmp/x OUT=/tmp/y node mo_bau.mjs`, Ergebnis nach `quelle/figuren_mo` kopieren und `liste.json` zusammenführen (mo_bau löscht sonst fremde Einträge). Test `tests/tna.js` (Auswahl neu/alt, laden, Knochen). Bild vorschau 818. |

**Busse: Kinder am Heckfenster sind Überraschung (Heiko 09.12. 17:20/17:21, nur manchmal):** nie in Spielertexten/Vorschau verraten. Fahrer 6,5–34 m hinter einem Bus gleicher Richtung → je Begegnung 28 % Los (`window.BUS_KIDS=1` erzwingt), 1–2 Kinder (WALK, Größe 0,6) stehen auf der Rückbank und winken dem Fahrer zu.

**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.


## 6. Nächste Schritte
0. **0.294.0 am iPad (Admin, Sonneninsel):** Wirken die Laubkronen jetzt weniger flach/gleichgerichtet? Vergleich Admin „Blätter Sonneninsel: alt“. Danach evtl. auf Mitglieder und andere Welten. Offen aus 0.292.0: Eichenstamm „noch ein bisschen echter“ (z. B. Rinde am Wurzelanlauf, Furchen, Brettwurzeln).
0. **0.292.0 am iPad (Admin, Sonneninsel):** Gefällt die uralte Eiche (km 1,4 links, nach dem Villenviertel)? Platz, Größe, Stamm, Äste ok? Thuja-Hecken an zwei Villen glaubwürdig? Danach evtl. auf Mitglieder umstellen; Stellschrauben in `ueePlant`/`uralteiche`. Heikos Hinweis: die neuen, unregelmäßigen Nadelbäume gefallen ihm, evtl. Anteil der perfekten alten Fichte senken.
0. **0.291.0 am iPad (Admin, Sonneninsel):** Fallen die drei neuen Figuren auf (Gesichter, Größe, Kleidung)? Danach mit neuen Higgsfield-Credits `alltag_33`–`35` bauen (Weg in der 0.291.0-Zeile, je ca. 15 Credits), dann Heikos Urteil, ob auf alle Welten (`ALTNA_ALLE` → fest).
0. **0.290.0 am iPad (Sonneninsel, Runde mit Querweg Nord oder Süd):** Alltagsradler und Spaziergänger überall auf dem Asphalt/Boden? Wirkt es mit halb so vielen Leuten richtig (Stellschraube Faktor 2 bei `SPZ.t`/`CYR.t`)? Spaziergänger immer mit demselben Hund? Offen: neue Figuren anderer Herkunft (Heiko 26.12., eigener Thread).
0. **0.288.0 am iPad (Admin, Sonneninsel):** Wirken die Bäume jetzt verschiedener (manche schief, breiter/schmaler, 4. Form)? Zu viel/zu wenig Schiefstand? Stellschrauben in `bwLean`: Anteile 0,6/0,93, Neigung 0,03/0,05/0,07. Vergleich Admin „Baumwuchs Sonneninsel: alt“ (neuer Weltstart).
0. **0.287.0 am iPad (Admin, Sonneninsel, alle vier Jahreszeiten über Menü › Jahreszeit):** Wirken die Bäume abwechslungsreicher (3 Formen je Art, Kiefer neu)? Blüten/Kätzchen im Frühling, Früchte im Sommer/Herbst an den Obstbäumen in den Villengärten und an Hasel/Holunder zu sehen, zu groß/zu klein/zu viele? FPS im Wald gegen Admin „Baumvarianten Sonneninsel: alt“ (neuer Weltstart nötig). Stellschrauben: Teile je Art `D` in `treeKit` (n, z, Farbe), Sichtweite `BV_DR` (35 m), Blattmenge großer Varianten `lf(k,kc)`. Danach auf Heikos Urteil: andere Welten (Mischungen `GT.mixLo/mixHi`, Bildbaum dort je Art).
0. **0.286.0/0.289.0 am iPad (Admin, Welt › Runden › Osterzgebirge › ERZTALER RTF 40/60/80/150 km):** 150er: Ladezeit/Grafikspeicher (größte Datei, 29.500 Häuser), stört die doppelte Durchfahrt Oberbärenburg–Dönschten? Startet jede Runde, Ladezeit, FPS? Strecke glaubwürdig (Klingenberg, Frauenstein, Schmiedeberg, Dippoldiswalde)? Start in Kurort Hartha: 40er/60er fahren wie im GPX ein Stück hin und am Ende auf derselben Straße zurück, stört das?
0. **0.285.0 (Heiko):** Wo genau war die Brücke von km 3,52 (Runde/Start)? Falls nicht Talsperre Bautzen: Stelle melden, dann gezielt nachsehen. Talsperre Bautzen: unter der großen Brücke jetzt frei durch?
0. **0.284.0 am Mac/iPad (Dreiländereck, Herbst, Waldweg wie Heikos Bild 21.12.):** Laub jetzt durcheinander, ohne Raster? Zu viel/zu wenig, Blätter zu groß/klein, Farben? Vergleich Admin „Laub am Boden im Herbst: alt“ (Seite neu laden). Stellschrauben in `szLeaf3`: Dichte `drift.mul(3.6).add(0.5)`, Blattlänge `0.22*szb`, Lagen-Anteile 1,2/1,32/0,96. FPS sollte gleich sein.
0. **0.283.0 am iPad/Mac (Admin, Dreiländereck Runde Neißetal; Elbsandstein):** Gras am Wegrand am Hang jetzt am Boden? Bahnbrücke km 2,32: fährst du darunter durch (Radweg senkt sich kurz)? Wirkt die Senke daneben komisch? Ferne Neiße nirgends mehr bergauf (verschwindet stattdessen stellenweise hinter dem Ufer)? Elbe im Elbsandstein dunkel und fließend? Vergleich per `?`-Konsole vor Weltstart: `OLD_GRASHANG`, `OLD_RBWEGBR2`, `OLD_ZFFERN`, `OLD_ELBEFL`.
0. **0.282.0 am Mac (Chrome) und iPad (Dolomiten, Dreiländereck):** Fahrer jetzt dauerhaft zu sehen? Mikroruckler erst nach den ersten ~20 s „einschwingen“ beurteilen; bleiben sie bei 42–45 FPS hoch, ist es GPU-Last (Bildtakt nicht im 60er-Raster), nicht der Fahrer.
0. **0.281.0/0.283.1 am iPad (Dreiländereck, schmale Rad-/Feldwege, z. B. Neißetal):** fahren Alltagsradler auf dem Weg? Überholst du sie links mit Abstand, bei Gegenverkehr erst danach? Vergleich `?`-Konsole `window.OLD_CYRWEG=1` bzw. `window.OLD_WEGPASS=1`. Begleitfahrer-Bots weichen über `altBotAvoid` aus (nicht eigens geprüft).
0. **0.265.0 am iPad (ERZTALER, Bluefy, Admin):** 10+ min fahren. Ruhig ab Start? FPS-Zeile „Ruhe: …“ zeigt, wo sich der Regler einpendelt (vermutlich „30 · 100 %“). Lieber gleichmäßige 30 in voller Auflösung oder 60 bei 85 %? Schatten noch komisch → Bildschirmfoto (was genau: Kanten, fehlende Baumschatten, abgeschnittene lange Schatten am Rand des 80-m-Bereichs). 2. Start: übernimmt er den gemerkten Stand sofort? Vergleich Admin „Ruhiger Regler: alt“. Danach entscheiden, ob neu für Mitglieder Standard wird.
0. **0.264.0 am iPad (ERZTALER km 0–0,3, Dreiländereck-Dörfer, Zittau):** Hausecken nach innen mit schwebendem Dach weg? L-/T-Häuser glaubwürdig (Kehlen, Anbau-Dächer), schiefe Häuser ohne Überstand? Auffällige Einzelfälle mit km/Ort melden. Vergleich alt: `?`-Konsole `window.OLD_HSWING=1` vor dem Weltstart. FPS sollte gleich bleiben (wenige Dreiecke mehr).
0. **0.263.0 am iPad (ERZTALER km 2–3, Bluefy, nicht am Ladekabel/abgekühlt):** FPS-Zeile zeigt „Last 1–3“, wenn die Bremse greift. Ruckelt es noch? Leistungstest an der Allee: Zeilen „Lastbremse 1/3“ gegen Basis, „Auflösung 70 %“, „ohne Laub/Gras (Alpha)“. Wenn Stufe 3 nicht reicht: nächster Hebel Blatt-Überzeichnung der Nahbäume (Tiefen-Vorpass für Alpha-Laub oder weniger/kleinere Blattkarten) oder „Auflösung automatisch“ an.
0. **0.259.0 am iPad (Dreiländereck, Dolomiten):** Bäume beim Näherkommen weich statt Pop/Flimmern? FPS (Leistungstest) gegen Admin „Baumübergang: neu nur Sonneninsel“. Wenn FPS spürbar sinkt: Radius `tfAddGT` (40 m) senken.
0. **0.258.0 am iPad (Dreiländereck):** zweimal hintereinander starten (Fahrt beenden, neu starten): Seite lädt vor dem 2. Start neu, kein Absturz mehr? Ladeprotokoll Zeile „Startvorlauf“ (Speicher beim Start, Stufen gesenkt) + Leistungstest „Grafikspeicher“ fotografieren. Offen: nach Heikos 3. Start 12–30 FPS mit 162 nachübersetzten Arten (vermutlich Folge des vollen Speichers, prüfen ob mit 0.256 weg).
0. **0.260.0 Runden-Welt Osterzgebirge am iPad (Admin):** Reiter Welt › Karte „Runden“ › Sachsen › Osterzgebirge › ERZTALER RTF 100 km. Startet, wie lange, FPS, Grafikspeicher (Leistungstest)? Strecke/Höhen glaubwürdig (Kamm Cínovec, Tharandt bis 16 %)? Wald am Kamm zu dünn? **0.261.0:** Erzgebirgshäuser glaubwürdig (Fachwerk/Bretter/Schiefer, Farben, Gauben), zu viele/zu wenige Fachwerkhäuser, Kirchen? **Nächste Versionen im selben Strang:** Busse nach Fahrplan + Weißeritztalbahn (Freital–Dippoldiswalde–Kurort Kipsdorf; Runde quert sie in Dippoldiswalde/Schmiedeberg), Wahrzeichen an der Strecke (Burg Frauenstein, Pinge/Bergbau Altenberg, Bobbahn, Huthäuser, Steinrücken, Advent Schwibbögen), Alltag in den Orten (`altOn` heute nur Sonneninsel/zittau), Runden 40/60/80 km (0.286.0) und 150 km (0.289.0) gebaut; 200/230 offen (reichen bis ins böhmische Becken und Müglitztal: Auszug/Gelände-/Nahbild-Ausdehnung prüfen wie bei der 150er, siehe 0.289.0). Daten neu: `python3 quelle/werkzeuge/erz_overture.py <ordner>` (braucht GPX-Ordner `<ordner>/gpx/` aus dem Veranstalter-ZIP, Host radteam-tharandterwald.de seit 25.12. in der Umgebung freigegeben) dann `RUNDE=… erz_bau.py <ordner>`; DEM/WorldCover/Sentinel-Dateinamen stehen im Kopf von `erz_bau.py` (S3). **Regel Heiko 13.12. 23:10:** in Runden-Welten nur die Strecke befahrbar, Nebenstraßen nur sichtbar. Hintergrund: `docs/STREAMING_PLAN.md` Abschnitt „Runden-Welten“.
0. **0.257.0 am iPad:** Leistungstest zweimal hintereinander: Liste „Letzte Ruckler“ ohne die Ruckler direkt nach dem ersten Test? Kommt der Zeichenfehler „Range … out of bounds“ nach einem GPU-Verlust wieder (Leistungstest Zeile Geometrie kompakt: „Float-Rückfall“)?
0. **0.256.0 am iPad (Sonneninsel, auch Herbst):** Ferne Bäume jetzt einzelne Bäume statt großer Klumpen, kein Sprung beim Näherkommen? Kronenrand flimmert noch (Bildbaum-Alpha, Stellschraube `IMP_AB` 0,35)? FPS gegen Admin „Baumübergang Sonneninsel: alt“.
0. **0.255.0 am iPad (Sonneninsel):** Bäume in 80–150 m nicht mehr pixelig, kein flimmernder Saum, Wechsel zum 3D-Baum weich? FPS gegen Admin „Baumübergang Sonneninsel: alt“. Danach auf Heikos Urteil andere Welten (gtForest nutzt gleiche Uniforms, dort eigener `impR`-Weg `gtNearRk`).
0. **0.254.0 am iPad (Dreiländereck, Bluefy):** zweimal hintereinander starten. Je Start: stimmt die Restzeit ungefähr, wie lange insgesamt, fährt er sofort flüssig los? Danach Ladeprotokoll (Zeilen „Startvorlauf (Vollstart …)“ und „Restzeit-Anzeige“) + Ruckler-Liste nach 2–3 min fotografieren. Erster Start nach dem Update dauert einmalig länger (Shader neu). Falls Grafikspeicher beim Laden voll läuft: `?`-Schalter `window.OLD_VOLLSTART=1` als Vergleich. Nächster Hebel für die Wartezeit: Pipelines senken (~35 Fragment-Paare nur transparent an/aus verschieden, siehe Memory schnellstart-kacheln).
0. **0.252.0 am iPad (Dreiländereck, Mittel):** Leistungstest oberste Zeilen „Grafikspeicher“ und „Geometrie kompakt“ fotografieren (wie viel belegt, Grenze erreicht?), 20+ min fahren: Absturz/„Grafikspeicher voll“ seltener? Figuren, Häuser, Bäume sehen aus wie vorher (Licht, Farben)? Falls etwas komisch: einmal mit `?altgq=1` vergleichen. Ruckler-Liste zeigt jetzt die Kachel (z. B. „Kachel strassen 12,34“) → Foto. Offen aus der Prüfung (13.12.): Regen/Nacht/Schnee erzeugen beim ersten Wechsel 2–5 neue Programme (Regenstriche, Sprites, Figuren mit Skelett werden nicht vorgewärmt) → kleine Einmal-Ruckler; Baum-Instanzpuffer FV mit fester Kapazität ~11 MB meist leer; Fassadenatlas 21 MB.
0. **0.252.1 am iPad (Sonneninsel):** Fahrbahnrand und Randlinie jetzt nah und fern gleich, nichts wandert mehr mit?
0. **0.249.0/0.253.0 am iPad (Dreiländereck):** Kurven runder? Unruhiger Straßenrand jetzt Standard: zu stark/zu schwach (Stellschrauben `rrEdge` `dw` je Material, Farbe `earth`)?
0. **Zittau-Teil ausdünnen: entschieden „nicht umbauen“ (Heiko 13.12.).** Messung 12.12. (nur Cloud, kein Umbau): Wenn in Welt `zittau` nur Haupt- und Verbindungsstraßen (OSM bis unclassified) befahrbar wären, Nebenstraßen nur gezeichnet und Wege ohne Haus weg: Knoten 38.749 → 2.521, Heap nach Start −116 MB (Stadt) bzw. −138 MB (Oybin) von ca. 1 GB, Welt bauen ca. −1 s von ~10 s, Download −2,3 MB, Ruckler leicht weniger, **Grafikspeicher unverändert** (Texturen/Häuser/Wald bleiben). Nur Wege unbefahrbar: Heap bloß −13 bis −25 MB. Kosten: Gravel/MTB ohne Wege, Startkarte 0.125, Rennrad-Asphalt 0.75, Bergstraße/Eisenbahnstraße 0.74, 4 von 24 Ampelanlagen, 231 Einbahnkanten. Nächster Hebel fürs iPad: Grafikspeicher direkt (Texturen, Häuser, Wald).
0. **0.248.0/0.250.0/0.251.0 am iPad (Spitzkunnersdorf, Oybin, Bauden, Hochwald, Hotel, Kreuzhaus, Johannisquelle, Gruft):** Nachbauten wiedererkennbar? Farben und Größen passend? Hubertusbaude steht am Hang auf bis 5,5 m Sockel. Einzelne zurück aufs Foto-Modell: `OLD_LMPROC='name'`. Alle Foto-Häuser sind damit ersetzt; Felsen/Burg Oybin und Kelchsteine bleiben bewusst GLB.

0. **Ladeumbau Zittau (Plan `docs/STREAMING_PLAN.md` + Claude Doc mit Reiter „Oberlausitz und Deutschland“).** Heiko 08.12.: Zittauer Gebirge erst komplett in Kacheln, testen, dann Görlitz/Löbau/Bautzen; alles zusammenhängend Region für Region. Stand 0.144.0: Schritt 1 (0.136.0 Speicher), 2 (0.137.0 Netz vorberechnet), 3 (0.141–0.144 Kachel-Verwalter `ZK`: Hauptstraßen, Kreuzungen, Kreisel, Ring-Bauten, Wahrzeichen, Seen, Markierungen, Gleise, Wegbrücken) fertig; Nebenstraßen/Wege/Häuser/Wald (GT 500 m), Flüsse (ZF), OSM-Objekte (ZO) waren schon Kacheln. Bewusst global mit Grund: Grobnetz/Routing (Runden, Zufallsrunde), Fernsicht-Gelände und Fernhäuser, Berge mit Bauten (Oybin, Hochwaldturm, Hainfelsen; weit sichtbar), Ampeln/Blitzer/Tankstellen/Kelchsteine (Logik, klein), Unterführungen und Bergstraße (ihre Daten braucht Gelände/Gras überall, Netz je ca. 1 MB), Parkautos (Instanzen, Kacheln sparen nichts), Bahnübergänge/-brücken/Einschnitt (Logik/Gelände). Werkzeug für neue Regionen: `quelle/werkzeuge/region_kacheln.py` (OSM → 1-km-Kacheln in Zittau-Koordinaten, Netzstufe befahrbar/gezeichnet nach Heikos Regel, Häuser mit Höhe/Dach, Wasser, Orte; merkt fertige Teilflächen, aus der Claude-Cloud ist Overpass gesperrt → Higgsfield-Sandbox). Region Nord (Thread „Löbau, Görlitz und Bautzen anschließen“) läuft: 0.148.0 Straßennetz + Höhen + Boden + Fernsicht. Weiter in dieser Reihenfolge: (2) gezeichnete Ortsstraßen/Autobahn aus `/tmp/rn_drawn.json` (Funktion `netz`, neu erzeugen) ohne Ecke an der Fahrbahn + Häuser als Pakete (KCH2, Baukasten LoD2-Form + 12–15 Oberlausitz-Stile, Heiko 20:09), (3) Gewässer (Berzdorfer See, Talsperre Bautzen mit Wellen wie Olbersdorfer See, Teiche, Flüsse, Bäche, Gräben), (4) Eisenbahn mit Brücken/Unterführungen/Bahnübergängen (erledigt 0.159.0), (5) Ampeln, Tankstellen, Ortstafeln/Wegweiser, Fernhäuser/-wald regional. Bewusst offen in 0.148.0: B178 Nord und K8610 hängen nur über Zittauer Nebenstraßen an (Zittauer Hauptnetz endet dort mitten in der Stadt, Knoten 17/191); Polen östlich der Neiße ist mit drin (Overture), Entscheidung Zgorzelec offen; Kreuzungsflächen/Markierungen der Region kommen aus den normalen Kacheln (kein Extra-Code). Quellen für Vorlagen: Mapillary (Token nur Sandbox `mly/tok`), Panoramax (Görlitz ca. 250 Fotos), Wikimedia Commons für Wahrzeichen (Heiko 08.12. 21:30); in Datenquellen eintragen, sobald genutzt. Danach Etappen Liberec/Ještěd → Norden. In neuen Gebieten nur Straßen von Ort zu Ort befahrbar (Heiko 08.12.).
0. **Strava-Quellzeile „Hicore Ride“ (Heiko 14.12.):** geprüft, ohne Strava geht es nicht. Strava zeigt die Zeile (Symbol + „Zwift“/„WHOOP“) nur für Geräte aus seiner eigenen Zuordnungsliste. FIT: nur mit ANT+-Herstellernummer (gibt es nur für zahlende ANT+-Mitglieder); TCX/GPX: eindeutiger Creator-Name + Antrag über das Formular „Device Mapping“ in developers.strava.com/docs/uploads. Unser FIT schreibt schon `manufacturer 255` + `product_name 'Hicore Ride'` (file_id, device_info), das ignoriert Strava. Name/Beschreibung kommen an. Heiko 14.12. entschieden: Antrag erst beim öffentlichen Start (zusammen mit offizieller Strava-Button-Grafik).
0. Später (Heiko 02.12.): Optik von Hoch/Ultra angehen, Nadelbäume wirken dort gräulich (Standardmaterial + Umgebungslicht), Mittel gefällt besser.
