#!/usr/bin/env python3
# Sächsische Schweiz auf amtliche Höhen stellen (Heiko 28.12.2026: „du kannst natürlich das Höhenmodell von Sachsen … nutzen“).
# Quelle: Digitales Geländemodell DGM1 (1 m, Laserscan, ohne Bäume und Häuser), © GeoSN, dl-de/by-2-0. Ersetzt in der Spielwelt Copernicus GLO-30 (alle 30 m ein Wert, Baumkronen mitgemessen;
# Hauptstraßen lagen damit bis 27 m neben der echten Höhe). Außerhalb von Sachsen (Tschechien, ganz außen) bleibt GLO-30, weich angeschlossen.
# Schreibt: sax/net.json (dem 30 m, Höhen der Hauptstraßen und Knoten, Gipfel), sax/dem10_roh.png (10 m, vor den Felsen; sax_felsen2.py macht daraus dem10.png), sax/meta.json (dem2).
# Aufruf: python3 sax_dgm.py ORDNER [ALTES_NET.json]     ORDNER mit dgm5.npz und dgm30.npz (liegen in den Projektdateien unter saechsische-schweiz/dgm/, erzeugt in der Higgsfield-Sandbox, siehe LIESMICH.md dort)
#   dgm5: 5-m-Raster x −9000…10000, z −4000…7500, dgm30: Raster von net.dem; beide in dm über NN, −32768 = außerhalb Sachsens.
# Danach in dieser Reihenfolge: build_gpu.py → tests/tfelswege_snip.js → sax_felsen2.py → build_gpu.py → tests/twegdump_snip.js (OLD_WGL=1) → wege_glatt.py → build_gpu.py → tests/trdx_snip.js (Höhenmeter in RD_DEF.sax).
import base64, json, os, struct, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sax'); P = os.path.join(Q, 'net.json')
src = sys.argv[1]; net = json.load(open(sys.argv[2] if len(sys.argv) > 2 else P)); cur = json.load(open(P)); Y0 = net['Y0']
def lade(f):
    a = np.load(os.path.join(src, f))['h'].astype(np.float64); a[a == -32768] = np.nan; return a / 10
g5, g30 = lade('dgm5.npz'), lade('dgm30.npz')
dm = net['dem']; X0, Z0, C, NX, NZ = dm['x0'], dm['z0'], dm['cell'], dm['nx'], dm['nz']
alt = np.cumsum(np.frombuffer(base64.b64decode(dm['d']), '<i2').reshape(NZ, NX).astype(np.int64), axis=1) / 10 + Y0

def anschluss(gut, grob, zelle):   # gut (mit NaN) über grob legen; der Unterschied am Rand klingt nach außen aus: erst der örtliche, dann der mittlere
    ok = np.isfinite(gut); D = np.where(ok, gut - grob, 0); s = 300 / zelle
    w = nd.gaussian_filter(ok.astype(float), s); mit = nd.gaussian_filter(D, s) / np.maximum(w, 1e-6)
    dist, (j, i) = nd.distance_transform_edt(~ok, return_indices=True); dist *= zelle; nah = nd.gaussian_filter(D, 2)[j, i] / np.maximum(nd.gaussian_filter(ok.astype(float), 2)[j, i], 1e-6)
    a = np.exp(-(dist / 120) ** 2); return np.where(ok, np.nan_to_num(gut), grob + (nah * a + mit * (1 - a)) * np.exp(-dist / 900))
neu = anschluss(g30, alt, C)
print('30-m-Modell: vorher minus amtlich 5/50/95 %%: %s m' % np.nanpercentile(alt - g30, [5, 50, 95]).round(1))

# ---- 10-m-Raster des Spielgebiets (Punkte des Geländenetzes)
x5, z5, n5x, n5z = -9000, -4000, g5.shape[1], g5.shape[0]
xs, zs = x5 + 5 * np.arange(n5x), z5 + 5 * np.arange(n5z)
def grob(x, z): return nd.map_coordinates(neu, [(z - Z0) / C, (x - X0) / C], order=1, mode='nearest')
f5 = anschluss(g5, grob(*np.meshgrid(xs, zs)), 5)
h10 = nd.gaussian_filter(f5, 0.8, mode='nearest')[::2, ::2]
def dgm(x, z): return nd.map_coordinates(f5, [(np.atleast_1d(z) - z5) / 5, (np.atleast_1d(x) - x5) / 5], order=1, mode='nearest')
B, S = 100.0, 0.1
v = np.clip(np.round((h10 - B) / S), 0, 65535).astype(np.uint16)
Image.fromarray(np.dstack([v >> 8, v & 255, 0 * v]).astype(np.uint8), 'RGB').save(os.path.join(Q, 'dem10_roh.png'), optimize=True)
print('10-m-Raster', h10.shape[::-1], 'Höhe', round(h10.min()), 'bis', round(h10.max()), 'm, Datei', os.path.getsize(os.path.join(Q, 'dem10_roh.png')))

# ---- Hauptstraßen: Höhe aus dem Laserscan statt aus dem geglätteten 30-m-Modell. Brücken fehlen im Geländemodell (Kerben): schmale Kerben schließen. Steigung höchstens MAXG (Unterführungen, Rampen)
STEP, MAXG = 5.0, 0.16
def lip(h, g):   # Mittel aus oberer und unterer Hüllkurve mit Steigung g
    u, o = h.copy(), h.copy()
    for i in range(1, len(h)): u[i] = max(u[i], u[i - 1] - g); o[i] = min(o[i], o[i - 1] + g)
    for i in range(len(h) - 2, -1, -1): u[i] = max(u[i], u[i + 1] - g); o[i] = min(o[i], o[i + 1] + g)
    return (u + o) / 2
E = []
for e in net['edges']:
    a = np.frombuffer(base64.b64decode(e[5]), '<i2').reshape(-1, 3).astype(int).cumsum(0); x, z = (a[:, 0] + e[7]) / 4, (a[:, 1] + e[8]) / 4
    tx, tz = np.gradient(x), np.gradient(z); l = np.hypot(tx, tz) + 1e-9; q = np.stack([dgm(x + k * tz / l, z - k * tx / l) for k in (-1.8, 0, 1.8)]); d = np.median(q, 0)
    c = nd.grey_closing(np.pad(d, 20, mode='edge'), 19)[20:-20]; d = np.where(nd.maximum_filter1d(c - d, 25) > 1.2, c, d); E.append([a, x, z, d, a[:, 2] / 10 + Y0])
NH = [float(dgm(n[0], n[1])[0]) for n in net['nodes']]
for it in range(12):
    H = []; end = [[] for _ in NH]
    for e, (a, x, z, d, old) in zip(net['edges'], E):
        n = len(d); h = nd.gaussian_filter1d(d, 2.5, mode='nearest'); r = np.clip(1 - np.arange(n) / min(16, n - 1), 0, 1)
        h = h + (NH[e[0]] - h[0]) * r + (NH[e[1]] - h[-1]) * r[::-1]; h = lip(h, MAXG * STEP); h[1:-1] = nd.gaussian_filter1d(h, 1.2, mode='nearest')[1:-1]; H.append(h); end[e[0]].append(h[0]); end[e[1]].append(h[-1])
    NH = [float(np.mean(v)) for v in end]
# Zwei Hauptstraßen dicht nebeneinander auf verschiedener Höhe (Königstein, oben und unten an der Stützmauer): das 10-m-Gelände kann die Wand nicht darstellen, Unterschied auf 18 % des Abstands begrenzen
from scipy.spatial import cKDTree
for it in range(8):
    n = 0
    for i in range(len(E)):
        for j in range(i):
            q, w = cKDTree(np.stack(E[j][1:3], 1)).query(np.stack(E[i][1:3], 1), distance_upper_bound=18)
            for a in np.where(np.isfinite(q))[0]:
                b = w[a]; u = H[i][a] - H[j][b]; z = abs(u) - max(0.4, 0.18 * q[a])
                if z > 0.05 and 0 < a < len(H[i]) - 1 and 0 < b < len(H[j]) - 1: H[i][a] -= np.sign(u) * z / 2; H[j][b] += np.sign(u) * z / 2; n += 1
    if it == 0: print('dicht nebeneinander, angeglichen:', n, 'Punkte')
    if not n: break
    for k in range(len(H)):
        r0, r1 = H[k][0], H[k][-1]; h = lip(H[k], MAXG * STEP); h[1:-1] = nd.gaussian_filter1d(h, 1.0, mode='nearest')[1:-1]; h[0], h[-1] = r0, r1; H[k] = h
ab = []
for k, (e, (a, x, z, d, old), h) in enumerate(zip(net['edges'], E, H)):
    h[0], h[-1] = NH[e[0]], NH[e[1]]; g = np.abs(np.diff(h)) / STEP; iy = np.round((h - Y0) * 10).astype(int); a = a.copy(); a[:, 2] = iy
    e[5] = base64.b64encode(np.diff(a, axis=0, prepend=np.zeros((1, 3), int)).astype('<i2').tobytes()).decode(); ab.append(old - h)
    print('  %2d %-40s alt minus neu 5/50/95 %%: %s m, steilste %.0f %% (alt %.0f %%), neben dem Gelände höchstens %.1f m' % (k, e[3][:40], np.percentile(old - h, [5, 50, 95]).round(1), 100 * g.max(), 100 * np.abs(np.diff(old)).max() / STEP, np.abs(h - d).max()))
ab = np.concatenate(ab); print('Hauptstraßen gesamt: alt lag 5/50/95 %% %s m daneben, größte %.1f m' % (np.percentile(ab, [5, 50, 95]).round(1), np.abs(ab).max()))
net['nodes'] = [[n[0], n[1], round(h - Y0, 2)] for n, h in zip(net['nodes'], NH)]
hi = np.round((neu - Y0) * 10).astype(np.int64); dl = np.diff(hi, axis=1, prepend=0); assert np.abs(dl).max() < 32768; dm['d'] = base64.b64encode(dl.astype('<i2').tobytes()).decode()
for p in net['rocks']['peak']:
    if x5 < p[1] < xs[-1] and z5 < p[2] < zs[-1]: p[3] = round(float(max(dgm(p[1] + i * 5, p[2] + j * 5)[0] for i in (-1, 0, 1) for j in (-1, 0, 1))) - Y0, 1)
if cur.get('fels2'): net['fels2'] = cur['fels2']
json.dump(net, open(P, 'w'), separators=(',', ':'))
# gdemH0 im Spiel zieht fest 1200 ab (Nullhöhe der Dolomiten, für die das 10-m-Raster gebaut wurde), hier gilt Y0 = 300: Unterschied steckt im Grundwert, damit die Geländefunktion gleich bleibt
M = json.load(open(os.path.join(Q, 'meta.json'))); M['dem2'] = [x5, z5, 10.0, h10.shape[1], h10.shape[0], B + 1200 - Y0, S]; json.dump(M, open(os.path.join(Q, 'meta.json'), 'w'), ensure_ascii=False)
