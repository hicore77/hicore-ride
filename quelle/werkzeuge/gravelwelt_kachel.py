# 0.446.0 Menükachel des Gravelparadieses (440x224): Karte quelle/gwelt/sat_near.jpg, lange Runde orange, Start weiß; Norden oben
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__)) + '/../'
m = json.load(open(D + 'gwelt/meta.json'))['satN']; R = json.load(open(D + 'gwelt/runden.json'))['runden']; r = max(R, key=lambda q: q['km'] if q['km'] < 49.8 else 0)
P = [p for w in r['w'] for p in ((w[0], w[1]), (w[3], w[4]))]; P = np.array(P, float); n = len(P); L = []
for i in range(n):
    a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
    for t in np.linspace(0, 1, 8, endpoint=False): L.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
L = np.array(L); I = Image.open(D + 'gwelt/sat_near.jpg').convert('RGB'); W, H = 440, 224
lo, hi = L.min(0), L.max(0); s = min(W / (hi[0] - lo[0]), H / (hi[1] - lo[1])) * 0.92; cx, cz = (lo + hi) / 2; hw, hh = W / 2 / s, H / 2 / s
bx = [(cx - hw - m[0]) / m[2], (cz - hh - m[1]) / m[2], (cx + hw - m[0]) / m[2], (cz + hh - m[1]) / m[2]]
A = I.transform((W * 3, H * 3), Image.EXTENT, bx, Image.BICUBIC); f = json.load(open(D + 'gwelt/meta.json'))['satF']; F = Image.open(D + 'gwelt/sat_far.jpg').convert('RGB').transform((W * 3, H * 3), Image.EXTENT, [(cx - hw - f[0]) / f[2], (cz - hh - f[1]) / f[2], (cx + hw - f[0]) / f[2], (cz + hh - f[1]) / f[2]], Image.BICUBIC)
M = Image.new('L', (W * 3, H * 3), 0); k = W * 3 / (bx[2] - bx[0]); ImageDraw.Draw(M).rectangle([(2 - bx[0]) * k, 0, (m[3] - 2 - bx[0]) * k, H * 3], fill=255); A = Image.composite(A, F, M); A = ImageEnhance.Brightness(A).enhance(1.15); g = ImageDraw.Draw(A); q = [((x - cx) * s * 3 + W * 1.5, (z - cz) * s * 3 + H * 1.5) for x, z in L]
g.line(q + q[:2], fill=(255, 133, 27), width=9, joint='curve'); x, y = q[0]; g.ellipse([x - 15, y - 15, x + 15, y + 15], fill=(255, 255, 255)); A.resize((W, H), Image.LANCZOS).save(D + 'wthumb/gwelt.jpg', quality=84); print(r['km'], bx)
