# Zittau: Messung Weltstart und Plan Kachel-Streaming (08.12.2026, Stand 0.129.2)

Nur Analyse, noch kein Umbau. Umsetzung erst nach Heikos OK. Messwerte aus der Cloud (Chromium, WebGL über SwiftShader, iPad-Kennung, Mittel 0.7).
Die CPU-Zeiten „Welt bauen“ lagen bisher in der Cloud und am iPad fast gleich (Dolomiten 13,2 vs. 13,3 s), „Erstes Bild“ und Shader sind in der Cloud viel langsamer als am iPad.

## 1. Was heute beim Weltstart Zittau passiert

**Dateien** (`tests/tlade.js`, `W=zittau`)
- Menü (für alle, auch wer auf der Sonneninsel fährt): 76 MB, davon `zittau.js` 5,9 MB.
- Start Zittau: +103 MB (Wahrzeichen-/Auto-GLB und ihre KTX2-Texturen, Kacheln am Start), in der Fahrt nur Kacheln nach (≈0,3 MB je 10 s).
- `zittau.js` (immer ganz geladen): Netz 0,35 MB + Höhenmodell 25 m 2,0 MB, OSM-Objekte 0,75, Luftbild-Maske 0,64, Wege 0,6, Landbedeckung 10 m 0,6, Nebenstraßen 0,31, Gebäudedaten 0,31, Wasser 0,23, Rest 0,3.
- Schon gestreamt: Gebäude, OSM-Bäume, Felsen, Zäune als 2-km-Pakete (`data/kacheln`, 139 Stück, 5,7 MB). Geladen im Umkreis 7,5 km (Fernsicht 6 km + 1,5 km), verworfen ab ca. 11,5 km. Gelände/Häuser/Wald als 500-m-Netzkacheln im Umkreis 1,75 km, mit Abbau.

**Zeit** (`tests/tlade.js`, `tests/tbauteile.js` = umhüllte Funktionen ohne Überschneidung)
- Gesamt Klick bis Fahrt 28 s (Cloud). Welt bauen 11,5 s, Kacheln am Start 1,6 s, Shader 3 s, Autos 1,5 s, Vorwärmen 1,3 s, erstes Bild 6,5 s (nur Cloud so langsam).
- Welt bauen im Einzelnen: Netz-Ableitungen 3,6 s (Routing-Graph `gnRG` 1,7–2,1, Ampelgraph 0,5, Kreuzungsflächen Nebenstraßen `mk85J` 0,6, Nebenstraßen-Index `gtSideIdx` 0,7, Flüsse `zfInit` Rest 0,6), Wahrzeichen + Ring-Gebäude 1,85 (davon `zgRingBau` 1,1), Wasser-Raster `zwInit` 1,0, Treppen `stairInit` 0,95, Gelände-Grundnetz `gtInit` 0,94, Baum-LOD 0,85, Kreuzungen 0,67, Rest ≈1,5.

**Speicher** (`tests/tspeicher_snip.js`, `tests/tdaten_snip.js` in `sitzung.js`, Start Ring)
- JS-Heap: Menü 237 MB → Fahrt 1,02 GB (nach GC), in der Sitzung 1,22 GB. Grafiktexturen zusätzlich ≈250–280 MB (frühere Messungen).
- Geometrie in der Szene 328 MB (7,8 Mio. Dreiecke, 4.315 Netze), die Arrays liegen zusätzlich im JS-Heap. Weltweite Netze (Radius >1,5 km) ≈55 MB: Hauptstraßen 25, Ferngelände 7, Seen, Unterführungen, Kreuzungsflächen. Nahe Kacheln ≈200 MB. Immer da, egal wo man fährt: Wahrzeichen/Ring-Gebäude 66 MB, Parkautos 19,5 (3 hochaufgelöste Modelle, nicht instanziert), Schmalspurbahn 19.
- Weltweite Daten ≈300 MB: Wasser-Raster `ZW` 91 MB (4 Raster 10 m über 21×22,5 km, je 18 MB), `GN` 80 (Routing `rg` 30, Flussbett-Raster `bed` 12, Höhen 3 …), `GT` 44 (Häuser-/Baumindex der 66 geladenen 2-km-Pakete 28), Nebenstraßen-Index `SIDE_IDX` 32, Startwahl-Kartenlayer `BM.rl` 21 (nur fürs Menü gebraucht), Pflaster-Cache `ZGP` 14, Flüsse 8, dekodierte Rohdaten ≈20.
- Nach einem Weltwechsel bleiben die Zittau-Daten in `DATA.b.zittau` im Speicher.

## 2. Was global bleiben muss und was in Kacheln gehört

Global (schlank, für die ganze Fläche):
- Routing-Graph mit Knoten, Kanten, vereinfachter Linie, Klasse, Belag, Höhe je Stützpunkt: Runden, Zufallsrunde (Bergziele), große Karte, Startwahl, Minikarte, Höhenprofil, Bergwertungen/Sprints, Bots und Gruppenfahrt (Position anderer Fahrer weit weg), Netzverkehr-Routen. Die Vermutung aus dem Projekt-Chat stimmt.
- Grobes Höhenmodell (25 m) und grobe Landbedeckung für Fernsicht/Horizont.

Je Kachel (laden im Umkreis, verwerfen dahinter):
- Fahrbahn-Netze, Markierungen, Kreuzungsflächen, Nebenstraßen-Bänder und Wege, Brücken/Unterführungen, Schilder, Ampeln, Laternen, Parkautos, Treppen.
- Gebäude (schon), Ring-Gebäude und Wahrzeichen (heute immer da), Bäume/Wald (schon), OSM-Objekte (teils).
- Raster: Höhen 10 m, Landbedeckung, Wasserspiegel (statt `ZW` vorberechnet), Flussbett, Luftbild-Maske, Pflaster.

Kachelgröße: Daten-Pakete 2 km behalten (heute 139 Dateien; 1 km wären 4× so viele Anfragen ohne Vorteil), Netzkacheln 500 m wie heute. Detailkreis 1,75 km, Fernsicht 6 km.

## 3. Ohne sichtbares Nachladen

- Laden weit vor dem Sichtkreis (Hysterese): Daten ab 3 km, Bauen ab 2 km, Abbau erst ab 3,5 km. Bei 40 km/h sind 1,75 km gut 2,5 min Vorlauf.
- Vorladen in Fahrtrichtung: der Graph kennt die nächsten Kanten und die Runde.
- Bauen in Zeitscheiben (vorhanden), Shader je Objektart einmal vorwärmen und Neues bis fertig ausblenden (vorhanden, `lwHide`).
- Fernsicht-Stufe (grobe Häuser/Gelände bis 6 km) bleibt, Nahdetail verfeinert nur. Ring-Gebäude bekommen eine grobe Fernform.
- Vorberechnetes offline (Build) statt beim Start: gleiche Ergebnisse bitgleich prüfbar wie bei der Geländehülle (`thuelle.js`).

## 4. Schätzung Einsparung heute (Zittau so groß wie jetzt)

| | heute | nach Umbau (Schätzung) |
|---|---|---|
| Welt bauen | 11,5 s | 3,5–4,5 s |
| JS-Heap in der Fahrt | ≈1,0–1,2 GB | ≈0,55–0,7 GB |
| Download beim ersten Start Zittau | 5,9 MB Daten (im Menü) + Kacheln | ≈1,5–2 MB global + Kacheln um den Start |

Woher: Netz-Ableitungen offline −3,5 s; Wasserspiegel offline −1 s und −85 MB; Ring-Gebäude/Wahrzeichen/Treppen/Kreuzungen nur nahe −2,5 s und −60…80 MB Geometrie; Nebenstraßen-Index nur nahe −30 MB; Routing als Typed Arrays −20 MB; Kartenlayer nach dem Menü freigeben −21 MB; Häuser-/Baumindex nur Detailkreis, Fernsicht aus groben Daten −20…30 MB; Pflaster/Flussbett je Kachel −20 MB.

## 5. Erweiterung Görlitz/Löbau/Bernstadt

Fläche heute (Straßennetz) ≈14×19 km = 260 km². Erweiterung bis Löbau/Görlitz (lat 50,965–51,17, lon 14,62–15,0) ≈23×27 km = 610 km² dazu, zusammen ≈3,3× heute.
OSM-Zahlen (Overpass-Spiegel maps.mail.ru, 08.12.2026; Rechteck heute lat 50,796–50,965 / lon 14,618–14,815 gegen Erweiterung; Kanten über Teilflächengrenzen leicht doppelt, Erweiterung enthält das polnische Neißeufer mit Zgorzelec):

| | heute (Rechteck) | Erweiterung | Faktor gesamt |
|---|---|---|---|
| Gebäude | 33.200 | 52.900 | 2,6× |
| Haupt-/Landstraßen km | 227 | 510 | 3,2× |
| Wohn-/Nebenstraßen km | 392 | 766 | 3,0× |
| Zufahrten km | 235 | 608 | 3,6× |
| Wege/Pfade km | 1.600 | 2.000 | 2,3× |


Ohne Umbau wächst alles Globale mit der Fläche: `zittau.js` ≈18 MB, Welt bauen ≈30 s, JS-Heap ≈2–2,5 GB. Am iPad (Safari/Bluefy) ist das sehr wahrscheinlich zu viel (Seite wird neu geladen). Mit Umbau hängt der Speicher am Umkreis, nicht an der Fläche: Heap ≈0,65–0,8 GB (Graph ×3), Welt bauen ≈4–5 s, Daten auf dem Server ×3.

## 6. Reihenfolge (Vorschlag)

1. Netz offline vorberechnen (Routing-Graph, Ampelgraph, Kreuzungsflächen, Nebenstraßen je Kachel, Wasserspiegel), Kartenlayer freigeben. Nutzen sofort: ≈−4,5 s Start, ≈−150 MB. Risiko klein (bitgleich prüfbar).
2. Global → Kachel: Ring-Gebäude/Wahrzeichen, Treppen, Kreuzungen, Straßen-Netze, Parkautos, Raster. Nutzen: ≈−3 s, ≈−200 MB. Risiko mittel (Aufpoppen, Nähte an Kachelgrenzen), deshalb mit Schalter alt/neu.
3. `zittau.js` wie Dolomiten erst bei Wahl Zittau laden, Zittau-Daten beim Weltwechsel freigeben.
4. Erweiterung: Datenpipeline (OSM-Netz, Höhen, LoD2, Landbedeckung, Bäume) für das neue Gebiet, Netz verbinden, dann Gebiet für Gebiet.

## Langfristig: Oberlausitz + Liberec/Ještěd, später Deutschland (08.12.2026)

Ausführlich im Claude Doc, Reiter „Oberlausitz und Deutschland“. Kurzfassung:
- Heikos Ausschnitt lat 50,70–51,45 / lon 14,20–15,10 = 5.250 km² (20× heute). OSM (gleiche Abfrage, maps.mail.ru): Gebäude 393.000 (heute 33.200), Haupt-/Kreisstraßen inkl. Autobahn 4.000 km (227), Neben-/Wirtschaftswege 24.100 km (1.590), Rad/Fuß 6.100 km (620).
- Nur mit Streaming machbar. Ziel: Speicher wie Zittau nach Umbau (0,65–0,8 GB) + wenige MB Grobnetz; Server ca. 150–300 MB, Deutschland 10–20 GB (≈25 KB/km²).
- Bausteine: alles in Kacheln mit Detailstufen; Grobnetz (nur Kreuzungen, Länge, Hm) für Planung, Feinnetz nur nahe/entlang der Runde; Werkzeug „Region → Kacheln“; UTM Zone 33 + verschiebbarer Ursprung (heute flache Umrechnung um 14,74/50,85, am Ausschnittsrand >1 % Fehler O-W); Auslieferung über Cloudflare R2; Handarbeit nur für Wahrzeichen.
- Netzstufen in neuen Gebieten (Heiko 08.12.): befahrbar nur primary/secondary/tertiary, Ortsverbindungen (unclassified zwischen Orten), Ortsdurchfahrten; Ortsstraßen, Sackgassen, Autobahn nur gezeichnet (Autobahn mit Brücken/Unterführungen). Zittau bleibt voll befahrbar. Gravel/MTB später.
- Häuser-Baukasten: Form aus LoD2 (alle 16 Länder frei, BKG Stand 06/2026 58,6 Mio. Gebäude) bzw. OSM+RÚIAN in CZ; Stil aus Hauslandschaft + Zensus-Baujahr + OSM-Gebäudeart, 12–15 Stile; Landschaft aus WorldCover + Kronenhöhen Meta/WRI.
- Ještěd 1.012 m: ab Křižany 10,6 km/578 Hm/5,4 % (climbfinder); ab Kryštofovo Údolí ca. 640 Hm (Strava-Segment ungeprüft). Braucht DMR 5G (ČÚZK, 2 m) statt Copernicus 30 m und Turm-Modell.
- Reihenfolge: Übertragung → Zittau-Umbau (4–6 Versionen) → Vorbereitung UTM/R2/Netzstufen/Stile (3–4) → Löbau/Görlitz → Liberec/Ještěd → Norden (je 3–4). Gesamt 16–22 Versionen.

## Stand Umsetzung
- 0.136.0 (08.12.2026): Schritt 1, erster Teil. Gewässer-Raster dünn (SGrid, 81 → 12 MB), zsRoad-Raster bei Bedarf, Startwahl-Layer frei. Heap nach Start 1.012 → 918 MB, bitgleich. Offen aus Schritt 1: Netz-Ableitungen offline vorberechnen (−3,5 s), Routing als Typed Arrays (−20 MB).
- 0.137.0 (08.12.2026): Schritt 1, zweiter Teil. Wege-Topologie (`rgBuildWays`) und Nebenstraßen-Entscheidungen (`gtSideIdx`) aus `data/netpre.bin` (gzip 1,3 MB, Schlüssel aus Quelltext + Daten, sonst live), Wasserspiegel per Wellenfront. Welt bauen Cloud 9,9 → 8,1 s, bitgleich (`tests/tnetpre_snip.js`). Korrektur der Schätzung: Die gemessenen 3,6 s „Netz-Ableitungen“ enthielten den ersten Aufruf des Wasserspiegels (1 s, über die Treppen) und die Höhen der Nebenstraßen-Wegpunkte (0,4 s, über den Ampelgraphen); beides hängt am Gelände und wird nicht als Datei mitgeliefert (Gefahr falscher Höhen bei Geländeänderungen). Offen: Flusslinien `zfInit` (0,37 s), Routing als Typed Arrays.
- 0.141.0 (08.12.2026): Schritt 3, global → Kachel. Kachel-Verwalter `ZK` (1-km-Kacheln, Generator in Zeitscheiben, Start/Sprung sofort, Wegwerfen mit Abstand): Hauptstraßen mit Kreuzungen/Kreiseln (5 km), Ring-Bauten je RB_GEO-Schlüssel und Wahrzeichen (6,5 km). Prüfsummen aller Kacheln = alter Gesamtbau. Start außerhalb der Stadt −0,6 s und −56 MB. Schon vorher in Kacheln: Gelände, Nebenstraßen, Wege, Treppen, Schilder, Häuser, Wald (GT 500 m), Flüsse (ZF), Datenpakete (KC 2 km).
- 0.142.0 (08.12.2026): Seen und Teiche als Kacheln (1,28 km = 128 Rasterzellen, deckungsgleich mit den Wellenblöcken), Prüfsummen alt = neu.
- 0.143.0 (08.12.2026): Fahrbahnmarkierungen und Kreuzungsflächen der Nebenstraßen (mk85) als 1-km-Kacheln (Umkreis 2 km, vorab 660 → 17 ms), Ring-Gebäude in feineren Zeitscheiben (längste Scheibe 65 → 20 ms), Prüfsummen alt = neu.
- 0.144.0 (08.12.2026): Schmalspurbahn-Gleise (Umkreis 1,2 km, −15 MB Heap) und Wegbrücken (2,5 km) als Kacheln, Prüfsummen alt = neu.
- Abschluss Schritt 3 (08.12.2026): Zittauer Gebirge komplett gekachelt, soweit sinnvoll. Liste fertig/bewusst global steht in UEBERGABE.md Abschnitt 6 (Ladeumbau). Prüfung je Art `tests/tzk_snip.js` (Prüfsummen), `tests/tzkfahrt_snip.js` (60 km Kamerafahrt, Abstand beim Erscheinen, längste Scheibe je Art).
- Werkzeug Regionskacheln: `quelle/werkzeuge/region_kacheln.py REGION --holen|--osm DATEI` → `quelle/regionen/<name>/index.json` + `k_i_j.json.gz` (Straßenstücke mit Klasse/Stufe befahrbar|gezeichnet/ref/Name/Belag/Spuren/Einbahn/Brücke, Häuser mit Typ/Höhe/Geschosse/Dach, Seen, Fließgewässer, Orte). Gleiche Projektion und 1-km-Raster wie `ZK`, also nahtlos an Zittau. Fehlt noch: Lader im Spiel, Höhen (DGM) je Kachel, Haus-Baukasten.

## Machbarkeit Deutschland: Straßennetz in Kacheln (09.12.2026, Stand 0.154.0)

Heikos Frage (08.12. 22:07): Ist ganz Deutschland realistisch, wenn die Region Nord allein schon Speicher kostet? Gemessen in der Cloud, Heap nach Speicherbereinigung (`GC=1 node sitzung.js`, Chrome mit genauer Speicheranzeige; ohne `--enable-precise-memory-info` liefert Chrome gerundete, selten aktualisierte Werte):

| Start Zittau | Heap |
|---|---|
| ohne Region (`OLD_RG`) | 1.024 MB |
| 0.152.0 (Region ganz im Speicher) | 1.132 MB (+108 MB) |
| 0.154.0 (Raster kachelweise) | 1.096 MB (+72 MB) |

Region Nord = 1.784 km befahrbare Straße, 2.860 km gezeichnet, 270.000 Häuser, 2.915 km². Von den 72 MB sind ca. 17 MB Höhen-/Landbedeckungsraster (ganze Region dekodiert), der Rest Netz: Stützpunkte alle 10 m als `THREE.Vector3` (ca. 14 MB), Kantenlisten/Längen in `gnData`/`gnRG`, Wegeanbindung, Ampel-/Verkehrsraster.

**Hochrechnung** (Deutschland ca. 220.000 km B/L/K, Straßendichte wie hier 0,64 km/km²):
- So wie bis 0.152.0 (alles global): ca. 50 KB/km → 11 GB. Nicht machbar.
- Mit 0.154.0 (nur die zwei Raster gekachelt): ca. 30 KB/km → 6–7 GB. Weiter nicht machbar, weil die Geometrie selbst noch global ist.
- Zielbild: global nur ein Grobnetz (Knoten an Kreuzungen, Länge, Klasse, Höhenmeter, vereinfachte Linie 1 Punkt/100 m als Int16 in Typed Arrays): ca. 70 Byte/km → **15–20 MB für ganz Deutschland**. Feinnetz (10-m-Punkte, Raster, Anbindung) nur in Kacheln um den Fahrer: 20 km Umkreis ≈ 800 km Straße ≈ 25 MB, egal wie groß die Karte ist. Gelände ebenso gekachelt (25-m-Höhen + 20-m-Landbedeckung ≈ 6 KB/km² → 20 km Umkreis ≈ 7 MB). Damit läge Deutschland beim Speicher etwa da, wo heute Zittau + Region liegen. **Technisch machbar, aber nur mit dem Umbau unten.**
- Dateien: Netz ≈ 0,9 KB/km, Häuser ≈ 26 Byte/Haus, Höhen ≈ 1,2 KB/km² → Deutschland grob 0,2 GB Netz + 1–1,3 GB Häuser + 0,4 GB Höhen ≈ 2 GB. Zu groß für GitHub Pages (1 GB je Seite) → Auslieferung über Cloudflare R2 (oder ähnlich), Spiel lädt nur Kacheln in der Nähe.
- Projektion: heute flache Umrechnung um Zittau (14,74/50,85). Bei 500 km Entfernung > 5 % Maßstabsfehler Ost–West und Float32-Zittern weit vom Ursprung → UTM-Zonen 32/33 mit verschiebbarem Ursprung nötig, bevor es über Sachsen hinausgeht.

**Gemacht in 0.154.0:** 16-m-Straßenraster `XH` (für `xrNear`) und 40-m-Segmentraster `d.sh` (für `gnNear`, Geländeanschluss, Wegeanbindung) enthalten Regionsstraßen nur noch je 1-km-Kachel, beim ersten Zugriff gebaut, ab 4 bzw. 5 km wieder frei (`xhEns`, `shLazy`, Alt `OLD_XHLAZY`/`OLD_SHLAZY`). Ergebnisse bitgleich zum Gesamtraster (`tests/txhlazy_snip.js`, `tests/tshlazy_snip.js`, je 0 Abweichungen). Im Speicher statt 392.000 bzw. 283.000 Einträgen nur noch ca. 2.000–4.000.

**Langfahrt (Kamera alle 1,5 km, Heap nach GC, `tests/tlangfahrt_snip.js`):** Zittau → B178 → Löbau → Görlitz → Bautzen, 88 km.
| Stand | Heap Start → Ende | Verlauf |
|---|---|---|
| 0.152.0-Raster (`OLD_XHLAZY`/`OLD_SHLAZY`) | 1.117 → 1.224 MB | stetig +1,2 MB/km |
| Raster kachelweise, sonst wie vorher | 1.097 → 1.211 MB | stetig +1,3 MB/km |
| 0.154.0 komplett | 1.118 → 970 MB | ab km 8 flach 940–971 MB |
Hin- und Rückfahrt Zittau–Görlitz–Zittau (64 km): vorher zurück am Start 1.243 MB (Start 1.089), mit 0.154.0 1.037 MB (Start 1.103, Startpunkt hat mehr Kacheln vorgeladen).
Zwei Lecks gefunden: (1) Merkliste `ZGP.m` (befestigter Boden) wuchs mit jedem Geländepunkt der Region (`OLD_ZGPCAP`), Höhenmerkliste `GT.mh` ohne Grenze; (2) **three r187 hält entfernte Objekte fest**: jedes gezeichnete Objekt hängt als RenderObject an der 'dispose'-Liste seines (geteilten) Materials und des Lichtknotens; Kacheln geben nur die Geometrie frei → Objekt, Geometrie und Puffer blieben erreichbar (Heapabbild-Vergleich: +133 MB `JSArrayBufferData` auf 64 km). Fix: Objekt außerhalb der Szene mit freigegebener Geometrie bekommt ein eigenes 'dispose'-Ereignis (`OLD_ROLEAK`). Werkzeuge: `tests/tleak.js` (Stichproben-Profil oder `SNAP=/tmp/hs` Heapabbilder), `tests/tcache_snip.js` (alle globalen Merklisten vor/nach). Das Leck (2) betraf vermutlich alle Welten schon länger, fiel aber bei kurzen Runden kaum auf.

**Noch global (Reihenfolge der nächsten Versionen):**
1. Höhen/Landbedeckung der Region als 2-km-Kachel-Dateien (wie die Hauspakete), statt ganze Region dekodiert (−17 MB hier, für Deutschland Pflicht).
2. Geometrie der Regionskanten: Stützpunkte als Typed Arrays je Kachel, Kante lädt ihre Punkte erst bei Bedarf (wie `RGE`/`rgPts` bei Nebenstraßen) und gibt sie fern wieder frei. Dazu müssen ca. 50 Stellen, die heute beim Start über alle Kanten laufen (Kurvenglättung, Kreuzungsflächen, Einbahn, Ampeln, Netzverkehr, Karte/Minikarte, Fernsicht, Wegweiser …), auf „nur Zittau + Kacheln in der Nähe“ oder auf das Grobnetz umgestellt werden. Größter Einzelschritt, 2–3 Versionen.
3. Grobnetz für die Planung (Zufallsrunde, Ziel-Routing, Höhenprofil): Kreuzungsgraph + vereinfachte Linie, global; feine Strecke wird entlang der Runde nachgeladen.
4. Netz-Fenster im Spiel: Abbiegemöglichkeiten, Netzverkehr, Kreuzungsflächen, Schilder entstehen je Kachel und verschwinden wieder (heute einmal beim Start).
5. UTM + verschiebbarer Ursprung, Auslieferung R2, Werkzeug `region_nord.py` → allgemeines `region.py` je Bundesland.
Schätzung: 6–10 Versionen bis zum Nachweis „Speicher flach bei beliebiger Kartengröße“.

## Runden-Welten: Probe Osterzgebirge (ERZTALER), 13.12.2026

**Stand 0.260.0 (14.12.2026):** 100-km-RTF gebaut als Welt `erz` (nur Admin). Weg der Daten: `werkzeuge/erz_overture.py` (Overture Maps von S3 statt Geofabrik/Overpass, beide aus der Cloud gesperrt) → `werkzeuge/erz_bau.py` (Map-Matching, Glättung, Kanten, Nebenstraßen nur sichtbar, Häuser, Raster, Satellit) → `quelle/erz/` → `build_gpu.py` schreibt `data/erzgebirge.js`. Ganzer Korridor liegt als eine Datei vor (9,7 MB), noch nicht in Kacheln gestreamt; reicht bei 100 km (Welt bauen 7 s, Grafikspeicher wie Dolomiten). Für 150/230 km oder mehrere Runden im selben Netz: Daten je Runde in Kacheln teilen.

Nur Recherche, kein Code. Heikos Strategie (13.12.): Dreiländereck/Zittau bleiben offene Welten; neue Gebiete als Runden-Welt (Korridor um eine Strecke), Auswahl Bundesland → Region → Runde. Bau erst nach dem Thread „Ruckelfreien Weltstart“.

**Veranstaltung:** ERZTALER, Radteam Tharandter Wald / SG Kurort Hartha, Start/Ziel Grundschule Kurort Hartha, jährlich Anfang Juni (2026: 06.06., 668 Starter), kein Rennen. Offiziell: Marathon 230 km/3.300 Hm, 200/2.700; RTF 150/2.250, 100/1.350, 80/1.100, 60/750, 40/550 (+ Offroad 20–120 km).
**GPX:** ZIP aller Strecken auf radteam-tharandterwald.de (Seite veranstaltungen/erztaler, `wp-content/uploads/2026/04/ERZTALER_Strecken_2026.zip`). Aus der Claude-Cloud gesperrt, über die Higgsfield-Sandbox ladbar. RTF/Marathon-Dateien von 02/2023, Punktabstand bis 900 m → Strecke per Map-Matching aufs OSM-Netz legen, GPX nur als Vorgabe.
**Verlauf 100 km:** Kurort Hartha – Grillenburg – Pretzschendorf – Frauenstein – Neuhermsdorf – Cínovec/Zinnwald (Kamm, ~880 m) – Altenberg – Oberbärenburg – Dippoldiswalde – Tharandt.

**Größe** (eigene Auswertung, OSM-Gebäude über Overpass-Spiegel):
| Runde | Korridor ±1 km | Häuser ±1 km | gemeinsam mit 100er | Korridor zusätzlich |
|---|---|---|---|---|
| 100 km | 191 km² | 17.000 (±500 m 13.100) | – | – |
| 40 km | 76 km² | 5.300 | 62 % | +22 km² |
| 60 km | 103 km² | 6.800 | 64 % | +29 km² |
| 80 km | 161 km² | 13.900 | 81 % | +28 km² |
| 150 km | 244 km² | 20.800 | fast ganze 100er (+31 km eigene) | +53 km² |
| 200 km | 330 km² | 32.900 | 59 % | +139 km² |
| 230 km | 372 km² | 40.400 | 48 % | +190 km² |
40–150 zusammen ca. 300 km². Vergleich: Zittau-Kern ~260 km²/33.000 Häuser, Dreiländereck ~3.200 km²/~300.000.

**Entscheidung Heiko 13.12.2026:** erst 100 km, dann 40/60/80, später 150. 200/230 offen (brauchen CZ-Höhen DMR 5G + RÚIAN, Müglitztal).

**Bauhinweise:**
- **Regel Heiko 13.12.2026 23:10:** nur die Strecke befahrbar, auch in Ortschaften nur die Hauptstraße der Runde; alle Nebenstraßen nur gezeichnet (sichtbar, nicht befahrbar). Vorgegebene Strecke wie beim RTF, freies Fahren bleibt dem Dreiländereck. Bei mehreren Runden im selben Netz ist jeweils nur die gewählte Runde befahrbar.
- „Vorab gebaut“ = Daten/Kacheln offline fertig, beim Fahren gestreamt; nicht die ganze Geometrie gleichzeitig im Speicher.
- Detail ±0,5–1 km, grobes Ferngelände bis 10–15 km (Kammblick, wie Dolomiten-Panorama), sonst wirkt der Kamm wie eine Insel.
- Eigener Weltursprung (ca. 13,65 °O / 50,85 °N), Erzgebirge liegt ~78 km westlich vom Zittauer Ursprung.
- Vorhandene Werkzeuge: `region_kacheln.py`/`region_nord.py` (Netz, Höhen, Landbedeckung), LoD2 Sachsen/haus_quellen, Overture. Neu: Rahmen Runden-Welt, Menü Bundesland → Region → Runde, Wahrzeichen von Hand (Frauenstein, Altenberg, Tharandt). Schätzung 5–8 Versionen.
- Name: Runde nach der echten Strecke, ohne Logos des Veranstalters.
