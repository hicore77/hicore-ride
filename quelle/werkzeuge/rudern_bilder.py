#!/usr/bin/env python3
"""0.403.0 Bildtafel der Regattabauten in der Ruderwelt: Baustoffe aus der Tafel der Straßenmöbel (Zink, Lack, Beton, Holz), dazu Klinker, Trapezblech, Hallentor,
Fensterband, Gitterrost, Schwimmkörper und alle Schilder (START, ZIEL, Bahnnummern, Streckentafeln, Banden). Selbst gezeichnet, keine Fotos, keine Marken.
Aufruf: python3 quelle/werkzeuge/rudern_bilder.py  ->  quelle/rudern/tex/bau_farbe.jpg (2048 x 1536), bau_norm.jpg (1024 x 768), Felder als quelle/rudern/bau_felder.js"""
import os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; W, H, P = 2048, 1536, 8
R = np.random.default_rng(403); FARBE = np.full((H, W, 3), 120, np.float32); NORM = np.zeros((H // 2, W // 2, 3), np.float32) + [128, 128, 255]; FELD = {}
smb = np.asarray(Image.open(D + 'smb/smb_farbe.jpg').convert('RGB'), np.float32); sno = np.asarray(Image.open(D + 'smb/smb_norm.jpg').convert('RGB'), np.float32); SF = json.load(open(D + 'smb/smb.json'))
FT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FT = FT if os.path.exists(FT) else '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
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
    if no is None and h is not None: hq = np.pad(h, P, mode=md); no = hoehe2norm(hq[::1, ::1].reshape(hq.shape[0] // 2, 2, hq.shape[1] // 2, 2).mean((1, 3)))
    elif no is not None: no = np.pad(no, ((P // 2, P // 2), (P // 2, P // 2), (0, 0)), mode=md)
    if no is not None: a, b = (y - P) // 2, (x - P) // 2; NORM[a:a + no.shape[0], b:b + no.shape[1]] = no[:H // 2 - a, :W // 2 - b]
    FELD[name] = [x, y, ww, hh]
def aus(name, ziel, x, y):
    a, b, w, h = SF[name]; setz(ziel, x, y, smb[b:b + h, a:a + w], no=sno[b // 2:(b + h) // 2, a // 2:(a + w) // 2])
for n, x, y in (('zink', 8, 8), ('lack', 520, 8), ('beton', 1032, 8), ('holz', 8, 520)): aus(n, n, x, y)
def klinker(n=496):
    c = np.ones((n, n, 3), np.float32) * [150, 140, 128]; h = np.zeros((n, n), np.float32); re, br = 16, 5; zh, zw = n / re, n / br
    for r in range(re):
        for i in range(-1, br + 1):
            f = R.random(); ton = np.array([148, 74, 56]) * (0.78 + 0.4 * f) + np.array([10, 4, 0]) * R.standard_normal(); rs = np.random.default_rng((r * 31 + (i % br) * 7) + 5); f = rs.random(); ton = np.array([150, 76, 58]) * (0.74 + 0.42 * f) + np.array([14, 6, 2]) * (rs.random() - 0.5) * 2
            x0 = int(i * zw + (zw / 2 if r % 2 else 0) + 2.5); x1 = int(x0 + zw - 5); y0 = int(r * zh + 2.5); y1 = int((r + 1) * zh - 2.5); a, b = max(0, x0), min(n, x1)
            if b > a: c[y0:y1, a:b] = ton; h[y0:y1, a:b] = 3 + rs.random()
    k = 0.84 + 0.32 * okt(n, n, 40, 40, 3); c *= k[..., None]; return c, h + okt(n, n, 80, 80, 2) * 0.8
def trapez(n=496):
    """Trapezblech: 10 Wellen je Bild, Schrauben, leichte Schlieren; helle Grundfarbe, wird im Spiel eingefärbt"""
    x = np.arange(n) / n * 10 % 1; pr = np.clip(np.minimum((x - 0.08) / 0.12, (0.62 - x) / 0.12), 0, 1); h = np.repeat((pr * 9)[None], n, 0).astype(np.float32); s = 222 - 26 * (1 - pr) - 34 * ((x > 0.62) & (x < 0.72)) + 14 * ((x > 0.08) & (x < 0.14)); c = np.repeat(s[None], n, 0)[..., None] * np.array([1, 1, 1.0]); st = okt(n, n, 3, 90, 3); c = c * (0.88 + 0.22 * st)[..., None]
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for j in range(2):
        for i in range(10): X, Y = (i + 0.35) / 10 * n, (j * 0.5 + 0.02) * n + 6; d.ellipse([X - 3, Y - 3, X + 3, Y + 3], fill=(150, 152, 156)); d.line([X, Y + 4, X, Y + 30], fill=(190, 188, 182))
    return np.asarray(im, np.float32), h.astype(np.float32)
def tor(w=496, h=496):
    """Sektionaltor: fünf Felder mit Sicken, oben Fensterband, Griff"""
    c = np.ones((h, w, 3), np.float32) * [214, 217, 220]; ho = np.zeros((h, w), np.float32); f = h / 5
    for i in range(5):
        y0 = int(i * f); c[y0:y0 + 4] = [96, 98, 102]; ho[y0:y0 + 4] = -4; c[y0 + 4:y0 + 7] = [236, 238, 240]
        for k in (0.33, 0.66): y = int(y0 + f * k); c[y:y + 3] *= 0.86; ho[y:y + 3] = -1.5
    im = Image.fromarray(np.clip(c * (0.94 + 0.1 * okt(h, w, 6, 6))[..., None], 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); y0 = int(f * 1.18); y1 = int(f * 1.86)
    for i in range(5): x0 = int(w * (0.045 + i * 0.187)); x1 = x0 + int(w * 0.16); d.rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 5], fill=(70, 74, 80)); d.rectangle([x0, y0, x1, y1], fill=(58, 78, 94)); d.polygon([(x0, y1), (x0 + (x1 - x0) * 0.5, y0), (x0 + (x1 - x0) * 0.8, y0), (x0 + (x1 - x0) * 0.3, y1)], fill=(108, 132, 150))
    d.rectangle([w * 0.46, h * 0.86, w * 0.54, h * 0.885], fill=(40, 42, 46)); a = np.asarray(im, np.float32).copy(); a[-34:] *= np.linspace(1, 0.7, 34)[:, None, None]; return a, ho
def glas(w=496, h=360):
    """Fensterband: Himmel spiegelt sich, dahinter schemenhaft Decke und Jalousien, vier Rahmenfelder"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); t = y / h; c = np.stack([70 + 70 * (1 - t), 96 + 78 * (1 - t), 118 + 80 * (1 - t)], -1); wo = okt(h, w, 3, 4, 4); c += ((wo - 0.5) * 90 * (1 - t * 0.7))[..., None]; c *= (0.9 - 0.25 * (t > 0.72))[..., None]
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for i in (1,): 
        for k in range(9): d.line([(w * 0.25 * i, 14 + k * 9), (w * 0.25 * (i + 1), 14 + k * 9)], fill=(168, 176, 182), width=4)
    d.rectangle([0, h * 0.76, w, h], fill=None); ho = np.zeros((h, w), np.float32)
    for i in range(5): X = i * w / 4; d.rectangle([X - 7, 0, X + 7, h], fill=(54, 60, 68)); d.line([X - 4, 0, X - 4, h], fill=(92, 100, 110), width=2)
    for Y in (0, h * 0.76, h): d.rectangle([0, Y - 7, w, Y + 7], fill=(54, 60, 68))
    a = np.asarray(im, np.float32); m = np.abs(a - [54, 60, 68]).sum(-1) < 14; ho[m] = 3; return a, ho
def rost(n=232):
    c = np.ones((n, n, 3), np.float32) * [30, 33, 36]; h = np.zeros((n, n), np.float32)
    for i in range(0, n, 29): c[:, i:i + 7] = [150, 154, 158]; h[:, i:i + 7] = 3
    for i in range(0, n, 58): c[i:i + 6] = [138, 142, 146]; h[i:i + 6] = 3
    return c, h
def schild(w, h, t, bg, fg, gr=0.62, rand=None, schmutz=0.10, unten=None):
    k = 3; im = Image.new('RGB', (w * k, h * k), bg); d = ImageDraw.Draw(im)
    if rand: d.rectangle([5 * k, 5 * k, w * k - 5 * k, h * k - 5 * k], outline=rand, width=3 * k)
    if unten: d.rectangle([0, h * k * 0.82, w * k, h * k], fill=unten)
    s = int(h * k * gr); f = ImageFont.truetype(FT, s)
    while d.textlength(t, font=f) > w * k * 0.9: s = int(s * 0.94); f = ImageFont.truetype(FT, s)
    b = d.textbbox((0, 0), t, font=f); d.text((w * k / 2 - (b[0] + b[2]) / 2, h * k * (0.41 if unten else 0.5) - (b[1] + b[3]) / 2), t, font=f, fill=fg); a = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32); s = okt(h, w, 3, max(3, w // 24), 3); return a * (1 - schmutz * 1.6 * np.clip(s - 0.35, 0, 1) * np.linspace(0.5, 1.4, h)[:, None])[..., None]
c, h = klinker(); setz('klinker', 1544, 8, c, h, kachel=True); c, h = trapez(); setz('trapez', 1032, 520, c, h, kachel=True); c, h = tor(); setz('tor', 1544, 520, c, h); c, h = glas(); setz('glas', 8, 1032, c, h); c, h = rost(); setz('rost', 1800, 1032, c, h)
setz('start', 520, 1032, schild(624, 168, 'START', '#f4f4f0', '#c4242a', 0.7, '#c4242a')); setz('ziel', 1160, 1032, schild(624, 168, 'ZIEL', '#c4242a', '#ffffff', 0.72, '#ffffff'))
for i in range(8): setz('n%d' % (i + 1), 520 + i * 156, 1216, schild(140, 140, str(i + 1), '#fafaf6', '#15181c', 0.78, '#15181c', 0.06))
for i, m in enumerate(range(250, 2000, 250)): setz('m%d' % m, 520 + i * 200, 1372, schild(184, 128, str(m), '#f8f8f4', '#15181c', 0.5, None, 0.08, '#c4242a' if m == 1750 else '#1f4f8f'))
setz('bande1', 8, 1408, schild(240, 60, 'REGATTA', '#1f4f8f', '#ffffff', 0.6)); setz('bande2', 264, 1408, schild(240, 60, '2000 METER', '#f2f2ee', '#1f4f8f', 0.52)); setz('verein', 8, 1484, schild(240, 44, 'RUDERVEREIN', '#f2f2ee', '#1c3a5e', 0.62)); setz('bande3', 264, 1484, schild(240, 44, 'SEEBLICK', '#c4242a', '#ffffff', 0.62))
setz('weiss', 1800, 1280, np.ones((60, 60, 3), np.float32) * 246); setz('gummi', 1876, 1280, np.ones((60, 60, 3), np.float32) * 38); setz('schwimm', 1952, 1280, np.ones((60, 80, 3), np.float32) * [196, 202, 206] * (0.86 + 0.24 * okt(60, 80, 4, 6))[..., None])
Image.fromarray(np.clip(FARBE + 0.5, 0, 255).astype(np.uint8)).save(D + 'rudern/tex/bau_farbe.jpg', quality=86, subsampling=0); Image.fromarray(np.clip(NORM + 0.5, 0, 255).astype(np.uint8)).save(D + 'rudern/tex/bau_norm.jpg', quality=88, subsampling=0)
open(D + 'rudern/bau_felder.js', 'w').write('/* erzeugt von werkzeuge/rudern_bilder.py */\nconst BAU={W:%d,H:%d,R:%s};\n' % (W, H, json.dumps(FELD, separators=(',', ':')))); print(len(FELD), 'Felder', os.path.getsize(D + 'rudern/tex/bau_farbe.jpg') // 1024, 'KB', os.path.getsize(D + 'rudern/tex/bau_norm.jpg') // 1024, 'KB')
