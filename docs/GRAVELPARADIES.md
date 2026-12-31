# Gravelparadies (Welt `gwelt`), Stand 0.483.0

Erfundene Welt nur für Gravelbike und Mountainbike (Heiko 28.12.2026 23:35 bis 29.12.2026 00:44). Wegegebiet 10 × 8 km, Landschaft 15 × 13 km, 155 km Wege, höchstens 6 %, zehn Runden (je zwei mit 10, 20, 30, 40, 50 km). Keine Autos, keine Alltagsradler, keine richtigen Häuser. Nur für Admins sichtbar, Wetter wie Zittau, Strava-Punkt im Meer.

## Daten und Bau

- Generator `quelle/werkzeuge/gravelwelt_bau.py` (Python mit numpy, scipy, PIL, shapely; rund 4 min) liest `quelle/gwelt/entwurf.npz` (Gelände und Wegenetz aus dem Entwurf) und schreibt `quelle/gwelt/*`. `build_gpu.py` macht daraus `gpu/data/gravelwelt.js` (4,2 MB).
- Gleiches Datenformat wie die Sächsische Schweiz. Im Code: `GWL(id)` = nur Gravelparadies, `SXL(id)` = Sächsische Schweiz oder Gravelparadies. Höhe im Spiel = Höhe über null − 250.
- Zusätzlich in `net.json`: `stege` (Bohlenwege mit Höhen je Meter), `orte` (Hütten, Bänke, Boote, Felsen …), `nass` (64 Matschstellen für `WPF`), `kraut` (10-m-Raster: 1 Moor, 2 Seggen, 3 wilde Wiese), `lakes` (126 Seen und Teiche).
- Wegarten: alle vorhandenen außer breitem Asphalt, neu `sf` 16 = weißer Schotter (Strade Bianche), 17 = Champagner-Schotter. `sf` 11 = Holzsteg.
- Erweitern: Neue Wege und Seen in den Entwurf, Generator laufen lassen, dann Bodenwellen neu wählen (siehe unten) und die Prüfungen am Ende dieser Datei.

## Module in `src.html` (Block `/*GWO-BEGIN*/ … /*GWO-END*/`)

| Modul | Inhalt | Alt-Schalter |
|---|---|---|
| `GWO` | Orte: Hütten, Bänke, Felsen, Boote, Dorf; baut in Zeitscheiben von 1,6 ms, nur in der Nähe | `OLD_GWO`, `OLD_GWHUETTEN`, `OLD_GWFELS`, `OLD_GWDORF` |
| `GWO.S` | Holzstege, Rad fährt auf den Bohlen; seit 0.448.0 klingen sie mit `RTON` (`r_holz`), `GWH` klopfende Bohlen nur noch als Rückweg | `OLD_GWSTEG`, `OLD_BRETTERTON`, `OLD_GWKLOPF` |
| `RTON.netz` | Rollgeräusch auf Schotter, Erde und Laub je Belag (seit 0.450.0), Regler `RTON.GR` | `OLD_REIFENNETZ` |
| `GWS` | Schilf an Ufern und Stegen | `OLD_GWSCHILF` |
| `HRD` | Weidetiere und Hasen an allen Wegen (0.560.0, auch Sächsische Schweiz und Dreiländereck): feste Weiden je Feld von 560 m, sichtbar ab 720 m, Tiere aus einem Vorrat | `OLD_HERDE` |
| `WLD` | Wildtiere (0.575.0, Wunsch Heiko 31.12. 20:52): Weiden mit Koniks, Schafen, braunen Kühen, Wisenten; dazu Hirschrudel, Rehe, Elch, Wildschweine, Fuchs, Kraniche im Moor. Wild steht jeden Tag woanders und läuft weg, Wege bleiben frei | `OLD_WLD` |
| `GWR` | Moor- und Wiesenpflanzen (Heide, Wollgras, Seggen, Blumen), 60 m um den Fahrer | `OLD_GWKRAUT` |
| `GWP` | Spiegelung der Ufer im Wasser: je See ein kleines Bild mit Entfernung, Höhe und Farbe der Baumreihe je Himmelsrichtung, im Wasser-Shader gerechnet; nichts wird doppelt gezeichnet. Seit 0.477.0 nur noch für Seen, die nicht der Hauptsee im Bild sind | `OLD_GWSPIEGEL` |
| `DUR.weich` | Hinterrad rutscht kurz auf Matsch (`W1`) und bergauf auf nassem Boden (`W2`) statt ab 15 % | `OLD_DURW` |
| `gwnMat`, `gwnNetz` | „Weiche Büschel“ (0.451.0): Kraut und Schilf wachsen und schrumpfen im Shader stufenlos mit der Entfernung. **Regel (Heiko 29.12. 08:14/08:21): neben der Strecke darf nichts sichtbar auf- oder abgebaut werden.** Auswahl immer 5 bis 12 m weiter als sichtbar | `OLD_GWWEICH` |
| `wgnStoss`, `wgnBogen` | Übergänge zwischen zwei Wegarten und ausgefahrene Bögen an Abzweigen (0.451.0); Stege (`sf` 11) behalten ihre Kante, so gewollt | `OLD_GWUEBER` |
| `gwRille`, `gwBald` | Fahrer in der rechten Radspur statt auf der Grasmitte, vor schmaleren Wegen rechtzeitig zur Mitte (0.451.0) | `OLD_GWSPUR` |
| `KGW` (`kgwLayer`, `kgwGrund`, `kgwPaint`) | Karte und Minikarte (0.453.0): Landnutzung, Seen, alle Wege. **Hütten, Bänke, Rastplätze und Überraschungen nie einzeichnen** | `OLD_KARTEGW` |
| Farben | weißer und Champagner-Schotter, Uferschlamm | `OLD_GWFARBE` |

Pfützen und Matsch kommen aus `WPF` (0.444.0), Bodenwellen aus `KUP_DEF.gwelt` (51 Plätze), Baumstämme aus `AST` (1 bis 2 je Runde).

## Überraschungen (Heiko erst nach seiner Fahrt verraten; nie in Spielertexte, Vorschau oder Projektchat)

Sein Auftrag 29.12. 00:38: „überrasche mich mit ein paar Dingen“, „so einbauen, dass man es zur Not wieder rausnehmen kann“. Jede hat einen eigenen Schalter:

- Von ihm gewünscht: Angler (Boot, Steg, Schilf) `OLD_GWANGLER`, springender Karpfen `OLD_GWKARPFEN`, Kletterer am Fels `OLD_GWKLETTER`.
- Claudes Ideen: alte Grubenloren `OLD_GWLORE`, Steinmännchen `OLD_GWSTEIN`, Heißluftballon `OLD_GWBALLON` (seit 0.455.0 Modul `GWB` in allen Welten, zufällig nach Zeit und Ort), Glühwürmchen am Abend im Moor `OLD_GWGLUEH`, ziehende Kraniche `OLD_GWKRAN`, Ruine mit Efeu (Ort `ruine`).

## Rastplätze, Zeltplatz und Übernachten (0.455.0)

Wunsch Heiko 29.12. 07:46/07:47: „ab und zu an Seen … sogenannte Shelter … mit einer Feuerstelle und allen drum und dran … Campingplatz, wo schon ein paar Bikepacker sind“, Übernachten „als Easter Egg … nur wenn man an einen Shelter direkt dran Pause macht“, „man kann es zu jeder Zeit beenden, wenn man wieder auf Pause drückt“. **Übernachten ist eine Überraschung: nie in Spielertexten, Vorschau oder Projektchat verraten.** Code zwischen `/*GSH-BEGIN*/` und `/*NAR-BEGIN*/`; Plätze, Lichtungen und Stichwege setzt der Generator.

| Teil | Was | Aus |
|---|---|---|
| Shelter | offene Holzhütten am Wasser mit Bikepackern | `OLD_GWSHELTER` |
| Zelte, Zeltplatz | Kuppel- und Tunnelzelte, Räder, Trampelpfade | `OLD_GWZELT` |
| `GWF` | Feuerstelle: Flamme, Funken, Rauch, Schein auf dem Boden (kein eigenes Licht) | `OLD_GWFEUER` |
| `GWM` | Gäste am Platz | `OLD_GWCAMPER` |
| `NAR` | Nacht im Shelter: Pause direkt am Platz, beenden mit Pause | `OLD_GWNACHT` |

## Boden der Wege gegen das Grobgelände (0.455.0)

`gwHuelle` senkt das grobe Netz (28 m) im Umkreis von 2,6 km um alle Wege unter das feine Gelände, sonst schaut es an Kachelrändern als Wiese über den Weg. Nach jeder Änderung an Höhen oder Wegen `tests/tgwelt_grob_snip.js` (Soll: verdeckt 0). `terrainH`/`dlHull` dafür nicht anfassen (Schlüssel der Dolomitenhülle).

## Felsenschlucht (0.458.0)

Wunsch Heiko 29.12. 10:37, „richtig massiv … mittendrin durchfahren … durchschlängeln“. Weg mit Index 66 (`SW`) im Generator, Abschnitt „Felsenschlucht“: `SA`/`SE` Anfang und Ende, `weite()` Breite, `hW` Wandhöhe, Kessel in der Mitte, zwei Engstellen. Ausgabe `net.schlucht = {st, d:[[ax,az,nx,nz,pm,oM,oP,yWeg,hWand] …], eng, kessel}`.

| Teil | Was | Aus |
|---|---|---|
| `SCH` | Wände (Pfeiler, Bänke, Klüfte), Farne und Moos (`schFarn`), Kamera zwischen den Wänden (`schKam`) | `OLD_GWSCHLUCHT` |
| `schTor` | verkeilte Blöcke über der Engstelle (**Überraschung, erst nach seiner Fahrt verraten**) | `OLD_GWTOR` |

- Das Spiel glättet die Wege und schneidet Bögen bis 0,89 m ab: Steine und Wände brauchen diesen Zuschlag (Steine mindestens 2,7 m plus Größe von der Wegmitte).
- `schHit` muss vor jeder Streuung gefragt werden (`saxFelsHit` tut das), Pfützen lassen die Schlucht aus (`wwSpot`).
- Prüfung `tests/tschlucht_snip.js`: Abstand zum Fels, Gelände vor der Wand, Kamera in fünf Einstellungen und beiden Richtungen, Steine und Bäume am Weg.

## GPS-Lage (0.458.1)

Heiko 29.12. 11:59: „Könntest du dir eine Insel irgendwo aussuchen, die ungefähr die Topografie und die Größe hat“. Gewählt: **Anticosti** (Kanada, Sankt-Lorenz-Golf, 222 mal 56 km, rund 200 Einwohner, Nadelwald, Moor, Schotterstraßen, Vauréal-Schlucht). Weltmitte 49,40° N, 63,05° W als `GEO.gwelt`; dort liegt das echte Gelände auf der 50-km-Runde zwischen 183 und 294 m (Median 245), im Spiel 201 bis 355 m (Median 239), kein Punkt im Wasser. `net.lat0/lon0` bleibt auf dem alten Wert: `D.lat0<48` schaltet die Kurvenglättung. Strava zeigt virtuelle Fahrten unabhängig vom Ort in der Zeitzone des Fahrers (an seinen Sonneninsel-Fahrten geprüft).

## Einkehr am See (0.466.0)

Wunsch Heiko 29.12. 11:39/11:40. Vier Plätze im Generator als `['einkehr', x, z, yaw, hb, art]` in `net.orte` (Wege 3, 85, 125, 88), Gelände dort eingeebnet. `art` bestimmt Fensterläden und Lack des Pickups. Die Kaffeepause (Pause direkt vor der Hütte) ist **Überraschung**, nie verraten; Hütte und Pickup darf man zeigen.

| Teil | Was | Aus |
|---|---|---|
| `GEK` (`gekBau`) | Hütte, Vorplatz, Geländer, Tische, Schirm, Tafel, Lichterkette; Rahmen u längs des Wegs, v zur Hütte, Dielen `GEK.DK` 4,5 cm hoch | `OLD_GWEINKEHR` |
| `gekPickup`, `gekStaub` | Pickup (Modell aus dem Straßenverkehr), Lack je Platz (`GEK.LK`), Staub von unten | `OLD_GWPICKUP`, `OLD_GWPICKSTAUB` |
| `gekLeben`, `gekWeg` | hängt das Leben des Inselcafés (`CAF`) an den nächsten Platz und wieder ab: Gäste, Räder, Bedienung, Tassen, Mitfahrer | `OLD_CAFE`, `OLD_CAFEBOT` |
| `CAF.gm`, `CAF.gu` | warmer Schein im Dunkeln: Räume addierend, Wand und Boden verstärkend (Maserung bleibt), kein eigenes Licht | |
| `gwAutolos` | keine Automodelle, leerer Verkehr in dieser Welt | `OLD_GWAUTOS` |

- `TRAFFIC.entlasten` leert die Geometrie nicht genutzter Automodelle: `veh_n_pickup` ist davon ausgenommen, sonst ist der Pickup unsichtbar.
- Prüfungen im Zeitraffer (`__STEP` ohne Zeichnen) lassen Mitfahrer in engen Ecken scheinbar 9 m springen, weil `NL` das Tempo aus der echten Uhr nimmt. Kein Fehler im Spiel.
- `tests/tgwelt_luecke_snip.js` meldet die Stege als Lücken, weil sie eigene Bohlen haben.

## Echte Spiegelungen (0.477.0, Modul `SPG`)

Wunsch Heiko 29.12. 12:54. `GWP` kennt je See nur ein grobes Bild je Himmelsrichtung, darin fehlten Boot, Steg, Hütte, und hinter Landzungen lag grüne Fläche im Wasser. Jetzt:

| Teil | Was |
|---|---|
| `spgSuche` | alle 0,16 s: welcher See nimmt am meisten Bild ein (Fächer aus Punkten, Gelände und Wald verdecken), Wechsel erst ab dem 1,4-fachen, weich über 0,4 s; kurz verdeckt bleibt er 2 s |
| `spgKamera` | gespiegelte Kamera, blickt waagerecht mit schiefem Ausschnitt, der genau die gespiegelten Sehstrahlen umfasst; vordere Ebene = Wasser minus 12 cm |
| `spgListe`, `SPG.OHNE` | was im Spiegelbild fehlt: Gras, Kraut, Blüten, Wegrand, Schilder, Straßenmöbel, Schilf ab 170 m |
| `spgSpar`, `SPG.D` | gröberer Index auf dieselben Eckpunkte, nur für diesen Durchgang eingesetzt: ferne Bäume 66 auf 14 Dreiecke, Gelände jede zweite Reihe, Schilf jeder zweite Halm, Rinde wie Stufe 2 |
| `spgFarbe` | im Wasser-Shader: Wasserpunkt mit Wellenversatz ins Spiegelbild; Versatz wächst mit der Entfernung des Ufers (aus `GWP`, über drei Richtungen gemittelt) |
| Takt | jedes zweite Bild (`SPG.TAKT`), bei Lastbremse jedes dritte; bei Sprung oder schneller Drehung sofort |

- Seit 0.526.0 nutzen alle Welten mit Seen dieselbe Technik (Modul `SPW` in `src.html`: Seen anmelden, Auswahl, Sparliste `spwOhne`; Uferbewuchs `SUF`; Eis `eisFeld`/`eisM`). Änderungen an `SPG`, `GWP`, `GWS`, `seeWaterMat`, `gweUeber` wirken überall, Test `tests/tspiegel_snip.js`.
- Aus: `OLD_GWSPIEGELBILD` (dann überall `GWP`), auf Grafik Niedrig/MINI nie an. Fehler schalten es für die Fahrt ab (`SPG.aus`, Warnung „spiegelbild“).
- **Falle:** ein getauschter `geometry.index` wird auf WebGPU nicht von selbst hochgeladen, darum `renderer._attributes.update(index,2)`. Im WebGL-Rückfall fällt das nicht auf, immer mit `WG=1` prüfen (`SPG.aus` muss 0 sein).
- **Falle:** Uferentfernung nie direkt mit dem Wellenstrahl abfragen, das gibt harte Kanten und Punkte im Wasser.
- `gwRing`: die Netzdaten verlangen eine Hauptrunde, im Gravelparadies ein 1-km-Ring weitab der Wege. Er wurde mit 16.000 Punkten als Straße samt Böschung gebaut. Jetzt mit 64 Punkten gerechnet und weggeworfen. Alt `OLD_GWRING`.

## Zugefrorene Teiche (0.483.0, Modul `GWE`)

Wunsch Heiko 29.12. 13:31 und 13:35. Jahreszeit Winter (`SZN.opt`). Alle Wasserflächen (`see`, 120 Stücke) bekommen das Material `see_eis`: derselbe Wasser-Shader (`seeWaterMat(…,true)`) mit Eis darüber.

| Teil | Was |
|---|---|
| `gweFeld` | Dicke des Eises: Größe des Sees (steckt schon als `fe` in den Eckpunkten, s = fe / 1,3 = Kantenlänge) + flaches Ufer + Rauschen; unter 0 ist offen |
| `gweUeber` | Aussehen: vom Wind gestreifter Schnee (Menge = `SNOW.a`, auf dünnem Eis keiner), dunkles bis milchiges Eis, Risse, heller Reif am Rand der Löcher |
| `gweRuhe` | auf zugefrorenen Seen fast keine Wellen, damit die Löcher ruhig spiegeln |
| `gweOffen` | Gewicht für `spgSuche`: bis 60 m Kantenlänge kein eigenes Spiegelbild |
| `gweZu` | auf zugefrorenen Teichen (unter 230 m) sitzt niemand am Steg oder im Schilf, im Winter springt auch nichts aus dem Wasser |
| `gweStep` | Wechsel der Jahreszeit während der Fahrt |

- Anteil offen (gemessen, `tgwelt_eisoffen_snip.js`): 50 m 0 %, 100 m 2 bis 5 %, 150 m rund 15 %, 196 m 45 %, 261 m 76 %, ab 360 m 97 %.
- Kosten in der Cloud: Bildzeit am Teich gleich wie mit Wasser (im Mittel 696 gegen 696 ms im Software-Zeichner), Dreiecke und Speicher unverändert.
- Ufer: Das Geländenetz hat 10-m-Maschen, darum ist die Uferlinie in Wahrheit eine gerade Zackenlinie. Auf dem hellen Eis fiel das auf. Das Eis endet jetzt ausgefranst (`uk`, bis 0,5 m Tiefe, per `alphaTest`), darunter kommt der Boden durch. Dafür steht in dieser Welt im sonst ungenutzten Eckpunktwert `wk` die Tiefe mit Vorzeichen; `dep` ist an Land auf 0 gekappt und am Ufer deshalb nie 0.
- **Falle:** Winterbilder immer mit `JZ=winter` starten. Wird die Jahreszeit erst im laufenden Spiel umgestellt, bleiben Schilf und Kraut grün.
- **Falle:** Überlastete Testsitzungen lassen Bilder aus (`LAST.st`), `__pic` liefert dann Schwarz: Bild wiederholen, bis die Datei größer als 6 kB ist.

## Fallen

- `lwHide` blendet neue Objektarten bis zu 6 s aus: Kurze Ereignisse (Karpfen) vorher anlegen und unter dem Gelände parken.
- Der Wasserspiegel liegt 25 cm über dem Wert in `lakes`.
- Fahrertempo ist `meP.v`, `S.v` gibt es nicht.
- Nach Änderungen an Runden, Wegen oder Höhen die Bodenwellen neu wählen: `tkup_orte_snip.js`, `tast_runden_snip.js`, `werkzeuge/kuppen_wahl.py --fuellen --staemme`, dann `tkup_netz_snip.js`.
- Felsen: 34 große Gruppen (`orte` fels) und im Felsenwald alle gut 100 m Blockfelder, kleine Gruppen oder ein Durchlass zwischen zwei Türmen (`fels2`, eigene Zufallszahlen im Generator).
- `waysNear` lässt Brücken aus: Alles, was Pflanzen setzt, muss zusätzlich `gwoIn` fragen, sonst wächst Gras durch die Bohlen (`gwoBohlen`).
- Runden 6 und 9 kreuzten sich im Entwurf selbst; gelöst durch Abkürzungen im Generator.
- Schwarze Baumklumpen in Nahbildern entstehen nur durch die versetzte Prüfkamera.
- Übergangsstreifen der Wege tragen `uv.x` von 0 bis −1, normale Wegnetze 0 bis 1 (0 oder 1 am Rand = liegt auf einem anderen Weg und blendet aus). `uv.x` genau 0 auf einem Streifen macht ihn unsichtbar.
- Prüfungen dazu: `tgwelt_rand_snip.js` (liegt die Fahrlinie überall auf einem gezeichneten Weg? −9 = Steg), `tgwelt_sprung_snip.js` (Sprünge der Pflanzen), `tgwelt_auf_snip.js` (was taucht sonst auf), `tgwelt_oben_snip.js` (Schrägbilder).
