# Gravelrunden Dreiländereck (0.400.0): Suche, Wegpunkte, Rastplätze

Alle Skripte arbeiten in `/tmp/gr` (Ordner dorthin kopieren, `mkdir out pool`). Ausgeliefert wird nur, was `eintrag.py` (Rundeneinträge für `RD_DEF.zittau`) und `rast.py` (`quelle/regionen/nord/rast.json`) schreiben.

1. **Netz:** `dump.js` über `quelle/tests/tbau.js` (W=zittau, BIKE=gravel) → `out/dump.json` (Knoten, Kanten mit Art, Belag, Länge, Punkten).
2. **Kartendaten:** `ovh.py` (Overture, öffentlich auf S3) → `land.parquet`, `use.parquet`, `water.parquet`, `infra.parquet`; `acc.py` (Radverbote, Namen, Wegegrad je Kante), `land.py` (Raster 20 m Wald/Feld/Wiese/Wasser/Ort), `poi.py` (Hütten, Rastplätze, Aussichten, Teiche).
3. **Schleifennetz:** `se.py` → `se.json` (Überkanten ohne Sackgassen, mit Landschaft und Gravelanteil).
4. **Suche:** `lauf3.sh` ruft `s3.js` je Gebiet und Länge auf → `pool/`. Kosten: wenig Straße, lange Stücke auf demselben Weg, Wald/Wiese/Wasser/Aussicht, keine Bögen unter 900 m, wenig Doppeltes.
5. **Auswahl:** `wahl.js` → `final.json` (je Gebiet und Länge genau eine Runde, möglichst wenig gemeinsame Strecke). `karte.py` malt Bögen zum Ansehen.
6. **Umwege** um zu steile Kanten: `umweg.js` (im Spiel) + `umweg_ein.py`.
7. **Namen/Startorte:** `namenwahl.py final.json` → `namenwahl.json`, `start.json`.
8. **Wegpunkte:** `wplauf.sh final.json wpf.json` (`wpin.js` + `wp.js` im Spiel): kleinste Liste, mit der `rdgBuild(w,'gx',0,lg)` genau diese Kanten baut. Muss für alle 50 „genau“ melden. **Neu nötig, sobald sich Netz oder `rdgFac` 'gx' ändern.**
9. **Einträge:** `eintrag.py final.json wpf.json` → `eintraege.txt` (in `RD_DEF.zittau` einsetzen).
10. **Rastplätze:** `rast.py final.json` → `rast.json`: Hütten, Rasttische und Rastplätze aus OSM (mit Namen) und eigene Bänke/Hütten/Tische an Aussichten, Teichen und Waldrändern der 50 Runden. `build_gpu.py` mischt sie in die Straßenmöbel.
11. **Prüfen:** `quelle/tests/tgx_snip.js` (Kopf lesen; Gravelbike und Mountainbike).

## Wenn sich das Wegenetz ändert (Test meldet falsche Länge, Kehrtwende oder „nicht gebaut“)

Neue Suche ist nicht nötig: `dump.js` neu laufen lassen, dann `python3 umziehen.py out/dump.json` (überträgt `runden_kanten.json` auf das neue Netz und meldet Lücken und Umwege), `wp.js` mit der ausgegebenen `wpin.json` (Schritt 8, muss „genau 50 von 50“ melden), `eintrag.py`. Danach `runden_kanten.json` mit den neuen Kanten speichern.

`runden_kanten.json` = die ausgelieferten 50 Runden (Stand 0.400.0): Startort und je Kante Anfangsknoten x, z und Länge, unabhängig von Kantennummern.
