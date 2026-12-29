# Gravelparadies (Welt `gwelt`), Stand 0.446.0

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
| `GWR` | Moor- und Wiesenpflanzen (Heide, Wollgras, Seggen, Blumen), 60 m um den Fahrer | `OLD_GWKRAUT` |
| `GWP` | Spiegelung der Ufer im Wasser: je See ein kleines Bild mit Entfernung, Höhe und Farbe der Baumreihe je Himmelsrichtung, im Wasser-Shader gerechnet; nichts wird doppelt gezeichnet | `OLD_GWSPIEGEL` |
| `DUR.weich` | Hinterrad rutscht kurz auf Matsch (`W1`) und bergauf auf nassem Boden (`W2`) statt ab 15 % | `OLD_DURW` |
| Farben | weißer und Champagner-Schotter, Uferschlamm | `OLD_GWFARBE` |

Pfützen und Matsch kommen aus `WPF` (0.444.0), Bodenwellen aus `KUP_DEF.gwelt` (51 Plätze), Baumstämme aus `AST` (1 bis 2 je Runde).

## Überraschungen (Heiko erst nach seiner Fahrt verraten; nie in Spielertexte, Vorschau oder Projektchat)

Sein Auftrag 29.12. 00:38: „überrasche mich mit ein paar Dingen“, „so einbauen, dass man es zur Not wieder rausnehmen kann“. Jede hat einen eigenen Schalter:

- Von ihm gewünscht: Angler (Boot, Steg, Schilf) `OLD_GWANGLER`, springender Karpfen `OLD_GWKARPFEN`, Kletterer am Fels `OLD_GWKLETTER`.
- Claudes Ideen: alte Grubenloren `OLD_GWLORE`, Steinmännchen `OLD_GWSTEIN`, ferner Heißluftballon `OLD_GWBALLON`, Glühwürmchen am Abend im Moor `OLD_GWGLUEH`, ziehende Kraniche `OLD_GWKRAN`, Ruine mit Efeu (Ort `ruine`).

## Fallen

- `lwHide` blendet neue Objektarten bis zu 6 s aus: Kurze Ereignisse (Karpfen) vorher anlegen und unter dem Gelände parken.
- Der Wasserspiegel liegt 25 cm über dem Wert in `lakes`.
- Fahrertempo ist `meP.v`, `S.v` gibt es nicht.
- Nach Änderungen an Runden, Wegen oder Höhen die Bodenwellen neu wählen: `tkup_orte_snip.js`, `tast_runden_snip.js`, `werkzeuge/kuppen_wahl.py --fuellen --staemme`, dann `tkup_netz_snip.js`.
- Felsen: 34 große Gruppen (`orte` fels) und im Felsenwald alle gut 100 m Blockfelder, kleine Gruppen oder ein Durchlass zwischen zwei Türmen (`fels2`, eigene Zufallszahlen im Generator).
- `waysNear` lässt Brücken aus: Alles, was Pflanzen setzt, muss zusätzlich `gwoIn` fragen, sonst wächst Gras durch die Bohlen (`gwoBohlen`).
- Runden 6 und 9 kreuzten sich im Entwurf selbst; gelöst durch Abkürzungen im Generator.
- Schwarze Baumklumpen in Nahbildern entstehen nur durch die versetzte Prüfkamera.
