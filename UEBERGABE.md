# Hicore Ride: Übergabe (aktueller Stand)

Stand: 26.12.2026. Online (main): **0.312.0** (Vorder- und Rücklicht am Rad) auf **0.311.0** (Licht und Laub Sonneninsel, Admin-Schalter) auf **0.310.0** (neue Hecken für alle Mitglieder; 0.309.0 gibt es nicht). Ältere Versionen: `docs/ARCHIV.md`.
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
DIR=/tmp/h1 JZ=sommer node thalt.js &   # 0.304.0 Sonneninsel mit angehaltener Bildschleife (nach „BEREIT“ in log.txt: thalt_lib_snip.js, dann z. B. tspar_snip.js oder tanfahrt_snip.js (0.308.0 Anfahrt je Baumart, Umriss je Entfernung) nach DIR/in/ kopieren): Dreiecke/Aufrufe/Speicher an 4 Stellen; alt PRE='window.OLD_SPAR=1'; mit Bots PRE="window.__BOTS='3'", Radtyp `window.__BIKE`, Tageszeit per localStorage `hicoreRide.tod`
OUT=/tmp/rl/ B=gravel TOD=nacht CAM='1.6,1.2,-2.2,0,0.8,0' NAME=g node tradlicht.js   # 0.312.0 Lampen am Rad ohne Weltstart in 10 s (B Radtyp, TOD, WX, BOT=1 zweites Rad, ALT=1 ohne Lampen, WG=1 WebGPU mit WGSL-Prüfung)
K=0,5 JZ=winter SCHNEE=1 CAM='4,1.7,-11,0,5,6' NAME=h node thaus.js   # 0.306.0 Villen/Zäune ohne Weltstart in 5 s (K = Entwurf 0–13, ST = Zaunart, NACHT=1, ALT=1 = alte Bauweise, WG=1 = WebGPU mit WGSL-Prüfung)
W=insel node sitzung.js; cp tseg_snip.js /tmp/sess/in/s.js   # 0.139.0 Wertungen nur am Stück: je Runde Starts/Ziele/Abbrüche/Hinweise, Fehlfälle mitten hinein/umdrehen/ganz (Schnipsel erst nach BEREIT kopieren); alt PRE='window.OLD_SEGPOS=1'
W=insel node sitzung.js; cp tsegrk_snip.js /tmp/sess/in/k.js   # 0.297.0 Bestenliste/Gegenrichtung/Trikot: jede Wertung (auch _g) je 1× Test + 2× gültig, Panel-Text, eigene Liste, LEAD.fresh, Trikot-Menü mit/ohne Führung (Schnipsel erst nach BEREIT)
W=insel PRE='window.RTR_T0=3;window.KUT_T0=0;window.KUT_ANY=1' node sitzung.js; cp ttiergang_snip.js /tmp/sess/in/a.js   # 0.300.0 Tiergang: Rutschen stehender Füße, Bodenkontakt, Zeit je Tier (Reiter, Kutsche, Wild, Weide, Katze), ohne Zeichnen, erst nach BEREIT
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
| **0.312.0** | **Vorder- und Rücklicht am Rad** (Heiko 26.12. 20:19: nachts Lichtkegel auf der Straße, aber keine Lampe am Rad; Rücklicht „bitte nicht zu sehr blenden“, vorn „eine Lampe, die von sich aus leuchtet und dann einen leichten Lichtkegel nach unten auf die Straße gibt“). Modul `BKL` vor `buildBike`: Akkulampe am Lenker, Rücklicht an der Sattelstütze, an Rennrad, Gravel, MTB, bei Fahrer, Bots und Mitfahrern, in allen Welten für alle. An nach derselben Regel wie die Autos (`ATMO.dark()`: Nacht, Morgen, Abend, Regen, Nebel), tagsüber aus. Gläser über `emissive`, Lichthof nur in Leuchtrichtung, schwacher Kegel in der Luft (bei Nebel stärker), Hauch Rot auf dem Asphalt; Straßenfleck = vorhandenes Spotlicht `ATMO.lamp`, jetzt unsichtbar 2,3 m hoch vor dem Lenker (aus Lampenhöhe war der Fleck kaum zu sehen), andere Räder eine Lichtfläche; kein zusätzliches Licht in der Szene. Eigenes Rad +6 Zeichenaufrufe, 3.650 Dreiecke. **Dabei behoben:** Speichen leuchteten nachts weiß (`BKL.spoke`), helle Räder spiegelten nachts einen Taghimmel (`BKL.env`), **Start mit Bots brach ab** („offset is out of bounds“), sobald das Rahmenmodell geladen war: `mergeGeo` kopierte verschachtelte Meshopt-Attribute roh (seit 0.228.0), jetzt `geoFlat`. Alt `window.OLD_RADLICHT`. Test `tradlicht.js`. Vorschau 839. |
| **0.311.0** | **Licht und Laub Sonneninsel** (Heiko 26.12.: „so nah wie möglich an Unreal Engine“, „vielleicht noch ein bisschen Struktur in die Blätter“, verschiedene Zweigfotos je Baumart, solange FPS/Speicher passen). Admin-Schalter `llSel` (hicoreRide.ll, Admin neu, Mitglieder alt; braucht das Sparpaket), alt `window.OLD_LICHTLAUB`, erzwingen `window.LL_NEU`. **Kronenlicht (`llLeaf`):** Blätter werden als Kronenrundung beleuchtet statt je Karte, lassen Licht durch (gegen die Sonne stärker), inneres und beschattetes Laub dunkler; je Zweig ±25 % Helligkeit, dazu Hell-Dunkel aus dem Zweigfoto verstärkt (`LL.ko`, vor der Jahreszeitenfarbe, darum auch im Herbst Blätter erkennbar). **Kronenschatten (`llJob/llInit`, einmal beim Weltstart, Cloud ca. 130 ms):** Bild 1536² einkanalig mit Baumschatten je Bodenpunkt samt Lichtflecken, dazu je Baum die Schattenhöhe durch Nachbarn; wirkt überall, die Schattenkarte (±40 m) bleibt für nahe Schatten. **Wiese (`llWiese`):** Rasenbild ein zweites Mal gedreht und fünffach größer (keine Kachelung), Randstreifen mit denselben Bodenwellen und weniger grellem Grün, Randbüschel nicht mehr fast schwarz (Rückseiten hatten Normalen nach unten). **Zweige:** Buche, Linde, Birke, Ahorn mit eigenen Zweigkarten `eztree/zw_*` (vorher Espe/Eiche), gebaut mit `werkzeuge/zweige_bau.py` aus den eigenen Fotos `texjpg/laub_*`, alt `OLD_ZWEIG`. **Fernbild** heller/dunkler je Art neu abgeglichen (`SPT_GL`), Atlas 96 Punkte je Bild (38 → 32 MB). **Fernfarben** (Heiko 20:26: ferner Baum „nicht nur ein grüner Fleck … sondern schon die Farben, die später auch die Blätter haben“): der Bildbaum kannte die Baumart nicht (`szS`), war im Herbst falsch gefärbt, blühte im Frühling zufällig und hatte große Löcher; jetzt Werte je Atlaszeile (`IMP.sp`, `impSz`, uniformArray), Farbmuster an der gewölbten Kronenoberfläche, Hell-Dunkel je Zweig im Atlas (`impStruk`, `LL.ib`), alt `OLD_FERNFARBE`; nur Atlas der Sonneninsel (`bvE`), andere Welten wie bisher. **Speicher:** Zweig-, Rinden- und Blühstrauchbilder der Insel als KTX2 (`ktx/z/f_ez_*`, `werkzeuge/ktx/ktx_laub.mjs`, Mip-Stufen mit gleicher Blattdeckung, Farbe mal Deckung gespeichert), 1 statt 4 Byte je Bildpunkt, nur mit Sparpaket, alt `OLD_LAUBKTX`, Rückfall JPG. Alltagsfiguren, Wanderer, Läufer, Polizist, Wildtiere, Mähdrescher als KTX2 (ETC1S, `ktx_glb.mjs`, 512² 0,17 statt 1,33 MB, alle Welten, über den Schalter „Texturen komprimiert“, JPG-Rückfall `props/kzj_*`). **Wolkendecke:** waagerechte Stufen (Heikos iPad-Bild 17:37) kamen vom groben, achsparallelen Rauschbild; Feinstruktur jetzt gedreht plus dritte Lage am Rand, gleich viele Texturzugriffe, alle Welten, alt `OLD_WKRAND`. Gemessen am Start (Cloud): Grafikspeicher ca. 255 MB (0.308.0) → 206 MB, Dreiecke gleich (km 0,9: 1226 → 1179 Tsd.). Vier Jahreszeiten, 168 WGSL-Module ohne Fehler. Vorschau 837, 838 |
| **0.310.0** | **Neue Hecken für alle Mitglieder** (Heiko 26.12. 18:45: „sehen super aus“). `hkMode()` ist ohne Eintrag jetzt „neu“, Admin-Schalter `hkSel` bleibt, alt `window.OLD_HECKE`. Thuja-Hecken an den zwei Villen kommen auch bei Mitgliedern (`vlaThu`), die uralte Eiche bleibt am Schalter `ueSel` (Admin). Test: `MITGLIED=1 node thecke.js` (alle Admin-Neuerungen aus). |

**Busse: Kinder am Heckfenster sind Überraschung (Heiko 09.12. 17:20/17:21, nur manchmal):** nie in Spielertexten/Vorschau verraten. Fahrer 6,5–34 m hinter einem Bus gleicher Richtung → je Begegnung 28 % Los (`window.BUS_KIDS=1` erzwingt), 1–2 Kinder (WALK, Größe 0,6) stehen auf der Rückbank und winken dem Fahrer zu.

**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.


## 6. Nächste Schritte
0. **0.312.0 am iPad (alle Welten, Nacht/Abend/Regen):** Rücklicht dezent genug, Lampe vorn hell genug, Straßenfleck richtig (Größe, Abstand, Helligkeit)? Stellschrauben in `BKL.step`: Rücklicht `lr.emissiveIntensity` 1,25 und `sr.opacity` 0,5, Lampe 2,4/0,75, Kegel in der Luft 0,32; Straßenfleck `ATMO.apply` 4,6 (Nacht) bzw. 1,5, `l.angle`/`l.target`. Offen: Alltagsradler (`CYR`) haben noch keine Lampen.
0. **0.306.0 am iPad (Admin, Sonneninsel, Villen an der Runde):** Putz rau genug oder zu rau, Fenster (Spiegelung, Gardinen, Pflanzen) glaubwürdig, Blumenkästen zu viele? Rauch im Herbst/Winter dezent genug? FPS an den Villen gegen Admin „Häuser und Zäune Sonneninsel: alt“ (neuer Weltstart). Stellschrauben: Putzrelief `HX_TAB` Zeile 1 (Wert 1.0), Spiegelung `F=mix(float(0.24)…` in `hxGlas`, Rauch `hxHeat`, Anteil Blumenkästen in `hxBoxen`. Danach Mitglieder und Übertragung auf Dreiländereck-Häuser (dort andere Technik: Fassaden-Atlas, eigene Version).
0. **0.304.0 am iPad (Admin, Sonneninsel):** FPS und Ruckler gegen Admin „Sparpaket Sonneninsel: alt“ (neuer Weltstart), Leistungstest an derselben Stelle. Verschwindet am Bildrand nichts beim schnellen Kamerawechsel? Danach Mitglieder und andere Welten.
0. **0.311.0 am iPad (Admin, Sonneninsel):** Wirken Kronen, Wiese und Randstreifen echter, zu dunkel unter den Bäumen, zu grelles Gegenlicht? FPS gegen Admin „Licht und Laub Sonneninsel: alt“ (neuer Weltstart). Stellschrauben in `LL`: `sh` Lichtflecken im Schatten 0,5, `tr` Durchleuchten 0,8, `fs` gegen die Sonne 1,4, `cn` Kartenneigung 0,65, `wi` Wiese 1; `jt` Streuung je Zweig 0,5, `ko` Kontrast im Zweigfoto 1. Danach Mitglieder.
0. **Ferne Laubbäume im Winter (Sonneninsel):** ab ca. 200 m wirken kahle Kronen klumpig (Bildbaum: harte Alpha-Grenze mal Verstärkung). Weg: `alphaToCoverage` am Bildbaum-Material (Leinwand hat 4 Proben), dann Alpha ohne Verstärkung; glättet auch die Kronenränder im Sommer.
0. **Fernfarben (0.311.0):** nach Heikos Urteil auf die anderen Welten übertragen (Zittau, Dolomiten, Erzgebirge: Bildbaum färbt dort im Herbst noch ohne Baumart; `IMP.sp` für `!bvE` füllen und `SPT`-freie Helligkeit prüfen).
0. **0.308.0 am iPad (Admin, Sonneninsel):** Stehen die Bäume beim Heranfahren jetzt von Weitem fertig da (Übergang bei ca. 135 bis 110 m)? Auch im Winter?
0. **0.303.0 am iPad:** Gehen die Leute flüssig (auch Wanderer, Läufer, Kinder), Schäferhund hinten aufrecht genug? Stellschraube `hr:0.11` in `ANIM_J.hund_sch`. Heiko 26.12. zu 0.300.0: „schon wesentlich besser … Pferd super geworden“.
0. **0.300.0 am iPad (Sonneninsel):** Laufen Pferde, Hunde, Katzen echt genug (Schritt, Trab, Rennen, Stehenbleiben, Hang)? FPS gleich? Vergleich Admin „Tiergang Sonneninsel: alt“. Danach alle Welten (`ani2On`).
0. **0.297.0/0.299.0 (Heiko):** `bestenliste.sql` laut Heiko am 26.12. ausgeführt, Antwort der echten Datenbank noch unbestätigt (Testfahrt: keine Zeile „Server:“ in der Liste). Dann mit Trainer + Pulsgurt beide Richtungen: Zeit gespeichert, Platz/Name richtig, Trikot nur nach Sieg? Entscheidung offen: Bergregel auf die anderen Welten (Liste `docs/BERGWERTUNGEN.md`), Bestenliste/Gegenrichtung auf alle Welten (`SEGRK_ALLE`; Graph-Welten brauchen für die Gegenrichtung einen eigenen Weg über `SEG.geo`).
0. **0.305.0 am iPad (Sonneninsel, Querstraßen):** Abbiegen in beide Richtungen natürlich? Einmündungen sauber, auch bei Regen/Schnee/Herbst? Rand ohne Pflanzen jetzt richtig, unregelmäßig genug? Abstand zum Rand (0.302.0) gut?
0. **0.307.0/0.310.0 am iPad:** Hecken Weinauallee ok, auch im Winter? Quaderkern noch in `buildFencesHedges` (Dolomiten, Elbsandstein).
0. **0.294.0/0.298.0 am iPad (Admin, Sonneninsel):** Wirken die Laubkronen jetzt weniger flach/gleichgerichtet? Vergleich Admin „Blätter Sonneninsel: alt“. Danach evtl. auf Mitglieder und andere Welten. Offen aus 0.292.0: Eichenstamm „noch ein bisschen echter“ (z. B. Rinde am Wurzelanlauf, Furchen, Brettwurzeln). Dazu „Blattkarten geknickt Sonneninsel“ neu gegen alt: sichtbar besser, FPS gleich? Sonst wieder ausbauen.
0. **0.292.0 am iPad (Admin, Sonneninsel):** Gefällt die uralte Eiche (km 1,4 links, nach dem Villenviertel)? Platz, Größe, Stamm, Äste ok? Thuja-Hecken an zwei Villen glaubwürdig? Danach evtl. auf Mitglieder umstellen; Stellschrauben in `ueePlant`/`uralteiche`. Heikos Hinweis: die neuen, unregelmäßigen Nadelbäume gefallen ihm, evtl. Anteil der perfekten alten Fichte senken.
0. **0.291.0/0.293.0/0.296.0 am iPad (Admin, Sonneninsel):** Fallen die sechs neuen Figuren auf (Gesichter, Größe, Kleidung)? Danach Heikos Urteil, ob für Mitglieder und auf alle Welten (`ALTNA_ALLE` → fest).
0. **0.290.0 am iPad (Sonneninsel, Runde mit Querweg Nord oder Süd):** Alltagsradler und Spaziergänger überall auf dem Asphalt/Boden? Wirkt es mit halb so vielen Leuten richtig (Stellschraube Faktor 2 bei `SPZ.t`/`CYR.t`)? Spaziergänger immer mit demselben Hund?
0. **0.288.0 am iPad (Admin, Sonneninsel):** Wirken die Bäume jetzt verschiedener (manche schief, breiter/schmaler, 4. Form)? Zu viel/zu wenig Schiefstand? Stellschrauben in `bwLean`: Anteile 0,6/0,93, Neigung 0,03/0,05/0,07. Vergleich Admin „Baumwuchs Sonneninsel: alt“ (neuer Weltstart).
0. **0.287.0 am iPad (Admin, Sonneninsel, alle vier Jahreszeiten über Menü › Jahreszeit):** Wirken die Bäume abwechslungsreicher (3 Formen je Art, Kiefer neu)? Blüten/Kätzchen im Frühling, Früchte im Sommer/Herbst an den Obstbäumen in den Villengärten und an Hasel/Holunder zu sehen, zu groß/zu klein/zu viele? FPS im Wald gegen Admin „Baumvarianten Sonneninsel: alt“ (neuer Weltstart nötig). Stellschrauben: Teile je Art `D` in `treeKit` (n, z, Farbe), Sichtweite `BV_DR` (35 m), Blattmenge großer Varianten `lf(k,kc)`. Danach auf Heikos Urteil: andere Welten (Mischungen `GT.mixLo/mixHi`, Bildbaum dort je Art).
0. **0.286.0/0.289.0 am iPad (Admin, Welt › Runden › Osterzgebirge › ERZTALER RTF 40/60/80/150 km):** 150er: Ladezeit/Grafikspeicher (größte Datei, 29.500 Häuser), stört die doppelte Durchfahrt Oberbärenburg–Dönschten? Startet jede Runde, Ladezeit, FPS? Strecke glaubwürdig (Klingenberg, Frauenstein, Schmiedeberg, Dippoldiswalde)? Start in Kurort Hartha: 40er/60er fahren wie im GPX ein Stück hin und am Ende auf derselben Straße zurück, stört das?
0. **0.285.0 (Heiko):** Wo genau war die Brücke von km 3,52 (Runde/Start)? Falls nicht Talsperre Bautzen: Stelle melden, dann gezielt nachsehen. Talsperre Bautzen: unter der großen Brücke jetzt frei durch?
0. **0.284.0 am Mac/iPad (Dreiländereck, Herbst, Waldweg wie Heikos Bild 21.12.):** Laub jetzt durcheinander, ohne Raster? Zu viel/zu wenig, Blätter zu groß/klein, Farben? Vergleich Admin „Laub am Boden im Herbst: alt“ (Seite neu laden). Stellschrauben in `szLeaf3`: Dichte `drift.mul(3.6).add(0.5)`, Blattlänge `0.22*szb`, Lagen-Anteile 1,2/1,32/0,96. FPS sollte gleich sein.
0. **0.260.0 Runden-Welt Osterzgebirge am iPad (Admin):** Reiter Welt › Karte „Runden“ › Sachsen › Osterzgebirge › ERZTALER RTF 100 km. Startet, wie lange, FPS, Grafikspeicher (Leistungstest)? Strecke/Höhen glaubwürdig (Kamm Cínovec, Tharandt bis 16 %)? Wald am Kamm zu dünn? **0.261.0:** Erzgebirgshäuser glaubwürdig (Fachwerk/Bretter/Schiefer, Farben, Gauben), zu viele/zu wenige Fachwerkhäuser, Kirchen? **Nächste Versionen im selben Strang:** Busse nach Fahrplan + Weißeritztalbahn (Freital–Dippoldiswalde–Kurort Kipsdorf; Runde quert sie in Dippoldiswalde/Schmiedeberg), Wahrzeichen an der Strecke (Burg Frauenstein, Pinge/Bergbau Altenberg, Bobbahn, Huthäuser, Steinrücken, Advent Schwibbögen), Alltag in den Orten (`altOn` heute nur Sonneninsel/zittau), Runden 40/60/80 km (0.286.0) und 150 km (0.289.0) gebaut; 200/230 offen (reichen bis ins böhmische Becken und Müglitztal: Auszug/Gelände-/Nahbild-Ausdehnung prüfen wie bei der 150er, siehe 0.289.0). Daten neu: `python3 quelle/werkzeuge/erz_overture.py <ordner>` (braucht GPX-Ordner `<ordner>/gpx/` aus dem Veranstalter-ZIP, Host radteam-tharandterwald.de seit 25.12. in der Umgebung freigegeben) dann `RUNDE=… erz_bau.py <ordner>`; DEM/WorldCover/Sentinel-Dateinamen stehen im Kopf von `erz_bau.py` (S3). **Regel Heiko 13.12. 23:10:** in Runden-Welten nur die Strecke befahrbar, Nebenstraßen nur sichtbar. Hintergrund: `docs/STREAMING_PLAN.md` Abschnitt „Runden-Welten“.
0. **Zittau-Teil ausdünnen: entschieden „nicht umbauen“ (Heiko 13.12.).** Messung 12.12. (nur Cloud, kein Umbau): Wenn in Welt `zittau` nur Haupt- und Verbindungsstraßen (OSM bis unclassified) befahrbar wären, Nebenstraßen nur gezeichnet und Wege ohne Haus weg: Knoten 38.749 → 2.521, Heap nach Start −116 MB (Stadt) bzw. −138 MB (Oybin) von ca. 1 GB, Welt bauen ca. −1 s von ~10 s, Download −2,3 MB, Ruckler leicht weniger, **Grafikspeicher unverändert** (Texturen/Häuser/Wald bleiben). Nur Wege unbefahrbar: Heap bloß −13 bis −25 MB. Kosten: Gravel/MTB ohne Wege, Startkarte 0.125, Rennrad-Asphalt 0.75, Bergstraße/Eisenbahnstraße 0.74, 4 von 24 Ampelanlagen, 231 Einbahnkanten. Nächster Hebel fürs iPad: Grafikspeicher direkt (Texturen, Häuser, Wald).

0. **Ladeumbau Zittau (Plan `docs/STREAMING_PLAN.md` + Claude Doc mit Reiter „Oberlausitz und Deutschland“).** Heiko 08.12.: Zittauer Gebirge erst komplett in Kacheln, testen, dann Görlitz/Löbau/Bautzen; alles zusammenhängend Region für Region. Stand 0.144.0: Schritt 1 (0.136.0 Speicher), 2 (0.137.0 Netz vorberechnet), 3 (0.141–0.144 Kachel-Verwalter `ZK`: Hauptstraßen, Kreuzungen, Kreisel, Ring-Bauten, Wahrzeichen, Seen, Markierungen, Gleise, Wegbrücken) fertig; Nebenstraßen/Wege/Häuser/Wald (GT 500 m), Flüsse (ZF), OSM-Objekte (ZO) waren schon Kacheln. Bewusst global mit Grund: Grobnetz/Routing (Runden, Zufallsrunde), Fernsicht-Gelände und Fernhäuser, Berge mit Bauten (Oybin, Hochwaldturm, Hainfelsen; weit sichtbar), Ampeln/Blitzer/Tankstellen/Kelchsteine (Logik, klein), Unterführungen und Bergstraße (ihre Daten braucht Gelände/Gras überall, Netz je ca. 1 MB), Parkautos (Instanzen, Kacheln sparen nichts), Bahnübergänge/-brücken/Einschnitt (Logik/Gelände). Werkzeug für neue Regionen: `quelle/werkzeuge/region_kacheln.py` (OSM → 1-km-Kacheln in Zittau-Koordinaten, Netzstufe befahrbar/gezeichnet nach Heikos Regel, Häuser mit Höhe/Dach, Wasser, Orte; merkt fertige Teilflächen, aus der Claude-Cloud ist Overpass gesperrt → Higgsfield-Sandbox). Region Nord (Thread „Löbau, Görlitz und Bautzen anschließen“) läuft: 0.148.0 Straßennetz + Höhen + Boden + Fernsicht. Weiter in dieser Reihenfolge: (2) gezeichnete Ortsstraßen/Autobahn aus `/tmp/rn_drawn.json` (Funktion `netz`, neu erzeugen) ohne Ecke an der Fahrbahn + Häuser als Pakete (KCH2, Baukasten LoD2-Form + 12–15 Oberlausitz-Stile, Heiko 20:09), (3) Gewässer (Berzdorfer See, Talsperre Bautzen mit Wellen wie Olbersdorfer See, Teiche, Flüsse, Bäche, Gräben), (4) Eisenbahn mit Brücken/Unterführungen/Bahnübergängen (erledigt 0.159.0), (5) Ampeln, Tankstellen, Ortstafeln/Wegweiser, Fernhäuser/-wald regional. Bewusst offen in 0.148.0: B178 Nord und K8610 hängen nur über Zittauer Nebenstraßen an (Zittauer Hauptnetz endet dort mitten in der Stadt, Knoten 17/191); Polen östlich der Neiße ist mit drin (Overture), Entscheidung Zgorzelec offen; Kreuzungsflächen/Markierungen der Region kommen aus den normalen Kacheln (kein Extra-Code). Quellen für Vorlagen: Mapillary (Token nur Sandbox `mly/tok`), Panoramax (Görlitz ca. 250 Fotos), Wikimedia Commons für Wahrzeichen (Heiko 08.12. 21:30); in Datenquellen eintragen, sobald genutzt. Danach Etappen Liberec/Ještěd → Norden. In neuen Gebieten nur Straßen von Ort zu Ort befahrbar (Heiko 08.12.).
0. **Strava-Quellzeile „Hicore Ride“ (Heiko 14.12.):** geprüft, ohne Strava geht es nicht. Strava zeigt die Zeile (Symbol + „Zwift“/„WHOOP“) nur für Geräte aus seiner eigenen Zuordnungsliste. FIT: nur mit ANT+-Herstellernummer (gibt es nur für zahlende ANT+-Mitglieder); TCX/GPX: eindeutiger Creator-Name + Antrag über das Formular „Device Mapping“ in developers.strava.com/docs/uploads. Unser FIT schreibt schon `manufacturer 255` + `product_name 'Hicore Ride'` (file_id, device_info), das ignoriert Strava. Name/Beschreibung kommen an. Heiko 14.12. entschieden: Antrag erst beim öffentlichen Start (zusammen mit offizieller Strava-Button-Grafik).
0. Später (Heiko 02.12.): Optik von Hoch/Ultra angehen, Nadelbäume wirken dort gräulich (Standardmaterial + Umgebungslicht), Mittel gefällt besser.
