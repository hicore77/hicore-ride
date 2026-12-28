#!/usr/bin/env python3
"""0.382.0 Bildtafel der Straßenmöbel (Haltestelle, Wartehaus, Laterne, Papierkorb, Briefkasten, Infotafel, Wegweiser, Tor, Container, Trafohäuschen).
Alles selbst gerechnet: Holz, verzinkter Stahl, Lack, Beton, Putz, Dach aus Rauschen; Schilder, Aushänge und Beschriftungen gezeichnet;
Wanderkarten aus den Spieldaten (Höhenmodell, Straßennetz und Ortsnamen, OSM ODbL). Keine Fotos, keine Marken.
Aufruf: python3 quelle/werkzeuge/smb_bilder.py  ->  quelle/smb/smb_farbe.jpg (2048), smb_norm.jpg, smb_orm.jpg (1024: grün Rauheit, blau Metall), smb.json (Felder in Bildpunkten)"""
import os, json, base64, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
S = 2048
R = np.random.default_rng(380)
FD = '/usr/share/fonts/truetype/'
def finde(*n):
    for r, _, fs in os.walk('/usr/share/fonts'):
        for f in fs:
            if f in n: return os.path.join(r, f)
FB = finde('LiberationSans-Bold.ttf'); FR = finde('LiberationSans-Regular.ttf'); FN = finde('LiberationSansNarrow-Bold.ttf', 'Carlito-Bold.ttf') or FB; FS = finde('LiberationSerif-Bold.ttf') or FB
def ft(p, g): return ImageFont.truetype(p, int(g))

# ---------------------------------------------------------------- Rauschen
def rausch(h, w, zy, zx, seed=None):
    r = np.random.default_rng(seed) if seed is not None else R
    a = r.random((max(2, int(zy)) + 1, max(2, int(zx)) + 1)).astype(np.float32)
    return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC), np.float32)
def okt(h, w, zy, zx, n=4, p=0.55):
    o = np.zeros((h, w), np.float32); a = 1; s = 0
    for i in range(n): o += a * rausch(h, w, min(h, zy * 2 ** i), min(w, zx * 2 ** i)); s += a; a *= p
    return o / s
def wisch(a, r):
    for x in (0, 1):
        q = np.cumsum(np.pad(a, [(r + 1, r) if i == x else (0, 0) for i in (0, 1)], mode='edge'), x, dtype=np.float64); n = a.shape[x]; a = (np.take(q, np.arange(2 * r + 1, 2 * r + 1 + n), x) - np.take(q, np.arange(n), x)) / (2 * r + 1)
    return a.astype(np.float32)
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

FARBE = np.full((S, S, 3), 128, np.float32); HOEHE = np.zeros((S, S), np.float32); RAUH = np.full((S, S), 0.7, np.float32); METALL = np.zeros((S, S), np.float32)
FELD = {}
PAD = 8
def setz(name, x, y, rgb, h=None, rauh=0.7, metall=0.0):
    """Feld samt Rand (Bildrand nach außen fortgesetzt, damit kleine Bildstufen nichts vom Nachbarn zeigen)."""
    H, W = rgb.shape[:2]; p = PAD
    def leg(Z, a):
        a = np.asarray(a, np.float32)
        if a.ndim == 0: a = np.full((H, W), float(a), np.float32)
        q = np.pad(a, ((p, p), (p, p)) + ((0, 0),) * (a.ndim - 2), mode='edge'); y0, x0 = y - p, x - p
        cy, cx = max(0, -y0), max(0, -x0); Z[y0 + cy:y0 + q.shape[0], x0 + cx:x0 + q.shape[1]] = q[cy:cy + S - max(0, y0), cx:cx + S - max(0, x0)][:S - max(0, y0), :S - max(0, x0)]
    leg(FARBE, rgb); leg(HOEHE, h if h is not None else 0.0); leg(RAUH, rauh); leg(METALL, metall); FELD[name] = [x, y, W, H]
def misch(a, b, m): return a + (np.asarray(b, np.float32) - a) * m[..., None]
def flach(H, W, c): return np.ones((H, W, 3), np.float32) * np.asarray(c, np.float32)

# ---------------------------------------------------------------- Werkstoffe (496 px)
Q = 496
def zink():
    """Feuerverzinkter Stahl: Zinkblumen (Zellen), matte Schlieren, etwas Weißrost."""
    n = 520; px = R.random((n, 2)) * Q; to = R.random(n); best = np.full((Q, Q), 1e9, np.float32); z = np.zeros((Q, Q), np.int32); Y, X = np.mgrid[0:Q, 0:Q].astype(np.float32)
    for i in range(n):
        x0, x1 = int(max(0, px[i, 0] - 45)), int(min(Q, px[i, 0] + 45)); y0, y1 = int(max(0, px[i, 1] - 45)), int(min(Q, px[i, 1] + 45))
        d = (X[y0:y1, x0:x1] - px[i, 0]) ** 2 + (Y[y0:y1, x0:x1] - px[i, 1]) ** 2; b = best[y0:y1, x0:x1]; m = d < b; b[m] = d[m]; z[y0:y1, x0:x1][m] = i
    t = to[z]; sch = okt(Q, Q, 3, 26, 3); fl = okt(Q, Q, 6, 6, 4); v = 150 + 22 * (t - 0.5) + 26 * (sch - 0.5) + 30 * (fl - 0.5) + 6 * (R.random((Q, Q)) - 0.5)
    c = np.stack([v * 0.985, v * 1.0, v * 1.02], -1); w = ss(okt(Q, Q, 8, 8, 4), 0.62, 0.8); c = misch(c, [188, 190, 188], w * 0.45)
    return c, (t - 0.5) * 0.25 + fl * 0.3, 0.42 + 0.16 * fl + 0.25 * w + 0.1 * t, 0.78 - 0.5 * w
def lack():
    """Lackiertes Blech, fast weiß (Farbe kommt aus dem Netz): Schmutzläufer, Kratzer, abgeplatzte Stellen, unten Spritzdreck."""
    fl = okt(Q, Q, 5, 5, 5); la = okt(Q, Q, 3, 60, 3); v = 232 + 22 * (fl - 0.5) + 18 * (la - 0.5); c = np.stack([v, v, v * 0.985], -1)
    k = Image.new('L', (Q, Q), 0); d = ImageDraw.Draw(k)
    for _ in range(46): x, y = R.random(2) * Q; a = R.random() * 6.28; l = 6 + R.random() * 46; d.line([x, y, x + math.cos(a) * l, y + math.sin(a) * l], fill=int(40 + R.random() * 120), width=1)
    kr = np.asarray(k, np.float32) / 255; c = misch(c, [150, 148, 142], kr * 0.7)
    ab = ss(okt(Q, Q, 46, 46, 3) + 0.5 * (okt(Q, Q, 3, 3, 2) - 0.5), 0.905, 0.94); c = misch(c, [142, 112, 92], ab * 0.6)
    Y = np.linspace(0, 1, Q)[:, None]; dr = ss(Y + 0.5 * (okt(Q, Q, 9, 26, 3) - 0.5), 0.86, 1.12); c = misch(c, [120, 108, 90], dr * 0.55)
    return c, -ab * 0.35 - kr * 0.2 + 0.12 * fl, np.clip(0.36 + 0.2 * fl + 0.4 * ab + 0.35 * dr, 0, 1), 0.0
def beton():
    fl = okt(Q, Q, 3, 3, 6); fe = okt(Q, Q, 90, 90, 3); v = 158 + 46 * (fl - 0.5) + 20 * (fe - 0.5) + 8 * (R.random((Q, Q)) - 0.5); c = np.stack([v * 1.01, v * 0.995, v * 0.955], -1)
    po = np.zeros((Q, Q), np.float32); im = Image.new('L', (Q, Q), 0); d = ImageDraw.Draw(im)
    for _ in range(240): x, y = R.random(2) * Q; r = 0.5 + R.random() ** 4 * 2.2; d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=int(120 + R.random() * 135))
    po = np.asarray(im, np.float32) / 255; c = misch(c, [84, 80, 72], po * 0.8)
    la = ss(okt(Q, Q, 2, 34, 4), 0.55, 0.8) * np.linspace(1, 0.2, Q)[:, None]; c = misch(c, [92, 90, 80], la * 0.5)
    gr = ss(okt(Q, Q, 5, 5, 5) + 0.35 * np.linspace(-0.6, 1, Q)[:, None], 0.66, 0.98); c = misch(c, [98, 106, 70], gr * 0.45)
    return c, fl * 0.8 + fe * 0.35 - po * 0.9, 0.86 + 0.1 * fe, 0.0
def putz():
    fe = okt(Q, Q, 120, 120, 2, 0.8); fl = okt(Q, Q, 3, 3, 5); v = 214 + 30 * (fe - 0.5) + 26 * (fl - 0.5); c = np.stack([v, v * 0.985, v * 0.94], -1)
    la = ss(okt(Q, Q, 2, 40, 4), 0.56, 0.86) * np.linspace(1, 0.35, Q)[:, None]; c = misch(c, [128, 122, 108], la * 0.5); Y = np.linspace(0, 1, Q)[:, None]
    so = ss(Y + 0.35 * (okt(Q, Q, 4, 18, 4) - 0.5), 0.78, 1.05); c = misch(c, [112, 106, 90], so * 0.65)
    ri = np.zeros((Q, Q), np.float32); im = Image.new('L', (Q, Q), 0); d = ImageDraw.Draw(im)
    for _ in range(1):
        x, y = R.random() * Q, 0.0 if R.random() < 0.6 else R.random() * Q
        for _ in range(60): nx, ny = x + (R.random() - 0.5) * 13, y + R.random() * 9; d.line([x, y, nx, ny], fill=200, width=1); x, y = nx, ny
    ri = np.asarray(im, np.float32) / 255; c = misch(c, [128, 124, 114], ri * 0.6)
    return c, fe * 0.55 - ri * 0.7, 0.92, 0.0
def holz():
    """8 Bretter je 60 px hoch (Faser waagerecht), 1000 px = 2 m; Brett 8 = Hirnholz. Verfahren wie bei der Parkbank (PBANK): Jahresringe quer durchs Brett geschnitten."""
    W, Z = 1008, 60; C = np.zeros((Z * 8, W, 3), np.float32); Hh = np.zeros((Z * 8, W), np.float32)
    for z in range(8):
        x = np.linspace(0, 200, W, dtype=np.float32)[None, :]; y = ((np.arange(Z, dtype=np.float32) + 0.5) / Z * 12 - 6)[:, None]
        per = 0.40 + R.random() * 0.25; alt = 0.55 + R.random() * 0.35
        if z == 7: X = (np.arange(W) % 60 / 60 * 12 - 6)[None, :]; r = np.hypot(X + 1.5, (y + 9) * 0.9) + okt(Z, W, 3, 40, 2) * 0.5; ast = np.zeros((Z, W), np.float32)
        else:
            cy = (R.random() - 0.5) * 10 + rausch(1, W, 1, 4)[0][None, :] * 4; cz = 1.2 + R.random() * 3.5 + (R.random() - 0.5) * 2.6 * x / 200 + rausch(1, W, 1, 7)[0][None, :] * 1.6; py = np.repeat(y, W, 1) - cy; ast = np.zeros((Z, W), np.float32)
            for _ in range(R.integers(1, 5)):
                kx, ky, kr = 12 + R.random() * 176, (R.random() - 0.5) * 8, 0.5 + R.random() * 0.75; a = (x - kx) / (kr * 2.6); b = (y - ky) / kr; q = a * a + b * b; w = np.exp(-np.minimum(q, 40) * 0.55); py = py + np.sign(b) * w * 1.1; ast = np.maximum(ast, 1 - q)
            r = np.hypot(py, cz) + (okt(Z, W, 9, 22, 2) - 0.5) * 0.34
        f = r / per; f = f - np.floor(f); sp = np.where(f < 0.82, (f / 0.82) ** 3.2, (1 - f) / 0.18); fa = okt(Z, W, 30, 60, 2); fb = rausch(Z, W, 58, 260); ri = np.zeros((Z, W), np.float32)
        if z < 7:
            im = Image.new('L', (W, Z), 0); d = ImageDraw.Draw(im)
            for _ in range(R.integers(5, 10)):
                e = R.random(); X0 = 0 if e < 0.35 else W if e > 0.65 else R.random() * W; yy = R.random() * Z; l = 40 + R.random() * 260; n = 14; P = [(X0 + (l if X0 < W / 2 else -l) * i / n, yy + (R.random() - 0.5) * 2.2) for i in range(n + 1)]; d.line(P, fill=int(150 + R.random() * 105), width=1 if R.random() < 0.7 else 2)
            ri = np.asarray(im, np.float32) / 255
        l = 1 - 0.36 * sp - 0.15 * (fa - 0.5) - 0.12 * (fb - 0.5) + 0.22 * (okt(Z, W, 2, 9, 3) - 0.5)
        if z == 7: l = l * 0.7
        c = np.stack([190 * l, (150 - 9 * sp) * l, (110 - 13 * sp) * l], -1); gm = c.mean(-1, keepdims=True); gr = np.clip(alt + (okt(Z, W, 2, 8, 3) - 0.5) * 1.1, 0, 0.92)[..., None]
        c = c + (gm * np.array([1.09, 1.02, 0.92]) - c) * gr * 0.8; a = np.clip(ast * 2.2, 0, 1) * 0.72 * (ast > 0); c = misch(c, [70, 45, 30], a); c = misch(c, [32, 26, 20], ri * 0.85)
        k = 1 - 0.32 * (np.abs(y) / 6) ** 8; c = c * k[..., None]; C[z * Z:(z + 1) * Z] = c; Hh[z * Z:(z + 1) * Z] = 0.55 * sp + 0.3 * fa + 0.15 * fb - 1.6 * ri + 0.3 * a
    return C, Hh * 0.9, 0.82, 0.0
def ziegel():
    """Biberschwanz, 6 Reihen, leicht verschobene Farben, Moos in den Fugen."""
    n, m = 8, 9; hh, ww = Q / n, Q / m; C = flach(Q, Q, [60, 44, 38]); Hh = np.zeros((Q, Q), np.float32); Y, X = np.mgrid[0:Q, 0:Q].astype(np.float32)
    for r in range(-1, n + 1):
        for k in range(-1, m + 1):
            x0 = k * ww + (ww / 2 if r & 1 else 0); y0 = r * hh; u = (X - x0) / ww; v = (Y - y0) / hh; bog = 1.0 - 0.34 * (np.abs(u - 0.5) * 2) ** 2.4 + 0.22; ma = (u > 0.03) & (u < 0.97) & (v >= -0.02) & (v < bog)
            if not ma.any(): continue
            t = R.random(); f = 0.72 + 0.36 * R.random(); col = np.array([172, 104, 80]) * f + (t - 0.5) * np.array([26, 22, 18]); rand = ss(bog - v, 0.0, 0.10); C[ma] = (col[None] * (0.55 + 0.45 * rand[ma])[:, None]); Hh[ma] = (0.35 + 1.1 * v)[ma]
    fl = okt(Q, Q, 40, 40, 3); C = C * (0.84 + 0.32 * fl)[..., None]; mo = ss(okt(Q, Q, 6, 6, 5) + 0.10 * (1.2 - Hh), 0.64, 0.80); C = misch(C, [82, 92, 52], mo * 0.6); C = misch(C, [70, 64, 58], ss(okt(Q, Q, 3, 3, 4), 0.45, 0.8) * 0.35)
    return C, Hh * 1.8 + fl * 0.3 + mo * 0.3, 0.88, 0.0
def bahn():
    """Besandete Bitumenbahn: grau, Stöße alle 25 cm versetzt, Moospolster, helle Trockenränder."""
    fe = okt(Q, Q, 170, 170, 2, 0.9); fl = okt(Q, Q, 4, 4, 5); v = 92 + 44 * (fe - 0.5) + 30 * (fl - 0.5); C = np.stack([v * 1.02, v, v * 0.97], -1); Hh = fe * 0.8
    for i in range(1, 4): y = int(i * Q / 4); C[y - 2:y + 1] *= 0.55; Hh[y - 2:] -= 0.9
    mo = ss(okt(Q, Q, 7, 7, 5), 0.6, 0.72); C = misch(C, [84, 98, 52], mo * 0.75); C = misch(C, [132, 128, 118], ss(okt(Q, Q, 3, 9, 4), 0.55, 0.85) * 0.35)
    return C, Hh + mo * 1.6, 0.93, 0.0
a = zink(); setz('zink', 8, 8, *a)
a = lack(); setz('lack', 520, 8, *a)
a = beton(); setz('beton', 1032, 8, *a)
a = putz(); setz('putz', 1544, 8, *a)
a = holz(); setz('holz', 8, 520, *a)
a = ziegel(); setz('ziegel', 1032, 520, *a)
a = bahn(); setz('bahn', 1544, 520, *a)

# ---------------------------------------------------------------- Drucke und Schilder (3fach gezeichnet, dann verkleinert)
K = 3
def blatt(w, h, f): im = Image.new('RGB', (w * K, h * K), f); return im, ImageDraw.Draw(im)
def txt(d, x, y, s, g, f='#1b1b1e', p=None, a='mm', w=None):
    p = p or FB; g = g * K
    if w:
        while d.textlength(s, font=ft(p, g)) > w * K and g > 6: g -= 1
    d.text((x * K, y * K), s, font=ft(p, g), fill=f, anchor=a)
def ab(im): return np.asarray(im.resize((im.width // K, im.height // K), Image.LANCZOS), np.float32)
def alt(c, st=1.0, seed=None):
    """Gebrauchsspuren auf Schildern: matte Flecken, Läufer, Staub unten."""
    H, W = c.shape[:2]; fl = okt(H, W, 4, 4, 4); c = c * (1 - 0.10 * st * (1 - fl))[..., None]; la = ss(okt(H, W, 2, max(6, W / 12), 3), 0.55, 0.85); c = misch(c, [128, 122, 108], la * 0.22 * st)
    return misch(c, [126, 116, 98], ss(np.linspace(0, 1, H)[:, None] + 0.4 * (okt(H, W, 3, 8, 3) - 0.5), 0.82, 1.15) * 0.35 * st)
LISTE = []
def leg(name, im, h=None, rauh=0.55, metall=0.0, st=1.0):
    c = ab(im) if isinstance(im, Image.Image) else im; LISTE.append((name, alt(c, st), h, rauh, metall))
def packen():
    """Drucke nach Höhe sortiert in Regalen ins untere Bild; niedrige füllen den Rest eines Regals in Spalten."""
    offen = sorted(LISTE, key=lambda q: (-q[1].shape[0], -q[1].shape[1])); y = 1032
    while offen:
        H = offen[0][1].shape[0]; x = 8
        if y + H + 8 > S: raise SystemExit('Bildtafel voll bei ' + offen[0][0])
        while True:
            sp = next((q for q in offen if x + q[1].shape[1] + 8 <= S), None)
            if sp is None: break
            W = sp[1].shape[1]; yy = y
            while sp is not None:
                offen = [q for q in offen if q is not sp]; setz(sp[0], x, yy, *sp[1:]); yy += sp[1].shape[0] + 16; sp = next((q for q in offen if q[1].shape[1] <= W and yy + q[1].shape[0] <= y + H), None)
            x += W + 16
        y += H + 16
    return y
def kreis(d, x, y, r, f): d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=f)
def box(d, x0, y0, x1, y1, f, r=0, o=None, w=1): d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], r * K, fill=f, outline=o, width=int(w * K))
GELB, GRUEN = '#f6c80e', '#0f6b3b'

# --- Wanderkarten aus Höhenmodell, Straßennetz, Orten
def netz(p):
    n = json.load(open(D + p)); d = n['dem']; a = np.frombuffer(base64.b64decode(d['d']), '<i2').reshape(d['nz'], d['nx']).astype(np.int64); h = np.cumsum(a, 1) / 10.0 + n['Y0']; E = []
    for e in n['edges']:
        b = np.frombuffer(base64.b64decode(e[5]), '<i2').reshape(-1, 3).astype(np.int64); s = n['nodes'][e[0]]; E.append((np.cumsum(b[:, 0]) / 4 + s[0], np.cumsum(b[:, 1]) / 4 + s[1], str(e[3])))
    return n, h.astype(np.float32), d, E
def karte(W, H, p, x0, x1, z0, orte, titel, fuss, wald, geb=(255, 255, 255), hier=None, gipfel=()):
    n, h, d, E = netz(p); kh = 40; mW, mH = W - 16, H - kh - 40; z1 = z0 + (x1 - x0) * mH / mW; X = (np.linspace(x0, x1, mW * 2) - d['x0']) / d['cell']; Z = (np.linspace(z0, z1, mH * 2) - d['z0']) / d['cell']
    xi = np.clip(X, 0, d['nx'] - 1.01); zi = np.clip(Z, 0, d['nz'] - 1.01); i = xi.astype(int); j = zi.astype(int); fx = (xi - i)[None, :]; fz = (zi - j)[:, None]
    g = (h[np.ix_(j, i)] * (1 - fx) + h[np.ix_(j, i + 1)] * fx) * (1 - fz) + (h[np.ix_(j + 1, i)] * (1 - fx) + h[np.ix_(j + 1, i + 1)] * fx) * fz; g = wisch(wisch(g, 2), 2)
    gy, gx = np.gradient(g); m = (x1 - x0) / (mW * 2); s = np.clip(0.80 + (gx - gy * 0.0 + gx * 0 + (gx + gy) * 0.5) / m * -0.9, 0.45, 1.12); t = np.clip((g - np.percentile(g, 3)) / max(1, np.percentile(g, 97) - np.percentile(g, 3)), 0, 1)
    c = np.stack([np.interp(t, [0, .5, 1], wald[k]) for k in range(3)], -1) * s[..., None]; step = 20 if g.max() - g.min() < 700 else 100; q = np.floor(g / step); li = (q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1)); li[0] = li[:, 0] = False; c = misch(c, [150, 112, 72], li * 0.42)
    im, dr = blatt(W, H, '#f1ead6'); im.paste(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((mW * K, mH * K), Image.BICUBIC), (8 * K, kh * K)); T = lambda x, z: ((8 + (x - x0) / (x1 - x0) * mW) * K, (kh + (z - z0) / (z1 - z0) * mH) * K)
    kasten = Image.new('L', im.size, 0); ImageDraw.Draw(kasten).rectangle([8 * K, kh * K, (W - 8) * K, (kh + mH) * K], fill=255); ov = im.copy(); o = ImageDraw.Draw(ov)
    for w_, f_ in ((4.6, '#7d6a52'), (3.0, '#fff3b8')):
        for x, z, _ in E: P = [T(a, b) for a, b in zip(x[::3], z[::3])]; len(P) > 1 and o.line(P, fill=f_, width=int(w_ * K * 0.62), joint='curve')
    rr = np.random.default_rng(7)   # Wanderwege in den Farben der Markierung, gewunden zwischen den Orten
    L = [q for q in orte]
    for k_, f_ in enumerate(('#c8261f', '#1f57b5', '#1f8a3d', '#e0b400')):
        for _ in range(3):
            a_, b_ = L[rr.integers(len(L))], L[rr.integers(len(L))]
            if a_ is b_: continue
            P = []; ph = rr.random(4) * 6.28
            for u in np.linspace(0, 1, 40): w_ = math.sin(u * math.pi); nx, nz = -(b_[2] - a_[2]), b_[1] - a_[1]; P.append(T(a_[1] + (b_[1] - a_[1]) * u + nx * w_ * (0.10 * math.sin(u * 7 + ph[0]) + 0.04 * math.sin(u * 19 + ph[1])), a_[2] + (b_[2] - a_[2]) * u + nz * w_ * (0.10 * math.sin(u * 7 + ph[0]) + 0.04 * math.sin(u * 19 + ph[1]))))
            for q in range(0, len(P) - 1, 2): o.line(P[q:q + 2], fill=f_, width=int(1.5 * K))
    im.paste(ov, (0, 0), kasten); dr = ImageDraw.Draw(im)
    belegt = []
    def frei(x, y, nm, g, dy):
        w = dr.textlength(nm, font=ft(FB, g * K)) / 2 + 4 * K; b = (x - w, y + dy * K - 7 * K, x + w, y + dy * K + 7 * K)
        if b[0] < 10 * K or b[2] > (W - 10) * K or b[1] < (kh + 2) * K or b[3] > (kh + mH - 2) * K or any(b[0] < q[2] and b[2] > q[0] and b[1] < q[3] and b[3] > q[1] for q in belegt): return False
        belegt.append(b); return True
    orte = [q for q in orte if x0 < q[1] < x1 and z0 < q[2] < z1 and frei(*T(q[1], q[2]), q[0], 11, -9)]
    for nm, gx_, gz_ in gipfel:
        if x0 < gx_ < x1 and z0 < gz_ < z1 and frei(*T(gx_, gz_), nm, 8.5, 9): x, y = T(gx_, gz_); dr.polygon([(x, y - 4 * K), (x - 3.6 * K, y + 3 * K), (x + 3.6 * K, y + 3 * K)], fill='#4a3526'); dr.text((x, y + 9 * K), nm, font=ft(FR, 8.5 * K), fill='#3a2a1e', anchor='mm', stroke_width=K, stroke_fill='#efe6cf')
    for nm, gx_, gz_ in orte:
        if x0 < gx_ < x1 and z0 < gz_ < z1: x, y = T(gx_, gz_); dr.ellipse([x - 2.4 * K, y - 2.4 * K, x + 2.4 * K, y + 2.4 * K], fill='#f7f3ea', outline='#2c2620', width=K); dr.text((x, y - 9 * K), nm, font=ft(FB, 11 * K), fill='#221c16', anchor='mm', stroke_width=int(1.3 * K), stroke_fill='#f3ecd8')
    if hier: x, y = T(*hier); dr.ellipse([x - 6 * K, y - 6 * K, x + 6 * K, y + 6 * K], fill='#d0221c', outline='#ffffff', width=int(1.6 * K))
    box(dr, 8, kh, W - 8, kh + mH, None, 0, '#3b3228', 1); box(dr, 0, 0, W, kh - 6, '#2f5a36' if geb[0] else '#7c2a22'); txt(dr, W / 2, (kh - 6) / 2, titel, 21, '#f6f1e2', w=W - 24)
    y = H - 20; kreis(dr, 20, y, 5, '#d0221c'); txt(dr, 30, y, 'Standort', 11, '#2a241d', FR, 'lm')
    for k_, (f_, s_) in enumerate((('#c8261f', 'Kammweg'), ('#1f57b5', 'Rundweg'), ('#1f8a3d', 'Talweg'))): X_ = 100 + k_ * 92; box(dr, X_, y - 7, X_ + 20, y + 7, '#fbfaf5', 0, '#8a8271', 0.6); box(dr, X_, y - 2.5, X_ + 20, y + 2.5, f_); txt(dr, X_ + 26, y, s_, 11, '#2a241d', FR, 'lm')
    txt(dr, W - 12, y, fuss, 9, '#5a5244', FR, 'rm'); return im
W3 = [[206, 226, 232], [218, 222, 214], [170, 184, 178]]
pz = json.load(open(D + 'zg2/zg_net.json')); OR = [(p[1], p[3], p[4]) for p in pz['pois'] if p[0] in ('town', 'village')]
def orte(net, mx, x0, x1, z0, z1, abst):
    P = sorted([p for p in net['pois'] if p[0] in ('town', 'village', 'hamlet') and x0 < p[3] < x1 and z0 < p[4] < z1], key=lambda p: ('town', 'village', 'hamlet').index(p[0])); o = []
    for p in P:
        if len(o) < mx and all(abs(p[3] - q[1]) > abst or abs(p[4] - q[2]) > abst * 0.4 for q in o): o.append((p[1].split(' - ')[0].split('/')[0], p[3], p[4]))
    return o
zo = json.load(open(D + 'zg2/osm_obj.json'))['p']; AU = [(q[-1].split('/')[0], q[0], q[1]) for q in zo['aussicht'] if isinstance(q[-1], str) and len(q[-1]) < 20]
AU = [a for i, a in enumerate(AU) if all(math.hypot(a[1] - b[1], a[2] - b[2]) > 900 for b in AU[:i])]
GR = [[206, 178, 162], [222, 204, 178], [170, 158, 120]]
leg('karte1', karte(496, 352, 'zg2/zg_net.json', -8000, 5600, -3600, orte(pz, 14, -8000, 5600, -3600, 6000, 1500), 'Zittauer Gebirge · Wanderkarte', 'Karte: OSM-Mitwirkende', GR, hier=(-1286, 1450), gipfel=AU), st=0.6, rauh=0.5)
leg('karte2', karte(496, 352, 'zg2/zg_net.json', -9500, 6000, -12200, orte(pz, 14, -9500, 6000, -12200, -2500, 1700), 'Mandautal und Umgebindeland', 'Karte: OSM-Mitwirkende', GR, hier=(-3400, -5700), gipfel=()), st=0.6, rauh=0.5)
pd = json.load(open(D + 'dolo/net.json')); dm = json.load(open(D + 'dolo/meta.json')); GI = [(q[0], q[1], q[2]) for q in sorted(dm['peaks'], key=lambda q: -q[3])]
GI = [q for q in GI if -8200 < q[1] < 7400 and -7000 < q[2] < 4400]; GI = [a for i, a in enumerate(GI) if all(math.hypot(a[1] - b[1], a[2] - b[2]) > 1900 for b in GI[:i])][:12]
leg('karte3', karte(496, 352, 'dolo/net.json', -8200, 7400, -7000, orte(pd, 12, -8200, 7400, -7000, 4400, 1500), 'Dolomiti · Carta dei sentieri', 'Mappa: contributori OSM', [[196, 214, 236], [216, 212, 232], [160, 184, 226]], geb=(0,), hier=(3833, -3615), gipfel=GI), st=0.6, rauh=0.5)

# --- Tafel Umgebindehaus (gezeichnetes Haus und Text)
def umgebinde(W, H):
    im, d = blatt(W, H, '#f3ecd9'); box(d, 0, 0, W, 36, '#6d3a24'); txt(d, W / 2, 18, 'Das Umgebindehaus', 22, '#f7efdc'); x0, y0 = 26, 206; w = 230   # Haus
    d.polygon([((x0 - 10) * K, (y0 - 92) * K), ((x0 + 30) * K, (y0 - 158) * K), ((x0 + w - 30) * K, (y0 - 158) * K), ((x0 + w + 10) * K, (y0 - 92) * K)], fill='#8a4a35')
    for i in range(1, 8): d.line([(x0 - 10 + i * 5) * K, (y0 - 92 - i * 8.2) * K, (x0 + w + 10 - i * 5) * K, (y0 - 92 - i * 8.2) * K], fill='#743b2a', width=K)
    box(d, x0, y0 - 92, x0 + w, y0 - 50, '#efe7d2'); [box(d, x0 + i * w / 9 - 2, y0 - 92, x0 + i * w / 9 + 2, y0 - 50, '#4a3022') for i in range(10)]; box(d, x0, y0 - 73, x0 + w, y0 - 69, '#4a3022'); box(d, x0, y0 - 52, x0 + w, y0 - 47, '#4a3022')
    [box(d, x0 + (i + .5) * w / 9 - 7, y0 - 89, x0 + (i + .5) * w / 9 + 7, y0 - 75, '#fbfaf2', 0, '#3c5146', 1.2) for i in (1, 3, 5, 7)]; box(d, x0, y0 - 47, x0 + w * 0.62, y0, '#8b6440'); [box(d, x0, y0 - 47 + i * 9.4, x0 + w * .62, y0 - 46 + i * 9.4, '#5d3f28') for i in range(1, 5)]
    for i in range(5): X = x0 + 3 + i * w * .62 / 4.1; box(d, X - 3, y0 - 47, X + 3, y0, '#3f281b'); d.arc([(X + 1) * K, (y0 - 45) * K, (X + 33) * K, (y0 - 15) * K], 180, 360, fill='#3f281b', width=3 * K)
    [box(d, x0 + 14 + i * w * .62 / 4.1, y0 - 34, x0 + 30 + i * w * .62 / 4.1, y0 - 14, '#fbfaf2', 0, '#3c5146', 1.2) for i in range(4)]; box(d, x0 + w * .62, y0 - 47, x0 + w, y0, '#ddd3bd'); box(d, x0 + w * .72, y0 - 38, x0 + w * .84, y0, '#5b7a52', 0, '#b9ae95', 2); box(d, x0 - 14, y0, x0 + w + 14, y0 + 5, '#7b8a56')
    for i, t in enumerate(('Dachgeschoss mit Ziegel- oder', 'Schieferdeckung', 'Obergeschoss aus Fachwerk,', 'oft verkleidet', 'Blockstube, umgeben vom', 'hölzernen Umgebinde')): txt(d, 286, 60 + i * 16 + (i // 2) * 12, t, 12.5, '#2c241c', FB if i % 2 == 0 else FR, 'lm', 200)
    z = ('Die Blockstube trägt nicht das Obergeschoss. Diese Last nehmen Säulen und Bögen', 'vor der Wand auf, das Umgebinde. So blieb die Stube warm und der Webstuhl', 'erschütterte nicht das ganze Haus. Tausende dieser Häuser stehen noch heute', 'in der Oberlausitz, in Nordböhmen und in Niederschlesien.'); [txt(d, 22, 234 + i * 20, t, 13, '#2c241c', FR, 'lm', W - 44) for i, t in enumerate(z)]; box(d, 6, 42, W - 6, H - 6, None, 0, '#b9a679', 1); return im
leg('tafel4', umgebinde(496, 320), st=0.7, rauh=0.5)

# --- Haltestelle
im, d = blatt(216, 216, GELB); kreis(d, 108, 108, 108, GELB); kreis(d, 108, 108, 100, GRUEN); kreis(d, 108, 108, 84, GELB); [box(d, x, 58, x + 20, 158, GRUEN) for x in (66, 130)]; box(d, 66, 98, 150, 118, GRUEN); leg('H', im, st=0.6, rauh=0.42)
im, d = blatt(216, 216, '#1c4f9c'); box(d, 6, 6, 210, 210, '#1c4f9c', 14, '#f4f4f0', 4); box(d, 48, 50, 168, 136, '#f4f4f0', 12); box(d, 58, 62, 158, 98, '#1c4f9c', 4); [kreis(d, x, 138, 12, '#f4f4f0') for x in (74, 142)]; [kreis(d, x, 118, 5, '#1c4f9c') for x in (62, 154)]; txt(d, 108, 178, 'FERMATA', 30, '#f4f4f0'); leg('fermata', im, st=0.6, rauh=0.42)
def fahrplan(tit, sub, seed):
    r = np.random.default_rng(seed); im, d = blatt(168, 292, '#fbfaf6'); box(d, 0, 0, 168, 28, GRUEN); txt(d, 8, 14, tit, 15, '#fff', FB, 'lm'); txt(d, 160, 14, sub, 9, '#fff', FR, 'rm'); y = 40
    for t in ('Montag bis Freitag', 'Samstag', 'Sonn- und Feiertag'):
        box(d, 6, y - 7, 162, y + 6, '#e4ebe2'); txt(d, 9, y, t, 8.5, '#1b1b1e', FB, 'lm'); y += 14
        for hh in range(5 if t[0] == 'M' else 7, 21 if t[0] == 'M' else 15 if t[1] == 'a' else 13):
            if t[0] != 'M' and hh % 3: continue
            txt(d, 14, y, str(hh), 7.5, '#1b1b1e', FB); m0 = int(r.integers(2, 28)); ms = [m0, m0 + 30] if r.random() < 0.55 else [m0]; txt(d, 30, y, '   '.join('%02d' % m for m in ms), 7.5, '#33333a', FR, 'lm'); d.line([6 * K, (y + 4.6) * K, 92 * K, (y + 4.6) * K], fill='#d9d9d2', width=1); y += 9.2
        y += 5
    for i in range(17): Y = 48 + i * 13.6; kreis(d, 104, Y, 2.2, GRUEN); txt(d, 111, Y, ('Bahnhof', 'Markt', 'Schule', 'Kirche', 'Friedhof', 'Am Berg', 'Gasthof', 'Siedlung', 'Mühle', 'Dorfplatz', 'Abzweig', 'Post', 'Kretscham', 'Niederdorf', 'Oberdorf', 'Teich', 'Wendeplatz')[i], 7.6, '#33333a', FR, 'lm')
    d.line([104 * K, 48 * K, 104 * K, 265 * K], fill=GRUEN, width=int(1.4 * K)); return im
leg('plan1', fahrplan('Fahrplan', 'gültig ab 13. 12.', 5), st=0.4, rauh=0.3); leg('plan2', fahrplan('Abfahrt', 'alle Linien', 9), st=0.4, rauh=0.3)
# --- Plakate im Wartehaus (erfundene Aushänge)
im, d = blatt(200, 292, '#d9e8ef'); d.rectangle([0, 0, 200 * K, 150 * K], fill='#f2c98a'); [d.polygon([(x * K, y * K) for x, y in P], fill=f) for P, f in ((((0, 150), (40, 92), (74, 126), (120, 66), (160, 112), (200, 84), (200, 292), (0, 292)), '#7c93a0'), (((0, 190), (50, 140), (96, 176), (150, 128), (200, 168), (200, 292), (0, 292)), '#4e6f62'), (((0, 236), (70, 196), (130, 226), (200, 200), (200, 292), (0, 292)), '#2f4f3c'))]; kreis(d, 148, 48, 20, '#fbeccb')
txt(d, 100, 26, 'Bergsommer', 27, '#3b2a1c', FS); txt(d, 100, 258, 'Wandern im Gebirge', 17, '#f3efe0', w=184); txt(d, 100, 278, 'Karten in der Touristinfo', 10.5, '#dfe6d8', FR); leg('plakat1', im, st=0.5, rauh=0.25)
im, d = blatt(200, 292, '#7a1f24'); box(d, 10, 10, 190, 282, None, 0, '#e9d9b0', 2); txt(d, 100, 48, 'Dorffest', 36, '#f1e2ba', FS); txt(d, 100, 80, 'Tanz · Musik · Festumzug', 12.5, '#f1e2ba', FR)
for i in range(9): a = i / 9 * 6.283; d.polygon([((100 + math.cos(a + s) * r) * K, (150 + math.sin(a + s) * r) * K) for s, r in ((-0.16, 18), (0, 52), (0.16, 18))], fill='#e0a53a')
kreis(d, 100, 150, 17, '#f1e2ba'); txt(d, 100, 226, 'Samstag ab 15 Uhr', 17, '#f1e2ba'); txt(d, 100, 250, 'am Kretscham, Eintritt frei', 12, '#f1e2ba', FR); leg('plakat2', im, st=0.5, rauh=0.25)
# --- Briefkasten: Leerungszeiten, Einwurf
im, d = blatt(120, 88, '#fbfaf5'); box(d, 0, 0, 120, 20, '#1b1b1e'); txt(d, 60, 10, 'Leerungszeiten', 12, '#f6c80e'); [(txt(d, 8, 32 + i * 14, a_, 10, '#1b1b1e', FB, 'lm'), txt(d, 112, 32 + i * 14, b_, 10, '#1b1b1e', FR, 'rm')) for i, (a_, b_) in enumerate((('Mo bis Fr', '16:15'), ('Samstag', '10:30'), ('Sonntag', 'keine'), ('Nächste', 'heute')))]; leg('leerung', im, st=0.4, rauh=0.4)
im, d = blatt(120, 88, '#fbfaf5'); box(d, 0, 0, 120, 20, '#8c1c1c'); txt(d, 60, 10, 'LETTERE', 13, '#ffffff'); [(txt(d, 8, 34 + i * 16, a_, 10, '#1b1b1e', FB, 'lm'), txt(d, 112, 34 + i * 16, b_, 10, '#1b1b1e', FR, 'rm')) for i, (a_, b_) in enumerate((('Lun – Ven', '15:30'), ('Sabato', '9:00'), ('Festivi', '–')))]; leg('lettere', im, st=0.4, rauh=0.4)
# --- Hydrantenschild DIN 4066
for nm, a_, b_, c_ in (('hydrant1', 'H 100', '4,2', '1,8'), ('hydrant2', 'H 80', '2,6', '3,1')):
    im, d = blatt(136, 108, '#f7f5ef'); box(d, 0, 0, 136, 108, '#f7f5ef', 6, '#b61f1c', 9); txt(d, 68, 34, a_, 30, '#17171a', FN); d.line([68 * K, 56 * K, 68 * K, 94 * K], fill='#17171a', width=3 * K); d.line([44 * K, 58 * K, 92 * K, 58 * K], fill='#17171a', width=3 * K); txt(d, 40, 79, b_, 20, '#17171a', FN); txt(d, 97, 79, c_, 20, '#17171a', FN); leg(nm, im, st=0.8, rauh=0.45)
# --- Container-Aufschriften
for nm, t, u, f, g in (('glas_w', 'WEISSGLAS', 'nur Flaschen und Gläser', '#f4f3ee', '#24303a'), ('glas_g', 'GRÜNGLAS', 'auch blaues Glas', '#1f7a43', '#f4f3ee'), ('glas_b', 'BRAUNGLAS', 'Bitte ohne Deckel', '#6b4022', '#f4f3ee'), ('papier', 'PAPIER · PAPPE', 'Kartons bitte falten', '#1f5fa8', '#f4f3ee'), ('kleider', 'ALTKLEIDER', 'Schuhe paarweise bündeln', '#f4f3ee', '#a32a24')):
    im, d = blatt(232, 92, f); box(d, 5, 5, 227, 87, None, 6, g, 2); txt(d, 116, 38, t, 33, g, w=206); txt(d, 116, 68, u, 14, g, FR, w=206); leg(nm, im, st=0.9, rauh=0.5)
im, d = blatt(150, 92, '#f4f3ee'); txt(d, 75, 16, 'Einwurfzeiten', 14, '#24303a'); txt(d, 75, 36, 'werktags 7 bis 20 Uhr', 12, '#24303a', FR); txt(d, 75, 58, 'Bitte nichts neben die', 11, '#a32a24'); txt(d, 75, 73, 'Behälter stellen', 11, '#a32a24'); leg('zeiten', im, st=0.9, rauh=0.5)
# --- Trafostation: Warnzeichen, Türschild
im, d = blatt(104, 104, '#c9ccc9'); d.polygon([(52 * K, 6 * K), (2 * K, 96 * K), (102 * K, 96 * K)], fill='#17171a'); d.polygon([(52 * K, 19 * K), (12 * K, 90 * K), (92 * K, 90 * K)], fill='#f2c211'); d.polygon([(p[0] * K, p[1] * K) for p in ((58, 32), (42, 62), (52, 62), (44, 84), (64, 54), (53, 54))], fill='#17171a'); leg('blitz', im, st=0.5, rauh=0.5)
im, d = blatt(160, 60, '#f5f3ec'); box(d, 0, 0, 160, 60, '#f5f3ec', 3, '#a51d1a', 3); txt(d, 80, 20, 'Hochspannung', 18, '#a51d1a'); txt(d, 80, 42, 'Lebensgefahr', 18, '#a51d1a'); leg('gefahr', im, st=0.6, rauh=0.5)
im, d = blatt(120, 44, '#f5f3ec'); box(d, 0, 0, 120, 44, '#f5f3ec', 3, '#2a2f33', 1.6); txt(d, 60, 14, 'Trafostation', 14, '#17171a'); txt(d, 60, 31, 'Nr. 217', 13, '#17171a', FR); leg('station', im, st=0.6, rauh=0.5)
# --- Lüftungsgitter und Lochblech (Relief im Bild)
def gitter(W, H, n):
    v = (np.arange(H) / H * n) % 1; s = np.where(v < 0.72, 0.62 + 0.5 * v / 0.72, 0.16)[:, None]; c = np.ones((H, W, 1)) * 210 * s[..., None] * np.ones(3); e = np.minimum(np.arange(W), W - 1 - np.arange(W)); c[:, e < 5] = 190; h = np.where(v < 0.72, v * 2.4, -0.6)[:, None] * np.ones((1, W)); return c, h
c, h = gitter(144, 144, 9); leg('gitter', c.astype(np.float32), h * 1.5, 0.5, 0.2, 0.8)
def loch(W, H, p):
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); r = np.floor(Y / p); a = (X + (r % 2) * p / 2) % p - p / 2; b = Y % p - p / 2; l = 1 - ss(np.hypot(a, b), p * 0.27, p * 0.36); c = flach(H, W, [226, 226, 224]) * (1 - 0.9 * l)[..., None]; return c, -l * 1.6
c, h = loch(144, 144, 12); leg('loch', c, h, 0.45, 0.2, 0.7)
# --- Wegmarken: rot-weiß-rot (CAI), gelber Strich, Radroute
im, d = blatt(104, 72, '#f6f4ee'); d.rectangle([0, 0, 104 * K, 20 * K], fill='#c3201c'); d.rectangle([0, 52 * K, 104 * K, 72 * K], fill='#c3201c'); txt(d, 52, 36, '437', 28, '#17171a'); leg('cai', im, st=0.9, rauh=0.6)
im, d = blatt(72, 72, '#f6f4ee'); d.rectangle([0, 24 * K, 72 * K, 48 * K], fill='#1f57b5'); leg('marke_b', im, st=0.9, rauh=0.6)
im, d = blatt(72, 72, '#f6f4ee'); d.rectangle([0, 24 * K, 72 * K, 48 * K], fill='#c8261f'); leg('marke_r', im, st=0.9, rauh=0.6)
# --- rot-weiß (Schranke), Automat, Ladesäule, Mastnummer
im, d = blatt(480, 40, '#f4f3ee'); [d.rectangle([x * K, 0, (x + 48) * K, 40 * K], fill='#bb2420') for x in range(0, 480, 96)]; leg('rotweiss', im, st=1.0, rauh=0.45)
im, d = blatt(136, 200, '#3c4349'); box(d, 8, 8, 128, 52, '#1c4f9c', 4); txt(d, 34, 30, 'P', 40, '#fff'); txt(d, 88, 23, 'Parkschein', 12, '#fff', FB, w=74); txt(d, 88, 38, 'hier lösen', 11, '#fff', FR); box(d, 20, 62, 116, 96, '#9fb08c', 2, '#15181a', 2); txt(d, 68, 74, 'Parkzeit 1:00 h', 9.5, '#1c2418', FR); txt(d, 68, 86, '0,80 EUR', 10.5, '#1c2418'); [box(d, 22 + (i % 3) * 18, 106 + (i // 3) * 15, 36 + (i % 3) * 18, 118 + (i // 3) * 15, '#aeb4b8', 2) for i in range(12)]; box(d, 88, 108, 112, 113, '#0d0f10'); kreis(d, 100, 132, 8, '#2f9a4a'); kreis(d, 100, 154, 8, '#b62822'); box(d, 24, 176, 112, 192, '#0d0f10', 3); leg('automat', im, st=0.6, rauh=0.4)
im, d = blatt(136, 200, '#eef1ef'); box(d, 14, 14, 122, 70, '#14202a', 4); txt(d, 68, 32, 'Bereit', 15, '#8fe0a8'); txt(d, 68, 52, '22 kW', 13, '#dfe9ee', FR); d.polygon([(p[0] * K, p[1] * K) for p in ((74, 84), (50, 118), (66, 118), (58, 146), (88, 106), (70, 106))], fill='#2a9457'); txt(d, 68, 168, 'E-Auto laden', 15, '#1f2f28', w=116); leg('lader', im, st=0.5, rauh=0.35)
im, d = blatt(56, 72, '#f2c211'); box(d, 0, 0, 56, 72, '#f2c211', 4, '#17171a', 2); [txt(d, 28, 16 + i * 20, s, 17, '#17171a') for i, s in enumerate('274')]; leg('nummer', im, st=0.7, rauh=0.5)
# --- Bushaltestelle Tschechien und Polen, Stopp, Vorfahrt achten (Dolomiten)
im, d = blatt(160, 160, '#1c4f9c'); box(d, 3, 3, 157, 157, '#1c4f9c', 12, '#f4f4f0', 3); box(d, 24, 24, 136, 136, '#f4f4f0', 4); box(d, 38, 44, 122, 108, '#17171a', 9); box(d, 46, 53, 114, 80, '#f4f4f0', 3); [kreis(d, x, 110, 9, '#17171a') for x in (56, 104)]; [kreis(d, x, 96, 4, '#f4f4f0') for x in (50, 110)]; leg('bus', im, st=0.6, rauh=0.42)
im, d = blatt(160, 160, '#b61f1c'); P8 = lambda r: [((80 + r * math.cos(math.pi / 8 + i * math.pi / 4)) * K, (80 + r * math.sin(math.pi / 8 + i * math.pi / 4)) * K) for i in range(8)]; d.polygon(P8(86), fill='#f7f5ef'); d.polygon(P8(79), fill='#b61f1c'); txt(d, 80, 81, 'STOP', 52, '#f7f5ef', FN, w=130); leg('stopp', im, st=0.6, rauh=0.42)
im, d = blatt(160, 140, '#b61f1c'); d.polygon([(26 * K, 12 * K), (134 * K, 12 * K), (80 * K, 106 * K)], fill='#f7f5ef'); leg('vorf', im, st=0.6, rauh=0.42)
# --- einfarbige Felder
for nm, f, r_, m_ in (('weiss', 255, 0.6, 0.0), ('gummi', 235, 0.92, 0.0), ('glanz', 250, 0.22, 0.0), ('alu', 235, 0.32, 0.85)): c = flach(40, 40, [f] * 3); leg(nm, c, None, r_, m_, 0.0)

# --- 0.390.0 Brücken: Bruchsteinmauer aus Lausitzer Granit (waagerecht und senkrecht fortsetzbar, 252 px = 1 m) und gestockter Granit für Decksteine und Bogensteine
def prausch(h, w, zy, zx, r):
    """Rauschen, das an allen vier Rändern nahtlos weitergeht."""
    zy, zx = max(1, int(zy)), max(1, int(zx)); a = r.random((zy, zx)).astype(np.float32); y = np.arange(h) / h * zy; x = np.arange(w) / w * zx; j = y.astype(int); i = x.astype(int); fy = (y - j)[:, None]; fx = (x - i)[None, :]; fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    q = lambda b, c: a[(j + b) % zy][:, (i + c) % zx]; return ((q(0, 0) * (1 - fx) + q(0, 1) * fx) * (1 - fy) + (q(1, 0) * (1 - fx) + q(1, 1) * fx) * fy).astype(np.float32)
def pokt(h, w, zy, zx, n, r, p=0.55): return sum(p ** k * prausch(h, w, zy * 2 ** k, zx * 2 ** k, r) for k in range(n)) / sum(p ** k for k in range(n))
def granitkorn(h, w, r):
    """Körnung: Feldspat hell, Quarz grau, Glimmer dunkel."""
    k = prausch(h, w, h // 2, w // 2, r) * 0.6 + prausch(h, w, h, w, r) * 0.4; return (k - 0.5) * 34 - 46 * ss(prausch(h, w, h // 2, w // 2, r), 0.86, 0.96) + 26 * ss(prausch(h, w, h // 3, w // 3, r), 0.84, 0.95)
def mauer(W, H):
    r = np.random.default_rng(1912); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); C = flach(H, W, [104, 98, 86]); C += (pokt(H, W, 60, 280, 2, r)[..., None] - 0.5) * 40; HH = np.full((H, W), -1.0, np.float32) + pokt(H, W, 50, 250, 2, r) * 0.4; ho = [80, 64, 76]; y0 = 0
    for hz in ho:
        x = r.random() * 60; E = [x]
        while E[-1] < x + W - 62: E.append(E[-1] + 58 + r.random() ** 1.2 * 122)
        E = [e for e in E if e < x + W - 50] + [x + W]
        for a, b in zip(E[:-1], E[1:]):
            mx = (a + b) / 2; dx = (X - mx + W / 2) % W - W / 2; hx = (b - a) / 2 - 2.0; hy = hz / 2 - 1.8 + (r.random() - 0.5) * 2.4; dy = Y - (y0 + hz / 2); dreh = (r.random() - 0.5) * 0.045; dy2 = dy + dx * dreh; wob = (pokt(H, W, 9, 40, 4, r) - 0.5) * 13
            rr = 4 + r.random() * 5; qx = np.abs(dx) - hx + rr; qy = np.abs(dy2) - hy + rr; d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rr + wob * 0.55; m = 1 - ss(d, -1.6, 0.8)
            if m.max() <= 0: continue
            t = r.random(); g = r.random(); f = 0.84 + 0.24 * r.random(); col = np.array([152, 149, 143]) * (1 - g) + np.array([158, 148, 128]) * g; col = col * f; fl = pokt(H, W, 6, 28, 4, r) - 0.5; s_ = granitkorn(H, W, r) + fl * 46; c = col[None, None] * (1 + 0.0 * t) + s_[..., None] * np.array([1.0, 0.98, 0.94]); rost = ss(pokt(H, W, 5, 22, 4, r), 0.60, 0.78); c = misch(c, [142, 110, 74], rost * 0.38)
            rund = ss(-d, 0.0, 7.0); c = c * (0.80 + 0.20 * rund)[..., None]; C = C + (c - C) * m[..., None]; HH = HH + ((0.5 + 1.5 * rund + (pokt(H, W, 26, 120, 3, r) - 0.5) * 2.2) - HH) * m
        y0 += hz
    fle = ss(pokt(H, W, 16, 76, 3, r), 0.70, 0.80); C = misch(C, [178, 180, 160], fle * 0.32); mo = ss(pokt(H, W, 5, 24, 5, r) - 0.10 * HH, 0.60, 0.80); C = misch(C, [78, 88, 52], mo * 0.42); la = ss(pokt(H, W, 2, 90, 3, r), 0.60, 0.86); C = misch(C, [70, 68, 62], la * 0.30)
    return C, HH * 1.5
def psetz(name, x, y, rgb, h, rauh):
    """Feld mit umlaufendem Rand (die Wand geht im Nachbarfeld nahtlos weiter)."""
    p = PAD; H, W = rgb.shape[:2]
    for Z, a in ((FARBE, rgb), (HOEHE, h), (RAUH, np.full((H, W), rauh, np.float32)), (METALL, np.zeros((H, W), np.float32))): Z[y - p:y + H + p, x - p:x + W + p] = np.pad(a, ((p, p), (p, p)) + ((0, 0),) * (a.ndim - 2), mode='wrap')
    FELD[name] = [x, y, W, H]
c, h = mauer(1084, 220); psetz('mauer', 808, 1820, c, h, 0.93)
rg = np.random.default_rng(77); gx_, gy_ = 640, 104; fl = pokt(gy_, gx_, 3, 16, 5, rg) - 0.5; st = pokt(gy_, gx_, 52, 320, 2, rg) - 0.5; c = np.array([160, 157, 149])[None, None] + (granitkorn(gy_, gx_, rg) + fl * 44 + st * 26)[..., None]; c = misch(c, [186, 188, 170], ss(pokt(gy_, gx_, 9, 54, 3, rg), 0.68, 0.80) * 0.4); c = misch(c, [92, 98, 66], ss(pokt(gy_, gx_, 4, 22, 5, rg), 0.62, 0.80) * 0.35); psetz('granit', 144, 1932, c.astype(np.float32), st * 2.6 + fl * 1.2, 0.92)

# --- 0.399.0 Denkmale und Bildstöcke: verwitterte Inschrift im Stein, gemaltes Heiligenbild
def inschrift(W, H):
    r = np.random.default_rng(396); b = FARBE[8 + 60:8 + 60 + H, 1032 + 90:1032 + 90 + W].copy(); im = Image.new('L', (W * K, H * K), 0); d = ImageDraw.Draw(im)
    for s in (-1, 1):      # Lorbeerzweig oben
        for i in range(7):
            a = math.pi / 2 + s * (0.35 + i * 0.36); x = W / 2 + math.cos(a) * 17; y = 26 + math.sin(a) * 15; u = a + s * 1.2; L_ = 4.6; q = [(x - math.cos(u) * L_, y - math.sin(u) * L_), (x - math.sin(u) * 1.8, y + math.cos(u) * 1.8), (x + math.cos(u) * L_, y + math.sin(u) * L_), (x + math.sin(u) * 1.8, y - math.cos(u) * 1.8)]; d.polygon([(p * K, z * K) for p, z in q], fill=255)
    y = 54
    for k, (g, br) in enumerate(((11, 0.78), (11, 0.62), (7, 0.80), (7, 0.70), (7, 0.76), (7, 0.44), (9, 0.36))):      # Zeilen: nur Buchstabenrhythmus, bewusst nicht lesbar
        x = W / 2 - W * br / 2
        while x < W / 2 + W * br / 2:
            n = 2 + int(r.random() * 7)
            for _ in range(n):
                w = g * (0.32 + 0.26 * r.random()); t = max(1.1, g * 0.14); a = r.integers(0, 6)
                if x + w > W / 2 + W * br / 2: break
                R4 = lambda x0, y0, x1, y1: d.rectangle([x0 * K, y0 * K, x1 * K, y1 * K], fill=255)
                R4(x, y, x + t, y + g)
                if a in (0, 1, 3): R4(x, y, x + w, y + t)
                if a in (1, 2, 4): R4(x, y + g - t, x + w, y + g)
                if a in (0, 2, 3): R4(x, y + g / 2 - t / 2, x + w * 0.8, y + g / 2 + t / 2)
                if a in (3, 4, 5): R4(x + w - t, y, x + w, y + g)
                x += w + g * 0.20
            x += g * 0.55
        y += g + (8 if k == 1 else 5)
    m = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255; ab_ = 0.62 + 0.38 * ss(pokt(H, W, 5, 4, 3, r), 0.35, 0.6); m = m * ab_; sch = np.roll(m, (1, 1), (0, 1)); b = b * (1 - 0.52 * m)[..., None] + 26 * np.clip(sch - m, 0, 1)[..., None]
    mo = ss(pokt(H, W, 4, 3, 4, r) + 0.25 * np.linspace(-1, 1, H)[:, None], 0.62, 0.86); return misch(b, [92, 98, 70], mo * 0.45), -1.3 * m
c, h = inschrift(122, 162); setz('inschr', 1910, 1870, c, h, 0.88)
def ikone(W, H):
    r = np.random.default_rng(397); im = Image.new('RGB', (W * K, H * K), '#2b2620'); d = ImageDraw.Draw(im); P = lambda *q: [(x * K, y * K) for x, y in q]; E = lambda x, y, a, b, f: d.ellipse([(x - a) * K, (y - b) * K, (x + a) * K, (y + b) * K], fill=f)
    d.rectangle([2 * K, 2 * K, (W - 2) * K, (H - 2) * K], fill='#9a7a35'); d.rectangle([4 * K, 4 * K, (W - 4) * K, (H - 4) * K], fill='#6f94ad'); d.rectangle([4 * K, 44 * K, (W - 4) * K, (H - 4) * K], fill='#7d8a5a')
    E(30, 21, 12, 12, '#e3bd5a'); E(30, 21, 10, 10, '#f0d88c'); d.polygon(P((30, 10), (21, 20), (16, 40), (11, 63), (49, 63), (44, 40), (39, 20)), fill='#24457e'); d.polygon(P((30, 24), (25, 33), (24, 63), (37, 63), (35, 33)), fill='#a5302c'); E(30, 20, 5.2, 6.6, '#e2b996'); d.polygon(P((24, 14), (30, 10), (36, 14), (36.5, 18), (30, 14.5), (23.5, 18)), fill='#24457e')
    E(38, 34, 5.5, 5.5, '#e8c878'); E(38, 34, 3.2, 3.8, '#e2b996'); d.polygon(P((33, 38), (43, 38), (44, 50), (33, 50)), fill='#ece2c8'); d.line(P((22, 44), (33, 47), (43, 45)), fill='#e2b996', width=3 * K); d.line(P((16, 40), (11, 62)), fill='#38609c', width=K); d.line(P((40, 24), (45, 42)), fill='#38609c', width=K)
    c = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32); v = pokt(H, W, 5, 5, 4, r); return misch(c * (0.86 + 0.24 * v)[..., None], [150, 142, 124], ss(v, 0.62, 0.82) * 0.4)
setz('ikone', 8, 1972, ikone(60, 68), None, 0.62)

# ---------------------------------------------------------------- Speichern
ENDE = packen(); O = D + 'smb/'; os.makedirs(O, exist_ok=True); Image.fromarray(np.clip(FARBE + 0.5, 0, 255).astype(np.uint8)).save(O + 'smb_farbe.jpg', quality=88, subsampling=0)
h2 = HOEHE.reshape(S // 2, 2, S // 2, 2).mean((1, 3)); gx = (np.roll(h2, 1, 1) - np.roll(h2, -1, 1)) * 0.9; gy = (np.roll(h2, 1, 0) - np.roll(h2, -1, 0)) * 0.9; l = np.sqrt(gx ** 2 + gy ** 2 + 1); Image.fromarray(np.clip(np.stack([gx / l, -gy / l, 1 / l], -1) * 127.5 + 128, 0, 255).astype(np.uint8)).save(O + 'smb_norm.jpg', quality=90, subsampling=0)
r2 = RAUH.reshape(S // 2, 2, S // 2, 2).mean((1, 3)); m2 = METALL.reshape(S // 2, 2, S // 2, 2).mean((1, 3)); Image.fromarray(np.clip(np.stack([np.ones_like(r2), r2, m2], -1) * 255, 0, 255).astype(np.uint8)).save(O + 'smb_orm.jpg', quality=88, subsampling=0)
json.dump(FELD, open(O + 'smb.json', 'w'), separators=(',', ':')); print(len(FELD), 'Felder, belegt bis y =', ENDE, {f: os.path.getsize(O + f) // 1024 for f in sorted(os.listdir(O))})
