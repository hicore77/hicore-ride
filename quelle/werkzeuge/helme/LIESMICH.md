# Helme (Modul `HELM` in `src.html`, seit 0.541.0)

Aero, Gravel und Mountainbike sind aus Formeln gebaut (Volumenfeld mit Schlitzen, Zonen und Visier, daraus das Netz). Keine fremden Modelle, keine Marken.

| Datei | Zweck |
|---|---|
| `helm.py` | Volumen → Netz → vereinfachte Netze (`fertig`), Schädelmaß `sk` |
| `formen.py` | die drei Formen (`F_`): hier Schlitze, Kanten, Visier ändern; direkt gestartet: Bilder nach `/tmp/helm/form.png` |
| `ausgabe.py <Repo>` | schreibt `quelle/helm/helme.bin` (nah 4600, mittel 1000 Dreiecke) und die Liste `weg` der Dreiecke des eingebauten Helms, danach Build |
| `maske.py`, `glb.py` | nur bei neuer Fahrerfigur: bestimmt aus der GLB, welche Dreiecke zum eingebauten Helm gehören (`weg.npy`) |

Braucht `numpy scipy scikit-image fast-simplification pillow`. Neue Form: Eintrag in `F_`, Name in `RADW.HF`, Farben ab Werk in `HELM.O`, Bild mit `tests/tradform.js` (`LIST="road:000000:15"` = Form 1, Farbe 5).
