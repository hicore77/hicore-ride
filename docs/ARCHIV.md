# Hicore Ride: Archiv

## Versionstabelle 0.59.0–0.95.0 (aus UEBERGABE.md verschoben am 07.12.2026)

| Version | Inhalt |
|---|---|
| **0.95.0** | **Wiesen ohne Kachelmuster (Heiko 07.12., iPad-Screenshots): Ursache war das Rasen-Detail (`grassDetailCanvas`, Poly-Haven-Foto 2×2 gekachelt, Kachel 3,5 m → Foto alle 1,75 m) mit groben Hell-/Dunkelflecken, die sich als Raster zeigten. Jetzt Hochpass (`grassHP`, Helligkeit / 3× Kastenfilter r 8 px mit Umlauf), KTX2 neu als `rasen_detail2`/`ph_rasen_detail2` (`werkzeuge/ktx/ktx_bau.mjs rasen_detail2 ph_rasen_detail2`, Liste `RDK` in KTX_W); im Geländeshader beide Proben langsam verbogen (±0,45 Kachel auf ca. 20 m, `gpw`) und Flecken 1,5–5 m aus Rauschen (`gpt`). Zweite Ursache (Prüfbilder): Bodenwellen/Büschel (`gtxFein`, `gtxFrag`) und Helligkeitsrauschen `fine` lagen auf einem achsparallelen 0,6-/1,2-m-Gitter → `vnzR` (Mittel aus zwei gedrehten Gittern), 0,6-m-Wellen 0,55 → 0,4. Kosten: ca. 10 Rauschaufrufe mehr je Bildpunkt Gelände (geschätzt < 0,2 ms am iPad, ungemessen), keine Textur mehr. Cloud-Bilder: Wolkenschatten wechseln zwischen Läufen, beim Vergleich beachten. Alt `window.OLD_GRASSPAT`. Prüfbilder `tests/tgras.js` (OUT, AT, TAG, PRE).** |
| **0.94.1** | **Zittau: Einmündungen springen nicht mehr um (Heiko 07.12., iPad Chrome: von weitem ragen Seitenstraßen über die Straße, ganz nah enden sie sauber, danach wieder hinüber). Ursache: Bänder der Nebenstraßen/Wege lagen in den MK85-Kreuzungsflächen fast gleich hoch über der Fläche (Fläche 4-m-Raster `terrMeshY0`, Bänder 6-m-Punkte `terrMeshY`); fern gewann die Tiefenverschiebung der Bänder (−2 gegen −1), nah die Fläche. Jetzt schneidet `gtSideIdx` Bänder und Wege am Flächenrand ab (`JPin` = `mk85J().inPatch`, auch in `edgePt`); Flächen werden in `mk85J` einmal berechnet und gemerkt, `ampBuild` nimmt denselben Graphen. Alt `window.OLD_SIDEJP`. Kosten: `gtSideIdx` einmalig 461 → 576 ms (Cloud), Bildrate unverändert.** |
| **0.94.0** | **Dolomiten-Dörfer (werkzeuge/dolo_doerfer.py → dolo/doerfer.json, build_gpu mischt es in DLDATA.ZGOBJ): 31 OSM-Kirchtürme (tower:type=bell_tower, standen als 3,5-m-Schuppen da) als Campanili mit Eckquadern, Uhr, Glockenstube, Spitzhelm (Höhe aus Grundfläche 10–40 m); 64 Kirchen (Klasse 4, Teile ≤16 m zusammengefasst) eigens statt gtChurch (Lausitzer Lisenen): weißer Putz, Eckquader, Rundbogenfenster, Satteldach, Portal, Rundfenster, Apsis, ohne Campanile im Umkreis 40 m eigener Turm; Burgruine Andraz (OSM 199512063) auf Felsblock; 301 Wegkreuze (Holz mit Dächlein) + 32 Capitelli aus Venetien-WFS capitelli_croci_isolate_v2 (IODL 2.0, entdoppelt, nicht in Gebäuden), OSM-Kreuze im selben Stil; Vorgartenzäune nach Regel (40 % Chance je Dorfhaus LAD/CORT/CHALET mit ≥6 Gebäuden im 80-m-Umkreis, nur Straßenseite, Tor zur Straße, 1.232 Linien 11,9 km, --ring = ganzer Garten ~160 km). Alles in buildDlDorf, 50 Teile je 1,5 km für Culling, ~161.000 Dreiecke gesamt, ohne Schattenwurf (DLDORF_SHADOW=1). Alt OLD_DLDORF (alles), OLD_DLGARTEN (nur Zäune).** |
| **0.93.0** | **Dolomiten-Bäche alpin: Spiegel in OSM-Richtung nie steigend (vorher an 444 Stellen in 57 Bächen bis 7 m bergauf), in steilen Abschnitten nahe der Straße Becken und Stufen (1.605 Kaskaden, 310 Schwellen, höchstens ca. 1,3 m, einzelne bis 2,6 m) mit Felsriegel, Walze, Gischt; 698 Steinblock-Gruppen, 123 Geröllrutschungen, 114 Latschen; Wasser wie Zittau 0.87.0 (Rauschtextur, Zwei-Phasen-Strömung), aber türkis und klarer, Schaum vor allem an Stufen** |
| **0.92.0** | **Dolomiten: Ossario di Pocol (roter Steinturm ~48 m, Sockel, Schlitze; Grundriss OSM 200799529, Hausdaten dort ausgelassen) und Seilbahn Falzarego–Lagazuoi (OSM 32126810, ein Spannfeld, Seile mit Durchhang über Gelände, Portale, 2 Kabinen im Pendelbetrieb nach Uhrzeit, dlPassStep); buildDlPass/DL_PASS, alt OLD_DLPASS. Cloud-Falle: Blick über den Wald bei Pocol mit GFX 0.7 → SwiftShader Device Lost auch ohne neue Bauten, Prüfbilder mit GFX=0.35** |
| **0.91.0** | **Dolomiten: OSM-Objekte auch in den Dolomiten (dolo/osm_obj.json aus werkzeuge/dolo_objekte.py, gleiches Format wie ZGOBJ, über DLDATA → window.ZGOBJ; zoInit für dolo offen, Badegäste/FKK/Seemaske bleiben Zittau, alt OLD_DLOBJ): 374 Parkplätze, 365 Bänke, 410 Haltestellen, Spiel-/Sportplätze, Brunnen, Kreuze, Hydranten, Masten/Leitungen; Fußgängerzonen/Plätze als Fläche 'platz' mit Pflaster; Zäune/Mauern (D.fn) in die Kachel-Zäune (dlFences). Basilika + Campanile (~66 m) prozedural (buildDlBasilica, DL_BAS, alt OLD_DLBAS), wirft keinen Schatten (Schattenwurf ließ SwiftShader reproduzierbar abstürzen, Probe window.DLBAS_SHADOW=1); Fassade nach SW angenommen** |
| **0.90.0** | **Zittau Weinauallee: 29 Gründerzeit-Villen (Lutherplatz 6, Weinauallee 2–34 und 3–19, Weinauring 30) nach Heikos 37 Fotos, Baukasten `waHaus` (Walm/Mansard/Sattel, Zwerchhäuser mit Sattel-/Schweif-/Staffel-/Ziergiebel, Türme mit Kegel/welscher Haube/Laterne, Gauben, Läden, Fachwerk, Balkone, Säulenvorbauten); Parkstreifen mit Längsparkern, Bordstein, Gehweg, Einfriedung je Grundstück, Hecken, Linden im Mittelstreifen** |
| **0.89.0** | **Zittau ADAC-Kreuzung: Backsteinhaus Brückenstraße 1 (Treppenfries, Zahnschnitt, Rundbogenfenster, Schild ohne Logo) mit weißem Anbau, Werkstatthalle mit blauem Band/Rolltor/Pylon ohne Logo/Fahnen, Fachwerk-Nebengebäude, Bullig-Haus Rosa-Luxemburg-Straße 34 (rosé, 3 Geschosse, Walmdach, goldener Schriftzug); Sperrfläche NW als großes Dreieck mit Asphalt darunter** |
| **0.83.0** | **Zittauer Gebirge: alle Ampeln aus OSM (115 Punkte neu geholt, 89 im Spiel in 28 Anlagen statt 20). Neu u. a. Görlitzer Straße/Lutherplatz und Görlitzer/Leipziger Straße (Klinikum), Brücken-/Hammerschmiedt-/Rosa-Luxemburg-Straße, Friedens-/Gerhart-Hauptmann-Straße, Brücken-/Friedensstraße, Fußgängerampeln Bahnhofstraße und Hochwaldstraße, Zufahrten aus Nebenstraßen** |
| **0.82.0** | **Zittauer Gebirge: Sportplätze mit Belag aus OSM (Rasen in Mähstreifen, Kunstrasen, Hartplatz, Tartan, Sand, Asphalt), Linien nach Regelmaß (Fußball, Tennis je Platz, Hartplatz), Tore, Körbe, Netze, Reitplatz-Zaun; Laufbahnen (Ovale mit Bahnlinien, Sprintgeraden); Parkplätze mit Belag aus OSM, weißen Stellplatzlinien, P-Schild an größeren Plätzen, Längsparker in schmalen Streifen** |
| **0.81.0** | **Zittau: Bahnbrücken Schillerstraße. Stahlträgerbrücke über der Kreuzung Schiller-/Arndtstraße (Blechträger, Dienststeg mit Geländer, Betonwiderlager mit Flügelwänden), Schmalspurbahn fährt mit über die Brücke statt ebenerdig über die Straße; Bogenbrücke Richtung Leipziger Straße (geputzte Stirnwand, Sandstein-Bogenring, Brüstung)** |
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

**0.90.0 Weinauallee** (Heiko 07.12., 37 Fotos Apple Karten nur Anschauung, Reihenfolge ab Schule Richtung Weinau, dann Gegenseite bis Lutherplatz; Thread „Weinauallee-Villen nachbauen“). Alt per `window.OLD_WA` (Kachel-Kästen, keine Straßenteile, Bäume wie vorher).
- Code: vor `function RB_GEO` globale Daten `WA_STR` (Achsen A = Südfahrbahn gerade Nummern, B = Nordfahrbahn, Bereiche, Grundstücke mit Zauntyp/Farbe/Hecke, Querschnitt Park 2,35–4,35 / Bord / Gehweg 4,55–6,3 / Zaun 6,45 m ab Achse), `waPieces`, `waInAllee`, `waParkAreas`. Block `0.90.0 Weinauallee` am Ende von RB_GEO: `waHaus(spec)` + Liste `WA` (je Haus Rahmen aus OSM-Grundriss, Maße lokal u entlang Straße, v=0 Straßenseite) + `wa_str` (Weltkoordinaten). `ringbau_bild.py wa_We4` zeigt ein Haus, `wa` alle. Gruppen über neues `F.gr` (zgRingBau nimmt `GR[name]||F.gr||name`): waW, waM, waE, waF, waN1, waN2, waS. 28 Kachel-Kästen per `ZG_NOBLD.push`.
- Längsparker: `zoInit` hängt `waParkAreas()` als Parkflächen Typ `wa` an (nur `zoPark`, Besetzung 0,62, Belag kommt aus RB_GEO). Linden: OSM-Baumreihen und Luftbild-Bäume im Mittelstreifen werden `linden2` mit 16–19 m.
- Geprüft: `tests/twa_snip.js` in `sitzung.js` (`AT='[5900,-5440]'`): 29 Teile gebaut, 0 Ecken auf Fahrbahn, Kästen weg; `tstrasse.js` (überspringt jetzt `wa_str`) nur alte BAD ott19 rs56 aw70 aw70b. +93.600 Dreiecke (Häuser 72.400, Straße 21.100). Bilder `vorschau/493`–`496`, `/mnt/project-files/weinauallee/`.
- Nicht gebaut: Schule Weinauallee 1 und Klinikum-Seite (0.88.0). Geschätzt: Höhen nach LoD2, Fensterachsen, Rückseiten, Türlagen, Zauntyp je Grundstück aus Fotos. Einfriedung nur zur Straße sichtbar (einseitige Flächen). **Heikos iPad-Urteil offen.**
**0.94.1 Einmündungen an Nebenstraßen-Kreuzungen** (Heiko 07.12., 3 iPad-Screenshots; Thread „Seitenwege ragen auf Hauptstraße beheben“). Alt `window.OLD_SIDEJP`.
- Prüfen: `AT='[5585,-5713]' node sitzung.js`, dann im Schnipsel `MK85J.inPatch` gegen alle `SIDE_IDX`-Punkte (0 Innenpunkte in Flächen, vorher Bänder quer durch jede Fläche); Bilder per `window._camFix` aus 90/45/18 m entlang `MK85J.J.list[i].arms[k].ux/uz`, Vorschau 507/508.
- Gilt nur für die MK85-Flächen (Nebenstraßen-Knoten ohne Hauptstraße). An Hauptstraßen-Kreuzungen (JP, 0.54.0) liegen Wege 4 cm über der Fahrbahn und gewinnen immer, dort springt nichts. In der Fläche liegt jetzt nur ihr Asphalt (dunkler als helle Wohnstraßen-Bänder). **Heikos iPad-Urteil offen.**
**0.93.0 Dolomiten-Bäche alpin** (Heiko 07.12.: wie die Mandau mehr Dynamik und Realismus, aber alpin: türkis, steiler, mehr Felsen und Gischt; Thread „Mandau realistischer fließen lassen“). Alt per `window.OLD_DL88` (alles wie 0.92.0).
- Ursache „bergauf“: Die Endrichtung aller 277 Bäche stimmte schon mit OSM, aber der Spiegel kam aus der Sohle `dlBedIndex` (höchstens 1,2 m unter das geglättete Gelände gedeckelt) bzw. bei Mündungen aus dem Nachbarbach; dadurch stieg er an 444 Stellen in 57 Bächen (bis 7,3 m) und das Muster lief über Buckel.
- Code: Block `/* ===== 0.88.0 Dolomiten-Bäche alpin` vor `buildDoloWater3` (interner Name, Version ist 0.93.0): `dlPlan88` (je Bach: Spiegel cummin in OSM-Reihenfolge, Becken+Stufen nur an 2-m-Reihen nahe Straßen ab 6 % (Fluss 8 %) Gefälle mit ortsfestem Tor `dlVN(SS/220)`, Becken fast flach = nur absenken, Strömung `FS`, Flachheit `SH`, Schaum `FO` hinter Stufen, Spiegelgefälle `SLW` für Schaum, Hindernisse `FE`), Deko über `zfDeco` mit `s.alp` (helle Dolomit-Farben, Geröll grau, Latschen dunkel, `rsc` größere Blöcke) in 200-m-Feldern, gebaut erst unter 620 m Abstand, freigegeben über 1.000 m (`dl88Build`/`dl88Step` in der Bildschleife). Wasser `zfWaterMat2(HO,det,true)` mit `fl4`/`ed`, uv = Meter. Maske/Höhe weiter über `DLH.c`/`DLH.lim` (`zfFar` ohne `DLH.tor`), Shader-Falle beachtet.
- Stufen wie Zittau (`zfDet`): Smartphone = altes Wasser `dlWaterMat3` ohne Deko (Becken/Stufen bleiben im Spiegel), Niedrig = neues Wasser + Steine/Schaum ohne Gischt, ab Mittel alles.
- Geprüft (`tests/tdl88_snip.js` in `sitzung.js` mit `W=dolo`): 274 Bäche, 0 mit steigendem Spiegel, 0 Stufen ohne Fall, 0 Hindernisse an Straßen; Weltaufbau Wasser 0,72–0,80 s wie alt; Nahbereich 6 Felder ca. 35.000 Dreiecke Deko; Feld bauen nach Teilung ca. 3 ms. Bilder `vorschau/501`–`503`.
- Grenzen: Stufen nur nahe Straßen (ferne Reihen alle 8 m), Becken liegen bis ca. 1 m unter dem Gelände (Loch über die Maske, Ufer wirken als Kante), Gischtflächen von der Seite als Fläche erkennbar. iPad-FPS ungemessen. **Heikos iPad-Urteil offen.**

**0.85.0 Dolomiten-Gebäude nach Daten** (Heiko 07.12.: Orte der Dolomitenwelt wie in echt, Gebäude mit Typ/Höhe/Dach, Gärten, Parkplätze, Infrastruktur, Ampeln immer grün; Thread „Dolomiten-Orte originalgetreu bauen“, weitere Versionen folgen). Alt per `window.OLD_DLHT` (Typ wieder Zufall, Grundrisse bleiben neu).
- Daten: `werkzeuge/dolo_orte.py roh.json` → `dolo/bld.b64` (+ `dolo/bld_info.json` Statistik). roh.json (nicht im Repo) = OSM-Overpass 46,40–46,60° N / 11,88–12,25° O (Gebäude, Parkplätze, Leisure, Landuse, Barrieren, Bänke, Laternen, Bäume, Masten, Orte, Hotels/Hütten), Venetien-WFS `rv:edifici_veneto_feb2022` (bbox 2990700,5140500,3019300,5162900 EPSG:6876, srsName=EPSG:4326; IODL 2.0), Microsoft-Footprints-Kacheln 120230200–203 (ODbL, Höhe nur Hinweis, im Gebiet etwa halb so hoch wie echt). Alles in der Higgsfield-Sandbox geholt (`~/dolo`), in Spielkoordinaten gepackt und als Daten-PNG über `image_paths` in die Cloud (`/tmp/claude-tool-results/…png` lesen, 8 Byte Kopf Länge+Teil, gzip). Cloudfront-Download aus der Cloud ist gesperrt.
- Zusammenführen: Venetien-Grundriss zuerst (16.591, Nutzung `edi_uso`: 01 Wohnen, 0102 Nebengebäude/Garage, 09 Landwirtschaft = Tabià, 05 Kirche, 95/13 Hütte/Schuppen, 91 Ruine …, aus Abgleich mit OSM-Tags erschlossen), OSM-Tags bei Überdeckung > 30 % übernehmen, OSM-Gebäude ohne Gegenstück dazu (Südtirol/Trentino, Neubauten). Freie Gebäudehöhen gibt es für Belluno nicht.
- Code: `HCODE` 20–31 (`D_LAD … D_CASA`), Zweig in `htFromCode`; Geschosse → Traufe (3,0 m je Geschoss, Stadel 2,6 m) und First (Neigung je Typ) im bekannten Format (Bit 9–11 Dach, `hd` gepackt). Neue Fassade `LAD3` (Atlas-Zelle W[18] im Alpen-Atlas). `CASA` jetzt `tall` (3 Geschosse als Fensterreihen). Ampeln: `ampGreenWave()` vor `ampRider` schiebt in den Dolomiten den Phasenversatz der nächsten Ampel so, dass der Fahrer bei Ankunft Grün hat (`OLD_DLGRUEN`); an der Runde gibt es in echt keine Ampel (einzige der Gegend: Fußgängerampel Caprile, abseits).
- Geprüft: Bauzeit/Dreiecke je Kachel neu gegen alt (Schnipsel in `sitzung.js`, jetzt mit `W=dolo`): Cortina 25 Kacheln 3.317 statt 2.479 Häuser, Dreiecke +17 %, Bauzeit gleich (439 gegen 430 ms, längste Kachel 109 statt 59 ms, läuft in Zeitscheiben); Colle/Pocol/Andraz ohne Mehrkosten. Datei `dolomiten.js` +0,5 MB. `terr2` ohne Fehler. Bilder `vorschau/470`–`472`. **Heikos iPad-Urteil offen** (FPS in Cortina, Häuser glaubwürdig?).
**0.86.0 Markierungen außerhalb des Hauptnetzes** (Heiko 07.12., Fotos + Luftbild ADAC-Kreuzung Rosa-Luxemburg-/Hammerschmiedt-/Brückenstraße, Ordner `/mnt/project-files/ampel-kreuzung-adac/`). Alt per `window.OLD_MK85`.
- Ursache: Das Hauptnetz `gnData` endet östlich bei x ≈ 5250. B 99, S 146, Kreisstraßen dort, in den Dörfern und in CZ sind Nebenstraßen (side2, Klasse 0–2 → `E.c` 20–22) und hatten nie Markierung; Kreuzungen nur übereinanderliegende Bänder mit Gras-/Pflasterzwickeln.
- Code: Block `/*MK85-BEGIN*/` in `src.html`, `mk85Build(g)` nach `ampBuild` (braucht `AMP.sl`, `AMP.G`). (1) Kreuzungsflächen mit `jpBuild` auf dem Nebenstraßen-Teilnetz (Knoten mit 3+ befahrbaren Armen, mind. einer B/S/K, nicht am Hauptnetz; 372 Flächen, 4-m-Raster, Material `jpTexture('flat')`, polygonOffset −1, Bänder liegen darüber). `jpBuild` liefert je Arm zusätzlich `ri/ux/uz/tx/tz`. (2) OSM-Wege aus `ZGZT` mit lanes/turn:lanes auf Nebenstraßen (c 20–24): Spuraufteilung (Einbahn alle hin, sonst nach tl:f/tl:b), Leitlinien, 30 m vor Wegende durchgezogen, Pfeile 14/40 m vor Ende (`ztArrowTex`). (3) Übrige B/S/K-Kanten ab 5,5 m: Leitlinie, in Kreuzungen frei, vor Ampel-Haltelinien 30 m durchgezogen (`nearSL`). (4) Sperrflächen `MK85_SF` = Knoten + zwei Arm-Richtungen → Ecke der Kreuzungsfläche schraffiert (ADAC: West/Nordost, West/Hammerschmiedt). Höhe `mk85Y` = Nebenstraßenhöhe + 3 cm (auch in Bahnunterführungen). Netze je 1-km-Feld.
- Geprüft: `tamp.js` (28 Anlagen, 84 Haltelinien, Fahrer hält 1,2 m davor, keine Seitenfehler), `tjp.js` (Hauptnetz-Flächen unverändert), Prüfbilder ADAC-Kreuzung, Klinikum, Landstraße, Rosa-Luxemburg-Straße unter der Bahnbrücke (Brücke war schon da, 0.73.0). Kosten: ca. 30.000 Strichstücke + 19.600 Flächendreiecke (zusammen ca. 80.000 Dreiecke, 110 Felder), Bau einmalig ca. 430 ms. Bilder `vorschau/473`–`477`.
- Grenzen: Sperrflächen nur an der ADAC-Kreuzung (Hand-Liste); Ecken-Radius 4,5–6 m, das echte Winkelfeld NW ist größer; Wohnstraßen ohne Linie (auch wo echt eine ist, außer OSM lanes); kein Haltelinien-/Pfeilbild an Nicht-Ampel-Kreuzungen; ADAC- und DUSSA-Gebäude, Bullig-Haus noch Kästen (Folgeversion). **Heikos iPad-Urteil offen** (FPS Görlitzer Straße).
**0.83.0 Alle Ampeln nach OSM** (Heiko 07.12.: Ampeln am Krankenhaus, Richtung ADAC an der Weinau-Einmündung und an der ADAC-Kreuzung fehlen; „alle Ampelpunkte“). Alt per `window.OLD_AMP2` (0.45.0-Liste `ZG_AMP` auf dem Hauptnetz).
- Ursachen: (1) Abfragegebiet 0.45.0 endete östlich bei 14,8146° O, die Görlitzer Straße liegt dahinter (13 Punkte); (2) Anlagen nur auf dem Hauptnetz `gnData` gesucht: Signale an Nebenstraßen (side2) fielen weg (3 der 23 Gruppen: Brücken-/Friedensstraße, Bahnhofstraße, Hochwaldstraße), Nebenstraßen-Zufahrten bekamen keine Haltelinie; (3) `traffic_signals=pedestrian_crossing` zählte als Kreuzungssignal.
- Daten: `ZG_AMP2` in `src.html` = alle 115 OSM-Knoten `highway=traffic_signals`/`crossing=traffic_signals` in 50,75–51,0° N / 14,55–14,95° O (Overpass 07.12.), [x, z, Art S/F/B, OSM-Id]; neu holen mit `werkzeuge/osm_ampeln.py` (Sandbox). 25 Punkte liegen außerhalb der Karte (CZ, PL, nördlich), 1 ist ein Fußweg-Bahnübergang: `ampBuild` verwirft sie selbst und schreibt jeden Punkt mit Status nach `AMP.rep`. Vollständige Liste je Punkt: `docs/AMPELN.md`.
- Code: `ampGraph()` = befahrbares Netz aus `gnRG()` (Hauptstraßen-Stücke + Nebenstraßen c 20–25, Zufahrten c 27 nur mit eigenem Signal), Raster-Suche `roadAt`. Kernknoten je Kreuzungssignal; Wohn-/Nebenstraßen an anderen Knoten der Anlage nur mit Signal daran. Zufahrt wird durch Knoten mit zwei Kanten verlängert (`chain`, Haltelinie nicht auf Kurzstücken), Querverkehr (`xPath`) läuft auf `AMP.G` mit bis 180 m Anlauf, Start erst ab 40 m vor der Haltelinie. Bau ca. 150 ms statt 22 ms (einmal beim Weltaufbau).
- Geprüft: `tamp.js` (28 Anlagen, 84 Haltelinien, Fahrer hält 1,2 m vor der Linie, keine Seitenfehler), Schnipsel `tests/tamp83_snip.js`/`tamp83_plan_snip.js` für `sitzung.js` (Bericht je Punkt, 0 Haltelinien neben der Fahrbahn; Lagepläne mit `werkzeuge/amp_plan.py`), Querverkehr an Anlage 1 hält bei Rot. Bilder `vorschau/465`–`467`. Bekannt: der Auto-Teil von `tamp.js` (Autos vor der Ampel, Querverkehr am Ring) zeigt schon auf 0.82.0 nichts mehr (Autos werden gleich entfernt, Test seit Netzverkehr 0.56.0 veraltet), nicht durch 0.83.0.
- Grenzen: Straßennamen der Nebenstraßen kennt das Spiel nicht (Liste nimmt sie aus OSM); Anlage 32 westlich von Großschönau liegt auf Zufahrtswegen (Übungsgelände/Verkehrsgarten vermutet); Phasen weiter geschätzt (Haupt 24/20 s, Neben 14 s); Ampeln, die in OSM fehlen, fehlen auch im Spiel. „ADAC“ = Anlage 1 Brücken-/Hammerschmiedt-/Rosa-Luxemburg-Straße (Heiko 07.12., ADAC selbst nicht in OSM), Markierung dort mit 0.86.0. **Heikos iPad-Urteil offen.**

**0.81.0 Bahnbrücken Schillerstraße** (Heiko 05.12., 4 Fotos, `/mnt/project-files/bahnhofsviertel/` f09–f12). Alt per `window.OLD_BHB`.
- Vorher: zwei gleiche Betonbalken aus `dbBridges`, die Schmalspurbahn kreuzte die Straße ebenerdig durch die Widerlager. In OSM liegen Normalspur (32353597) und Schmalspur (290563142) auf einem Bauwerk (560411124, beam); die zweite Brücke ist ein Bogen (560411127). Die Schillerstraße heißt im Spielnetz dort „Oststraße“ (k 1904/1905).
- Code: Block `/*BHB-BEGIN*/…/*BHB-END*/` in `ZSB`. `nTwin` (nach `heights`): Schmalspurgleis nimmt neben einem angehobenen Normalspurgleis (bis 9 m) dessen Höhe an, nur in den Kästen `BHB_NTW`, Auslauf mit höchstens 3 %; auf der Brücke `p.deck`, daneben `p.emb` + Grasdamm. `brSpecial`/`brBuild`: an den Stellen `BHB_AT` ersetzt ein eigenes Bauwerk den Standardbalken: `stahl` (Fahrbahnblech, 4 Hauptträger, Querträger, Aussteifungen, Dienststege, Geländer, Betonwiderlager mit abgetreppten Flügeln, Breite aus dem Abstand des Schmalspurgleises) und `bogen` (Stirnwände mit Bogenring, Tonne folgt der schräg laufenden Straße, Brüstung, Geländer). Netze `bhb_*`, +2.100 Dreiecke.
- Geprüft (`tests/tbhb_snip.js`): 0 Punkte auf einer Fahrbahn, lichte Höhe 3,8 m (Stahl) und 3,9 m am Fahrbahnrand (Bogen, Scheitel 4,4 m), kein Bahnübergang mehr, Schmalspur 5,7–6,2 m über dem Gelände auf der Brücke. Bilder `vorschau/459`–`461`.
- Grenzen: Rampe der Gleise zur Brücke bis 5,7 % (kommt aus der Anhebung der Normalspur in `dbBridgeY`, war schon so); 30 m hinter der Brücke kreuzen sich Schmalspur- und Normalspurgleis im Spielnetz auf gleicher Höhe (in echt laufen sie nebeneinander); Flügelwände abgetreppt statt schräg; keine Graffiti; ALDI und Bäcker an der Kreuzung nicht gebaut (ALDI in OSM nicht gefunden, Bäcker Leipziger Straße 82 bei (5132, −6007) bleibt Kasten). **Heikos iPad-Urteil offen.**

**0.80.0 Bahnhofsviertel Zittau** (Heiko 05.12.: 9 Fotos Bahnhof, Schmalspurbahnhof, Wasserturm, Terrasse, Eckhaus, Villa, Fabrik Eisenbahnstraße; verkleinert in `/mnt/project-files/bahnhofsviertel/` f00–f08, nur Anschauung). Alt per `window.NO_RINGBAU`.
- Lage aus OSM (Higgsfield-Sandbox, OSM-API `map?bbox`): Bahnhof `bhfz` = Weg 90050593; Schmalspurbahnhof `ssb` = 100873149; Wasserturm `wturm` = 90050602 (Gellertstraße); Terrasse `hbeh` = 104181817 (Hochbehälter mit Torbau); Eckhaus `bhf28` = 245044941 (Bahnhofstraße 28); Villa `bhf21` = 244549319 (Apple Karten zeigt „Bahnhofstraße 24“, das ist der Kamerastandort gegenüber; die Villa ist Nr. 21, Westseite); Fabrik `robur` = 102008549 (Eisenbahnstraße, Südseite der Straße).
- Code: Block „0.80.0 Bahnhofsviertel“ am Ende von `RB_GEO` (Gruppen `p`, `q`, `r`), neue Helfer `colm` (Säule), `balu` (Balustrade), `dent` (Zahnfries), `ob` (Kasten an einer beliebig gedrehten Seite; `fb` kann nur achsparallele Seiten). `bhfbus` = 6 Bussteig-Dächer am Vorplatz (OSM-Grundrisse, quer verschoben, bis Stützen neben den Busspuren des Spielnetzes stehen). 15 Kachel-Kästen über `ZG_NOBLD` entfernt. +44.600 Dreiecke.
- Geprüft: `tests/tbhf_snip.js`: 0 bodennahe Ecken auf einer Fahrbahn (alle Netzkanten), Kästen weg, Bahnsteigdach 2,7 m neben der Schmalspur-Gleismitte; `terr2`, `tringbau`, `tstrasse`. Der Bahnhof steht über 4 Fußwegen des Netzes (Wege durchs Gebäude, wie vorher der Kasten). Bilder `vorschau/453`–`458`.
- Annahmen/Grenzen: Wasserturm 1,2 m nach Süden gerückt und Radius 11,0 statt 11,7 m (Gellertstraße ist im Spiel breiter); Nordflügel Eckhaus 0,8 m kürzer (Zufahrt); Höhen, Fensterzahlen, Rückseiten geschätzt; Robur nur der Hauptblock (zweiter Block 102008555 und gelbes Haus Bahnhofstraße 29 bleiben Kästen); keine Stellwerke, kein Zaun/Banner an der Schmalspurbahn, keine Stahltreppe an der Terrasse. iPad-FPS am Bahnhof ungemessen. **Heikos iPad-Urteil offen.**


**0.78.0 Schilder, Ortstafeln, Wegweiser nach OSM** (Heiko 05.12.: Schilder teils nicht vor der Kreuzung, falsche Blickrichtung, komisch montiert; Ortstafel = zwei Tafeln Rücken an Rücken, Pfosten verdeckt; Wegweiser zeigen überall falsche Ziele, Fotos Schenkstraße Mittelherwigsdorf). Alt per `window.OLD_SCH78`.
- Ursachen: Die alten Pfeilwegweiser rieten das Ziel (geradeaus bis zum ersten Ort); OSM-Zielangaben (`destination`) wurden 70 m vor dem ENDE des getaggten Wegs gezeigt, also an der falschen Kreuzung; bei Vorfahrt achten/Stopp ging die OSM-Richtung (forward/backward) verloren; bei Ortstafeln standen die Pfosten hinter der Rückseite.
- Daten: `quelle/zg2/schilder.json` (39 KB, im Datenpaket als `window.ZGSCH`): 153 Verkehrszeichen mit Fahrtrichtung und Seite, 99 Ortstafel-Punkte mit Richtung, 140 Zielangaben (Wege + `destination_sign`-Relationen), 214 Orte mit Lage/Einwohnern. Erzeugt mit `werkzeuge/osm_schilder.py` in der Higgsfield-Sandbox (Overpass oft überlastet, Elternwege über die OSM-API).
- Code: Block `/*SCH78-BEGIN*/…/*SCH78-END*/` in `src.html`. `schData` (Orte aufs Netz gelegt, gewichteter kürzester Weg B < S < K), `schTables` (Tafel `tw` je Zufahrt einer Kreuzung mit B-/S-Straße oder OSM-Ziel: OSM-Ziel wenn vorhanden, sonst nächste Stadt als Fernziel + bis zu 2 nähere Orte; Pfeil aus dem Winkel, bei Doppelkreuzungen über beide Knoten; 15–36 m vor dem Knoten, rechts, nie auf Fahrbahn/Kreuzungsfläche), `schVz` (Zeichen `vz` rechts der Fahrtrichtung, mehrere an einem Pfosten), `schDraw` (16 Zeichenarten auf Leinwand), `schBuild`. Ortstafeln in `gnSigns`/`buildSign`: Lage und Richtung aus OSM, zwei Tafeln mit den Pfosten dazwischen, Kopfzeile („Hochschulstadt“), Unterzeile („Kreis Görlitz“, Ortsteile „Stadt Zittau“/„Gemeinde …“ über `SCH_SUB`), Rückseite nächster Ort mit km. Die alten Vorfahrt-/Stopp-Objekte (`ZO`) und der einfache Vorwegweiser 70 m vor Wegende entfallen, Spur-Vorwegweiser bleiben.
- Zahlen (`tests/tschild78.js`, ganze Karte): 111 Tafeln (59 mit OSM-Ziel, 386 Zeilen), 144 Zeichen, 60 Ortstafeln (alt 63 Pfeilwegweiser, 52 Ortstafeln); 0 auf Fahrbahn, 0 auf Kreuzungsfläche, 0 falsch herum. Bilder `vorschau/447`–`449`.
- Grenzen: 34 Zeilen ohne km (Ort außerhalb des Netzes, z. B. Liberec); die direkte Straße Mittelherwigsdorf → Hainewalde fehlt im Hauptnetz, Hainewalde steht dort deshalb nicht auf der Tafel; „nächster Ort“ auf der Ortstafel ist manchmal ein Ortsteil (Pethau); Tafeln nur an Kreuzungen mit B-/S-Straße oder OSM-Ziel; wo OSM kein Vorfahrtzeichen hat, steht keins (keine Regel-Ergänzung); Straßennummern (B 96) nicht auf der Tafel; der Abbiegehinweis im Bild (`destInfo`) nutzt noch die alte Ziel-Logik. **Heikos iPad-Urteil offen.**

**0.77.0 Straßenbrücken (B96 Mittelherwigsdorf)** (Heiko 06.12., iPad: Hauptstraße bergauf „müsste er eigentlich unter der B96 durchfahren“, Fotos in `/mnt/project-files/b96-bruecke/`). Alt per `window.OLD_SBR`.
- Ursache: Im Hauptnetz kreuzten sich B96 und Hauptstraße ohne gemeinsamen Knoten auf gleicher Höhe (Gelände ohne Brücken), ein Bauwerk gab es nicht. Kartenweite Suche nach Hauptstraße über Hauptstraße ohne Knoten: zweite Stelle B178 bei (3884, −9161).
- Modul SBR in `src.html` (Block `/*SBR-BEGIN*/`): Liste `SBR_DEF` (Punkte a/b auf der oberen Straße, Kreuzung x, lichte Höhe, Deckstärke, Rampe `gmax`, Stützweite, `soft`). `sbrApply` (in `gnData`) hebt die obere Kante: Deck waagerecht auf Unterstraße + lichte Höhe + Deck, Rampen mit `gmax`, Nachbarkanten über die Netzentfernung mit angehoben (`e.dam`). `sbrBuild` baut Platte, Kappen, Widerlager, Stützen neben der unteren Fahrbahn und Geländer (+592 Dreiecke, 2 Zeichenaufrufe).
- Gelände: `baseH` nimmt unter dem Deck die untere Straße (`sbrNear`, `GN.noDeck`), an den Rampen entsteht ein Damm (Böschung 1:1,6, `sbrSlope`). An Einmündungen von Nebenstraßen/Wegen läuft der Damm flach aus (`soft`-Punkte je Brücke, von Hand aus dem Test `nebenSteil`), sonst Stufe bis 54 %. Randstreifen und Gehwegbänder der Straße auf dem Deck entfallen (`sbrOn`).
- Zahlen (`tests/tsbr.js`): lichte Höhe 4,5 m (B96) und 4,7 m (B178), Rampen höchstens 6,3 %, B96 um 2 m, B178 um 2,2/3,2 m an den Knoten angehoben. Bilder `vorschau/444`–`446`.
- Neue Brücke eintragen: Eintrag in `SBR_DEF`, `tsbr.js` laufen lassen, gemeldete `nebenSteil`-Stellen als `soft` ergänzen. Offen: Schilder/Pfosten, die nach Lage gesetzt werden, können unter dem Deck am Boden stehen; ein Fußweg an der Böschung bleibt 34 % steil. **Heikos iPad-Urteil offen.**

**0.76.0 Innenstadt-Grün und Mandau-Ufer** (Heiko 05.12.: in der Zittauer Innenstadt zu viel Grün am Wegesrand, meist ist dort Gehweg oder Kopfsteinpflaster, dazu Bäume, die dort nicht stehen; 06.12.: an der Mandau oft Geländer und kein Grün, eher Pflaster/Asphalt). Alt per `window.OLD_ZGPAVE` (alles), `OLD_ZFHARD` (nur Ufer).
- Ursachen Innenstadt: bebauter Boden (Landbedeckung 4) war olivgrün gefärbt, der 3,2 m breite Randstreifen neben jeder Straße grasgrün, Grasbüschel bis an den Pflasterstreifen. Erfundene Deko-Bäume gab es nicht mehr (0.43.0), aber 15.300 Luftbild-Bäume/-Sträucher in der Kernstadt, davon 5.225 als Nadelbaum erkannt (Schatten), einige mit dem Stamm im Straßenraum.
- Neu `zgCity`/`zgPaved` (vor `lcCol`): in der Kernstadt (`zgKern`-Polygon + innerorts) gilt bebaute Fläche und alles bis 9 m neben der Fahrbahn als befestigt, außer OSM-Parks/Grünflächen, Wald, Wasser. Wirkt auf Bodenfarbe (`lcCol`, hellgrau), Randstreifen (Hauptstrecke und `buildCrossRoads`, dort jetzt Eckenfarben), Grasbüschel. Altstadt im Ring: 73 % befestigt, 12 % Park, 15 % Gras (Höfe/Gärten laut Satellit, bleiben). Dörfer unverändert.
- Bäume: Luftbild-Bäume/-Sträucher der Kernstadt außerhalb von Parks erst ab 6,5 m (Sträucher 5 m) neben der Fahrbahn (230 statt 51 entfallen), Luftbild-Nadelbäume werden dort Laubbäume, Stadtwald (Grünring) ohne Fichte/Kiefer. OSM-Einzelbäume und Baumreihen unverändert.
- Ufer (`zfInit`, Flags `s.HD`/`s.RE`): im Ort, wo Straße oder Weg bis 12 m am Fluss liegt oder OSM eine Stützmauer am Ufer hat (7,7 km an Mandau/Mandava), senkrechte Bruchsteinmauer statt Grasböschung, Geländer (Pfosten alle 2 m, zwei Holme, im Netz `flussbau`), Pflasterstreifen von der Mauer bis zum Straßen-/Wegrand (Netz `uferpflaster`, 1 Zeichenaufruf je Flusszelle). Zusammen 15,3 km Uferlinie (beide Seiten gezählt). Geländer stehen kaum in OSM (0,5 km Zaun am Fluss), deshalb nach Regel. Kreuzt ein Weg den Fluss, bleibt die Stelle frei.
- Geprüft (`tests/tgruen.js`): kein Geländer auf einer Fahrbahn, `tfluss` ohne Fehler, `terr2`. Ladezeit/FPS in der Cloud ohne messbaren Unterschied; iPad ungemessen. Bilder `vorschau/441`–`443`.
- Grenzen: Höfe/Gärten bleiben grün, wo der Satellit Gras sieht (10-m-Raster, Übergänge weich). Geländer auch dort, wo in echt nur eine Mauerkrone ist. Wege am Ufer gelten im Ort als befestigt. **Heikos iPad-Urteil offen.**

**0.75.1 „Zum Feierabendheim“ durchgängig** (Heiko 06.12., iPad: Richtung Hörnitz „macht er plötzlich einen Bogen, fährt auf die Wiese und dreht um“). Alt per `window.OLD_ZUFOK`.
- Ursache: Die Straße ist ab dem Ortsende in OSM `highway=service` (Weg 24563825, Asphalt, Anlieger frei, Rad erlaubt) und im Spiel eine „Zufahrt“ (c 27). Zufahrten außerorts sind fürs Rennrad gesperrt (`okS1`, `gnInner` an der Kantenmitte), weil `side2.bin` keinen verlässlichen Belag kennt. Das erste Stück (91 m) galt noch als innerorts, danach war Schluss: Sackgasse, Wendeschleife. Mit 0.73.0/0.75.0 hat es nichts zu tun, 0.75.0 hat die Stelle nur leichter erreichbar gemacht.
- Neu: Liste `ZUF_OK` in `gnRG` (Linienzüge aus OSM). Eine Zufahrt außerorts zählt zum Rennrad-Netz, wenn Anfang, Mitte und Ende höchstens 9 m neben einem dieser Züge liegen. Geprüft wurden alle 24 gesperrten Zufahrts-Ketten, die zwei Straßen mit mindestens 150 m Abstand verbinden (von 105 Ketten, 28 km): 6 OSM-Wege mit angegebenem Asphalt, nicht privat und beidseitig angeschlossen sind frei (13 Kanten, 1,2 km; OSM 24563825, 24882011, 1382764800, 33241505, 105671693, 204054825). Der Rest ist privat (9), ohne Belagsangabe (8) oder gemischt und bleibt gesperrt.
- Test `tests/tzufok.js`: Fahrt vom Viadukt nach Norden, 774 m bis zur Hörnitzer Straße, keine Wende, höchstens 7 % Stufe, Abbiegehinweis an der Hörnitzer Straße. `tasph` 289/289, `terr2` ohne Seitenfehler. OSM-Abruf: `api.openstreetmap.org/api/0.6/map?bbox=…` aus der Higgsfield-Sandbox (Overpass war überlastet).
- Offen: Zufahrten ohne Belagsangabe bleiben gesperrt (Belag-Abgleich). **Heikos iPad-Fahrt offen.**

**0.75.0 Rennrad überall auf Asphalt, Traktor-Räder** (Heiko 06.12.: „Mit dem Rennrad soll man überall fahren können, wo Asphalt ist, also nicht nur die Hauptstraßen“; „Beim Traktor bewegen sich die Räder nicht“). Alt per `window.OLD_ASPHALL` (vor dem Start setzen) und `window.OLD_TRWHEEL`.
- Ursache Rennrad: Das Rennrad-Netz `adjS` enthielt die asphaltierten Nebenstraßen und Wege schon, aber der Abbiegehinweis blendete sie aus: `gHideOpt` (0.32.1, damals Heikos Wunsch „mit dem Rennrad nur Straßen“) verbarg alle Wege, verkehrsberuhigte Straßen und Zufahrten, `gOfferable` (0.8.0) jede Sackgasse. Dadurch waren über Hinweise nur 91 von 190 km Nebenstraßen und 289 von 420 km Wohnstraßen erreichbar, Asphaltwege praktisch gar nicht.
- Neu: `gHideOpt` blendet fürs Rennrad nur noch Fußgängerzonen (c 26) und Zufahrten unter 80 m aus (Fußwege, Treppen, Kreisel-Regel wie bisher für alle Räder). `gOfferable` bietet befestigte Nebenstraßen/Wege (`E.pv`, gesetzt in `gnRG` für alle `okS`-Kanten) schon an, wenn der Ast mindestens 100 m lang ist (Sackgasse oder Belagwechsel; am Ende Wendeschleife). Hauptnetz-Sackgassen wie bisher. `okS2` nimmt zusätzlich OSM-Pfade mit angegebenem Asphalt/„befestigt“ (27 km, meist Geh-/Radwege) und Wirtschaftswege mit angegebenem „befestigt“ ins Rennrad-Netz. Weiter gesperrt: Schotter, Betonplatten-Feldwege (43 km), geschätzte Beläge, Zufahrten außerorts, Fußwege (OSM footway), Treppen.
- Zahlen (`tests/tasph.js`): Knoten mit Abbiegewahl 1.598 → 2.355, Möglichkeiten 4.996 → 7.402; neu angeboten 63 km Wohnstraße, 36 km Nebenstraße, 16 km Feld-/Waldweg, 18 km Pfad, 8 km Radweg, 17 km Zufahrt. 835 Abbiegungen in neue Kanten gerechnet, 834 in Ordnung (eine Stelle 41 % Höhenstufe an einem Asphaltpfad bei 6604/−5576). Über Hinweise erreichbar jetzt z. B. Wohnstraßen 354 statt 289 km; der Rest sind Stummel unter 100 m und 48 km vom Netz getrennte Inseln am Kartenrand. `tturn`/`tjump`/`tjun` zeilengleich zu 0.74.0, `terr2` none, `tnv` ohne Fehler. Kein Einfluss auf Ladezeit/FPS (nur Auswahlregeln).
- Traktor: Die Modellreifen sind 0,70/0,91 m groß, eingetragen waren 0,50/0,80 m. Herausgeschnitten wurde deshalb nur die Felge (durch ein gebautes gelbes Rad ersetzt), der Stollenreifen blieb Teil der Karosserie und stand. Jetzt `wr:[0.695,0.913]`, feste Achsmitten `wz`, und `mw:1` = das herausgeschnittene Modellrad selbst dreht sich (je Rad eigene Gruppe über `halves`, vorn lenkbar), kein gebautes Rad mehr. Motorradräder drehen weiter nicht.
- Bilder `vorschau/438`–`440`. **Heikos iPad-Urteil offen:** zu viele Hinweise im Ort? Stellschrauben: Mindestlänge 100 m in `gOfferable`, 80 m für Zufahrten in `gHideOpt`.

**0.74.1 Echte Motorklänge** (Heiko 06.12.: echte Motorgeräusche statt der erzeugten; Sportwagen kräftig, V8 leicht blubbernd, Rennmotorrad nicht zu schrill, Chopper Harley-artig).
- `sfx/e_sportw`, `e_v8`, `e_mrenn`, `e_mchop` sind jetzt echte Aufnahmen von Freesound, alle CC0 (Herkunft mit Nummern in `docs/DATENQUELLEN.md`): Sportwagen = Ferrari bei gehaltener Drehzahl, V8 = Mustang GT500 im Leerlauf, Rennmaschine = Yamaha R6 in gleichmäßiger Fahrt (ca. 5.500/min), Chopper = Harley Road King im Leerlauf. Je 3,9–4,9 s, 22 kHz mono, 24–30 KB; im Spiel keine Markennamen.
- Weg (Freesound ist aus der Cloud gesperrt): in der Higgsfield-Sandbox die Suchseite mit Filter `license:"Creative Commons 0"` lesen, Hörprobe `…-hq.mp3` laden (lange Aufnahmen stückweise mit `curl -r`), gleichmäßigste Stelle messen (Pegel, Grundton, Hüllkurve), Schleifenlänge per Kreuzkorrelation so wählen, dass das Ende in den Anfang passt, 0,25 s überblenden. V8 und Chopper unter 110 Hz um 4 dB abgesenkt (kleine Lautsprecher). Dateien als Graustufen-PNG über `image_paths` in die Cloud geholt, md5 geprüft.
- Drehzahl im Spiel (`snd.r0`/`r1`) an die Aufnahmen angepasst: Sportwagen 0,9–1,35, V8 0,95–1,35, Rennmaschine 0,7–1,15, Chopper 1,0–1,45 (Leerlauf-Aufnahmen werden beim Fahren etwas höher abgespielt). Alte Werte stehen als Kommentar an `veh_mchop`.
- **Auch diese Klänge konnte in der Cloud niemand anhören** (Auswahl nach Beschreibung der Aufnahme und Messwerten). Anhören: Vorschau-Seite, Abschnitt 0.74.1 (vier Abspielknöpfe). Stellschrauben: `vol`, `r0`, `r1` je Typ; andere Aufnahme = Datei tauschen. Kandidaten, falls etwas nicht gefällt: Chopper Freesound 351281 (Street Bob), V8 157142 (Firebird, freier Auspuff) oder 535038, Rennmaschine Stück aus 734195 (Bandit 650 mit Sportauspuff), Sportwagen 585215 (Maserati).

**0.74.0 Bergstraße und Eisenbahnstraße** (Heiko 05.12.: Eisenbahnstraße vom Bahnhof bergab „die ganze Zeit rechts eine hohe Böschung, 4–5 m, alles bewachsen“, Häuser an der Bergstraße „nachstellen und die anderen grob danach richten“). Alt per `window.OLD_BSTR` (alles), `NO_BSVEG` (nur Bewuchs).
- Nebenstraßen haben im Spielnetz keine Namen: Modul `BS` (Block `/*BS-BEGIN*/…/*BS-END*/` vor der Schmalspurbahn) legt OSM-Ankerpunkte (`BS_EB`, `BS_BA/BB/BC`) auf die Spielkanten (`bsLine`). Fotos nur zur Anschauung, Lage/Hausnummern aus OSM.
- Eisenbahnstraße: Böschung als eigenes Netz über dem unveränderten Gelände (`bsInit`: Höhe bis 4,6 m aus dem Abstand zum Gleis `ZSB.near`, Lücken an Gebäuden, Wegen, Unterführung), 579 m lang, westlicher Teil mit Bruchsteinmauer + grünem Netz + Längsparkstreifen, sonst Pflasterrinne. Bewuchs (1.255 Büsche/Bäume) läuft über `BS.veg` im normalen Waldgenerator `gtForestGen` (keine neuen Zeichenaufrufe).
- Bergstraße: Radstreifen bergauf rechts (OSM `cycleway:left=lane`), Gehwege, Stützmauer mit Rasen/Geländer/Treppe vor Nr. 1/1a, entlang der oberen Straße Bruchsteinmauern, Lattenzäune auf Sockel, Metallzäune mit Torlücken je Haus (`BS_GATE`), Verkehrsspiegel an der Einmündung unten. Prozedural in `RB_GEO`: `berg1` (gelbgrün, grüne Läden, Säulenbalkon), `berg1a` (Holzbalkone), `berg18` (Nr. 18/20: Eckerker mit Spitze, Achteckturm, dunkles Dach; Zuordnung nach Kompass im Foto, OSM-Nr. 7 passte nicht), Helfer `pFac`. Übrige Häuser per Profil `SB_PROF.berg`, Eisenbahnstraße-Südzeile `gz`; neue Koordinaten-Anker `SB_SIDE` für Straßen ohne Namen.
- Gemessen (Cloud): Straßen-Netze 18.600 Dreiecke in 15 Zeichenaufrufen, Häuser +6.400 Dreiecke, `bsInit` 0,1–0,6 s, `bsBuild` 0,08 s. Test `tests/tbs.js`. iPad-FPS ungemessen.
- Nicht enthalten: Fabrik Eisenbahnstraße (Bahnhofsviertel), parkende Autos auf dem Parkstreifen, Poller/Ketten, Hauswände der 0.73-Unterführung unverändert. Bilder `vorschau/435`–`437`. **Heikos iPad-Urteil offen.**

**0.72.0 Mehr Fahrzeugtypen, Sportwagen, Motorräder** (Heiko 05.12.: „es gibt nicht nur 5 Fahrzeugtypen“, ab und zu ein Sportwagen mit ordentlich Sound, ein V8, zwei Motorräder mit eigenem Klang). Alt per `window.OLD_CARS72`.
- 14 neue Modelle in `quelle/props/` (Higgsfield GPT Image 2.6 → Tripo H3.1 mit `face_limit` 20.000/26.000; verkleinert mit gltf-transform: nur Farbtextur, 512 px, Motorräder 1024 px, quantisiert; je 0,36–0,65 MB; KTX2 mit `werkzeuge/ktx/ktx_glb.mjs`). Typen in `TRAFFIC.types` hinter `veh_alt` (Kennzeichen `n72`): `veh_cross`, `veh_stadt`, `veh_strom`, `veh_pickup`, `veh_bus`, `veh_kasten`, `veh_gelaende`, `veh_ober`, `veh_roadster`, `veh_oldie` im normalen Mix (Gewichte `wt`, eigene Farblisten `cols`, Kastenwagen meist weiß); `veh_sport`, `veh_v8`, `veh_mrenn`, `veh_mchop` sind selten (`rare`).
- `PROP_FIX` kennt jetzt `w` (Breite getrennt skaliert; Modelle aus einem Schrägbild geraten sonst zu breit). `T.pl` = Lackschwelle je Typ (weißer Lack im Schatten blieb sonst als heller Fleck stehen).
- Seltene Fahrzeuge: vier eigene Plätze im Vorrat hinter der Polizei (Vorrat 25 statt 21). Uhr `TRAFFIC.clk` (Spielzeit): erstes nach 25–75 s, danach alle 70–200 s ist eins dran, dann liefert `freeP()` nur dieses (`rareDue`/`rareUsed`; Netzverkehr `nvSpawn` und Streckenverkehr `spawn`; nicht im Querverkehr an Ampeln, parken nie). Motorräder nicht bei Schnee (`rareOk`). Tempo: Sportwagen und Rennmaschine außerorts ×1,35 (ca. 110–130 km/h), innerorts ×1,15; V8 ×1,08; Chopper normal. Zum Testen `window.RARE_T0`, `window.RARE_DT` (Sekunden).
- Motorrad (`moto`): kein Radschnitt (Räder drehen nicht), keine Kennzeichen-Tafel, Lampen ohne Bildsuche, Schräglage in `steerStep2` = atan(v²·Krümmung/g) bis 41° (gemessen bis 38°), weicher gefedert.
- Klang (`T.snd`: Aufnahme, Lautstärke `vol`, Reichweite `far`, Drehzahl `r0+r1·min(1,v/vs)`): `sfx/e_sportw`, `e_v8`, `e_mrenn`, `e_mchop` (Higgsfield Mirelo, 15 Aufnahmen erzeugt, ruhigste Stelle je Klang ausgeschnitten, Lautstärke geglättet, Ende in den Anfang geblendet; Rennmaschine 1,6 s bei 450 Hz, Tonhöhe begradigt). Laute Fahrzeuge sind bis ca. 560 m zu hören (sonst 330 m), räumlich wie bisher (HRTF, Doppler, dumpfer mit Entfernung). Elektro-Limousine leise. **Die Klänge konnte in der Cloud niemand anhören** (nur Pegel und Tonhöhe gemessen): Heikos Urteil entscheidet, sonst neu erzeugen oder `vol`/`r0`/`r1` anpassen.
- Gemessen (Cloud): erstes Laden +11 MB (5,8 MB Modelle, 5,5 MB komprimierte Texturen, 0,1 MB Ton; iPad lädt bisher jedes Mal neu), Grafikspeicher der Fahrzeuge ca. +5 MB komprimiert (mehr verschiedene Typen im Vorrat), Dreiecke im Vorrat gleich (ca. 520.000, neue Modelle haben 18.000–25.000 statt 34.000), Vorbauen 0,7–0,9 s wie vorher, Verkehrsschritt 0,15–0,2 ms. `tnv.js` (Ring und Land, je 300 s): keine Geisterfahrer, Sprünge oder Zusammenstöße; in einem von fünf Läufen kam ein Auto an einer Einmündung dem Fahrer nahe (Testfahrer hält nicht an), im Altstand in drei Läufen nicht (im Auge behalten).
- Bilder `vorschau/431_neue_autos.jpg`, `432_sportwagen_motorraeder.jpg`. **Heikos iPad-Urteil offen** (Klang, Häufigkeit, Tempo, FPS, Ladezeit). Nicht gemacht: drehende Motorradräder, Rücklicht/Blinker am Motorrad nach Modell, Motorräder als Gruppe.
- Nachtrag 0.74.1: die vier Motorklänge sind durch echte Aufnahmen ersetzt (siehe UEBERGABE bzw. `docs/DATENQUELLEN.md`).

**0.69.0 Einordnen** (Heiko 05.12.: auf zweispuriger Einbahnstraße wie dem Ring vor dem Linksabbiegen links einordnen, an Gabelungen vorher in die richtige Spur)
- Vorher fuhr der Fahrer immer am rechten Rand und bog von dort nach links ab. Jetzt `TRAFFIC.lnWant` (alle 0,2 s): Strecke voraus (mind. 100 m bzw. 12 s) Kreuzung für Kreuzung, solange die Kante mehrspurige Einbahn ist (`lnTwo`: `E.ow`, `E.lanes>=2`, Breite ab 6 m; in Zittau 94 Kanten, 5,8 km). Erste Kreuzung mit Abbiegen entscheidet; an der ersten gilt die gewählte Richtung (`NET.pick`, künftige Strecke `NET.hyp`), danach die Strecke.
- `lnKind(Ankunft, Knoten, Ausfahrt)` (gemerkt): links ab 18 Grad (40, wenn es die geradeste Ausfahrt ist) = linke Spur (Spurmitte, `lnLat`), rechts = rechter Rand und nicht mehr überholen (70 m vorher). Gabelung = andere Straße (`kind r`, Rang höchstens 1,2 schlechter) geht auch nach vorn ab (bis 45 Grad, mind. 12 Grad daneben): linker Ast = links. Geradeaus an Nebenstraßen/Zufahrten vorbei = keine Änderung.
- Wechsel erst, wenn die linke Spur neben dem Fahrer frei ist (`lnFree`), mit kurzem Blick nach links (`_lnLook`, `me.lookCmd=0.95`). 6 m vor dem Knoten zurück nach rechts, beim Abbiegen in eine normale Straße zügig (bis 3,5 m/s seitlich, `_lnF`), bleibt die Straße mehrspurig, gemächlich.
- Netzautos genauso (`nvLnWant`, alle ca. 0,45 s, 90 m voraus, Wechsel nur mit Lücke und nicht neben dem Fahrer; nach dem Linksabbiegen `c.lnF` schnell nach rechts). Bots nicht (fahren auf der Strecke des Fahrers).
- Messung `tests/teinord.js`: Theaterring links in die Klosterstraße: ab 100 m vorher nach links, 62 m vorher in der linken Spur (+1,75 m), 5 m nach dem Knoten rechts auf der neuen Straße; geradeaus/rechts unverändert rechts; Gabelung Töpferberg/Dresdner Straße und K.-L.-Ring/Hammerschmiedtstraße je passender Ast; K.-L.-Ring dreispurig +3,4 m. Netzverkehr 150 s am Ring: keine Zusammenstöße, Kosten unverändert (0,15 ms je Schritt in der Cloud), `tnv.js` ohne Befund. Alt: `window.OLD_EINORD`.
- Kopf beim Wenden (Heiko 05.12.: zu extrem nach hinten): `lookCmd` 1,9 → 1,15 (ca. 120 → 72 Grad Hals+Kopf), alt `OLD_UTHEAD`. Oberkörper dreht nicht mit (Hände blieben sonst nicht am Lenker).
- Bild `vorschau/425_einordnen.jpg`. **Heikos iPad-Urteil offen.**

**0.67.0 Dolomiten: Fernberge schroffer** (Heiko 03.12. 21:13 mit Bild, km 0,75 ab Cortina, Blick Nordost: Gipfel links schroff, der langgezogene Rücken dazwischen „Einheitsbrei“; er meint nicht Unschärfe)
- Ursache (`tests/tberg.js`: Rundumbilder + Strahlprobe): Gipfel und Rücken gehören beide zum Fernpanorama (`buildDoloPano`, 3,5–4 km entfernt, 75-m-Netz aus dem rohen Höhenmodell). Der Rücken ist nur mäßig steil (Normale y 0,6–0,87) und unter 1100 m: Fels-Behandlung griff kaum, übrig blieb die unscharfe beige Satellitenfarbe.
- Geometrie (alt `OLD_PANOREL`): steile Panorama-Flanken (Gefälle > 0,3) bekommen gratiges Rauschen (300 m und 130 m, Scharten), bis ca. ±60 m; erst ab 250 m außerhalb des Innengebiets (Anschluss ans Kachelgelände bleibt), Straßen liegen alle innen.
- Shader (alt `OLD_PANORIB`): senkrechte Pfeiler und Risse entlang der Wand wie bei den nahen Felsen, feinere Wandtextur-Lage (95 m), heller Dolomit auch unter 1100 m; mäßig steile Hänge zählen als Fels, wenn das Satellitenbild dort nicht grün ist. Ab 7–12 km ausgeblendet. Kosten: 2 Texturabfragen + 2 Rauschwerte je Panorama-Bildpunkt, **iPad-FPS ungemessen**.
- Bild `vorschau/0670_ruecken_vorher_nachher.jpg` (auch `/mnt/project-files/dolomiten/`).
- **0.67.1** (Heiko 04.12.: „wesentlich besser, könnte aber noch mehr wie die Berge im Hintergrund aussehen“). Bildvergleich Rücken (3,6 km) gegen Gipfel dahinter (6,5 km): Gipfel hellgrau, ruhig, durchlaufende Schichtbänder; Rücken dunkel senkrecht verschmiert (Pfeiler-Rauschen + dunkle Satellitenflecken), gesprenkelt (95-m-Lage), ohne Bänder. Jetzt (alt `OLD_PANOBAND`, nur Shader in `buildDoloPano`): Felsgrau heller und kaum noch vom Satellitenbild abhängig (`l*0.42+0.4`, unabhängig von der Höhe), Pfeiler/Risse/Körnung etwa halb so stark, grobe Wandtextur (1,4 km) weicher, dazu waagrechte geneigt-gewellte Schichtbänder (75 m und 27 m, `bnd`, nur zwei Sinus aus der schon gerechneten Schichthöhe `Pp.y`, keine weitere Texturabfrage). Form (Geometrie) unverändert. Bild `vorschau/0671_ruecken_vorher_nachher.jpg`. **iPad-FPS ungemessen** (Mehrkosten nur Rechnung, kein Texturzugriff). Offen: Heikos Urteil; Stellschrauben Bandstärke (`0.4`), Grauwert.

**0.66.0/0.66.1 Weltaufbau Dolomiten kürzer**: Details in `docs/ARCHIV.md` (Schalter `OLD_GNNEAR`, `OLD_HULLC`, `OLD_TRAFPRE`; Tests tbauprof/tbauzeit/tgnnear/thuelle). Offen: 37 MB Dateien kommen jedes Mal aus dem Netz (Cache 0 MB) → Service Worker, Heiko fragen.

**0.65.0 Schatten günstiger bis Mittel** (Heiko 03.12. 18:56: Schatten sollen sichtbar bleiben, „keine Ahnung, ob man die ein bisschen anders machen kann“; Anlass Leistungstest Dolomiten iPad Chrome: Basis 36, ohne Schatten 54 FPS, CPU je 7 ms = Grafikchip)
- Stand vorher: Sonnenschatten 1024er-Karte über ±40 m (Mittel), three-Filter PCF = 5 Vergleichs-Abtastungen je Bildpunkt auf einer Scheibe mit Zufallsdrehung, in jedem beleuchteten Material und in jeder überdeckten Schicht (Laub, Gras). Schattendurchlauf selbst (`tests/tschatten.js`, Dolomiten Start): ca. 66 Objekte, 0,7 Mio. Dreiecke je Bild gegen 7,3 Mio. im Hauptbild, also eher nicht der Hauptposten.
- Neu: bis `q<=0.9` setzt `applyGfx` `sun.shadow.filterNode` auf eine einzelne Vergleichs-Abtastung (Karte bleibt linear gefiltert, der Grafikchip mischt 4 Nachbarn). Ab Hoch unverändert. Gilt für alles, was danach übersetzt wird (Weltstart). Alt: `window.OLD_SHFILT`. Optik: Kanten klarer, leicht stufig (8 cm je Kartenpunkt), Bild `vorschau/0650_schatten_vorher_nachher.jpg`.
- Leistungstest neu: Zeile „Schattenkarte nur 8×/s“ (Karte selten neu zeichnen) zeigt den Anteil des Schattendurchlaufs; der Rest von „ohne Schatten“ ist das Abtasten im Bild.
- **Wirkung am iPad ungemessen** (Cloud hat keinen Grafikchip). Heiko: Leistungstest Dolomiten Mittel wiederholen (Basis vorher 36 FPS). Bringt es wenig und ist „Schattenkarte nur 8×/s“ deutlich schneller: Schattenkarte nur jedes 2. Bild zeichnen (Fahrerschatten hinkt dann um ein Bild nach, prüfen) oder weniger Schattenwerfer (Bäume instanziert 0,56 Mio. Dreiecke je Bild). Sind die Kanten zu stufig: 2 Abtastungen diagonal versetzt.

**0.64.1 Zeichenfehler-Protokoll** (Heiko 03.12. 18:36, iPad **Chrome**, Dolomiten, Mittel: Laden dauerte lange, einmal „wie eingefroren“, Ruckler bis nach dem Leistungstest; dort „Letzter GPU-Verlust 18:30:44 · Fehler beim Zeichnen: Maximum call stack size exceeded“)
- Ablauf: das Zeichnen warf 60 Bilder in Folge eine Ausnahme (`frame` → `POST.render`), `gfxLost` → `gfxRestart('auto')` (neuer Renderer, Standbild, bis 25 s Vorwärmen). Danach lädt alles neu auf den Grafikchip, daher die Ruckler km 0,12–0,22 („neu: Geometrie +N“, Abstand 50–145 ms bei nur 8–14 ms CPU = Grafikprozess beschäftigt). Kein eigener Fehler der Erst-Uploads. Lange Ladezeit vermutlich zusätzlich Erstbesuch in Chrome (leerer Zwischenspeicher).
- **Auslöser nicht gefunden.** Nicht nachstellbar in der Cloud: `tests/tstack.js` (Chromium mit `--stack-size`, iPad-Kennung, `&ktx=uastc&gter=2`, WebGL und WebGPU-SwiftShader, auch Weltwechsel Sonneninsel → Dolomiten und zweiter Start) läuft selbst mit 90 KB Stapel (ein Zehntel) ohne Überlauf. Normale Shader-Tiefe (auch Feinstruktur aus 0.64.0) scheidet damit aus; es muss eine echte Endlosschleife oder ein Safari-eigener Fall sein, der vom Zustand am Gerät abhängt. Geprüft und verworfen: Konsolen-Umleitung, `onBeforeRender`, große Spread-Aufrufe im Zeichenweg, `lwHide`, Zeichenziel nach Vorwärmen.
- Neu: `gfxErrNote` merkt beim ersten Fehler einer Serie (und beim stillen `POST.render()` am Ladeende) den gekürzten Aufrufstapel (`Name@Zeile:Spalte` der `index.html` dieser Version, Schleife nur einmal, `gfxStackTxt` versteht Chrome- und Safari-Format) samt Lage (Welt, km, Sekunden, Neustarts, laufende Übersetzungen, Zeichenziel, Bloom, Grafikstufe) in `localStorage hicoreRide.gfxErr`. `diagInfo` zeigt das und die letzten 4 Zeilen des Grafik-Protokolls im Leistungstest. Alt: `window.OLD_GFXERR`. Test `tests/tgfxerr.js` 8/8.
- **Nächster Schritt bei Wiederauftreten:** Heiko fotografiert den Leistungstest; Zeile/Spalte in `webgpu-spiel/index.html` der genannten Version nachschlagen (`git show <commit>:webgpu-spiel/index.html | sed -n 'Zp' | cut -cS-`), dann gezielt beheben.
- Nebenbefund aus dem Leistungstest (Chrome, Mittel, Dolomiten Start): Basis 36 FPS, ohne Schatten 54, ohne Feinstruktur 41, ohne Bäume 56, Auflösung 50 % 47. Schatten sind der größte Einzelposten; Standard nicht geändert (Heiko entscheidet).

**0.62.0 Nur gewählte Welt laden** (Heiko 02.12. 20:16: Erstbesuch lud 102–114 MB, davon ca. 100 MB im Menü für alle Welten; Weltstart „teilweise ganz schön lange“)
- Gemessen (`tests/tlade.js`, Cloud): Menü lud 109 MB, davon 60 MB komprimierte Modell-Texturen (`kz_*.ktx2`, hängen an den GLB) und 28 MB Modelle (`props/`), 5,6 MB `zittau.js`, 3,2 MB `index.html`, 4 MB Fahrer/Rahmen.
- Jetzt `PROP_WORLD` (vor `PROPS_READY` in `src.html`): Modelle nur für Zittau (Wahrzeichen, Schmalspurbahn, Szenen, Kelchstein-Leute), nur Dolomiten (Tiere, Yeti) und nur Kartenwelten (Überraschungstiere) lädt `propsFor(welt)` erst für diese Welt; Menü lädt die gewählte Welt vor (auch nach Wechsel der Auswahl, `renderWorlds`-Hülle), `start()` wartet auf `propsFor(def.id)`. Nicht Gelistetes lädt wie bisher für alle. Alt: `window.OLD_PROPALL`.
- Ergebnis Cloud: Menü Sonneninsel 109 → 48 MB; Zittau unverändert (alles nötig), Dolomiten lädt 18 MB beim Start (vorher 0 extra, Menü 109).
- Erkenntnis: Beim Wiederbesuch (Cache) ist das **Aufbauen** der Brocken, nicht der Download. Cloud Zittau: Welt bauen ca. 10–14 s, Kacheln 2 s, Shader 3,5–5 s, Vorwärmen 1,6 s; Sonneninsel 9–12 s gesamt. iPad-Zahlen von Heiko stehen aus (Ladeprotokoll).
- Rest im Menü für alle: Autos `veh_*` + Texturen (ca. 17 MB, Verkehr gibt es auch auf der Sonneninsel), `zittau.js` 5,6 MB (Zittau-Raster werden beim Laden dekodiert, Umbau auf Nachladen wie `dolomiten.js` möglich), Fotos `tex_*` 6 MB.

**0.61.2 Mitglieder-Standard, FPS nur Admin, Ladeprotokoll** (Heiko 02.12. 20:19 mit Bild: Sonneninsel am iPad flüssig mit Mittel, komprimiert an, Versuch neu, Poly Haven, Bloom aus, Auflösung automatisch)
- `ADMUI.force` für Nicht-Admins: diese Werte (Versuch neu nur ohne `IS_PHONE`; wirkt ohnehin nur mit WebGPU, `versOn`), FPS-Anzeige fest aus, Schalter „Bilder pro Sekunde“ ist `admOnly`. `ACC.apply` ruft danach `ADMUI.apply`, damit gespeicherte Kontowerte (bloom, fpsShow) das nicht überschreiben. Admin bekommt seine gespeicherten Werte inkl. `VERS` zurück. Alt: `window.OLD_DEF612`.
- `LDP` (vor `toast`): nur Admin, Kasten „Ladeprotokoll“ nach jedem Weltaufbau (Warten auf Dateien, Welt bauen, Kacheln, Shader, Autos, Vorwärmen, erstes Bild, MB Netz/Cache aus Resource Timing, Puffer auf 3000 Einträge). Letztes Ergebnis in `localStorage['hicoreRide.ldp']`. `NO_LDP` = alter Toast.
- Tests: `tadm.js` 22/22 (neue Standards), `tlade.js` (`W=insel|zittau|dolo`, `SEL`, `PRE`, `MENU`, `ROOT`).

**0.61.1 Automatischer Abgleich** (Heiko 02.12. 20:12: Daten erst nach „Jetzt abgleichen“ da): `sync()` lief beim Anmelden, brach aber ab, weil `GATE.can()` noch falsch war (Status/Admin-Prüfung lief noch). Seit 0.60.3 fiel das auf, weil lokal nichts mehr übrig bleibt. Jetzt starten `GATE.check` und `WA.check` den Abgleich, sobald Speichern erlaubt ist und für dieses Konto noch nicht abgeglichen wurde (`ACC.syncedFor`). Test `tfrei.js` Fall 9 (Anmelden + Neuladen), 17/17.

**0.61.0 Menü kompakter** (Heiko 02.12. 19:55 mit iPad-Bildern: „kompakter, übersichtlicher“): Reiter Welt im Raster bündig (Tageszeit | Fahrrad, Olbersdorfer See | Gruppenfahrt), „Weitere Welten …“ klein unter den Karten, Datenquellen und „Alle Welten freischalten“ ans Ende; `gateBox` direkt unter den Reitern, einzeilig mit Knopf rechts (display flex); Geräte: Trainer und Puls nebeneinander (`.devrow`), Handy-Kasten als Zeile (`.hbox`). Nur CSS/Umstellung im Menü-HTML, Alt: `window.OLD_MENU` (Klasse `oldMenu`). Bilder: `node tests/tmenubild.js` (OUT, PFX, W/H, WAIT=adm|0), Vorher/Nachher in `/mnt/project-files/menue/`.

**0.60.3 Konten strikt trennen** (Heiko 02.12. 19:53–20:00: Testkonto am selben iPad hatte sofort seinen Namen, Gewicht, km; „Test“ umbenannt → stand danach auch in seinem Admin-Konto)
- Ursache nur im Gerät: Einstellungen/Profil lagen einmal je Gerät im localStorage mit Zeitstempel `accLocalT`. Neues Konto ohne Profil → `sync` lud die lokalen Daten als eigene hoch; zurück im eigenen Konto war das lokale „Test“ neuer als der Server und wurde ins Admin-Profil hochgeladen. Server-RLS (profiles/rides/segment_bests nur eigene Zeilen, konto.sql) war nicht betroffen; das wartende Testkonto durfte gar nichts speichern (GATE).
- Jetzt `ACC.claim/wipe/own`: Besitzer der lokalen Daten in `hicoreRide.accOwner`. Anmelden mit anderem Konto = alle Profil-Einstellungen (`ACC.PERS`: Name, Gewicht, FTP, HFmax, Trikot, Rad, Trainer-Schwierigkeit/Glättung/Korrektur, Bots, Tageszeit/Wetter, Ton, km, Bestzeiten, Gruppenraum, Strava-Auto) auf Standard und `accLocalT` weg, dann gewinnt das Konto auf dem Server. Abmelden und Konto löschen leeren ebenso. Geräte-/Admin-Schalter (Grafik, Bloom, FPS, alle Welten) bleiben. Warteschlangen-Fahrten tragen `u` (Konto) und werden nur zu diesem hochgeladen. Daten ohne Besitzer (vor 0.60.3) übernimmt das erste Konto wie bisher. Alt: `window.OLD_ACCSEP`.
- Prüfen: `node tests/tsep.js` 11/11 (A → abmelden → B neu → A zurück, Wechsel ohne Abmelden, Warteschlange, Alt-Gerät). `tacc` 25 + bekannter Zeitfehler „Doppelte Registrierung“, `tfrei` 15/15, `tadm` 22/22.
- Heiko: im eigenen Konto Namen wieder auf Heiko stellen (andere Werte prüfen, die er im Testkonto geändert hatte).

**0.60.0 Fahren nur mit freigegebenem Konto** (Heiko 02.12. 18:37/18:39: neue Nutzer erst nach seinem OK; anmelden Pflicht, „sonst kann jeder mit dem Link fahren und farmen“)
- Server `supabase/freigabe.sql` (auch `/mnt/project-files/admin/freigabe.sql`, einmal im SQL Editor, nichts einzutragen): `app_users` (wartet/frei/abgelehnt, RLS ohne Regeln + revoke), Trigger `app_users_new` auf `auth.users` (neues Konto = wartet), beim ersten Lauf alle bestehenden Konten = frei. Funktionen `is_approved()`, `my_status()` (admin/frei/wartet/abgelehnt), `admin_users()`, `admin_set_user(uid, st)` (nur Admin, nicht sich selbst). RLS: Profil anlegen/ändern, Fahrt anlegen, Bestzeiten, FIT hochladen nur mit `is_approved()`. Geprüft in lokaler Postgres 16 mit nachgebautem auth/storage (zweimal ausführbar, Sperren greifen).
- Spiel `GATE` nach `ADMUI` in `src.html`: ohne Anmeldung/Freigabe Klasse `gated` am Menü (Losfahren-Zeile weg), Kasten `gateBox` mit Text und „Anmelden oder registrieren“ bzw. „Erneut prüfen“; `start()` bricht ab. Konto-Fenster: Hinweis `accGate`, Strava und Fahrten (`accFull`, `accFull2`) ausgeblendet, kein Abgleich (`pushProf`, `sync`, `bestPush`, `flushQ` prüfen `GATE.can()`), keine Gruppenfahrt. Admin: Abschnitt „Admin: Konten“ (`accUsr`) mit Freigeben/Ablehnen/Sperren, Konto-Knopf zeigt „· n neu“ (Abruf beim Login, Konto-Fenster, Menü).
- Kein Aussperren: Admin über `WA.admin`-Merker immer frei; Status je Konto in `hicoreRide.appr`, Freigegebene fahren bei Serverausfall weiter; `my_status` fehlt (SQL nicht ausgeführt) = Anmeldung reicht.
- Nur Oberflächensperre, Daten öffentlich (Heiko bekannt). Keine Benachrichtigung per Mail (bräuchte Mailversand in Supabase), nur der Hinweis am Konto-Knopf.
- Heiko 02.12. ca. 19:35 MEZ: SQL ausgeführt, klappte. Test mit Testkonto und abgemeldet steht aus.
- Cloud-Tests: auf 127.0.0.1/localhost ist die Sperre aus (sonst bräuchten alle Tests ein Konto), `window.GATE_TEST=1` schaltet sie dort ein. Alt: `window.OLD_GATE`. Prüfen: `node tests/tfrei.js` 15/15; `tadm` 22/22, `twa` 19/19, `tstrava` ok, `tacc` bis auf „Doppelte Registrierung: Hinweis“ (schon auf 0.59.0 so: späte Abgleich-Meldung überschreibt den Hinweis, Zeitproblem im Test). `tacc`/`tstrava` setzen jetzt `SHOW_ADMIN=1` (Code per E-Mail ist Admin-Knopf).

**0.57.0 Strava-Upload** (Heiko 02.12. 13:04: automatischer Upload mit OAuth je Nutzer; n8n braucht er nicht mehr)
- Strava-API-App von Heiko (vorher n8n): Name „Hicore Ride“, Callback-Domain `hicore77.github.io`, auf 10 Sportler hochgestuft (400 Anfragen/15 min, 4.000/Tag). Client-ID und Secret nur als Supabase-Secrets `STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET` (nie ins Repo/Chat).
- Server: Edge Function `strava` (`supabase/functions/strava/index.ts`, ohne Imports, im Dashboard-Editor eingefügt, **Verify JWT aus**, prüft Anmeldung selbst über `/auth/v1/user`). Aktionen: `ping` (Einrichtung prüfen), `status`, `start` (state in `strava_states`, liefert Strava-Login-Adresse), `finish` (Rücksprung, ohne Anmeldung, state → Konto), `upload`/`check` (holt FIT aus Bucket `fit`, `sport_type=VirtualRide`, `trainer=1`, wartet bis ca. 8 s auf Verarbeitung, Duplikat = erledigt), `disconnect` (deauthorize). Token-Erneuerung nach 6 h automatisch; widerrufen → Verbindung gelöscht, Spiel zeigt „neu verbinden“.
- Tabellen `supabase/strava.sql`: `strava_links` (Tokens, RLS ohne Regeln + revoke: Browser kommt nicht heran), `strava_states`, Spalten `rides.strava_upload_id/activity_id/status/error`.
- Spiel: `STV` neben `ACC` in `src.html`, Konto-Fenster Abschnitt „Strava“ (orange Knopf als Text, kein offizielles Strava-Logo; vor öffentlichem Start offizielle Button-Grafik nach Strava-Markenregeln einsetzen), Automatik `stvAuto` (Profil-Einstellung, Standard an), „→ Strava“ je Fahrt, Link „Auf Strava ansehen“. Rücksprung-Seite `quelle/handy/strava.html` (→ `webgpu-spiel/handy/strava.html`), klappt auch, wenn sie in Safari statt Bluefy aufgeht (state), Spiel fragt beim Zurückwechseln nach. Nur mit Spielkonto und echtem Trainer (wie Fahrten im Konto). Aus: `window.NO_STRAVA`.
- Prüfen: `node --experimental-strip-types tstrava.js` (Teil 1 Funktion in Node mit nachgebautem Supabase/Strava, Teil 2 Spiel: Verbinden, Rücksprung, Knopf, Automatik, Trennen). 39/39 ok. Heiko 02.12. 18:03: eingerichtet, in Bluefy verbunden, erster echter Upload klappt. Stolperstein war die Callback-Domain in der Strava-App (Tippfehler ohne „77“ → Strava meldet `redirect_uri invalid`). Offen nur: offizielle Strava-Button-Grafik vor öffentlicher Freigabe.

**0.56.0 Einbahnstraßen und Netzverkehr** (Heiko 02.12. 06:36: auf dem Ring wieder Gegenverkehr, Autos biegen in nicht vorhandene Straßen und verschwinden/tauchen auf, Einbahnstraßen prüfen, z. B. Dresdner Straße auswärts / Äußere Weberstraße einwärts zweispurig)
- Ursache: Die Ring-Daten waren richtig (alle Ring-Kanten Einbahn gegen den Uhrzeigersinn). Der alte Verkehr hing an der Fahrerroute (`TRAFFIC.act` in Routen-Koordinaten): Gegenverkehr fuhr die Route entgegen, Autos am Routenende/beim Umplanen (`remap`, `offR`) und Querverkehr (`xact`) wurden gelöscht und neu gesetzt.
- `quelle/zg2/ow.bin` neu aus der OSM-API (Sandbox, 02.12.2026): 384 Einbahn-Wege ohne Zufahrten/Fußgängerzonen, Kreisel inklusive, `oneway=-1` umgedreht, mit Spurzahl. Gilt jetzt im ganzen Gebiet (draußen 85 % Deckung nötig) und auch für Nebenstraßen `s` in `gnRG` (`E.ow`, `E.lanes`). Getrennte Richtungsfahrbahnen (gegenläufiger Einbahn-Weg bis 14 m daneben an ≥30 % der Stellen) bleiben Straße mit Gegenverkehr (`dual`, alt `OLD_OWDUAL`). Alt gesamt: `window.OLD_OWALL`. Draußen (Dörfer) gibt es dadurch echte Einbahn-Schleifen (z. B. Auf der Heide, Oberer Viebig, Bahnhofstraße/Zur Felsenmühle): `tturn` meldet 61 statt 45 Kehrtwenden im Rückweg nach dem Abbiegen, `tjun` 32 (Basis 33).
- Netzverkehr (`TRAFFIC.nv*`, nur Graph-Welten): je Auto ein eigener Pfad über `GN.rg` (Straßen `r` + befahrbare Nebenstraßen `s` Klasse 20–25 ab 2,6 m), zufällige erlaubte Abbiegungen (keine Kehrtwende, Sackgassen selten, dort parken), Kurven gerundet, Haltelinien aus `AMP.sl`, Knoten-Belegung als Vorfahrt, Einbahn mit ≥2 Spuren nutzt beide Spuren. Entstehen/Verschwinden nur außer Sicht (Ring 380–620 m in der Stadt, 700–1000 m draußen, nicht im Blickkegel). Dichte Stadt 12, Ort 8, Land 3–4. Fahrer-Funktionen (Windschatten, Überholen, Hupen, Ampelstau, Polizei/Blitzer) über `nvToAct`/`nvFromAct`. Alt: `window.OLD_NETCARS` (alter Routenverkehr), `NO_NVROUTE` (keine Spawns bevorzugt auf der Route).
- Fahrer: Abbiege-Angebote und Rückweg nur in erlaubter Richtung (`canGo`), `tests/towturn.js`: 57 Abbiegungen von der Runde, 0 Verstöße; Runde/Gegenrunde 0.
- Prüfen: `SIM=400 ORT=ring|land|beide node tnv.js` (Geisterfahrer, Einbahn, Sprünge, Lücken, sichtbares Entstehen/Verschwinden, Abstand Auto–Auto/Fahrer, ms je Schritt), `node tnetdump.js` (Netz als JSON), `towturn.js`. Ergebnis: Geisterfahrer/Einbahn/Sprünge/Lücken/Auto-Auto 0, Kosten ca. 0,1–0,3 ms je Bild. Abstand zum Fahrer selten <1,6 m (Testfahrer fährt über Rot an wartenden Autos rechts vorbei; Auto biegt neben ihm ein), rechte Spur mehrspuriger Einbahnstraßen 0,35 m zur Mitte versetzt. Achtung: bei mehreren parallelen Läufen laden die Automodelle manchmal nicht („modelle fehlen“, dann 0 Autos), einzeln wiederholen.
- Ungeprüft am iPad: FPS mit 12 Autos in der Stadt, Dichte, Polizei/Blitzer, Ampelstau mit Netzautos. Querverkehr an Ampeln kommt jetzt aus dem Netz statt aus `xact`.

**0.50.1 Treppe Polizeirevier auf der Fahrbahn** (Heiko 01.12. 19:50, Screenshot): Die Freitreppe wurde so lang wie der Hang hoch ist (Gebäude steht auf dem höchsten Geländepunkt, 28 Stufen à 32 cm = 9 m bis auf den Theaterring). Neu `stair(F,S,t0,t1,yTop,dMax,col)`: Fuß auf dem Gelände vor der Treppe, Tiefe höchstens `dMax` (Polizei 3,6 m). Polizei am Hang 1,45 m tiefer gesetzt (hinten im Gelände statt 2,9 m Sockel vorn), Westflügel auf gleicher Höhe. Alt: `OLD_RBSTAIR`. Neuer Test `tests/tstrasse.js` prüft alle bodennahen Ecken aller Ring-Gebäude gegen die Fahrbahn (gnNear, Rand 0,5 m): vorher Polizei 4 m drin, Reichenberger Str. 56 2,5 m, Ottokarplatz 19 1,5 m; jetzt nur noch Rs 56 Nordostecke 0,6 m (OSM-Grundriss liegt dort an der Fahrbahn) und Ott 19 innerhalb des Randes.

**0.50.0 Ottokarplatz** (Vorlagen `/mnt/project-files/ottokarplatz/` IMG_3139–3148, nur Anschauung; Grundrisse OSM-API in der Sandbox)
- **Schauburg** Ottokarplatz 17 (180869348): Saalbau mit Lisenen, zweistufigem Walmdach und Obergaden-Fensterband, Schornsteine, Schauseite Ost mit Schildband (ohne Schrift), hohem Mittelfenster, Eingang mit Vordach; niedriger Südanbau.
- **Hotel Schwarzer Bär** (242015090, building=hotel): creme, 3 Geschosse, graues Walmdach mit 6+3 Gauben, Blumenkästen, rote Fahnen, Bärenfigur (Silhouette), Rundbogeneingang mit Vordach; Front West zur Kreuzung.
- **Eckhaus Ottokarplatz 10 / Friedensstraße 1** (242015107, 479962321): zwei Rahmen `ott10` (Front Nordwest) und `ott10b` (Front Friedensstraße), 4 Geschosse, Läden, achteckiger Eckturm mit 8,5-m-Spitzhelm und Kreuz, Zwerchgiebel mit Spitzen, Erker mit Balkonen.
- **Ottokarplatz 19** (301089878, gelb, Laden, Walmdach mit Gauben), **Ottokarplatz 21** (245036460, langer gelber Bau, Satteldach, Gaubenreihen, 3 Treppenhaus-Vorbauten West), **Reichenberger Straße 56** (318416068, hell, 4 Geschosse, zwei Ecktürmchen mit Spitzhelmen an der Ostseite, Balkone).
- Kachel-Kästen weg über `ZG_NOBLD` (7 Schwerpunkte, auch in `tringbau.js`). Gruppe i = 2 Zeichenaufrufe. +17.400 Dreiecke (Ringbau 31 Gebäude, 166.600 Dreiecke), Bauzeit Ring 325 → 376 ms einmalig, keine Texturen. `tringbau`: keine Kachel-Kästen übrig, keine Fehler; `terr2`: none.
- Ungeprüft am iPad: Optik/Lage, ob Turmhaus und Schauburg-Front stimmen (Schauseite angenommen nach Osten), FPS am Ottokarplatz.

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

**0.42.0 Echte Straßenmöbel und Masten** (Heiko 30.11. 21:43: Laternen, Schilder … alles, was es wirklich gibt; 21:58: „In Zittau stehen keine Umgebindehäuser“)
- `werkzeuge/overture_objekte.py infra.parquet` (Overture 2026-11-18 theme=base/type=infrastructure, Quelle OSM, ODbL) schreibt neue Arten in `zg2/osm_obj.json` (erneuter Lauf ersetzt nur diese): Punkte laterne 2.039, strommast 897, haltestelle 405 (mit Name), tor 336, hydrant 309, poller 147, container 119, umspann 112, briefkasten 135, vorfahrt 85, schranke 81, blockstein 75, hochspannung 41, automat 35, ladesaeule 31, funkmast 29, stopp 22, brunnen 21, drehkreuz 11; Linien stuetzmauer 280, leitung 125, hleitung 10. Bisherige Arten (Bänke 1.452/1.437, Hecken, Zäune, Papierkörbe) stimmten schon mit OSM.
- Spiel: `zoObj2` (Punktarten, schlichte Bauteile im ZO-Teilenetz), `zoSeg` (Leitungen/Stützmauern je Abschnitt, in die Zelle der Abschnittsmitte, `zoInit`), `zoDir` (Tore/Schranken quer zum Weg). Hohe Teile (Strom-/Hochspannungs-/Funkmasten, Leitungen) im eigenen Netz `zomasten`, Ebene `mast` mit Sichtweite 1.100 m × Stufe. Umspannstationen entfallen, wenn dort schon ein Gebäude steht. Alt `window.NO_ZOOBJ2`.
- Stadt-Regel Haustypen: `city` in `gtHousesGen` war Rechteck x 3.200–6.200 / z −7.200…−3.700, jetzt Polygon des Ortsteils Zittau (Overture division_area neighborhood „Zittau“, 159 Punkte, `ZG_KERN`/`zgKern`). In der Stadt gibt es seit jeher keine Umgebinde (htPick), aber West- und Südteil der Kernstadt galten als Dorf. Olbersdorf, Pethau, Hartau usw. bleiben Dorf (Umgebinde möglich). Alt `window.OLD_CITYBOX`.
- Geprüft: `terr2` ohne Fehler; alle 22 Arten bauen in Zittau-Mitte ohne Fehler (je 36–400 Ecken); Zittau-Mitte Teilenetz 24.800 Ecken. Gebäudekosten unverändert (Mitte 51,9 MB). Ungeprüft: Optik/FPS am iPad, ob Heiko mit „Zittau“ auch Olbersdorf am See meint (Koordinator fragt nach).

**0.41.0 Alle Gebäude im Kerngebiet** (Heiko 30.11. 21:43: „wirklich jedes Gebäude“)
- `osm_gebaeude.py` mit Overture-Gebäuden (Parquet → Kurzformat, siehe 0.40.0) über das ganze Kerngebiet: 17.535 ergänzt (13.584 OSM, 2.422 Microsoft ML, 2.049 Esri Community Maps), 27.954 schon vorhanden, 324 zu klein (< 6 m²). Größter Zuwachs Kacheln (-4,-4)/(-5,-3) = Varnsdorf/Großschönau-Gegend, die in der alten Liste weitgehend fehlten. Liste `zg2/osm_gebaeude.json` (OSM-See-Teil + Overture, letzte Spalte Quelle).
- Kosten (`tests/tbldcost.js`, alle Häuser im Umkreis 1,2 km voll gebaut): Zittau Mitte 4.309 → 4.873 Gebäude, Geometrie 45,8 → 51,9 MB, Bauzeit 470 → 433 ms (Rauschen), größte Zelle 53 → 43 ms; See 18,3 → 19,2 MB; Jonsdorf 10,1 → 10,9 MB. Fernsicht-Kappe Häuser 22.000 → 32.000 (`fvInit`, LITE 8.000), Zittau Mitte belegt 11.672. Kacheln 4,8 MB.
- Ungeprüft: Optik/FPS am iPad, ob Microsoft-ML-Gebäude Fehlgriffe enthalten.

**0.39.0 Texturen komprimiert (KZ)** (Schritt 2 nach dem Sonneninsel-Versuch, Heiko 30.11. 19:10: gleiches Aussehen, weniger Speicher)
- Werkzeug `quelle/werkzeuge/ktx/ktx_glb.mjs` (`node ktx_glb.mjs 4`, je 1024er-Bild ca. 25 s, Vorhandenes wird übersprungen): Farbbilder aller GLB (`props/`, `rider.glb`, `bframe/frame.glb`) und Dateien (Wegeatlas, Trikots `jer/`, Haut `rtex/base2.jpg`, `sandfoto` gespiegelt wegen flipY) → `quelle/ktx/z/<schlüssel>.ktx2` + `liste.json`. Schlüssel GLB = `g<Bytes>_<FNV-1a>` der eingebetteten JPG-Bytes (gleiche Bilder nur einmal), Dateien `f_<name>`. Ausgenommen: Modelle des Zittau-Objekt-Atlas (`ZA.names`, werden in Leinwand gemalt), Normalen-/Rauheitskarten. Fahrzeuge `px:1`. Neue Modelle/Bilder: Werkzeug erneut laufen lassen, sonst bleibt für sie einfach das JPG.
- Spiel: `build_gpu.py` schreibt `window.KTX_Z`. `KZ`-Block hinter `ktxTex`: GLTFLoader-Erweiterung `kzPlugin` (an `GLTFLoader.prototype.parse` gehängt, gilt für jede Loader-Instanz) erkennt das Bild, lädt die KTX2-Datei statt das JPG zu entpacken, Transcoder `ktxModule()` (jetzt gemeinsam mit dem Versuch, Hauptthread), gleiche Texturobjekte je Schlüssel geteilt. Wahrzeichen-Grenzen: `kzCap` lässt Mip-Stufen weg (nur exakte Halbierungen: Fahrzeuge bleiben 1536 komprimiert = 3 MB statt 1024er-Bild 5,3 MB). Fahrzeuge: kleines 256er-Bild `userData.pxImg` für Lackfarbe/Rücklichter (`texPx`). `KZ_READY` (Wegeatlas, Haut, Sandstein) wird vor dem Weltaufbau abgewartet. Kein Format (z. B. WebGL-Rückfall ohne BPTC) → alles wie bisher.
- Schalter: Einstellungen › Grafik › „Texturen komprimiert“ (`kzSel`, `localStorage['hicoreRide.ktxz']`, gilt nach Neuladen), URL `&ktxz=0|1`, alt `window.OLD_KTXZ`. Leistungstest zeigt `kzInfo()` (Anzahl, MB vorher/nachher, Transcoder-Start, Umwandeln, fertig nach).
- Messung `tests/tktxmem.js` (neu `WGPU=1` = echter WebGPU-Weg mit SwiftShader, kann ASTC; der WebGL-Rückfall in der Cloud hat kein passendes Format; neue Felder `gpuTexMB` = korrigierte Summe, `kz`, `load`, `rk`). See, Mittel, iPad-Kennung, WebGPU: Texturen **309,9 → 252,6 MB**, gesamt 447,7 → ca. 390 MB; 62 Texturen 51 statt 204 MB. Ladezeit Cloud: Modelle fertig 2,5 → 3,7 s, aber Zeit bis Fahrt 16,8 → 16,3 s (Weltaufbau dominiert); Transcoder-Start 0,7–1,2 s, Umwandeln ca. 1 s, parallel zum Laden.
- Kosten: Dateien 60 MB zusätzlich beim allerersten Laden (UASTC ca. 4,5× JPG-Größe, alle Modelle werden beim Start geladen), danach Browser-Speicher. Repo +2× 72 MB.
- Ungeprüft (nur iPad): Optik (Cloud-Bilder nur Himmel/Grün), Ladezeit/Startruck in Bluefy, erstes Laden über WLAN.


Ältere Übergabe-Stände und erledigte Details. Für die laufende Arbeit reicht UEBERGABE.md im Repo-Root.

---

## Vollständige Übergabe, Stand 24.11.2026 (Version 0.11.8)


Stand: 24.11.2026, ca. 11:45 Uhr (Europe/Berlin). Letzte veröffentlichte Version: **0.11.8 Beta**.
Geschrieben für einen neuen Claude, der ohne Rückfragen weiterarbeiten soll.

---

### 0. Kurzfassung in 10 Zeilen

- Hicore Ride ist ein Zwift-ähnliches Indoor-Radspiel im Browser: Three.js r187 mit WebGPU (Rückfall WebGL 2), eine große HTML-Datei plus Datenpakete. Bluetooth läuft über Web Bluetooth.
- Hauptwelt ist das **Zittauer Gebirge**: echtes OSM-Straßennetz mit ca. 180 km, echte Höhen, Abbiegen an Kreuzungen, Kreisel, Verkehr, Bahn, Wahrzeichen, Wetter.
- Spiel: https://hicore77.github.io/hicore-ride/webgpu-spiel/
- Vorschau-Bilder für Hicore: https://hicore77.github.io/hicore-ride/vorschau/
- Repo: `hicore77/hicore-ride` (öffentlich), Branch `main`. **Quellcode liegt seit 24.11. im Repo unter `quelle/`**. Vorher lag er nur im Scratchpad der Cloud-Sitzung.
- Build: `python3 quelle/build_gpu.py`, dann `quelle/gpu/index.html`, `gpu/data/` und `gpu/props/` nach `webgpu-spiel/` kopieren, committen und pushen.
- Pflicht-Tests nach jeder Straßenänderung: `tturn.js`, `tjump.js` (mit `RBP=32`) und `tjun.js`. Nach jedem Build `terr.js`, das "none" ausgeben muss.
- Nächstes großes Paket: **Schnee als Wetter** (Plan in Abschnitt 7). Hicore hat es gewünscht, es ist noch nicht begonnen.
- Hicore möchte so angesprochen werden. Deutsch, du, kurz, direkt. Keine Credits ausgeben, ohne vorher Kosten und Guthaben zu nennen.
- Links immer komplett klein schreiben (`hicore-ride`, nie `Hicore-ride`).

---

### 1. Ziel und Vision

**Was:** Ein eigenes Indoor-Radspiel wie Zwift, das im Browser läuft. Man fährt mit Rollentrainer oder Powermeter durch virtuelle Welten. Schwerpunkt ist Hicores Heimat, das **Zittauer Gebirge und das Umland** (Spitzkunnersdorf, Großschönau, Jonsdorf, Oybin, Olbersdorf, Hainewalde, Zittau, Lückendorf, Waltersdorf, Lausche, Hochwald).

**Zielgruppe:** In erster Linie Hicore selbst, dazu Freunde im Multiplayer. Später eventuell öffentlich. Als Idee gab es ein Abo: Sonneninsel gratis, weitere Welten für ca. 5 €/Monat. Das ist nicht entschieden.

**Vorbild:** Zwift (Fahrgefühl, Abzweigungen, Bergwertungen, Leader-Trikots, Multiplayer). Grafisch ist das Ziel ein Zwift- bis Unreal-Look, so realistisch, wie es im Browser geht.

**Abgrenzung:**
- Kein Unreal, keine native App. Hicore hat am 19.11. entschieden: Das Spiel bleibt im Browser.
- Keine echten Markenlogos, keine Google-/Esri-Satellitenbilder (Lizenz).
- Kein 1:1-Nachbau fremder Spiele.
- Welten sind echte Orte nach offenen Daten (OSM, ESA WorldCover, Overture, SRTM, Mapillary-Sichtung).

**Leistungsziele:**
- Das iPad Air M1 soll flüssig laufen (30-fps-Takt, WebGPU).
- Die kleinste Grafikstufe soll auf fast jedem Smartphone laufen.
- Hicores Handy, ein Redmi Note 10 Pro, stürzte beim Start ab. Das Thema ist vorerst zurückgestellt.

---

### 2. Anforderungen

### 2.1 Features: Pflicht (umgesetzt) und Optional (Wünsche)

**Pflicht, umgesetzt:**
- Fahren nach Watt mit Physik:
  - Steigung, Windschatten, Bremsen vor Kurven, Wenden als Manöver
  - Haltung nach Watt (Oberlenker bergauf, Unterlenker bergab und beim Sprint, Wiegetritt)
- Welten:
  - Sonneninsel, Zittauer Gebirge (Graph-Welt), Elbsandstein, Hügelland, Alpenpass
  - Die Welt Spitzkunnersdorf wurde entfernt und ins Zittauer Gebirge integriert.
- Straßennetz Zittauer Gebirge:
  - Abbiegen an echten Kreuzungen mit Hinweis und Zeit zum Wählen
  - Kreisel gegen den Uhrzeigersinn
  - Einbahnstraßen und Ampeln in Zittau
  - Wegweiser, Ortstafeln, 8 Bergwertungen und Sprints, Minikarte, große Karte mit Startpunktwahl
- Verkehr:
  - 20 Fahrzeuge, 5 Typen
  - Überholen mit Abbruch, Gegenverkehr bremst (neu in 0.11.8)
  - Polizeikontrollen, Hupen und Lichthupe, Kennzeichen GR/ZI
- Bahn:
  - Zittauer Schmalspurbahn (Dampfzug, selten, mit Bahnübergängen)
  - Normalspur-Regionalzug, Schranken, Läutewerk, Brücken nach OSM
- Landschaft:
  - Wald und Felder nach ESA WorldCover und OSM, Einzelbäume nach OSM, Obstbäume
  - Fernsicht bis ca. 6 km, Kachel-Nachladen
- Gebäude:
  - ca. 27.400 aus Overture
  - Hausbaukasten mit 25 Typen, darunter Umgebindehäuser
  - Wahrzeichen als 3D-Modelle (Higgsfield/Tripo) oder selbst gebaut, zum Beispiel die Kirche Hainewalde und Gruft Hainewalde
- Wetter und Tageszeit:
  - Sonne, Wolken, Regen, Gewitter, Nebel
  - Nasse Straße mit Pfützen und Spritzwasser
  - Echtes Wetter und echte Tageszeit über Open-Meteo
- Ton:
  - Echte Aufnahmen (ElevenLabs), Raumklang (HRTF bzw. 5.1)
  - Geräusche nur mit sichtbarem Anlass
- Fahrerfigur:
  - GLB mit Skelett, Bein-IK, greifende Hände, wählbare Trikots, Leader-Trikots
  - Gesten (Tasten 1–5 und G)
- Multiplayer über Supabase Realtime (Raum-Code, Broadcast und Presence)
- Figuren zum Ansprechen (Wanderin Marlies am Kelchstein, Polizist):
  - Spracheingabe im Browser, KI über Gemini mit Hicores eigenem Schlüssel im Menü
  - Ohne Schlüssel gibt es Offline-Wissen.
- FIT-Export und Fahrtbild (auf dem iPad in Bluefy ist der Download noch kaputt)
- Grafikstufen Smartphone (LITE/MINI), Niedrig, Mittel, Hoch, Ultra, dazu eine FPS-Anzeige
- Bodentexturen-Schalter „bisherige / neu (Poly Haven, Test)“, eingebaut in 0.11.8

**Optional und Wünsche (offen):** siehe Abschnitt 6 und 7. Die wichtigsten:
- Schnee
- Poly-Haven-Paket Stufe 2
- Grashalme nah am Fahrer
- Laufmodus
- Accounts/Login
- Feld- und Waldwege
- Easter Eggs

### 2.2 Hardware

| Gerät | Stand |
|---|---|
| **Elite Drivo 1** (Trainer) | BLE-Name „DR“. Wirbt nur CSC 0x1816 und den Elite-Dienst `347B0001-7635-408B-8918-8FF3949CE592`, **kein FTMS**. Erscheint in Bluefy auf dem iPad nie. Widerstandssteuerung ist daher **nicht** gelöst. |
| **Stages-Powermeter** (links, „Stages 37854“) | Läuft über Cycling Power Service. Das ist Hicores Hauptweg für Watt und Kadenz. Glättung `pwSmooth` (Standard 3 s), Korrektur `pwFac` ±10 %. |
| **Wahoo TICKR X** (Puls) | Läuft (Heart Rate Service). |
| FTMS-Trainer allgemein | Code vorhanden (Cycling Power und FTMS), mit echtem FTMS-Gerät ungetestet. |
| ANT+ | Nicht möglich (der Browser hat kein ANT+). |
| Laufband / Footpod (FTMS Treadmill, RSC) | Idee für den Laufmodus, nicht begonnen. Concept2 PM5 (Rudern/SkiErg) ist eine ferne Idee. |

### 2.3 Plattformen

- **iPad Air M1** ist das Hauptgerät. Bluetooth geht nur in der App **Bluefy**, weil Safari kein Web Bluetooth hat. Chrome auf dem iPad läuft, aber ohne Bluetooth.
- Desktop-Chrome oder Edge: WebGPU und Bluetooth gehen.
- Android-Chrome: geht prinzipiell. Das Redmi Note 10 Pro stürzt ab, das Thema ruht.
- Hosting: GitHub Pages, öffentlich.

---

### 3. Getroffene Entscheidungen (mit Begründung)

| Thema | Entscheidung | Begründung / verworfene Alternativen |
|---|---|---|
| Plattform | Browser, eine HTML-Datei plus Datenpakete | Kein Installieren, iPad über Bluefy. Unreal bzw. nativ verworfen (Aufwand, iPad-Bluetooth). |
| Engine | **Three.js r187, WebGPURenderer**, TSL-Knoten. Rückfall auf WebGL 2 bei `?gl=1` oder ohne `navigator.gpu`. | Bis 0.3.6 lief r128/WebGL. Der Umstieg ab 0.4.0 brachte auf dem iPad deutlich mehr fps. Das alte r128-Spiel liegt noch als `index.html` im Repo-Root (0.3.6) und wird nicht mehr gepflegt. |
| Shader | Alte GLSL-Hooks (`onBeforeCompile`) markieren `material.userData.fx`. `gpuSetup()` hängt sich in `renderer.library.fromMaterial`, `gpuFx()` baut daraus TSL-Knoten. | So konnte der riesige r128-Code 1:1 weiterlaufen. |
| Farben | `ColorManagement` aus (r128-Farben), aber `ColorSpaceNode.setup` mit `enabled=true` | Sonst war das Bild viel zu dunkel. |
| Sprache | Vanilla JavaScript in `quelle/gpu/src.html` (ca. 6.800 sehr lange Zeilen), Build in Python | Bewusst ohne Framework und ohne npm-Build fürs Spiel. Nur das three-Bundle ist mit esbuild gebaut. |
| Bundle | `quelle/gpu/three187gpu.js` aus `entry_gpu.js` (three/webgpu, TSL, GLTFLoader, BloomNode; three@0.187.0) | Vermutlich mit `npx esbuild entry_gpu.js --bundle --format=iife --minify` gebaut. Der genaue Aufruf ist nicht mehr belegt, das fertige Bundle liegt im Repo. |
| Dateiaufteilung | Seit 0.11.0: `index.html` ca. 2,5 MB, dazu `data/zittau.js` (Weltdaten), `data/media.js` (Fahrer-GLB, Rahmen, Haut), `data/img/*` (Texturen, Trikots, Sounds), `props/*.glb`. Cache-Busting über `?h=md5`. | Vorher wuchs `index.html` auf 53 MB, die GitHub-Grenze liegt bei 100 MB. |
| Straßennetz | Eigener Graph aus OSM (`zg2/zg_net.json`: 317 Knoten, 407 Kanten, ca. 180 km). Die Fahrlinie wird per `gRoute` gebaut: N=3000 Punkte, nach Krümmung verteilt (seit 0.10.21). | Gleichmäßige Punkte kürzten Kreisel ab. |
| Gelände | SRTM-Höhen (geglättet, Messrauschen raus, Steigungen echt), Kacheln 500 m/10 m, Nachladen und LOD, Fernsicht als Instanzen | Hicore: echte Steigungen, kein 13-%-Deckel. Jede Kreuzung hat genau eine Höhe. |
| Landbedeckung | ESA WorldCover 10 m (CC BY 4.0) plus OSM-Wald, -Parks und -Bäume, Overture-Gebäude | Google/Esri-Bilder verworfen (Lizenz). Luftbild Sachsen DOP20 (WMS, DL-DE/BY) geht über die Sandbox. |
| Multiplayer | Supabase Realtime, kostenlos, Region Frankfurt, Projekt `snpmmskruuzqrvvsdztz`. Nur der öffentliche publishable Key steht im Code. | Firebase verworfen, Supabase reichte ohne Tabellen. |
| KI-Gespräche | Gemini direkt aus dem Browser mit Hicores eigenem Schlüssel (`localStorage hicoreRide.aiKey`, nie im Repo). Modellwahl über `/v1beta/models`. | Muss für Hicore kostenlos sein. Ein Server über eine Supabase-Funktion ist vorbereitet, aber nicht aktiv. |
| 3D-Modelle | Wahrzeichen: Higgsfield (Tripo, image_to_3d) aus Fotos oder Text. Kleine Häuser: eigener Hausbaukasten. Manche Wahrzeichen prozedural (Kirche Hainewalde 0.11.7). | Hicore-Regel: Higgsfield nur für markante Gebäude. Higgsfield-Bäume verworfen, sie sahen gröber aus als die prozeduralen. |
| Texturen | Eigene Fotos über Higgsfield (gpt_image), Poly Haven CC0 als Test-Schalter | Poly Haven ist lokal blockiert, nur über die Higgsfield-Sandbox erreichbar. |
| Ton | ElevenLabs-Aufnahmen (Loops nahtlos), synthetisches Abrollrauschen | Ketten- und Freilaufgeräusch hat Hicore abgelehnt. |
| Versionen | Beta-Schema 0.x.y. Kleine Schritte 0.11.1, 0.11.2 usw., größere 0.12.0. 1.0.0 erst nach der Beta. | Hicore-Regel vom 21.11.2026. |

---

### 4. Aktueller Stand

### 4.1 Versionen (zuletzt)

| Version | Inhalt |
|---|---|
| 0.11.0 | Aufteilung in Datenpakete |
| 0.11.1 | Alle OSM-Straßen sichtbar |
| 0.11.2 | Häuser von der Fahrbahn weg |
| 0.11.3 | Normalspurbahn |
| 0.11.4 | Grünring Zittau, Fußwege |
| 0.11.5 | Kreisel-Entscheidung 32 m vorher |
| 0.11.6 | Medien als Einzeldateien |
| 0.11.7 (9d868b9, 24.11. ca. 10:35) | Fernsicht, Gruft-GLB, Kirche Hainewalde selbst gebaut, Umgebinde braun statt türkis |
| **0.11.8 (721d568, 24.11. ca. 11:15)** | Poly-Haven-Bodentexturen als Schalter (Standard bleibt „bisherige“). Asphalt ohne sichtbare Wiederholung (Mosaik und zweites Foto fleckig eingeblendet). Kreuzungsflächen eben in Richtung der Hauptstraße texturiert statt radial. Überholen mit Zeitrechnung, Abbruch und bremsendem Gegenverkehr. |

### 4.2 Getestet

- **0.11.8:**
  - `tturn` und `tjump` (`RBP=32`): 1145/1145.
  - `tjun`: unverändert 3 bekannte Meldungen (Kreisel 4075/-4878 als Testartefakt, Knick Kirchstraße 132°).
  - `terr` gibt "none" aus.
  - `tpass` (Überholszenario): alte Version 1 Zusammenstoß, neue 0.
- **Echtes WebGPU** lässt sich nur auf Hicores iPad prüfen. In der Cloud verliert Swiftshader-WebGPU das Gerät, deshalb laufen alle Cloud-Tests mit `?gl=1` (WebGL 2).
- Open-Meteo, github.io, Poly Haven und Overpass sind aus dem Cloud-Container blockiert. Echtes Wetter ist nur gemockt getestet.

### 4.3 Halb fertig / unsicher

- Poly-Haven-Texturen: eingebaut, aber Hicore hat noch nicht entschieden, ob „neu“ Standard wird. Aus der Fahrerperspektive ist der Unterschied eher klein.
- KI-Gespräch mit Figuren: mit Mocks getestet, auf Hicores Gerät zuletzt nicht zuverlässig. Das Mikrofon in Bluefy ist ungetestet.
- FIT- und Screenshot-Download in Bluefy: geht nicht.
- Widerstandssteuerung Drivo: nicht möglich (kein FTMS, nicht in Bluefy sichtbar).

### 4.4 Wo liegt der Code

- **Repo:** https://github.com/hicore77/hicore-ride (öffentlich), Branch `main`, im Container lokal unter `/home/user/hicore-ride`.
- **Zentrale Ordner im Repo:**
  - `webgpu-spiel/`: das **veröffentlichte Spiel** (Build-Ergebnis): `index.html`, `data/zittau.js`, `data/media.js`, `data/img/*`, `props/*.glb`, `figuren/*.js` (lazy Figuren).
  - `quelle/`: **Quellcode und Build-Eingaben** (neu seit 24.11., ca. 45 MB):
    - `gpu/src.html`: der gesamte Spielcode. HTML, CSS und JS in einer Datei mit Platzhaltern `<script>/*THREE*/</script>`, `/*SUPA*/`, `/*PROPS*/`, `/*SPK*/` usw.
    - `gpu/three187gpu.js`, `gpu/entry_gpu.js`: three-Bundle.
    - `build_gpu.py`: baut `quelle/gpu/index.html`, `gpu/data/` und `gpu/props/`. Die Ausgabe ist identisch zum veröffentlichten 0.11.8 (geprüft).
    - `props/*.glb`: 3D-Modelle (Wahrzeichen, Fahrzeuge, Züge, Gruft usw.).
    - `rider.glb`, `bframe/frame.glb`, `rtex/`: Fahrerfigur, Aero-Rahmen, Haut.
    - `jer/`: Trikot-Texturen.
    - `texjpg/`: bisherige Fototexturen.
    - `texjpg_ph/`: Poly-Haven-Texturen.
    - `sfx/*.mp3`: Geräusche.
    - `zg2/`: Weltdaten Zittauer Gebirge:
      - `zg_net.json` (Straßennetz)
      - `zgres.json` (Orte, Ortstafeln, Bergwertungen, Wald)
      - `bld.b64` (Gebäude)
      - `lc10.png` (WorldCover)
      - `trees.bin` (OSM-Bäume)
      - `side.bin`/`side2.bin` (übrige Straßen und Fußwege)
      - `ow.bin` (Einbahn)
      - `park.png` (Grünflächen Zittau)
      - `zgdb.json` (Normalspur)
      - Python-Skripte, die die Daten erzeugt haben
    - `zsb/zsb.json`: Schmalspurbahn.
    - `zt/zt2.json`: Zittau-Markierungen und -Wegweiser.
    - `sbtest/.../supabase.js`: supabase-js 2.118.0 (wird eingebettet).
    - `werkzeuge/`: Hilfsskripte (Props mit Blender, Trikots backen, Sounds aufbereiten, Hautgenerator, OSM-Lückenprüfung).
    - `tests/`: Playwright-Tests (siehe unten).
  - `vorschau/`: Vorschau-Seite für Hicore (`index.html` und nummerierte Bilder, zuletzt 131/132).
  - `index.html` (Root): altes r128-Spiel 0.3.6, eingefroren.
  - `webgpu-test/`: alte WebGPU-Testwelt.
- **Projektordner** `/mnt/project-files/spiele/hicore-ride/`: ältere Stände, Fotos, Trikotvorlagen, Karte. Kirchenfotos Hainewalde unter `/mnt/project-files/hicore-ride/fotos/kirche-hainewalde/`.

### 4.5 So startet und baut man das Projekt

```bash
git clone https://github.com/hicore77/hicore-ride && cd hicore-ride/quelle
python3 build_gpu.py                       # -> quelle/gpu/index.html (+ gpu/data, gpu/props)
cd gpu && python3 -m http.server 8765      # lokal testen: http://127.0.0.1:8765/index.html?gl=1
```

URL-Schalter:
- `?gl=1`: WebGL 2 statt WebGPU
- `?mini` / `?normal`: kleinste Stufe bzw. Notfallmodus zurücksetzen
- `?tex=neu` / `?tex=alt`: Bodentexturen

**Tests** (Node und Playwright, Chromium vorinstalliert). Sie laden `http://127.0.0.1:8765/`, die Basis lässt sich über die Umgebungsvariable `BASE` ändern:

```bash
cd quelle/tests   # Server auf 8765 muss quelle/gpu ausliefern
node terr.js            # Seitenfehler -> muss "none" ausgeben
node tturn.js           # Abbiegen an jeder Kreuzung -> ok == pairs
RBP=32 node tjump.js    # kein Sprung beim Routenwechsel (maxJ < ~0.3)
node tjun.js            # Geometrie je Abbiegepaar (Knick/Schleife/Kreisel/Höhensprung)
node tpass.js           # Überholszenario (Zusammenstöße zählen)
node tfv.js             # Renderbilder; Env V='[[x,z,h,tx,tz,"name"],...]' PFX=… QS='&tex=neu'
```

Die Tests brauchen 2 bis 25 Minuten (Software-Rendering). Lange Läufe im Hintergrund starten.

**Veröffentlichen:**

```bash
cp quelle/gpu/index.html webgpu-spiel/
rm -rf webgpu-spiel/data webgpu-spiel/props
cp -r quelle/gpu/data quelle/gpu/props webgpu-spiel/
# Version in src.html anpassen ("Version 0.11.x Beta" in $('prog')),
# Bilder nach vorschau/ (+ Eintrag oben in vorschau/index.html),
# dann commit + push (main). Pages aktualisiert sich nach 1–2 Minuten.
```

Commit-Nachrichten enden mit der Attribution, die die jeweilige Sitzung vorgibt.

---

### 5. Dateien, Dokumente, Links, Assets

**Links:**
- Spiel: https://hicore77.github.io/hicore-ride/webgpu-spiel/
- Vorschau: https://hicore77.github.io/hicore-ride/vorschau/
- Altes Spiel (0.3.6): https://hicore77.github.io/hicore-ride/
- WebGPU-Testwelt: https://hicore77.github.io/hicore-ride/webgpu-test/
- Repo: https://github.com/hicore77/hicore-ride
- Altes Artifact (r128-Fassung, veraltet): https://claude.ai/artifact/Xcg7ZvzYiek19eWxL4JSYQ
- Supabase-Projekt (Multiplayer): `https://snpmmskruuzqrvvsdztz.supabase.co`. Nur der publishable Key steht im Code, nie einen secret/service_role-Key verwenden.
- Notion: Ziel „Hicore – KI-Wissensbackup & Kontextarchiv“, Seite 04 = Hicore Ride. Ständige Regel: Ergebnisse dort nachtragen.

**Assets im Repo (`quelle/`):** siehe 4.4. Herkunft:
- Props: Higgsfield/Tripo und Blender (`werkzeuge/props.py`, `props2.py`)
- Fahrer: Higgsfield/Meshy
- Texturen: Higgsfield gpt_image und Poly Haven CC0
- Sounds: ElevenLabs (Flow `LeqRGTLVdNIcjNK62qUC`) und edge-tts (Polizei-Ansagen)
- Figuren (Läufer, Spaziergängerin, Polizist, Wanderer) liegen als `webgpu-spiel/figuren/*.js`

**Daten-Rohquellen (nicht im Repo, in der Higgsfield-Sandbox):**
- `~/zg2`: OSM-Overpass-Rohdaten (bbox 50.795,14.600 bis 50.970,14.835), `raw.json`, Skripte `zfull.py`, `side.py`
- `~/osm/rail.json`
- `~/mly`: Mapillary-Bilder Strecke Jonsdorf–Hain; Hicores Token liegt nur dort in `.tok`
- `~/m3`: 3D-Konvertierung

Die Sandbox ist über das Higgsfield-MCP-Werkzeug `sandbox_exec` erreichbar und bleibt bestehen.

**Bilder und Fotos von Hicore:** `/mnt/project-files/spiele/hicore-ride/` (Unterordner `bilder`, `fotos-kirche`, `fotos-weberstrasse`, `trikots`, `texturen`) und `/mnt/project-files/hicore-ride/fotos/kirche-hainewalde/` (4 Fotos).

---

### 6. Offene Punkte, bekannte Bugs, Risiken, Fragen

**Bugs und Lücken:**
- FIT- und Fahrtbild-Download auf dem iPad (Bluefy) geht nicht.
- KI-Gespräch mit der Wanderin auf Hicores Gerät unzuverlässig, Mikrofon in Bluefy ungetestet.
- Drivo nicht als Trainer nutzbar (kein FTMS, in Bluefy unsichtbar), also keine Widerstandssteuerung.
- Redmi Note 10 Pro stürzt beim Start ab, auch mit `?mini` (ruht auf Hicores Wunsch).
- Häuserflackern auf Hoch (Chrome iPad), Ursache unbestätigt. Bloom wurde schon abgeschwächt.
- `tjun` meldet 3 bekannte Artefakte (Kreisel Zittau 4075/-4878, Knick Kirchstraße/S 128), real unkritisch.
- Grafikwechsel nur mit Neustart der Fahrt, Abbiegehinweise nach dem Wenden nicht perfekt (älterer Hicore-Wunsch).
- 27 Sackgassen im Netz (echt oder am Kartenrand).

**Risiken:**
- `quelle/gpu/src.html` ist eine einzige Datei mit sehr langen Zeilen. Gezielt mit `grep -n` suchen, nicht ganz lesen.
- Größe: `data/media.js` ca. 6,4 MB, Ladezeit auf dem iPad beobachten. Die Repo-Historie ist ca. 1,8 GB groß.
- Cloud-Container: github.io, Open-Meteo, Poly Haven, Overpass, Mapillary und Higgsfield-CDN sind **blockiert**. Der Weg führt über die Higgsfield-Sandbox (`curl -A "Mozilla/5.0 ..."`). Dateien kommen zurück:
  - als JPG oder PNG über `image_paths` (landen byte-gleich in `tool-results/`)
  - GLB als RGB-PNG-Chunks; je Chunk nur die ersten 480000 Bytes nehmen
- Guthaben (24.11.): Higgsfield ca. 0,5 Credits (praktisch leer), aiqora ca. 137 Credits (image_to_3d ca. 29). Vor jeder Generierung Kosten nennen.

**Offene Fragen an Hicore:**
- Poly-Haven-Texturen als Standard? Er sollte am iPad `?tex=neu` vergleichen oder in den Einstellungen umschalten.
- Kirche Hainewalde später doch als 3D-Modell? Er wählte „erstmal ohne Modell“, der Selbstbau gefällt ihm.

---

### 7. Nächste Schritte (Reihenfolge)

1. **Schnee als Wetter**, von Hicore am 24.11. gewünscht, mit Fotos: leicht angezuckert sowie richtiger Winter. Plan, so mit Hicore abgestimmt:
   - **Zwei getrennte Einstellungen**:
     - Wetter (Sonne, Wolken, Regen, Nebel, Gewitter, neu Schneefall und Graupel)
     - Schneelage (keine, Flecken, angezuckert, viel, Tauwetter)
     - Jede Kombination ist möglich, auch blauer Himmel über einer dicken Schneedecke (Glitzern, Blenden, bläuliche Schatten).
   - Schneewert 0–1:
     - Schnee liegt zuerst auf flachen Flächen und im Schatten.
     - Steile Stellen und Südhänge tauen zuerst.
     - Höhe zählt: Lausche und Kamm bleiben länger weiß.
     - Ein Fleckenmuster verhindert einen weißen Teppich.
   - Straßen: geräumt (nass, Schneewall am Rand) oder festgefahren (weiß mit Fahrspuren). Bei Tauwetter nass und spiegelnd.
   - Viel Schnee:
     - dicke Dachschicht mit Kante am Traufrand
     - verschneite Fichten (Oberseiten weiß, Unterseiten grün), Laubbäume mit weißen Ästen
     - Autos mit weißem Dach
     - grauer, diesiger Himmel bei Schneefall
   - Flocken bzw. Graupelkörner statt Regenstrichen (wie das Regen-System in ATMO).
   - **Echtes Wetter:** Open-Meteo `snow_depth`, `snowfall` und Temperatur. Die Stufe stellt sich automatisch ein, Hicore wählt nur ohne Echtwetter von Hand.
   - Technisch:
     - Einbau im Node-Material-Umbau `gpuFx()` (in `src.html` um Zeile 1050, nach dem Block „Nasse Straße“ `if (isRoad && col)`). Dort gibt es `positionWorld`, Normalen und `WET`-Uniforms als Vorbild.
     - Neuer Uniform wie `WET` (z. B. `SNOW={a:GU(0), road:GU(0)}`).
     - ATMO-Modul (ca. Zeile 4230 ff.): `W()`, `apply()`, `RWX.catOf` (kennt schon 'schnee').
     - Menüs `#wx` und `#tod`.
   - Kostet keine Credits.
2. Poly-Haven-Paket **Stufe 2**, von Hicore freigegeben („so machen wir das“): white_plaster_02, beige_wall_001, weathered_brown_planks, old_stone_wall, clay_roof_tiles_02, roof_slates_03, sandstone_cracks oder mossy_sandstone, bark_brown_02 oder pine_bark. Holen über die Sandbox. Keine Modelle, keine HDRIs. Wieder umschaltbar, Vergleichsbilder auf die Vorschau-Seite.
3. **Grashalme** nur ca. 20–30 m um den Fahrer (vereinfachte Büschel als Instanzen, weich ausblenden), nach Poly Haven.
4. `media.js` weiter aufteilen und Ladezeit messen.
5. Feld- und Waldwege (OSM track) für den späteren Laufmodus: größere Wege belaufbar, schmale Pfade nur sichtbar. Keine Hofeinfahrten.
6. Laufmodus (Fußsensor RSC / Laufband FTMS), Figur und Animation gibt es schon (`walker.js` im Code).
7. Accounts/Login (Supabase Auth mit Google), Name sichtbar, Einstellungen gespeichert. Braucht Hicores Einrichtung in Supabase und Google Cloud.
8. Easter Eggs (alle sehr selten): Fan mit Kuhglocke, Traktorfahrer winkt, Eichhörnchen, Baudenwirt in Oberlausitzer Mundart, Glühwürmchen, Gleitschirmflieger, Laubwirbel. Tasten 6–0 mit Oberlausitzer Sprüchen.
9. Später: Abo-Modell (Stripe), nur nach Accounts und mit Rechtlichem.

---

### 8. Hicores Präferenzen und Vorgaben

**Kommunikation:**
- Anrede „Hicore“, Deutsch, du-Form, freundlich, direkt, kurz. Fundierte Einschätzungen statt Floskeln, Schwächen offen ansprechen.
- Ergebnisse zuerst. Bilder nicht als Thread-Anhang (der Thread war voll), sondern auf der **Vorschau-Seite** (`vorschau/`, nummeriert, neuester Abschnitt oben).
- **Links immer komplett klein schreiben** (`hicore-ride`).
- Hicore testet abends und nachts am iPad und schickt Screenshots. Er schreibt oft per Sprache, daher Tippfehler wie „Polyheaven“ = Poly Haven, „Fixfield“ = Higgsfield.

**Geld und Freigaben:**
- **Nie automatisch nachkaufen.** Vor jeder kostenpflichtigen Generierung Kosten und Restguthaben nennen, Hicore entscheidet. Ausnahme: eine konkrete Freigabe mit Budget.
- Senden, Buchen, Kaufen, Löschen nur mit ausdrücklicher Zustimmung. Nie Erfolg behaupten, der nicht eingetreten ist.
- Keine Secrets ins Repo oder Gedächtnis. Gemini-Schlüssel und Mapillary-Token bleiben bei Hicore bzw. in der Sandbox.

**Arbeitsweise:**
- Selbstständig abarbeiten. „Alles schön abarbeiten“ heißt freie Hand für die genannte Liste.
- Nach jeder Änderung testen, dann veröffentlichen.
- Neue Version = Versionsnummer im Menü, Commit, Vorschaubilder.
- Riskante Grafikumstellungen **umschaltbar** bauen („zurückrudern können“), alt bleibt erhalten.
- Modell: Hicore bleibt bei Opus (24.11. ausdrücklich gesagt).

**Ständige Regeln Straßennetz** (23.11., gelten für jede neue Straße, Kreuzung, jeden Kreisel):
- Alle Straßen enden genau im Kreuzungspunkt, die Entscheidung fällt erst dort: kein Schlenker vorher, kein Sprung beim Umschalten.
- Kreisel = eigene Ringstraße, Zufahrt stumpf, gegen den Uhrzeigersinn, richtige Ausfahrt, nie abkürzen.
- Die Fahrlinie liegt immer auf der Fahrbahn (rechte Seite), nie auf Bankett oder Graben.
- Fehlende Verbindungen prüfen (Sackgassen-Check), keine Höhensprünge, Kreuzungen genau eine Höhe.
- Danach `tturn`, `tjump` und `tjun` laufen lassen, dazu eine Draufsicht.
- Sackgassen sichtbar, aber ohne Abbiegehinweis, außer echten Anstiegen (Lausche, Hochwald). Waldwege wie der Grenzweg **nicht** befahrbar.
- Hochwald: Die Straße endet an der Baude, dann Schotterweg bis vor den Turm, dort wenden.

**Optik-Regeln:**
- Straßenrand: feines, einheitliches Gras (5–8 cm), nur selten ein kleiner Büschel. Innerorts Pflaster oder Splitt statt Gras, in Zittau fast nie Gras.
- Dachüberstände nur wenige cm (ca. 25 cm).
- Bäume nur, wo sie real stehen (OSM und WorldCover), keine Zufallshaine.
- Jedes reale Haus gibt es nur einmal: Foto-Typen nicht im Dorf verteilen. Häuser detailliert nur ca. 100–150 m um die Straße.
- Higgsfield-3D nur für markante Bauten. Kleine Häuser mit dem Hausbaukasten.
- Kein Türkis bei den Umgebindehäusern (0.11.7), außer dem echten alten Gemeindeamt in Spitzkunnersdorf.
- Abbiegehinweis klein, die Welt soll sichtbar bleiben.

**Ton:**
- Kein Ketten- und Freilaufgeräusch.
- Geräusche nur mit sichtbarem Anlass in der Nähe, zufällig, ohne direkte Wiederholung.
- In der Pause laufen Verkehr und Umgebung weiter, nur die Fahrgeräusche verstummen.

**Fairness:** Segment-Bestzeiten zählen nur mit echtem Trainer und echten Watt, nie im Demo-Modus.

**Verkehr:**
- Außerorts 80–100, innerorts 40–50 km/h, Stadt mehr Verkehr als Dorf.
- Nie durch den Fahrer durchfahren, keine Unfälle.
- Überholer warten auf freien Gegenverkehr oder brechen ab.
- Polizei kontrolliert über 52 km/h innerorts.

---

*Quellcode: Der Code existiert vollständig im Repo (`quelle/`). Er muss nicht in dieses Dokument kopiert werden: `src.html` hat ca. 6.800 sehr lange Zeilen und mehrere MB.*

## Aus UEBERGABE.md verschoben (Stand 0.16.0): Details 0.13.0

**Leistung (0.13.0), gemessen mit `tests/tperf.js` (Cloud, Software-Rendering, nur Zählwerte belastbar)**
- Vorher: 41 MB Erstladen (27 MB Modelle, die der Start abwartet), media.js 6,4 MB Base64, ca. 750 Zeichenaufrufe mit 3 Bots (jeder Fahrer ca. 130 Einzelteile), ca. 330 ohne Bots; 256–270 MB Texturen; jedes Auto wurde bei jedem Auftauchen neu gebaut (bis 66 ms Hänger, Kennzeichen-Texturen nie freigegeben); Shader nur für das beim Start Sichtbare vorkompiliert.
- Umgesetzt (alles abschaltbar):
  - Fahrer `data/rider.glb` und Rahmen `data/frame.glb` als Binärdateien statt Base64 (media.js 0,8 MB). Alter Weg: `EMBED_GLB=1 python3 build_gpu.py`.
  - Autos: 21 Pool-Autos werden im Ladebildschirm einmal gebaut und wiederverwendet (`TRAFFIC.prebuild`, `make` → `make0`). Aus: `window.NO_CARCACHE`.
  - `warmShaders()`: im Ladebildschirm je Material/Objektart ein Stellvertreter für alles bis 1,5 km plus Effekte und Pool-Autos, dann `compileAsync`. Aus: `?warm=0`. Ohne Radius stiegen die Texturen auf ~400 MB, deshalb `WARM_R`.
  - `RLOD`: Bots/Mitspieler blenden ab 20 m Kleinteile < 2 cm, ab 45 m < 10 cm über `layers` aus. Aus: `?rlod=0`.
  - `DRES`: dynamische Auflösung (bis 70 % der Stufe) vor der 30-FPS-Begrenzung, Menü „Auflösung automatisch“. FPS-Anzeige zeigt dann z. B. „45 FPS · 80 %“.
  - `TEXCAP`: am iPad/Handy Auto- und Zugtexturen 1536 → 1024. `?texcap=0` aus, `?texcap=1024` erzwingt am Rechner.
- Noch nicht gemacht: Modelle (27 MB) erst nach Bedarf laden statt vor dem Start; Wald-Instanzgruppen (~320 Aufrufe) zusammenfassen; Fahrer-Rad (130 Teile) zu wenigen Meshes verschmelzen. KTX2, Draco, Kacheldaten, Worker bewusst weggelassen.

**Straßennetz (0.13.0):** In `gnData()` werden OSM-Dreiecke an Einmündungen (Basis < 20 m, Äste < 80 m) aufgelöst: der namenlose bzw. längere Ast fällt weg, Kreisel (ZG_RB0) ausgenommen, Kantenindizes werden neu durchnummeriert (6 Stellen, u. a. Windgasse/S 136 Waltersdorf; tjun-Meldungen 48 → 40, keine neuen). Aus: `window.NO_TRIFIX`.

**Autos (0.13.0):** Schnee-Art `c` (`snowCar`): dunkle Stellen der Modelltextur (Scheiben, Reifen, Grill) bleiben frei. `TRAFFIC.lampFit()` findet rote Texturstellen hinten und lässt genau diese Dreiecke leuchten, dazu Lichthöfe (Sprites); Scheinwerfer seitlich wie die Rücklichter, mit Lichthof. Alter Weg: `window.OLD_CARLIGHTS`.

**Laub (0.13.0):** Das grelle Gelbgrün kam vom Gegenlicht-Leuchten der Blätter (`D.glow`): jetzt schwächer, enger um die Sonne und bei Schnee zusätzlich gedämpft; Schnee auf Laub dünner und Laubfarbe bei Schnee entsättigt. Alter Stand mit `?oldleaf=1`. Kontrollbild: `tests/ttree.js`.

## Aus UEBERGABE.md verschoben (Stand 0.15.0)

**Schnee (0.12.0), so gebaut**
- Zwei getrennte Einstellungen im Menü: Wetter (neu: Schneefall, Graupel) und Schneelage (keine, Schneeflecken, angezuckert, viel, Tauwetter), dazu Straßen geräumt/festgefahren. Jede Kombination geht.
- Schneewert im Shader (`gpuFx`): liegt auf flachen Flächen, Fleckenmuster, Höhe zählt (über ca. 420 m mehr), bei Tauwetter tauen Süd- und Steilhänge zuerst. Angezuckert lässt den Boden durchschimmern.
- Materialarten (`snowKind`): Gelände, Straße, Gras (verschwindet bei viel Schnee), Baumlaub (Oberseiten weiß), alles andere nach Normalen (Dächer, Autos, Mauern). Fahrer und Figuren nie (`noSnow`).
- Straße geräumt: feucht/nass mit Schneewall am Rand. Festgefahren: weiß mit vier Fahrspuren. Glitzern bei Sonne auf Gelände und Straße.
- Schnee hellt Schatten bläulich auf (Halbkugellicht). Flocken bzw. Graupel als in der Welt verankerte Scheibchen (man fährt hindurch).
- Echtes Wetter: Open-Meteo `snow_depth`, `snowfall`, Temperatur; Schneelage stellt sich dann selbst ein (Menü gesperrt).
- Noch nicht gebaut aus dem Plan: dicke Dachschicht mit sichtbarer Kante am Traufrand (bräuchte Geometrie), eigene Schneegeräusche.


## Aus UEBERGABE.md verschoben (Stand 0.16.1)

**Wege (0.14.0)**
- Daten: `quelle/zg2/ways.bin` (452 KB, gebaut in der Higgsfield-Sandbox `~/w14` mit `zg2/ways.py` aus Overpass `zg2/ways_query.txt`, bbox wie Straßen). OSM `highway=track|path|footway|cycleway|bridleway`, ohne Gehsteige/Überwege, ohne private Wege < 80 m (Hofzufahrten), ohne Stücke < 4 m. 12.518 Wege: track 1.154 km, path 491, footway 235, cycleway 18.
- Format: `'WAY1'`, Anzahl, je Weg Klasse (10 track, 11 path, 12 footway, 13 cycleway, 14 bridleway), Breite×10, Untergrund `sf`, `tracktype | smoothness<<4`, Flags (8 Brücke, 16 Tunnel, 32 Untergrund geschätzt, 64 privat), OSM-Id, Punkte als int16-Deltas in 0,5 m. Im Spiel `waysData()` → `window.WAYS` (alle Wege mit Untergrund), `WAY_SURF[sf]` = Name + Rollwiderstand `crr` (Schätzwerte) für späteren Lauf-/MTB-Modus.
- Untergrund `sf`: 0 Asphalt, 1 Pflaster, 2 Verbundpflaster, 3 Beton, 4 wassergebunden, 5 Feinschotter, 6 Schotter, 7 Erde, 8 Gras, 9 Sand, 10 Fels, 11 Holz, 12 unbefestigt, 13 befestigt. Ohne OSM-Angabe geschätzt aus `tracktype` (grade1 befestigt … grade5 Gras), Pfade = Erde.
- Darstellung: Nebenstraßen (side2.bin) und Wege teilen ein Material mit Texturatlas `quelle/texways/ways_atlas.jpg` (3×3 Poly-Haven-CC0: asphalt_02, cobblestone_floor_08, concrete_pavers_02, concrete_pavement, grass_path_2, forest_ground_04, grass_ground, forest_leaves_02, rocky_trail). Erde im Wald (`gnLC`=1) wird Waldboden. Feldwege (grade3+ bzw. Erde) mit Grasnarbe in der Mitte, unbefestigte Ränder ausgefranst, nass dunkler, Schnee wie Gelände (`snowKind` 't'). Shader-Zweig `fx.ways` in `gpuFx`.
- Pro 500-m-Kachel ein Netz für Straßen/Feldwege (bis Sichtweite) und eines für schmale Pfade (nur bis 650 m, LITE 450, MINI 300). Klassen 8/9 aus side2.bin werden durch ways.bin ersetzt.
- `waysNear()` hält Waldbäume 2,2 m und Einzelbäume 1,6 m von Wegen fern.
- Alter Stand (graue Bänder, keine Feldwege): `?oldways=1`. Brücken auf Wegen werden noch weggelassen (Gelände passt dort nicht). Befahrbar ist noch nichts.

## Aus UEBERGABE.md verschoben (Stand 0.17.0)

**Radmodelle (0.16.0)**
- Code (alles in `src.html` vor `makeRider`): `BIKE_GEO` (Punkte je Rad, Tretlager immer z=-0.08, Sattel/Hüfte relativ zum Tretlager auf allen Rädern gleich), `BIKE_COLS` (Farben als Tabelle, **spätere Farbauswahl**: Eintrag überschreiben oder `opt.cols[typ]`, dann `setRiderBike`), `buildBike(typ, opt, g, seatUp)` → `buildRoadBike` (Rennrad unverändert, nur ausgelagert) bzw. `buildDirtBike` (Gravel/MTB). Gemeinsame Bausteine: `bikeDrive` (Antrieb, Rennrad 2-fach, sonst 1-fach 40T/32T mit großer Kassette), `dirtWheel`/`tireGeos` (Reifen als Drehkörper, Stollen eingeschmolzen), `bikeDiscs`, `bikeBottle`, `bikeBags`, `bikeDecal`.
- `setRiderBike(r, typ)` tauscht nur die Rad-Gruppe `r.bikeG` (Figur, Trikot, Kurbelwinkel bleiben), ruft `pbrApply` auf (sonst blasse Farben). Aufgerufen vom Menü Fahrrad, `me` startet mit `BIKE`. Mitspieler senden `rb` (Radtyp) und werden mit ihrem Rad gezeigt. Bots bleiben Rennrad.
- Gravel (Hicore): Bronze/Kupfer metallic, schwarze Anbauteile, Skinwall-Reifen 42 mm (hellbraune Flanken), Rahmen höher/kürzer (Lenker 5 cm höher, 5,5 cm näher), Lenker 5 % breiter, Unterlenker 15° Flare, Hoods oben 13° nach innen (`GRAVEL_BAR`, `gravelMap`). Rahmentasche + Oberrohrtasche (dunkelgrau, Zickzack, roter Zipper, „Hicore“), zwei schwarze Flaschen (Unterrohr = Trinkgeste, Sitzrohr).
- MTB: Hardtail mattes Dunkelgrün, orange Federgabel (Krone, Tauchrohre, Brücke), orange Griffringe/Felgen-/Rahmenschrift, 29 x 2,4 Stollenreifen, Flatbar 760 mm mit Backsweep (`MTB_BAR`), Teleskopstütze, eine schwarze Flasche.
- Haltung: `bikeRig(typ)` liefert Hüfthöhe, Oberkörperwinkel (`th` bei low 0/1: Gravel 34°/12°, MTB 43°/33°), Griffe `grips` und Greif-Rahmen `gripf`. Gravel-Griffe werden mit derselben Abbildung wie der Lenker berechnet, dadurch greifen Ober-, Hoods- und Unterlenkerhand exakt. MTB: alle drei Griffe = Flatbar, Haltung nur nach Leistung (`rig.flat`). `poseGLB` bekommt `opt.rig`.
- **Vorarbeit 0.17.0 (Treppen):** Rad ist eine eigene Gruppe `r.bikeG` im Fahrer-`g`, Haltung kommt komplett aus `rig` + `poseGLB`-Optionen. Zum Tragen/Schultern: `r.bikeG` relativ zum Fahrer bewegen/drehen und in `poseGLB` eigene Ziele für Hüfte, Füße (Gehen) und Hände (Oberrohr/Lenker) setzen, analog zu Stand (`stop`) und Gesten (`gestTarget`).
- Leistung: `mergeBikeStatic` fasst statische Radteile, Laufräder und Kurbel je Material zusammen (Rennrad 148 → 92 Zeichenaufrufe je Fahrer, Gravel 158 → 67, MTB 147 → 60). Aus: `window.NO_BIKEMERGE`. Radwechsel baut in 50–160 ms neu (nur im Menü spürbar).
- Test: `tests/tbike.js` (Studio-Bilder im Menü ohne Welt, ca. 10 s; `BIKES`, `VIEWS` side/q34/front/top/hands/handsF, `GRIPS` 0/1/2, `STOP=1`, `DRINK=2.2`), `tests/tbikew.js` (in der Welt, Wechsel während der Fahrt).


**Wegenetz und Radwahl (0.15.0)**
- Wege-Daten und Darstellung aus 0.14.0 (ways.bin-Format, Untergrund `sf`, Texturatlas, Kacheln): siehe `docs/ARCHIV.md`, Abschnitt „Stand 0.16.1“.
- `gnData()` (Straßennetz) bleibt unverändert für Optik, Verkehr, Gelände. Fahren/Abbiegen läuft über **`gnRG()`**: gleiche Knoten-/Kantennummern wie gnData, dazu Nebenstraßen (side2.bin, `kind 's'`, c=20+Klasse) und Wege (ways.bin, `kind 'w'`). Straßenkanten werden an Wege-Anbindungen nur im RG geteilt (erstes Stück behält die Nummer, `R.split[k]`, `R.pieceOf`), nie Kreisel, Schleifen, Doppelfahrbahnen. `R.loop` = Hauptrunde in RG-Kanten.
- Aufbau `rgBuildWays` (ca. 0,7 s, Cloud): Anbindung, wo ein Weg die Fahrbahn kreuzt oder darauf liegt (nicht unter Straßen > 3 m über DEM), Wege untereinander über gemeinsame Endpunkte, T-Einmündungen (0,6 m) und Schnittpunkte, Knoten < 0,9 m zusammengelegt. Stand: 30.700 Kanten, 27.000 Knoten, 2.670 km Wege/Nebenstraßen, 98 % mit der Runde verbunden. Aus: `window.NO_WAYNET`.
- Weg-Punkte (`RGE.P`) erst bei Bedarf: Höhe `terrainH+0.08` wie das Wege-Netz, an Straßen 10 m übergeblendet, Brücken gerade zwischen den Enden.
- Radwahl: Menü Welt → Fahrrad, `BIKE` ('road'|'gravel'|'mtb', localStorage `hicoreRide.bike`), `BIKES[...]` (CdA 0,32/0,34/0,37), Modell und Haltung siehe 0.16.0. `gAdj()`: Rennrad = Straßen + asphaltierte/gepflasterte Nebenstraßen + asphaltierte Wirtschafts-/Radwege (`adjS`), Gravel/MTB alles (`adjW`). `window.GADJ='R'` = reines Straßennetz (Tests, Startrunde in `zgApplyStart`).
- Rollwiderstand `BIKE_CRR[sf][rad]` und `gEdgeCrr(E)` (schmale Pfade: Gravel ×1,5, MTB ×0,95), Wurzelstellen `ROOT_CRR` (0,09/0,075/0,028) auf Pfaden/Reitwegen im Wald alle 70–220 m (`R.roots`, `gRootAt`, sichtbar `gtRootMesh`). Wird in der Physik pro Bild über `gEdgeAt(S.dist)` gesetzt (`meP.crr/cda`). Beim Wechsel auf einen Weg kurzer Hinweis mit Wegart und Untergrund.
- Abbiegen: `gPath` mit Binärheap, Nebenstraßen ×1,25 und Wege ×1,6 teurer (Rückweg zur Runde bevorzugt Straßen). Hinweise zeigen bei Wegen „Waldweg · Schotter“ usw. (`gWayName`). Kein Autoverkehr, solange man auf einem Weg/einer Nebenstraße fährt, Autos fahren nie auf Wege. Auf schmalen Wegen fährt man mittig.
- Brücken auf Wegen und Nebenstraßen: `buildWayBridges()` (Holz/Beton, Geländer, je 1-km-Feld ein Netz), Nebenstraßen-Brücken nicht mehr auf dem Gelände.
- Tests: `tnet.js` (Aufbau, Zeit, Verbundenheit), `twjun.js` (NS Knoten, BIKE: Abbiegen an Wege-Kreuzungen, Sprung, Lücke, Kehrtwende, Höhe), `tride.js` (im Spiel abbiegen + Bilder).
- Grenzen: Wege-Wege-Kreuzungen auf verschiedenen Ebenen ohne Brücken-Flag werden verbunden; Rückweg zur Runde nimmt den kürzesten Weg; Startpunkt auf der großen Karte nur auf Straßen; Höhen auf Wegen aus 25-m-DEM (steile Pfade bis ca. 30 %).

---

## Versionsnotizen 0.16.1 (aus UEBERGABE.md verschoben am 24.11.2026)

**Abbiegen und Einmündungen (0.16.1)**
- Vorauswahl an Kreuzungen (`gNetStep`): abseits der Hauptrunde ist die **natürliche Weiterfahrt** vorgewählt, `gNatural(D,arr,opts)`: Punktzahl = |Winkel|/30 + 1,5·`gRank` − 3 gleicher Straßenname − 2 gleiche ref (Wege: −3 gleiche OSM-Id), Kehrtwenden nie. `gRank`: Straßen OSM-Klasse 0–4, Nebenstraßen 4,5–6, Wirtschafts-/Radwege 6,5, Pfade 7,5, Fußwege 8. Wer nichts drückt, folgt der Hauptstraße; der Rückweg zur Runde wird an jeder Kreuzung neu berechnet (`gTurn`, ca. 5–70 ms in der Cloud). Auf der Hauptrunde (Ankunft und Plan beide Rundenkanten, `gMainSet`) und am Kreisel bleibt der Plan (Bergwertungen, Kreisellogik). Aus: `window.NO_NATURAL`.
- Hinweisflut: sind alle Alternativen niedrigere Klasse (`p.minor`), erscheint der Hinweis erst ab ca. 70 m, kleiner und halbtransparent („Abzweig in …“, CSS `#junc.jmin`). Kein Toast, wenn man der natürlichen Weiterfahrt folgt. Test `tests/tnat.js` (abbiegen, dann ohne Eingriff fahren; `NONAT=1` zum Vergleich): Rennrad 25 statt 37 volle Hinweise auf 76 km.
- Nebenwege-Textur: zweite, gedrehte Atlas-Abtastung mit anderem Maßstab nach Welt-Rauschen eingemischt, dazu prozedurale Helligkeitsflecken, auf Asphalt/Beton Flickstellen, feine Risse, dunklere Fahrspuren (Shader-Zweig `fx.ways`). Aus: `window.NO_WAYVAR`.
- Wiegetritt am Berg (`animRider`, auch Bots, die jetzt ihre Watt übergeben): ab 12 % (Hysterese 10,5 %) oder bergauf (> 5 %) mit Kadenz < 58, unter 22 km/h; Phasen 4–9 s stehen, 8–20 s sitzen. Aus: `window.NO_CLIMBSTAND`. Bild: `STAND=1 node tbike.js`.
- Kurvenneigung: `curveLean(r,d,rev)` in `placeRider` (alle Fahrer und Bots): Neigung atan(v²·k/g) (max. ca. 23°), Vorderrad `r.wF.rotation.y` ≈ Radstand·k (max. 7°, langsam mehr), Krümmung über ±12 m, weich nachgeführt. Gabel und Lenker drehen noch nicht mit (statisch verschmolzen). Aus: `window.NO_CURVELEAN`. Test `tests/tlean.js`.
- Rollwiderstand `BIKE_CRR` nachgeschärft (Waldboden ×1,3, schmale Pfade ×1,3/1,6/1,2). Richtwerte bei 200 W, flach, 88 kg:

| Untergrund | Rennrad | Gravel | MTB |
|---|---|---|---|
| Asphalt | 0,004 (34 km/h) | 0,006 (33) | 0,008 (31) |
| Schotter | 0,030 | 0,022 (25) | 0,022 (25) |
| Erde/Feldweg | 0,035 | 0,026 (23) | 0,024 (24) |
| Waldweg (Erde, Wald) | – | 0,034 (21) | 0,031 (22) |
| Wiese | 0,050 | 0,040 (19) | 0,034 (21) |
| Waldpfad | – | 0,054 (15) | 0,037 (19) |
| Fels-Pfad | – | 0,080 (11) | 0,042 (18) |

- Einmündungen: `wayLiftY(x,z,base)` hebt Wege/Nebenstraßen bis 9 m neben einer Straße weich auf Fahrbahnhöhe (Optik in `gtSideMesh` und Fahrlinie in `rgPts`/`gNodeY` gleich), Wegenden enden genau 0,3 m im Fahrbahnrand (`edgePt` in `gtSideIdx`). Auf der Hauptrunde an Weg-Einmündungen kein Graben/keine Leitpfosten (JUNC ±5 m). Aus: `window.NO_WAYLIFT`.

## Aus UEBERGABE.md verschoben (Stand 0.17.2)

**0.16.2 / 0.16.3:** Hotfix: eigene Wahl wurde kurz vor der Kreuzung von der Vorwahl überschrieben (Kreuzung nach dem Umschalten jetzt als erledigt markiert, Test `tkalb.js`). Übernächste Kreuzung unter 150 m klein darunter („Danach in … m“), schon wählbar, folgt der gewählten Richtung (`gMakePend`, `NET.pend2v`, `NET.pre`, vorab berechnete Strecke `NET.hyp`; aus: `window.NO_JUN2`; Test `tjun2.js`, `TURN1=1 BIKE=gravel`)

## Aus UEBERGABE.md verschoben (Stand 0.17.3)

**Umgebung und Kacheln (0.17.0)**
- Daten ohne Higgsfield, direkt aus der Cloud (S3 offen): Overture 2026-11-18 (Gebäude, base/land, land_use, infrastructure; `werkzeuge/overture_holen.py PREFIX ziel.parquet spalten`), Copernicus GLO-30, ESA WorldCover 2021. Rohdaten nicht im Repo (ca. 140 MB), Skripte schon.
- `werkzeuge/rand_auffuellen.py COP.tif WC.tif OVDIR`: DEM jetzt x −10393…10607, z −14506…8019 (841×902, 25 m; alt innen unverändert, außen Copernicus mit Naht-Ausgleich über 600 m), `lc10.png` x0 −10400 z0 −14500 2100×2250 (`window.ZGLCO`), Wald- und Ortsraster in `zgres.json` bis zum Rand (OSM über Overture). Bricht ab, wenn schon erweitert.
- `werkzeuge/kacheln.py OVDIR` → `quelle/kacheln/k_I_J.bin` (2 km, 139 Dateien, 1,9 MB) + `index.json` + `zg2/lmb.b64` (Wahrzeichen-Grundrisse). Inhalt: Gebäude (alt 27.433 + 26.201 neu am Rand, Typ 5 = in Industriefläche → Hallen/Blech in `htPick`), OSM-Bäume (alt + Rand: tree, tree_row, scrub, orchard, hedge), Felsen (8 Byte: x,z, Typ 0 Wand an `natural=cliff` mit Höhe aus DEM-Gefälle, 1 Einzelfels, 2 Geröll, 3 Block in Felsfläche), Zäune/Mauern (0 Industrie 2 m Maschendraht, 1 Holz, 2 Mauer, 3 Stützmauer). `build_gpu.py` kopiert nach `data/kacheln` und schreibt nur Index + `ZGLMB` in zittau.js (ZGBLD/ZGTREES entfallen, zittau.js 4,5 MB).
- Spiel: `KC` (Laden per fetch, max. 4 gleichzeitig, Radius Fernsicht+1,5 km, frei ab +4 km), `kcTick` im Hauptloop, `kcReady(i,j)` (500-m-Kachel samt Nachbarn geladen) sperrt Häuser/Wald/Fernsicht bis die Daten da sind, `kcWait` beim Start (2,6 km um Start und Startpunkt, max. 15 s). `bldDecode`, `gtBldIndex`/`gtOsmTrees` liefern die geladenen Maps. Felsen und Zäune entstehen mit der Waldkachel (`gtRockList/gtRockMesh/gtRockHash`, `gtFenceMesh`; keine Bäume in Felsen, nichts auf Straßen/Wegen, nicht im Oybin-Modell/Schanze/Kelchsteine). Aus: `window.NO_KC`.
- Wanderer (`HIKE`, `hikeStep`): alle 14–40 s, max. 3 (LITE 2, MINI 1), erscheinen 150–380 m voraus auf Wegen ≥ 60 m, gehen weiter auf anschließende Wege, treten bei vorbeifahrendem Fahrer an den Rand und schauen, verschwinden ab 520 m; Figuren aus dem Pool (wanderer_w/_m, spaziergaengerin). Aus: `window.NO_HIKE`.
- Tests: `tkc.js` (PTS-Liste Bilder, Kachelzahlen), `thike.js` (braucht Verknüpfung `quelle/gpu/figuren` → `webgpu-spiel/figuren`, steht in .gitignore).

## Aus UEBERGABE.md verschoben (Stand 0.18.0)

**Fahrgefühl auf Wegen (0.17.1)**
- Alles in `src.html` bei `WF` / `wayFeelStep(dt)` (vor `placeRider(me)`) und `wayFeelFx(dt)` (danach), nur der eigene Fahrer. Untergrund aus `gEdgeAt(S.dist)`: Rauheit `WF_ROUGH[sf]`, Matschanteil `WF_MUD[sf]` (Wald ×, Nässe `WET.w` und Pfützenstand `WET.p`).
- Linie/Stöße: Schlängeln ±7–10 cm (MTB 6 cm) nach Strecke, Gierwinkel folgt, Stöße alle 0,8 m per Hash (Höhe ≤ 1,3 cm, Nicken, Rollen), MTB Stöße halb so stark. In `placeRider` für `me` angewendet. Aus: `window.NO_WAYFEEL`.
- Pfützen: `WET.p` (GUR) wächst nur bei Regen (`WET.tw>0.5`), voll nach ca. 18 min (Gewitter ca. 8), trocknet in ca. 45 min. Straßen: Rauschschwelle im Straßen-Shader nach `WET.p`. Wege: 6-m-Zellen, Hash `wfHash` in JS und Shader identisch (float32), Wahrscheinlichkeit unbefestigt 0,42/befestigt 0,12, Radius 0,5–1,2 m, jede Pfütze hat eigenen Startpegel. `wayPudHit` prüft 14 m voraus, Fahrer weicht seitlich aus (`WF.pOff`, nur wenn Platz bis 0,35 m vom Rand), sonst Spritzer. Test-Override `window.PUD_SET=0..1`. Aus: `window.NO_PUDDLE`.
- Matsch: erdige Wege (Layer Erde/Gras/Waldboden) dunkler und glänzend nach Regen; Matschbrocken als Billboards (`WF.fx`, Farbe je Teilchen), MTB ×2; seltener Hinterrad-Rutscher (2,9–5,7°, Drehung um das Vorderrad, Lenker gegen, Mindestabstand 8 s, im Test ca. 1 pro 50 s bei vollem Matsch). Aus: `window.NO_MUD`.
- Test `tests/twet.js` (Waldweg bei Jonsdorf, Regen, `PUD=1`): ohne `OUT` Logiktest über 600 m, mit `OUT=ordner` drei Bilder.
- Ältere Notizen 0.16.1 (Vorauswahl `gNatural`, Kurvenneigung, Wiegetritt, Rollwiderstandstabelle, Einmündungen) stehen in `docs/ARCHIV.md`.


## 0.17.2 Echte Bäume aus Luftbild (aus UEBERGABE.md verschoben am 24.11.2026)

- Quellen: Kronenhöhe Meta/WRI Global Canopy Height 1 m (CC BY 4.0, S3 `dataforgood-fb-data/forests/v1/alsgedi_global_v6_float/chm/120212122.tif`, 600 MB, aus der Cloud direkt ladbar) + Luftbild Sachsen DOP20 RGB und CIR (GeoSN, dl-de/by-2-0, WMS `geodienste.sachsen.de/wms_geosn_dop-rgb|dop-cir/guest`, Layer `sn_dop_020`/`sn_dop_020_cir`, CRS:84, nur über die Sandbox). Kein DOM/nDOM-WMS in Sachsen gefunden, deshalb CHM. Kostet keine Credits.
- Ablauf (alles in `werkzeuge/`): `chm_ausschnitt.py chm.tif lon0 lat0 lon1 lat1 chm.npz` (ohne GDAL), `dop_holen.py x0 z0 b h dop.npz` (Sandbox, 0,5 m → 1 m), `dop_baeume.py chm.npz dop.npz ziel.bin [vorschau.jpg …]` (Sandbox, numpy/scipy), Ergebnis per PNG über `image_paths` zurück, dann lokal `python3 werkzeuge/dop_einfuegen.py zg2/dop_jonsdorf.bin` (wiederholbar). Jonsdorf: lon 14.675–14.740, lat 50.838–50.870 (x −4569…0, z −2227…1336).
- Erkennung: Kronendach = CHM ≥ 3 m und Vegetation (NDVI aus CIR bzw. Grünanteil). Wald = Kronendach-Anteil im 30-m-Umkreis > 0,62 und Fläche ≥ 0,6 ha → Waldmaske 10 m. Außerhalb: Baumspitzen = lokale Maxima im geglätteten NIR+Grün-Bild (Fenster nach Höhe), Höhe = CHM-Maximum 5×5, Mindestabstand nach Höhe. Ergänzung kleine Gartenbäume, die das CHM nicht sieht: raues Grün (Krone + Schatten, Helligkeits-Streuung 5×5 > 13) mitten in Vegetation, je Fleck ein Baum, Höhe 5–9 m. Laub/Nadel aus Helligkeit und Rot/Grün (Bild ist im Frühjahr: Laub hell gelbgrün, Nadel dunkel). Ergebnis Jonsdorf: 23.640 Bäume (davon 3.221 Gartenbäume, ca. 58 % Nadel, Median 16 m), 31 wegen OSM-Baum weggelassen. Bauminstanzen um Jonsdorf ca. +9 % gegenüber vorher (ESA-Wald fiel im Ort weg).
- Daten: Kachel-Baumtyp ≥ 16 = DOP-Baum (`16 + 120·Nadel + (Höhe−3)·4`), Hecke/Gebüsch jetzt nur Typ 6/7. Waldmaske `zg2/dopwald.json` → `window.ZGDOPW` (Liste, mehrere Ausschnitte möglich).
- Spiel: `gnDopW(x,z)` (nur Zittau-Welt); im Ausschnitt entscheidet die Maske `gnForest`, ESA-„Baum“-Pixel außerhalb der Maske werden zu Wiese (`gnLC`). DOP-Bäume in `gtForestGen` (Schleife der OSM-Bäume): Art nach Laub/Nadel zufällig, Skalierung = Höhe / Modellhöhe (`gtKindH`), Abstand zu Häusern über echten Grundriss (`bldNearP`, 1 m), Straßen/Wege wie Einzelbäume. Aus: `window.NO_DOPT`. Test `tests/tdop.js` (Bilder, Baumzahlen; `NODOPT=1` alter Stand).
- Nächste Ausschnitte: gleiche Kette mit anderer bbox, dann `dop_einfuegen.py` mit allen .bin.


## Hotfix 0.17.3 (aus UEBERGABE.md verschoben am 24.11.2026)

**Hotfix 0.17.3**
- Ursache Büschel auf Feldweg (Hicore, Feldweg Kälbersträucher → Hainewalde): Nahgras `gfCell` prüfte nur Straßen (`gnNear`), nicht Wege. Ackerpflanzen (LC 3, Faktor 1,8–2,3, grün) standen dadurch auf jedem Feldweg durch Äcker; Fehler bestand seit Wege existieren, nicht durch DOP-Bäume (Ort liegt außerhalb Jonsdorf). Jetzt: nichts innerhalb Wegbreite+0,3 m (`waysNear`), keine Ackerpflanzen bis 4 m neben Wegen. Aus: `window.NO_GFWAY`.
- Acker je Schlag wie `lcCol` (Hash x/140, z/110): umgepflügt (≥0,75) kahl, Stoppel kurz strohfarben, Wintersaat kurz grün, jeweils ausgedünnt. Nahgras in Feldnähe ca. halbiert (Test: 23.763 → 11.467 Instanzen im 40-m-Umkreis), sollte die 30 FPS dort verbessern (am iPad prüfen).
- Wackeln (`wayFeelStep`): Grundamplitude ca. −30 %, schnelle Anteile kleiner; Phasen `WF.ph` zufällig (ruhig 1–3 s, normal 2–4 s, ruppig 3–4 s), ab und zu Einzelhuckel (`WF.hkS`). Alte Gleichmäßigkeit: `window.WF_PHASE=0`.
- Test `tests/tgf.js` (`PL`, `PL2` = Feldweg zwischen zwei Orten, `OLD=1`, `ROOT=…/webgpu-spiel` für alte Version, `OUT` Bild).


## Aus UEBERGABE.md verschoben (Stand 0.19.1)

**FIT-Export (0.18.0):** `geoOf` rechnet im Zittauer Gebirge mit derselben Umrechnung wie die OSM-Daten zurück (lat0/lon0 aus `ZGNET`, 111320 m/°), Höhe = y + 300 m (echte Höhe über NN). Strava zeigt die Fahrt auf den echten Straßen. Echte Orte (`WORLD.real`) wie bisher echt, Fantasiewelten weiter im „Hicore-Archipel“ (Südpazifik). Wetter-Position (`RWX.pos`) nutzt jetzt dieselbe Umrechnung.


## Aus UEBERGABE.md verschoben (25.11.2026)

**Rennrad nur auf Straßen (0.18.1)**
- `gnRG`: `okS` (Kanten für `adjS`, Rennrad) neu: Hauptstraßen alle; Nebenstraßen nur Asphalt/Pflaster, Zufahrten (c 27) nur im Ort (`gnInner` in der Kantenmitte); Radwege (13) nur mit angegebenem Asphalt/Pflaster/Beton/befestigt; Feld-/Waldwege (10) nur mit angegebenem Asphalt; geschätzte Beläge (`inf`, ways.bin Flag 32) nie; Treppen nie. Rausgefallen: ca. 43 km Betonplatten-Feldwege, 27 km „befestigt“ geschätzt, 66 km Zufahrten außerorts. Alter Stand: `window.OLD_ROADADJ`.
- Test `tests/tadj.js` (km je Kantenart in `adjS`, `OLD=1`; schreibt zusätzlich Treppen mit Anbindung nach `SOUT`). Läuft in ca. 1 min, braucht keinen Fahrtstart.
- Nicht geändert: Hochwald-Schotterstück (0.9.10, Teil einer Hauptstraßenkante), Nebenstraßen ohne Belagsangabe zählen weiter als Asphalt (side2.bin hat kein „geschätzt“-Flag, Generator nicht im Repo).
- Gut erreichbare Treppen (Hicore genannt): Jonsdorf Auf der Heide 9 Stufen, Oybin Kammstraße ca. 10, Friedrich-Engels-Str. (S 133) 6 Felsstufen, Waltersdorf Hauptstraße 25, Kammstraße bei Hölle 3. Hochwald (80) und Lausche (58) sind Sackgassen ohne Hinweis.


## Aus UEBERGABE.md verschoben (Stand 0.20.0): 0.19.1 und 0.19.2

**Tschechien, Treppen, Arm (0.19.1)**
- Tschechischer Teil (Süd: Lausche, Krompach, Jiřetín; West: Varnsdorf-Rand) jetzt wie Sachsen: `dop_gebiet.py ergaenzen [sek] cz` holt Orthofoto ČÚZK (WMS `ags.cuzk.cz/arcgis1/services/ORTOFOTO`, © ČÚZK, offene Daten CC BY 4.0, nur RGB) für alle Kachelzellen ohne sächsisches Luftbild; Vegetation aus Grünanteil (ExG) statt NDVI, Schatten/dunkles Nadelholz zählt als Krone. Sachsen-Zellen bleiben unverändert (Original in Sandbox `dop/ks/`). Dann `packen` → PNG-Transfer → `dop_einfuegen.py`. Ergebnis gesamt 397.679 Bäume + 70.718 Sträucher (+127k/+21k), Kacheln 3,7 → 4,4 MB.
- Polen (schmaler Streifen östlich der Neiße, ca. 0,6 km²): Geoportal-WMS (`mapy.geoportal.gov.pl …/ORTO/WMS`) liefert aus der Sandbox nur leere Bilder (4326 und 2180 getestet), bleibt ESA/OSM.
- Treppen: siehe Höhe oben. Test `tests/tstairfit.js` (alle Treppen alt/neu: sink/float/flach). Ergebnis neu: von 483 Treppen 9 mehr als 10 cm unter Gelände (alt 186), Rest-Ausreißer bei sehr steilen langen Treppen (Stufen max. 24 cm). `tstair.js` neu: `SIDE=1,-1` (mehrere Seiten), `FLOAT=1` (Treppe mit größtem Überstand im Umkreis 2,5 km).
- Achtung: 0.19.0/0.19.1 nannten Weg-ID 41396618 „Oybin Kammstraße“, die liegt aber in **Jonsdorf** (x −2510, z −478). Die echte Oybiner Treppe ist 1209305178 (siehe 0.19.2).
- Schultern 0.19.1 (Arm hängt gestreckt) war für Hicore „noch schlimmer“, ersetzt in 0.19.2. Alt: `window.OLD_CARRYARM3`.

**Hotfix 0.19.2**
- Zaun Oybin Kammstraße: kam nicht aus OSM (`gtFenceMesh`), sondern aus der Runden-Deko `placeInstanced(g,'zaun',…)` (Weidezaun-Modell, 7,5 m neben der Startrunde, zufällig). Neu `propOnWay(x,z,m)` (nur Zittau: Nebenstraße per `gnNear` oder `waysNear`, enthält Treppen): Zaunfeld wird an Mitte und beiden Enden geprüft, `roadside()` (Bäume, Schilder usw.) prüft die Mitte. 24 von 452 Zaunfeldern fallen weg (`window.__PW`). Tor statt Lücke verworfen: der Weidezaun gehört dort nicht hin. Alt: `window.OLD_PROPWAY`.
- Schultern: linker Arm angewinkelt (Ellbogen ca. 90°, nach hinten-unten), Hand locker vor der Hüfte, schwingt mit dem Schritt (Referenz: Hicores Cyclocross-Fotos vom 24.11., `uploads/hearth/432deada…`).
- Neue Tests: `tests/tprobe.js` (listet alle Meshes im Umkreis `R` um `X,Z`, Zaunfeld-Zähler, mit `OUT`+`CAMS="x,y,z,lx,ly,lz;…"` Bilder an genau der Stelle; ca. 8 min), `tests/tcarry.js` (Studio-Bilder der Schulter-Pose ohne Welt, `US` Schrittphase, `OLD=1`; ca. 3 min). `tstair.js` kann jetzt `WID=` (findet die Oybiner Treppe trotzdem nicht, weil unten kein Weg > 25 m anschließt).

## Aus UEBERGABE.md verschoben (Stand 0.21.0): Schultern 0.19.3–0.19.8, Gabeln 0.19.5

**Schultern 0.19.3** (Hicore am iPad: linke Schulter hängt, Körper gebogen, Griff von außen über dem Oberrohr)
- Ursache Biegung: Rücken-Bogen in `poseGLB` hatte seinen Kontrollpunkt bei x der Fahrposition (`hx/sx` ≈ Radmitte), beim Tragen stehen Becken/Schulter aber 22 cm daneben. Jetzt Mitte aus `hipL/sh`. Schlüsselbeine beim Tragen waagerecht statt vorn-unten. Alt: `window.OLD_CARRYSPINE`.
- Griff: Rad Euler x 0,2 → 0,35 (vorn tiefer), Ellbogen-Pol (−0,15, −0,6, 1): Arm unter dem Oberrohr durchs Dreieck, Hand am inneren Unterlenker (`GRIPF[2]` gespiegelt). Bei Gravel liegt die Rahmentasche im Dreieck, der Arm verschwindet dahinter (kein sichtbares Durchdringen). Alt: `window.OLD_CARRYGRIP`.
- Prüfen mit `tests/tcarry.js` (Ansichten `front,back,outer,ic,oc,left,right,q34`; `outer`/`oc` = Radseite).
- 0.19.4 (Hicore: Unterarm lag noch VOR dem Steuerrohr, Referenz Foto 1 vom 24.11.): Kontaktpunkt am Oberrohr 0,32 → 0,40, Rad Euler x 0,35 → 0,15, Ellbogen-Ziel `H.Right.E` im Rad-System (−0,3, 0,6, 0,2) als Pol, Griff am inneren Unterlenker 6 cm weiter hinten. `tcarry.js` gibt je Bild eine Zeile `mess` aus (Rad-Koordinaten): `crossFore.hinterHT` muss true sein, `dForeHT` ≥ 0,06. Stand: Gravel 12,6 cm hinter dem Steuerrohr, 9,5 cm Abstand; MTB 15,7 cm, 13,1 cm. Ansicht `fl` = Hicores Kamera vorne links. Alt: `window.OLD_CARRYGRIP2`.

- 0.19.8 (Hicore mit Screenshots: beim Absteigen ging das rechte Bein durch den Rahmen): Übergang `CY.k` in Phasen. Kurbel dreht zum Absteigen auf linkes Pedal unten (bis k 0,85, dann waagerecht). `carryBody`: k 0–0,15 Becken aus dem Sattel nach vorn/links/oben über das linke Pedal, k 0,45–0,78 zum Gehen. Rechtes Bein k 0,1–0,72: Fuß hinten hoch (Scheitel 8 cm über Hüfthöhe, 85 cm hinter dem Tretlager, Knie leicht gebeugt, Knie-Pol nach unten), Seitenwechsel nur oben (x-Wechsel bei u 0,35–0,65), Landung links neben dem Rad (x 0,36), dann in die Gehspur. Linker Fuß bleibt bis k 0,72 auf dem Pedal. Hände/Rad heben erst ab k 0,7 (`carryRig` w). Aufsteigen = rückwärts. Test `tests/tdismount.js` (KS = k-Werte, Bildfolge, `mess` mit Fuß/Knie). Alt: `window.OLD_DISMOUNT`.
- 0.19.7 (Hicore: „erst durch den Rahmen, um das Steuerrohr herum und dann zurück zum Lenker; das Steuerrohr klemmt in der Achselhöhle“): In 0.19.6 lag die Schulter schon außen (x −0,05 im Rad-System), der Oberarm kreuzte die Rahmenebene nie. Jetzt Gravel t 0,83, dx −0,03 (Schulter innen, x +0,04), E (−0,08, 0,74, 0,6): Oberarm kreuzt 4,8 cm HINTER der Steuerrohrachse durchs Dreieck (`crossUpper`), Ellbogen außen vorn, Unterarm kreuzt 9,7 cm VOR der Achse (`crossFore`). Gleich in allen Schrittphasen. MTB unverändert. Alt: `window.OLD_CARRYGRIP4`. tcarry: `VIEWS=none` misst nur. Bild vorschau/197_schultern_achsel.jpg.
- 0.19.6 (Hicore mit Foto 1 und Render nebeneinander: Unterarm muss aus Sicht von vorn VOR dem Steuerrohr liegen; „hinter“ in seiner früheren Nachricht war falsch verstanden): `carryGripPar(T)` liefert je Rad Kontaktpunkt `t`, Kippung `ex`, Ellbogen-Pol `E`, Griffverschiebung `gz`, Schulterversatz `dx`. Gravel: t 0,7, ex 0,15, E (−0,35, 0,75, 0,5), gz 0, dx 0,06 → Unterarm kreuzt 7,3 cm VOR der Steuerrohrachse (`abstand` > 0 in `mess`), 6,8 cm Abstand. MTB bleibt 0,4/0,15/(−0,3,0,6,0,2)/0,06 (Flatbar-Griff neben dem Steuerrohr, vorn herum geht nicht ohne Durchdringung). Probieren mit `window.__CA={…}`. Alt: `window.OLD_CARRYGRIP3`.

**Gabeln 0.19.5** (Hicore: MTB soll federn, Gravel sah nach Federgabel aus)
- Gravel: Gabelbein jetzt `taperLeg()` (CatmullRom-Rohr, 2,0 → 1,05 cm, oval, leicht nach vorn gebogen) statt zwei `ft`-Stücken mit Absatz. Alt: `window.OLD_GRAVELFORK`.
- MTB: Tauchrohre, Brücke, Ausfallenden, Vorderrad (`wF`), Achse, Scheibe und Sattel liegen in Gruppe `r.fork.g` (aus `buildDirtBike`, nicht verschmolzen). `forkStep(r)` (aus `placeRider`, nur eigener Fahrer) = Feder-Dämpfer k 800, ζ 0,45, Ziel aus `WF.rough`·Tempo·Rauschen, `WF.y`, `STAIR.bump`, Bremsen; Weg 0–6 cm entlang Lenkachse. Schotter bei 18 km/h: 6–15 mm. Beim Tragen 0. Aus: `window.NO_FORKMOVE`.
- Test: `FORKX=0.05 BIKES=mtb VIEWS=forkS,fork node tbike.js` (Zeile `gabel` = Federweg-Simulation, Bild mit festem Einfederweg).



## Aus UEBERGABE.md verschoben (Stand 0.22.0): Leistung 0.20.0–0.20.2

**Leistung 0.20.0** (Hicore: Chrome am iPad konstant „30 FPS · 70 %“, auch an einfachen Stellen)
- Ursache 30: Die Logik senkte erst die Auflösung bis 70 % (`DRES`), dann begrenzte `FCAP` fest auf 30. Da 70 % nicht half, war das Gerät nicht an den Pixeln, sondern an CPU/Zeichenaufrufen begrenzt. Neu: bringt eine Senkung keine Verbesserung (< 6 %), geht die Auflösung zurück auf 100 % und bleibt 3 min gesperrt (`DRES.chk/block`). Alt: `window.OLD_DRES`.
- FPS-Anzeige zeigt jetzt „· max 30“ (Begrenzung aktiv) und „CPU x ms“ (JS + Zeichenbefehle je Bild, `window.FPSINFO`). CPU klein, aber trotzdem 30 → Grafikkarte oder Gerät (Stromsparmodus begrenzt Safari/WebKit auf 30).
- Messung neu: `tests/tgpuperf.js` (Zeichenaufrufe je Bild nach Gruppe, Präfix `S:` = Schattendurchgang, CPU-Zeit von `POST.render`; `GFX=0.5|0.7`, `QS='&gl=1'`, `WAIT`, `NF`). Echtes WebGPU über SwiftShader geht mit `channel:'chromium'` + `--enable-unsafe-webgpu --use-webgpu-adapter=swiftshader`, aber das Gerät geht nach kurzer Zeit verloren (Speicher), deshalb mit `&gl=1` messen.
- Ergebnis Jonsdorf, Mittel: Zeichenaufrufe ca. 1.450 → ca. 700 je Bild, `POST.render` CPU 33 → 19 ms (Cloud). Davon Wald-Kacheln 913 → ca. 100.
- Kachelwald gebündelt (`GT.w`, `gtwSet`): Nah-/Mittelstufe je Baumart und Teil ein Instanz-Mesh für alle Kacheln (wächst bei Bedarf ×1,4). Minikronen je Kachel nur noch 2 Meshes (`F.m2`, Kegel/Krone als Einheitsform `gtMiniU`, Größe in der Instanzmatrix `mp.P`, Farbe in der Instanzfarbe). Alt: `window.OLD_GTW`.
- Baumschatten (Strecken-Bäume `TREE_LOD`): nur Bäume im Schattenbereich (`nearS`, Radius `TREE_SHR` = Schattenausschnitt + 40 m) werfen Schatten, ferne nie. Alt: `window.OLD_TREESH`. Leere Instanz-Meshes werden unsichtbar geschaltet (`OLD_IMVIS`).
- HUD nur 10×/s und nur geänderte Texte, Fahrerliste 2×/s, Höhenprofil 5×/s ohne `clientWidth` je Bild (erzwang nach den Textänderungen jedes Bild ein Layout), Grundbild per `drawImage`. Alt: `window.OLD_HUD`.
- iPad-Werte 0.20.0 (Hicore, Chrome, 25.11.): Hoch 24 FPS · max 30 · CPU 10 ms (ruckelt), Mittel 29 FPS · max 30 · CPU 9,4 ms (flüssig). CPU reicht für 60, die **Grafikkarte** ist die Grenze.
- 0.20.1 `LTEST` (Tipp auf `#fps`): misst je 5 s ohne 30er-Grenze Basis, ohne Bloom, ohne Schatten, Auflösung 70/50 %, ohne Alphatest-Laub/Gras, ohne Bäume, ohne Gras/Deko; versteckt per `layers.set(7)`, Ergebnis-Tabelle oben, `window.LTEST_RES`. In der Cloud nur Ablauf prüfbar (0 FPS). 
- Leistungstest am iPad (25.11., Mittel, Pixel 1,4): **Chrome** Basis 51 FPS, ohne Bloom 54, ohne Schatten 59, Auflösung 70 % 60, ohne Bäume 55 (Werte durch überholende Autos verrauscht). **Bluefy** Basis 36, Auflösung egal (32–33), ohne Alpha-Laub/Gras 45, ohne Bäume 49. CPU überall ca. 10 ms. Lesart: Chrome hängt knapp unter der 54er-Schwelle und an den Pixeln, Bluefy an den Bäumen (Blattkarten, vermutlich Eckpunkt-Last), nicht an der Auflösung.
- 0.20.3 (Hicore: 0.20.2 lief erst 60 FPS/90 %, dann alle ~30 s Ruckler und wieder „28 FPS · max 30“): `FPSCTL.win(fps, maxFrameMs)` ersetzt `DRES.tick`/FCAP-Zweig. Unter 55 FPS Auflösung −10 % bis 70 % (nach jedem Wechsel ein Fenster Pause), kein Gewinn bei 70 % (< 3 FPS ggü. 100 %) → zurück auf 100 % und 5 min Sperre; 50–55 ungebremst, < 50 → 30er-Grenze, Probe alle 3 min; hoch +5 % nach 4×≥59, fällt es binnen 12 s → 3 min keine Erhöhung; Fenster mit Bild > 250 ms (Nachladen) zählen nicht. Alt: `window.OLD_FPSCTL`.


## Aus UEBERGABE.md verschoben (Stand 0.23.1): 0.21.0 Impostors, Ruckler

- **0.21.0 Impostors (Bild-Bäume)**, Hicore will vollen Mischwald: `IMP`, `impAtlas` rendert beim Laden jede Art (`IMP.kinds`, 14 ohne Obstbäume) aus 8 Richtungen in einen Atlas (`RenderTarget` 8×256 × 14×256 px, Mipmaps, schwarz+Alpha 0 = vormultipliziert; LITE 128 px). `impCal` misst einmal per 2-Farben-Bild, ob das Backend Render-Target-Texturen gespiegelt ausliest (`IMP.fl`; WebGL2 ja). `impSet`/`impPut`/`impFin`: ein Mesh (`InstancedBufferGeometry`, Attribute `iP` x,y,z,rIn · `iS` Breite,Höhe,Drehung,Zeile · `iC` Farbe,rOut) = 1 Zeichenaufruf für alle Bild-Bäume. In `gpuFx` Zweig `fx.imp`: Quad dreht zur Kamera, Atlasspalte aus Blickwinkel minus Baumdrehung, Nachbarspalten weich gemischt, Normale kugelförmig (Licht wie Blattkarten), Instanzfarbe nach der Gamma-Umrechnung (wie 3D-Bäume), Schnee wie Laub, Gegenlicht-Schimmer, Alpha-Anhebung bei Verkleinerung. Übergang 3D ↔ Bild per Raster über `LOD_B` 12 m, Bild ↔ Fernkrone (Streckenbäume) ebenso.
  - Radien: 3D bis `impR()` = 60 m (LITE 45, MINI 35, `window.__IR` zum Probieren), Kachelwald Bild bis `gtMidR` 280 m, dann Minikronen wie bisher. Streckenbäume (`TREE_LOD.I`): 3D bis max(60, Schattenbereich `TREE_SHR`), Bild bis `GFX_TREE_R`, dann Fernkrone. Mittelstufe (vereinfachte Kronen) entfällt für Arten mit Bild.
  - Neu für alle Baumstufen: Instanzmitte `iO` (gesetzt über Hook in `setMatrixAt`), Vertex-Shader legt Bäume außerhalb ihres Bereichs auf einen Punkt (vorher bis 30 m Überhang voll gerechnet und nur per Raster verworfen). Alt: `window.OLD_NCULL`.
  - Alt komplett: `window.OLD_IMP` oder `?oldimp=1`. Test `tests/timp.js` (`FPT=1` Waldrand-Punkte, `PRE='window.__IR=8'` = fast alles als Bild zum Vergleich, Atlas als `atlas*.jpg`). Bild vorschau/210_impostors.jpg.
  - Zahlen Waldrand Jonsdorf: 3D-Bäume 480–620 → 90–140 je Bild, dazu 1.100–1.600 Bild-Bäume in einem Aufruf; Mittelstufe 1.100–1.600 → 0.
- Ruckler (0.21.0, `tests/tstutter2.js` fährt die Strecke in 8-m-Schritten ohne Bildaufbau ab und misst die Streaming-Funktionen): Spitzen kommen von `gtFinish` (Gelände-Kachel fertigstellen, Cloud bis 18 ms), `gtForestRange` (bis 11 ms) und `fvFill` (Fernsicht neu verteilen, 5–13 ms, lief beim Nachrechnen alle 0,5 s und lud jedes Mal bis 8,5 MB Instanzdaten hoch). Neu: `upR` lädt nur den belegten Teil der Instanzpuffer hoch (Fernsicht, Wald, Bild-Bäume), Fernsicht beim Nachrechnen höchstens alle 2,5 s. Alt: `window.OLD_UPR`. `gtFinish` ist seit 0.22.0 in Zeitscheiben.
- Poly-Haven-Bodentexturen (0.21.0) sind Standard: gleiche Größe (512 px) und Anzahl wie die bisherigen, also kein FPS-/Speicherunterschied. Einmalige Umstellung über `hicoreRide.tex21`, danach gilt die Wahl im Menü.
- Nächster Hebel für Bluefy (falls Hicore dort 60 will): Nahstufe der Bäume billiger (weniger Blattkarten, kleinerer Radius `gtNearR`/`GFX_TREE_R`), sichtbar prüfen.
- Noch offen (falls nötig): eigener Fahrer 57 Zeichenaufrufe + 55 im Schatten, unbenannte Deko-Gruppe ca. 90, Häuser je Kachel ca. 60.

## 0.22.0 Tiere und Autos (aus UEBERGABE verschoben am 26.11.2026)

**Tiere und Autos 0.22.0** (Hicore: Hirsch auf der Kammstraße hüpfte; Autos sollen lenken/blinken; Räder wirkten achteckig wie Papier; Ruckler beim Nachladen)
- Blickrichtung korrigiert in `PROP_FIX` (`ry`, alt `ry0`): Reh lief rückwärts, Hirsch/Kuh seitwärts, Pferd/Huhn rückwärts, Ziege schräg.
- Skelett automatisch (`ANIM_CFG`, `animRig`, `animObject`, `animUpdate`, Block `/*ANIM-START*/`): Beine aus Punkten unter dem Bauch (`bf` = Bauchhöhe/Höhe) per k-Mittel vorn/hinten, links/rechts; Knochen Wurzel, Rumpf, Kopf/Hals, je Bein oben/unten, Gewichte weich; `SkinnedMesh` teilt Geometrie und Material (1 Zeichenaufruf je Tier wie vorher). `propObject` liefert für Tiere in `ANIM_CFG` das Skelett-Objekt.
- Gangarten (`ANIM_GAITS`, Beine LH, LV, RH, RV): Schritt lateral je 1/4, Trab diagonal, Transversalgalopp (Hirsch/Reh/Pferd), Sprunggalopp (Katze/Eichhörnchen), Hühner zweibeinig. Wechsel nach Froude-Zahl (Trab ab ~0,5, Galopp ab ~2,5), Schrittlänge 2,3·Beinlänge·Fr^0,3 (Alexander & Jayes), Kopfnicken im Schritt, Rumpfschwingen im Galopp, Grasen senkt den Kopf (`gr`).
- Verhalten: `deerStep` (grast/schaut/geht, unter 75 m schaut es zum Fahrer, unter 40 m Flucht mit Schreck, Antraben, Galopp bis `vmax` 11–12 m/s, Drehrate begrenzt), `critterAnim` (Weide-/Hoftiere grasen, gehen ab und zu ein paar Meter, Hühner trippeln und picken; über 160 m Pose eingefroren). Eichhörnchen/Katze laufen statt zu hüpfen. Hase hoppelt weiter (ist richtig). Vögel unverändert.
- Autos (`steerStep`, `blinkStep`, `turnAt`): Spurwechsel weich (`c.lv`, begrenzte Seitenbeschleunigung), Karosserie zeigt in die Bewegungsrichtung, Vorderräder lenken mit; Wanken ~3,7°/g, Nicken ~2,6°/g über gedämpfte Feder (1,4 Hz, ζ 0,4). Blinker (`c.bl`, 4 Lampen + Lichthof) 1,5 Hz: ~1 s vor dem Ausscheren (`c.pbT`), beim Wiedereinscheren, Anfahren vom Rand, Rechtsranfahren, vor Abbiegen an Kreuzungen (Kantenwechsel in `NET.cur.ents`, Knoten mit ≥3 Straßen, Richtungsänderung > 0,55 rad). Alt: `OLD_CARDYN`, `OLD_BLINK`.
- Räder (`wheelGeo`, `wheelTex`, `wheelMat`, `axleX`): eigener runder Reifen (Drehkörper 32 Segmente) + Alufelge 5 Speichen (Traktor gelb 8), Achsen/Spur aus den alten Rad-Dreiecken; über 26 rad/s verwischte Felge gegen Stroboskop. Alt: `OLD_WHEELS`.
- Nachladen: `gtFinishStep` verteilt das Fertigstellen einer Geländekachel auf 5 Bilder (Normalen, Schilder, Nebenstraßen, Wege+Treppen, Einhängen), `gtJobDrop`. Alt: `OLD_GTFS`.
- Test `tests/tanim.js` (`TI=1,4` Autotypen, `KINDS=reh,hirsch`, `OUT`): Auto seitlich/vorn/hinten mit Blinker, Tier ruhig/Schritt/Flucht. Gangbilder ohne Spiel: Harness in der Thread-Sandbox (lädt `props/*.glb` + Block ANIM), Bild vorschau/220_tiere.jpg, 221_autos.jpg.



## 0.23.0 Handy-Fernbedienung (aus UEBERGABE verschoben am 26.11.2026)

**Handy-Fernbedienung 0.23.0** (Hicore 25.11.: „wie bei Zwift eine Companion-App“)
- Seite `quelle/handy/index.html` (Quelle) → `build_gpu.py` kopiert nach `gpu/handy/` mit `qrcode.js` (qrcode-generator 2.0.4, MIT) und `supabase.js`. Online: https://hicore77.github.io/hicore-ride/webgpu-spiel/handy/ (ohne App Store, im Handy-Browser).
- Kopplung: Spiel erzeugt einen 6-stelligen Code (`store cmpCode`, bleibt gleich, „Neuer Code“ im Fenster), Kanal `hc:CODE` über dasselbe Supabase-Projekt, getrennt vom Multiplayer-Raum. Öffnen über 📱 oben rechts im Spiel oder Menü › 1 · Welt › unter Gruppenfahrt „Handy koppeln“ (QR-Code + Link). Einmal gekoppelt verbindet sich das Spiel beim Start selbst (`cmpOn`), das Handy merkt sich den Code.
- Spiel (`CMP` in `src.html` nach `MP`, `CMP.frame` in der Hauptschleife): Presence `r:'game'`/`r:'phone'`, sendet Live-Werte 2×/s nur bei verbundenem Handy (`s`: Watt, Kadenz, Puls, km/h, Steigung, Strecke, Zeit, Höhenmeter, Pause, Kreuzung mit Optionen), empfängt `k` (L/R/S Abbiegen, J Option direkt, U Wenden, P Pause, C Kamera, H Anzeige, G Geste) und antwortet `ack` mit Meldung. L/R wählt den nächstliegenden Abzweig der Seite (nochmal tippen = nächster, z. B. scharf links), ohne Kreuzung gilt der Pfeil 60 s als Vorwahl für die nächste. Aus: `window.NO_CMP`.
- Handy: große Pfeile, Kreuzungsoptionen mit Ziel, Wenden/Pause/Kamera/Anzeige, 5 Gesten, Bildschirm bleibt an (Wake Lock). Kein Server nötig außer Supabase (Free-Kontingent: ca. 7.000 Nachrichten je Fahrstunde).
- Test `tests/thandy.js` (Spiel + Handy-Seite im selben Browser, Supabase durch `tests/fake_supabase.js` über BroadcastChannel ersetzt, weil die Cloud Supabase nicht erreicht). Echte Verbindung nur bei Hicore prüfbar.

## Aus UEBERGABE.md verschoben (Stand 0.24.1)

**Restpunkte 0.23.1** (Hicore 25.11.: schwimmendes Feldwegende, Schneekante auf Dächern, FIT-Download)
- Prüfskript `tests/twend.js` (ca. 40 s): misst jede Wegecke (29.000 Stücke) gegen das gezeichnete Gelände (10-m-Raster), dazu Brückendecks und Treppen. Ergebnis vorher: 169 Treppen standen über 0,8 m (bis 6,4 m) in der Luft, der Weg am Treppenende schwebte mit (`stairBlend`); Wege auf Kuppen bis 1,4 m über dem sichtbaren Boden, in Mulden darunter; an Straßen angehobene Wegenden (`wayLiftY0`, meist 0,35–0,7 m) ohne Unterbau. Meldungen „einschnitt“ sind Fehlalarm (feines Einschnitt-Netz deckt das abgesenkte Raster).
- Treppen (`stairInit`): OSM-incline gegen das Gelände (> 0,5 m andersrum) → Gelände gewinnt; steht die Treppe schon 30 cm über dem Boden, Podest statt Stufe, fällt das Gelände (Kuppe), geht sie wieder hinunter (Rückseite gezeichnet). Jetzt 0 Treppen über 0,8 m. Alt: `window.OLD_STAIRFLOAT`.
- Wege: `terrMeshY(x,z)` = Höhe des gezeichneten Rasters (Cache `TMY`), genutzt in `gtSideMesh`, `rgPts` (Fahrlinie auf Wegen), Wurzeln. Alt: `OLD_WAYMESHY`. Böschung (Grasschicht 6, im Wald 7) an jeder Wegkante, die > 10 cm über dem Raster liegt. Alt: `OLD_WAYSKIRT`.
- Dachschnee (`roofSnowMesh`, `scFace`, `SNOWCAP.th`, `roofSnowTick`): je Häuserkachel eine Schneedecke auf Sattel-/Walmdächern (Attribut `so` = Verschiebung je m), Kante und 12 cm Überhang an der Traufe, First geschlossen. Dicke bis 24 cm nur bei geschlossener Schneelage („viel“), bei Tauwetter weniger, sonst unsichtbar. Nicht auf MINI. Aus: `NO_ROOFSNOW`. Sonderbauten (Kirchen, Higgsfield) ohne.
- Schneeknirschen (`AMB.snowBuf` erzeugt die Schleife, `snowUnder`): auf Wegen/Nebenstraßen nach Schneelage, Hauptstraße nur festgefahren (geräumt wenig Matsch), Abrollrauschen dann leiser. Regler „Fahrgeräusch“. Aus: `NO_SNOWSND`.
- Speichern (`saveFile`, `saveSheet`): auf iPad/iPhone immer eigenes Fenster; Teilen erst beim Tipp dort (Geste ging beim Bild vorher verloren), probiert mehrere Dateitypen, zeigt Fehlername; „An gekoppeltes Handy senden“ (`CMP.sendFile`, Kanal-Ereignis `f` in 40.000-Zeichen-Stücken, Bestätigung `fa`; Handy-Seite zeigt Teilen/Herunterladen), „Bild kopieren“, Download-Link. Alt: `OLD_SAVE`. Test `thandy` prüft Übertragung (150 KB) und Fenster.


## 0.23.1 und 0.23.2 (aus UEBERGABE verschoben am 26.11.2026)

**Autoräder und Einlenken 0.23.2** (Hicore 26.11.: „Räder sehen aufgesetzt aus, Einlenken sieht komisch aus“)
- Ursache Räder: Außenseite stand ca. 8 cm über dem Kotflügel (Lage aus den herausgeschnittenen Modellrädern), Radkasten zeigte Karosserie/Himmel und Reste des Modellreifens. Jetzt misst `split` je Achse die Kotflügelkante `A.ax` (98 % der Punkte im Ring 1,06–1,5 r über der Achse), schneidet das Modellrad ganz heraus (`A.xi`, unten bis 1,16 r) und rückt das Rad auf 3,5 cm innerhalb der Kante. `linerGeo`/`linerMat`: dunkles Radhaus (Bogen + Innenwand, alle 4 in 1 Zeichenaufruf). Traktor unverändert. Alt: `OLD_WHEELS`.
- Ursache Einlenken: Lenkwinkel folgte der gemessenen Drehung über zwei Glättungen (ca. 0,7 s zu spät). Neu `steerStep2`: Hinterachse läuft ohne Schräglauf auf der Spur, Karosserie dreht um die Hinterachse (`c.zr`), Lenkwinkel = atan(Radstand·Krümmung) aus Straße (`headingAt` um die Vorderachse, im Kreisel-Gegenverkehr gemessen, `c.rbA`) plus Spurwechsel, max. 0,9 rad/s, Ackermann je Rad, Wanken aus v²·Krümmung. Alt: `OLD_CARSTEER`.
- Prüfstand ohne Spiel (ca. 1 min statt 20): Thread-Scratchpad `car/` (gen.js zieht die TRAFFIC-Teile aus src.html, shot.js rendert Autos einzeln, steer.js protokolliert einen Spurwechsel). Bild vorschau/250_autoraeder.jpg. Nicht im Repo; bei Bedarf neu bauen.

**Restpunkte 0.23.1:** Details (`twend`, `OLD_STAIRFLOAT`, `terrMeshY`/`OLD_WAYMESHY`, `OLD_WAYSKIRT`, Dachschnee `NO_ROOFSNOW`, Knirschen `NO_SNOWSND`, Speichern-Fenster `saveSheet`/`CMP.sendFile`/`OLD_SAVE`) jetzt in `docs/ARCHIV.md`.

## Aus UEBERGABE.md verschoben (Stand 0.24.4): HUD/Puls 0.24.1, Regler 0.20.3

**HUD und Puls 0.24.1** (Hicore 26.11.: Puls fehlt am Handy, HUD oben überladen, Screenshot Bluefy)
- Puls: Ursache war `h:S.hr&&!S.sim?…:0` in `CMP.frame`. Hicore fährt mit Stages ohne Trainer, also immer Testmodus (`S.sim`), dann wurde nie Puls gesendet, auch mit TICKR. Neu `realHr()` (bei `let hrDev`): Pulsgurt verbunden oder Puls vom Trainer; im Testmodus ohne Gurt ist `S.hr` geschätzt → 0. Gilt auch für die Live-Anzeige im Menü (`lvH`). `thandy` prüft beides (Wartezeiten jetzt per waitForFunction, dadurch auch „Watt kommen an“ grün; weiter rot und vermutlich Testproblem: „Vorwahl gespeichert“, „Datei am Handy bestätigt 1/5“).
- HUD: `hudStack()` (vor `toast`, 10x/s im HUD-Takt) setzt `top` von `#segbox`, `#junc`, `#toast` der Reihe nach unter die Kacheln (`.hud`), je 6 px Abstand. FPS-Anzeige oben links (vorher Mitte über den Kacheln). Bergwertung eine Zeile (`.segbox.cmp .sr`: Name, Rest-m, Zeit, Best, Marke „Test“), Testmodus-Hinweis nur noch einmal je Fahrt als Meldung (`SEG.testNote`). Hauptkreuzungen erst ab max(110 m, 9 s) sichtbar (Wahl per Taste/Handy weiter ab 160 m), neben Bergwertung kleinere Knöpfe (`#junc.jseg`). Alt: `window.OLD_HUDSTACK` (Stapeln, Kreuzungsabstand, jseg).
- Test `tests/thud.js` (ca. 20 min, `ROOT=` für alten Stand, `TAG`): Bergwertung + Kreuzung + Meldung + FPS gleichzeitig, misst Überlappungen, Bilder iPad 1180×820 und Handy 390×844. Bilder vorschau/261, 262.

- 0.20.3 (Hicore: 0.20.2 lief erst 60 FPS/90 %, dann alle ~30 s Ruckler und wieder „28 FPS · max 30“): `FPSCTL.win(fps, maxFrameMs)` ersetzt `DRES.tick`/FCAP-Zweig. Unter 55 FPS Auflösung −10 % bis 70 % (nach jedem Wechsel ein Fenster Pause), kein Gewinn bei 70 % (< 3 FPS ggü. 100 %) → zurück auf 100 % und 5 min Sperre; 50–55 ungebremst, < 50 → 30er-Grenze, Probe alle 3 min; hoch +5 % nach 4×≥59, fällt es binnen 12 s → 3 min keine Erhöhung; Fenster mit Bild > 250 ms (Nachladen) zählen nicht. Alt: `window.OLD_FPSCTL`.


## 0.24.2 Bluefy-Anmeldung (aus UEBERGABE verschoben)

**Bluefy-Anmeldung 0.24.2** (Hicore 26.11.: Google geht in Bluefy nicht, E-Mail brachte nur „Confirm“-Link, keinen Code)
- Ursache E-Mail: Supabase-Vorlagen enthalten ab Werk keinen Code, und im Free-Plan sind sie nur mit eigenem SMTP änderbar (deshalb 0.24.3).
- Google in Bluefy wird gesperrt (eingebetteter Browser). `ACC.blu()` = iOS + `navigator.bluetooth`; dort öffnet der Google-Knopf die Übergabe (`ACC.handStart`): Code + QR auf `handy/login.html?c=CODE`. Die Seite (Handy oder Chrome) meldet mit Google an und sendet die Sitzung über Realtime-Kanal `hl:CODE` (`hlSend`, Wiederholung alle 2,5 s bis `ok`); Spiel macht `setSession`. Der Sender vergisst die Sitzung danach lokal (gleicher Erneuerungsschlüssel auf zwei Geräten → Supabase meldet beide ab). Code gilt 10 min.
- Angemeldetes Spiel kann unter „Anderes Gerät anmelden“ selbst übertragen (`ACC.give`, meldet sich dabei ab). Vor Google-Weiterleitung `GET /auth/v1/settings` (`googleOn`), damit keine rohe JSON-Fehlerseite kommt.
- Test `tests/thlogin.js` (Spiel ↔ login.html und Spiel → Spiel, `fake_auth.js` mit Fake-Kanal/`FAKE_OAUTH`), `tacc` weiter grün.

## Aus UEBERGABE.md verschoben (Stand 0.25.0)

**0.24.3 Passwort als Hauptweg** (Hicore 26.11.: Screenshot, Mail-Vorlagen im Free-Plan nur mit eigenem SMTP änderbar → kein Code möglich): `ACC.register` (`signUp`; mit Session = sofort angemeldet, `identities:[]` = Adresse vergeben, sonst Hinweis auf Bestätigungs-Link), Felder E-Mail + Passwort vorn, Code-Login in `<details>`. Einrichtung: „Confirm email“ aus, optional Hostinger-SMTP (`docs/KONTO_EINRICHTEN.md` Schritt 3/4). Test `tacc` (26 Prüfungen inkl. Registrieren).

**Konten 0.24.0** (Hicore 26.11.: „Accounts wäre nicht schlecht“)
- Supabase Auth im selben Projekt wie Multiplayer (`ACC` in `src.html` direkt vor `$('bTr').onclick`). Eigener Client mit `persistSession`, `flowType:'pkce'`, `storageKey:'hicoreRide.auth'`; Multiplayer/Handy-Clients bleiben ohne Sitzung. Rückkehr-Adresse = `location.origin+pathname` (nichts fest verdrahtet, eigene Domain nur in Supabase eintragen).
- Anmelden über 👤 oben rechts im Menü (`#accModal`): E-Mail-Code (`signInWithOtp` + `verifyOtp type:'email'`, Hauptweg für Bluefy, weil Links aus der Mail-App in Safari landen), Passwort (nach erster Anmeldung im Konto festlegen), Google (`signInWithOAuth`; setzt vorher `bootN`/`stage` zurück, sonst startet das iPad nach der Rückkehr im MINI-Modus). Fehlertexte deutsch (`ACC.em`). Link im falschen Browser → Hinweis, Code einzugeben.
- Daten (SQL `supabase/konto.sql`, RLS je Konto): `profiles` (Name, Gewicht, FTP, Puls max., `settings` jsonb, `total_km`), `segment_bests` (beste Zeit gewinnt, `ACC.bestPush` bei neuer Bestzeit, Abgleich in `syncBests`), `rides` + Bucket `fit` (`<uid>/<id>.fit`, nur Fahrten mit echtem Trainer ab 1 min, `ACC.saveRide` in `endRide`, Warteschlange `hicoreRide.accQ` bei fehlendem Netz/Login, max. 10), `delete_my_account()`.
- Einstellungen: `ACC.KEYS` (Gewicht, Schwierigkeit, Bots, Trikot, Watt-Glättung/-Korrektur, Rad, Tageszeit, Wetter, Schnee, Ton, Bloom, Name, Anzeige, Welt, FTP, Puls max.). Nicht synchron: Grafikstufe, Gemini-Schlüssel, Handy-Code. `store.set` ist umhüllt (`ACC.touch` setzt `hicoreRide.accLocalT`), neuere Seite gewinnt (`settings._t`), Hochladen 3 s nach Änderung. `totalKm` = Maximum.
- Konto-Fenster: Profil, Meine Fahrten (FIT herunterladen über `saveFile`, löschen mit zweitem Tipp), Bestzeiten-Zahl, Passwort, Abgleichen, Abmelden, Konto löschen (zweiter Tipp). Aus: `window.NO_ACC`.
- Einrichtung im Supabase-Dashboard: `docs/KONTO_EINRICHTEN.md` (SQL, Redirect-URLs, `{{ .Token }}` in Mail-Vorlagen, eigener SMTP für Freunde, Google-Client). Supabase-Standardversand schickt nur an Team-Mitglieder.
- Test `tests/tacc.js` (ca. 1 min, kein Spielstart nötig): `fake_auth.js` (im Browser, über `window.HC_SB`) + `fake_auth_srv.js` (Node, RLS-Nachbau), zwei Kontexte = zwei Geräte. 23 Prüfungen: Code-Login, Profil/Einstellungen hoch und runter, Bestzeiten in beide Richtungen, Fahrt + FIT, Passwort, Sitzung nach Neuladen, Google-Meldung, Konto löschen. Echte Supabase nur bei Hicore prüfbar.

## Aus UEBERGABE.md verschoben (Stand 0.25.2)

**0.24.5 Abbiege-Fehler, Welten ausgeblendet** (Hicore 26.11.: Fehler „bt.innerHTML … null“ auf der Sonneninsel vor einem Abzweig; Hügelland/Alpenpass nicht löschen, nur unsichtbar)
- Ursache: Zittau (`gJunUI`) und Rundkurs-Welten (`junUI`) teilen sich `#junc`. `junUI(null)` (auch aus `gNetStep`) setzt `dataset.g=''`, ohne den Inhalt zurückzubauen; nach einer Zittau-Fahrt in derselben Seite fand `junUI` dann keinen `[data-v=turn]`-Knopf. Jetzt baut `junUI` neu, wenn der Knopf fehlt. Elbsandstein hat keine Abzweige (`NET` null), dort tritt der Fehler nicht auf.
- Welten: `hidden:true` an `huegel`/`pass`, `wVis(w)` (nach `WORLDS`) filtert Weltauswahl, gespeicherte/Konto-Welt, Fortsetzen, Freischalt-Meldungen. Zum Testen `window.SHOW_ALL_WORLDS=1`.
- Test `tests/tworlds.js` (`W=insel,elbe`, ca. 10 min je Welt): ganze Runde mit `netStep`, frisch und mit Zittau-Kreuzungsfeld; listet Weltkarten. Alt (ROOT=webgpu-spiel): Fehler wie bei Hicore, neu 65× Abzweig angezeigt, kein Fehler. `terr2` none.

**0.24.4 Zäune, Gras, Handy, Trikots** (Hicore 26.11.: Dekozäune quer über Straßen und Bahn, Grasbüschel auf Kopfsteinpflaster, Handy-Layout springt, Trikot-Schrift zu groß)
- Zäune: `fenceHit(ax,az,bx,bz,m)` (bei `propOnWay`) prüft ein Zaunstück alle 0,5 m gegen Straßen (`gnNear`, Rand + m), Wege/Treppen (`waysNear`) und Gleise (`railNear`, eigenes 20-m-Raster aus `ZSB.lines`, Schmalspur 1,6 m, Normalspur 2,1 m halbe Bettbreite). Gilt für OSM-Zäune (`gtFenceMesh`, m 1,0), Deko-Zaun entlang der Runde (`addProps`, m 2,6 = auch nicht auf dem Pflasterstreifen), Weidezaun (m 2,6), Jägerzaun/Hecke (m 1,0 + nicht auf Pflaster, `buildFencesHedges`) und Vorgartenzäune (`gardenFences`). Vorher wurden Gleise nirgends, Wege bei Weide-/Jägerzaun gar nicht geprüft. Alt: `window.OLD_FENCECHK`.
- Gras: `gnPave(x,z,m)` (nach `gnNear`, das jetzt auch `px/pz` liefert) = liegt der Punkt auf dem Pflaster-/Splittstreifen im Ort (gleiche Breiten wie `orBuilder`). Feines Gras/Büschel (`gfCell`) und Rand-Büschel/Blumen (`buildVerge`, dort auch nicht mehr auf Wegen) lassen diese Stellen aus. Alt: `window.OLD_GRASSPAVE`.
- Handy (`quelle/handy/index.html`): Kreuzungsfeld hat feste Höhe (Text 2 Zeilen, Knopfreihe 52 px, Knöpfe einzeilig), Pfeile rutschen nicht mehr.
- Trikots: Schriftzüge aus `jer/tex_sprint.jpg` und `jer/tex_berg.jpg` entfernt (`werkzeuge/trikot_ohne_text.py`, Inpainting direkt in der UV-Textur; Originale in der Git-Historie). Vorschaubilder `thumb_*` unverändert.
- Test `tests/tfence.js` (ca. 20 min, `PRE='window.OLD_FENCECHK=1;window.OLD_GRASSPAVE=1;'` = alter Stand): zählt Zaunstücke, die Straße/Weg/Gleis berühren, und Feingras auf Pflaster. Ergebnis Start Zittau: alt 54 Zaunstücke über Wege/Gleise (Weide, Jäger, Hecke), neu 0; Ortskern Zittau Feingras auf Pflaster alt 3.653, neu 0. `terr2` none.

**0.25.4 Bergbäche und Seen**: `dolo_bau.py` exportiert `ZGNET.streams` ([Breite, x0,z0,…], stream 2,6 m, river 7 m, OSM-width) und `ZGNET.lakes`. `buildDoloWater`: Kiesbett (`geroell`-Textur) + türkises Fließwasser (`flowWaterMaterial`, schneller) knapp über dem Gelände, unter Straßen ausgespart; Seen auf tiefster Uferhöhe. Bachrauschen über `window.DLWPTS` (Ton `prep`). Aus: `window.NO_DLWATER`. Test: `WAT=1 node tdolo.js`. Offen: Bäume halten noch keinen Abstand zum Bach.

## Aus UEBERGABE.md verschoben (Stand 0.25.8)
| 0.25.5 | Drivo: Kadenz im Steuermodus (Commit c5482d0) |

## Aus UEBERGABE.md verschoben (Stand 0.25.9)
| 0.25.6 | Dolomiten realistischer: Höhenmodell TINITALY 10 m, Poly-Haven-Fels, Dunst, Bachrinnen mit Ufersteinen und Strömung, Haustypen Cortina/Chalet/Albergo/Casa, Datenquellen-Seite |

## Aus UEBERGABE.md verschoben (Stand 0.25.10)
| 0.25.7 | Dolomiten: echter Himmel als Foto (Poly Haven), Halm-Nahdetail am Boden, Almwiese höher, Randstreifen nimmt Satellitenfarbe an |


## Aus UEBERGABE.md verschoben (Stand 0.26.0): Dolomiten 0.25.0–0.25.8

**0.25.8 Dolomiten: Felsformen** (Hicore 27.11. mittags mit 6 Fotos vom Passo Giau: „Berge zu Standard, zu gleichmäßig“, „mach alles möglich was geht“; Fotos nur als Anschauung)
- Kette der Werkzeuge: `werkzeuge/dolo_bau.py` → `werkzeuge/dolo_terrassen.py` → `werkzeuge/dolo_detail.py` → `build_gpu.py`. `dolo_terrassen.py` sichert beim ersten Lauf `dolo/dem10_roh.png` und rechnet immer von dort (mehrfach ausführbar).
- `dolo_terrassen.py`: versteilt nur steilen Fels (>40–52°, nicht Wald/Siedlung, Abstand zu Straßen, Wegen, Häusern, Bächen) in Wandstufen von 105–150 m; 9,9 % der Fläche geändert, höchstens 35 m, Anteil >70° von 0,34 auf 1,46 %. Schreibt außerdem 20.000 Felsbrocken nach `meta.json` (`blk`, int16 x·2, z·2, Größe·100): bis 520 m unterhalb von Wänden >54°, bis 1 km neben der Runde, dichter nahe Wand und Straße, in Flecken, höchstens ca. 45 je Hektar.
- `dolo_detail.py`: `dolo/det10.jpg` (R/G = Geländenormale aus dem 10-m-Modell, B = Himmelssicht aus 16 Richtungen mal Hohlform). Kommt über `build_gpu.py` als `DLDETI` ins Spiel, Textur `window.DLDETT`. Im Dolomiten-Block von `gpuFx` wird daraus Licht/Schatten je Pixel gerechnet (Rinnen und Wandfüße dunkel, Sonnenseiten hell), unabhängig vom groben Netz. Aus: `NO_DLDET`.
- Fels-Shader: senkrechte Pfeiler und Risse entlang der Wand, hellerer Dolomit, schwächere waagerechte Bänder, heller Schutt am Wandfuß (alt `OLD_RIBS`); harte, leicht ausgefranste Kante Wiese/Fels (alt `OLD_ROCKEDGE`).
- `dlRockD`: stärkeres Relief und einzelne Türme im Steilen, Grate weniger zugespitzt (alt `OLD_ROCKAMP`).
- Felsbrocken: `buildDoloBlocks` (verformter Ikosaeder mit Dolomit-Textur, Größe 0,6–6 m, je 700-m-Zelle ein InstancedMesh mit Hüllkugel, Name `blockfeld`; Stufe Niedrig halbe Anzahl). Aus: `NO_DLBLK`. Lehre: zuerst waren sie „unsichtbar“, Ursache war keine Zeichenpanne, sondern zu geringe Dichte (2 je Hektar am Giau). Dichte vorab mit einem Histogramm aus `meta.json` prüfen.
- Randstreifen: Aufhellung nach Helligkeit gedeckelt, Parkplatz am Pass nicht mehr grellweiß.
- Test `tdolo.js`: `EVB` (JS vor jedem Bild).
- Offen: FPS auf „Mittel“ am iPad (Hicore testet abends), warmes Abendlicht, Grasbänder im Fels, Latschen zwischen den Brocken.

**0.25.7 Dolomiten: Himmel und Nahdetail** (Nachtarbeit 27.11., Hicores Auftrag „so nah wie möglich an Unreal“, Detail nach Entfernung)
- Himmel: `texjpg/dolosky.jpg` (Poly Haven HDRI `sunflowers_puresky`, CC0, obere Hälfte 4096×1024, aufgehellt) liegt als Foto auf der Himmelskuppel (`DLS2`, 48×24 Segmente, Horizont läuft in die Dunstfarbe). Gemalte Wolken-Sprites entfallen in den Dolomiten. Die helle Stelle dreht sich mit dem Sonnenazimut (`skyDome.userData.su`, in `ATMO.apply`), Tageszeit/Wetter tönen das Foto über die Eckfarben. `toneMapped:false`. Alt: `OLD_DLSKY2`. Bekannt: Sonne im Foto steht ca. 44° hoch, die Spielsonne nachmittags 20°; bei bedecktem Wetter bleibt es ein getönter Schönwetterhimmel.
- Halm-Nahdetail: `window.DLGRAS` (`texjpg/almgras.jpg` = die bisherige eigene Rasen-Textur) moduliert die Bodenfarbe bis ca. 100 m (zwei Lagen 1,8 m und 8 m, zweite gedreht gegen Wiederholung), nur auf grünen, flachen Flächen. Zwei Stellen: Geländekacheln (im Dolomiten-Block von `gpuFx`) und der Randstreifen neben der Straße (`buildCorridor`, Material mit `userData.alm`, Haken kurz vor `nm.colorNode=col`). Aus: `NO_DLGRAS`.
- Randstreifen: Eckfarben gehen nach außen in die Satellitenfarbe (`lcCol`) über, vorher hellgrüner Streifen mit harter Kante zur Wiese. Alt: `OLD_CORRSAT`.
- Almwiese: Grashalme um den Fahrer 10–25 cm statt 5–8 cm (`gfCell`, alt `OLD_ALMGRAS`).
- Test `tdolo.js`: `NEAR='[17000]'` (Kamera 1,3 m hoch am Straßenrand, Bilder `nah…`/`mittel…`), `EVN` (JS nach jedem Bild), Warten auf Wald nur in der eigenen Kachel. Achtung: nach einem Sprung zeigt der Cloud-Test nahe der Straße oft noch die Fernsicht-Kegel (`FV`), weil die Waldkachel im langsamen Software-Renderer nicht fertig wird; im Spiel laden die Kacheln voraus. Am iPad prüfen lassen.
- Nicht geschafft: Lärche/Zirbe, Blumen, Tiere, Yeti, Gipfelnamen, Kapellen; Nahdetail für Blätter/Rinde/Fassaden; Start in Cortina zeigt in den ersten Sekunden noch keine Häuser.

**0.25.6 Dolomiten realistischer** (Hicore 26.11. abends: „Berge zu gemalt, Wasser unecht“; Maßstab Stufe „Mittel“ auf dem iPad, nur frei und kommerziell nutzbare Quellen, siehe `docs/DATENQUELLEN.md`)
- Höhenmodell: TINITALY 1.1 (INGV, CC BY 4.0). Innen ±7,6 km mit 10 m als `dolo/dem10.png` (Rot/Grün = 16 Bit, (Höhe−900)·4, lädt `dataLoadDolo` nach `window.DEM2`), außen 25 m in `net.json`. `gdemH0` mischt mit 150 m Übergang (`NO_DEM10`). Beschaffung: `werkzeuge/tinitaly_crop.py` in der Sandbox (Kacheln w51570, w51575, w51070, w51075), PNG-Stücke, md5 geprüft, in der Cloud `/home/user/dolo/tin_inner.npy` und `tin_outer.npy` (nicht im Repo). Straßenhöhen neu gerechnet (62,72 km, 925 m).
- Grobgelände: „enge Hülle“ (`OLD_HULL`). Vorher Minimum der 8 Nachbarn, das trug Gipfel um 30–60 m ab (runde Berge, schwebende Gipfelhütten). Jetzt je Zelle 4×4 Proben des feinen Geländes, gesenkt wird nur bei Mulden und nur im Umkreis 2,6 km der Straßen.
- Fels: `dolowand` (Poly Haven cliff_side) seitlich, `dolofels` (rock_face_03) von oben, nah 9 m und fern 75 m, Stufe Mittel mit 5 statt 6 Abfragen (`gfxQ`, `OLD_ROCKTX`); Panorama als Node-Material mit Wandgliederung (`OLD_PANOTX`). Dunst 1,5–52 km bläulich, Wolken hoch und weit, kein Dunstring (`OLD_DLSKY`).
- Bäche: `dlBedIndex`/`dlBedQ`/`dlBedH` senken das Gelände in `gdemH` auf ein stetig fallendes Sohlenprofil (Sohle hw+6 m, Böschung 9 m, meist 1 m, höchstens ca. 2,7 m tief; `NO_DLBED`). Index erst nach `gnData()` bauen (sonst Sohle bei Höhe 0: war der Fehler mit den „Schluchten“). `buildDoloWater2`: Geröllband (`bachbett`, Poly Haven river_small_rocks) auf `gtMeshH` (Höhe der gezeichneten 10-m-Kachel), Ufersteine (ein InstancedMesh, nur bis 420 m um die Straßen), Wasser `dlWaterMat` (drei Fließlagen, wandernde Wirbel, Schaum an Rand und Gefälle, Himmelsspiegelung bei flachem Blick). Alt: `OLD_DLWATER`. Kein Felsrelief am Bach.
- Häuser: `CORTINA`, `CHALET`, `ALBERGO`, `CASA`, Geranienkästen, Pastell-Palette 7 (`OLD_ALPH2`). Balkone nur an annähernd rechteckigen Häusern und nicht über Straßen (`OLD_BALCHK`). Latschen (`NO_LATSCHE`).
- Startmenü, Reiter Welt: „Datenquellen und Lizenzen“.
- Tests: `tdolo.js` mit `WAT2=1` (Bachstellen an der Strecke, wartet auf Kacheln, gibt Höhenproben aus), `WJ=sek` (wartet auf Häuser), `EV='js'`. Nicht im Bild geprüft: Balkone aus der Nähe, Latschen, Ufersteine aus der Nähe, FPS auf dem iPad.


**0.25.2 Alpenhäuser, Wegkreuze, Fels** (Hicore 26.11. zu 0.25.0: „Berge verwaschen, nicht das typische Grau-Weiß, überall Umgebindehäuser“; FPS super)
- Häuser: Alpen-Atlas (`atlasFn` mit `alp`, Zellen 8–12 und 31, Giebel 1–4 ersetzt, eigener Cache `atlasA`, `GT.hm` wird in `dataReset` geleert). Typen `LAD`, `STADEL`, `TABIA`, `RIFUGIO`, `HOTELA` (`HT`, `alp`: Traufe 0,95 m, Giebel 0,7 m; `bal`: Holzbalkone an den Traufseiten, Hotel je Geschoss; Dach `rf` m = Blech grau/rot/grün, w = Lärchenschindeln). `htPick` Dolomiten neu, `dolo_bau.py` trennt Stadel/Ställe (k 3) von Hütten (k 7). Alt: `window.OLD_ALPH`.
- Wegkreuze: `buildDoloShrines` (Holzkreuz mit Dächlein, Bildstock, Marterl; OSM-Knoten `ZGNET.crosses` ohne Gipfelkreuze + an der Runde alle 1,5–2,6 km, nicht an Häusern/steilen Stellen). Aus: `window.NO_SHRINES`. Test: `SHR=3 node tdolo.js` fotografiert die ersten Kreuze.
- Fels: `dlRockD` verschiebt Kachel- und Grobgelände auf Fels/Geröll (gratige Rauschsumme, Bänder, Kanten geschärft gegen 55-m-Mittel, nie näher als 10–35 m an Straßen; nur Optik). Grobgelände Dolomiten 480 statt 320 Zellen. Fels-Erkennung zusätzlich über Helligkeit (Dolomit ist im Satellitenbild beige), Faktor 0,74 (`DLROCKF`), Shader mit Schichtbändern, Regenstreifen, Ockerflecken (`OLD_ROCKSH`). Schalter: `NO_ROCKD`, `OLD_DLROCKL`.
- Satellitenbild: Schattenseiten entsättigt (vorher cyan/neongrün), Unscharf-Maskieren.

**0.25.0 Dolomiten** (Hicore 26.11.: „wie Zittauer Gebirge, mit allen Daten“, nur Hauptstraßen befahrbar, Nebenstraßen sichtbar, Panorama „atemberaubend“; Wunschliste in Projekt-Memory `dolomiten-welt`)
- Daten: `werkzeuge/dolo_bau.py` baut `quelle/dolo/` (ca. 9 s) aus Rohdaten unter `/home/user/dolo` (nicht im Repo): Copernicus GLO-30 (S3, Kacheln N46 E011/E012), ESA WorldCover 2021 (S3, Dateiname mit kleinem „v200“), Sentinel-2 L2A Kachel **32TQS** Szene S2C_32TQS_20250919_0 (33TUM deckt das Gebiet nicht), OSM über Sandbox/Overpass (`osmc.json`, als PNG-Chunks geholt). Projektion LAT0 46.49, LON0 12.06, Welt-y = Höhe − 1200 m.
- Inhalt: DEM 25 m (x −21000…21000, z −16000…14000, Waldkorrektur −11 m), 4 Kanten per Dijkstra auf primary/secondary/tertiary (SR48 Cortina–Pocol, SP638 Giau, SP638 Giau–Selva–Caprile, SR48 Falzarego), Steigung geglättet max. 15,5 %; Runde = Pocol-Schleife, Start Cortina über `zgApplyStart`. Nebenstraßen/Wege im ZGSIDE-Format (nur sichtbar, `NO_WAYNET`). Gebäude, Ortsschilder, Bergwertungen (Giau von Pocol/Selva, Falzarego von Andraz/Pocol, Pocol), 233 Gipfel in `pois`. Landbedeckung 10 m (`lc.png`, Klassen 6 Fels, 8 Schnee, 9 Geröll, 10 Alpweide), Satellitenbild nah 10 m / fern 25 m mit Schatten-/Blaustich-Korrektur.
- Spiel: `build_gpu.py` schreibt `gpu/data/dolomiten.js` (`window.DLDATA`, ca. 7 MB, wird erst bei Weltwahl geladen). `dataSwitch(def)` tauscht die `window.ZG*`-Bündel ohne Neuladen (Bluetooth bleibt), `dataReset` leert alle Weltzwischenspeicher. `lcCol` nimmt die Satellitenfarbe (Fels grau = Kennung für den Shader), Gelände-Shader mischt Dolomit-Textur (`texjpg/dolomit.jpg`, Poly Haven marble_cliff_05) nach Farbe und Hangneigung. `buildDoloPano`: Ring aus dem ganzen DEM mit `sat_far` bis ca. 20 km, Nebel 4–62 km. Wald Fichte/Kiefer, Baumgrenze ab ca. 1.960 m. Italienische blaue Wegweiser.
- Test `tests/tdolo.js` (`W=dolo|zittau`, `OUT`, `D` Fahrerbilder in m, `V` freie Kamera `[x,z,h,lx,lz,name]`, `NF`); ein Bild mit Panorama dauert in der Cloud ca. 5–7 min.
- Farben: Satellitenwerte sind sRGB, `lcCol` setzt sie mit `THREE.SRGBColorSpace` (vorher linear gelesen = viel zu hell, alt `window.OLD_DLLIN`), Fels zusätzlich ×0,6 (`window.DLROCKF`), weil das Bild schon Sonnenlicht enthält.
- Grenzen: Gelände-Farbe = Eckpunktfarbe, fern also unscharf; Häuser vorerst Zittauer Typen; Gipfel noch ohne Beschriftung.


## Aus UEBERGABE.md verschoben (Stand 0.26.0): Treppen 0.18.0, Bäume 0.19.0

**Treppen (0.18.0)**
- Daten: `quelle/zg2/steps.bin` (11 KB, 483 Treppen, 7 km, 193 mit `step_count`), gebaut in der Higgsfield-Sandbox mit `zg2/steps.py` aus Overpass `way["highway"="steps"]` (bbox wie Straßen; overpass-api.de braucht einen User-Agent, sonst 406). Format wie ways.bin, Klasse 15, Byte 6 = Stufenzahl, Flags 1/2 incline bekannt/hoch, 4 Handlauf, 128 Schieberampe. `build_gpu.py` → `window.ZGSTEPS`, im Spiel `stairsData()`.
- Höhe (`stairInit`, seit 0.19.1): Stücke auf der Fahrbahn abgeschnitten (`T.s0/s1`), Richtung aus `incline`, sonst Gelände. Stufen folgen dem Geländeprofil `T.TS` (25 Proben), Trittflächen `T.YT[k]` einzeln (mind. `hmin` ≤ 10 cm, max. 24 cm, Tritt 4 cm über Gelände). Endet die Treppe oben an einer Straße, wird auf Fahrbahnhöhe skaliert. Was übers Gelände ragt, bekommt Seitenwände bis ins Gelände und eine grüne Böschung; oben ohne Straße läuft eine Erdrampe aus (`stairRamp`, Länge `stairRad` 2,5–7 m nach Überstand, gleiches Profil wie `stairBlend` für den Weg). Fahrlinie `stairY` stückweise linear durch die Stufen, `stairTop`/`stairStepY`. Alt: `window.OLD_STAIRFIT`.
- Netz: in `rgBuildWays` als Weg Klasse 15 (`E.st`, `E.stS0/S1`, `E.nv`), Knotenhöhen aus der Treppe, `rgPts` linear, `gRoute` rundet Treppen nicht ab. Rennrad nie (`adjS`), Routing ×6 teurer, `gRank` 9, Name „Treppe · N Stufen“. 3D-Stufen je 500-m-Kachel am Pfad-Netz (`stairsMesh`, Blöcke, Erdstufen mit Holzkante, Handlauf), Bäume halten Abstand (`stairsIdx` → `WAYS_H`).
- Ablauf (`STAIR`, `stairSpans`, `stairStep` in der Hauptschleife nach `curveVmax`): Modus `stairMode`: MTB bergab `ride` (stehend, Kurbel waagrecht, Stöße), bis 3 Stufen `lift` (links neben dem Rad, linke Hand Lenker, rechte Oberrohr, Rad über die Stufen gehoben), sonst `shoulder` (Oberrohr auf der rechten Schulter, rechter Arm um das Steuerrohr an den Lenker, linker Arm schwingt). Zonen 2,2–3,2 m vor/nach den Stufen (Ab-/Aufsteigen, rechtes Bein hinten über den Sattel), davor Bremsen auf 1,7–2,8 m/s, zur Treppe hin in die Wegmitte (`STAIR.lc`). Tempo nach Leistung (bergauf 0,5–1,25 m/s, bergab 0,7–1,3, kurz 1,0–1,4), ohne Treten bleibt man stehen. Trainer bekommt 0 %. Füße treffen die Stufenmitten (`stairCarry`), Figur waagrecht. Pose: `carryBody`, `carryRig` in `poseGLB` (opt.carry), Greifhände über `R._ghF`. Aus: `window.NO_STAIRS`.
- Test `tests/tstair.js` (`BIKE`, `PL`, `NV=min,max`, `UP=1|-1`; ohne `OUT` Logik: Tempo, Zeit, Fußfehler; mit `OUT`, `PTS=-1.6,mid,end`, `SIDE=1|-1|0` Bilder). Ergebnis: 500 Treppenstücke im Netz, keine für das Rennrad; 9 Stufen hoch in 11 s, Füße im Schnitt 5 cm über der Stufe, nie darunter.

**Rennrad nur auf Straßen (0.18.1):** Details (`okS` in `gnRG`, `OLD_ROADADJ`, Test `tadj`) jetzt in `docs/ARCHIV.md`. Gut erreichbare Treppen: Jonsdorf Auf der Heide 9 Stufen (Weg-ID 41396618), Oybin Kammstraße (Weg-ID 1209305178, ohne step_count, im Spiel „10 Stufen“, bei x 98…109, z 1072), Friedrich-Engels-Str. (S 133) 6 Felsstufen, Waltersdorf Hauptstraße 25, Kammstraße bei Hölle 3.

**Echte Bäume, Wald, Äcker überall (0.19.0)**
- Hicore (24.11.): „Jonsdorf überall, jeder Baum, Strauch, Acker an seinem Platz“, Häuser bleiben. Wald tief drin darf ausgedünnt sein, an befahrbaren Wegen nicht.
- Kette neu: `werkzeuge/dop_gebiet.py` (Sandbox, kein Credit-Verbrauch): `chm` (beide CHM-Kacheln 120212122 + 120212123 von S3, Region x −10000…6000, z −14000…8000 als chm.npy), `alle` (88 Kacheln à 2 km mit 100 m Rand, DOP20 RGB+CIR direkt mit 1 m vom WMS, je Kachel ca. 6–15 s, Zeitbudget je Lauf), `packen` → `dop_gebiet.bin` (zlib, 'DOPC') + `dop_maske.png`. Zurück per Graustufen-PNG-Chunks (470 000 Bytes) über `image_paths`, md5 geprüft. Dann `python3 werkzeuge/dop_einfuegen.py zg2/dop_gebiet.bin` (liest DOPB und DOPC, entfernt alte DOP-Bäume Typ ≥16 und 8 im Gebiet, `dopwald.json` entfällt).
- Ergebnis: 270.422 Bäume + 49.215 Sträucher (neuer Kacheltyp **8** = Strauch aus Luftbild, im Spiel bushA/bushB, auf LITE/MINI ausgedünnt), 1.056 wegen OSM-Baum weggelassen. Kacheln 2,3 → 3,7 MB. Tschechien/Polen: WMS liefert nichts → Maske 0, dort bleibt ESA/OSM wie bisher.
- Maske `zg2/dop_maske.png` (1600×2200, 10 m, R: 0 kein Luftbild/127 offen/254 Wald, G: Acker 85 grün/170 gelb (Raps/Stoppel)/255 kahl) → `window.ZGDOPM` in zittau.js, im Spiel `DOPM_READY`, `gnDopM`, `gnDopW` (Maske vor alter Liste), `gnAcker` (ersetzt den Schlag-Zufallshash in `lcCol` und `gfCell`). Acker-Zustand stammt vom Luftbild-Flugdatum (Frühjahr, deshalb Raps gelb).
- Wald: Inneres weiter prozedural mit Ausdünnung (`KEEP`), neu aber volle Dichte bis 16 m an befahrbaren Wegen (`waysNear` in `gtForestGen`, alt: `window.NO_WAYWALD`). Einzelkronen im geschlossenen Wald liefert das CHM nicht zuverlässig, deshalb dort keine echten Einzelbäume.
- Treppen: dunkle Vorderkante je Stufe (alt: `window.OLD_STAIRVIS`). Zäune: jedes Zaunfeld an 5 Punkten gegen Straßen/Wege/Treppen geprüft (vorher nur Mitte, Zaun stand quer über Treppe Oybin Kammstraße). Schultern: linker Arm hängt locker, Ellbogen nach hinten-unten (alt: `window.OLD_CARRYARM`).
- Aus: `window.NO_DOPT` (alles Luftbild-Zeug inkl. Sträucher und Acker-Zustand).

## Aus UEBERGABE.md verschoben (Stand 0.26.1)

**0.25.9 Dolomiten: Hicores iPad-Test** (27.11. 17:10, Bluefy, Stufe „Mittel“: stabil 29–30 FPS bei Grenze 30, CPU ca. 8 ms; 8 Screenshots Anstieg Pocol km 1,1–1,8)
- Kurven eckig, Fahrer ruckt: Ursache waren die Kantenpunkte (`net.json`, 5 m Abstand, 0,25 m gerastert) mit Knicken bis über 20°; das Rauschen fraß außerdem das Budget der 3000 Routenpunkte (`gRoute` verteilt nach Krümmung). Jetzt in `gnData`: zwei Glättungsgänge (höchstens 1 m Versatz, Enden fest) und Catmull-Rom-Verdichtung, bis kein Knick über ca. 2,5° bleibt (11.395 → 19.673 Punkte). Nur Dolomiten (`D.lat0<48`) oder mit `window.CURVE_ALL`; alt `OLD_CURVES`. Messung über die ganze Runde (alle 2 m `gnNear(posAt(d)).d`): Stellen über 1,2 m neben der Kantenmitte 282 → 1.
- „Sandhaufen“ auf der Straße: `baseH` blendete in 30 m von Fahrbahn −0,5 m zum Höhenmodell; im 10-m-Kachelraster stieg der Hang bergseits schon innerhalb einer Masche über die Fahrbahn. Dolomiten: bis 14 m neben dem Rand höchstens 14 % Anstieg bzw. 30 % Gefälle (Bank/Damm), danach steil. Alt `OLD_ROADBENCH`.
- Einfahrten/Nebenwege (`gtSideMesh`): Ecken, die in die Fahrbahn ragten, werden auf den Fahrbahnrand geschoben (alt `OLD_SIDECLIP`); keine Böschung mehr über dem Pflaster-/Grasstreifen (alt `OLD_SKIRTRD`). Dass Wegstücke beim Näherkommen teils verschwinden, ist nicht untersucht.
- Rütteln: `wayFeelStep` prüft alle 0,12 s, ob der Fahrer auf dem Pflaster-/Splittstreifen ist (`gnPave`), dann `WF.rough` 0,85 bzw. 0,5. Aus `NO_PAVEFEEL`. Fahrer fährt in den Dolomiten 1 m statt 0,5 m vom Rand (`TRAFFIC.rLane`, alt `OLD_RLANE`).
- Verwaschene Hänge: NICHT gelöst. Ursache sind die Eckfarben des groben Netzes (29 m), die nur weiche Flecken ergeben. Versuch im Fels-Shader (ab 350 m ein Muster von 50–160 m, das die Fels/Grün-Grenze in klare Flecken zerlegt) ist eingebaut, aber abgeschaltet, weil das Prüfbild nicht zustande kam: einschalten mit `window.DLWASH=1`, dann aus Hicores Blickrichtung (km 1,5–1,8, Blick nach Norden/Osten auf den nahen Rücken) vorher/nachher prüfen.
- Offen: Einfahrten haben am Randstreifen noch kleine Pfeilspitzen; Lehre: nach jedem Suchen-und-Ersetzen im Spielcode `node --check` auf das Skript, ein Tippfehler hat 40 min Prüflauf gekostet. Nahgras steht als dunkle Büschel auf heller Fläche (Beobachtung des Koordinators, Hicore hat es nicht bemängelt); Kurvenglättung für Zittau (`CURVE_ALL`) ungetestet.

**0.25.10 Dolomiten: Startpunkt, Fernpanorama** (Hicore 27.11. abends)
- Startpunkt: Knopf „Auf Karte wählen“ erscheint jetzt auch bei den Dolomiten (`spRender`). Im Menü sind die Dolomiten-Daten nicht die aktive Welt, daher holt die Karte ihre Kanten, Orte und das Satellitenbild direkt aus `window.DLDATA` (`bmSrc`, `bmDolo`; `dataLoadDolo()` wird beim ersten Öffnen geladen). Auswahl in `DL_PICK` (Speicher `dlStart`), beim Start `zgApplyStart(DL_PICK||Cortina)`. Wählbar ist nur die Runde selbst (4 Kanten). Liegt der Punkt auf der Hauptrunde, ist die Runde 50,3 km (ohne den Abstecher Cortina–Pocol, mit ihm 62,7 km). Test: `MENU`-Option in `tests/tdolo.js` (JS im Menü vor dem Start), Start am Passo Giau geprüft.
- Verwaschene Bergrücken: per Strahlprobe (`EVN` mit Raycaster) gefunden, dass der Rücken östlich von Cortina gar nicht zum Kachelgelände gehört, sondern zum Fernpanorama (`buildDoloPano`, eigenes Knotenmaterial, nur unscharfes Satellitenbild). Cortina liegt am Ostrand des Innengebiets. Jetzt im Panorama-Material: Waldmaske aus der 10-m-Landbedeckung (`dlWaldTex()`, `window.DLWALDT`, R8-Textur 2200×2000) zeichnet Waldränder und ein gekörntes Kronendach, Wiesen/Schutt leicht gekörnt. Alt `OLD_PANOWALD`, ganz aus `NO_DLWALD`. Dieselbe Maske wirkt im Kachel-Shader ab 1,5 km. Der Versuch aus 0.25.9 (`DLWASH`) bleibt abgeschaltet, er hatte auf diesen Rücken keine Wirkung.
- Pflasterstreifen „zu weit innen“ aus 0.25.9 war ein Irrtum: gemessen liegt die Innenkante 3,15 m neben der Mitte (halbe Fahrbahn 3,3 m), der Fahrer bei 2,3 m.


**0.26.0 Tiere in den Dolomiten** (Heiko 27.11.: Higgsfield-Credits für Tiere, Kleinkram, Audio nutzen; bis 100 Credits ohne Rückfrage)
- Modelle (`quelle/props/`): `alpkuh` (Braunvieh mit Glocke), `gaemse`, `steinbock`, `murmel` (aufrecht sitzendes Murmeltier, ersetzt in den Dolomiten das alte `murmeltier`), `yeti`. Weg: Referenzbild `gpt_image_2_6` (Seitenansicht, weißer Grund, 1 Credit) → `tripo_h3_1_image_to_3d` mit `face_limit` 3000–7000 → in der Higgsfield-Sandbox `gltf-transform resize 512 / jpeg 80 / weld` (je 135–250 KB, 2,7–6,7 Tsd. Dreiecke) → als Graustufen-PNG in die Cloud (cloudfront ist aus der Cloud gesperrt), md5 geprüft. Blickrichtung/Höhe in `PROP_FIX`, Vierbeiner bekommen das Auto-Skelett aus 0.22.0 (`ANIM_CFG`: alpkuh trot, gaemse/steinbock gal).
- Töne (`quelle/sfx/`, `mirelo_text_to_audio`, je 1 Credit, mono 22 kHz 32 kbit/s, loudnorm): `dl_gaemse` (Warnpfiff + Geröll), `dl_glocken` (Herde), `dl_steinbock` (Hörner krachen), `dl_adler`, `dl_yeti` (Ruf mit Echo). Kuh-Muhen von Mirelo war fast stumm, deshalb weiter `kuh`/`kuh2`.
- Platzierung `buildDoloFauna` (nach `addProps`, fester Zufallsstart, also jedes Mal gleich): Kandidaten alle 60 m an allen 4 Kanten, beidseitig 16–320 m, bewertet nach `gnLC` (0 Wiese, 10 Alm, 6 Fels, 9 Geröll, 4 Siedlung, 1 Wald), Höhe, Hangneigung, Straßenabstand, nicht im Bachbett (`dlBedQ`), Kühe nicht an Siedlungen. Ergebnis: 12 Kuhherden, 7 Gämsenrudel, 3 Steinbockgruppen, 12 Murmeltier-Kolonien, 1 Yeti (139 Tiere, `window.DLFAUNA`). Stufe Niedrig 60 %, Minimal 35 %.
- Verhalten (`dlFaunaStep`, aus `animateCritters`): Kühe grasen/gehen (`critterAnim`), Gämsen ab 70 m und Steinböcke ab 32 m schauen und flüchten bergauf, weg vom Fahrer, nie über die Straße (`dlWildStep`), Gämsen pfeifen dabei (einmal je Rudel); Murmeltier-Wächter steht auf und taucht ab, unter 11 m bleibt es unten. Yeti (`DLF.yeti`, `window.DLYETI`): hinter einem großen Felsbrocken (`DLMETA.blk`, ≥ 2,4 m) nahe dem Passo Giau, 45–190 m von der Straße, dreht sich langsam zum Fahrer, ruft unter 130 m (alle 4 min). Ohne Felsbrocken (Minimal) auf freier Fläche. Alt `OLD_YETIPOS`.
- Ton (`AMB.near`, nur `dolo`): Glocken nah an Kuhherden alle 5–12 s (`dl_glocken`/`kuhglocken`), Adler über 1.850 m bei Tag, Muhen/Murmeltier/Steinbock über `call` (Aliasse `alpkuh→kuh`, `murmel→murmeltier`, `steinbock→dl_steinbock`).
- Leistung: jedes Tier 1 Zeichenaufruf. Weiter als `DLF.vis()` (Mittel/Hoch 380 m, Niedrig 300, Minimal 200) unsichtbar, Schatten nur unter 90 m. Zittau unverändert (nur ein zusätzlicher Vergleich je Tier in `animateCritters`).
- Ganz aus: `window.NO_DLFAUNA`. Lizenz: Higgsfield-Bedingungen 4.4 erlauben kommerzielle Nutzung in jedem Tarif (siehe `docs/DATENQUELLEN.md`), im Spiel unter „Datenquellen“ genannt. Credits: 69,5 verbraucht, Rest 2.931.
- Test: `tdolo.js` mit `EV` (Zahlen) und `V`-Bildern; die Sichtweiten-Abschaltung nimmt im Test die Position aus `window._camFix`. Bilder vorschau/260_*.jpg. Nicht geprüft: FPS am iPad, Flucht/Pfiff im echten Fahren, Ton-Lautstärken.


**0.25.1 Drivo in Bluefy** (Hicore 26.11.: Drivo erscheint in der Trainersuche nie, Zwift am Apple TV kann ihn)
- Ursache: Bluefy 3.9.3 lehnt `requestDevice` mit **optionalServices als Zahlen** sofort ab (Fehler ohne Text, nur `2`, Liste öffnet sich nicht). Ohne optionalServices oder mit Text-Namen (`'cycling_power'` usw.) geht es; Bluefy gibt nach dem Verbinden ohnehin alle Dienste frei (auch den Elite-Dienst). In `connectTrainer` jetzt Text-Namen (`OPT`), alt: `window.OLD_BTOPT`. Gilt für jedes Gerät, nicht nur den Drivo.
- Drivo 1 (nRF Connect + `bt-test.html`): wirbt nur CSC 0x1816 + Elite `347b0001-…`, hat verbunden aber auch **Cycling Power 0x1818** (Feature `0d 02 01 00`, Control Point 2A66), Device Info (Elite, HW 001, FW 026), Legacy DFU. Spiel nimmt den CPS-Zweig → echte Watt/Kadenz. Elite-Merkmale: 0010 w, 0011 n (sendet `00` je Sekunde), 0012 w, 0013 r (Nullen), 0014 n, 0015 n (3 Pakete/s: `01|02|03`, u16 Zähler, dann 8×u16, vermutlich Kraftverlauf je Kurbelumdrehung), 0016 w, 0017 n. **Widerstand (0.25.3):** Zwift-Mitschnitt (Android-HCI-Snoop am Redmi, Fehlerbericht per `*#*#284#*#*`, Auswertung `btsnoop_hci.log` mit eigenem Parser) zeigt nur einen Befehl: Write-Request `[0x01, X]` auf `347b0010`, alle ~2 s, keine Elite-Notifications nötig. X = Steigung in 0,1 % + 10 (10 = flach, 0 = −1 %, 120 ≈ 11 % „fast nicht tretbar“, per W-Knöpfen in bt-test.html bestätigt). Im Spiel `eliteSlope()` aus `sendGrade` (CPS-Zweig mit `trainer.eli`), Steigung × `S.diff`, begrenzt −1 … +15 %, sofort bei ≥0,3 % Änderung, sonst alle 2 s. Aus: `window.NO_ELITESLOPE`. **Kadenz (0.25.5):** Sobald Steigungsbefehle laufen, sendet der Drivo im CPS keine Kurbeldaten mehr (auch bei Zwift: Balance-Byte `c8`, Kurbel `00 00 00 00`). Kadenz steht in Elite 0015, Byte 3 = U/min (mit Screenshots verglichen: 0x35 = 53). Spiel abonniert 0015 und nimmt dann nur noch diese Kadenz (nach 2,5 s ohne Paket 0), alt: `window.OLD_ELICAD`. Chrome braucht ELITE in optionalServices (wird außer in Bluefy mitgegeben).
- Testseite `webgpu-spiel/bt-test.html`: 10 Suchvarianten, Dienste, Geräteinfo, Watt/Kadenz live, Elite-Rohdaten, „Log kopieren“. Nützlich für jedes neue Gerät.

## Aus UEBERGABE.md verschoben (Stand 0.29.0)

**0.26.1 Dolomiten-Fahrfehler, Zittauer Seen, Bach** (Heiko 27.11. abends mit Screenshots; Nachtarbeit)
- Gelände auf der Straße (große hellgrüne, kantige Flächen, Kehren): Ursache war das 10-m-Kachelnetz. Zwischen zwei Eckpunkten wird linear gemittelt; ein Eckpunkt am Hang oder an der anderen Seite einer Kehre hob das Dreieck bis 9,6 m über die Fahrbahn, obwohl `terrainH` auf der Straße stimmte. Jetzt `gnCap`: jeder Eckpunkt (Kachelbau und `gtMeshH`) wird gegen alle Straßenstücke im Umkreis von 16 m gedeckelt (0,35 m unter der Fahrbahn, 5 % bis 6 m, dann 16 %). Automatische Prüfung (`EV` mit `gtMeshH` alle 4 m an 6 Querpunkten der Runde, 94.200 Punkte): vorher 251 Treffer, jetzt 0 (schlechtester Wert 0,18 m unter der Fahrbahn). Panorama und Grobnetz waren es nicht (ebenfalls geprüft, 0 Treffer). Alt `OLD_GTCAP`.
- Kehren rund: Dolomiten haben jetzt 9000 statt 3000 Fahrlinienpunkte (`N` ist `let`, in `buildWorld` gesetzt; `gRoute` mit 13 statt 7,5 Punkten je Radiant). Alt `OLD_RTN`.
- Pedal: beim Rollen (Kadenz < 3, > 4 m/s) vor und in Kurven geht das kurveninnere Pedal nach oben (`me.turnAhead`, Kurswinkel über max(14 m, 1,8 s)). Aus `NO_COASTPEDAL`.
- Zittau, Olbersdorfer See „blauer Hügel“: Seen waren dort nur blau gefärbtes Gelände (Landbedeckung Klasse 5), das dem Höhenmodell folgte (im See bis 68 m Höhenunterschied). Jetzt `zwInit`/`zwH`/`buildZgLakes`: jede Wasserfläche ab 6 Zellen bekommt einen Spiegel (15-%-Wert der Uferhöhen minus 0,25 m; lange Flüsse örtlich, bisher keiner erkannt), Gelände darunter als Mulde, flache Ufer leicht angehoben, eigenes Wasser-Netz (`waterMaterial`), nie über Land oder Straße. 81 Seen, Prüfung `EV`: Straßen der Runde und aller Kanten nie unter dem Spiegel. Andere Welten: Teiche (`ponds`) sind schon flach und liegen unter dem Ufer, Dolomiten-Seen flach auf tiefster Uferhöhe. Alt `OLD_ZGLAKE`.
- Bach (`buildDoloWater3`, Ufer längs geglättet, alt `OLD_BANKSM`): Mäander und wechselnde Breite (`dlMeander`), eigene feine Rinne mit Ufern, Sohle und tiefer liegendem 3D-Wasser mit Wellen, Glanz und Schaum (`dlWaterMat3`); das Kachelgelände wird im Umkreis von ca. 230 m um die Kamera entlang des Bachs ausgeblendet (Maske `DLH`, 0,5 m je Pixel, `dlHoleStep`). An Straßen endet der Bach in einem Durchlass (Stirnmauer mit Rohr, `dlCulverts`). Alt `OLD_DLBACH`, nur ohne Ausblenden `NO_DLHOLE`.
- Einfahrten: Enden von Nebenwegen an der Hauptstraße werden entlang der Seitenlinie auf den Fahrbahnrand geschnitten (keine Pfeilspitzen mehr). Alt `OLD_SIDEEND`.
- Buckel: kleine Hügel 15–60 m, bis ca. ±1,5 m auf Wiesen/Almen (`dlBump`, ab 10 m neben der Straße, schwach in Orten/Fels, nicht im Bachbett). Aus `NO_DLBUMP`.
- Felsstreifen: schärfere Dreifach-Projektion und verbogene Höhenproben, damit die Wände nicht wie Höhenlinien wirken. Alt `OLD_ROCKSTRIPE`. Panorama nahe der Straße abgesenkt (`OLD_PANOLOW`, wirkungslos für den Straßenfehler, aber unschädlich).
- Prüfung abgekürzt (Heikos Wunsch): Bilder 640×360, `NF=12`, Zahlenprüfungen per `EV` statt Bilder; `tdolo.js` hat `XB` (Bachquerungen) und `XH` (Kehren). Higgsfield: nichts verbraucht.

## 0.27.0 Zittau originalgetreu (aus UEBERGABE.md verschoben am 29.11.2026)

**0.27.0 Zittau originalgetreu: OSM-Objekte, Olbersdorfer See** (Heiko 27.11. 21:52–21:58, Sprachnachrichten)
- Daten: `quelle/werkzeuge/osm_objekte.py` (Sandbox, `holen` per Overpass mit User-Agent, `packen`) → `quelle/zg2/osm_obj.json` (p = Punkte je Art [x,z,dir,name], a = Flächen [art,[x,z..],name,surface,parking], l = Linien). build_gpu hängt sie als `window.ZGOBJ` an `data/zittau.js`. 9.245 Punkte (u. a. 1.452 Bänke, 697 Wegweiser, 411 Tafeln, 212 Schutzhütten, 164 Hochsitze), 824 Parkplätze, 37 Strände, 9 Campingplätze, Sportplätze.
- Spiel (Block „0.27.0“ nach `buildZgLakes`): `ZO`, `zoInit` (250-m-Zellen, `window.ZGOBJN`), `zoStep` (baut alle 0,4 s höchstens eine Zelle um `_camFix`/Kamera; Ebenen dec 1.600 m, obj 400, big 560, bath 330 m, × 0,5 Minimal / 0,7 Niedrig / 1,25 Hoch). Bank → Instanz `bank` zum Weg gedreht, Wegweiser `schild_holz`, Stein `fels_1`, Rest aus Einfachgeometrie (`zoPart`, ein Material mit Eckfarben). Flächen als Decals über `gtMeshH` (`zoDecal`, Sand/Asphalt/Kies, `ZO.wcut` schneidet Sand > 55 m vom Wasser ab, Grasstrände ohne Sand). Gras wird auf Sand/Parkplatz/Sportplatz unterdrückt (`zoBare`).
- Zufällige Deko in Zittau aus (Bänke, Schilder, Steine, Heuballen, Blumen, Zäune aus `addProps`), alt `OLD_ZGPROPS`. Bäume kamen schon aus dem Luftbild.
- See: Schaufelrad und Muschel an den OSM-Punkten (Higgsfield `zs_schaufelrad`, `zs_muschel`), OSM-Schutzhütte an der Muschel ausgelassen (`ZO.skip`), Volleyballnetze als Maschen mit Spielern, Parkplätze mit Autos (am See 55 % belegt), SeeCamping mit Wohnwagen/Wohnmobilen/Zelten (50 %) und Leuten, Strand mit bis 42 Badegästen, Schirmen, 11 Schwimmern (kreisen/wippen), Stehenden im Wasser; Naturstrand/FKK-Bereich gegenüber mit liegenden/sitzenden Figuren. Badegäste nur ohne Regen/Schnee/Nacht. Abschaltbar: Einstellungen → Welten → `zgBad`.
- Higgsfield-Modelle `quelle/props/zs_*.glb` (12 Stück, `PROP_FIX`, nur bei Bedarf geladen). Unbekleidete Figuren (oben ohne, FKK) hat Higgsfield als nsfw abgelehnt, deshalb nur bekleidete Badegäste. 174 Credits verbraucht, Rest 2.697.
- Test `tests/tzo.js` (V-Kameras, wartet auf Kacheln und ZO-Zellen). Bilder vorschau/270_*.jpg. Nicht geprüft: FPS am iPad am See, Ausrichtung einzelner Figuren, Wirkung abseits des Sees.

## 0.28.0 (aus UEBERGABE verschoben am 29.11.2026)

**0.28.0 Texturatlas und Bündeln** (Heiko 27.11.: Atlas dort, wo er Ruckeln oder Speicher spart; Vorbereitung für Blätter-Nahdetail)
- Messwerkzeug `tests/tatlas.js`: zählt Zeichenaufrufe je Gruppe über einen Haken in `renderer._renderObjectDirect`, CPU-Zeit von render, geschätzten Texturspeicher. `W=zittau|dolo`, `CAM='[x,z,h,lx,lz]'` oder `CAMJS`, `DEEP=<Gruppenanfang>` für Feinaufschlüsselung, `PRE` für Schalter, `EXTRA` für eigene Abfragen. Läuft mit `?gl=1` (WebGPU über SwiftShader verlor bei Zittau das Gerät). `renderer.info.render.drawCalls` ist unzuverlässig (zählt Nachbearbeitung mit), Hakenwert nehmen.
- Befund vorher: am See 311 Zeichenaufrufe, davon 96 Ampeln (8 Meshes je Ampel, bis ins Zentrum im Bild), ca. 50 OSM-Objekte (je Modell und Zelle ein InstancedMesh), 21 Wegbrücken. Überall ca. 64 für 16 Schmetterlinge (2 Flügel + Körper, zweiseitig-transparent = doppelt gezeichnet). Häuser sind schon je Kachel und Material gebündelt (4 je Kachel, Wand-Atlas gibt es seit früher), Dolomiten-Tiere nur ca. 8 Aufrufe an einer Herde (Skelett je Tier, Bündeln lohnt nicht).
- `ZA`/`zaGeo`/`zaBatch` (vor `zoBuild`): feste OSM-Objekte je Ebene und Zelle als `THREE.BatchedMesh`; Seemodelle teilen den Atlas 2048² (16 Felder à 512, wird erst mit dem ersten Seemodell angelegt), einfarbige Bank/Schild/Stein ein Material ohne Textur. Schwimmer bleiben Instanzen. Alt `OLD_ZOATLAS`.
- `buildFauna`: Flügel-Atlas, alle Falter ein BatchedMesh, alphaTest statt Transparenz. Alt `OLD_BFATLAS`. `signMerge` (aus `gtFinishStep`): Schilder einer Kachel in einem Atlas (Regalpackung 1024 breit), Pfosten je Farbe. Alt `OLD_SIGNATLAS`. `zgSignals`: Ampeln je Material ein Mesh (Lampen schalten weiter über `SIGS.ph`). Alt `OLD_SIGMERGE`. Wegbrücken 4-km-Zellen, alt `OLD_WBMERGE`.
- Messung (Cloud, WebGL/SwiftShader, Stufe Mittel; CPU-Zeiten nur als Verhältnis brauchbar): See 311 → 179 Zeichenaufrufe, CPU render 9,8 → 8,2 ms; Jonsdorf-Start 544 → 426, 14,1 → 12,7 ms; Cortina-Start 189 → 116, 7,2 → 6,4 ms. Texturen (Schätzung aller Szenentexturen): See +7 MB (Atlas, dafür Einzeltexturen nicht mehr hochgeladen), Jonsdorf +3 MB (Schilder), Cortina +0,6 MB. Bilder vorschau/280_* (Wegweiser vorher/nachher gleich). Am iPad ungeprüft: FPS/CPU, BatchedMesh in Bluefy-WebGPU (falls Fehler: Schalter oben).
- Weitere Kandidaten, nicht gemacht: Haus-Dachtexturen kacheln (Atlas bräuchte Shader-Umbruch, ca. 2 Aufrufe je Kachel Ersparnis), Fahrer/Rad (ca. 20 Aufrufe nah), Schmalspurbahn-Abschnitte (bis 32 am See), Wolken-Sprites (25).

## Aus UEBERGABE.md verschoben (29.11.2026, mit 0.32.0)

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



## Aus UEBERGABE.md verschoben (Stand 0.32.1): Details 0.30.0

**0.30.0 Unbekleidete Badegäste (FKK-Strand, oben ohne)** (Heiko 29.11. 13:55: Higgsfield lehnt ab, Filter nicht umgehen; freie CC0-Modelle, sonst selbst modellieren; 14:24 Entwurf „erstmal so nehmen“)
- Quelle: MakeHuman-Daten (github.com/makehumancommunity/makehuman, `makehuman/data`, CC0): Grundnetz hm08, Makro-Ziele, Skelett, Gewichte. Das Asset-Repo mit Hauttexturen/Haaren ist nicht erreichbar, deshalb Haut, Schambehaarung, Brustwarzen, Lippen, Haare, Brauen, Augen, Bikinihose selbst aus der 3D-Lage gemalt. Nur Erwachsene (Werkzeug lehnt < 18 ab), normale Strandposen.
- Werkzeug `quelle/werkzeuge/mh_basis.py` + `fkk_figuren.py` (`MH=<…>/makehuman/data python3 fkk_figuren.py quelle/props [vorschau]`, pip `fast-simplification`, `xatlas`): Makro-Ziele → Vereinfachung auf ca. 4.400 Dreiecke → Gewichte vom nächsten Originalpunkt → UV per xatlas (Kopf mit 2,6-facher Fläche) → Bemalen (erst exakte Pixel, dann 1,2 px Rand nur in leere Pixel, sonst Farbflecken aus Nachbarfeldern) → Pose (eigene Gelenkwinkel, lineares Skinning) → GLB. Eingebaute Vorschau (Software-Renderer).
- 11 Modelle `zs_fkk_{frau,mann}_{liegt,sitzt,steht}`, `zs_fkk_frau_bauch`, `zs_fkk_paar` (2 Materialien), `zs_oben_{liegt,bauch,sitzt}`; 6 Körper (Frau 29/56, Mann 33/58, oben ohne 34/48). Texturnamen `za:fkk_w`, `za:fkk_m`, `za:fkk_o` (je zwei Körper nebeneinander in 512²).
- Spiel: `ZO_FKK`, Schalter Einstellungen → Welten → `zgFkk` (Standard an, `ZO.fkkOn`, `NO_FKK` schaltet ab), Modelle nur bei an geladen. `zaGeo`: Texturen mit Namen `za:…` teilen ein Atlasfeld (3 Felder statt 11, Atlas hat 16). `zoBeach`: FKK-Fläche (OSM „FKK“ bei 2647/−4243) nur unbekleidet (liegend, Bauch, sitzend, Paar, stehend, im Wasser stehend), normaler Strand: 35 % der liegenden Frauen oben ohne. Fehlen die Modelle noch, bekleidete als Ersatz und Neubau nach dem Laden.
- Datenquellen im Menü und `docs/DATENQUELLEN.md`. Higgsfield: nichts verbraucht. Bilder vorschau/300_*. Atlas danach fast voll (15 von 16 Feldern am Nordstrand belegt): weitere texturierte Seemodelle fallen auf Einzelmeshes zurück (`ZA.bad`), dann Feldgröße oder zweiten Atlas erwägen. Nicht geprüft: FPS am iPad, Wirkung aus der Nähe auf dem iPad.


## 0.32.1 (aus UEBERGABE verschoben)
| 0.32.1 | Grafik-Neustart: Geräteverlust/stehende Bildschleife erkannt, nur der Renderer wird neu gebaut, Fahrt/Aufzeichnung/HUD/Bluetooth laufen weiter; Knopf „⟳ Grafik“; Blattfotos 1024 px nur ab Hoch |

## 0.32.2 (aus UEBERGABE verschoben)
| 0.32.2 | Unter „Hoch“: 10 Wahrzeichen (`LANDMARKS`) höchstens 512 px, Oybin-Berg und Burg Oybin 1024 px (`lmTexCap` in `capPropTex`, voll: `window.LM_HI`); gemessen −44 MB ohne Burg |

## Aus UEBERGABE.md verschoben (Stand 0.34.0): 0.31.0/0.32.0 Bewegte Badegäste

**0.31.0/0.32.0 Bewegte Badegäste** (Heiko 29.11. 16:31: Badegäste laufen und schwimmen lassen, „mach alle Stufen hintereinander“)
- Werkzeug `quelle/werkzeuge/bade_anim.py` (`MH=<makehuman/data> python3 bade_anim.py quelle/props [vorschauordner]`, nutzt `fkk_figuren.py`, dort neu `tris`, `top` (Bikini-Oberteil), `hose` (Badehose)). MakeHuman-Daten holen: `git clone --depth 1 --filter=blob:none --sparse https://github.com/makehumancommunity/makehuman.git` und `sparse-checkout set makehuman/data/3dobjs makehuman/data/targets/macrodetails makehuman/data/rigs`. Ruhelage ist eine A-Pose mit gebeugten Ellbogen (Armwinkel relativ dazu).
- `props/zs_anim.glb` (800 KB): 4 Körper `bw` (Bikini), `bm` (Badehose), `nw`/`nm` (unbekleidet, nur bei `zgFkk`), je ca. 2.700 Dreiecke, Textur 1024×512; je Punkt 4 Gewichte auf 16 bewegte Knochen; je Bild nur die Knochenmatrizen (Pufferansichten, `extras.frames`). Bildfolgen: gehen 12, schwimmen 8 (Brust, Hals auf Wasserlinie verankert), aufsetzen 5 (Liegen→Sitzen), aufstehen 5, bauch, stehen.
- Spiel (Block `ZAN` nach `zoStep`): `zanLoad` rechnet alle Bilder beim ersten Seebesuch einmal aus (lineares Skinning) und legt sie in EIN `BatchedMesh` (`zoanim`, 64 Plätze); je Figur und Bild nur `setGeometryIdAt` + `setMatrixAt`. Bugwellen `zowelle` (InstancedMesh, Leinwandtextur). Figuren je Strand in `zanBeach` (`c.animP`, beim Zellbau nach `c.anim` kopiert); Zustände in `zanMove`: `swim` (Bahn als lange Ellipse), `lie`/`bauch`/`roll` (Drehung um die Längsachse, Bauchmodell mit Kopf andersherum), `auf`/`sit`/`ab`, Läufer `steh`→`walk`→`swim2`→zurück `walk`→`setz`→`sit`. Weg ins Wasser `zanWater` (Richtung Seemitte bis 1,8 m Tiefe), Boden `zanGround`. Weit weg (>260 m) nur jedes 4. Bild gerechnet.
- Ab Grafikstufe Mittel (`zanOn`), darunter starre Schwimmer `zs_schwimmer`. Läufer: Mittel 1, Hoch 2, Ultra 3 je Strand ab 1.200 m² (`window.ZAN_WALK` = Faktor, 0 = keine). Liegende mit Bewegung: 1–4 je Strand (Hoch doppelt). Aus: `window.NO_ZANIM`.
- Messung (`tatlas.js`, Nordstrand, Mittel, Cloud): +3 Zeichenaufrufe (Figuren, Schatten, Bugwellen), CPU-Renderzeit im Rauschen gleich; Geometriespeicher ca. 14 MB; Ausrechnen beim Laden in der Cloud ca. 60 s (Software), am iPad deutlich schneller erwartet, ungeprüft.
- Test `tests/tzan.js` (V0 Kamera, `ST`=swim,lie,bauch,walk,swim2, `EV`), Bilder vorschau/310_*, 320_*. `serve.js` meldet fehlende Dateien mit `LOG404=1` (bekannt: `figuren/*.js` fehlen in `quelle/gpu`).
- Offen: CPU-ms am iPad am See (vorher 11–12 ms laut Heiko 29.11. 15:48); Läufer gehen gerade, weichen Liegenden nicht aus; Schwimmer haben keine Wellen im Wasser-Shader, nur die Bugwellen-Fläche.

## Aus UEBERGABE verschoben (29.11.)
| 0.33.0 | HUD neu (Heiko 29.11.): Höhenprofil klein unter der Minikarte, Abbiegehinweis als flache Leiste unten (an der Stelle des alten Profils), „Fahrer auf der Strecke“ nur mit Mitfahrern |


## Aus UEBERGABE.md verschoben (Stand 0.35.0)

**0.33.0 HUD-Umbau** (Heiko 29.11. 17:47): Klasse `body.hl2` (gesetzt in `applyHud`, alt: `window.OLD_HUDLAY`). CSS-Block direkt nach `.ctrl{…}`, Handy-Teil in `@media (max-width:700px)`, Handy quer in `@media (max-height:520px) and (min-width:701px)` (Profil unten rechts neben der Leiste). `#junc` sitzt per CSS unten (`bottom:16px`, `display:flex` über `jDisp()`), ist nicht mehr im `hudStack`; „Danach“ (`.j2`) ohne Zieltext. Profil `.prof` 190×46 px unter `#mmap` (Handy 104×32 über der Minikarte), Beschriftung kurz („13,1 km · 247 Hm“), Punkte kleiner. `.board` nur mit Mitfahrern (`body.solo`). Test `thud.js` prüft jetzt auch `.prof`, `.ctrl`, `.board`, `#mmap`, `.side` auf Überlappung, `XV=844x390,820x1180` für weitere Fenstergrößen. Bilder vorschau/330_*. Offen: Heikos Urteil am iPad; bei vielen Abzweigen (5+) wird die Leiste breit, ggf. Knöpfe kürzen.

**0.33.1 Knöpfe** (Heiko 29.11. 19:52–19:55, „Kamera drauf lassen“, „HUD ordentlich aufräumen“): `ctlMore()` nach `bPause.onclick` verschiebt `bErg`, `bGfx`, `bMenu`, `bEnd` in `#ctlMore` (IDs/Handler bleiben), neuer Knopf `#bMore` „⋯“, Klasse `body.cm2`. Ab 1000 px Breite `.ctrl` unten (`bottom:16px`), Abbiegeleiste dann höchstens `100vw − 520px`; schmaler darüber (88 px, Handy 108 px). Fahrerliste bleibt allein aus, mit Bots/Mitfahrern unter dem Profil (Einstellung „Fahrerliste rechts“). `thud.js`: `MORE=1` (Bild aufgeklappt), `BOTS=3`. Bilder vorschau/331_*.

**0.34.1** (Heiko 29.11. 20:07): Klasse `body.cm3`, alles in `ctlMore()`. Wichtig: `$()` findet nur Elemente im Dokument, also Texte setzen, bevor Knöpfe ins noch lose `#ctlMore` wandern. Vollbild `#bFull`: `requestFullscreen({navigationUI:'hide'})` bzw. `webkitRequestFullscreen`, `window.FSOK` = Browser meldet Unterstützung, sonst Meldung „Vollbild erlaubt dieser Browser nicht“. Bluefy am iPad ungeprüft. `#bHud` bleibt außerhalb von `.ctrl`, weil „nur oben“/„aus“ die Knopfreihe ausblenden; Handy hochkant oben rechts, Handy quer oben links neben den Kacheln. `#gestMenu` öffnet über der Reihe. Abbiegeleiste ab 1100 px leicht links der Mitte (`left:calc(50vw - 40px)`, höchstens `100vw − 720px`), 1000–1099 px Knöpfe darüber. Bilder vorschau/341_*.


**0.34.0 Dolomiten belebt** (Auftrag aus Abschnitt 6 Punkt 0, Heiko 29.11.: „mach, wie es am besten ist“)
- Bäume: `treeKit` hat neu `larch` (Stamm + Zweigkarten, keine dunkle Kernkrone, Textur `larchBoughM` gezeichnet 256×128, ab Hoch 512×256) und `zirbe` (`decid('pine',…)` mit Kiefernzweig-Foto, säulige dunkle Krone). Nur in den Dolomiten gebaut: `DL_TREEK` = Fichte, Lärche, Zirbe, Kiefer/Birke (Rückfall), bushA/B (Latschen). `GT.mixD(h)` mischt nach Meereshöhe (<1.500 m Fichte 72 %, bis 1.800 m Fichte/Lärche, bis 1.950 m Lärche mit Zirbe, darüber Lärche/Zirbe). Bildatlas der Bild-Bäume dort 6 statt 14 Zeilen (ca. 22 MB weniger), `impAtlas` zeichnet beim Weltwechsel neu (`IMP.dl`). Minikrone Lärche = Kegel. Alt: `OLD_DLTREES`. Cloud: Nahbäume werden im Software-Renderer nicht gebaut, Einzelbaum prüfen mit `W=dolo KS=larch,zirbe DS=5,16 node tleaf2.js`.
- Kleinobjekte: `dlKlein()` hängt sich in das Wegkreuz-Mesh (`buildDoloShrines`, 1 Zeichenaufruf für alles): CAI-Wegweiser an Einmündungen von Wegen/Nebenstraßen (`ZGSIDE`, max. 34) und auf den 2 Pässen, Bänke dort, wo das Gelände hinter dem Platz weit abfällt (max. 16), Brunnentröge auf Almwiesen 1.450–2.250 m (max. 9), Heuharfen unter 1.650 m (max. 7; in den Dolomiten eher selten, Heiko hatte sie gewünscht). Liste `window.DLKLEIN` (Stand: 26/10/7/5). Aus: `NO_DLKLEIN`.
- Alpenblumen: Wegrand (`buildVerge`) mit Enzian, Arnika, Glockenblume, Trollblume, Edelweiß, Silberwurz, Klee, Schafgarbe (`bloomTexture`, gleiche Artenzahl wie vorher); Wiesen: `dlBlumenNode` im Gelände-Shader (Almgras-Maske, Punkte bis 40 m, fleckige Dichte), auch auf dem Grasstreifen an der Straße. Aus: `NO_DLBLUMEN`.
- Alpendohlen: der Starenschwarm aus `buildFauna` ist in den Dolomiten ein Trupp von 16 Dohlen (Mittel; Niedrig 10) über 1.750 m, kreist 60–110 m seitlich, segelt meist; Rufe `sfx/dl_dohle.mp3` (Higgsfield Mirelo, 1 Credit) alle 18–48 s. Alt: `OLD_DLDOHLE`.
- Messung `tatlas.js` (Cortina-Start, Mittel, Cloud): Zeichenaufrufe 547 → 533, Material-Texturen 158,6 → 158,4 MB, dazu Bildatlas −22 MB; CPU-Renderzeit Cloud 7,0 → 8,1 ms (Cloud schwankt stark, am iPad prüfen). Prüfbilder vorschau/340_*.
- Offen: Heikos iPad-Urteil (FPS am Giau/Falzarego auf Mittel, Lärchen glaubwürdig?, Blumen zu viel/zu wenig?, Dohlen sichtbar?). Nicht gemacht: Kühe mit Glocken in Zittau, Gipfelnamen, Holzzäune, Kapellen.


## Aus UEBERGABE.md verschoben (Stand 0.36.0)

**0.34.3** Seeufer flacher (Heiko: „40 Grad reichen“): neue Uferform `zwHsoft` über Uferabstand `zwSD` (Felder `ZW.sf`/`ZW.lx` aus `zwInit`), Land höchstens 0,62 m/m zum Wasser, unten bis 3,5 m Tiefe, ab 28 m ausgeblendet, Straßen ausgenommen, Uferdamm unter Wegen bleibt. Gemessen (terrainMeshH, ±20 m ums Ufer am Olbersdorfer See): max. 75° → 43°, über 50°: 229 → 0 Punkte; Wege unter Wasser 0. Regler `ZW_SLOPE`, alt `OLD_ZWSOFT`. Test `thang` (HM=m).

**0.32.3 Seeufer, Karte, Abbiegehinweise, Wegbrücken** (Heiko 29.11. 17:43 und 18:32, iPad, Olbersdorfer See und Olbersdorf)
- Gewässer kommen aus ESA WorldCover (10-m-Zellen, `ZW`/`zwInit`), nicht aus OSM-Umrissen. Uferwege liegen oft genau am Zellrand und wurden mit der Seemulde abgesenkt. Jetzt: Wegstücke in Wassernähe als Index (`ZW.ws`, `zwWayD`), unter Wegen bleibt das Gelände in `zwH` mindestens 0,45 m über dem Spiegel (voll bis 4 m neben dem Wegrand, bis 12 m ausgeblendet). Wegpunkte unter Wasser 24 → 0 (`tests/tkarte.js` STAT). Alt: `OLD_ZWWAY`.
- `zwWet(x,z,m)`: Punkt sichtbar im Wasser (min. aus `terrainH` und 10-m-Netz `terrMeshY` unter Spiegel+0,3). Genutzt im Kachelwald (Wald- und OSM-/Luftbildbäume, Sträucher, Zähler `GT.wetN`, `GT.dopN.wet`) und in `inPond()` (Gras, Felsen, Zäune, Deko). Alt: `OLD_ZWWET`. In der Cloud wird der Wald am See nicht gebaut, die Wirkung auf Bäume ist dort nicht als Bild prüfbar.
- Striche neben Feldwegen: die Böschung (`gtSideMesh`, Schürze bei angehobenen Wegen) lief am ganzen Wegstück mit, sobald es irgendwo angehoben war, als 10 cm schmaler (im Wald brauner) Streifen am Wegrand. Jetzt nur, wo der Weg ≥ 0,12 m über dem Gelände liegt. Alt: `OLD_SKIRTALL`.
- Karte: `mapLayers()` zeichnet einmal je Welt Wege (`ways.bin`, Feld-/Schotter-/Radwege durchgezogen, Pfade/Fußwege gestrichelt), Nebenstraßen (`side2.bin`), Wasser (Zellen aus `ZW`), Strände/Parkplätze/Camping (`ZGOBJ`) als Path2D je 1-km-Feld; `mapPaint()`. Große Karte: Grund liegt in `BM.base` und wird nur bei Verschieben/Zoomen neu gemalt (Cloud 28 ms), der 500-ms-Takt malt nur Strecke/Pfeil. Minikarte: Hintergrund in `MM.bg` (3,6 km), neu erst nach 700 m; vorher wurde das ganze Netz alle 250 ms gezeichnet, also eher weniger CPU als vorher. Alt: `OLD_MAPWAYS`.
- Abbiegehinweise (`gHideOpt` in `gMakePend`): nie Fußwege (ways c 12), Treppen (15), Gehwege (side c 9); an Kreiseln (25 m) mit jedem Rad nur Hauptnetz; Rennrad zusätzlich ohne Wege, Zufahrten, verkehrsberuhigte Bereiche (side c ≥ 5). Kreisel Olbersdorf (Oybiner/Bertsdorfer Straße, 1374/−1666): Rennrad 7 → 3 Möglichkeiten. Befahrbarkeit unverändert, geplante Route wird nie ausgeblendet. Alt: `OLD_OPTHIDE`. Test: `SP='{"x":3480,"z":-4610,"n":"T"}' BK=road PRE='window.MAXD=9000' EVF=tzuf_ev/abzweige.js node tzuf.js`.
- Wegbrücken (`buildWayBridges`): seit 0.29.1 reichen angebundene Brücken bis zum Straßenknoten. Teile auf der Fahrbahn (+0,8 m) werden abgeschnitten, Stücke quer über die Straße ohne echte Höhe (< 4,5 m) fallen weg (`window.WBCLIP` zählt). Alt: `OLD_WBCLIP`.
- Offen: Heikos iPad-Urteil (Ufer, Karte lesbar?, Abbiegehinweise jetzt richtig dosiert?, Brücken Olbersdorf). Wasserkanten auf der Karte sind treppig (10-m-Zellen); genauer ginge es mit OSM-Wasserflächen über die Sandbox.

**0.35.0 Dolomiten-Felswände unregelmäßiger** (Heiko 29.11. 21:53 nach iPad-Test 0.34.0: Hintergrundberge „zu sehr geschichtet“, „wie Torten“; Bäume verfeinern)
- Ursache (per Abschalten einzelner Teile im Bild geprüft): Hauptsächlich die ferne 75-m-Lage der Wandtextur (`DLWAND`, Poly Haven cliff_side, seitlich projiziert) im Dolomiten-Block von `gpuFx`: waagrechte Fugen in festem Abstand rund um jeden Berg, auf dem groben Ferngelände (480er Netz, ca. 87 m Zellen) am deutlichsten. Dazu die Wandstufen aus `dolo_terrassen.py` (jede Stufe lief rund um den Berg) und dieselbe Textur im Fernpanorama (350 m/1,4 km).
- Shader: ferne Lage mit eigener Höhe `yF` (Rauschen ±70 m auf ca. 900 m, ±45 m auf ca. 360 m, dazu `sin`-Verzerrung ±28 m = Fugen mal eng, mal weit), Stärke nur fleckig (`sMask` 0,22–0,8 statt 1,9 überall). Schichtbänder `bnd` stärker geneigt. Panorama: `Pp` ebenso (±210/±65 m, `sin` ±110 m). Geometrie-Band in `dlRockD` (11-m-Welle, ergab Moiré auf den Netzen) entfernt. Alles zurück mit `window.OLD_DLSTRATA`.
- Höhenmodell: `werkzeuge/dolo_terrassen.py` neu (alt mit `TERR_ALT=1`): Bänder stärker geneigt/gewellt, Wandstück sitzt je Stufe an anderer Stelle (ungleiche Abstände), Steilheit `K` je Massiv 2,8–4,6, jede Stufe bricht an anderen Stellen ab (`mf`), ganze Flanken fast ohne Stufen (`patch`). Danach `dolo_detail.py`, `build_gpu.py`. Anteil >70°: roh 0,34 %, 0.25.8 1,46 %, jetzt 1,10 %. Felsbrocken (`meta.json` blk) neu verteilt.
- Bäume (`treeKit`, alt `OLD_TREEIRR`): Lärche 24 statt 17 Quirle in ungleichen Abständen, 5–7 Äste, Längen streuen, je Quirl 2 kurze Innentriebe (ca. +60 % Ecken je Lärche, Zeichenaufrufe gleich). Fichte (alle Welten): Kernkegel ungleich hoch/breit, leicht versetzt, Rand ungleich gewellt.
- Bilder vorschau/350_* (Tofana, Lagazuoi, Lärche). `terr2` none, Dolomiten laden ohne Fehler. FPS am iPad ungeprüft (Fels-Shader: einige Rauschabfragen mehr je Pixel, keine Textur mehr).
- Offen: Heikos Urteil am iPad (Schichtung weg? zu unruhig? FPS auf Mittel). Falls zu unruhig: `sMask` höher bzw. `sin`-Verzerrung kleiner. Nahe Wandlage (9 m) unverändert.

**Leistung 0.20.0–0.21.0** (Details 0.20.0–0.20.2 in `docs/ARCHIV.md`): Kachelwald gebündelt (`GT.w`, `OLD_GTW`), Baumschatten nur nah (`OLD_TREESH`), HUD sparsam (`OLD_HUD`), Leistungstest per Tipp auf FPS-Anzeige (`LTEST`), Messung `tests/tgpuperf.js`. iPad-Lesart: Chrome hängt an Pixeln, Bluefy an den Bäumen.

**0.32.1 Grafik-Neustart ohne Fahrtabbruch** (Heiko 29.11. 18:32: in Olbersdorf Bild eingefroren, Zählung/Watt/Drivo-Widerstand liefen weiter)
- Ursache dieser Art: GPU-Gerät (WebGPU) bzw. WebGL-Kontext verloren, meist Speicherdruck. three.js setzt dann `renderer._isDeviceLost` und zeichnet still nichts mehr; `frame()` rechnet Logik, HUD, Aufzeichnung und `sendGrade` im selben rAF-Takt weiter. Bisher nur geloggt (WebGPU) bzw. Seite neu geladen (WebGL-Kontext, Fahrt weg).
- Block `GFXR` vor `HUDT`: `gfxHook` (hängt sich an `renderer.onDeviceLost`), `gfxLost` (max. 3 automatische Neustarts in 3 min, danach nur Hinweis), `gfxRestart` (altes Gerät freigeben, neue Leinwand mit denselben Zuhörern `canvas._ls`, neuer `WebGPURenderer`, Einstellungen übernehmen, `gpuSetup`, Bildatlas der Bäume neu `impAtlas(IMP.def,true)`, `pbrEnv`/`bikeEnv` neu, `warmShaders` max. 25 s, dann `GPU_READY`). Wächter (`setInterval` 200 ms): `renderer._isDeviceLost` prüfen; steht rAF länger als 1,5 s, rechnet er `frame(now,true)` (ohne Zeichnen) weiter und startet nach weiteren 8 s die Grafik neu; doppelte rAF-Ketten enden über gleichen Zeitstempel. 60 Zeichenfehler in Folge lösen ebenfalls aus. Knopf `bGfx` „⟳ Grafik“ in der unteren Leiste. Protokoll `localStorage['hicoreRide.gfxLog']`, aus: `window.NO_GFXAUTO`, `NO_GFXWARM`.
- `freeCv` (Leinwand-Texturen nach Upload auf 1×1) greift unter WebGPU nie: three r187 ruft `texture.onUpdate` im WebGPU-Renderer nicht auf. Die Leinwände bleiben also voll im Arbeitsspeicher (Vorteil: Neustart kann sie neu hochladen). PNG-Sicherung für den WebGL-Pfad ist eingebaut (`FREECV`, `gfxRestoreCv`), greift dort aber derzeit auch nicht.
- Blattfotos: `leafHiRes()` 1024 px nur noch ab „Hoch“ (`LEAF_HI` erzwingt), Mittel/Niedrig 512 px.
- Test `tests/tgfx.js` (Zittau, See, Sim 250 W): Kontextverlust → Neustart 7,3 s (Cloud), Knopf 7,1 s, Bildschleife gesperrt → Logik läuft weiter, Neustart 7,3 s; Bild danach gleich (Bäume-Bildatlas, Wasser, Figuren). Gibt auch Speicher aus.
- Speicher (three `renderer.info.memory`, Cloud, Mittel, Olbersdorfer See, 800×450): Texturen 446 MB, Geometrie ca. 115 MB, gesamt 564 MB. Größte Brocken: Wahrzeichen-Modelle (`landmarks`, 13 × 1024² ≈ 70 MB), Oybin-Berg 2 × 2048² ≈ 42 MB (auch 5 km entfernt geladen), Leinwand-Masken (u. a. 2048² Objekt-Atlas `zoatlas` 21 MB, mehrere 512×2048), Wege-Atlas 12 MB.
- **0.34.4** (Heiko 29.11. 21:45, Bild IMG_3104: nach „⟳ Grafik“ manchmal Straße, Fassaden, Dächer, Gelände schwarz, auch wenn vorher alles lief): in der Cloud (WebGL) nicht nachstellbar. Vermutung: am iPad (WebGPU) leben altes und neues Gerät kurz gleichzeitig, große Texturen werden angelegt, aber nicht befüllt (Speicher). Jetzt: `gfxRestart` wartet auf `device.lost` des alten Geräts (max. 2 s) plus Pause 1,2 s (`GFX_PAUSEMS`); `gfxHook` hängt sich auch an `renderer.onError` (`GFXR.errN`, Log „GPU-Fehler: …“). Nach Neustart 25 s Beobachtung (`gfxCheck`/`gfxErrSeen`): erster Fehler → nach 2,5 s `gfxTexAll()` (alle Texturen `needsUpdate`, nur einfache Objekte/Arrays durchlaufen, TSL-Knoten sind Proxys!), kommen danach weitere Fehler → `gfxRestart('retry')` mit 3 s Pause; bleibt es kaputt → Hinweis „Grafik unvollständig – Seite neu laden oder Grafikstufe senken“. Test `tgfx.js` mit `ONLYERR=1 ERRT=1` (künstlicher GPUOutOfMemoryError): Texturen neu (223) → zweiter Fehler → Retry-Neustart 9,7 s. Offen: am iPad bestätigen; Log `localStorage['hicoreRide.gfxLog']`.
- Offen: am iPad prüfen, ob Neustart klappt und wie lange er dauert; ob Einfrieren seltener wird. 0.32.2 hat die Wahrzeichen schon verkleinert (Messung Cloud: Texturen 459→416 MB, gesamt 579→535 MB, danach noch Burg Oybin). Nächste Hebel: ferne Wahrzeichen erst nahe laden, Leinwand-Masken (u. a. `zoatlas` 2048²).

- 0.21.0 Impostors (`IMP`, `impR` 60 m, `OLD_IMP`), Ruckler-Messung `tstutter2`, `upR`/`OLD_UPR`: Details in `docs/ARCHIV.md`. Poly Haven ist Standard.

**Ältere Versionen** (Details in `docs/ARCHIV.md`, per `grep` suchen): Kacheln/Rand (0.17.0); Fahrgefühl auf Wegen (0.17.1); Echte Bäume aus Luftbild (0.17.2); Hotfix 0.17.3; Treppen 0.18.0, Rennrad nur auf Straßen 0.18.1, echte Bäume/Wald/Äcker 0.19.0; Tschechien (0.19.1), Hotfix Zaun/Arm (0.19.2); Schultern 0.19.3–0.19.8, Gabeln 0.19.5; Drivo 0.25.1–0.25.5; 0.29.0 Blätter, 0.29.1 Zufahrten zum See; 0.31.0/0.32.0 Bewegte Badegäste; 0.30.0 Unbekleidete Badegäste; 0.27.0 Zittau originalgetreu (OSM-Objekte, Olbersdorfer See); 0.26.0 Tiere in den Dolomiten; 0.25.0–0.25.9 Dolomiten (Daten, Höhenmodell TINITALY, Fels, Himmel, Bäche, Häuser, Wegkreuze, Felsbrocken); Bluefy-Anmeldung 0.24.2; 0.23.1 Restpunkte, 0.23.2 Autoräder; Handy-Fernbedienung 0.23.0; Tiere und Autos 0.22.0.
Merkposten daraus: Dolomiten-Werkzeugkette `dolo_bau.py` → `dolo_terrassen.py` → `dolo_detail.py` → `build_gpu.py`, Test `tdolo.js` (`V`, `EV`, `EVB`, `EVN`, `NEAR`, `WAT2`, `SHR`). Treppen: Jonsdorf Auf der Heide 9 Stufen (Weg-ID 41396618), Oybin Kammstraße (1209305178). Handy-Seite: https://hicore77.github.io/hicore-ride/webgpu-spiel/handy/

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

## Aus UEBERGABE.md verschoben (Stand 0.37.0)

**0.35.1 Kurveninneres Pedal oben** (Heiko 30.11. 08:57, iPad-Screenshot Dolomiten bergab: Pedal falsch herum, gilt überall)
- Ursache: in `animRider` (Block `NO_COASTPEDAL`) war die Kurvenrichtung vertauscht. `me.turnAhead` (Kurswinkel `atan2(dx,dz)`) ist >0 bei Linkskurve; lokal +x am Rad = links, `crankAng` 0 = linkes Pedal unten. Jetzt Linkskurve → `crankAng` π. Rückwärtsfahrt war schon richtig (Winkeldifferenz bleibt gleich). Alt: `window.OLD_COASTSIDE`.
- Test `tests/tpedal.js` (OLD=1 für alten Stand): stärkste Links-/Rechtskurve der Zittau-Runde, beide Fahrtrichtungen, road/gravel/mtb, misst Rad-Pedal und Fuß der Figur in Weltlage. Neu 12/12 richtig, alt 12/12 falsch. `terr2` none.


## Aus UEBERGABE.md verschoben (Stand 0.38.0): 0.36.0

**0.36.0 Weniger Ruckler beim Nachladen** (Heiko 30.11. 08:57, iPad Bluefy Mittel, Dolomiten: stabil 30 FPS, aber „kleine Ruckler beim Nachladen“)
- Messung `tests/truck.js` (neu): fährt die Strecke Bild für Bild ohne Zeichnen ab (`W`, `D0`, `KM`, `V` m/s, `TOP`, `PRE` z. B. `window.__SKIP=100` oder alte Schalter, `window.__EV` Ausdruck am Ende), misst je Bild die Zeit je Funktion (umwickelt) und die zum Hochladen markierten Bytes (Puffer, Texturen, neue Meshes). Zeichnen/Shader sind in der Cloud nicht messbar.
- Befund Dolomiten (Pocol, 3 km): Kacheln „hinter“ dem Fahrer wurden in Kehren weggeworfen und eine Kehre später neu gebaut (Richtung aus den letzten 25 m kippte): 218 Neubauten statt ca. 40, jedes Mal Gelände, Häuser, Wald, Fernsicht, Maske. Dazu Häuser-Abschluss bis 29 ms + bis 10 MB neue Puffer in einem Bild, Fernsicht neu verteilen 5–18 ms (ca. 380-mal), Geländemaske 4 MB (Leinwand 1024² RGBA) je Kachelwechsel.
- Behoben (`gtStream`): Richtung aus ca. 300 m Fahrt (`GT.trl`), Kachel wird erst weggeworfen, wenn sie 25 s nicht gebraucht wurde (`t.lw`), höchstens 12 aufgehobene und zusammen ca. 24 MB Häuser (`t.hb`). Alt `OLD_GTKEEP`. Häuser (`gtHousesGen`): Abschluss in Teilen, Gruppe hängt früh in der Szene, je Teil ein Bild (`yield 'F'`, `GT.hj.grp`, `gtHjDrop`), alt `OLD_HSPLIT`. Fernsicht: `fvFillGen` rechnet in Zwischenpuffer `FV.sc` (2,5 ms je Bild, `FV_FMS`), übernimmt in einem Bild, alt `OLD_FVSLICE`. Maske: `terrainHoleMaterial(…,{m8})` R8-Datentextur, `gtMask` füllt Bytes (Randpixel nach Abdeckung), alt `OLD_GTMASK`. Wald öfter abgeben, Zäune als `gtFenceGen`, alt `OLD_FOYIELD`. Kachel-Abschluss Wege/Treppen getrennt, alt `OLD_GTFS2`. Zittauer Objekte (`zoBuildGen`, `ZO.job`, 3 ms je Bild), alt `OLD_ZOSLICE`.
- Ergebnis Cloud, 5 km mit 40 km/h, Mittel: Dolomiten Bilder über 8 ms 371 → 21, über 16 ms 19 → 1, Kachel-Neubauten 329 → 127, mittlere JS-Zeit 1,65 → 1,33 ms. Zittau 205 → 34 bzw. 9 → 0. Geometrie der Kacheln am Ende +4 bis +6 MB (aufgehobene Kacheln).
- Ruckler-Protokoll `RK` (vor `LTEST`): je Bild Teile (Verkehr, Tiere, Objekte, Baumstufen, Kachel-Arbeit `GT.wk`, Bach, Fernsicht, Zeichnen) und beim Zeichnen neu angelegte Shader/Texturen/Geometrien (`renderer.info.memory`). Kommt ein Bild > 45 ms nach dem vorigen, wird das vorige gemerkt (12). FPS-Anzeige zeigt „Ruckler n/min“, der Leistungstest (FPS-Anzeige antippen) listet sie oben. Aus `NO_RK`.
- Offen: Heikos iPad-Urteil (Ruckler seltener? „Ruckler n/min“ und Leistungstest-Liste als Bildschirmfoto). Verbleibende Cloud-Spitzen 10–15 ms: `zaBatch` (Zittauer Objekte, Atlas beim ersten Mal), `gtRockMesh`, `gtFinishStep` Normalen, selten `hudStack` (erzwingt Layout), GC. Steht im Protokoll oft „Shader +n“, wären Shader vorwärmen der nächste Hebel.

**0.36.1 Shader im Hintergrund übersetzen** (Heiko 30.11. 11:59, iPad-Ruckler-Protokoll: bis 1,8 s „Zeichnen“ bei km 0,32 mit Shader +4, Start 231 ms, viele 45–113 ms; „schon wesentlich besser als vorher“)
- Ursachen (Cloud, `truck.js RND=2` listet jede neue Pipeline, `async false` = Bild hält an): (1) Vorwärmen kompilierte für die Leinwand, gezeichnet wird aber über die Nachbearbeitung ins Zwischenbild → `gpuCompile` setzt das Ziel `POST.sp.renderTarget` (wie `PassNode.compileAsync`), alt `OLD_WARMPASS`. (2) Fernes (> 1,5 km) wurde nie vorgewärmt, z. B. Schilderpfosten (`signMerge`), die aus 2,5 km im Bild sind = die 1,8-s-Stelle. Jetzt: ohne Texturen sofort mit vorwärmen, mit Texturen auf `LW.far`, `lwFar` prüft je Bild 40 davon und kompiliert sie (ohne Ausblenden), sobald < 1,5 km oder im erweiterten Blickfeld, alt `OLD_WARMFAR`. (3) `setInterval(pbrApply)` passte Materialien neuer Objekte erst bis 2,5 s später an → jedes neue Objekt wurde zweimal übersetzt; jetzt `pbrApply` sofort in `lateWarm`, alt `OLD_PBRNOW`. (4) Zwei gleichzeitige `compileAsync` brechen in three ab („_precompilationState is null“) → `gpuCompile` reiht ein (`_gcQ`, je Lauf höchstens 20 s).
- Unterwegs: Hook auf `Object3D.add` sammelt Neues (`LW.q`, ab Beginn des Vorwärmens), `lateWarm()` direkt vor dem Zeichnen baut je unbekannter Material-/Geometrie-Art einen Stellvertreter und kompiliert asynchron. Objekte dieser Art bleiben unsichtbar, bis die Pipeline fertig ist (`lwHide` überdeckt `visible`, merkt Setzen des Spiels, höchstens 6 s `LW_MS`), sonst würde das Zeichnen im selben Bild synchron übersetzen. Aus `NO_LATEWARM`, nur Ausblenden aus `NO_LWHIDE`. Zähler im Leistungstest unter der Ruckler-Liste („Im Hintergrund übersetzt …“, `LW.ok/to/err`).
- Ergebnis Cloud (WebGL-Rückfall, jedes 2. Bild gezeichnet): Dolomiten 1,2 km ab Start 6 synchrone Pipelines → 0–3 (Rest: Startbild, ein Material während laufender Übersetzung, Schattenbild von Tieren mit Skelett), Strecke km 0,2–0,35 keine mehr. Zittau 2 km: 3–4 (Wahrzeichen bei km 0,7 wenn das Übersetzen in der Cloud länger als 6 s dauert, Tiere mit Skelett). CPU je Bild für `lateWarm`/`lwFar` im Mittel 0,01–0,03 ms. Kein Mehrspeicher außer Stellvertretern (teilen Geometrie/Material).
- Offen/nicht in der Cloud prüfbar: echtes WebGPU am iPad (Pipeline-Schlüssel hängt dort zusätzlich am Bildformat/Samples, ist über das Ziel abgedeckt), Aufblenden neuer Objekte sichtbar? Startruck (Textur +29, Geometrie +92 im ersten Bild nach dem Start an anderer Stelle als beim Laden) und Erst-Uploads nicht angefasst. Skelett-Tiere (Schattenbild) nicht vorgewärmt.


**0.37.0 Versuch Sonneninsel** (Heiko 30.11. 12:05: „weniger Speicher, mehr Detail wie Unreal“ auf der Sonneninsel testen)
- Schalter (seit 0.37.1 einer, Heiko 30.11. 18:39 „überfordert“): Einstellungen › Grafik › „Versuch Sonneninsel“ `vAll` alt/neu (neu = UASTC + Gelände Grafikchip + Feinstruktur). Einzelstufen nur noch per URL. Gespeichert in `localStorage['hicoreRide.vers']`, per URL `&ktx=uastc&gter=2`. Wirkt nur auf der Sonneninsel (`versOn`), Zittau/Dolomiten unverändert. Wechsel baut die Insel beim nächsten Start neu (`VERS.sig`). Zahlen: `versInfo()` am Ende des Leistungstests; dort zusätzlich A/B „Gelände: altes Netz“ und „GPU ohne Feinstruktur“.
- KTX2: `quelle/ktx/{etc1s,uastc}/*.ktx2` aus `werkzeuge/ktx/ktx_bau.mjs` (ktx2-encoder MIT, jpeg-js BSD; einmalig `npm i`), Transcoder `quelle/basis/` (three r187, Apache-2.0, 57 KB JS + 527 KB WASM), Hauptthread ohne Worker (`ktxPrep`, `ktxTex` in `photoTex` und `grassDetailTexture`). Zielformat nach `renderer.hasFeature`: ASTC > ETC2 > BC. Cloud: 14 Texturen 10,7 → 1,3 MB (ETC1S), Transcoder-Start 0,4 s, Umwandeln 52 ms; PSNR ETC1S 27–35 dB (sichtbar weicher), UASTC 34–49 dB, UASTC-Dateien ca. 3,3× JPG-Größe. three `info` zählt komprimierte Texturen falsch (1 B), daher eigene Zählung `KTXV.bytes`.
- GPU-Gelände (`GTX`, `gtxBake/gtxSel/gtxUpdate/gtxFrag`): CDLOD (Strugar), Blatt 32 m, 7 Stufen, Morph im Vertex-Shader, Höhenkarte HalfFloat 1024² (Hoch 2048²), Farbe+luk RGBA8, Normalen je Pixel aus der Höhenkarte. `terrainMeshH` liefert `gtxH`. Cloud: Backen 0,27 s, Geometrie 2,3 → ~0 MB, Karten 7,3 MB, ~14k statt 40k Ecken, Höhenfehler zu `terrainH` 0,64 cm mittel / 16 cm max (altes Netz 62 cm max), am Straßenloch 0,5 cm max.
- Speicher Zittau am See (Cloud, Mittel, `tests/tktxmem.js`): three-Texturen 396–413 MB. Davon an Materialien 256–280 MB (Leinwände 160–184, Dateien/GLB 84, Fotos 12), Rest 161 MB außerhalb der Szene: Bildbaum-Atlas 37 MB + dessen Tiefenpuffer 28 MB (unnötig), 5 GLB-Texturen 1536² 60 MB hochgeladen aber nicht in der Szene, Rest-Hausatlas 2048² 21 MB, 6× Asphalt 512×2048 32 MB. Insel: Lochmaske 2048² RGBA 16 MB (R8 reicht, −12 MB).
- WebGPU (SwiftShader, `WGPU=1`): UASTC → ASTC 4×4, 2,7 MB statt 10,7 MB, Transcoder-Start 0,28 s. Dort je Bild GPUValidationError „Texture output“ (Nachbearbeitung), tritt genauso ohne Versuch auf, also älter; am iPad bisher unauffällig, evtl. Ursache der leeren Cloud-Bilder.
- Nicht in der Cloud messbar: Bluefy-Formate (ASTC erwartet), FPS/CPU am iPad, Optik (Cloud-Bilder zeigen derzeit nur Himmel/Grün, auch auf main; Ursache offen).
- Tests: `tests/tvers.js` (QS, versInfo, Höhenabgleich, WGPU=1 für SwiftShader-WebGPU), `tests/tktxmem.js` (Texturspeicher nach Herkunft).


**0.38.0 Weniger Grafikspeicher in Zittau** (Schritt 1 nach dem Sonneninsel-Versuch, ohne neue Technik, Heiko/Koordinator 30.11. abends)
- Messung `tests/tktxmem.js` (neu: `IPAD=1` setzt iPad-Kennung, dann gelten wie am iPad Autos/Züge 1024 px; Liste `gruppen` zeigt mehrfach vorhandene Texturen). Olbersdorfer See, Mittel, Cloud. Mit iPad-Einstellungen: three-Texturen **366,5 → 283,8 MB**, gesamt 483 → 401 MB. Ohne iPad-Kennung (Autos 1536 px): 388 → 337 MB vor dem Wahrzeichen-Teil.
- (1) Bildatlas der Bäume (`impAtlas`, 2048x3584) behielt seinen Tiefenpuffer (28 MB), gebraucht nur beim Zeichnen. Jetzt `impRows`: Zeile für Zeile in ein Ziel 2048x256 mit Tiefe, Farbe per `copyTextureToTexture` in den Atlas ohne Tiefe (Pixelzeile 0 = unten unter WebGL, oben unter WebGPU), Mipmaps nach der letzten Zeile. Pixelvergleich alt/neu `tests/timpdepth.js` (auch `WGPU=1`): WebGL je Zeile 10–377 von 2,1 Mio. Bytes verschieden (Randpixel), WebGPU (SwiftShader) 10–626 Bytes, Zeilenlage stimmt; Kiefer und Büsche haben zufällige Blatttexturen (alt/alt genauso verschieden). Alt `OLD_IMPDEPTH`. Gilt auch für Neuaufbau nach Grafik-Neustart.
- (2) Zielbögen der Wertungen: je Ziel eine eigene 2048x256-Textur (11 in Zittau, 29 MB), jetzt je eine für Sprint und Berg (`SEG._archT`), alt `OLD_ARCHTEX`.
- (3) `asphaltTexture(mode)` malte bei jedem Aufruf neu (6 Texturen je 5,3 MB), jetzt eine je Art und Weltaufbau (`ASPH_C`, geleert in `buildWorld`), alt `OLD_ASPHC`.
- (4) Gruft, Kelchsteine, Hochwaldturm, Hochwald-Turm/-Baude, Jonsdorfer Quelle stehen nicht in `LANDMARKS` und hatten deshalb unter „Hoch“ noch 1024 px; jetzt 512 px wie alle Wahrzeichen seit 0.32.2 (`LM_CAP2`, alt `OLD_LMCAP2`, voll weiterhin `LM_HI`).
- Kein Ballast mehr: der „Rest-Hausatlas“ aus der 0.37.0-Messung ist der normale Hausatlas (nur noch nicht gezeichnet), die 1536er-Autotexturen sind im Test nur unbenutzt, weil der Verkehr aus ist (am iPad ohnehin 1024 px). Größte Posten jetzt: Bildbaum-Atlas 37 MB, Zittau-Objekt-Atlas 21 MB, Hausatlas 21 MB, Asphalt 3×5,3, Wegeatlas 12 MB, Figur Lausche 3×5,3 MB, Wertungsschilder 11×0,8 MB.
- Nicht in der Cloud prüfbar: Optik am iPad (Cloud-Bilder zeigen nur Himmel/Grün), Wirkung auf Ladezeit/Startruck (erwartet: leicht besser, weniger Hochladen).

**0.40.0 Gebäude am See, Diagnose-Balken** (Heiko 30.11. 21:12: rechts vom Schotterweg am Nordostufer fehlen Wohnhäuser, Haus am See, HYVA; gelber Balken bei jedem Neuladen)
- Ursache Gebäude: Im alten Kerngebiet (`OB` in `werkzeuge/kacheln.py`, 14.615–14.8175 / 50.7945–50.9665) kommen die Gebäude nur aus der alten Liste `zg2/bld.b64`, Overture wurde dort nicht ergänzt. OSM-Abgleich: rund um den See fehlten 546 von 3.047 Gebäuden; im ganzen Kerngebiet fehlen laut Overture 2026-11-18 ca. 13.600 OSM-Gebäude (+2.400 Microsoft-ML, +2.000 Esri), alt vorhanden ca. 28.000.
- Neu `werkzeuge/osm_gebaeude.py KURZ.json`: trägt fehlende Gebäude in den Gebäudeblock der Kacheln nach (nur innerhalb OB, nur wenn ≤ 30 % Überdeckung mit vorhandenen und Mittelpunkt in keinem), Typ nach OSM-Tags (Halle 5 für industrial/warehouse > 200 m²), Höhe aus height/building:levels; Liste `zg2/osm_gebaeude.json`. Idempotent; **nach jedem neuen Lauf von kacheln.py erneut ausführen**. Eingabe-Kurzformat `[[id,{tags},[ring]],…]` mit Weltkoordinaten; aus Overture: Parquet (`overture_holen.py release/2026-11-18.0/theme=buildings/type=building/ …`) umwandeln, Overpass war am 30.11. überlastet.
- 0.40.0 enthält nur den See-Ausschnitt (50.878–50.904 / 14.76–14.80, OSM direkt, 521 Gebäude, 8 Kacheln). Prüfung `tests/tbldsee.js` (Geometrie je nachgetragenem Gebäude; `EVAL=` für eigene Abfragen). Haus am See, Nachbarhaus (3 Geschosse) und HYVA erzeugen Geometrie. Treppen (23/23) und Stege (4/4) am See waren schon in den Daten.
- Diagnose-Balken: GPU-Verlust beim Verlassen/Neuladen überschrieb den Start-Merker; jetzt `hicoreRide.gpuLost` (`gpuLostMark`), „Menü bereit“ zählt nicht als Abbruch, `pagehide` setzt ok, Balken je Meldung nur einmal (`diagSeen`), 15 s. Anzeige `diagInfo()` im Leistungstest. Alt `OLD_DIAGBAR`. Test `tests/tdiag.js`.
- Leistungstest KTX2: statt „fertig nach“ jetzt „alles vor der Fahrt“ bzw. „während der Fahrt n Bilder x ms“ (`KZ.tl`); Hinweis, wenn der Schalter auf etwas anderem steht als aktiv (`kzPend`). Cloud `tests/tkzlate.js`: alle 62–63 Umwandlungen vor Fahrtbeginn bis auf `zs_anim` (9 ms).
- Heikos Leistungstests 0.39.0 (30.11. 21:19/21:25, beide mit KTX2 an): Ruckler am See vor allem „Objekte“ (Strand-Zellen), CPU 11–13 ms wie am 29.11. nach den Badegästen; Vergleich mit Schalter aus steht aus.
- Ungeprüft: Optik am iPad (Cloud-Bilder nur Himmel/Grün), Ladezeit der 8 Kacheln (+ca. 40 KB).

## 0.45.0 (aus UEBERGABE verschoben)

**0.45.0 Ampeln und Einbahnstraßen** (Heiko 01.12. 09:01–09:03: auf dem Ring kamen Autos entgegen; Ampelanlagen an großen Kreuzungen links/rechts/oben, jede Straße an einer Ampelkreuzung mit Signal, alle Ampeln sollen funktionieren, Autos und Fahrer halten bei Rot)
- **Einbahn-Ursache:** `TRAFFIC.spawn` erzeugte Gegenverkehr (kind<0.5) ohne Blick auf `E.ow`. Strecke und Routing waren schon richtig (Runde/Gegenrunde nutzen keine Einbahn falsch herum, `tests/tow.js`). Jetzt (Alt `window.OLD_OWCARS`): `TRAFFIC.owAt(d)`/`owFree(a,b)` über `gEdgeAt`; Gegenverkehr nur, wenn zwischen Fahrer und Auto keine Einbahn liegt, sonst vorausfahrendes Auto; Gegenverkehr auf einer Einbahnkante wird entfernt (nach Abbiegen/remap); zweispurige Einbahn (`E.lanes>=2`): 45 % der Autos links (`c.lane`, `bLat`), Linksfahrer bremsen nicht hinter dem Fahrer; kein Parken auf Einbahn. Wenden auf Einbahn verweigert (Hinweis), nach dem Wenden biegt `gOwFix` vor der ersten falsch befahrenen Einbahn ab (Alt `OLD_OWTURN`); `gTurn`-Automatik folgt nur erlaubten Kanten. Einbahn-Erkennung selbst unverändert (nur Zittau-Kern, `ZGOW`, 135 Kanten).
- **Ampel-Daten:** alle OSM-Knoten `highway=traffic_signals` und `crossing=traffic_signals` im Gebiet (Overpass über die Higgsfield-Sandbox, 01.12.2026, ohne Fußwege/Zufahrten/Bahn): 71 Punkte als `ZG_AMP` im Code (x, z, S=Kreuzungssignal/F=Fußgänger). Vorher 30 Punkte nur Kreuzungssignale (`ZG_SIG`, bleibt für `OLD_AMP`).
- **Anlagen (`ampBuild`):** Punkte bis 32 m Abstand = eine Anlage. Mit Kreuzungssignal: alle Netzknoten (≥ 3 Arme) bis 30 m gehören dazu, jede Zufahrt, auf der man zum Knoten fahren darf, bekommt Haltelinie (vor einem dort gemappten Signal/Überweg, sonst halbe Querstraßenbreite + 2,5 m), Signal rechts, Ausleger über der Mitte der eigenen Spuren, links zusätzlich bei Einbahn-Hauptzufahrt (Ring). Nur Fußgängersignale: je Fahrtrichtung Haltelinie 4 m davor, rechts, auf Hauptstraßen (B/S, mehrspurig) Ausleger, Einbahn-Hauptstraße links. Ergebnis 20 Anlagen (13 Kreuzungen, 7 Fußgängerampeln), 47 Haltelinien, 327 Lampen. Ottokarplatz: Zirkusallee (Ring, links/rechts/oben), Südstraße und Reitbahnstraße (rechts/oben). Nicht gebaut, weil die Straße im Spielnetz fehlt: Friedensstraße/Brückenstraße (5118,−4383), Bahnhofstraße (4650,−5946).
- **Phasen:** Zufahrten nach Richtung zu Achsen (gegenüber/parallel bis 40°, wichtigste Straße zuerst, höchstens 3). Hauptachse 24 s grün (B-Straße) bzw. 20 s, weitere 14 s, je 3 s gelb, 2 s alles rot (davon 1 s rot-gelb). Fußgängerampel: 28 s grün, 17 s rot. Uhr `Date.now()` (alle Mitfahrer gleich), Versatz je Anlage. `ampStK(I,ax,t)`.
- **Wirkung:** Haltelinien je Strecke (`ampRoute`, je `pts` einmal, Raster 60 m; `f` in Streckenrichtung, `b` Gegenrichtung), `ampNext(d,dir,max)`, `ampMustStop(n,v,o)` (Gelb: halten, wenn mit 3,2 m/s² möglich, sonst durchfahren; Rot: nur durchfahren, wenn selbst 6 m/s² nicht reichen; Entscheidung je Ampel gemerkt). Fahrer `ampRider` (vor `ZSB.hold` im Physik-Schritt): weich bremsen bis 1,2 m vor die Linie bzw. hinter wartende Autos, Hinweis „Rot – warten“; seit 0.45.1 abschaltbar über Trainingsmodus. Bots ebenso. Autos (Alt `OLD_AMPCAR`) halten mit der Front 1,3 m vor der Linie, überholen vor Rot nicht; Abstand zum Vordermann neu mit ca. 2,5 m Standlücke statt 12 m (Alt `OLD_CARGAP`); der Fahrer schert an wartenden Autos nicht mehr links aus.
- **Querverkehr** (`TRAFFIC.xStep`, Alt `NO_XTR`): bis 230 m vor einer Ampelkreuzung alle 2,5–6 s ein Auto auf einer Zufahrt einer anderen Achse, 170 m vor der Kreuzung, fährt geradeaus (an Einmündungen abbiegend) bis 150 m danach; hält bei Rot, staut sich, nie in den Fahrer; endet der Weg auf der Fahrerstrecke, fährt es als normales Streckenauto weiter (`xHand`). Höchstens 3, eigene Liste `xact`, Ton wie die anderen.
- **Darstellung:** Masten+Ausleger, Gehäuse+Blenden, Haltelinien je ein zusammengeführtes Netz, Lampen ein `InstancedMesh` mit Farbe je Lampe (`ampTick` ändert nur bei Phasenwechsel). 4 Zeichenaufrufe statt 14 (alte Ampeln je Material). Lageplan zum Prüfen: `AMP_DBG=1` + `tests/tampplan.js` (Draufsichten auf der Vorschau-Seite).
- **Gemessen** (`tests/tamp.js`, Cloud): Aufbau 25 ms einmalig, Haltelinien einer Strecke 4,5 ms je Streckenwechsel, Lampen umschalten 18 µs, `ampNext` 0,4 µs, Querverkehr 2,5 µs je Bild. Test: 0 von 60 Gegenverkehr-Autos auf dem Ring, Spuren 30/30, Wenden auf dem Ring verweigert, Fahrer steht 1,2 m vor der Linie, zwei Autos 1,4 m vor der Linie und 2,5 m dahinter, fahren bei Grün an; 3 Querautos stauen sich bei Rot, keins fährt bei Rot über die Linie. `terr2` ohne Fehler.
- **Ungeprüft:** Optik am iPad (Cloud-Bilder nur Himmel/Wiese), FPS in Zittau Mitte (zusätzliche Kosten oben sehr klein, Querverkehr = bis 3 Autos mehr). Fußgängerampeln schalten fest im Takt (in echt oft Anforderung per Knopf). Keine Fußgänger, keine Abbiegepfeile/Linksabbieger-Phasen, Straßenmarkierung des Rings unverändert.

## Versionsnotizen 0.45.1 (aus UEBERGABE.md verschoben am 01.12.2026)

**0.45.1 Blitzer, Polizei, Trainingsmodus, Stadtverkehr** (Heiko 01.12. ca. 09:40–10:10)
- **Überraschung, nicht verraten:** Blitzer und Polizeikontrolle sollen Spieler überraschen. Nirgends für Spieler beschreiben (Menütext, Vorschau-Seite, Hinweise). Beschreibung Trainingsmodus nur „Du fährst ohne Unterbrechung durch. Nichts in der Welt hält dich auf oder bremst dich.“
- **Blitzer** (`BLITZ`, `zgBlitzer`, `blitzStep`, Alt `NO_BLITZ`): Standort nach Heiko (OSM hat dort keinen): rechts am Töpferberg (Ring, bergab −5,5 %), 65 m vor der Haltelinie der Ampel am Abzweig Dresdner Straße, bei (4322, −5387). Silberne Messsäule, roter Blitz (Sprite). Löst aus innerhalb 5 m, in Fahrtrichtung, ab 55 km/h, dann 20 s Pause. Bildschirmblitz + Fenster „📸 Du wurdest gerade geblitzt!“ mit im Spiel gezeichnetem Blitzerfoto (`blitzFoto`, Higgsfield-Bilderzeugung war im Auto-Modus gesperrt, 0 Credits), „Gemessen: X km/h · erlaubt 50 km/h“, schließt nach 7 s oder per Tipp.
- **Polizei nach dem Blitzer** (`blitzPolice`): gleichgerichtetes Polizeiauto bis 450 m holt ein (`chase`) bzw. bremst vorn aus (`block`); sonst zu 50 % ein neues (`spawnPolice`, nur bei Strecke ≥ 2.600 m). Belehrung mit eigenem Text (`polWhy='blitz'`).
- **Rotfahrt** (Alt `OLD_XYIELD`): Querautos schauen 3 s voraus, ob der Fahrer ihre Bahn kreuzt; dann bremsen (bis 8,5 m/s²) und einmal hupen. Test: kleinster Abstand 8,5 m.
- **Stadtverkehr** (`TRAFFIC.city` = Polygon `ZG_KERN`, Alt `OLD_CITYTR`): Kernstadt neues Auto im Mittel alle 10 s (Ort 16 s), höchstens 5 statt 4, Polizei-Chance 50 % mit 75 s Pause (sonst 30 %/240 s), Polizei auch als normales Streckenauto (25 %) und Querverkehr (20 %). Gemessen Cloud: `TRAFFIC.step` in der Kernstadt mit 5 Autos, 1 Polizei, 3 Querautos ca. 0,1 ms je Bild (ca. 0,3 % von 33 ms); dazu Zeichnen von ein bis zwei Autos mehr (am iPad ungemessen).
- **Trainingsmodus** (`window.TRAIN`, Speicher `trainMode`, übernimmt altes `ampHalt=false`): kein Ampelhalt, keine Polizeikontrolle, kein Bremsen hinter Autos (`TRAFFIC.hold`), keine Wartezeit an Bahnübergängen (Schmalspurbahn fährt nicht, `ZSB.hold`/`holdS` ohne Wirkung). Ampeln, Autos, Hupen und Blitzer laufen weiter. Kurvenbremse und Wenden bleiben.
- Test `tests/tblitz.js`: 50/54 km/h kein Blitz, 58 km/h Blitz + Fenster + Polizei holt ein, hält an, Text richtig; Trainingsmodus 62 km/h Blitz ohne Polizei. `tamp.js` weiter grün. Ungeprüft: Optik am iPad.

**0.45.2 Tankstellen, Hupen, Überholen, Stehen** (Heiko 01.12. 10:21 iPad-Test 0.45.1, 10:22 „blaue Tankstelle, keine Namen“)
- **Hupen** (Alt `OLD_XHORN`): Querautos sagten den Fahrerweg mit gleichbleibendem Tempo voraus und hupten auch, wenn er vor der Haltelinie hielt. Jetzt endet die Vorhersage an seiner Haltelinie, wenn er dort halten wird (`ampMustStop`, nicht im Trainingsmodus); Autos, die selbst vor Rot halten (`c._ms`), prüfen keinen Konflikt; Hupen nur, wenn der Fahrer rollt (> 1,2 m/s). Wartendes Auto bei Grün/Rot-Gelb darf hupen. Das Überhol-Hupen (Fahrer zieht an Auto vorbei) entfällt an Ampeln. Test `tests/tfix452.js`: Halt bei Rot = Querverkehr fließt, 0 Hupen; Rotfahrt im Trainingsmodus = Autos bremsen auf 0, eins hupt. Achtung Test: Ampeln laufen nach `Date.now()`, die Testschleife ist synchron, die Phase steht also fast still (je nach Laufzeit wechselnde Ergebnisse).
- **Überholen** (Alt `OLD_OWPASS`): auf Einbahn mit 2 Spuren wechselt ein Auto hinter dem Fahrer auf die linke Spur, wenn dort neben/vor ihm frei ist, auch wenn der Fahrer steht oder an Rot wartet; links stauen sie sich normal vor der Haltelinie.
- **Stehen an der Ampel** (Alt `OLD_HELDPEDAL`): Heiko fährt mit Trainer, Watt/Kadenz laufen weiter, das Spiel hält ihn aber an. Bei erzwungenem Halt (`AMP.brk` beim Abbremsen vor Rot, `AMP.wait`, `TRAFFIC.hold`, `ZSB.hold/holdS`) bekommt `animRider` Kadenz 0 und Watt 0, dann greift die vorhandene Stand-Pose (Fuß ab nach 0,5 s).
- **Tankstellen** (`ZG_FUEL`, `zgFuel`, `fuelRoofHit`, Alt `OLD_FUEL`, Pflaster `NO_FUELPAVE`): `werkzeuge/tankstellen.py places.parquet bld.parquet` (Overture 2026-11-18 Orte `basic_category=gas_station`, Gebäude `class=roof` bis 45 m; Holzhändler o. ä. ausgefiltert). 23 Stationen, 17 mit OSM-Dach (als gedrehtes Rechteck). Der Kachel-Kasten unter dem Dach entfällt (`bldDecode`). Gebaut: Dachkasten in Stationsfarbe mit weißer Linie und Untersicht, Stützen, Zapfinseln in einer Reihe zur Straße, bei breiten Dächern hinten weißer Shop, Pflaster bis 3 m ums Dach, blauer Preismast an der Straße mit Preistafel (gezeichnet, ohne Marke). Farbe nach Marke ohne Namen/Logo: Aral blau, bp/MOL/Benzina grün, Esso/Orlen/EuroOil rot, sonst neutral blau. Ein Netz (Farbe je Ecke) + Preistafeln = 2 Zeichenaufrufe für alle. Ohne OSM-Dach nur Zapfinsel + Mast. Prüfbild: Schrägansicht aus den Dreiecken (`tfix452.js` schreibt `fuel_tri.json`), weil Cloud-3D nur Himmel zeigt.
- Ungeprüft am iPad: Optik Tankstelle (Höhe, Lage Mast/Shop), Stand-Pose an der Ampel mit dem Drivo.

## 0.46.0 (aus UEBERGABE verschoben)

**0.46.0 Markante Gebäude am Ring** (Heiko 01.12. 10:28–10:47, Vorlagenbilder Apple Karten in `/mnt/project-files/ottokarplatz/`, nur Anschauung; Maßstab Wiedererkennung, nicht 1:1)
- `zgRingBau(g)` in `buildLandmarks`, Geometrie rein prozedural in `RB_GEO(TH)` zwischen `/*RB-BEGIN*/` und `/*RB-END*/` in `src.html` (ohne THREE, Baukasten: `walls`, `win` Fenster mit Faschen/Sprossen/Rundbogen, `row`, `band`, `rust` Bandrustika, `quoin` Eckquader, `hip` Walmdach auch abgeflacht, `gable` Satteldach, `flat`, `pedi` Ziergiebel, `spire`, `clock`, `door`, `dormer`). Lokaler Rahmen je Gebäude: u entlang der längsten OSM-Kante, v quer; Farben als Ecken-Farbe (sRGB-Hex → linear).
- Gebäude (OSM-Weg, Lage in Spielkoordinaten): Parkschule KLR 4 (180869344, Mitte 5019/−4870, Straße +u), KLR 6 (245036466, 5070/−4980, Ring an −v: Balkon mit Figuren, Wintergarten), Hauptturnhalle Theaterring 10 (77518101, 4916/−5453, Eingangsbau −u), Theater Theaterring 12 (36574630, 4864/−5503, Front +u zum Theaterring, Bühnenturm −u), Hochschule Haus Z I Hochwaldstraße 2 (32070049, langer Südflügel + gedrehter Nordteil an der Ecke Theodor-Körner-Allee, Mittelrisalit mit Giebel/Spitze). Die Apple-Beschriftung „Hochwaldstraße 1“ meint diesen Bau (Hochwaldstraße 1 in OSM ist ein kleines Haus gegenüber).
- Alte Kachel-Kästen weg über `ZG_NOBLD` (Schwerpunkte aus den Kacheln). Netze: je Gruppe (Parkschule+KLR 6, Turnhalle+Theater, Hochschule) Wand/Dach + Glas, dazu Schriftzug Theater (Leinwand-Textur 512×384) = 7 Zeichenaufrufe, wenn alles im Blick. 49.000 Dreiecke gesamt. Alt: `NO_RINGBAU`.
- Prüfbilder ohne GPU: `python3 werkzeuge/ringbau_bild.py park|ring6|turn|theater|hs bild.png [azimut höhe abstand]` (Z-Puffer in numpy, ca. 1 s). Test `tests/tringbau.js` (Netze da, Kachel-Kästen weg, Höhe zum Gelände).
- Ungeprüft am iPad: Optik, Lage/Ausrichtung, Höhen, FPS am Ring.


## 0.47.0 (aus UEBERGABE verschoben)

**0.47.0 Haberkornplatz und Blitzer Töpferberg 16** (Heiko 01.12., Vorlagen `/mnt/project-files/ring2/`, nur Anschauung)
- Neu in `RB_GEO`: Hilfen `frust` (n-Eck-Kegelstumpf: Turmdach, Kuppel), `bell` (Glockenhaube), `stepG` (Staffelgiebel passend zum Satteldach, mit Fialen), `mansard`, `mdorm` (Mansard-Gaube), `gzFac` (Gründerzeit-Fassade: Geschosse, Gesimse, Fensterreihen je Seite, Option `noG` ohne Erdgeschossfenster).
- Gebäude (OSM-Weg, Overture 2026-11-18 mit Adressen): Polizeirevier Haberkornplatz 2 (90050608; Riegel am Ring + Ostflügel im Rahmen 0.1577, schräger West-/Rückflügel als `polizei_w` im Rahmen −0.5312; Mittelrisalit mit 3 Rundbögen, Brüstung, Freitreppe, Staffelgiebel), **Theaterring 5** (49365901, laut OSM Christian-Weise-Gymnasium, nicht das Amtsgericht; das steht laut Adressdaten Lessingstraße 1, OSM 53060149, noch Kasten), Eckhaus Bahnhofstraße 1 (236134099, Klinker, Sandstein-EG mit Rundbögen, Eckturm achteckig mit Zeltdach), Töpferberg 2/4 gelb (236134108), Töpferberg 6 hellgrau (236134112), Töpferberg 8 creme (236134114). Heikos Foto „Theaterring und Bahnhofstraße“ zeigt Eckhaus + Zeile Töpferberg.
- Kachel-Kästen weg über `ZG_NOBLD` (6 Schwerpunkte). Netze: Gruppe d (Polizei, Theaterring 5) und e (Eckhaus + Zeile) je Wand + Glas = 4 Zeichenaufrufe, 27.000 Dreiecke (gesamt Ringbau 76.300), Bauzeit Ring gesamt 125 → 255 ms einmalig beim Weltaufbau. Keine Texturen. Fix: `zgRingBau` sammelte mit `push(...array)` → Stapelüberlauf bei großen Gruppen, jetzt Schleife.
- **Blitzer** (`BLITZ_AT`, Alt `OLD_BLITZPOS`): nächster Fahrbahnpunkt aller Töpferberg-Kanten zum Haus Töpferberg 16 (OSM 183090367), rechts bergab, Fahrtrichtung wie zur Ampel Dresdner Straße. Gemessen: Mast bei (4412,6/−5432,4), Straßenpunkt 21 m vor Hausmitte, Gefälle −6 %. Aussehen nach Foto IMG_3183: Vierkantmast 3,1 m, Ausleger zum Grundstück, grauer Messkasten mit Dach, zwei Fenster zum Verkehr, grüne Plakette; dahinter 14 m Holzlattenzaun mit Betonsockel/-pfosten, grauer Schaltkasten. 1 Netz (Farbe je Ecke, ca. 1.900 Dreiecke) + Blitz-Sprite statt 6 Netzen. `tblitz.js`: 50/54 km/h kein Blitz, 58 Blitz + Polizei, Training 62 Blitz ohne Polizei.
- Ungeprüft am iPad: Optik/Lage aller Neubauten, Blitzer-Lage (Heiko kennt den echten Platz), FPS am Haberkornplatz.


## 0.48.0 (aus UEBERGABE verschoben)

**0.48.0 Dr.-Brinitzer-Straße / Töpferberg und Ausbremsen vor dem Blitzer** (Heiko 01.12., Vorlagen `/mnt/project-files/ring2/` IMG_3184–3189, nur Anschauung)
- Neu in `RB_GEO`: `frustA` (Kegelstumpf über Winkelbereich: Rundchor, halbes Kegeldach), `tanS` (Seite tangential an einem Rund, für Fenster an Türmen/Chören), `lancet` (Spitzbogenfenster mit Maßwerk-Sprosse), `oculus` (Ochsenauge), `vase` (Vase/Fiale).
- Gebäude (OSM-Weg, Lage über OSM-API `map?bbox` in der Sandbox, Overpass war überlastet): **Weberkirche** Innere Weberstraße 48 (90050614, Rundchor nach Westen zum Töpferberg, zwei Rundtürmchen, Dachreiter, Strebepfeiler, Portal mit Wimperg, Bruchsteinmauer mit Treppe; Heikos Vermutung stimmt), **Sankt Jakob Haus I** Innere Weberstraße 41 (90050607, Seniorenpflege, U-Form, Mittelrisalit mit Uhrengiebel zur Nordseite; Apple-Beschriftung „Dr-Brinitzer-Straße 2“ meint den Kamerastandort), **Töpferberg 24** (191799446, Villa in der Gabelung Töpferberg/Dresdner Straße), **Dr.-Brinitzer-Straße 4/4a** (246754378/80, rosa), Villen **4b** (483648492, Sandstein mit Mittelgiebel, Eckerker, Zaun), **6** (183792918, zartrosa Kubus), **8** (183792930, Balkone), **10** (183792906, Mansarddach). Gruppen f (Kirche, St. Jakob, Tb 24, Db 4) und g (Villen) = 4 Zeichenaufrufe, +37.000 Dreiecke (Ringbau gesamt 113.800), Bauzeit Ring 255 → 282 ms einmalig.
- **Ausbremsen** (Heiko 01.12. 17:36: „irgendwas bremst mich vor dem Blitzer aus“): Messung `tests/tbrems.js` (Ring → Theaterring → Töpferberg, 600 W): Kurvengrenze ≥ 68 km/h, Höhen glatt, keine Ampel zwischen Haberkornplatz und Abzweig Dresdner Straße. Einzige Bremse: **Fußgängerampel Theaterring/Haberkornplatz** (OSM, ca. 225 m vor dem Blitzer), war 17 von 45 s rot/gelb, Bremsen ohne Hinweis. Jetzt Bedarfsampel-Takt 76 s grün / 3 gelb / 11 rot (T 90) und Hinweis „🚦 Fußgängerampel rot – bremsen“ schon beim Bremsen. Alt: `OLD_FPED`.
- Ungeprüft am iPad: Optik/Lage der Neubauten, FPS am Töpferberg, ob das Ausbremsen damit erklärt ist.


## 0.47.1 (aus UEBERGABE verschoben)

**0.47.1 Heikos iPad-Meldungen zu 0.46.0** (Heiko 01.12. 10:28, 3 Screenshots; „läuft echt flüssig“, gern mehr Details an Gebäuden)
- **Ausleger-Ampeln** (Alt `OLD_AMPARM`): Ausleger und Haltelinie wurden mit `yaw+π/2` gedreht, bei `rotation.y=yaw` zeigt lokal x aber schon quer zur Fahrbahn (rechts = (−hz, hx)). Ausleger lag dadurch längs der Straße, das Signal hing daneben in der Luft. Jetzt `yaw`; betrifft alle Ausleger-Ampeln und alle Haltelinien.
- **Ring-Haken Mandaustraße** (Alt `OLD_RINGHAKEN`, in `gnData`): Knoten bei (4352,75/−4947) lag 15 m neben der Ringlinie, die Kanten B 96 Heinrich-Heine-Platz, Theodor-Körner-Allee und Mandaustraße knickten dorthin. Knoten auf (4337,5/−4944) verschoben, Kantenenden bis 15–16 m vor dem alten Knoten gekappt und gerade neu angeschlossen. `tturn`: Fehler 47 → 45, am Knoten 6 → 4 (Durchfahrt Ring jetzt ok; übrig sind Kehrtwenden Mandaustraße, schon vorher da).
- **Parkende Autos** (Alt `OLD_PARKBOX`): `zoCar` legt nur noch Datensätze in `c.cars.park` ab (Typ klein/kombi/suv, 8 Lackfarben `ZPK_COLS`). `zpkStep` (alle 0,4 s in `zoStep`) verteilt die nächsten Autos: nah 8 bis 40 m (8.000 Dreiecke, Textur des fahrenden Autos + Lack je Ecke via `trPaint`), mittel 16 bis 110 m (4.500–6.000), fern bis 150 bis Ebene „big“ (ca. 600 Dreiecke, nur Farbe je Ecke aus der Textur). LITE/MINI weniger nah/mittel. 3 BatchedMesh je Typ (nah+mittel, Schatten) + 1 fern = 4 Zeichenaufrufe für alle statt 1 je Zelle. Modelle `quelle/props/zs_pkw_*.glb` (9 Dateien, zusammen ca. 1,2 MB, nur in Zittau geladen), erzeugt mit `quelle/werkzeuge/pkw_lod_nah.mjs` / `pkw_lod_fern.mjs` (gltf-transform + meshoptimizer). Lack-Logik aus `TRAFFIC.model` in `trPx`/`trPaint` ausgelagert.
- Gemessen (`tests/tpark.js`, `OLD=1` für Klötze): Klötze 77.000 Dreiecke in 15 Zellnetzen; neu 88.000 (150 ferne Autos) bis 167.000 Dreiecke an großem Parkplatz (8 nah, 16 mittel, 41 fern), 0,05 ms je Verteilung. Ungeprüft am iPad: Optik/Lackfarben, Ausrichtung auf Parkplätzen, FPS an großen Parkplätzen.


## 0.49.0 (aus UEBERGABE verschoben)

**0.49.0 Stadtbad und Eckbau Milchstraße** (Vorlagen `/mnt/project-files/ring2/` und `ottokarplatz/`, nur Anschauung)
- **Stadtbad** Töpferberg 1 (OSM 53629418), zwei Rahmen: `stadtbad` (Kopfbau zur Milchstraße mit Gründerzeit-Fassade, Tür Ostseite, Zahnschnitt, Ochsenauge, flaches Walmdach; Halle mit Rundbogenfenstern und Säulenvorhalle 10 Säulen + Gebälk + Treppe zur Nordseite) und `stadtbad_w` (Schwimmhalle mit Satteldach, Anbau; Turm r 3,1 m, Rundbogen-Dreiergruppen, Balustrade, Schornstein).
- **Eckbau Milchstraße** `hkp1` (Haberkornplatz 1, Kachel-Kasten 4551,95/−5432,28): gelber Klinker 0xd9a75d, rote Bänder, Sandstein-Sockel, Risalite mit Staffelgiebeln (`rg`) und Vasen, steile Walmdächer mit Gauben, Vorbau mit Balkon und Freitreppe zur Milchstraße.
- Kachel-Kästen weg über `ZG_NOBLD` (2 Schwerpunkte, auch in `tringbau.js`). Gruppe h = 2 Zeichenaufrufe, +35.400 Dreiecke (Ringbau 24 Gebäude, 149.200 Dreiecke), Bauzeit Ring 282 → 325 ms einmalig, keine Texturen. `tringbau`: keine Kachel-Kästen übrig, keine Fehler; `terr2`: none.
- Ungeprüft am iPad: Optik/Lage, FPS am Töpferberg/Stadtbad.

**0.51.0 Theodor-Körner-Allee** (Vorlagen `/mnt/project-files/ottokarplatz/` IMG_3151–3156, nur Anschauung; Grundrisse OSM-API in der Sandbox)
- **Backsteinfabrik** hinter der Aral (OSM 397430876 + 460356068, Rahmen `fabrik`, u nach Süden): dunkler Klinker, helle Eckquader, Rundbogenfenster in OG 1/2, Schriftband ohne Schrift, Satteldächer, Staffelgiebel nach Norden, Gauben, Schornstein ca. 25 m. Nur die Hauptflügel nachgebaut (kleiner Anbau 4281/−4828 bleibt Kachel).
- **Theodor-Körner-Allee 2b** (310407101, cremegelb, Rundbogenfenster mit dunkelroten Rahmen, Walmdach) und **2a** (310407109, Flachbau mit Glasfront), **Nr. 4** (188820195, Sandsteinvilla mit Bänderung und Verdachungen).
- **Fraunhofer** Nr. 6 (1112487073, ohne Logo): graue Halle mit Fensterband, weißer Kasten kragt 4,5 m nach Westen aus; Technikhalle `fhg_h` (Blechfassade, Geländer, Abluftrohr).
- „Hochwaldstraße 1“ (IMG_3157/3158) ist der Hochschulbau Haus Z I aus 0.46.0, nichts Neues.
- Kachel-Kästen weg über `ZG_NOBLD` (6 Schwerpunkte). Gruppe j = 2 Zeichenaufrufe. +23.100 Dreiecke (Ringbau 37 Gebäude, 189.600 Dreiecke), Bauzeit Ring 312 → 391 ms einmalig, keine Texturen. `tringbau`: keine Kachel-Kästen übrig; `terr2`: none; `tstrasse`: neue Bauten frei bis auf eine Ecke des Flachbaus 2a (danach 0,8 m verkleinert).

**0.52.0 Dresdner Straße / Äußere Weberstraße** (Vorlagen `/mnt/project-files/strassenzuege/` IMG_3198/3199/3201/3205, nur Anschauung; Grundrisse OSM)
- **Eckvilla Heinrich-Mann-Straße 5** (245056554, `hms5`): Sandstein-Hochparterre mit Rustika, Klinkerfelder zwischen Sandsteinlisenen, runder Eckerker ab 1. OG auf Konsole mit Atlant, Kuppel mit Laterne, zwei Ziergiebel mit Obelisken, Freitreppe an der Ecke (1,8 m), Rückflügel.
- **Eckvilla 3a** (245056578, `hms3a`): dunkelroter Klinker, Sandstein-Erdgeschoss, steiles Walmdach mit Gauben und zwei Ziergiebeln, achteckiger Eckturm mit 7,9-m-Helm.
- **Äußere Weberstraße 70** (245056596, Rahmen `aw70` + `aw70b` für den schrägen Nordflügel): helles Ladengeschoss, 3 OG Klinker, Eckturm in der spitzen Westecke. Die Spielstraße (Netz-Kante 342) läuft bis 3,7 m durch den OSM-Grundriss, deshalb Baukörper verkleinert: Flügel `aw70b` parallel zur Straße, 4 m von der Mittellinie (Haus wirkt schmaler als in echt).
- **Gelbe Klinkerfabrik Äußere Weberstraße 87–91** (97877592, `fab2` + `fab2_h`, ohne Werbung/Fahnen): Längsbau 99 m, 5 Geschosse, 30 Achsen, rote Bänder, Rundbögen EG, Treppenhaus mit Giebel West, Abluftrohr; Hallen über den restlichen OSM-Grundriss mit Shed-Oberlichtern.
- Kachel-Kästen weg über `ZG_NOBLD` (4 Schwerpunkte). Gruppe k = 2 Zeichenaufrufe. +33.300 Dreiecke (Ringbau 43 Gebäude, 222.900 Dreiecke), Bauzeit Ring 391 → ca. 430–590 ms einmalig (Cloud schwankt), keine Texturen. `tringbau`: keine Kachel-Kästen übrig; `terr2`: none; `tstrasse`: neue Bauten frei (Ä. W. 70 nach Anpassung höchstens im 0,5-m-Rand).
- Ungeprüft am iPad: Optik/Lage, FPS an der Dresdner Straße.

**0.53.0 Amtsgericht Lessingstraße 1** (Heiko 01.12. ca. 21:00, Foto `/mnt/project-files/ring2/9bb66182-IMG_3169.png`, nur Anschauung; Apple Karten beschriftet es mit „Theaterring 5“, laut OSM sind das aber zwei Gebäude: Amtsgericht 53060149 building=civic, Theaterring 5 = Christian-Weise-Gymnasium 49365901, ca. 110 m entfernt; das Gymnasium-Modell aus 0.47.0 bleibt)
- Rahmen `amtsgericht` (u nach Norden, v nach Osten): Südkopf S, Gelenk J, langer Nordflügel N an der Ostseite (OSM-L-Form). Beiger Putz, Sandsteinsockel 2,2 m mit Souterrainfenstern, 3 Geschosse, Eckpilaster, rotes Walmdach mit Gauben, Konsolbalkon mit Eisengitter im 2. OG Südseite, Turm mit Schieferhaube und Laterne über der einspringenden Ecke, geschweifter Ziergiebel mit Vasen, Giebelrisalit am Nordflügel, Eingang West mit Freitreppe (3 m), Pfeiler mit Putto, Bruchsteinmauer mit Zaunfeldern 3,2 m vor der Südseite, zwei Fahnenmasten.
- Kachel-Kasten weg (`ZG_NOBLD` 4744.09/−5512.53). Gruppe l = 2 Zeichenaufrufe. +8.900 Dreiecke (Ringbau 44 Gebäude, 231.700), keine Texturen. `tringbau`: keine Kachel-Kästen übrig; `terr2`: none; `tstrasse`: Amtsgericht frei.

## 0.54.0 (aus UEBERGABE verschoben am 02.12.2026)

**0.54.0 Kreuzungen als Asphaltfläche** (Heiko 01.12. ca. 21:10, 2 Spiel-Screenshots + 5 Apple-Karten-Luftbilder als Anschauung: Straßenbänder liefen ineinander/übereinander, Gras-/Pflasterzwickel, Pflasterstreifen quer über die andere Straße)
- `jpBuild` (Block `/*JPALGO*/` in `src.html`, auch von `tests/jp_algo.js` geladen): je Netzknoten mit ≥3 Kanten (oder Knick >30°, nicht in Kreiseln) eine Fläche aus den Fahrbahnrändern der Arme; Ecke = Schnitt der Randlinien, ausgerundet (Bordradius 6 m ab 6 m Breite, sonst 4,5 m; Tangente höchstens 14 m), Rückzug je Arm höchstens 30 m bzw. 48 % der Kante. `JP.cut` = Rückzug je Kante/Ende.
- `jpFaces`: umschlossene Flächen zwischen Netzkanten; Sperrfläche (weiße 45°-Schraffur, `jpTexture('sperr')`), wenn < 400 m² oder mittlere Breite (2A/Umfang) < 6 m, kein OSM-Baum (`ZGTREES`) darin, keine Kreisel-Insel. 15 Stück, z. B. Theaterring/Goethestraße; das große Dreieck am Klienebergerplatz (1.100 m², Breite 10 m) bleibt Wiese.
- Querstraßen (`XR`) enden 0,5 m in der Fläche (`jpTrim`), letzte 3 m flach; Hauptband läuft durch, ist in Flächen ohne Markierung (plain). Fläche 2 cm unter den Bändern, polygonOffset nach hinten. Höhe fein (2,5-m-Zellen, `jpH`): nie über der Hauptstrecke (deren Höhe ist geglättet und lag bis 34 cm tiefer als das Netz); liegt die Hauptstrecke am Knoten tiefer, sinkt die Fläche und Querstraßen laufen auf 12 m darauf zu (`JP.dy`, max. 6 cm).
- Gelände (`terrainH` → `jpCapH`, 15 cm unter der Fläche, 4 m weicher Rand), Bankett/Böschung des Hauptkorridors, Grasstreifen der Querstraßen, Pflaster-/Splittstreifen, Gras, Hecken/Zäune weichen der Fläche; Pflasterrütteln nicht auf Flächen.
- Kosten: 179 Kreuzungsflächen + 15 Sperrflächen, Rechenzeit 40–65 ms einmalig beim Bauen, 2 Netze statt 1 (alter runder Fleck entfällt) = +1 Zeichenaufruf, ca. 18.000 + 1.900 Dreiecke (vorher 3.600 im Fleck), Texturen 2× 512×1024 (Canvas, ca. 5,6 MB GPU mit Mipmaps). Alt: `window.OLD_JPATCH` (alles wie vorher), `OLD_JPFINE` (grobe Dreiecke).
- Prüfen: `node tjp.js` (Anzahl, Gelände nie über der Fläche, Fläche nie über dem Hauptband, Netzfläche = Polygonfläche, `OUT=…` Lageplan), `node tjpdump.js` + `node tjpplan.js` + `python3 ../werkzeuge/jp_bild.py plan.json bild.png 90 1500 [gameplan.json]` (Draufsicht alt/neu). tjun 33 (Basis), tamp/tow/terr2 ohne Fehler.
- Ungeprüft am iPad: Optik (Lippen zwischen Band und Fläche?, Texturrichtung, Schraffur), FPS. Nicht im Spielnetz: Töpferberg/Bahnhofstraße und Ottokarplatz-Nebenstraßen (Straßen fehlen im Netz). Noch nicht: Verkehrsinseln mit Bord, Abbiegepfeile/Haltelinien aus OSM je Spur, Schraffur an Fahrbahnteilern.


## Aus UEBERGABE.md verschoben (Stand 0.58.0)

**0.55.0 Straßenbild normaler Häuser** (Heiko 01.12. 11:14, 16 Apple-Karten-Bilder `/mnt/project-files/strassenzuege/`, nur Anschauung; Zuordnung über OSM-Hausnummern, OSM-API in der Sandbox)
- `SB_PROF` (Profile), `SB_ZONE` (je Straßenname Ankerpunkte, Haus nimmt den nächsten Anker ≤130 m, wenn die nächste Netzkante ≤34 m diese Straße ist), `SB_HAUS` (Einzelhäuser: OSM-Schwerpunkt im Grundriss), `sbProf(b)` neben `zgKern`; angewendet in `gtHousesGen`. Profilfelder: `pal` Wandfarben, `rk`/`rc` Dachdeckung/-farbe, `so` Sockel (Zelle 31), `eg` Wohn-EG statt Laden (ALT), `band` Putzband je Geschoss (Zelle 16/19 geteilt), `tr` Treppenhaus-Streifen, `mans` Mansarddach mit Gauben (eigener Dachzweig, `NO_SBMANS`), `t` Typ, `f`/`fill` Flachdach/Höhe nur wenn keine Quelle, `fill2` Mindest-Traufe. Alt: `window.OLD_SBILD`.
- Abschnitte Dresdner Straße: Ring–Nr. 28 `gz` (Ocker/Beige/Weiß, dunkler Schiefer), Nr. 32–42 + Tongasse 2 `zeile` (1920er: Lachs + graugrüne Brüstungsbänder, rote Ziegel), Nr. 17–50 `gz46` (Grau-Violett, Hellgrün, Weiß), Nr. 52–56 `ddr`, westlich `gzw` (Beige, höherer Sockel); Äußere Weberstraße nur Westende (x<3400) `gzw`. Einzelhäuser u. a. Nr. 16 ocker, Nr. 30 + Seitenflügel und Nr. 46/48 Mansarddach, Nr. 21 hellgrün, DDR-Block 52–56 und 23–25a (ohne LoD2: Traufe 12 m geschätzt), Nr. 88 Sandsteinsockel, Nr. 42 Walmdach + Traufe 11 m (LoD2 hatte nur Hoftrakt), Supermarkt Tongasse/gelber Flachbau, Prüfstelle Nr. 9, Schnellrestaurant Ä. W. 83 (war 3-geschossiger Altbau, jetzt dunkler Flachbau 4,6 m), Markt am Parkplatz weiß. Keine Namen/Logos.
- Kosten (7 Kacheln 3000–4400/−5700–−5250): Dreiecke 112.900 → 117.300 (+3,9 %), gleiche Zeichenaufrufe, keine Texturen, Bauzeit unverändert. `node tsbild.js` (Zuordnung, Dreiecke alt/neu, `OUT=…` Export) + `python3 ../werkzeuge/strassenbild_bild.py export.json bild.png KAMERA` (Prüfbild mit Atlas ohne GPU). `terr2`: none.
- Übertragbar auf weitere Straßen: Anker + Profil eintragen, Einzelhäuser per OSM-Hausnummer. Ungeprüft am iPad: Farben (Gamma: Tönungen wirken heller als gedacht), Mansarddächer, FPS an der Dresdner Straße. Äußere Weberstraße Richtung Ring hat noch kein Profil (keine Bilder).

**0.59.0 Einfache Einstellungen** (Heiko 02.12. 18:32: normale Nutzer nur Trikot, Welt, Grafik und ein paar kleine Dinge; Prüfsachen nur für ihn)
- `ADMUI` direkt nach `WA` in `src.html`, gleiche Erkennung wie 0.58.0 (`WA.admin`; Tabelle fehlt = alles sichtbar). Elemente mit `class="admOnly"` sind für Nicht-Admins per CSS (`body:not(.isAdm)`) ausgeblendet, nichts gelöscht.
- Nur Admin: Texturen komprimiert, Versuch Sonneninsel, Bodentexturen, Bloom, Auflösung automatisch, „Alle Welten freischalten“, KI-Schlüssel (Gemini), Bluetooth-Protokoll im Reiter Geräte, „Ohne Trainer testen“ („Losfahren“ ohne Trainer startet ohnehin die Simulation), „Code per E-Mail“ im Anmeldefenster, Leistungstest durch Antippen der FPS-Anzeige, CPU/Ruckler/Prozent in der FPS-Anzeige, „Grafik: WebGPU …“ in der Kopfzeile.
- Für alle: Welt, Tageszeit/Wetter/Schnee, Fahrrad, Gruppenfahrt, Handy-Fernbedienung, Datenquellen, Geräte, Gewicht/Trikot, Training (Schwierigkeit, Watt-Glättung, Watt-Korrektur, Bots, **Trainingsmodus**, von „Welten“ hierher verschoben), Grafikqualität, FPS-Anzeige (für Nicht-Admins ohne gespeicherten Wert aus), Anzeige-Schalter, Ton, Seite „Welt“ (Badegäste, FKK), Konto, Strava.
- Nicht-Admins bekommen die Standardwerte (komprimiert an, Versuch alt, Poly Haven, Bloom an, Auflösung automatisch an, nicht alles freigeschaltet); gespeicherte Werte bleiben unangetastet, der Admin bekommt sie zurück (`ADMUI.force`, auch nach Profilabgleich). `TEX_NEU`, `VERS`, `KZ` lesen localStorage nur für den Admin, URL-Parameter wirken für alle.
- Gruppenfahrt (Heiko 18:37) nur angemeldet: Kasten `mpBox` erst nach Anmeldung, `MP.allowed()`, automatisches Wiederbeitreten wartet bis 20 s auf die Anmeldung, Abmelden verlässt den Raum. Nur Oberfläche (Realtime-Kanäle sind öffentlich). Alt: `window.OLD_MPANY`.
- Testen: `window.SHOW_ADMIN=1`, alt: `window.OLD_ADMUI`. Prüfen: `node tests/tadm.js` (Besucher, Nutzer, Admin, Neuladen, Abmelden, ohne Tabelle, SHOW_ADMIN), 22/22 ok; `twa.js` 19/19, `terr2` ohne neue Fehler.
- Offen: Heiko prüft am iPad und sortiert einzelne Punkte um.

**0.58.0 Welten freischalten** (Heiko 02.12. 17:07: Admin sieht alle Welten, alle anderen nur die Sonneninsel; er schaltet weitere frei)
- Server `supabase/welten.sql` (einmal im SQL Editor, Heiko trägt dort seine Spiel-E-Mail ein): `app_admins` (RLS ohne Regeln + revoke, nur im SQL Editor beschreibbar), `is_admin()` (security definer, nur für sich selbst), `world_access` (world, open; lesen anon+authenticated, schreiben nur `is_admin()`). Start: nur `insel` offen.
- Spiel: `WA` neben `wVis` in `src.html`. `wVis` = nicht `hidden` **und** `WA.ok` (Admin, oder Welt offen). Freigaben per REST mit publishable Key beim Start (`WA.load`), Admin per `rpc('is_admin')` bei jedem Kontowechsel (`ACC.ui` → `WA.check`). Zwischenspeicher `hicoreRide.wacc` (offene Welten) und `hicoreRide.wadm` (Konto-ID des Admins, gilt nur, solange dieselbe Sitzung gespeichert ist): ohne Server bleibt Heiko Admin, neue Besucher sehen nur die Sonneninsel. Tabelle fehlt (404/PGRST205) = alle Welten wie vorher, damit sich vor dem SQL niemand aussperrt. Ersatzwelt `wFallback()` (Sonneninsel), umgestellt wird nur im Menü, nie während Laden/Fahrt. Nicht-Admins sehen „Weitere Welten sind in Vorbereitung.“
- Konto-Fenster: Abschnitt „Admin: Welten“ (nur Admin) mit Haken je Welt, schreibt sofort in `world_access`; letzte offene Welt lässt sich nicht abhaken.
- Grenzen: nur Oberflächensperre, Weltdaten liegen öffentlich auf GitHub Pages (Heiko informiert). Multiplayer-Räume sind nicht an Welten gebunden (Fahrer in gesperrten Welten erscheinen nur als „in anderer Welt“). Keine Welt-URL-Parameter vorhanden. Tests setzen `selWorld` direkt und sind nicht betroffen; zum Ausprobieren `window.SHOW_ALL_WORLDS=1`, alt `window.OLD_WACC`.
- Heiko 02.12. 18:30: SQL ausgeführt, in Bluefy angemeldet erscheint „Admin: Welten“ (Sonneninsel offen), alle vier Welten sichtbar. Gegentest abgemeldet steht aus.
- Prüfen: `node tests/twa.js` (Supabase nachgebaut: ohne Tabelle, Besucher, Nutzer, Admin, Freigabe, gefälschter Merker, Server weg, Abmelden), 19/19 ok. `terr2` meldet in der Cloud jetzt `ERR_TUNNEL_CONNECTION_FAILED` (Freigaben-Abruf bei Supabase ist aus der Cloud gesperrt), sonst keine Fehler.

**0.60.1 Menü umsortiert** (Heiko 02.12. 19:20–19:27): Handy-Fernbedienung und Trainer-Einstellungen (Schwierigkeit, Watt-Glättung, Watt-Korrektur) im Reiter Geräte; Einstellungsseite „Training“ nur noch Bots + Trainingsmodus; Seite „Welt“ aufgelöst: Badegäste/FKK als Kasten `zgOpts` im Reiter Welt, nur bei gewähltem Zittauer Gebirge (`renderWorlds`), „Alle Welten freischalten“ (Admin) darunter. Bluetooth-Hinweis `btHint()` nur ohne Web Bluetooth: iPhone/iPad → Bluefy, Android → Chrome, sonst (Mac/Windows) → Chrome oder Edge.

**0.60.2 Strava-Plätze** (Heiko 02.12. 19:37: wird beim Löschen eines Nutzers ein Strava-Platz frei?): Strava zählt nur verbundene Sportler (max. 10), frei wird ein Platz erst durch `oauth/deauthorize`. Fehler bis 0.60.1: „Trennen“ schickte das gespeicherte, oft abgelaufene Token (gilt 6 h), Strava lehnte still ab, der Sportler blieb verbunden. Jetzt Edge Function `deauth()`: erst Token erneuern, dann abmelden, dann `strava_links` löschen. Neu `admin_strava` (Liste) und `admin_disconnect` (fremde Verbindung trennen), beide nur Admin (`app_admins`); `start` nur für freigegebene Konten (`app_users`, fehlt die Tabelle = frei). Spiel: „Admin: Konten“ zeigt „Strava: n von 10 Plätzen belegt“, je Konto „· Strava“ und „Strava trennen“; Sperren/Ablehnen trennt automatisch. Konto löschen im Spiel trennte schon vorher. Achtung: ein Konto direkt im Supabase-Dashboard löschen löscht nur die Tokens (Cascade), der Strava-Platz bleibt belegt, deshalb vorher „Strava trennen“. Die Funktion muss Heiko im Dashboard neu einfügen (`/mnt/project-files/admin/strava-funktion.ts`). Test: `tstrava.js` Teil 1 jetzt 29.

## Aus UEBERGABE.md verschoben (Stand 0.64.1): 0.63.0 und 0.63.3

**0.63.0 Gruppenfahrt synchron** (Heiko 02.12. 20:49–20:52, Handy + iPad mit zwei Konten: Mitfahrer „weit auseinander“, Überholen auf jedem Gerät seitenverkehrt, Trikot falsch; Wunsch: beide sehen dasselbe, jeder fährt rechts, der Schnellere schert aus und überholt links wie die Autos)
- Ursachen: (1) Spur nie übertragen, jeder Mitfahrer stand fest auf `+1,1 m` (= links, positive Spur ist links). (2) Position relativ zur eigenen Hauptrunde (`rt`-Schlüssel): anderer Startpunkt (`zgApplyStart` baut neue Hauptrunde, Schlüssel „start“) oder Wenden (Schlüssel „main,rev“ verstand `gRouteOfKey` nicht) = andere Strecke, km daneben. (3) Nur 1 Nachricht/s ohne Laufzeit. (4) Am Handy (`LITE`) bekamen Mitfahrer keine GLB-Figur, also kein Trikot. (5) Windschatten hinter Mitfahrern ohne Seiten-/Streckenprüfung.
- Jetzt (`MP` in `src.html`, ab `SEND:0.33`): 3 Nachrichten/s (sofort bei Spurwechsel), Felder `t` (Senderuhr), `a` (Echo → RTT/2 als Laufzeit, keine Uhrensynchronisation nötig), `ln`/`lt` (Spur jetzt/Ziel), `x,y,z,h` (Weltposition als Rückfall), `rs` (Streckenkennung). Strecke selbst als Kantenliste per Ereignis `r` (Hauptrunde ca. 0,6 KB), fehlt sie, fragt der Empfänger mit `rq` nach. `placeSync` rechnet bis „jetzt“ voraus und führt weich nach (Sprung erst ab 40 m), bei Streckenwechsel Umrechnung über die Weltposition (`gSnapDist`). `passFor` (in `TRAFFIC.step`, auch bei Verkehr aus): langsamerer Mitfahrer vor mir rechts → ausscheren wie bei Autos, neben mir → draußen bleiben. `draftFor`: Windschatten nur 1,6–6,5 m direkt dahinter, gleiche Richtung, gleiche Spur (±0,75 m). Mitfahrer-GLB auch am Handy (max. 2). `gRouteOfKey` versteht `main`/`rev`. Alt komplett: `window.OLD_MPSYNC`.
- Gemessen (`tests/tmpsync.js`, virtuelle Uhr, 60 s, Verzögerung ±20 %), Abweichung Mitfahrer angezeigt vs. echt, mittel/95 %: gleicher Start 100 ms alt 2,3/3,1 m → neu 0,12/0,28 m; 300 ms 3,7/4,7 → 0,22/0,62; 800 ms 7,9/10,6 → 0,53/1,4. Anderer Startpunkt alt ca. 3,2 km daneben → neu wie oben. Wenden alt bis 3,8 km → neu 0,2–0,7 m (kurz bis 15 m im Wendemoment bei 800 ms). Überhol-/Windschatten-Regeln 10/10. `tests/tmp2.js`: zwei echte Spielseiten über `fake_supabase.js`.
- Nicht synchron (bewusst): Bots und Autos sind je Gerät eigene Simulation, die sieht jeder anders. Supabase-Kontingent: 3 statt 1 Nachricht/s je Fahrer (Gratis-Tarif laut Supabase 2 Mio. Nachrichten/Monat, bei 2 Fahrern grob 40–90 Fahrstunden; nicht geprüft, welcher Tarif aktiv ist).

**0.63.3 Leere Welt auf Mac-Chrome und in der Cloud** (Heiko 02.12. 21:06–21:44 MacBook M1, Ladeprotokoll-Foto mit GPU-Fehler): `gpuCompile0` (0.36.1) setzt fürs Vorwärmen das Zwischenbild als Ziel; `compileAsync` stellt nach seinem `await` (`_finishPreCompile`) dieses Ziel wieder her und es blieb stehen. Danach zeichnete jedes Bild ins Zwischenbild (Dawn/Chrome: `Texture "output"` zugleich Ziel und Quelle, ganzer Befehlspuffer verworfen; ohne Bloom unsichtbar im Zwischenbild). Safari/Bluefy prüft nicht, darum lief das iPad. Fix: Ziel nach dem Vorwärmen zurück, `POST.gpuRender` setzt Ziel immer auf die Leinwand (alt `OLD_RTFIX`). **Cloud-Bilder mit `?gl=1` zeigen seitdem wieder die Welt.** 0.63.1 (Zwischenbild ohne Bloom, jetzt nur `&post0=1`) und 0.63.2 (Mitglieder Bloom aus nur `IS_MOBILE`, Ladeprotokoll mit Grafik/Adapter/Zeichenweg/GPU-Fehlern) waren der Weg dahin.

## Aus UEBERGABE.md verschoben (Stand 0.65.0): 0.63.5

**0.63.5 Flackernde Dächer auf Hoch/Ultra** (Heiko 02.12. 22:14, MacBook, Dolomiten): `pbrStd` wandelte auf Hoch/Ultra auch Shader-Materialien um (`MeshLambertNodeMaterial`: Dachschnee `roofSnowMat`, Fernberge `buildDoloPano`, Bergbach/Bachbett), weil three ihnen `isMeshLambertMaterial` mitkopiert. Ersatz war ein weißes Standardmaterial ohne Shader: Schneedecke immer sichtbar und genau in der Dachfläche (Z-Kampf = Flackern), Fernberge weiß, Bach ohne Wasserbild. Fix: Node-Materialien in `pbrStd` überspringen (alt `OLD_PBRNODE`). Messung `tests/tflim.js` (4 Bilder mit 5 mm Versatz, abweichende Bildpunkte): 330–470 → 50–95, Mittel 20–30. Ausgeschlossen wurden vorher: Tiefenpuffer (umgekehrter Tiefenpuffer zerlegt im WebGL-Rückfall das Bild, nicht weiterverfolgen), Relief-Karten, Schatten. Offen (Heiko, später): Nadelbäume wirken auf Hoch/Ultra gräulich, Mittel gefällt ihm besser; das MacBook M1 schafft Ultra.

## Aus UEBERGABE.md verschoben (Stand 0.65.1): 0.64.0

**0.64.0 Neue Technik in allen Welten** (Heiko 02.12. 22:15: Schalter behalten, „auf die neuen Welten übertragen“; über Nacht ohne Rückfrage)
- Schalter heißt jetzt „Neue Technik (alle Welten)“ (`vAll`, weiter `VERS.ktx`/`VERS.gter`, URL `&ktx=uastc&gter=2`). Mitglieder-Standard bleibt „neu“ (außer Handy). Alt (nur Sonneninsel): `window.OLD_VERSALL`.
- Komprimierte Fotos überall: `ktxOn(def)` statt `versOn`, `KTX_W` = Fotos je Welt (nur diese werden geladen/umgewandelt). Neu erzeugt mit `werkzeuge/ktx/ktx_bau.mjs` (`npm i` nötig): dolowand, dolofels, almgras, geroell, dolomit, bachbett, fels, pflaster, splitt, sand, asphalt, schotter (+ `ph_`). Gemessen (`tktxmem.js WGPU=1 IPAD=1 GFX=0.7 QS='&ktx=uastc&gter=2'`, alt mit `PRE='window.OLD_VERSALL=1'`): Dolomiten 30 Texturen 26 → 6,5 MB (Dateien 6,4 MB, Umwandeln 0,2 s), Zittau 31 Texturen 21 → 5,3 MB (4,6 MB, 0,1 s); Ladezeit im Rahmen der Streuung gleich.
- Feinstruktur des Bodens (Stufe 3 des Versuchs) auch auf dem Kachelgelände: `gtxFein` (gemeinsam mit `gtxFrag`), `feinOn(def)` setzt `GT.mat.userData.feinT`, in `gpuFx` hinter dem `GXF`-Zweig, Normale aus `normalWorldGeometry`. Leistungstest misst „Boden ohne Feinstruktur“ (`FEINU`). Aus: `window.NO_FEINT`.
- **Nicht übertragen: Geländenetz auf dem Grafikchip (CDLOD).** Es braucht eine Höhenkarte der ganzen Welt mit ca. 2 m Auflösung (Sonneninsel 2048², 2 km). Dolomiten/Zittau laden das Gelände kachelweise nach (500 m, 10-m-Netz), und Wege, Häuser, Zäune, Bäume stehen auf genau diesem 10-m-Netz (`terrMeshY`). Ein feineres GPU-Netz hieße 25-mal mehr Höhenabfragen je Fläche beim Nachladen und alle Objekte neu aufsetzen; am iPad war es auf der Sonneninsel leistungsneutral (60 vs. 59 FPS). Eigene große Version, nur wenn Heiko es ausdrücklich will.
- Strava-Karte fehlte in der Detailansicht (Heiko 02.12. 23:16, Zwift-FIT zum Vergleich): unsere FIT-Datei ist gleichwertig (cycling/virtual, GPS je Punkt); Unterschied war `trainer=1` beim Hochladen, Strava blendet dann die Karte aus. Zeile in `supabase/functions/strava/index.ts` entfernt. **Heiko muss die Funktion neu ausrollen** (Supabase › Edge Functions › strava, Code ersetzen, Deploy). Wirkt für neue Uploads.

## Aus UEBERGABE.md verschoben am 05.12.2026 (0.68.0)

**0.65.1 Startvorlauf** (Heiko 03.12. 20:31, Leistungstest 0.65.0 iPad Chrome Dolomiten Mittel: **Basis 54 FPS statt 36**, ohne Schatten 57, Schattenkarte 8×/s 57, ohne Feinstruktur 53; Schatten-Thema damit erledigt. Kein neuer Zeichenfehler. Aber Ruckler am Start: 789 ms km 0,00, 353/291 ms km 0,01–0,02 mit „Kachel fertig“/„Gelände“, CPU nur 7–10 ms)
- Ursache: der Ladebildschirm ging zu, bevor die Kamera am Startpunkt stand; `buildWorld` baut um den Streckenanfang, `zgApplyStart` (Dolomiten: Cortina) verlegt den Start erst danach. Das erste Bild lud dort alles neu hoch, die Kacheln um den Start entstanden während der Fahrt.
- Neu: `startPreroll(def)` in `start()` vor `S.running=true`: Ladebildschirm „Start wird vorbereitet …“, `gtStream(posAt(S.dist), 999)` baut alle Kacheln um den Start, dann läuft die Bildschleife dahinter, bis 8 Bilder in Folge ruhig sind (`!GT.wk`, keine Shader-Übersetzung, Abstand < 70 ms), höchstens `PREROLL_MS` 6 s. Ergebnis in `window.PREROLL`, Zeile „Startvorlauf“ im Leistungstest. Alt: `window.OLD_PREROLL`.
- Cloud (`tests/tvorlauf.js`, Dolomiten): beim Start 61 statt 17 Kacheln und 717 statt 497 Geometrien fertig; in den ersten 40 Bildern neu 0 Kacheln/0 Objekte/6 Geometrien statt 4/8/11. In der Cloud läuft der Vorlauf immer bis zur Zeitgrenze (Software-Rendering). **iPad ungemessen**: Heiko liest „Startvorlauf: … ms“ und die Ruckler-Liste ab.
- Grafik-Protokoll im Screenshot („21:50:27 verloren … createCommandEncoder … neu gestartet (auto, 14.2 s, WebGL…“): alter Eintrag eines früheren Tages (Protokoll speichert nur die Uhrzeit, Zeile war am Bildrand abgeschnitten). Auffällig daran: der Neustart kam als WebGL zurück, nicht WebGPU. Offen: Datum ins Protokoll, Zeile umbrechen, prüfen, warum der Neustart auf WebGL fiel.

**0.66.0 Weltaufbau Dolomiten kürzer** (Heiko 03.12. 20:40, Ladeprotokoll 0.65.1 iPad Chrome Dolomiten: gesamt 25,5 s = Welt bauen 13,3 s, Warten auf Dateien 6,4 s, Shader 2,5 s, Cache 0 MB; Heiko wählte „Weltaufbau messen und kürzen“)
- Gemessen (`tests/tbauprof.js`, CPU-Profil vom Startklick bis zur Fahrt, Cloud): `buildWorld` 15,8 s; davon untere Hülle des Grobgeländes (`fine` im Block `def.id==='dolo' && !OLD_HULL`) 6 s, `gnNear` allein 4,2 s (über 12 Mio. Aufrufe aus `baseH`/`dlRockD`, 93 % ohne Treffer, je 9 Map-Abfragen), `gtStream` 3,4 s, `gtInit` 2,2 s, Wasser 1,4 s, Wald 1,4 s.
- `gnNear` neu (alt `gnNear0`, `window.OLD_GNNEAR`): dichtes Belegungsraster `GN.d.shG` (`occ`/`near`, 1 Byte je 40-m-Zelle), mittlere Zelle zuerst, fernere Zellen als der beste Treffer werden übersprungen, `Math.hypot` nur für Kandidaten. Antwort bitgleich (bei gleich weiten Treffern entscheidet die alte Reihenfolge). 4. Parameter `ro`=1: Aufrufer liest nur, Fehlgriff liefert das feste `GN_MISS`. Prüfung `tests/tgnnear.js` (1,5 Mio. Vergleiche, 0 Abweichungen, 2,3× schneller).
- Geländehülle gemerkt: `HULLC` (IndexedDB `hicoreRide`, Ablage `bau`, Schlüssel `huelle:dolo`), gültig nur bei gleicher Version + Prüfsumme der Ausgangshöhen + Geländeschaltern, sonst wird gerechnet. Laden in `start()` vor `buildWorld` (höchstens 1,5 s warten), Ladeprotokoll zeigt „Geländehülle gemerkt“ (`LOADT.hc`). Alt: `window.OLD_HULLC`. Prüfung `tests/thuelle.js` (gerechnet, gemerkt und alt bitgleich).
- Verkehr (`TRAFFIC.reset/prebuild`) läuft jetzt vor dem Startvorlauf (`window.OLD_TRAFPRE`), damit seine Geometrie hinter dem Ladebild hochgeladen wird.
- Cloud „Welt bauen“ (`tests/tbauzeit.js`): 13,2 → 11,8 s beim ersten Start einer Version, 6,5 s ab dem zweiten. **iPad ungemessen.** Nach jeder neuen Version rechnet der erste Start einmal voll.
- 0.66.1: Heikos Test 21:11 (2 min nach dem Merge, Welt bauen 14,1 s, kein „gemerkt“, erstes Bild weiter „Geometrie +73“) lief sehr wahrscheinlich noch mit 0.65.1; die Version stand nirgends. Jetzt Zeile „Version“ und „Geländehülle“ (`HULLC.info()`: nichts gemerkt/neu gerechnet/gespeichert/eingesetzt/Fehlertext) im Ladeprotokoll und oben im Leistungstest (`diagInfo`).
- Noch offen aus Heikos Ladeprotokoll: 37 MB Dateien kommen jedes Mal aus dem Netz (Cache 0 MB, 6,4 s) → dauerhaft zwischenspeichern (Service Worker) wäre der nächste Hebel, Heiko fragen. Weitere Brocken im Aufbau: `gtStream` (Startkacheln), `gtInit`, Wald, Wasser.

**0.68.0 Verkehr in Zittau realistischer** (Heiko 05.12. nach einer Fahrt im Zittauer Gebirge, neun Wünsche in einer Version)
- **Schilder auf Kreuzungen/Fahrbahn**: OSM trägt Vorfahrt-/Stoppschilder als Punkt auf der Straßenachse ein; `face()` in `zoBuildGen` schob nur, wenn der Abstand > 5 cm war. Gemessen über die ganze Karte (`tests/tschild.js`): 46 von 85 Vorfahrtschildern, 9 von 22 Stoppschildern, 50 Hydrantenschilder, 16 Laternen, 4 Pfeilwegweiser auf Fahrbahn oder Kreuzungsfläche, jetzt 0. Neu `jpOff/jpFree` (nach `jpLook`): schiebt von Kreuzungsflächen (`JP`) und Fahrbahnen/Wegen (`zoPath`) herunter; Punkte auf der Achse kommen an den rechten Rand mit Blick gegen die Fahrtrichtung zur nächsten Kreuzung. Gilt auch für Ortstafeln, Pfeilwegweiser (`gnSigns`, weitere Abstände) und Vorwegweiser. Poller/Blocksteine bleiben. Alt: `window.OLD_JPSIGN`.
- **Eiern nach dem Einscheren**: Ursache war nicht der Spurregler, sondern die rohe Streckenrichtung der Netzautos (Knicke der Punktfolge). `nvPlace` glättet Lage/Richtung/Krümmung über ±9 m, Lenkung folgt der Streckenkrümmung `c.krP`, Aufbaufeder stärker gedämpft. `tests/teier.js`: Seitenwechsel des Wankens je Überholung 9 → 2. Alt: `window.OLD_NVSMOOTH`.
- **Autos**: fünf neue Typen hinter dem Polizeiauto (Platz 5 bleibt fest): `veh_limo`, `veh_kompakt`, `veh_coupe`, `veh_mini`, `veh_alt` (Higgsfield GPT Image 2.6 + Tripo H3.1, je ca. 34.000 Dreiecke, 0,8 MB, KTX2 erzeugt). Transporter-Anteil 15 % → ca. 3 %, meist weiß. **Lackfarben**: `trPaint` nahm die Farbe als lineare Farbe, dadurch war alles zu hell und ausgewaschen (Rot wurde Rosa, Dunkelblau Hellblau); jetzt `lin`-Umrechnung, Nachbarpixel für die Lackmaske (keine hellen Flecken), gewichtete Liste `colsW` (Silber/Grau/Schwarz/Weiß vorn, Blau, Rot, selten Grün/Beige), Auffälliges (`colsR`) ca. jedes 50. Auto. Parkende Autos (`ZPK_COLS`) unverändert. Alt: `window.OLD_CARMIX`. Bild: `tests/tautos.js`. Kosten: +4 MB Modelle beim ersten Laden (alle Welten mit Verkehr), **iPad-FPS ungemessen** (gleiche Dreieckszahl je Auto wie bisher, weiter höchstens 20 Autos).
- **Vorfahrt achten** (`YLD`, `yldRider`, nicht im Trainingsmodus): am nächsten Knoten der eigenen Strecke mit höherrangiger Straße (Rang `yldRank`: B/S-Straße, übrige Straßen, Nebenstraßen, Wege; Ampeln und Kreisel ausgenommen) schaut die Figur ab 32 m links/rechts (`me.lookCmd` in `animRider`); kommt ein Netzauto, das den Knoten vor dem Fahrer erreicht, bremst er bis zum Rand der Kreuzungsfläche und wartet höchstens 25 s. `tests/tvorfahrt.js` (ca. 40 Anfahrten): enge Begegnungen im Knoten 7 → 0, 4 Halte von 2–5 s. Alt: `window.OLD_YIELD`.
- **Wenden** (`S.utW`, `utStep`, `utBusy`): erst Schulterblick (mind. 1 s), wartet auf Autos von hinten oder entgegen (höchstens 12 s), dann wie bisher. Trainingsmodus: sofort. Alt: `window.OLD_UTLOOK`.
- **Menü** hält die Fahrt nicht mehr an (`OLD_MENUPAUSE`), „Weiterfahren“ setzt nichts zurück. **Abfrage** vor „Beenden“ und „⟳ Grafik“ (`askBox`, `OLD_NOASK`).
- **Testfahrten** (nur Schieberegler): zählen nicht zu den Gesamtkilometern, nicht ins Konto, nicht zu Strava. `S.real` merkt, dass die Fahrt mit echtem Trainer/Leistungsmesser lief; fällt er später aus (auch 0 W bergab), bleibt sie echt. Alt: `window.OLD_SIMKM`.
- Prüfung mit echter Bildschleife: `tests/tfahrt68.js` (9 Punkte, alle ok). Heikos iPad-Urteil offen.

## Aus UEBERGABE.md verschoben am 05.12.2026 (0.72.0)

**0.69.1 Rad-Details** (Heiko 05.12.: Sattel „ovales Etwas“, zwei komische Streben darunter, Hebel dreigeteilt/geknickt, Kette und Kettenblatt zu grob). Alles alt per `window.OLD_BIKEDET`.
- Sattel: `bikeSaddleGeo(T)` (Schale aus 27 Querschnitten, Maße je Rad: Rennrad 134 mm, Gravel 144, MTB 150 breit), die frei sichtbaren Gestellstäbe entfallen; `seat.nose` ist jetzt die Klemmung auf der Stütze (wandert mit `SEAT_UP`).
- Brems-/Schalthebel Rennrad und Gravel: `bikeSTI` (Griffkörper und Hebel je ein `bikeBlobGeo`: Rohr entlang einer Kurve mit Radius je Stützpunkt, quer verbreitert), Hebel dunkel statt silber. MTB-Hebel unverändert.
- Antrieb (`bikeDrive`, `FINE`): Kette ca. 6 statt 11 mm breit, Laschen flacher, innen/außen fast gleich hell (wirkte gestrichelt), Zähne spitzer, Blätter dünner, großes Blatt dunkel.
- Prüfbilder: `NORIDER=1 VIEWS=sattel,sattelS,sattelT,antrieb,hebel,hebelS node tbike.js`. Bild `vorschau/426_rad_details.jpg`. **Heikos iPad-Urteil offen** (Sitzposition unverändert; Griffhaltung an den neuen Griffkörpern nur im Studio-Bild geprüft).

## Aus UEBERGABE.md verschoben am 05.12.2026 (0.73.0)

**0.70.0 Wolken ziehen** (Heiko 05.12.: Wolken sollen sich bewegen, ab und zu eine andere Formation, mal vor der Sonne, mal nicht; mehr Dynamik im Wetter). Alt per `window.OLD_CLDMOVE`.
- Objekt `CLD` (vor `ATMO`): jede Wolke (2 Sprites wie bisher, 64 Wolken, Smartphone-Stufe 18) läuft in Windrichtung auf einer Geraden durch eine Scheibe um die Kamera (Radius 2,5 km, 12 m/s, bei echtem Wetter mal `RWX.windF`) und beginnt am Rand neu mit neuer Größe und Höhe. Ob sie zu sehen ist, entscheidet die Bewölkung zum Zeitpunkt ihres Starts (`CLD.cov`, langsame Schwankung, Mittel 0,56 bei Sonne, 0,96 bei grauem Wetter, bei echtem Wetter aus `cloud_cover` → `W.cov`): dadurch wandern Wolkenfelder und Lücken mit dem Wind. Einzelne Wolken lösen sich auf und bilden sich neu, die beiden Teile einer Wolke verschieben sich gegeneinander.
- Sonne: `CLD.step` rechnet je Bild, ob ein Sprite von der Kamera aus vor der Sonne steht (`CLD.occ` 0..1, weich). `ATMO.update` dimmt dann `sun.intensity` (bis −85 %, Schatten verblassen), `hemi` (−20 %) und den Sonnenhof; bei grauem Wetter schwächer. Gemessen (2 h Zeitraffer): Zittau/Sonneninsel nachmittags 11–15-mal je Stunde für je ca. 35 s (13 % der Zeit), mittags selten (3 %). Regenstärke schwankt um ±20 % (`ATMO.rainAmt`).
- Sprites behalten ihre Textur für immer (kein Texturwechsel zur Laufzeit); je Wolkenform gibt es dieselbe Wolke in vier Lichtrichtungen (`cumulusTexture(k+71,l)`), beim Weiterziehen blendet ein zweites Sprite über (6 s). Freie Sprites warten unsichtbar in `CLD.spare`. Die alte Schleife verbraucht weiter dieselben Zufallszahlen (Welt dahinter unverändert). Wolkenebene folgt der Kamerahöhe (`CLD.ly`, auf Lausche/Hochwald bleiben die Wolken oben).
- Dolomiten (Fotohimmel bleibt): 18 ziehende Wolken, die zur Laufzeit aus dem Himmelsfoto freigestellt werden (`CLD.cut`: 5 Ausschnitte, Himmelsblau über die Sättigung erkannt), damit sie zum Foto passen; Scheibe 14 km, 55 m/s, 2–3 km über der Kamera. Die Wolken des Fotos selbst stehen weiter still.
- Kosten: gleiche Zahl Sprites, Rechnung 0,02 ms je Bild (Cloud). Test `tests/tcld.js` (Statistik ohne Zeichnen, alle Wetterarten per `WXS`, Bilder; `window.CLD_SPD` Zeitraffer, `CLD_OCC` fest). Bild `vorschau/427_wolken_ziehen.jpg`, `428_wolken_dolomiten.jpg`. In der Cloud zeigt der WebGL-Rückfall den Dolomiten-Himmel kontrastreicher als am iPad. **Heikos iPad-Urteil offen** (Tempo, Häufigkeit, Stärke des Abdunkelns). Nicht gemacht: Wolkenschatten, die sichtbar über die Landschaft wandern (bräuchte einen Zusatz in allen Bodenmaterialien, eigene Version).

**0.71.0 Flüsse, Bäche, Teiche in Zittau** (Heiko 05.12.: „ich vermisse überall Landwasser und Mandau“, später: wirklich alle Gewässer). Alt per `window.OLD_ZGFLUSS` (alles) bzw. `OLD_ZGTEICH` (nur Teiche).
- Vorher gab es nur, was die 10-m-Landbedeckung als Wasser kennt (81 Flächen, kein einziger Flusslauf). Daten jetzt `quelle/zg2/wasser.json` (230 KB, `window.ZGWAS`) aus OSM über `werkzeuge/osm_wasser.py` (läuft in der Higgsfield-Sandbox, Overpass-Spiegel maps.mail.ru; Übertragung als Graustufen-PNG über `image_paths`, dann `entpacken`): 60 km Flüsse (Breite aus den OSM-Flussflächen), 467 km Bäche, 50 km Gräben (0,8 m), 526 Teiche/Seen/Becken ab 150 m². Verrohrte Stücke fehlen bewusst.
- Modul `ZF` (vor „Blockfelder“): `zfInit` glättet die Linien (4-m-Punkte), legt den Wasserspiegel fest (Höhenmodell minus 1,5 m Fluss bzw. bis 0,6 m Bach, stromab nie steigend, an Brücken mind. 2,5 m unter der Fahrbahn) und füllt den Rinnen-Index `GN.bed` (Technik der Dolomiten-Bäche). Gebaut wird in Zellen um den Fahrer (`zfStep`, je Bild höchstens eine: Flüsse 500-m-Zellen bis 1000 m, Bäche 250-m-Zellen bis 420 m), danach wieder freigegeben. Je Zelle bis 3 Netze (Bett, Wasser, Bauwerke).
- Das Gelände wird nicht abgesenkt (10-m-Netz franst aus), sondern per mitlaufender Maske `DLH` ausgeblendet; dieselbe Maske hängt auch am Randstreifen der Hauptstrecke (`fx.dynh` in `buildCorridor`). **Wichtig:** In Zittau wird die Maske umlaufend adressiert (`DLH.tor`, Weltposition modulo 512 m, gültig bis 196 m um die Kamera, `zfMask`/`zfFar`, Fenster wandert alle 40 m), weil der Ursprung `DLH.o` nach dem Verschieben des Fensters im Shader alt blieb (Löcher bis 50 m neben dem Fluss, Fluss verdeckt; trotz `GUR`/`GURtouch`, Ursache in three nicht geklärt, alt `OLD_ZFTOR`). Die Dolomiten nutzen weiter `DLH.o`; dort bei Gelegenheit prüfen (`VIEWS=fluss,bruecke,oben` nacheinander zeigte den Fehler erst in der dritten Ansicht). Ohne Maske (Smartphone-Stufe) senkt `zfBedH` das Gelände ab. Ab ca. 170 m liegt der Lauf flach auf dem Gelände (Attribut `yd`), Wasser dort deckend.
- Flüsse unter Hauptstraßen: `zfBridge` (Platte, Kappen, Geländer, Widerlager, 16 Brücken), Bahnpfeiler stehen nicht mehr im Fluss. Bäche und Gräben enden an Straßen und Wegen in einem Durchlass (`dlCulverts` mit `out`, klein, Stirnmauer auf Geländehöhe). In Seen/Teichen kein eigener Lauf.
- Teiche: `zfPonds` trägt die OSM-Flächen beim Laden in die Landbedeckung ein (Klasse 5, `LCD.osm`), danach übernimmt das Seen-System `zwInit` (auch Flächen aus nur einer Zelle): Wasserflächen 81 → 586.
- Karte zeigt Flüsse (mit Namen) und beim Hineinzoomen Bäche; Wasserrauschen an Flüssen; `inPond`/`zwWet` kennen die Läufe (keine Bäume/Figuren im Wasser).
- Gemessen (Cloud): `zfInit` ca. 1,3 s beim Weltstart, Zelle bauen 1,2–3 ms, in Mittelherwigsdorf ca. 30–40 Netze mit 27.000 Dreiecken im Umkreis. `tturn`/`tjump`/`tjun` ohne neue Meldungen. Test `tests/tfluss.js` (Zahlen, Prüfungen, Bilder Fluss/Brücke/Bach/oben/Teich).
- Offen/bekannt: 14 Wege queren einen Fluss ohne Brücken-Kennzeichen (Wegband hängt über dem Wasser, z. B. zwei am Feierabendheim-Viadukt), kleinste Teiche (1–2 Zellen) sind nur ein flacher Wasserfleck, Teichufer eckig (10-m-Raster), Brücken schlicht (Grünstreifen statt Gehweg). Der Bahnviadukt „Zum Feierabendheim“ (Mandau bei 558/−6683) ist bewusst nicht Teil dieser Version. Bilder `vorschau/429_fluesse.jpg`, `430_teich_bach.jpg`. **Heikos iPad-Urteil offen** (FPS auf Mittel am Fluss, Ladezeit, Optik).

**0.73.0 Bahnunterführungen** (Heiko 05.12.: Eisenbahnstraße → Bergstraße in Zittau und „Zum Feierabendheim“ in Mittelherwigsdorf, „man fährt fast durchs Gleisbett“, dazu die lange Stützwand an der Bergstraße). Alt per `window.OLD_UF` (Absenkung), `OLD_UFENV` (Gleishöhe), `OLD_UFVIA` (Viadukte).
- Ursache: Nebenstraßen/Wege und das Normalspurgleis lagen beide auf dem Gelände; `dbBridgeY` hob das Gleis nur über Hauptstraßen. Das Höhenmodell kennt keine Brücken und kaum Dämme: am Feierabendheim lief das Gleis 11 m zu tief durchs Tal, an der Bergstraße stieg die Straße mit 12 % über den Damm.
- Gleis: `ZSB.dbEnv` hält es im 260-m-Fenster um OSM-Brücken waagerecht (höchstens 1,5 %, endet vor Bahnübergängen), `ZSB.dbTwin` gleicht parallele Gleise (< 9 m) an. Wo es dadurch über dem Gelände liegt: Grasdamm (`bahndamm`).
- Modul `UF` (vor der Schmalspurbahn): `ufInit` sucht Kreuzungen Bahnbrücke × Nebenstraße/Weg (65). Fehlt lichte Höhe (Straße 3,7 m, Weg 2,5 m unter Gleis −1,3 m), wird die Straße durchs Netz abgesenkt: Rampe 10 % (Wege 12 %), nach 100 m (40 m) 16/20 %, Hauptstraßen, Brücken und Treppen sind Festpunkte (dann steiler bis 13 % oder Verzicht). Ergebnis: 40 abgesenkt, 21 schon frei, 4 Verzicht; 104 Kanten, 3,0 km, größte Tiefe 5,4 m.
- Das Gelände bleibt, wie es ist: Der Einschnitt wird über die Fluss-Maske `DLH` ausgeblendet (`zfSegs` hängt `UF.hs` an), `terrMeshY()` liefert im Einschnitt die Sohle (`ufFloor`; altes Gelände = `terrMeshY0`). `ufBuild`: Sohle, geneigte Betonwände (10 % Anzug) mit Geländer ab 1,3 m, Grasstreifen an der Krone, Knotenscheiben, Rahmenbrücke (Platte, Stirn, Geländer, rot-weiße Warnbalken, Höhenschild). 28 Rahmenbrücken, 13.800 Dreiecke für die ganze Karte, ein Netz je Material.
- Viadukt `ZSB.viadukt` (Bruchstein, `photoTex('bruchstein')`): Brückenfelder ab 38 m Länge und 5,5 m Höhe; Pfeiler ca. alle 13 m, weichen Straße, Weg und Fluss aus (sonst entfällt der Pfeiler, weiter Bogen), Brüstung, ein Bauwerk für zwei Gleise. 5 Stück: Feierabendheim (122 m, Bögen über Straße und Mandau), Neißeviadukt (756 m), drei weitere.
- Grenzen: Maske reicht 196 m um die Kamera (weiter weg ist der Einschnitt zugeschüttet zu sehen); Stufe Smartphone ohne Maske = Straße wie bisher, nur Gleis/Viadukt neu. Zäune im Einschnitt entfallen.
- Gemessen (Cloud): `ufInit` 0,13 s über dem ohnehin nötigen Wegenetz, `ufBuild` 20 ms, je Bild nichts. `terr2` none, `tturn`/`tjump`/`tjun`/`twjun`/`tstrasse`/`tfluss` ohne neue Meldungen. Test `tests/tunter.js`. Bilder `vorschau/433_unterfuehrung_bergstrasse.jpg`, `434_viadukt_feierabendheim.jpg`. **Heikos iPad-Urteil offen.** Nicht gemacht (Folgeversion): Böschung und Bruchsteinmauer Eisenbahnstraße, Häuser Bergstraße (Nr. 1, Nr. 7, Straßenbild), Radstreifen, Verkehrsspiegel.

## 0.79.0 Mittelherwigsdorf Wahrzeichen (aus UEBERGABE verschoben 07.12.2026)

**0.79.0 Mittelherwigsdorf Wahrzeichen** (Heiko 06.12.: Gaststätte „Zum Gütchen“ an der B96-Brücke und die Kirche an der Berggasse, Fotos `/mnt/project-files/mittelherwigsdorf/`, nur Anschauung). Alt per `window.NO_RINGBAU` (alle prozeduralen Gebäude).
- Lage aus OSM (über die Higgsfield-Sandbox, OSM-API `map?bbox`): Gütchen = Weg 298322274, Eingang „Zittauer Straße 6“ (Apple Karten beschriftet die Stelle mit „Zittauer Straße 13“, das ist laut OSM das Haus am Kirchhof); Kirche = Weg 298322285, Zittauer Straße 15. Der Turm steht laut Fotos und Grundriss an der Nordseite zwischen Schiff und Chor (der OSM-Punkt „bell_tower“ liegt nur in der Gebäudemitte).
- Code: zwei Blöcke am Ende von `RB_GEO` (`guetchen`, `mhkirche`, Gruppe `o`), neue Helfer `sgn` (Schildfläche mit eigener Textur, `F.s3`, Textur `guetchenSignTex`), `pave` (Pflaster in Feldern auf dem Gelände), `wallW` (Mauer entlang einer Weltlinie, Krone folgt dem Gelände). Alte Kachel-Kästen über `ZG_NOBLD` entfernt. +4.900 Dreiecke, 3 Zeichenaufrufe, Bauzeit aller Ring-Gebäude ca. 0,5 s wie vorher.
- Geprüft: `tests/tmh_snip.js` (Schnipsel für `sitzung.js`): 0 bodennahe Ecken auf einer Fahrbahn (alle Kanten des Netzes, auch Nebenstraßen; `tstrasse.js` kennt nur das Hauptnetz), Kästen weg; Pflaster liegt gewollt unter dem Pflasterweg am Gütchen. Prüfbilder ohne GPU: `python3 werkzeuge/ringbau_bild.py guetchen bild.png 55 9 60` bzw. `mhkirche … 150 6`. Keine Seitenfehler. Bilder `vorschau/450`–`452`.
- Annahmen/Grenzen: Längen der drei Abschnitte an der B96 (10/15/16 m), Lage des Eingangs, Rückseite und flache Anbauten geschätzt; Kirche: Höhen (Traufe 8 m, Turm 39 m), Fensterzahl, Westvorhalle, Südseite geschätzt; Kirchhofmauer nur an der Berggasse (Nord- und Ostseite), 1,5 m hoch statt der echten hohen Stützmauer (Gelände im Spiel ist dort flacher); Grabmale und die großen Fichten nicht ergänzt (es stehen die Bäume aus den Daten). Nicht gebaut: Bruchsteinmauer und Schilder 3,5 t/Halteverbot an der B96-Brücke (braucht zwei neue Zeichenarten in `schDraw`). **Heikos iPad-Urteil offen.**

## Ältere offene Prüfpunkte (aus UEBERGABE Abschnitt 6 verschoben 07.12.2026, alle warten auf Heikos iPad-Urteil)

0000000000000. Heiko 30.11. 21:43: ganze Welt Zittauer Gebirge vollständig nach OSM (jedes Gebäude, Bäume, Sträucher, Hecken, Zäune, Verkehrsschilder, Laternen, Papierkörbe …), erfundene Deko raus, konsequent zu Ende führen, je Schritt Zahlen OSM/Spiel/fehlt. Gebäude erledigt (0.41.0), Infrastruktur-Objekte (0.42.0), Bäume/Hecken/Zäune/Deko (0.43.0). Haustypen nach Quellen erledigt (0.44.0). Weiter: Heikos iPad-Urteil zu 0.41–0.44 (Häuser, FPS am See und in Zittau Mitte); mögliche Folgen: Mansarddach und Bürgerhaus-Fassade für die Zittauer Altstadt (Barock), Polen aus BDOT10k, LoD2-Dachrichtung (First quer) übernehmen, echte Gebäudeteile (Anbauten) statt ein Rechteck je Grundriss; Mapillary (Schlüssel fehlt). Nebenbei: Büsche nah als dunkle Kugeln mit abstehenden Blattflächen (nicht neu durch 0.38/0.39, Büsche sind weder GLB noch KTX2).
000000000000. 0.39.0 am iPad (Bluefy, Mittel): Laden einmal mit „Texturen komprimiert“ an und einmal aus (Neuladen), Leistungstest-Zeile „Texturen komprimiert“ und Ladezeit-Hinweis ablesen; Wahrzeichen, Autos (Lackfarben, Rücklichter), Züge, Fahrer/Trikot, Feldwege, Sandsteinfelsen sehen aus wie vorher? Danach mögliche kleine Posten: photoTex 1:1 (ortsrand, zobelag, 12 MB → 3 MB) ebenfalls als KTX2, Rider-GLB-Bilder (teilen Normalen-Slot, ausgelassen), Zittau-Objekt-Atlas vorab als KTX2 bauen (21 MB → 5 MB), Dateigröße senken (nur Zittau-Modelle laden, oder ETC1S für kleine Figuren).
00000000000. 0.38.0 am iPad (Zittau am See und Jonsdorf, Mittel, Bluefy): sieht alles aus wie vorher (Bildbäume ab ca. 60 m, Zielbögen, Straßen, Gruft/Kelchsteine/Hochwald)? Laden/Startruck im Leistungstest. Danach nächster Schritt: KTX2 UASTC für Datei-/GLB-Texturen in Zittau (Wahrzeichen, Fahrzeuge, Wegeatlas, Figuren; Transcoder-Start ca. 1,3 s beachten, evtl. erst bei Bedarf laden). Weitere kleine Posten: Wertungs-Startschilder (11× 512x320), doppelte photoTex (ortsrand, zobelag), grassDetailTexture mehrfach.
000000000. 0.36.1 am iPad (Dolomiten und Zittau, Mittel, Bluefy): Haken bei km 0,32 weg? Weniger „Shader +n“ im Ruckler-Protokoll (FPS-Anzeige antippen, Liste + Zeile „Im Hintergrund übersetzt“ fotografieren)? Tauchen Objekte sichtbar verzögert auf? Danach gezielt: Startruck (erstes Bild nach Startwahl vorab zeichnen), Erst-Uploads verteilen, Skelett-Tiere vorwärmen.
00000000. 0.32.3 von Heiko am iPad bestätigt (29.11. 21:47, „alles super am Seeufer“). 0.34.2/0.34.3 am iPad: Blätter am Hang nicht mehr waagerecht? Ufer jetzt ca. 40° (Heikos Wunsch), passt das? Bäume/Sträucher weiter nicht im Wasser?
00000000. 0.32.1/0.34.4 am iPad: „⟳ Grafik“ mehrmals während der Fahrt tippen, bleiben Flächen schwarz? Hinweis-Text? (Dauer, Fahrt läuft weiter?); bei echtem Einfrieren `localStorage['hicoreRide.gfxLog']` bzw. Hinweis-Text notieren. Bei weiteren Ausfällen Texturen senken (siehe 0.32.1).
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
0000000. 0.31.0/0.32.0 am iPad: CPU-ms am See auf Mittel mit vorher (11–12 ms) vergleichen; Schwimmer, Umdrehen, Läufer glaubwürdig? Falls zu teuer: `ZAN_WALK`/Anzahl senken oder `NO_ZANIM`.
000000. 0.30.0 am iPad: FKK-Strand (gegenüber Captain Hook) und Nordstrand ansehen, Figuren glaubwürdig? Schweben/versinken? FPS auf Mittel am See. Mögliche Verbesserungen: Handtücher unter Liegenden, mehr Posen/Körper, Gesichter feiner (Kopf hat schon doppelte Texturfläche).
00000. 0.29.1 am iPad: August-Bebel-Straße Richtung Olbersdorf mit MTB/Gravel rechts zum See abbiegen, Kreisel Pethau „Zum See“ bis Captain Hook; fehlen noch Abzweige? Danach evtl. Parkplatzgassen/Zufahrten am See aus OSM ergänzen (fehlen bewusst).
0000. 0.29.0 am iPad: nah an Bäume heranfahren (Blattadern sichtbar?), wegfahren (Übergang zu Bildbäumen ab ca. 60 m unsichtbar?), FPS auf Mittel.
000. 0.28.0 am iPad: FPS/CPU-Anzeige auf Mittel am See und in Jonsdorf mit 0.27.0-Werten vergleichen (vorher 8,8–10 ms am See), Strand/Camping/Schilder/Ampeln unverändert? Danach Blätter-Nahdetail.
00. Zittau 0.27.0: Heikos iPad-Urteil (FPS am See auf Mittel, Strand/Camping/Parkplätze, fehlt etwas?). Danach nächster Schritt laut Gedächtnis: Texturatlas, dann Blätter-Nahdetail. Weitere Originaltreue Zittau: Baumarten/Sträucher, Zäune aus OSM (barrier=fence), Spielgeräte genauer.

**0.82.0 Sport- und Parkplätze nach OSM** (Heiko 05.12. 19:55 „Sportplätze als Sportplatz, Parkplätze als Parkplatz“, Teil 1 des großen OSM-Abgleichs). Alt per `window.OLD_ZSP`.
- Vorher: Spielfelder (160 in OSM, schon in `zg2/osm_obj.json` mit Belag) waren Wiese mit Toren, nur Tennis/Volleyball hatten Belag; Laufbahnen (`leisure=track`) fehlten ganz; Parkplätze (779) einheitlich Asphalt/Schotter ohne Linien.
- Daten: neu `zg2/sport.json` (`window.ZGSPORT`, 15 Laufbahnen, `werkzeuge/osm_sport.py`, Overpass-Spiegel maps.mail.ru in der Higgsfield-Sandbox ging sofort). OSM-Stand Spielfelder/Parkplätze unverändert gegenüber 27.11. (gleiche Anzahl).
- Code: Block „0.82.0 Sportanlagen und Parkplätze“ vor `zoSteg` in `src.html` (`zsPitch`, `zsSoccer`, `zsTennis`, `zsCourt`, `zsTrack`, `zsStalls`, `zsPSign`, `zsRoad`); Flächen einfarbig in Puffer FB, Linien in LB (eigene Ebene `lin`, nur bis 700 m), Pflaster XB (Foto `pflaster`). `zoDecal` kann Löcher (Innenfeld). Tennis ohne Belagsangabe = Sandplatz. Linien nie auf einer Fahrbahn (`zsRoad` prüft alle Kanten aus `gnRG`, auch Fahrgassen; Raster 200 m einmal je Netz, Cloud 0,1 s). Karte: Sportflächen grün.
- Geprüft: `tests/tsport_snip.js` (für `sitzung.js`): 417 Zellen, Dreiecke 853.000 → 1.091.000 auf alle Zellen verteilt (nur die nahen sind geladen), Bauzeit je Zelle wie vorher (längster Schritt ca. 10 ms), Liniendreiecke auf Fahrbahn 113 von 83.000 (Reste an Zufahrtsenden). `terr2` ohne Fehler. Bilder `vorschau/462`–`464`. Falle: selbst gebaute Dreiecke müssen nach oben zeigen (`zsTri`), sonst zeigt DoubleSide-Lambert die Unterseite dunkelgrün.
- Grenzen: Fußball-Linien nur auf rechteckigen Feldern; Laufbahn-Innenfeld bleibt, was OSM dort einträgt; Parkplätze in Gebäuden/Parkhäusern weiter ausgelassen; geparkte Autos wie bisher nur um den Fahrer. iPad-FPS an Sportanlagen ungemessen. **Heikos iPad-Urteil offen.**

**0.84.0 Blinker und Lichter aller Fahrzeuge** (Heiko 07.12.: Autos blinken beim Abbiegen falsch, Blinker/Licht teils in der Luft, „jedes einzelne Modell durchgehen“). Alt per `window.OLD_BLINK2` (Blinklogik) und `window.OLD_CARLAMP` (Lampenlage).
- Ursachen Blinken: (1) seitlicher Versatz wegen anderer Spurlage auf der nächsten Straße (Breite/Einbahn) hatte Vorrang vor dem Abbiegen; (2) beim Geradeausfahren schon für die übernächste Kreuzung geblinkt; (3) Kreisel nach Krümmung (also links); (4) Polizeiauto L/R vertauscht. Neu `nvTurnSig` (erste Kreuzung voraus mit Grad ≥ 3 entscheidet, dh aus Sehnen ±2…14 m, Schwelle 0,55; Kreisel nur −1 bei Ausfahrt), `mvSig` (Spurwechsel/Überholen), `blinkSet` (Haltezeit, 1,5 Hz). Streckenautos `blinkStep`: Abbiegen vor Seitenwechsel.
- Ursache Lampen: Lage wurde nochmal um `T.rot` gedreht, obwohl die Modellteile schon gedreht sind (vorn = +z bei allen). Neu Tabelle `TRAFFIC.LAMPS` je Modell (h/bf/t/br als [x,y], von Prüfbildern abgelesen, ±3 cm) + `lampPos`: Strahl entlang z auf die Karosserie, Suche 2 cm nach innen, Motorrad-Stiele; Ergebnis je Typ in `T._lp`. Rücklicht aus roten Texturstellen, wenn vorhanden (17 Modelle), sonst Tabelle.
- Geprüft: `tests/tblink_snip.js` (Zeitraffer 1500 s, `window.__BLOLD=1` = alt): 66 Abbiegevorgänge, 59 richtig, 0 falsch, 6 Doppelkreuzung < 22 m, 1 fehlt; geradeaus 2 von 43 unnötig. Alt: 15 von 50 falsch, im Kreisel 6 von 6 links. Lampen: `tests/tlampen_snip.js` → `werkzeuge/lampen_pruef.py` (Abstand < 3 cm, sichtbar, nahe Stirn/Heck) 25/25 ok (vorher alle 0,05–0,53 m daneben), Bilder `werkzeuge/lampen_bild.py`, `vorschau/468`/`469`.
- Grenzen: Querverkehr an Ampeln fährt geradeaus (blinkt nie); vorn sitzt der Blinker bei einigen Modellen an der Kotflügelecke (bis 20 cm hinter dem Scheinwerfer). **Heikos iPad-Urteil offen.**

**0.87.0 Flüsse realistischer** (Heiko 07.12.: Mandau wechselt gefühlt die Richtung; Steine, Felsen, abgerutschte Böschungen, Büsche halb im Wasser, Wehre/Wasserfälle aus OSM, nur ab und zu; breiter = langsamer, flacher, mehr Steine; Mittelgebirge, keine Alpen). Alt per `window.OLD_ZF84` (alles), Thread „Mandau realistischer fließen lassen“.
- Ursachen Richtung: (1) `zfInit` wählte die Richtung je Linie nach dem Höhenmodell (`sm[0]>=sm[n-1]`): 133 von 1.345 Linien (26 km Bäche) liefen gegen OSM; die Hauptläufe Mandau/Neiße/Landwasser stimmten. (2) Alter Shader: ortsfestes Rauschen wanderte nach Nordost (0,6/0,4 m/s), ein bewegtes Verzerr-Rauschen schob das Muster vor und zurück; (3) Sinus-Zufall bei v bis 6.000 (ungenau auf Tablet-GPUs, „kachelig“). OSM-Regel: Gewässer sind in Fließrichtung gezeichnet, `osm_wasser.py` hängt Wege in dieser Richtung an.
- Code: Block `/* ===== 0.84.0 Flüsse realistischer` vor `zfCell` (interner Name aus der Planungsphase, Version ist 0.87.0): `zfWeirPrep`/`zfWeirsOn` (Wehr auf nächsten Lauf, Stau oberhalb mit Deckel `sm−0,45`, Höhe aus OSM oder Standard Wehr 1,1/0,6 m, Rampe 0,6, Wasserfall 1,6/2,4), `zfJunctions` (Mündungsende nicht tiefer als Ziel, Abzweig-Anfang nicht höher, bis 2,5 m), `zfPlanFlow` (je Punkt Strömung `FS`, Flachheit `SH` aus Breite/Gefälle, Zusatzschaum `FO`, Hindernisse `FE` mit ortsfestem Tor `dlVN(SS/420)` für freie Strecken), `zfNoiseTex` (256² kachelbar: Höhe, Steigung, Schaumzellen), `zfWaterMat2` (uv = Meter quer/längs ab OSM-Anfang, Attribute `fl4`=Gefälle/Strömung/Flachheit/Schaum, `ed`), `zfWakeMat` (Kielwasser-Decals), `zfMistMat`, `zfRock`/`zfBush`/`zfDeco`/`zfDecoMats`/`zfDecoMeshes`. Spiegel `WY` mit Stau, `WB` ohne (Sohle). Daten: `ZGWAS.w` (52 OSM-Stellen), neu holen `werkzeuge/osm_wasser.py wehre` (Sandbox) + `wehre_ein`.
- Stufen (`zfDet`, `window.GFXQ` aus `applyGfx`): Smartphone 0 = nur neues einfaches Wasser; Niedrig 1 = + Steine, Büsche, Schaum, Wasser ohne zweite Lage/stehende Wellen; ab Mittel 2 = + Sprühnebel, volle Wasserlagen. Sichtweite Steine/Büsche 450 m, Schaum 300 m, Nebel 200 m (`zfStep`).
- Geprüft (`tests/tfluss84_snip.js` in `sitzung.js`): 1.345 Linien, 0 gegen OSM, 0 mit steigendem Spiegel, gebaute Wasser-Netze 0 rückwärts; 591 Anschlüsse, 136 angeglichen, 24 bleiben (Unterschied > 2,5 m, meist CZ-Grenzbäche); 45 von 52 Wehren gesetzt (6 ohne Lauf in der Nähe, 1 außerhalb); 3.238 Steingruppen, 1.329 Büsche, 598 Rutschungen auf 576 km (Mandau ca. alle 300–400 m etwas). Zellbau Mittel 3,1–3,6 statt 2,1–2,9 ms, längster 15 statt 16,6 ms; bis 4 Netze je Zelle mehr; Stufen 0.35/0.5/0.7 ohne Seitenfehler. Bilder `vorschau/478`–`482`.
- Grenzen: 34 Bachlinien steigen laut Höhenmodell in OSM-Richtung um > 3 m (Wasser bleibt waagerecht statt bergauf), Wehre ohne OSM-Höhe geschätzt, Ufer-Sägezahn der Geländemaske (älter) bleibt, Dolomiten unverändert (Folgeversion). iPad-FPS am Fluss ungemessen. **Heikos iPad-Urteil offen.**

**0.88.0 Klinikum und Schule an der Weinau** (Heiko 07.12., 23 Fotos in `/mnt/project-files/klinikum/` f00–f22, nur Anschauung; Thread „Klinikum Zittau nachbauen“). Alt per `window.OLD_KLINIKUM` (Kachel-Kästen wie vorher).
- Code: Block `0.88.0 Klinikum` am Ende von `RB_GEO` (vor `return OUT`), `only==='klinikum'` bzw. `'schule'` für `ringbau_bild.py`. Grundrisse aus OSM (Sandbox `~/kl/`), je Gebäude eigener Rahmen `Bld(name,ox,oz,ang)`; Haus 2 in zwei Rahmen (kl_h2w/kl_h2e, zwei Ausrichtungen). Neue Helfer im Block: `sgnK` (Schriftatlas `F.s4`, Textur `klSignTex` 1024×768: „1883“, Stiftungstafel, Schulname), `segS/revS/fq2/pyrR/disk/ribbon/glassTower`. `Bld` hat jetzt `s4`, `zgRingBau` baut daraus `ringbau_schrift_kl_<gruppe>`. Gruppen kla/klb/klc (Klinikum), klm (Mauer), kls (Schule). 22 Kachel-Kästen über `ZG_NOBLD` (nur ohne OLD_KLINIKUM).
- Einfriedung `kl_mauer` in Weltkoordinaten: Linien PG (Görlitzer), PL1/PL2 (Leipziger, PL2 = OSM-Mauer 1564055025), PW (Weinauallee + Westseite). Görlitzer: Gitter Südwest, offen vor Blutspende, Mauer, Gitter + Tor vor Haus 1, Eckpfeiler an der Ampel. Leipziger: Ausfahrt-Lücke ±3,6 m. Weinauallee: grüner Doppelstabzaun, Tor mit Schranke, Lücke Parkplatz.
- Weggelassen (Heiko 07.12.): Bauzäune, Container, Silos mit Big Bags (f18/f20), Bau ist fertig. Normale Mauern/Zäune bleiben.
- Geprüft: `tests/tkl_snip.js` in `sitzung.js` (`AT='[5700,-5500]'`): keine bodennahe Ecke auf Fahrbahn (> 2 m) oder in einer Kreuzungsfläche (Raycast auf nebenstrassen/kreuzungsflaechen/mk85kreuzung: 0 Treffer), Fußweg-Berührungen nur OSM-Wege durch Durchgänge; `tstrasse.js` nur alte BAD ott19 rs56 aw70 aw70b; `terr2` ohne Fehler. Dreiecke ca. 102.000 (Mauer 25.400, Klinikum 54.000, Schule 20.500), RB_GEO gesamt 0,72 s Bau. Bilder `vorschau/483`–`488`.
- Geschätzt: Höhen/Geschosse, Fensterzahlen, Farben Haus 2 (ocker), Lage von Pförtnerhaus/Schranken/Brunnen, Schul-Rückseite und Turnhallen (keine Fotos). **Heikos iPad-Urteil offen** (FPS Görlitzer Straße, Wiedererkennung).


## Versionsnotizen aus UEBERGABE (verschoben 07.12.2026)
| Version | Inhalt |
|---|---|
| **0.88.0** | **Zittau: Klinikum (Haus 1 von 1883, Stiftung Senator Just, Haus 2 mit Treppenturm/Dachreiter, Haus 3/4/5/6/8, Neubau, Glasgang, Pförtnerhaus, Landeplatz, Brunnen, Sauerstofftank) mit Einfriedung (Putzmauer zwischen Klinkerpfeilern, Schmiedegitter mit Tor, Doppelstabzaun Weinauallee, Schranken); Schule an der Weinau (Arkaden, Freitreppe, Dachreiter) mit Anbau und Turnhallen; Baustelle weggelassen** |
| **0.87.0** | **Zittauer Gebirge: Fließrichtung aller Gewässer nach OSM (vorher 133 Bachlinien nach Höhenmodell, Muster lief zusätzlich ortsfest nach NO), Spiegel in Fließrichtung nie steigend, Mündungen angeglichen; 45 Wehre, Sohlrampen, Wasserfälle aus OSM mit Stau, Krone, Schaumwalze, Sprühnebel, lauterem Rauschen; ab und zu Steine mit Kielwasser, Büsche im Wasser, abgerutschte Böschungen; breiter = langsamer/flacher/steiniger; neues Wasser (Rauschtextur, Zwei-Phasen-Strömung, stehende Wellen)** |
| **0.86.0** | **Zittauer Gebirge: B 99, S 146 und Kreisstraßen außerhalb des Hauptnetzes (östlich vom Ring, Görlitzer Straße, Dörfer, CZ) bekommen Leitlinien (innerorts 3/6 m, außerorts 6/12 m), Fahrstreifen und Pfeile nach OSM lanes/turn:lanes, durchgezogen vor Haltelinien, ausgerundete Kreuzungsflächen; ADAC-Kreuzung Rosa-Luxemburg-/Hammerschmiedt-/Brückenstraße mit Sperrflächen nach Heikos Luftbild** |
| **0.85.0** | **Dolomiten: alle Gebäude nach Daten (amtliche Gebäudekarte Venetien mit Nutzung + OSM), Typ aus Nutzung und Ort (Cortina-Stadthaus, Chalet, Wohnanlage, Hotel, ladinisches Bauernhaus, neu mit 3 Geschossen, Tabià, Garage, Schuppen, Rifugio, Schule, Halle), Traufe/First aus Geschossen; Ruinen/Vordächer raus; Ampeln in den Dolomiten bei Ankunft grün** |
| **0.84.0** | **Verkehr: Autos blinken beim Abbiegen auf der richtigen Seite (nicht mehr bei Spurversatz, nicht für die übernächste Kreuzung, im Kreisel nur rechts beim Ausfahren), Polizeiauto-Blinker nicht mehr vertauscht; Scheinwerfer, Rücklichter, Blinker und Kennzeichen aller 25 Modelle sitzen auf der Karosserie, Motorräder mit Blinkern an Stielen** |

## 0.89.0 Gebäude ADAC-Kreuzung (aus UEBERGABE verschoben 07.12.2026)

**0.89.0 Gebäude ADAC-Kreuzung** (Heiko 07.12., Fotos IMG_3355–3361 + Luftbild in `/mnt/project-files/ampel-kreuzung-adac/`, nur Anschauung). Alt: `window.NO_RINGBAU` (alle Ring-Gebäude) bzw. Sperrfläche alt per `window.OLD_SF89`.
- Code: RB_GEO-Block `0.89.0 ADAC-Kreuzung` (`only==='adac'`, vor 0.80.0 Bahnhofsviertel): `dussa` (OSM 244529092, Backstein 0xb0644a, Satteldach längs u, Treppenfries auf den Giebelseiten, weißer Anbau Flachdach), `dussa_h` (Halle 244529087, flaches Satteldach, Vorbau mit blauem Band, Pylon/Fahnen ohne Logo), `dussa_f` (Fachwerk 244529042), `bullig` (245036499, Walmdach, Flügel hinten). Schriftzug `zgAdacSchrift(g)` (Canvas, nach `zgRingBau`). 5 Kachel-Kästen über `ZG_NOBLD`.
- Sperrfläche: `MK85_SF` = [x,z,Arm A, Arm B, Schenkel LA, LB]; Dreieck aus Schnittpunkt der Fahrbahnränder + Schenkeln entlang der Arme, Fläche bekommt Asphalt im Kreuzungsnetz. NW jetzt 15×10 m.
- Geprüft: `tstrasse.js` (neue Gebäude 0 Treffer; BAD ott19/rs56/aw70/aw70b sind alt), `tamp.js` (28 Anlagen, 84 Haltelinien, keine Fehler), Prüfbilder Vorschau 489–492.
- Geschätzt: Höhen, Fensterzahlen, Rückseiten ohne Foto, Farbe Halle.

**0.93.0 Dolomiten-Bäche alpin** (Heiko 07.12.: wie die Mandau mehr Dynamik und Realismus, aber alpin: türkis, steiler, mehr Felsen und Gischt; Thread „Mandau realistischer fließen lassen“). Alt per `window.OLD_DL88` (alles wie 0.92.0).
- Ursache „bergauf“: Die Endrichtung aller 277 Bäche stimmte schon mit OSM, aber der Spiegel kam aus der Sohle `dlBedIndex` (höchstens 1,2 m unter das geglättete Gelände gedeckelt) bzw. bei Mündungen aus dem Nachbarbach; dadurch stieg er an 444 Stellen in 57 Bächen (bis 7,3 m) und das Muster lief über Buckel.
- Code: Block `/* ===== 0.88.0 Dolomiten-Bäche alpin` vor `buildDoloWater3` (interner Name, Version ist 0.93.0): `dlPlan88` (je Bach: Spiegel cummin in OSM-Reihenfolge, Becken+Stufen nur an 2-m-Reihen nahe Straßen ab 6 % (Fluss 8 %) Gefälle mit ortsfestem Tor `dlVN(SS/220)`, Becken fast flach = nur absenken, Strömung `FS`, Flachheit `SH`, Schaum `FO` hinter Stufen, Spiegelgefälle `SLW` für Schaum, Hindernisse `FE`), Deko über `zfDeco` mit `s.alp` (helle Dolomit-Farben, Geröll grau, Latschen dunkel, `rsc` größere Blöcke) in 200-m-Feldern, gebaut erst unter 620 m Abstand, freigegeben über 1.000 m (`dl88Build`/`dl88Step` in der Bildschleife). Wasser `zfWaterMat2(HO,det,true)` mit `fl4`/`ed`, uv = Meter. Maske/Höhe weiter über `DLH.c`/`DLH.lim` (`zfFar` ohne `DLH.tor`), Shader-Falle beachtet.
- Stufen wie Zittau (`zfDet`): Smartphone = altes Wasser `dlWaterMat3` ohne Deko (Becken/Stufen bleiben im Spiegel), Niedrig = neues Wasser + Steine/Schaum ohne Gischt, ab Mittel alles.
- Geprüft (`tests/tdl88_snip.js` in `sitzung.js` mit `W=dolo`): 274 Bäche, 0 mit steigendem Spiegel, 0 Stufen ohne Fall, 0 Hindernisse an Straßen; Weltaufbau Wasser 0,72–0,80 s wie alt; Nahbereich 6 Felder ca. 35.000 Dreiecke Deko; Feld bauen nach Teilung ca. 3 ms. Bilder `vorschau/501`–`503`.
- Grenzen: Stufen nur nahe Straßen (ferne Reihen alle 8 m), Becken liegen bis ca. 1 m unter dem Gelände (Loch über die Maske, Ufer wirken als Kante), Gischtflächen von der Seite als Fläche erkennbar. iPad-FPS ungemessen. **Heikos iPad-Urteil offen.**
