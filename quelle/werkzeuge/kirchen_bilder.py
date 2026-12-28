#!/usr/bin/env python3
"""0.402.0 Bildtafel der Kirchen und Einzelbauten (Modul KRB): Holzschindeln, Schiefer, Kupferblech, Bleiglas, Kirchentür, Uhr, Schallläden, Gittertür, Kalkputz, Quader, verwitterter Sandstein, Fels, Efeu.
Alles selbst gerechnet und gezeichnet, keine Fotos, keine Marken.
Aufruf: python3 quelle/werkzeuge/kirchen_bilder.py [Zielordner]  ->  quelle/krb/krb_farbe.jpg (1536), krb_norm.jpg (768), krb.json (Felder in Bildpunkten)"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
S = 1536; Q = 496; PAD = 8; K = 4
R = np.random.default_rng(400)
def rausch(h, w, zy, zx, kachel=False):
    zy, zx = max(2, int(zy)), max(2, int(zx)); a = R.random((zy, zx)).astype(np.float32)
    if kachel: a = np.pad(a, 2, mode='wrap'); im = Image.fromarray(a).resize((w * (zx + 4) // zx, h * (zy + 4) // zy), Image.BICUBIC); o = np.asarray(im, np.float32); y0, x0 = 2 * h // zy, 2 * w // zx; return o[y0:y0 + h, x0:x0 + w]
    return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC), np.float32)
def okt(h, w, zy, zx, n=4, p=0.55, kachel=False):
    o = np.zeros((h, w), np.float32); a = 1; s = 0
    for i in range(n): o += a * rausch(h, w, min(h // 2, zy * 2 ** i), min(w // 2, zx * 2 ** i), kachel); s += a; a *= p
    return o / s
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def misch(a, b, m): return a + (np.asarray(b, np.float32) - a) * m[..., None]
def flach(H, W, c): return np.ones((H, W, 3), np.float32) * np.asarray(c, np.float32)
FARBE = np.full((S, S, 3), 110, np.float32); HOEHE = np.zeros((S, S), np.float32); FELD = {}
def setz(name, x, y, rgb, h=0.0, kachel=False):
    H, W = rgb.shape[:2]; p = PAD; md = 'wrap' if kachel else 'edge'
    def leg(Z, a):
        a = np.asarray(a, np.float32)
        if a.ndim == 0: a = np.full((H, W), float(a), np.float32)
        q = np.pad(a, ((p, p), (p, p)) + ((0, 0),) * (a.ndim - 2), mode=md); y0, x0 = y - p, x - p; cy, cx = max(0, -y0), max(0, -x0); y1, x1 = min(S, y0 + q.shape[0]), min(S, x0 + q.shape[1]); Z[y0 + cy:y1, x0 + cx:x1] = q[cy:y1 - y0, cx:x1 - x0]
    leg(FARBE, rgb); leg(HOEHE, h); FELD[name] = [x, y, W, H]
def schind():
    """Lärchenschindeln, verwittert: silbergrau mit braunen und dunklen Stücken, 12 Reihen, ungleiche Breiten; randlos kachelbar."""
    n = 12; hh = Q / n; C = flach(Q, Q, [40, 36, 32]); Hh = np.zeros((Q, Q), np.float32); Y, X = np.mgrid[0:Q, 0:Q].astype(np.float32); fas = okt(Q, Q, 5, 60, 3, 0.6, True)
    for r in range(n + 1):
        x = float(R.random() * 20); k0 = r % n; rs = np.random.default_rng(900 + k0); x = -rs.random() * 20; br = []
        while x < Q: w = 15 + 21 * rs.random(); br.append((x, w)); x += w
        ue = br[-1][0] + br[-1][1] - Q; br = [(a, b) for a, b in br]
        for x0, w in br:
            t = rs.random(); u2 = rs.random(); lo = rs.random() * 0.10; schr = (rs.random() - 0.5) * 0.10
            y0 = (r - 0.04) * hh; v = (Y - y0) / hh; u = (X - x0) / w; bog = 1.12 + lo + schr * (u - 0.5); ma = (u > 0.035) & (u < 0.965) & (v >= 0) & (v < bog)
            if not ma.any(): continue
            basis = np.array([128, 124, 118]) if t < 0.62 else np.array([112, 98, 82]) if t < 0.88 else np.array([78, 72, 66]); f = 0.80 + 0.36 * u2; kante = ss(bog - v, 0.0, 0.09); oben = 0.70 + 0.30 * ss(v, 0.06, 0.42)
            C[ma] = (basis[None] * f * ((0.45 + 0.55 * kante) * oben * (0.80 + 0.40 * fas))[ma][:, None]); Hh[ma] = (0.25 + 1.25 * v + 0.35 * fas + (u2 - 0.5) * 0.35)[ma]
    fl = okt(Q, Q, 6, 5, 4, 0.55, True); C *= (0.84 + 0.32 * fl)[..., None]; mo = ss(okt(Q, Q, 9, 9, 4, 0.6, True) + 0.05 * (1.0 - Hh), 0.63, 0.78); C = misch(C, [92, 98, 62], mo * 0.42); return C, Hh * 1.9
def schief():
    """Schiefer in Schuppen, 14 Reihen, blaugrau bis bräunlich; randlos kachelbar."""
    n, m = 14, 13; hh, ww = Q / n, Q / m; C = flach(Q, Q, [26, 28, 31]); Hh = np.zeros((Q, Q), np.float32); Y, X = np.mgrid[0:Q, 0:Q].astype(np.float32)
    for r in range(-1, n + 1):
        for k in range(-1, m + 1):
            rs = np.random.default_rng(5000 + (r % n) * 97 + (k % m)); x0 = k * ww + (ww / 2 if r & 1 else 0); y0 = r * hh; u = (X - x0) / ww; v = (Y - y0) / hh; bog = 1.30 - 0.42 * (np.abs(u - 0.5) * 2) ** 2.2; ma = (u > 0.02) & (u < 0.98) & (v >= -0.02) & (v < bog)
            if not ma.any(): continue
            t = rs.random(); f = 0.78 + 0.34 * rs.random(); col = (np.array([92, 98, 108]) if t < 0.8 else np.array([104, 100, 98])) * f; rand = ss(bog - v, 0.0, 0.10); C[ma] = col[None] * ((0.55 + 0.45 * rand) * (0.82 + 0.18 * ss(v, 0.1, 0.5)))[ma][:, None]; Hh[ma] = (0.35 + 1.0 * v + (t - 0.5) * 0.25)[ma]
    fl = okt(Q, Q, 5, 5, 5, 0.6, True); C *= (0.80 + 0.40 * fl)[..., None]; C = misch(C, [128, 126, 112], ss(okt(Q, Q, 14, 14, 3, 0.6, True), 0.70, 0.82) * 0.30); return C, Hh * 1.6 + fl * 0.3
def kupfer(H, W):
    """Kupferblech mit Stehfalzen, grün angelaufen, dunkle Läufer."""
    X = np.mgrid[0:H, 0:W][1].astype(np.float32); Y = np.mgrid[0:H, 0:W][0].astype(np.float32); fl = okt(H, W, 6, 5, 5, 0.6, True); lauf = okt(H, W, 3, 40, 3, 0.6, True); c = flach(H, W, [112, 150, 134]) * (0.72 + 0.42 * fl)[..., None]; c = misch(c, [92, 84, 66], ss(lauf + 0.3 * fl, 0.72, 0.95) * 0.75); c = misch(c, [150, 184, 166], ss(okt(H, W, 10, 9, 4, 0.6, True), 0.60, 0.80) * 0.4)
    b = W / 4; u = np.abs(((X + b / 2) % b) - b / 2); falz = 1 - ss(u, 1.2, 3.6); c *= (1 - 0.42 * ss(u, 6, 2.5) + 0.62 * falz)[..., None]; q = (np.abs((Y + (np.floor(X / b) % 2) * H / 4) % (H / 2) - 2) < 1.2); c[q] *= 0.72; return c, falz * 3.2 + fl * 0.5
def zeichne(W, H, f):
    im = Image.new('RGB', (W * K, H * K), '#000'); d = ImageDraw.Draw(im); f(d, lambda *q: [(x * K, y * K) for x, y in q]); return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)
def glas(W, H):
    """Bleiglas: Rauten in Grau, Grün, Blau, etwas Gold und Rot am Rand, Windeisen; von außen dunkel und spiegelnd."""
    rs = np.random.default_rng(31); fr = []; nx = 7; w = (W - 26) / nx; hh = w * 1.45; F = ['#4a5a62', '#53676a', '#3d4b55', '#5f7270', '#46565a', '#6b7a72', '#39464c', '#546273']; RA = ['#6e2f2a', '#7a6432', '#2f4f6e', '#3f5a3c']
    def m(d, P):
        d.rectangle([0, 0, W * K, H * K], fill='#15171a')
        for j in range(-1, int(H / (hh / 2)) + 2):
            for i in range(-1, nx + 1):
                cx = 13 + (i + 0.5 + (0.5 if j & 1 else 0)) * w; cy = j * hh / 2; r = 0.93; d.polygon(P((cx, cy - hh / 2 * r), (cx + w / 2 * r, cy), (cx, cy + hh / 2 * r), (cx - w / 2 * r, cy)), fill=F[rs.integers(0, len(F))])
        d.rectangle([0, 0, 13 * K, H * K], fill='#15171a'); d.rectangle([(W - 13) * K, 0, W * K, H * K], fill='#15171a'); st = 21
        for y in range(0, H, st):
            for x in (1.5, W - 11.5): d.rectangle([x * K, (y + 1) * K, (x + 10) * K, (y + st - 1) * K], fill=RA[(y // st + (x > 9)) % 4])
        for k in range(1, 6): y = H * k / 6; d.rectangle([0, (y - 1.3) * K, W * K, (y + 1.3) * K], fill='#0c0d0f')
        d.rectangle([(W / 2 - 1.2) * K, 0, (W / 2 + 1.2) * K, H * K], fill='#0c0d0f')
    c = zeichne(W, H, m); b = okt(H, W, 26, 14, 3); himmel = np.linspace(1.25, 0.72, H, dtype=np.float32)[:, None]; c = c * ((0.62 + 0.76 * b) * himmel)[..., None]; h = okt(H, W, 40, 22, 2) * 0.9; return c, h
def tuer(W, H):
    """Zweiflügelige Eichentür mit Füllungen, Eisenbändern, Ring und Schlüsselblech."""
    def m(d, P):
        d.rectangle([0, 0, W * K, H * K], fill='#5a3d26')
        for s in (0, 1):
            x0 = 3 + s * (W / 2); x1 = x0 + W / 2 - 6
            for i in range(6): a = x0 + (x1 - x0) * i / 6; d.rectangle([a * K, 0, (a + (x1 - x0) / 6 - 1.1) * K, H * K], fill=['#6b4a2e', '#60412a', '#73512f', '#66462c', '#5b3e27', '#6e4d30'][(i + s * 3) % 6])
            for y0, y1 in ((0.30, 0.52), (0.58, 0.93)): d.rectangle([(x0 + 9) * K, y0 * H * K, (x1 - 9) * K, y1 * H * K], fill='#3a2616'); d.rectangle([(x0 + 12) * K, (y0 * H + 3) * K, (x1 - 12) * K, (y1 * H - 3) * K], fill='#74522f'); d.rectangle([(x0 + 18) * K, (y0 * H + 9) * K, (x1 - 18) * K, (y1 * H - 9) * K], fill='#82603a')
            for y in (0.26, 0.55, 0.955):
                yy = y * H; xa, xe = (x0 - 2, x1 - 14) if s == 0 else (x0 + 14, x1 + 2); d.rectangle([xa * K, (yy - 3) * K, xe * K, (yy + 3) * K], fill='#1c1b1a')
                for q in range(5): xx = xa + (xe - xa) * (q + 0.5) / 5; d.ellipse([(xx - 1.8) * K, (yy - 1.8) * K, (xx + 1.8) * K, (yy + 1.8) * K], fill='#55524c')
        d.rectangle([(W / 2 - 1.6) * K, 0, (W / 2 + 1.6) * K, H * K], fill='#1d130b'); y = H * 0.565; d.ellipse([(W / 2 + 8) * K, (y - 7) * K, (W / 2 + 22) * K, (y + 7) * K], outline='#262422', width=int(2.4 * K)); d.rectangle([(W / 2 + 12) * K, (y + 12) * K, (W / 2 + 18) * K, (y + 22) * K], fill='#201f1d')
    c = zeichne(W, H, m); fa = okt(H, W, 4, 46, 3); c = c * (0.74 + 0.52 * fa)[..., None]; unten = ss(np.mgrid[0:H, 0:W][0].astype(np.float32) / H, 0.86, 1.0); c = misch(c, [96, 88, 76], unten * 0.35); g = c.mean(-1); return c, g / 60
def uhr(W):
    """Turmuhr: helles Blatt, schwarzer Ring, goldene römische Ziffern, Minutenstriche; Zeiger werden als Bauteil aufgesetzt."""
    f = None
    for r, _, fs in os.walk('/usr/share/fonts'):
        for n in fs:
            if n == 'LiberationSerif-Bold.ttf': f = os.path.join(r, n)
    im = Image.new('RGB', (W * K, W * K), '#d9d2c0'); d = ImageDraw.Draw(im); c = W * K / 2; e = lambda r, **k: d.ellipse([c - r * c, c - r * c, c + r * c, c + r * c], **k); e(0.99, fill='#b9974a'); e(0.955, fill='#22242a'); e(0.60, fill='#e8e2d2'); e(0.62, outline='#b9974a', width=int(3 * K)); ft = ImageFont.truetype(f, int(W * K * 0.105))
    for i in range(60):
        a = i / 60 * 2 * math.pi; r0, r1 = (0.875, 0.94) if i % 5 else (0.86, 0.945); d.line([c + math.sin(a) * r0 * c, c - math.cos(a) * r0 * c, c + math.sin(a) * r1 * c, c - math.cos(a) * r1 * c], fill='#d8b765', width=int((0.9 if i % 5 else 2.2) * K))
    for i, z in enumerate(['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']):
        t = Image.new('L', (int(W * K * 0.30), int(W * K * 0.15)), 0); td = ImageDraw.Draw(t); b = td.textbbox((0, 0), z, font=ft); td.text((t.width / 2 - (b[0] + b[2]) / 2, t.height / 2 - (b[1] + b[3]) / 2), z, font=ft, fill=255); t = t.rotate(-i * 30, expand=True, resample=Image.BICUBIC); a = i * math.pi / 6; im.paste('#e2c06a', (int(c + math.sin(a) * 0.735 * c - t.width / 2), int(c - math.cos(a) * 0.735 * c - t.height / 2)), t)
    o = np.asarray(im.resize((W, W), Image.LANCZOS), np.float32); v = okt(W, W, 5, 5, 4); return o * (0.86 + 0.24 * v)[..., None], 0.0
def lam(W, H):
    """Schallläden: schräge Holzlamellen, dahinter dunkel."""
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); n = 11; v = (Y / H * n) % 1; fa = okt(H, W, 60, 5, 3); c = flach(H, W, [104, 88, 70]) * ((0.42 + 0.72 * ss(v, 0.02, 0.62)) * (1 - 0.86 * ss(v, 0.70, 0.76)) * (0.78 + 0.44 * fa))[..., None]; for_ = (np.abs(X - W / 2) < 3) | (X < 5) | (X > W - 5); c[for_] = np.array([92, 78, 62]) * 0.9; return c, (v < 0.72) * v * 2.6 + for_ * 1.0
def gittertor(W, H):
    """Schmiedeeisernes Tor vor dunklem Raum."""
    def m(d, P):
        d.rectangle([0, 0, W * K, H * K], fill='#101112')
        for i in range(9): x = W * (i + 0.5) / 9; d.rectangle([(x - 1.5) * K, 8 * K, (x + 1.5) * K, H * K], fill='#4a4640'); d.polygon(P((x - 4, 14), (x, 2), (x + 4, 14)), fill='#5a554c')
        for y in (0.12, 0.52, 0.94): d.rectangle([0, (y * H - 2.5) * K, W * K, (y * H + 2.5) * K], fill='#4f4b44')
        d.rectangle([(W / 2 - 3) * K, 0, (W / 2 + 3) * K, H * K], fill='#565148')
        for s in (0.27, 0.73):
            for y, r in ((0.32, 15), (0.73, 17)): d.ellipse([(s * W - r) * K, (y * H - r) * K, (s * W + r) * K, (y * H + r) * K], outline='#5f5a50', width=int(2.6 * K)); d.ellipse([(s * W - r * 0.45) * K, (y * H - r * 0.45) * K, (s * W + r * 0.45) * K, (y * H + r * 0.45) * K], outline='#5f5a50', width=int(2 * K))
    c = zeichne(W, H, m); v = okt(H, W, 9, 5, 4); r = ss(okt(H, W, 7, 5, 4), 0.55, 0.8) * (c.mean(-1) > 40); return misch(c * (0.75 + 0.5 * v)[..., None], [104, 62, 38], r * 0.45), c.mean(-1) / 28
def kalk():
    """Kalkputz, Kelle verrieben, ohne Laufspuren (die kommen aus den Eckfarben); randlos."""
    g = okt(Q, Q, 5, 5, 5, 0.6, True); f = okt(Q, Q, 62, 62, 3, 0.7, True); w = okt(Q, Q, 22, 9, 3, 0.6, True); c = flach(Q, Q, [223, 218, 207]) * (0.90 + 0.13 * g + 0.07 * f)[..., None]; c = misch(c, [196, 188, 172], ss(g, 0.60, 0.80) * 0.35); return c, f * 0.8 + w * 0.8
def quad():
    """Quadermauer: sechs Lagen, wechselnde Längen, enge helle Fugen, scharrierte Flächen; randlos."""
    n = 6; hh = Q / n; Y, X = np.mgrid[0:Q, 0:Q].astype(np.float32); C = flach(Q, Q, [150, 142, 126]); Hh = np.zeros((Q, Q), np.float32); fein = okt(Q, Q, 70, 70, 3, 0.7, True); mit = okt(Q, Q, 14, 14, 4, 0.6, True); schl = okt(Q, Q, 9, 110, 2, 0.6, True)
    for r in range(n):
        rs = np.random.default_rng(7100 + r); br = []; x = 0.0
        while x < Q - 60: w = 95 + 105 * rs.random(); w = Q - x if Q - x - w < 60 else w; br.append((x, w)); x += w
        off = rs.random() * Q
        for x0, w in br:
            u = (X - x0 - off) % Q; v = Y - r * hh; rn = np.minimum(np.minimum(u, w - u), np.minimum(v, hh - v)) + (mit - 0.5) * 3.0; ma = (u < w) & (v >= 0) & (v < hh); t = rs.random(); b = np.array([196, 186, 163]) if t < 0.5 else np.array([186, 172, 146]) if t < 0.8 else np.array([184, 176, 158]); f = 0.90 + 0.17 * rs.random(); k = ss(rn, 1.0, 4.2)
            C[ma] = (C * (1 - k)[..., None] + b * (f * (0.80 + 0.20 * mit + 0.14 * fein + 0.08 * schl) * k)[..., None])[ma]; Hh[ma] = (k * 2.6 + fein * 0.9 + mit * 0.8 + schl * 0.5)[ma]
    return misch(C, [120, 112, 98], ss(okt(Q, Q, 6, 10, 4, 0.6, True), 0.58, 0.80) * 0.35), Hh
def sand():
    """Verwitterter Elbsandstein: gelbgrau mit dunkler Kruste und Laufspuren; randlos."""
    g = okt(Q, Q, 5, 6, 5, 0.62, True); l = okt(Q, Q, 2, 24, 4, 0.7, True); f = okt(Q, Q, 80, 80, 2, 0.7, True); s = okt(Q, Q, 30, 4, 3, 0.6, True); c = flach(Q, Q, [190, 180, 160]) * (0.80 + 0.20 * g + 0.16 * f + 0.08 * s)[..., None]; k = ss(g * 0.55 + l * 0.33 + f * 0.12, 0.44, 0.70); c = misch(c, [104, 99, 90], k * 0.50); return misch(c, [118, 122, 88], ss(okt(Q, Q, 8, 8, 3, 0.6, True), 0.66, 0.8) * 0.25), f * 1.4 + g * 2.0 - k * 0.5
def fels():
    """Fels: Bänke, Klüfte, Bruchkanten; grau, randlos."""
    b = okt(Q, Q, 4, 4, 6, 0.55, True); k = np.zeros((Q, Q), np.float32); a = 1.0
    for i in range(4): k += a * np.abs(rausch(Q, Q, 5 * 2 ** i, 4 * 2 ** i, True) - 0.5) * 2; a *= 0.6
    riss = 1 - ss(k + 0.25 * okt(Q, Q, 40, 40, 2, 0.7, True), 0.22, 0.62); bank = np.abs(((np.mgrid[0:Q, 0:Q][0] / Q * 4 + b * 2.2 + 0.25 * k) % 1) - 0.5) * 2; h = b * 9 + k * 5 - riss * 3 + ss(bank, 0.70, 0.98) * -4.0; f = okt(Q, Q, 60, 60, 3, 0.7, True); c = flach(Q, Q, [158, 152, 142]) * (0.62 + 0.36 * b + 0.13 * k + 0.12 * f)[..., None]; c *= (1 - 0.55 * riss * ss(b, 0.7, 0.3) - 0.22 * ss(bank, 0.70, 0.99))[..., None]; c = misch(c, [120, 104, 82], ss(okt(Q, Q, 5, 7, 4, 0.6, True), 0.56, 0.78) * 0.45); return misch(c, [104, 112, 74], ss(okt(Q, Q, 10, 10, 4, 0.6, True), 0.62, 0.78) * 0.40), h + f * 0.8
def efeu():
    """Efeuwand: viele fünflappige Blätter übereinander, helle Adern; randlos."""
    n = Q * 3; im = Image.new('RGB', (n, n), '#11180c'); hi = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); e = ImageDraw.Draw(hi); rs = np.random.default_rng(77); B = [(0, 1.0), (0.20, 0.55), (0.62, 0.62), (0.50, 0.18), (0.80, -0.18), (0.34, -0.30), (0.0, -0.42), (-0.34, -0.30), (-0.80, -0.18), (-0.50, 0.18), (-0.62, 0.62), (-0.20, 0.55)]
    for i in range(1500):
        t = i / 1500; r = (30 + 26 * rs.random()) * (1.05 - 0.15 * t); w = math.pi + (rs.random() - 0.5) * 2.2; cx, cy = rs.random(2) * n; hell = 0.40 + 0.62 * t + 0.16 * (rs.random() - 0.5); g = rs.random(); c = np.array([62, 92, 42]) * (1 - g) + np.array([92, 112, 50]) * g; c = tuple(int(min(255, v * hell)) for v in c); ad = tuple(int(min(255, v * 1.35 + 14)) for v in c); hv = int(40 + 200 * t); ca, sa = math.cos(w), math.sin(w)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                x, y = cx + ox, cy + oy
                if x < -80 or y < -80 or x > n + 80 or y > n + 80: continue
                P = [(x + (a * ca - b * sa) * r, y + (a * sa + b * ca) * r) for a, b in B]; d.polygon(P, fill=c, outline=tuple(int(v * 0.55) for v in c)); e.polygon(P, fill=hv)
                for j in (0, 2, 4, 8, 10): d.line([(x + 0.3 * r * sa, y - 0.3 * r * ca), (x + (P[j][0] - x) * 0.88, y + (P[j][1] - y) * 0.88)], fill=ad, width=2)
    return np.asarray(im.resize((Q, Q), Image.LANCZOS), np.float32), np.asarray(hi.resize((Q, Q), Image.LANCZOS), np.float32) / 255 * 5
c, h = schind(); setz('schind', 8, 8, c, h, True); c, h = schief(); setz('schief', 520, 8, c, h, True)
c, h = glas(232, 488); setz('glas', 8, 528, c, h); c, h = tuer(232, 360); setz('tuer', 256, 528, c, h); c, h = uhr(240); setz('uhr', 504, 528, c, h); c, h = kupfer(240, 256); setz('kupfer', 760, 528, c, h, True)
c, h = lam(240, 224); setz('lam', 504, 784, c, h); c, h = gittertor(128, 232); setz('tor', 760, 784, c, h); c, h = np.ones((112, 232, 3), np.float32) * [44, 54, 62], 0.0
x = np.mgrid[0:112, 0:232][1].astype(np.float32); y = np.mgrid[0:112, 0:232][0].astype(np.float32); c = flach(112, 232, [52, 66, 76]) * (1.35 - 0.8 * y / 112)[..., None]; c = misch(c, [178, 198, 210], (np.abs((x + y * 0.8) % 130 - 40) < 14) * 0.30); setz('scheibe', 256, 904, c, 0.0)
for n, f, x, y in (('kalk', kalk, 1032, 8), ('quad', quad, 1032, 520), ('fels', fels, 8, 1032), ('efeu', efeu, 520, 1032), ('sand', sand, 1032, 1032)): c, h = f(); setz(n, x, y, c, h, True)
O = sys.argv[1].rstrip('/') + '/' if len(sys.argv) > 1 else D + 'krb/'; os.makedirs(O, exist_ok=True); Image.fromarray(np.clip(FARBE + 0.5, 0, 255).astype(np.uint8)).save(O + 'krb_farbe.jpg', quality=86, subsampling=0)
h2 = HOEHE.reshape(S // 2, 2, S // 2, 2).mean((1, 3)); gx = (np.roll(h2, 1, 1) - np.roll(h2, -1, 1)) * 0.9; gy = (np.roll(h2, 1, 0) - np.roll(h2, -1, 0)) * 0.9; l = np.sqrt(gx ** 2 + gy ** 2 + 1); Image.fromarray(np.clip(np.stack([gx / l, -gy / l, 1 / l], -1) * 127.5 + 128, 0, 255).astype(np.uint8)).save(O + 'krb_norm.jpg', quality=88, subsampling=0)
json.dump(FELD, open(O + 'krb.json', 'w'), separators=(',', ':')); print(len(FELD), 'Felder', {f: os.path.getsize(O + f) // 1024 for f in sorted(os.listdir(O))})
