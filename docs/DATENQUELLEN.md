# Datenquellen und Lizenzen

Stand 28.11.2026 (0.27.0). Maßstab: Alles muss auch bei kommerzieller Nutzung erlaubt sein (Heiko hält sich offen, später Geld damit zu verdienen). Nichts mit „nur nicht-kommerziell“ (NC) einbauen. Die Einschätzung ist nach bestem Wissen aus den veröffentlichten Lizenztexten, keine Rechtsberatung. Vor einem Verkauf die mit ⚠ markierten Punkte klären.

## Unbedenklich, auch kommerziell (teils mit Quellenangabe)

| Quelle | Wofür | Lizenz | Pflicht |
|---|---|---|---|
| OpenStreetMap | Straßen, Wege, Gebäude, Bäche, Wegkreuze, Orte (beide Welten); ab 0.27.0 Zittau-Objekte (`zg2/osm_obj.json`: Bänke, Hütten, Wegweiser, Tafeln, Hochsitze, Plätze, Strände, Parkplätze, Camping); ab 0.42.0 über Overture (Quelle OSM) Laternen, Strom-/Funkmasten, Leitungen, Haltestellen, Hydranten, Briefkästen, Tore, Poller, Stützmauern, Verkehrszeichen u. a.; ab 0.45.0 alle Ampeln (traffic_signals, Fußgängerampeln) über Overpass | ODbL 1.0 | Angabe „© OpenStreetMap-Mitwirkende“. Das Spiel selbst ist ein „Produced Work“. Unsere abgeleiteten Datendateien (z. B. `net.json`) müssen auf Wunsch unter ODbL weitergegeben werden; sie liegen ohnehin offen im Repo. |
| Overture Maps (Gebäude, Infrastruktur, Grenzen, Land) | Zittau, Gebäudeumrisse; Infrastruktur-Objekte (OSM); ab 0.43.0 Abgleich Bäume, Baumreihen, Hecken, Gebüsch, Obstwiesen, Zäune, Leitplanken (OSM); Ortsteilgrenze Zittau für Haustypen | ODbL bzw. CDLA Permissive 2.0 | Quellenangabe |
| GTFS Deutschland Nahverkehr (gtfs.de, Daten DELFI e.V.) | ab 0.201.0 Busfahrplan Zittau/Dreiländereck (`quelle/bus/fahrplan.json`, Abfahrtszeiten je Halt, Stand 05.12.2026), erzeugt mit `werkzeuge/gtfs_busse.py` | CC BY 4.0 | Quellenangabe „Fahrplandaten: DELFI e.V. über gtfs.de (CC BY 4.0)“, Hinweis auf Veränderung (auf die Spiellinien zugeschnitten) |
| GTFS Deutschland Regionalverkehr + Nahverkehr (gtfs.de `rv_free`/`nv_free`, Daten DELFI e.V.) | ab 0.206.0 Zugfahrplan Dreiländereck (Regionalbahn, trilex, ODEG, ČD-Grenzlinien, Zittauer Schmalspurbahn) und Straßenbahn Görlitz (`quelle/bahn/fahrplan.json`, Ankunft/Abfahrt je Halt, Stand 05.12.2026), erzeugt mit `werkzeuge/gtfs_zuege.py` | CC BY 4.0 | Quellenangabe wie beim Busfahrplan (im Spiel unter Datenquellen) |
| TINITALY 1.1 (INGV) | Dolomiten, Höhenmodell 10 m | CC BY 4.0 | Zitat: Tarquini S., Isola I., Favalli M., Battistini A., Dotta G. (2023), TINITALY 1.1, INGV, doi 10.13127/tinitaly/1.1 |
| Copernicus DEM GLO-30 | Höhen (Zittau; Dolomiten bis 0.25.5) | frei, auch kommerziell | „© DLR e.V. 2010–2014 und © Airbus Defence and Space GmbH 2014–2018, bereitgestellt unter COPERNICUS durch die Europäische Union und ESA“ |
| Copernicus Sentinel-2 | Dolomiten, Geländefarben | frei, auch kommerziell | „Enthält veränderte Copernicus-Sentinel-Daten 2025“ |
| ESA WorldCover 2021 | Landbedeckung beide Welten | CC BY 4.0 | „© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium“ |
| Digitales Geländemodell DGM1 Sachsen (GeoSN) | Ab 0.418.0: alle Höhen der Sächsischen Schweiz auf deutscher Seite (Gelände 10 m, Hauptstraßen, Wege, Felswände; `werkzeuge/sax_dgm.py`), außerhalb Copernicus DEM GLO-30 | Datenlizenz Deutschland Namensnennung 2.0 | „© GeoSN, dl-de/by-2-0“ |
| Luftbild Sachsen DOP20 (GeoSN) | Zittau, Einzelbäume | Datenlizenz Deutschland Namensnennung 2.0 | „© GeoSN, dl-de/by-2-0“ |
| Orthofoto ČÚZK | Zittau, Bäume auf tschechischer Seite | CC BY 4.0 | „© ČÚZK“ |
| Orthofoto Polen (GUGiK, Geoportal) | Zittau, Bäume auf polnischer Seite (Oststreifen ab 0.43.0) | seit Juli 2020 kostenfrei und ohne Nutzungsbeschränkung (Prawo geodezyjne Art. 40a); vor Verkauf noch einmal prüfen | „© GUGiK“ |
| 3D-Gebäudemodell LoD2 Sachsen (GeoSN) | Ab 0.44.0: Trauf-/Firsthöhe und Dachform der Häuser auf sächsischer Seite (`werkzeuge/haus_quellen.py`) | Datenlizenz Deutschland Namensnennung 2.0 (Allgemeine Nutzungsbedingungen GeoSN, kostenfrei, uneingeschränkte Weiterverwendung) | „© GeoSN, dl-de/by-2-0“ |
| Zensus 2022, Gitterzellen 100 m (Statistische Ämter des Bundes und der Länder) | Ab 0.44.0: Baujahr- und Gebäudetyp-Verteilung je Zelle als Grundlage für Haustypen | Datenlizenz Deutschland Namensnennung 2.0 | „© Statistische Ämter des Bundes und der Länder, Zensus 2022, dl-de/by-2-0, Daten verändert“ |
| Wikidata (Kulturdenkmale Sachsen mit LfDS-Objekt-ID, Denkmale Tschechien) | Ab 0.44.0: Umgebindehäuser, Mietshäuser, Villen, Fachwerk … einzeln verortet, mit Baujahr | CC0 | keine, wird trotzdem genannt |
| RÚIAN (ČÚZK) | Ab 0.44.0: Geschosse, Nutzung, Baujahr, Bauweise der Gebäude auf tschechischer Seite | CC BY 4.0 (offene Daten ČÚZK) | „© ČÚZK“ |
| Regione del Veneto, „Edifici del Veneto“ (CTR 1:5000, Stand Feb. 2022, WFS `rv:edifici_veneto_feb2022`) | Dolomiten: Gebäudegrundrisse und Nutzung (Wohnhaus, Stadel, Garage, Kirche, Schule …) für Typ und Geschosse (`werkzeuge/dolo_orte.py`) | IODL 2.0 (Italian Open Data License, kommerziell frei) | „Regione del Veneto – L.R. n. 28/76 - Formazione della Carta Tecnica Regionale“ |
| Regione del Veneto, „Capitelli e croci isolate“ (WFS `rv:capitelli_croci_isolate_v2`) | Dolomiten: Wegkreuze und Bildstöcke (`werkzeuge/dolo_doerfer.py`, Version 0.94.0) | IODL 2.0 (Italian Open Data License, kommerziell erlaubt, Namensnennung) |
| Microsoft Global ML Building Footprints | Dolomiten: geschätzte Gebäudehöhe, nur als Hinweis auf hohe Häuser (im Gebiet etwa halb so hoch wie echt) | ODbL 1.0 | Quellenangabe |
| Kronenhöhen Meta / WRI (1 m) | Zittau, Baumhöhen | CC BY 4.0 | Quellenangabe |
| Poly Haven | Texturen (Asphalt, Wiese, Waldboden, Fels, Felswand, Bachgeröll usw.), Himmelsfoto Dolomiten (HDRI sunflowers_puresky), Rinde Laubbäume Sonneninsel ab 0.113.0 (bark_brown_02, Farbe + Normal-Map, über das EZ-Tree-Paket, `quelle/eztree/ez_rinde*.jpg`); Rinde Kiefer/Birke + Kiefernnadeln Baumvarianten ab 0.287.0 (über das EZ-Tree-Paket, Ursprung texturecan.com CC0, `quelle/eztree/bv_*.jpg`) | CC0 | keine, wird trotzdem genannt |
| Three.js, Supabase-Client, QR-Code-Bibliothek | Programmcode | MIT | Lizenzhinweis im Code bleibt erhalten |
| Eigene, im Spiel erzeugte Texturen und Modelle | Häuser, Fahrzeuge, Räder, Bäume, ab 0.108.0 Holzzäune der Sonneninsel (Form und Holzbild gerechnet, eigener Code), ab 0.104.0 Felsen der Sonneninsel (prozedural, eigener Code; Oberfläche mit dem Poly-Haven-Fels-Foto, CC0) | eigenes Werk | keine |
| MakeHuman (github.com/makehumancommunity/makehuman, Ordner `makehuman/data`) | Ab 0.30.0: unbekleidete Badegäste am Olbersdorfer See (`zs_fkk_*`, `zs_oben_*` in props/), gebaut mit `quelle/werkzeuge/fkk_figuren.py` aus Grundnetz hm08, Makro-Zielen, Skelett und Gewichten; Haut, Haare und Augen selbst gemalt. Ab 0.31.0 auch die bewegten Badegäste (`zs_anim.glb`, Schwimmen, Umdrehen, Aufsetzen, Gehen) mit `quelle/werkzeuge/bade_anim.py`, Badekleidung selbst gemalt. Nur Daten, kein MakeHuman-Programmcode (der ist AGPL). | CC0 1.0 (Assets seit 2020 ausdrücklich CC0, auch Ausgaben aus MakeHuman sind frei) | keine, wird trotzdem genannt |
| Freesound (freesound.org), nur Aufnahmen mit CC0 | Ab 0.74.1 Motorklänge der seltenen Fahrzeuge (sfx/, Ausschnitt gleichmäßiger Drehzahl, zur Schleife geblendet, 22 kHz mono): `e_sportw` = „Ferrari_motor_idle“ von jtvdb (Nr. 857147), `e_v8` = „mustang 9“ (Mustang GT500) von VacekH (Nr. 205511), `e_mrenn` = „sports_motorbike_motor_engine_r6“ (Yamaha R6, Fahrt) von bodhistone (Nr. 855305), `e_mchop` = „Harley Davidson RoadKing MCJ aftermarket pipes“ von valeriocn (Nr. 869327). Geholt über die Hörproben (MP3) am 06.12.2026, Lizenz je Seite geprüft. Im Spiel keine Markennamen. | CC0 1.0 | keine, wird trotzdem genannt |
| Higgsfield (Bild: GPT Image 2.6, 3D: Tripo H3.1, Töne: Mirelo SFX) | Autos ab 0.68.0 (erzeugt 05.12.2026): `veh_limo`, `veh_kompakt`, `veh_coupe`, `veh_mini`, `veh_alt` (props/, ohne Marken); Fahrzeuge ab 0.72.0 (erzeugt 05.12.2026, ohne Marken und Logos): `veh_cross`, `veh_stadt`, `veh_strom`, `veh_pickup`, `veh_bus`, `veh_kasten`, `veh_gelaende`, `veh_ober`, `veh_roadster`, `veh_oldie`, `veh_sport`, `veh_v8`, Motorräder mit Fahrer `veh_mrenn`, `veh_mchop` (props/), Motorklänge `e_sportw`, `e_v8`, `e_mrenn`, `e_mchop` (sfx/, Mirelo SFX, nur 0.72.0–0.74.0; seit 0.74.1 echte Aufnahmen, siehe Freesound); Dolomiten-Tiere ab 0.26.0: `alpkuh`, `gaemse`, `steinbock`, `murmel`, `yeti` (props/); Blattkarten ab 0.29.0: Zweigfotos Buche und Kiefer (erzeugt 21.11.2026), Eiche, Birke, Ahorn, Linde, Esche, Fichte (erzeugt 29.11.2026) (`texjpg/laub_*.jpg`); Rindenfotos `eiche`, `birke`, `buche`, `kiefer` (texjpg/); Olbersdorfer See ab 0.27.0: `zs_*` (Schaufelrad, Muschel, Wohnmobil, Wohnwagen, 2 Zelte, 6 Badegast-Figuren), Töne `dl_gaemse`, `dl_glocken`, `dl_steinbock`, `dl_adler`, `dl_yeti`, ab 0.34.0 `dl_dohle` (Alpendohlen) (sfx/) | Higgsfield-Nutzungsbedingungen 4.4 (Stand 23.10.2026): Higgsfield beansprucht keine Rechte an Ergebnissen und schränkt die kommerzielle Nutzung nicht ein, für alle Tarife (erzeugt mit Ultra, 27.11.2026). Keine Exklusivität; Higgsfield darf gespeicherte Ergebnisse zum Training nutzen. | keine Pflicht, im Spiel trotzdem genannt |

Weitere geprüfte, freie Quellen für später (noch nicht genutzt): ambientCG (CC0, Texturen), ShareTextures und cgbookcase (CC0), Quaternius und Kenney (CC0, einfache Modelle), Poly Haven Modelle (CC0, Felsen und Pflanzen als glTF), Freesound nur mit Filter CC0 (CC BY-NC dort nicht nehmen), LiDAR-Geländemodelle Provinz Bozen und Region Venetien (offen, Lizenz je Datensatz vor Nutzung prüfen).

## ⚠ Vor kommerzieller Nutzung klären oder ersetzen

| Punkt | Problem | Lösung |
|---|---|---|
| Open-Meteo (echtes Wetter) | Die kostenlose Schnittstelle ist nur für nicht-kommerzielle Nutzung. | Bei Verkauf: Bezahltarif von Open-Meteo oder echtes Wetter abschalten. |
| Geräusche von ElevenLabs | Kommerzielle Rechte gibt es nur für Töne, die mit einem Bezahltarif erzeugt wurden. Im kostenlosen Tarif: nicht kommerziell, mit Namensnennung. | Heiko prüft, mit welchem Tarif die Töne entstanden sind. Sonst neu erzeugen oder durch CC0-Aufnahmen ersetzen. |
| Polizei-Ansagen (edge-tts) | Nutzt die Vorlese-Stimmen von Microsoft Edge über eine inoffizielle Schnittstelle. Kommerzielle Nutzung ist nicht gedeckt. | Vor Verkauf mit einer lizenzierten Stimme neu erzeugen. |
| Ältere 3D-Modelle aus Higgsfield / Tripo (Fahrer, Wahrzeichen, Fahrzeuge, Zittauer Tiere) | Laut heutigen Higgsfield-Bedingungen (4.4) ist kommerzielle Nutzung in jedem Tarif erlaubt. Ob das auch für Modelle gilt, die vor dem 27.08.2026 unter älteren Bedingungen entstanden sind, ist nicht geprüft. | Vor Verkauf die damals gültigen Bedingungen prüfen oder die Modelle neu erzeugen. |
| Trikots und Namen | Keine echten Marken- oder Vereinslogos verwenden. | So beibehalten. |

## Nicht verwendet (bewusst)

- Google-, Esri-, Bing-Satellitenbilder und Google-Earth-3D-Modelle: Lizenz verbietet die Übernahme.
- Mapillary-Fotos: nur angesehen, um Häuser nachzubauen; keine Bilder im Spiel.
- Fertige 3D-Modelle der Dolomiten aus dem Netz: Herkunft meist Google Earth oder unklar. Das offene 10-m-Höhenmodell bringt mehr und ist sauber lizenziert.
- Zwift: nichts übernommen.

## Wo die Angaben im Spiel stehen

Startmenü, Reiter „Welt“, unten „Datenquellen und Lizenzen“. Bei neuen Quellen dort und hier ergänzen.
- Tankstellen (0.45.2): OpenStreetMap über Overture Maps 2026-11-18 (Orte gas_station, Tankstellendächer building=roof), ODbL. Darstellung ohne Markennamen und Logos.
- Ring-Gebäude (0.46.0): Grundrisse aus OpenStreetMap (ODbL), Höhen LoD2 Sachsen (GeoSN). Aussehen eigener Nachbau nach privaten Fotos/Kartenansichten als Anschauung; keine Bildausschnitte oder Texturen daraus im Spiel. Schriftzug Theater selbst gezeichnet.
