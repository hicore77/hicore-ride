# Arme, Hände, Kleidung und Lenker der Ich-Perspektive (seit 0.484.0)

Baut `quelle/ich/` (ich.bin und Bilder). `build_gpu.py` kopiert das nach `gpu/data/`, geladen wird es erst bei der ersten Ich-Perspektive (Modul `ICH` in `src.html`).

**Vorbereitung (Pfade sind fest):** diesen Ordner nach `/tmp/arm` kopieren, `ergebnis/*.pkl` dazu. Grundkörper: npm-Paket `ara3d-data` 1.4.0 (Daten aus MakeHuman, CC0) nach `/tmp/mh/n/ara3d-data/package/` auspacken, Hautbild daraus als `/tmp/mh/skin.png` ablegen. Braucht `python3-numpy`, `scipy`, `Pillow` und `blender` 4.0 (apt); für `sti.py` dazu `scikit-image` und `fast-simplification` (pip).

| Schritt | Skript | Ergebnis |
|---|---|---|
| Bremsschaltgriff von Rennrad und Gravelbike (0.506.0): Form als Abstandsfeld in mm (Griffkörper, Blende, Hebelblatt, Wippen, Stift), feines und grobes Netz | `sti.py`; `sti.py js` schreibt das grobe Netz als Text für `STI.D` in `src.html` (Räder von außen) | `sti.pkl`, `sti.b64` |
| Lenker je Rad (Band, Griffe aus `sti.pkl`, Züge) | `cockpit.py` | `cockpit.pkl` |
| Griffe gegen das Lenkernetz lösen (je rund 15 s) | `loes_alle.py road tops`; Bremsgriff und Lenkerbogen seit 0.510.0 mit Vorform: `vor_hoods.py wc` → `fg_hoods.pkl`, `vor_bogen.py yc` → `fg_bogen.pkl` (Datei umbenennen), sonst landen die Finger vor dem Hebel statt darunter; seit 0.513.0 ist `fg_hoods.pkl` daraus weiterentwickelt (Hand von hinten statt von außen am Griff, Handgelenk 26 mm weiter innen): nicht mit `vor_hoods.py` überschreiben, sondern mit `fein.py hoods NEU .003 40 6 dx,dy,dz rx,ry,rz` verschieben oder drehen, danach `bremse.py`; Stand davor `fg_hoods_510.pkl`; Handgelenk messen: `winkel.py NAME`; zum Ansehen `hg.sh NAME` (löst und zeigt 4 Ansichten der Hand, `z_hand.py`) | `fg_*.pkl` (liegt in `ergebnis/`) |
| Bremse (0.496.0, 0.506.0, 0.510.0): Hebel in Ruhe wie im Netz (`HOUT` 0, Mountainbike `MRUH` 8°), gezogen 11° zurück (`HZUG`, `MZUG` 12°); gleiche Zahlen im Modul `BRE` in `src.html` | `bremse.py` (bremsbereit und gezogen; Hand wie in `hoods`, rutscht seit 0.513.0 um `DP` = 14 mm vor, Zeige- und Mittelfinger gehen auf den Hebel), `loes_alle.py road_o drops` (Unterlenker gegen Lenker ohne Hebel, sonst landen Finger davor); Mountainbike nur Zeigefinger: `zeige.py mtb griff`, `zeige.py mtb_b griffb` (Hand aus `fg_griff_alt.pkl`), Ansicht `hz.sh` | `fg_bereit`, `fg_bremse`, `fg_drops`, `fg_griff`, `fg_griffb` |
| Haltung, in der die Netze gebunden sind | `haltung.py` (nutzt den festen Griff `binde`, das ist der alte Bremsgriff von 0.484.0; nicht ändern, sonst passt die Stoffsimulation nicht mehr) | `binde.pkl` (liegt in `ergebnis/`) |
| Schnittteile, dann Stoffsimulation | `stoff_ein.py`; `blender -b -P stoff_sim.py -- trikot` und `-- jacke` | `stoff_*.pkl` (liegt in `ergebnis/`), `rumpf_T.pkl` |
| Netze und UV, Verdeckung, Bilder, Ausgabe | `alles.sh` (davor einmal `bilder.py` für Haut und Handschuhe) | `aus/*`, wird nach `quelle/ich/` kopiert, danach Build |

- Neues Trikot der Figur: `trikot_neu.py` überträgt das Bild auf den neuen Schnitt, `export.py` schreibt `ich_tr_<id>.jpg` und die Grundfarbe. Fehlt ein Bild, trägt der Fahrer in der Ich-Perspektive das Standardtrikot.
- Neuer Lenker oder andere Griffmaße am Rad: `cockpit.py` anpassen, Griffe neu lösen, `export.py`.
- Ansehen ohne Weltstart: `pic.sh NAME road|gravel|mtb '[{y:-.7,p:-.4},…]'` (nutzt `tests/tradlicht.js` und `tests/tich_snip.js`, rund 10 s).

**Fallen:** Alle Griffe werden gegen das Lenkernetz in der Lage bis 0.512.0 gelöst, der kürzere Vorbau (`VORBAU` in `src.html`) wird erst im Spiel abgezogen, hier also nichts verschieben. Zielpunkte der Finger ziehen das Handgelenk beim Lösen nach außen, darum erst Mittelhand und Daumen festlegen, dann die Finger. Stoffsimulation in der Bindehaltung starten (Ruheform als Shape Key), sonst rutscht der Arm durch den Ärmel. Rumpf-UV über die Weglänge, nicht über die Höhe, sonst verschmiert das Muster auf der Schulter. Griffe nur gegen das echte Lenkernetz lösen, nicht gegen Zylinder. Finger beim Lösen immer von außen heranführen (`stufen` in `opt.py`, offene Startfinger), sonst bleiben sie auf der falschen Seite des Griffkörpers hängen.
