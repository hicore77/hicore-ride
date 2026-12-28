#!/usr/bin/env python3
"""0.404.0 Bildtafel für Strohballen, Teichsteg, Fahrwassertonnen und Raddampfer (Modul BTD): Baustoffe Holz, Lack, Zink aus der Tafel der Straßenmöbel, dazu Schiffsdeck,
genieteter Stahl, Salonfenster, Steuerhaus, Radkasten-Fächer, Sonnensegel, Stroh, Ballen (Stirn und Netz), Namensschild und Ziffern. Selbst gezeichnet, keine Fotos, keine Marken.
Aufruf: python3 quelle/werkzeuge/teich_dampfer_bilder.py  ->  quelle/btd/btd_farbe.jpg (2048 x 1024), btd_norm.jpg (1024 x 512), Felder in quelle/btd/btd.json (steht auch in BTD.F in src.html)"""
import os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; W, H, P = 2048, 1024, 8
R = np.random.default_rng(404); FARBE = np.full((H, W, 3), 120, np.float32); NORM = np.zeros((H // 2, W // 2, 3), np.float32) + [128, 128, 255]; FELD = {}
smb = np.asarray(Image.open(D + 'smb/smb_farbe.jpg').convert('RGB'), np.float32); sno = np.asarray(Image.open(D + 'smb/smb_norm.jpg').convert('RGB'), np.float32); SF = json.load(open(D + 'smb/smb.json'))
def schrift(*n):
    for f in n:
        if os.path.exists('/usr/share/fonts/truetype/' + f): return '/usr/share/fonts/truetype/' + f
    return '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FT = schrift('dejavu/DejaVuSans-Bold.ttf', 'liberation/LiberationSans-Bold.ttf'); FS = schrift('dejavu/DejaVuSerif-Bold.ttf', 'liberation/LiberationSerif-Bold.ttf')
def rausch(h, w, zy, zx):
    a = R.random((max(2, zy), max(2, zx))).astype(np.float32); return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC), np.float32)
def okt(h, w, zy, zx, n=4):
    o = np.zeros((h, w), np.float32); a = 1; s = 0
    for i in range(n): o += a * rausch(h, w, min(h // 2, zy * 2 ** i), min(w // 2, zx * 2 ** i)); s += a; a *= 0.55
    return o / s
def hoehe2norm(h):
    gx = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * 0.9; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * 0.9; l = np.sqrt(gx ** 2 + gy ** 2 + 1); return np.stack([gx / l, -gy / l, 1 / l], -1) * 127.5 + 128
def setz(name, x, y, c, h=None, no=None, kachel=False):
    hh, ww = c.shape[:2]; md = 'wrap' if kachel else 'edge'; q = np.pad(c, ((P, P), (P, P), (0, 0)), mode=md); FARBE[y - P:y + hh + P, x - P:x + ww + P] = q[:H - y + P, :W - x + P]
    if no is None and h is not None: hq = np.pad(h, P, mode=md); no = hoehe2norm(hq.reshape(hq.shape[0] // 2, 2, hq.shape[1] // 2, 2).mean((1, 3)))
    elif no is not None: no = np.pad(no, ((P // 2, P // 2), (P // 2, P // 2), (0, 0)), mode=md)
    if no is not None: a, b = (y - P) // 2, (x - P) // 2; NORM[a:a + no.shape[0], b:b + no.shape[1]] = no[:H // 2 - a, :W // 2 - b]
    FELD[name] = [x, y, ww, hh]
def aus(name, x, y, k=1):
    a, b, w, h = SF[name]; c = smb[b:b + h, a:a + w]; n = sno[b // 2:(b + h) // 2, a // 2:(a + w) // 2]
    if k > 1: z = (w // k // 8 * 8, h // k // 8 * 8); c = np.asarray(Image.fromarray(c.astype(np.uint8)).resize(z, Image.LANCZOS), np.float32); n = np.asarray(Image.fromarray(n.astype(np.uint8)).resize((z[0] // 2, z[1] // 2), Image.LANCZOS), np.float32)
    setz(name, x, y, c, no=n)
def bild(c): return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
def deck(n=496, br=14):
    """Schiffsdeck: schmale Planken mit schwarzer Teerfuge, versetzte Stöße, Holzdübel (Fläche 2 m)"""
    c = np.zeros((n, n, 3), np.float32); h = np.zeros((n, n), np.float32); b = n / br
    for i in range(br):
        y0, y1 = int(i * b), int((i + 1) * b); ton = np.array([186, 154, 112]) * (0.82 + 0.3 * R.random()); fa = okt(y1 - y0, n, 5, 14, 3) * 0.6 + rausch(y1 - y0, n, 16, 6) * 0.4; c[y0:y1] = ton * (0.80 + 0.36 * fa)[..., None]; h[y0:y1] = 3 + fa
        c[y0:y0 + 3] = [34, 32, 30]; h[y0:y0 + 3] = 0; st = int((i * 0.382 % 1) * n); c[y0:y1, st:st + 3] = [34, 32, 30]; h[y0:y1, st:st + 3] = 0
        for dx in (-12, 14): X = (st + dx) % n; Y = (y0 + y1) // 2; c[Y - 2:Y + 3, X - 2:X + 3] *= 0.72
    return c * (0.93 + 0.14 * okt(n, n, 3, 3))[..., None], h
def stahl(n=496):
    """Genietete Stahlplatten, viele Farbschichten; fast weiß, wird im Spiel eingefärbt. Fläche 2 m, zwei Plattengänge, ein Stoß"""
    f = okt(n, n, 6, 6, 4); c = np.ones((n, n, 3), np.float32) * 236 * (0.90 + 0.16 * f)[..., None]; h = okt(n, n, 5, 5, 2) * 2.4
    for y0 in (0, n // 2): h[y0:y0 + n // 2] += np.linspace(0.0, 2.2, n // 2)[:, None]; c[y0:y0 + 4] *= 0.66; c[y0 + 4:y0 + 7] *= 1.05
    for j, y0 in enumerate((0, n // 2)): x0 = int(n * (0.25 + 0.5 * j)); c[y0:y0 + n // 2, x0:x0 + 3] *= 0.72; h[y0:y0 + n // 2, x0:x0 + 3] -= 2
    im = bild(c); d = ImageDraw.Draw(im); y, x = np.mgrid[0:n, 0:n]
    def niet(X, Y): d.ellipse([X - 4, Y - 4, X + 4, Y + 4], fill=(176, 176, 172)); d.ellipse([X - 4, Y - 5, X + 3, Y + 2], fill=(244, 244, 240)); m = (x - X) ** 2 + (y - Y) ** 2; np.maximum(h, 5 * np.sqrt(np.clip(1 - m / 26, 0, 1)) + (m < 26) * 2, out=h)
    for y0 in (0, n // 2):
        for X in range(8, n, 20): niet(X, y0 + 14)
    for j, y0 in enumerate((0, n // 2)):
        x0 = int(n * (0.25 + 0.5 * j))
        for Y in range(y0 + 32, y0 + n // 2 - 6, 20): niet(x0 - 9, Y); niet(x0 + 12, Y)
    a = np.asarray(im, np.float32).copy()
    for i in range(9): X = R.integers(4, n - 6); Y = R.choice([4, n // 2 + 4]); L = R.integers(30, 120); a[Y:Y + L, X:X + 3] = a[Y:Y + L, X:X + 3] * (1 - np.linspace(0.20, 0, L)[:, None, None]) + np.array([150, 104, 72]) * np.linspace(0.20, 0, L)[:, None, None]
    return a, h
def scheibe(d, a, x0, y0, x1, y1, rf, ro=True, gard=False, warm=0):
    """Fenster: Himmel oben hell, Raum dunkel, schräger Glanz; Rahmenfarbe rf"""
    w, h = x1 - x0, y1 - y0; t = np.linspace(0, 1, h)[:, None]; s = np.linspace(0, 1, w)[None]; hi = np.clip(1.25 - t * 1.9, 0, 1) * 0.75 + 0.12 * okt(h, w, 3, 4, 2); g = ((s * 0.8 + t * 0.6) % 0.62 < 0.10) * 0.10
    c = np.stack([40 + 128 * (hi + g), 52 + 140 * (hi + g), 62 + 148 * (hi + g)], -1)
    if gard:
        for sd in (0, 1): m = (s < 0.17) if sd == 0 else (s > 0.83); c = np.where((m & (t > 0.03))[..., None], np.array([206, 190, 160]) * (0.72 + 0.28 * np.abs(np.sin(s * 90)))[..., None] * (1.0 - 0.25 * t)[..., None], c)
    c = np.where((t > 0.80)[..., None], c * 0.75 + np.array([54, 34, 22]) * warm, c); a[y0:y1, x0:x1] = c
def salon(w=496, h=240):
    """Salonwand 4,4 x 2,1 m: weiße Holzkassetten, drei große Schiebefenster mit Teakrahmen, Gardinen, Tropfleiste"""
    a = np.ones((h, w, 3), np.float32) * [240, 238, 229] * (0.95 + 0.07 * okt(h, w, 5, 9))[..., None]; ho = np.zeros((h, w), np.float32) + 4; f = w / 3
    for i in range(3):
        x0, x1 = int(i * f + 20), int((i + 1) * f - 20); y0, y1 = 34, 148; a[y0 - 9:y1 + 9, x0 - 9:x1 + 9] = np.array([116, 66, 36]) * (0.85 + 0.3 * okt(y1 - y0 + 18, x1 - x0 + 18, 30, 4, 2))[..., None]; ho[y0 - 9:y1 + 9, x0 - 9:x1 + 9] = 7; scheibe(None, a, x0, y0, x1, y1, None, gard=True); ho[y0:y1, x0:x1] = 2
        m = y0 + 34; a[m - 2:m + 3, x0:x1] = [116, 66, 36]; ho[m - 2:m + 3, x0:x1] = 6; a[y0 - 9:y0 - 7, x0 - 9:x1 + 9] *= 1.25; a[y1 + 9:y1 + 13, x0 - 9:x1 + 9] *= 0.72
        for k, (u, v) in enumerate(((176, 226),)): a[u:u + 2, x0 - 6:x1 + 6] *= 0.70; a[v:v + 2, x0 - 6:x1 + 6] *= 1.04; a[u:v, x0 - 6:x0 - 4] *= 0.78; a[u:v, x1 + 4:x1 + 6] *= 0.90; ho[u:v, x0 - 6:x1 + 6] = 2.5
        X = int(i * f); a[:, max(0, X - 1):X + 2] *= 0.74; ho[:, max(0, X - 1):X + 2] = 1
    a[0:12] = [36, 92, 62]; ho[0:12] = 8; a[12:17] *= 0.6; return a, ho
def bruecke(w=496, h=240):
    """Steuerhaus 3,6 x 2,0 m: Mahagoni, vier Scheiben, unten Kassetten"""
    m = okt(h, w, 4, 60, 3); a = np.array([122, 64, 34]) * (0.78 + 0.42 * m)[..., None]; ho = np.zeros((h, w), np.float32) + 4; f = w / 4
    for i in range(4):
        x0, x1 = int(i * f + 9), int((i + 1) * f - 9); scheibe(None, a, x0, 22, x1, 128, None); ho[22:128, x0:x1] = 1; a[18:22, x0 - 4:x1 + 4] *= 1.3; a[128:133, x0 - 4:x1 + 4] *= 0.6; u, v = 152, 226; a[u:u + 3, x0:x1] *= 0.55; a[v:v + 3, x0:x1] *= 1.3; a[u:v, x0:x0 + 3] *= 0.6; a[u:v, x1 - 3:x1] *= 1.25; ho[u + 3:v, x0 + 3:x1 - 3] = 2
    a[0:8] = [240, 236, 224]; return a, ho
def faecher(w=496, h=248):
    """Radkasten-Stirn (Halbkreis 7 x 3,5 m): cremefarben, Strahlenfächer mit offenen Schlitzen, Bogenband mit Schiffsnamen, Goldlinien, Stern"""
    k = 2; im = Image.new('RGB', (w * k, h * k), '#e6dcb4'); d = ImageDraw.Draw(im); hm = Image.new('L', (w * k, h * k), 90); e = ImageDraw.Draw(hm); X, Y = w * k / 2, h * k; Ra = h * k
    kr = lambda r, **o: d.pieslice([X - r * Ra, Y - r * Ra, X + r * Ra, Y + r * Ra], 180, 360, **o); kh = lambda r, f: e.pieslice([X - r * Ra, Y - r * Ra, X + r * Ra, Y + r * Ra], 180, 360, fill=f)
    kr(1.0, fill='#23523a'); kh(1.0, 170); kr(0.965, fill='#c9a24a'); kr(0.95, fill='#2c6a48'); kh(0.95, 120); kr(0.775, fill='#c9a24a'); kh(0.775, 170); kr(0.76, fill='#efe6c6'); kh(0.76, 110); n = 15
    for i in range(n):
        a0, a1 = np.pi * (i + 0.16) / n, np.pi * (i + 0.84) / n; P1 = [(X - np.cos(t) * r * Ra, Y - np.sin(t) * r * Ra) for r, t in [(0.30, a0), *[(0.71, a0 + (a1 - a0) * q / 6) for q in range(7)], (0.30, a1)]]
        d.polygon(P1, fill='#14211b'); e.polygon(P1, fill=10); d.line([P1[0], P1[1]], fill='#8d8258', width=3); mi = (a0 + a1) / 2; d.line([(X - np.cos(mi) * 0.27 * Ra, Y - np.sin(mi) * 0.27 * Ra), (X - np.cos(mi) * 0.74 * Ra, Y - np.sin(mi) * 0.74 * Ra)], fill='#d8cda0', width=7); e.line([(X - np.cos(mi) * 0.27 * Ra, Y - np.sin(mi) * 0.27 * Ra), (X - np.cos(mi) * 0.74 * Ra, Y - np.sin(mi) * 0.74 * Ra)], fill=90, width=7)
    kr(0.27, fill='#c9a24a'); kh(0.27, 200); kr(0.25, fill='#2c6a48'); kh(0.25, 150); st = [(X - np.cos(np.pi * q / 10) * Ra * (0.21 if q % 2 == 0 else 0.10), Y - np.sin(np.pi * q / 10) * Ra * (0.21 if q % 2 == 0 else 0.10)) for q in range(11)]; d.polygon(st + [(X, Y)], fill='#e0b850')
    f = ImageFont.truetype(FS, int(Ra * 0.125)); t = 'HICORE RIDE'; lw = [d.textlength(c, font=f) + Ra * 0.03 for c in t]; g = sum(lw); th = np.pi / 2 - g / 2 / (0.865 * Ra)
    for c, l in zip(t, lw):
        a = th + l / 2 / (0.865 * Ra); th += l / (0.865 * Ra); q = Image.new('L', (int(Ra * 0.3),) * 2, 0); ImageDraw.Draw(q).text((q.width / 2, q.height / 2), c, font=f, fill=255, anchor='mm'); q = q.rotate(np.degrees(np.pi / 2 - a), Image.BICUBIC); im.paste((240, 208, 116), (int(X - np.cos(a) * 0.862 * Ra - q.width / 2), int(Y - np.sin(a) * 0.862 * Ra - q.height / 2)), q)
    a = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32); return a * (0.93 + 0.12 * okt(h, w, 5, 9))[..., None], np.asarray(hm.resize((w, h), Image.LANCZOS), np.float32) / 22
def segel(n=240):
    """Sonnensegel: cremefarbenes Tuch, Nähte alle 60 cm, leichte Falten"""
    f = okt(n, n, 3, 5, 3); a = np.array([240, 232, 208]) * (0.88 + 0.2 * f)[..., None]; h = f * 7
    for i in range(3): X = i * 80; a[:, X:X + 2] *= 0.76; a[:, X + 6:X + 7] *= 0.86; h[:, X:X + 7] += 1.5
    return a, h
def striche(n, m, L, ri, ton, br=1.3, wx=False):
    """n Halme auf ein Bild m x m: Richtungsfunktion ri(x, y) -> Winkel; gibt Farbe und Höhe"""
    k = 2; w, h = m; im = Image.new('RGB', (w * k, h * k), tuple(int(v * 0.56) for v in ton)); hm = Image.new('L', (w * k, h * k), 20); d = ImageDraw.Draw(im); e = ImageDraw.Draw(hm)
    for i in range(n):
        x, y = R.random() * w, R.random() * h; a = ri(x, y) + R.normal() * 0.16; l = L * (0.5 + R.random()); s = i / n; f = (0.66 + 0.42 * s + 0.13 * R.normal()); r = R.random(); t = np.array(ton) * f * ([1, 1, 1] if r < 0.8 else [0.86, 0.90, 0.80] if r < 0.9 else [1.10, 1.08, 1.02]); b = int(br * k * (0.7 + 0.7 * R.random()) + 0.5)
        for ox in ((0,) if not wx else (-w, 0, w)): q = [((x + ox - np.cos(a) * l / 2) * k, (y - np.sin(a) * l / 2) * k), ((x + ox + np.cos(a) * l / 2) * k, (y + np.sin(a) * l / 2) * k)]; d.line(q, fill=tuple(int(np.clip(v, 0, 255)) for v in t), width=b); e.line(q, fill=int(40 + 190 * s), width=b)
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32), np.asarray(hm.resize((w, h), Image.LANCZOS), np.float32) / 36
def ballen(n=232):
    """Stirnseite eines Rundballens: Halme laufen in der Wickelspirale, außen Netzkante"""
    m = n / 2; a, h = striche(5200, (n, n), 15, lambda x, y: np.arctan2(y - m, x - m) + np.pi / 2 - 0.10, (226, 186, 108)); y, x = np.mgrid[0:n, 0:n].astype(np.float32); r = np.hypot(x - m, y - m) / m; w = np.arctan2(y - m, x - m); sp = (r * 9 + w / (2 * np.pi)) % 1; f = 0.84 + 0.22 * np.abs(sp - 0.5) * 2; a = a * f[..., None] * (1.06 - 0.22 * np.clip(r - 0.86, 0, 0.2) / 0.2)[..., None]; h += f * 6; return a, h
def netz(w=496, h=232):
    """Mantel: Halme quer umlaufend, feines weißliches Rundballennetz mit Rauten"""
    a, h2 = striche(5200, (w, h), 24, lambda x, y: 0.0, (216, 176, 100), wx=True); y, x = np.mgrid[0:h, 0:w].astype(np.float32); m = np.zeros((h, w), np.float32)
    for sd in (1, -1): q = (y / 9.6 + sd * np.abs(((x / 31) % 2) - 1) * 0.42) % 1; m = np.maximum(m, (np.abs(q - 0.5) < 0.055) * 1.0)
    a = a * (1 - 0.30 * m[..., None]) + np.array([232, 230, 214]) * 0.30 * m[..., None]; b = okt(h, w, 3, 8, 3); a *= (0.86 + 0.26 * b)[..., None]; k = np.clip(np.minimum(y, h - y) / 16, 0, 1); a *= (0.80 + 0.20 * k)[..., None]; return a, h2 + b * 5
def stroh(n=240): a, h = striche(6400, (n, n), 22, lambda x, y: 0.0 if R.random() < 0.8 else R.random() * 3, (222, 184, 110), wx=True); return a, h
def tuer(w=112, h=232):
    m = okt(h, w, 40, 4, 3); a = np.array([128, 70, 38]) * (0.8 + 0.4 * m)[..., None]; ho = np.zeros((h, w), np.float32) + 4; scheibe(None, a, 24, 26, w - 24, 104, None); ho[26:104, 24:w - 24] = 1
    for u, v in ((128, 210),): a[u:u + 3, 22:w - 22] *= 0.55; a[v:v + 3, 22:w - 22] *= 1.3; a[u:v, 22:25] *= 0.6; a[u:v, w - 25:w - 22] *= 1.25; ho[u + 3:v, 25:w - 25] = 2
    a[:, :5] *= 0.5; a[:, -5:] *= 0.5; a[:5] *= 0.5; a[120:126, w - 20:w - 8] = [212, 176, 84]; return a, ho
def luke(n=112):
    """Bullauge: Messingring mit Schrauben, dunkles Glas (Rand weiß, wird eingefärbt)"""
    k = 3; im = Image.new('RGB', (n * k, n * k), '#e8e8e4'); d = ImageDraw.Draw(im); m = n * k / 2; hm = Image.new('L', im.size, 60); e = ImageDraw.Draw(hm)
    for r, c, q in ((0.94, '#7d6a34', 190), (0.90, '#c9a552', 220), (0.70, '#6d5a2a', 90), (0.66, '#1d2a33', 20)): d.ellipse([m - r * m, m - r * m, m + r * m, m + r * m], fill=c); e.ellipse([m - r * m, m - r * m, m + r * m, m + r * m], fill=q)
    d.chord([m - 0.60 * m, m - 0.60 * m, m + 0.60 * m, m + 0.60 * m], 195, 330, fill='#6e8ea2')
    for i in range(8): t = i / 8 * 6.283; X, Y = m + np.cos(t) * 0.80 * m, m + np.sin(t) * 0.80 * m; d.ellipse([X - 7, Y - 7, X + 7, Y + 7], fill='#8a7336')
    return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32), np.asarray(hm.resize((n, n), Image.LANCZOS), np.float32) / 30
def schild(w, h, t, bg, fg, gr=0.62, ft=None, rand=None):
    k = 3; im = Image.new('RGB', (w * k, h * k), bg); d = ImageDraw.Draw(im); s = int(h * k * gr); f = ImageFont.truetype(ft or FT, s)
    if rand: d.rectangle([4 * k, 4 * k, w * k - 4 * k, h * k - 4 * k], outline=rand, width=2 * k)
    while d.textlength(t, font=f) > w * k * 0.9: s = int(s * 0.94); f = ImageFont.truetype(ft or FT, s)
    d.text((w * k / 2, h * k / 2), t, font=f, fill=fg, anchor='mm'); return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) * (0.95 + 0.07 * okt(h, w, 3, 9))[..., None]
c, h = deck(); setz('deck', 8, 8, c, h, kachel=True); c, h = stahl(); setz('stahl', 520, 8, c, h, kachel=True); c, h = faecher(); setz('faecher', 1032, 8, c, h); c, h = salon(); setz('salon', 1032, 272, c, h); c, h = bruecke(); setz('bruecke', 1544, 8, c, h)
c, h = tuer(); setz('tuer', 1544, 264, c, h); c, h = luke(); setz('luke', 1672, 264, c, h); setz('flagge', 1800, 264, np.repeat(np.array([[24, 24, 26], [196, 24, 40], [240, 192, 20]], np.float32), 24, 0)[:, None].repeat(112, 1) * (0.92 + 0.12 * okt(72, 112, 2, 7))[..., None]); setz('weiss', 1928, 264, np.ones((56, 104, 3), np.float32) * 244)
aus('holz', 8, 520); aus('lack', 1032, 528, 2); aus('zink', 1288, 528, 2); c, h = stroh(); setz('stroh', 1544, 512, c, h, kachel=True); c, h = segel(); setz('segel', 1800, 512, c, h, kachel=True)
c, h = ballen(); setz('ballen', 1032, 784, c, h); c, h = netz(); setz('netz', 1280, 784, c, h, kachel=False)
setz('name', 1800, 352, schild(240, 40, 'HICORE RIDE', '#1f4f36', '#f0d074', 0.70, FS, '#c9a24a')); setz('heck', 1800, 408, schild(240, 40, 'HICORE RIDE · DRESDEN', '#f0eee6', '#1f4f36', 0.62, FS))
g = okt(232, 240, 5, 5, 4); b = okt(232, 240, 30, 30, 3); setz('stein', 1800, 784, np.array([150, 144, 132]) * (0.62 + 0.62 * g + 0.22 * (b - 0.5))[..., None], g * 10 + b * 5)
k = 3; im = Image.new('RGB', (112 * k, 104 * k), '#f4f4f0'); d = ImageDraw.Draw(im)
for i in range(10): d.text(((i % 5 * 22 + 12) * k, (i // 5 * 52 + 26) * k), str(i), font=ImageFont.truetype(FT, 30 * k), fill='#15181c', anchor='mm')
setz('ziffern', 1672, 392, np.asarray(im.resize((112, 104), Image.LANCZOS), np.float32))
os.makedirs(D + 'btd', exist_ok=True); bild(FARBE + 0.5).save(D + 'btd/btd_farbe.jpg', quality=86, subsampling=0); bild(NORM + 0.5).save(D + 'btd/btd_norm.jpg', quality=86, subsampling=0)
json.dump(FELD, open(D + 'btd/btd.json', 'w'), separators=(',', ':')); print(len(FELD), 'Felder', json.dumps(FELD, separators=(',', ':')))
