# Region-Objekte Dreiländereck (0.211.0)

Quelle: OpenStreetMap (ODbL), Abruf 11.12.2026 über Overpass, Werkzeug `quelle/werkzeuge/region_objekte.py` (holen/packen in der Sandbox, `fertig` lokal) → `quelle/regionen/nord/objekte.json` (window.RGOBJ). Gilt für Region Nord außerhalb des Zittau-Rechtecks (dort bleiben zg2/osm_obj.json, Kacheln und ZG_FUEL). Schalter alt: `window.OLD_RGOBJ`.

## Mengen und was daraus im Spiel wird

| Art | Anzahl | Im Spiel |
|---|---|---|
| Parkplatzflächen (amenity=parking, geschlossen) | 3255 | ZO-Zelle wie Zittau: Belag, geparkte Autos (Rasen-/Tiefgaragen ohne Belag) |
| Unterstände als Fläche | 938 | ZO-Zelle (Dach) |
| haltestelle (Punkte) | 2077 | Haltestellenmast mit Schild (ZO), Wartende im Alltag (altStops) |
| laterne (Punkte) | 2916 | Laternenmodell (ZO) + Nachtlicht (LAMP.real); ergänzte Dorflaternen entfallen bis 48 m um echte |
| bench (Punkte) | 4995 | Bank (ZO) |
| waste (Punkte) | 1526 | Papierkorb (ZO) |
| shelter (Punkte) | 386 | Unterstand (ZO) |
| Zaun Typ 0 Maschendraht/Metallzaun | 459 | gtFenceGen beim Kachelladen |
| Zaun Typ 1 Holz-/Gartenzaun | 2005 | gtFenceGen beim Kachelladen |
| Zaun Typ 2 Mauer | 1066 | gtFenceGen beim Kachelladen |
| Zaun Typ 3 Stützmauer | 533 | gtFenceGen beim Kachelladen |
| Zaun Typ 4 Leitplanke | 59 | gtFenceGen beim Kachelladen |
| Hecken (Linien) | 2125 | Strauchpunkte alle 3,2 m (Art 6), Baumbau der Kachel |
| Tankstellen | 111 | zgFuelBuild je 2-km-Kachel (Dach, Zapfinseln, Preismast); Dach-Kasten aus den Hausdaten entfällt |

## Ausgelassen (mit Grund)

- 714 Haltestellenpunkte: bus_stop- und platform-Punkt derselben Haltestelle (≤20 m) zusammengefasst, Name bleibt.
- 15 Tankstellen: schon in ZG_FUEL (werkzeuge/tankstellen.py, ≤45 m).
- 121 Zaunlinien: Mitte im Zittauer Kachelausschnitt (kacheln.py hat sie schon).
- Brennstoffhändler (Name mit „Brennstoff“, „palivov…“, „směnárna“) sind keine Tankstellen.
- Parkplätze als offene Linie oder Punkt: keine Fläche, nicht gebaut; Flächen über 25 ha: kein Belag (wie Zittau).
- Laternen: keine neuen ergänzten Laternen, nur Abgleich (seit 0.200.0 regional vorhanden).

## Tankstellen (x, z, Länge, Breite, Farbe, Dach)

Farben ohne Marken: b blau (Aral), g grün (BP/MOL/Benzina), r rot (Esso/Orlen/Robin), w neutral.

- -21598, 5411 · 13×12 m · r · Dach aus OSM
- -18349, -1243 · 15×15 m · w · Dach aus OSM
- -23578, 5828 · 20×16 m · r · Dach aus OSM
- -16033, -6068 · 20×16 m · r · Dach aus OSM
- -11146, -11067 · 15×14 m · w · Dach aus OSM
- -11257, -10392 · 12×8 m · w · Dach aus OSM
- -12779, -9004 · 14×9 m · r · ohne Dach (Größe geschätzt)
- -8930, -6741 · 11×7 m · w · Dach aus OSM
- -10908, -2629 · 21×11 m · r · Dach aus OSM
- -8836, -6507 · 14×9 m · w · ohne Dach (Größe geschätzt)
- -12651, -8780 · 36×19 m · w · Dach aus OSM
- 5984, -3271 · 14×9 m · w · ohne Dach (Größe geschätzt)
- 14796, 3652 · 22×20 m · g · Dach aus OSM
- 15653, 4062 · 20×15 m · r · Dach aus OSM
- 16462, 4806 · 19×8 m · r · Dach aus OSM
- 7481, -4926 · 22×7 m · w · Dach aus OSM
- 12712, -10649 · 29×8 m · w · Dach aus OSM
- 21155, 1265 · 10×7 m · r · Dach aus OSM
- 15123, -7108 · 44×18 m · r · Dach aus OSM
- 15949, -6618 · 30×8 m · w · Dach aus OSM
- 20795, 4983 · 14×9 m · w · ohne Dach (Größe geschätzt)
- 14994, -5364 · 21×14 m · w · Dach aus OSM
- -19939, -19388 · 15×8 m · w · Dach aus OSM
- -20174, -19501 · 15×7 m · g · Dach aus OSM
- -31084, -14753 · 22×19 m · w · Dach aus OSM
- -20298, -20236 · 18×8 m · w · Dach aus OSM
- -17896, -27712 · 9×9 m · r · Dach aus OSM
- -20146, -17258 · 14×9 m · g · ohne Dach (Größe geschätzt)
- -28590, -15693 · 19×8 m · w · Dach aus OSM
- -29251, -15679 · 29×9 m · w · Dach aus OSM
- -25636, -12518 · 14×9 m · w · ohne Dach (Größe geschätzt)
- -31471, -16430 · 12×9 m · w · Dach aus OSM
- -28975, -15941 · 24×14 m · r · Dach aus OSM
- -19385, -16994 · 23×19 m · r · Dach aus OSM
- -18799, -17198 · 12×7 m · w · Dach aus OSM
- -20538, -20407 · 14×7 m · w · Dach aus OSM
- -29880, -27151 · 20×17 m · w · Dach aus OSM
- -21723, -27458 · 21×19 m · b · Dach aus OSM
- -22166, -22819 · 21×19 m · w · Dach aus OSM
- -26048, -27653 · 15×12 m · w · Dach aus OSM
- -16946, -23548 · 14×9 m · w · ohne Dach (Größe geschätzt)
- -24672, -16272 · 14×9 m · w · ohne Dach (Größe geschätzt)
- -23856, -22774 · 18×16 m · r · Dach aus OSM
- -6055, -28450 · 36×23 m · w · Dach aus OSM
- -890, -19649 · 19×13 m · w · Dach aus OSM
- -12387, -13143 · 30×21 m · r · Dach aus OSM
- -5576, -26067 · 22×20 m · w · Dach aus OSM
- -13315, -25477 · 14×9 m · w · ohne Dach (Größe geschätzt)
- -12725, -12634 · 14×9 m · w · Dach aus OSM
- -13429, -11827 · 20×9 m · w · Dach aus OSM
- -11615, -16780 · 29×6 m · w · Dach aus OSM
- -4911, -28184 · 26×9 m · w · Dach aus OSM
- -9974, -14931 · 21×7 m · w · Dach aus OSM
- -13760, -20761 · 23×22 m · w · Dach aus OSM
- -8708, -16337 · 26×23 m · b · Dach aus OSM
- 10051, -21022 · 14×9 m · w · ohne Dach (Größe geschätzt)
- 16381, -23242 · 23×11 m · g · Dach aus OSM
- 22060, -20286 · 18×8 m · r · Dach aus OSM
- 17165, -23655 · 29×13 m · w · Dach aus OSM
- 22431, -25505 · 20×17 m · w · Dach aus OSM
- -21356, -35843 · 21×16 m · w · Dach aus OSM
- -25674, -43127 · 14×9 m · w · ohne Dach (Größe geschätzt)
- -22824, -36887 · 14×9 m · w · ohne Dach (Größe geschätzt)
- -18269, -38238 · 14×9 m · w · ohne Dach (Größe geschätzt)
- -19542, -44810 · 12×10 m · w · Dach aus OSM
- -26149, -33287 · 14×9 m · w · ohne Dach (Größe geschätzt)
- -23298, -36647 · 29×23 m · b · Dach aus OSM
- -20180, -36596 · 22×18 m · b · Dach aus OSM
- -20021, -37688 · 28×20 m · w · Dach aus OSM
- -20269, -37862 · 14×9 m · b · ohne Dach (Größe geschätzt)
- -18873, -35971 · 31×23 m · w · Dach aus OSM
- -21786, -36783 · 12×8 m · w · Dach aus OSM
- -21076, -32673 · 18×18 m · w · Dach aus OSM
- -28950, -36587 · 24×11 m · w · Dach aus OSM
- -23723, -36735 · 25×20 m · r · Dach aus OSM
- -26099, -38589 · 14×9 m · w · ohne Dach (Größe geschätzt)
- 2153, -31567 · 20×20 m · w · Dach aus OSM
- -3973, -30632 · 14×9 m · w · ohne Dach (Größe geschätzt)
- 2473, -41338 · 14×9 m · w · ohne Dach (Größe geschätzt)
- -9989, -46112 · 16×11 m · w · Dach aus OSM
- 20536, -36375 · 20×19 m · w · Dach aus OSM
- 17117, -32942 · 25×17 m · w · Dach aus OSM
- 16349, -34892 · 30×18 m · b · Dach aus OSM
- 20242, -34202 · 12×11 m · r · Dach aus OSM
- 20286, -34569 · 36×13 m · w · Dach aus OSM
- 16166, -35426 · 40×15 m · w · Dach aus OSM
- 11391, -41823 · 15×7 m · b · Dach aus OSM
- 21280, -34218 · 16×12 m · r · Dach aus OSM
- 4739, -44570 · 19×15 m · w · Dach aus OSM
- 18773, -34416 · 21×18 m · g · Dach aus OSM
- 20349, -34030 · 42×6 m · w · Dach aus OSM
- 18918, -32821 · 33×8 m · r · Dach aus OSM
- 18314, -33636 · 20×12 m · g · Dach aus OSM
- 19640, -33584 · 15×11 m · r · Dach aus OSM
- 19360, -30888 · 20×14 m · r · Dach aus OSM
- 21183, -44198 · 15×9 m · w · Dach aus OSM
- 20283, -41983 · 11×6 m · w · Dach aus OSM
- 21848, -37363 · 40×21 m · r · Dach aus OSM
- 18389, -33410 · 22×6 m · w · Dach aus OSM
- 20288, -34775 · 61×12 m · w · Dach aus OSM
- 20642, -36800 · 14×9 m · w · ohne Dach (Größe geschätzt)
- 20248, -34841 · 65×11 m · w · Dach aus OSM
- 20104, -35205 · 18×10 m · w · Dach aus OSM
- 20477, -36229 · 14×9 m · w · ohne Dach (Größe geschätzt)
- 19335, -33518 · 15×8 m · w · Dach aus OSM
- 18964, -33231 · 31×18 m · w · Dach aus OSM
- 8893, -32847 · 20×15 m · w · Dach aus OSM
- 18413, -31491 · 14×9 m · w · ohne Dach (Größe geschätzt)
- 14177, -33117 · 41×19 m · b · Dach aus OSM
- 20174, -33105 · 60×11 m · w · Dach aus OSM
- 20722, -36897 · 33×16 m · g · Dach aus OSM
