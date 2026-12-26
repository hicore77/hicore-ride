# 0.301.0: gibt dem freigestellten Thuja-Zweig einen fingerförmigen, spitzen Umriss (runde Zweigfotos wirken als Heckenkarten wie Schuppen).
# Aufruf: python3 quelle/werkzeuge/hecken_zweig.py farbe.jpg alpha.jpg quelle/eztree   (Quelle: freigestellter Zweig, beide gleich groß)
import sys
import numpy as np
from PIL import Image
S = 1024
f = Image.open(sys.argv[1]).convert('RGB').resize((S, S), Image.LANCZOS)
a = np.asarray(Image.open(sys.argv[2]).convert('L').resize((S, S), Image.LANCZOS)).astype('f4')
y, x = np.mgrid[0:S, 0:S] / S
dx, dy = x - 0.5, 1.02 - y
r, w = np.hypot(dx, dy), np.degrees(np.arctan2(dx, dy))
m = np.zeros((S, S))
#        Winkel, Länge, halbe Breite am dicksten Punkt
for ang, L, b in [(-72, .52, .085), (-50, .70, .085), (-31, .86, .08), (-14, .97, .08), (3, 1.03, .085), (19, .93, .08), (36, .84, .085), (55, .66, .085), (76, .5, .08)]:
    t = np.radians(w - ang); la, qu = r * np.cos(t), np.abs(r * np.sin(t)); u = np.clip(la / L, 0, 1)
    breite = b * np.minimum(1, (0.35 + 1.6 * u)) * np.sqrt(np.clip(1 - u ** 3, 0, 1)) * (1 + 0.28 * np.sin(la * 75 + ang))
    m = np.maximum(m, np.clip((breite - qu) / 0.006 + 0.5, 0, 1) * (la > 0))
A = Image.fromarray(np.clip(a * m, 0, 255).astype('u1')); bb = A.point(lambda v: 255 if v > 120 else 0).getbbox()
g = lambda i: i.crop(bb).resize((512, 512), Image.LANCZOS)
F, A = g(f), g(A); F.save(sys.argv[3] + '/hk_thuja.jpg', quality=85); A.save(sys.argv[3] + '/hk_thuja_a.jpg', quality=85)
print('Deckung', round(float((np.asarray(A) > 115).mean()), 3), bb)
