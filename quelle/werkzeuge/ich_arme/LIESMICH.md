# Arme, Hände, Kleidung und Lenker der Ich-Perspektive (seit 0.484.0)

Baut `quelle/ich/` (ich.bin und Bilder). `build_gpu.py` kopiert das nach `gpu/data/`, geladen wird es erst bei der ersten Ich-Perspektive (Modul `ICH` in `src.html`).

**Vorbereitung (Pfade sind fest):** diesen Ordner nach `/tmp/arm` kopieren, `ergebnis/*.pkl` dazu. Grundkörper: npm-Paket `ara3d-data` 1.4.0 (Daten aus MakeHuman, CC0) nach `/tmp/mh/n/ara3d-data/package/` auspacken, Hautbild daraus als `/tmp/mh/skin.png` ablegen. Braucht `python3-numpy`, `scipy`, `Pillow` und `blender` 4.0 (apt).

| Schritt | Skript | Ergebnis |
|---|---|---|
| Lenker je Rad (Band, Griffkörper, Hebel, Züge) | `cockpit.py` | `cockpit.pkl` |
| Griffe gegen das Lenkernetz lösen (je rund 15 s) | `loes_alle.py road hoods`, `road tops`, `road bogen`; zum Ansehen `hg.sh NAME` (löst und zeigt 4 Ansichten der Hand, `z_hand.py`) | `fg_*.pkl` (liegt in `ergebnis/`) |
| Bremse (0.496.0): Hebel in Ruhe 13° vor dem Lenker (`HOUT`, Mountainbike `MRUH` 8°), gezogen 10° zurück (`HZUG`, `MZUG` 12°); gleiche Zahlen im Modul `BRE` in `src.html` | `loes_alle.py road_b bremse` (gezogen), `road_o drops` (Unterlenker gegen Lenker ohne Hebel, sonst landen Finger davor); Mountainbike nur Zeigefinger: `zeige.py mtb griff`, `zeige.py mtb_b griffb` (Hand aus `fg_griff_alt.pkl`), Ansicht `hz.sh` | `fg_bremse`, `fg_drops`, `fg_griff`, `fg_griffb` |
| Haltung, in der die Netze gebunden sind | `haltung.py` (nutzt den festen Griff `binde`, das ist der alte Bremsgriff von 0.484.0; nicht ändern, sonst passt die Stoffsimulation nicht mehr) | `binde.pkl` (liegt in `ergebnis/`) |
| Schnittteile, dann Stoffsimulation | `stoff_ein.py`; `blender -b -P stoff_sim.py -- trikot` und `-- jacke` | `stoff_*.pkl` (liegt in `ergebnis/`), `rumpf_T.pkl` |
| Netze und UV, Verdeckung, Bilder, Ausgabe | `alles.sh` (davor einmal `bilder.py` für Haut und Handschuhe) | `aus/*`, wird nach `quelle/ich/` kopiert, danach Build |

- Neues Trikot der Figur: `trikot_neu.py` überträgt das Bild auf den neuen Schnitt, `export.py` schreibt `ich_tr_<id>.jpg` und die Grundfarbe. Fehlt ein Bild, trägt der Fahrer in der Ich-Perspektive das Standardtrikot.
- Neuer Lenker oder andere Griffmaße am Rad: `cockpit.py` anpassen, Griffe neu lösen, `export.py`.
- Ansehen ohne Weltstart: `pic.sh NAME road|gravel|mtb '[{y:-.7,p:-.4},…]'` (nutzt `tests/tradlicht.js` und `tests/tich_snip.js`, rund 10 s).

**Fallen:** Stoffsimulation in der Bindehaltung starten (Ruheform als Shape Key), sonst rutscht der Arm durch den Ärmel. Rumpf-UV über die Weglänge, nicht über die Höhe, sonst verschmiert das Muster auf der Schulter. Griffe nur gegen das echte Lenkernetz lösen, nicht gegen Zylinder. Finger beim Lösen immer von außen heranführen (`stufen` in `opt.py`, offene Startfinger), sonst bleiben sie auf der falschen Seite des Griffkörpers hängen.
