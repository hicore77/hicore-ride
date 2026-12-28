#!/usr/bin/env python3
# 0.381.0 Ackerkarten des Dreiländerecks bereinigen (Mais stand in Zittau zwischen Gehweg und Hauswand). Seit 0.374.0 wachsen auf jeder Ackerzelle Pflanzen in echter Höhe,
# vorher war sie nur eine Bodenfarbe. Falsche Ackerzellen kamen vor allem aus der Luftbildmaske: „kahl“ heißt dort auch Hof, Dach, Schotter, Strand, Tagebau, Kahlschlag, Felsschatten.
# Acker bleibt eine Zelle nur, wenn die Fläche
#   - überwiegend auch laut WorldCover Acker ist (das Luftbild ergänzt nur noch Ränder und Lücken echter Felder),
#   - nicht zwischen Häusern liegt (Haus in mindestens 5 der 8 Himmelsrichtungen bis 60 m, im Wohngebiet laut OSM schon 3) und nicht direkt am Haus,
#   - mindestens 50 m breit und 0,8 ha groß ist (Region Nord mit 20-m-Zellen: 60 m).
# Alles andere wird Wiese (Klasse 2), im Luftbild „grün“. Schreibt zg2/lc10.png, zg2/dop_maske.png und regionen/nord/lc.bin, zweimal laufen lassen ändert nichts mehr (außer einzelnen Randzellen).
# Aufruf: python3 feld_maske.py [nur-zaehlen]   (braucht numpy, scipy, Pillow). Nach dop_gebiet.py oder region_nord.py lc erneut laufen lassen.
# Sächsische Schweiz, ERZTALER: dieselben Regeln beim Weltbau (saxFeldOrt in gpu/src.html), dort sind alle Häuser geladen.
import sys, os, json, struct, base64, gzip, glob, math
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'

def grundrisse(a, ox=0, oz=0, rel=False):   # wie bldDecode/rgKcApply im Spiel
    out, i, a = [], 0, a.tolist()
    while i < len(a):
        n = a[i]; qx, qz = (a[i + 3], a[i + 4]) if rel else (a[i + 3] * 4, a[i + 4] * 4); P = [(ox + qx / 4, oz + qz / 4)]; i += 5
        for _ in range(1, n): qx += a[i]; qz += a[i + 1]; i += 2; P.append((ox + qx / 4, oz + qz / 4))
        out.append(P)
    return out

def haeuser():
    B = []; S = json.load(open(Q + 'kacheln/index.json'))['S']
    for f in glob.glob(Q + 'kacheln/k_*.bin'):
        b = open(f, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]
        if n: B += grundrisse(np.frombuffer(b[36:36 + n], '<i2'))
    for f in glob.glob(Q + 'regionen/nord/kc/r_*.bin'):
        b = open(f, 'rb').read(); I, J = os.path.basename(f)[2:-4].split('_'); n = struct.unpack('<I', b[8:12])[0]
        B += grundrisse(np.frombuffer(b[12:12 + n], '<i2'), int(I) * S, int(J) * S, True)
    return B

def raster(B, x0, z0, c, w, h):
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    for P in B: d.polygon([((x - x0) / c - 0.5, (z - z0) / c - 0.5) for x, z in P], fill=1, outline=1)
    return np.asarray(im) > 0

def seiten(H, c, R=60):   # in wie vielen der 8 Himmelsrichtungen steht bis R m ein Haus
    r = int(R // c); S = [[] for _ in range(8)]; h, w = H.shape; n = np.zeros(H.shape, np.uint8)
    for b in range(-r, r + 1):
        for a in range(-r, r + 1):
            d = math.hypot(a, b)
            if 0.5 < d and d * c <= R: S[int(((math.atan2(b, a) + math.pi / 8) % (2 * math.pi)) // (math.pi / 4)) % 8].append((b, a))
    for s in S:
        o = np.zeros(H.shape, bool)
        for b, a in s:
            y0, y1, u0, u1 = max(0, -b), min(h, h - b), max(0, -a), min(w, w - a); o[y0:y1, u0:u1] |= H[y0 + b:y1 + b, u0 + a:u1 + a]
        n += o
    return n

def felder(roh, sicher, H, wohn, c, breite, ha=0.8):
    n = seiten(H, c); q = roh & (n < 5) & ~(wohn & (n > 2)) & ~(nd.binary_dilation(H) if c <= 10 else H); k = round(breite / c)
    q &= nd.maximum_filter(nd.minimum_filter(q, k, mode='constant', cval=0), k, origin=-1 if k % 2 == 0 else 0)
    lab, m = nd.label(q); s = np.bincount(lab.ravel()); g = np.bincount(lab.ravel(), weights=sicher.ravel()); ok = (s * c * c / 1e4 >= ha) & (g >= 0.5 * s); ok[0] = False
    return ok[lab], n

def melde(name, roh, neu, n, c):
    f = c * c / 1e4; print('%s: Acker %d ha, bleibt %d ha, davon mit Häusern in >=3 Richtungen vorher %.1f ha, jetzt %.1f ha' % (name, roh.sum() * f, neu.sum() * f, (roh & (n > 2)).sum() * f, (neu & (n > 2)).sum() * f))

if __name__ == '__main__':
    zahl = len(sys.argv) > 1; B = haeuser(); print('Häuser', len(B))
    rx, rz, rc, rw, rh, rb = json.load(open(Q + 'zg2/zgres.json'))['res']; RES = np.unpackbits(np.frombuffer(base64.b64decode(rb), np.uint8))[:rw * rh].reshape(rh, rw) > 0
    # Zittau-Rechteck, 10 m
    X0, Z0, C = -10400, -14500, 10; im = np.asarray(Image.open(Q + 'zg2/lc10.png').convert('RGB')).copy(); K = {(20, 110, 30): 1, (120, 200, 90): 2, (230, 210, 120): 3, (200, 60, 60): 4, (40, 90, 220): 5, (250, 120, 60): 7}
    lc = np.zeros(im.shape[:2], np.uint8)
    for f, k in K.items(): lc[(im == f).all(-1)] = k
    h, w = lc.shape; dx, dz = json.load(open(Q + 'zg2/dop_maske.json')); dop = np.asarray(Image.open(Q + 'zg2/dop_maske.png').convert('RGB')).copy()
    i0, j0 = (dx - X0) // C, (dz - Z0) // C; hh, ww = min(dop.shape[0], h - j0), min(dop.shape[1], w - i0); D = np.zeros((h, w, 3), np.uint8); D[j0:j0 + hh, i0:i0 + ww] = dop[:hh, :ww]
    pk = np.asarray(Image.open(Q + 'zg2/park.png').convert('RGB'))[..., 0]; pj, pi = np.nonzero(pk); park = np.zeros((h, w), bool); park[(-7400 + pj * 4 + 2 - Z0) // C, (3000 + pi * 4 + 2 - X0) // C] = True
    sicher = (lc == 3) & ~park; roh = sicher | ((((lc == 2) | ((lc == 1) & (D[..., 0] == 127))) & ~park) & (D[..., 1] >= 170))   # wie gnLC + zgMdrAcker
    gx = ((X0 + (np.arange(w) + 0.5) * C - rx) // rc).astype(int).clip(0, rw - 1); gz = ((Z0 + (np.arange(h) + 0.5) * C - rz) // rc).astype(int).clip(0, rh - 1); wohn = RES[np.ix_(gz, gx)]
    neu, n = felder(roh, sicher, raster(B, X0, Z0, C, w, h), wohn, C, 50); melde('Zittau', roh, neu, n, C)
    if not zahl:
        im[(lc == 3) & ~neu] = (120, 200, 90); Image.fromarray(im).save(Q + 'zg2/lc10.png', optimize=True)
        D[..., 1][(D[..., 1] >= 170) & ~neu] = 85; dop[:hh, :ww] = D[j0:j0 + hh, i0:i0 + ww]; Image.fromarray(dop).save(Q + 'zg2/dop_maske.png', optimize=True)
    # Region Nord, 20 m
    b = gzip.decompress(open(Q + 'regionen/nord/lc.bin', 'rb').read()); x0, z0, c, w, h = struct.unpack('<ffiii', b[4:24]); L = np.frombuffer(b[24:24 + w * h], np.uint8).reshape(h, w).copy(); roh = L == 3
    neu, n = felder(roh, roh, raster(B, x0, z0, c, w, h), np.zeros(roh.shape, bool), c, 60); melde('Region Nord', roh, neu, n, c)
    if not zahl: L[roh & ~neu] = 2; open(Q + 'regionen/nord/lc.bin', 'wb').write(gzip.compress(b[:24] + L.tobytes() + b[24 + w * h:], 9, mtime=0))
