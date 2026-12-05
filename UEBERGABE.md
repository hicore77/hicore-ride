# Hicore Ride: Übergabe (aktueller Stand)

Stand: 05.12.2026. Online (main): **0.73.0** (Zittau: Bahnunterführungen, Straße taucht unter der Bahn durch, Stützwände, Rahmenbrücken, Bruchstein-Viadukte), 0.72.0 (12 weitere Autotypen, selten Sportwagen, V8-Coupé und zwei Motorräder mit eigenem Motorklang), 0.71.0 (Zittau: Flüsse, Bäche, Gräben und Teiche aus OSM), 0.69.1 (Rad-Details: Sattel, Hebel, Kette), 0.69.0 (Einordnen auf mehrspurigen Einbahnstraßen, Kopf beim Wenden weniger weit), 0.68.0 (Zittau: Verkehr realistischer, Vorfahrt achten, Wenden mit Schulterblick, Menü ohne Halt, Sicherheitsabfragen), 0.67.1 (Dolomiten: Rücken nordöstlich von Cortina wie die Gipfel dahinter), 0.67.0 (Dolomiten: Fernberge schroffer), 0.66.1 (Version + Zustand der Geländehülle im Ladeprotokoll), 0.66.0 (Weltaufbau Dolomiten kürzer), 0.65.1 (Startvorlauf), 0.65.0 (Schatten günstiger bis Mittel), 0.64.1 (Zeichenfehler-Protokoll), 0.64.0 (neue Technik in allen Welten: komprimierte Fotos, feiner Boden), 0.63.5 (Dächer flackern auf Hoch/Ultra nicht mehr), 0.63.4 (Mitglieder-Standard Bloom aus), 0.63.3 (leere Welt auf Mac behoben), 0.63.0 (Gruppenfahrt synchron). Davor 0.62.0 (nur gewählte Welt laden), 0.61.2 (Mitglieder-Standard wie Heikos iPad-Werte, FPS nur Admin, Ladeprotokoll), 0.61.1 (Konto lädt beim Anmelden automatisch), 0.61.0 (Menü kompakter), 0.60.3 (Konten strikt getrennt), 0.60.2 (Strava-Plätze sauber freigeben), 0.60.1 (Menü umsortiert, Browser-Hinweis je Gerät), 0.60.0 (Fahren nur mit freigegebenem Konto), 0.59.0 (einfachere Einstellungen, Prüfschalter nur für Admin), 0.58.0 (Welten nur für Admin), 0.57.0 (Fahrten automatisch zu Strava), 0.56.0 (Einbahnstraßen aus OSM, Netzverkehr), 0.55.0 (Straßenbild normaler Häuser Dresdner/Äußere Weberstraße), 0.54.0 (Kreuzungen als Asphaltfläche), 0.53.0 (Amtsgericht Lessingstraße 1), 0.52.0 (Dresdner/Äußere Weberstraße: zwei Eckvillen, Eckhaus Ä. W. 70, gelbe Klinkerfabrik), 0.51.0 (Theodor-Körner-Allee), 0.50.1 (Treppe Polizeirevier endet vor der Straße), 0.50.0 (Ottokarplatz). Davor 0.49.0 (Stadtbad, Eckbau Milchstraße), 0.48.0 (Weberkirche, Sankt Jakob, Villen Dr.-Brinitzer-Straße, Fußgängerampel entschärft).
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
node teinord.js; ON=1 node teinord.js; CARS=1 node teinord.js; OUT=bild.jpg node teinordbild.js   # 0.69.0 Einordnen: Spurverlauf des Fahrers vor 10 Ring-Kreuzungen (ohne/mit Verkehr), aus welcher Spur Netzautos abbiegen, Bild; PRE='window.OLD_EINORD=1' = alt
node tamp.js; node tow.js; node tblitz.js; node tfix452.js                                  # Ampeln (Anlagen, Halten, Stau, Querverkehr, Kosten) und Einbahn (0.45.0)
python3 ../werkzeuge/ringbau_bild.py weber bild.png 255 8 55   # Prüfbild Ring-Gebäude ohne GPU (RB_GEO; Namen: park ring6 turn theater hs polizei gym bhf weber jakob tb24 db4 villen)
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

**0.73.0 Bahnunterführungen** (Heiko 05.12.: Eisenbahnstraße → Bergstraße in Zittau und „Zum Feierabendheim“ in Mittelherwigsdorf, „man fährt fast durchs Gleisbett“, dazu die lange Stützwand an der Bergstraße). Alt per `window.OLD_UF` (Absenkung), `OLD_UFENV` (Gleishöhe), `OLD_UFVIA` (Viadukte).
- Ursache: Nebenstraßen/Wege und das Normalspurgleis lagen beide auf dem Gelände; `dbBridgeY` hob das Gleis nur über Hauptstraßen. Das Höhenmodell kennt keine Brücken und kaum Dämme: am Feierabendheim lief das Gleis 11 m zu tief durchs Tal, an der Bergstraße stieg die Straße mit 12 % über den Damm.
- Gleis: `ZSB.dbEnv` hält es im 260-m-Fenster um OSM-Brücken waagerecht (höchstens 1,5 %, endet vor Bahnübergängen), `ZSB.dbTwin` gleicht parallele Gleise (< 9 m) an. Wo es dadurch über dem Gelände liegt: Grasdamm (`bahndamm`).
- Modul `UF` (vor der Schmalspurbahn): `ufInit` sucht Kreuzungen Bahnbrücke × Nebenstraße/Weg (65). Fehlt lichte Höhe (Straße 3,7 m, Weg 2,5 m unter Gleis −1,3 m), wird die Straße durchs Netz abgesenkt: Rampe 10 % (Wege 12 %), nach 100 m (40 m) 16/20 %, Hauptstraßen, Brücken und Treppen sind Festpunkte (dann steiler bis 13 % oder Verzicht). Ergebnis: 40 abgesenkt, 21 schon frei, 4 Verzicht; 104 Kanten, 3,0 km, größte Tiefe 5,4 m.
- Das Gelände bleibt, wie es ist: Der Einschnitt wird über die Fluss-Maske `DLH` ausgeblendet (`zfSegs` hängt `UF.hs` an), `terrMeshY()` liefert im Einschnitt die Sohle (`ufFloor`; altes Gelände = `terrMeshY0`). `ufBuild`: Sohle, geneigte Betonwände (10 % Anzug) mit Geländer ab 1,3 m, Grasstreifen an der Krone, Knotenscheiben, Rahmenbrücke (Platte, Stirn, Geländer, rot-weiße Warnbalken, Höhenschild). 28 Rahmenbrücken, 13.800 Dreiecke für die ganze Karte, ein Netz je Material.
- Viadukt `ZSB.viadukt` (Bruchstein, `photoTex('bruchstein')`): Brückenfelder ab 38 m Länge und 5,5 m Höhe; Pfeiler ca. alle 13 m, weichen Straße, Weg und Fluss aus (sonst entfällt der Pfeiler, weiter Bogen), Brüstung, ein Bauwerk für zwei Gleise. 5 Stück: Feierabendheim (122 m, Bögen über Straße und Mandau), Neißeviadukt (756 m), drei weitere.
- Grenzen: Maske reicht 196 m um die Kamera (weiter weg ist der Einschnitt zugeschüttet zu sehen); Stufe Smartphone ohne Maske = Straße wie bisher, nur Gleis/Viadukt neu. Zäune im Einschnitt entfallen.
- Gemessen (Cloud): `ufInit` 0,13 s über dem ohnehin nötigen Wegenetz, `ufBuild` 20 ms, je Bild nichts. `terr2` none, `tturn`/`tjump`/`tjun`/`twjun`/`tstrasse`/`tfluss` ohne neue Meldungen. Test `tests/tunter.js`. Bilder `vorschau/433_unterfuehrung_bergstrasse.jpg`, `434_viadukt_feierabendheim.jpg`. **Heikos iPad-Urteil offen.** Nicht gemacht (Folgeversion): Böschung und Bruchsteinmauer Eisenbahnstraße, Häuser Bergstraße (Nr. 1, Nr. 7, Straßenbild), Radstreifen, Verkehrsspiegel.

**0.72.0 Mehr Fahrzeugtypen, Sportwagen, Motorräder** (Heiko 05.12.: „es gibt nicht nur 5 Fahrzeugtypen“, ab und zu ein Sportwagen mit ordentlich Sound, ein V8, zwei Motorräder mit eigenem Klang). Alt per `window.OLD_CARS72`.
- 14 neue Modelle in `quelle/props/` (Higgsfield GPT Image 2.6 → Tripo H3.1 mit `face_limit` 20.000/26.000; verkleinert mit gltf-transform: nur Farbtextur, 512 px, Motorräder 1024 px, quantisiert; je 0,36–0,65 MB; KTX2 mit `werkzeuge/ktx/ktx_glb.mjs`). Typen in `TRAFFIC.types` hinter `veh_alt` (Kennzeichen `n72`): `veh_cross`, `veh_stadt`, `veh_strom`, `veh_pickup`, `veh_bus`, `veh_kasten`, `veh_gelaende`, `veh_ober`, `veh_roadster`, `veh_oldie` im normalen Mix (Gewichte `wt`, eigene Farblisten `cols`, Kastenwagen meist weiß); `veh_sport`, `veh_v8`, `veh_mrenn`, `veh_mchop` sind selten (`rare`).
- `PROP_FIX` kennt jetzt `w` (Breite getrennt skaliert; Modelle aus einem Schrägbild geraten sonst zu breit). `T.pl` = Lackschwelle je Typ (weißer Lack im Schatten blieb sonst als heller Fleck stehen).
- Seltene Fahrzeuge: vier eigene Plätze im Vorrat hinter der Polizei (Vorrat 25 statt 21). Uhr `TRAFFIC.clk` (Spielzeit): erstes nach 25–75 s, danach alle 70–200 s ist eins dran, dann liefert `freeP()` nur dieses (`rareDue`/`rareUsed`; Netzverkehr `nvSpawn` und Streckenverkehr `spawn`; nicht im Querverkehr an Ampeln, parken nie). Motorräder nicht bei Schnee (`rareOk`). Tempo: Sportwagen und Rennmaschine außerorts ×1,35 (ca. 110–130 km/h), innerorts ×1,15; V8 ×1,08; Chopper normal. Zum Testen `window.RARE_T0`, `window.RARE_DT` (Sekunden).
- Motorrad (`moto`): kein Radschnitt (Räder drehen nicht), keine Kennzeichen-Tafel, Lampen ohne Bildsuche, Schräglage in `steerStep2` = atan(v²·Krümmung/g) bis 41° (gemessen bis 38°), weicher gefedert.
- Klang (`T.snd`: Aufnahme, Lautstärke `vol`, Reichweite `far`, Drehzahl `r0+r1·min(1,v/vs)`): `sfx/e_sportw`, `e_v8`, `e_mrenn`, `e_mchop` (Higgsfield Mirelo, 15 Aufnahmen erzeugt, ruhigste Stelle je Klang ausgeschnitten, Lautstärke geglättet, Ende in den Anfang geblendet; Rennmaschine 1,6 s bei 450 Hz, Tonhöhe begradigt). Laute Fahrzeuge sind bis ca. 560 m zu hören (sonst 330 m), räumlich wie bisher (HRTF, Doppler, dumpfer mit Entfernung). Elektro-Limousine leise. **Die Klänge konnte in der Cloud niemand anhören** (nur Pegel und Tonhöhe gemessen): Heikos Urteil entscheidet, sonst neu erzeugen oder `vol`/`r0`/`r1` anpassen.
- Gemessen (Cloud): erstes Laden +11 MB (5,8 MB Modelle, 5,5 MB komprimierte Texturen, 0,1 MB Ton; iPad lädt bisher jedes Mal neu), Grafikspeicher der Fahrzeuge ca. +5 MB komprimiert (mehr verschiedene Typen im Vorrat), Dreiecke im Vorrat gleich (ca. 520.000, neue Modelle haben 18.000–25.000 statt 34.000), Vorbauen 0,7–0,9 s wie vorher, Verkehrsschritt 0,15–0,2 ms. `tnv.js` (Ring und Land, je 300 s): keine Geisterfahrer, Sprünge oder Zusammenstöße; in einem von fünf Läufen kam ein Auto an einer Einmündung dem Fahrer nahe (Testfahrer hält nicht an), im Altstand in drei Läufen nicht (im Auge behalten).
- Bilder `vorschau/431_neue_autos.jpg`, `432_sportwagen_motorraeder.jpg`. **Heikos iPad-Urteil offen** (Klang, Häufigkeit, Tempo, FPS, Ladezeit). Nicht gemacht: drehende Motorradräder, Rücklicht/Blinker am Motorrad nach Modell, Motorräder als Gruppe.

**0.71.0 Flüsse, Bäche, Teiche in Zittau** (Heiko 05.12.: „ich vermisse überall Landwasser und Mandau“, später: wirklich alle Gewässer). Alt per `window.OLD_ZGFLUSS` (alles) bzw. `OLD_ZGTEICH` (nur Teiche).
- Vorher gab es nur, was die 10-m-Landbedeckung als Wasser kennt (81 Flächen, kein einziger Flusslauf). Daten jetzt `quelle/zg2/wasser.json` (230 KB, `window.ZGWAS`) aus OSM über `werkzeuge/osm_wasser.py` (läuft in der Higgsfield-Sandbox, Overpass-Spiegel maps.mail.ru; Übertragung als Graustufen-PNG über `image_paths`, dann `entpacken`): 60 km Flüsse (Breite aus den OSM-Flussflächen), 467 km Bäche, 50 km Gräben (0,8 m), 526 Teiche/Seen/Becken ab 150 m². Verrohrte Stücke fehlen bewusst.
- Modul `ZF` (vor „Blockfelder“): `zfInit` glättet die Linien (4-m-Punkte), legt den Wasserspiegel fest (Höhenmodell minus 1,5 m Fluss bzw. bis 0,6 m Bach, stromab nie steigend, an Brücken mind. 2,5 m unter der Fahrbahn) und füllt den Rinnen-Index `GN.bed` (Technik der Dolomiten-Bäche). Gebaut wird in Zellen um den Fahrer (`zfStep`, je Bild höchstens eine: Flüsse 500-m-Zellen bis 1000 m, Bäche 250-m-Zellen bis 420 m), danach wieder freigegeben. Je Zelle bis 3 Netze (Bett, Wasser, Bauwerke).
- Das Gelände wird nicht abgesenkt (10-m-Netz franst aus), sondern per mitlaufender Maske `DLH` ausgeblendet; dieselbe Maske hängt auch am Randstreifen der Hauptstrecke (`fx.dynh` in `buildCorridor`). **Wichtig:** In Zittau wird die Maske umlaufend adressiert (`DLH.tor`, Weltposition modulo 512 m, gültig bis 196 m um die Kamera, `zfMask`/`zfFar`, Fenster wandert alle 40 m), weil der Ursprung `DLH.o` nach dem Verschieben des Fensters im Shader alt blieb (Löcher bis 50 m neben dem Fluss, Fluss verdeckt; trotz `GUR`/`GURtouch`, Ursache in three nicht geklärt, alt `OLD_ZFTOR`). Die Dolomiten nutzen weiter `DLH.o`; dort bei Gelegenheit prüfen (`VIEWS=fluss,bruecke,oben` nacheinander zeigte den Fehler erst in der dritten Ansicht). Ohne Maske (Smartphone-Stufe) senkt `zfBedH` das Gelände ab. Ab ca. 170 m liegt der Lauf flach auf dem Gelände (Attribut `yd`), Wasser dort deckend.
- Flüsse unter Hauptstraßen: `zfBridge` (Platte, Kappen, Geländer, Widerlager, 16 Brücken), Bahnpfeiler stehen nicht mehr im Fluss. Bäche und Gräben enden an Straßen und Wegen in einem Durchlass (`dlCulverts` mit `out`, klein, Stirnmauer auf Geländehöhe). In Seen/Teichen kein eigener Lauf.
- Teiche: `zfPonds` trägt die OSM-Flächen beim Laden in die Landbedeckung ein (Klasse 5, `LCD.osm`), danach übernimmt das Seen-System `zwInit` (auch Flächen aus nur einer Zelle): Wasserflächen 81 → 586.
- Karte zeigt Flüsse (mit Namen) und beim Hineinzoomen Bäche; Wasserrauschen an Flüssen; `inPond`/`zwWet` kennen die Läufe (keine Bäume/Figuren im Wasser).
- Gemessen (Cloud): `zfInit` ca. 1,3 s beim Weltstart, Zelle bauen 1,2–3 ms, in Mittelherwigsdorf ca. 30–40 Netze mit 27.000 Dreiecken im Umkreis. `tturn`/`tjump`/`tjun` ohne neue Meldungen. Test `tests/tfluss.js` (Zahlen, Prüfungen, Bilder Fluss/Brücke/Bach/oben/Teich).
- Offen/bekannt: 14 Wege queren einen Fluss ohne Brücken-Kennzeichen (Wegband hängt über dem Wasser, z. B. zwei am Feierabendheim-Viadukt), kleinste Teiche (1–2 Zellen) sind nur ein flacher Wasserfleck, Teichufer eckig (10-m-Raster), Brücken schlicht (Grünstreifen statt Gehweg). Der Bahnviadukt „Zum Feierabendheim“ (Mandau bei 558/−6683) ist bewusst nicht Teil dieser Version. Bilder `vorschau/429_fluesse.jpg`, `430_teich_bach.jpg`. **Heikos iPad-Urteil offen** (FPS auf Mittel am Fluss, Ladezeit, Optik).

**Blitzer/Polizei sind Überraschung (Heiko 01.12.):** nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Trainingsmodus-Text nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“ Details 0.45.1 in `docs/ARCHIV.md`.

**iPad-Ergebnis Versuch Sonneninsel 0.37.x** (Heiko 30.11. 19:05, Bluefy, Mittel): leistungsneutral (alt und neu je 30 FPS, CPU 7,6 bzw. 7,5 ms, Basis 58/57 FPS, GPU-Gelände 60 vs. altes Netz 59 FPS), Bluefy nimmt ASTC. Kosten neu: Laden ca. 1,3 s länger (Transcoder-Start), Startruck 265 statt 132 ms. Heiko: Optik gleich bis besser, Fahrt gefühlt flüssiger, weniger bis keine Ruckler beim Nachladen. Entscheidung: zuerst Speicher-Ballast ohne neue Technik (0.38.0), dann KTX2 UASTC für Datei-/GLB-Texturen in Zittau; GPU-Gelände vorerst nicht übertragen.

## 6. Nächste Schritte

0. 0.73.0 am iPad (Zittau, Mittel): Unterführung Eisenbahnstraße → Bergstraße (Rahmen, Wand, Steigung) und „Zum Feierabendheim“ (Viadukt, Bögen über Straße und Mandau) wie in echt? Andere Unterführungen: Wände zu hoch/zu lang, Rampen zu steil, Löcher im Boden (Ort melden)? FPS dort. Danach als Folgeversion „Bergstraße/Eisenbahnstraße“: Böschung + Bruchsteinmauer mit Netz, Häuser Bergstr. 1 und 7, Straßenbild (Fotos an Heikos Nachrichten 05.12. 18:39 und 18:44), dann Innenstadt-Grün → Schilder/Ortstafeln → Bahnhofsviertel → OSM-Abgleich.
0. 0.72.0 am iPad (Mittel, Zittau und Dolomiten): neue Autos glaubwürdig (Größe, Lack, Räder)? Kommen Sportwagen, V8 und Motorräder ab und zu (ca. alle 1–3 min eins), zu oft/zu selten? Klang: Sportwagen kräftig, V8 und Chopper blubbernd, Rennmaschine hochdrehend, Lautstärke und Entfernung passend? Schräglage der Motorräder? FPS und Ladezeit unverändert (+11 MB beim Laden)? Stellschrauben: `snd` je Typ, `rareUsed` (Abstand), `vf`/`vfU`.
0. 0.71.0 am iPad (Zittau, Mittel): Mandau/Landwasser in Mittelherwigsdorf, Neiße, Bäche und Teiche glaubwürdig (Breite, Ufer, Wasserfarbe, Brücken, Durchlässe)? FPS am Fluss, Ladezeit (ca. +1 s)? Fehlende oder falsche Gewässer melden. Danach (Reihenfolge mit Heiko vereinbart): Bahnunterführungen (Feierabendheim-Viadukt mit Bögen über Straße und Mandau, Eisenbahn-/Bergstraße) → Innenstadt-Grün → Schilder/Ortstafeln → Bahnhofsviertel. Heiko 05.12. 19:55 zusätzlich als eigene Folgeversionen: großer OSM-Abgleich Radwege, Wegbeläge (asphaltiert/Schotter …), fehlende und erfundene Gebäude, Sportplätze als Sportplatz, Parkplätze als Parkplatz.
0. 0.70.0 am iPad (Mittel, Zittau und Dolomiten): ziehen die Wolken glaubwürdig (Tempo), wechseln die Formationen, wird es spürbar dunkler, wenn eine Wolke vor der Sonne steht (zu oft, zu selten, zu stark)? Passen die ziehenden Wolken in den Dolomiten zum Fotohimmel? FPS unverändert? Stellschrauben: `CLD.spd`, `CLD.cov`, Faktoren 0,85/0,2 in `ATMO.update`. Mögliche Folge: wandernde Wolkenschatten auf der Landschaft.
0. 0.69.1 am iPad: Sattel, Hebel, Kette und Kettenblatt jetzt glaubwürdig (Rennrad, Gravel, MTB)? Hände an den Griffen in Ordnung?
0. 0.69.0 am iPad (Zittau, Ring): vor dem Linksabbiegen rechtzeitig links? Gabelungen (Töpferberg/Dresdner Straße, K.-L.-Ring/Hammerschmiedtstraße) passend? Wechsel zu früh/zu spät/zu ruckartig nach dem Abbiegen? Autos ordnen sich ein? Kopf beim Wenden jetzt natürlich?
0. 0.68.0 am iPad (Zittau, Mittel): stehen noch Schilder auf Kreuzungen (Ort melden)? Autos nach dem Überholen ruhig? Neue Autotypen und Farben, FPS in der Kernstadt? Vorfahrt achten an Einmündungen (bremst nur, wenn wirklich ein Auto kommt; zu oft/zu selten?), Blick links/rechts, Wenden mit Schulterblick, Menü während der Fahrt, Abfragen. Offen: Vorfahrt gilt nur gegenüber Netzautos, nicht gegenüber Bots/Mitfahrern.
0. 0.67.1 am iPad (Dolomiten, Mittel): Rücken nordöstlich von Cortina jetzt wie die Gipfel dahinter (hell, Schichtbänder)? Andere Fernberge in Ordnung? FPS unverändert?
0. 0.66.0 am iPad (Dolomiten, Mittel): Ladeprotokoll zweimal ablesen (erster Start nach dem Update, dann Seite neu laden und zweiter Start): „Welt bauen“ vorher 13,3 s; steht beim zweiten „Geländehülle gemerkt“? Danach Entscheidung Dateien dauerhaft zwischenspeichern (Cache 0 MB, 6,4 s Warten).
0. 0.65.1 am iPad (Mittel, Dolomiten und Zittau): Start ruhiger? Leistungstest-Zeile „Startvorlauf“ und Ruckler-Liste. Schattenkanten aus 0.65.0 in Ordnung? (FPS-Gewinn bestätigt: 36 → 54, später 60; Details 0.65.0 in `docs/ARCHIV.md`, Schalter `OLD_SHFILT`.)
0. 0.64.1 (Details `docs/ARCHIV.md`): Tritt „Fehler beim Zeichnen“ wieder auf (Standbild, dann „Grafik neu gestartet“), Leistungstest fotografieren (Zeile „Zeichenfehler … Stapel“ = `Name@Zeile:Spalte` der `webgpu-spiel/index.html` dieser Version). Offen: Datum ins Grafik-Protokoll, Neustart fiel zweimal auf WebGL statt WebGPU.
0. 0.64.0 am iPad (Bluefy, Mittel) und MacBook: Dolomiten und Zittau fahren, FPS und Optik mit „Neue Technik“ neu gegen alt; Leistungstest-Zeile „Boden ohne Feinstruktur“. Wird es langsamer: `feinOn` für Mitglieder abschalten. Hoch/Ultra am Mac: Dächer ruhig? Strava-Funktion neu ausrollen, nächste Fahrt: Karte in der Detailansicht?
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
