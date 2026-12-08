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
