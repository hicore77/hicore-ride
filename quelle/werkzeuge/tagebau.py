#!/usr/bin/env python3
# 0.430.0 Tagebau Turów (Polen, östlich der Neiße, 2.244 ha) als Tagebau statt Acker (Heiko 28.12.2026: „Tagebau in Turov bitte ändern, weil es als Acker eingezeichnet ist“).
# WorldCover kennt nur „kahl“ (im Spiel Wiese), die Luftbildmaske „kahl“ = Acker: dort wuchs Korn in der Grube. Jetzt:
#   1. Fläche aus OSM (landuse=quarry, über Overture). Kahl ist, was 2025/2026 nie grün war (zweitgrößter NDVI aus 24 Sentinel-2-Aufnahmen unter 0,45): neue Klasse 7 (Abraum: kein Gras, kein Korn, kein Baum).
#      Begrünte Böschungen bleiben Wiese oder Wald, Acker gibt es in der Fläche nicht mehr.
#   2. Farben der Terrassen (Sand, Ton, Kohle) aus dem Median von fünf Sommeraufnahmen: zg2/tagebau.jpg + tagebau.json [x0, z0, Zelle, Breite, Höhe].
#   3. Luftbildbäume und -sträucher auf Klasse 7 sind Fehlerkennungen und fallen weg.
#   4. Bei x = 10607 stoßen zwei Höhenmodelle verschiedener Jahre aneinander, in der Grube bis 90 m versetzt (senkrechte Wand quer durch). Die Region wird dort auf 1.400 m angeglichen, nur innerhalb der Grube.
# Schreibt zg2/lc10.png (Farbe 250,120,60 = 7), zg2/dop_maske.png, zg2/tagebau.*, regionen/nord/lc.bin, regionen/nord/dem.bin, kacheln/. Danach build_gpu.py, tests/tnetpre_bau.js, build_gpu.py.
# Nach region_nord.py dem|lc, dop_gebiet.py, feld_maske.py oder feld_baeume.py erneut laufen lassen (zweimal schadet nicht, das Höhenmodell wird nur einmal angeglichen).
# Aufruf: python3 overture_holen.py release/<Stand>/theme=base/type=land_use/ landuse.parquet geometry,bbox,subtype,class     (Ausschnitt X0.. im Skript auf 14.27,15.07,50.79,51.28 stellen)
#         python3 tagebau.py landuse.parquet                                  (rasterio, numpy, scipy, Pillow, shapely, pyarrow; ca. 30 s)
# Quellen: „enthält veränderte Copernicus-Sentinel-Daten 2025/2026“, OpenStreetMap (ODbL, über Overture).
import sys, os, json, math, glob, struct, gzip, base64, hashlib
import numpy as np, scipy.ndimage as nd, shapely, rasterio, pyarrow.parquet as pq
import concurrent.futures as cf
from PIL import Image, ImageDraw
from rasterio.warp import transform_bounds, transform
from wald_art import lesen, S2
from feld_baeume import SZENEN, KX, KZ, LA, LO, rd
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
C = 10; ABRAUM = 7; FARBE7 = (250, 120, 60); NAHT = -10393 + 840 * 25
SOMMER = [s for s in SZENEN if any(d in s for d in ('20250613', '20250812', '20260626', '20260827', '20260815'))]

def grube(datei):
    G = [shapely.from_wkb(r['geometry']) for r in pq.read_table(datei).to_pylist() if r['class'] == 'quarry']; g = max(G, key=lambda q: q.area)
    return shapely.transform(g, lambda a: np.c_[(a[:, 0] - LO) * KX, (LA - a[:, 1]) * KZ])

def maske(g, x0, z0, c, w, h):
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    for p in getattr(g, 'geoms', [g]):
        d.polygon([((x - x0) / c - 0.5, (z - z0) / c - 0.5) for x, z in p.exterior.coords], fill=1)
        for r in p.interiors: d.polygon([((x - x0) / c - 0.5, (z - z0) / c - 0.5) for x, z in r.coords], fill=0)
    return np.asarray(im) > 0

def satellit(x0, z0, w, h):
    """zweitgrößter NDVI und Farbe (Reflexion linear, Rot Grün Blau) auf dem 10-m-Raster des Spiels"""
    ll = (LO + (x0 - 100) / KX, LA - (z0 + h * C + 100) / KZ, LO + (x0 + w * C + 100) / KX, LA - (z0 - 100) / KZ); crs = rasterio.crs.CRS.from_epsg(32633); bb = [round(v / 20) * 20 for v in transform_bounds('EPSG:4326', crs, *ll)]
    J = [(t, b) for t in SZENEN for b in ('B04', 'B08', 'SCL')] + [(t, b) for t in SOMMER for b in ('B03', 'B02')]
    with cf.ThreadPoolExecutor(16) as ex: R = dict(zip(J, ex.map(lambda a: lesen(S2 + 'VS/' + a[0] + '_L2A/' + a[1] + '.tif', bb, crs), J)))
    X, Z = np.meshgrid(x0 + (np.arange(w) + 0.5) * C, z0 + (np.arange(h) + 0.5) * C); E, N = transform('EPSG:4326', crs, (LO + X / KX).ravel(), (LA - Z / KZ).ravel()); T = R[J[0]][1]
    P = [((T.f - np.array(N)) / 10 - 0.5).reshape(h, w), ((np.array(E) - T.c) / 10 - 0.5).reshape(h, w)]; a2 = lambda q: nd.map_coordinates(q.astype('f4'), P, order=1, mode='nearest'); V = []; F = []
    for t in SZENEN:
        r, n, s = (R[(t, b)][0] for b in ('B04', 'B08', 'SCL')); s = s.repeat(2, 0).repeat(2, 1)[:r.shape[0], :r.shape[1]]; weg = nd.binary_dilation((r == 0) | (n == 0) | np.isin(s, (0, 1, 3, 8, 9, 10, 11)), iterations=2); m = a2(weg) > 0.3
        r, n = a2(r), a2(n); V.append(np.where(m, -2, (n - r) / np.maximum(n + r, 1)))
        if t in SOMMER: F.append(np.where(m[..., None], np.nan, np.stack([r, a2(R[(t, 'B03')][0]), a2(R[(t, 'B02')][0])], -1) / 1e4))
    return np.sort(np.stack(V), 0)[-2], np.nanmedian(np.stack(F), 0)

if __name__ == '__main__':
    g = grube(sys.argv[1]); b = g.bounds; x0, z0 = math.floor(b[0] / 100) * 100 - 100, math.floor(b[1] / 100) * 100 - 100; w, h = int((b[2] - x0) // C) + 20, int((b[3] - z0) // C) + 20
    M = maske(g, x0, z0, C, w, h); ndvi, F = satellit(x0, z0, w, h)
    kahl = M & (nd.median_filter(ndvi, 5) < 0.45); lab, n = nd.label(kahl); s = np.bincount(lab.ravel()); s[0] = 0; kahl = (s >= 100)[lab]; lab, n = nd.label(M & ~kahl); s = np.bincount(lab.ravel()); s[0] = 0; kahl |= (M & (s < 40)[lab])
    print('Grube %d ha, davon Abraum %d ha' % (M.sum() / 100, kahl.sum() / 100)); at = lambda A, x, z: A[((z - z0) // C).astype(int).clip(0, h - 1), ((x - x0) // C).astype(int).clip(0, w - 1)] & (x >= x0) & (z >= z0) & (x < x0 + w * C) & (z < z0 + h * C)
    # Farben: linear -> sRGB, außerhalb die nächste Abraumfarbe (sonst Ränder durch JPEG)
    i = nd.distance_transform_edt(~kahl | ~np.isfinite(F).all(-1), return_distances=False, return_indices=True); F = np.clip(F[i[0], i[1]], 0, 1); rgb = np.where(F < 0.0031308, F * 12.92, 1.055 * F ** (1 / 2.4) - 0.055)
    mi = nd.gaussian_filter(rgb, (60, 60, 0)); rgb = np.clip(mi + (rgb - mi) * 1.7, 0, 1)      # Terrassen und Kohle deutlicher (Dunst und Median machen das Bild flau)
    Image.fromarray((rgb * 255).round().astype(np.uint8)).save(Q + 'zg2/tagebau.jpg', quality=82, optimize=True); json.dump([x0, z0, C, w, h], open(Q + 'zg2/tagebau.json', 'w')); print('Farbe Mittel', (rgb[kahl].mean(0) * 255).round(), 'Datei', os.path.getsize(Q + 'zg2/tagebau.jpg'))
    # Karte Zittau 10 m
    im = np.asarray(Image.open(Q + 'zg2/lc10.png').convert('RGB')).copy(); H, W = im.shape[:2]; X, Z = np.meshgrid(-10400 + (np.arange(W) + 0.5) * 10, -14500 + (np.arange(H) + 0.5) * 10); A, K = at(M, X, Z), at(kahl, X, Z); wasser = (im == (40, 90, 220)).all(-1)
    im[A & (im == (230, 210, 120)).all(-1)] = (120, 200, 90); im[A & (im == FARBE7).all(-1)] = (120, 200, 90); im[K & ~wasser] = FARBE7; Image.fromarray(im).save(Q + 'zg2/lc10.png', optimize=True); print('Zittau-Karte: %d ha Abraum' % ((K & ~wasser).sum() / 100))
    dx, dz = json.load(open(Q + 'zg2/dop_maske.json')); D = np.asarray(Image.open(Q + 'zg2/dop_maske.png').convert('RGB')).copy(); X, Z = np.meshgrid(dx + (np.arange(D.shape[1]) + 0.5) * 10, dz + (np.arange(D.shape[0]) + 0.5) * 10); A = at(M, X, Z)
    print('Luftbildmaske: %d ha Acker in der Grube gelöscht' % ((A & (D[..., 1] >= 170)).sum() / 100)); D[..., 1][A & (D[..., 1] >= 170)] = 85; Image.fromarray(D).save(Q + 'zg2/dop_maske.png', optimize=True)
    # Karte Region Nord 20 m
    p = Q + 'regionen/nord/lc.bin'; u = gzip.decompress(open(p, 'rb').read()); rx, rz, rc, rw, rh = struct.unpack('<ffiii', u[4:24]); L = np.frombuffer(u[24:24 + rw * rh], np.uint8).reshape(rh, rw).copy(); X, Z = np.meshgrid(rx + (np.arange(rw) + 0.5) * rc, rz + (np.arange(rh) + 0.5) * rc); A, K = at(M, X, Z), at(kahl, X, Z)
    L[A & np.isin(L, (3, ABRAUM))] = 2; L[K & (L != 5)] = ABRAUM; open(p, 'wb').write(gzip.compress(u[:24] + L.tobytes() + u[24 + rw * rh:], 9, mtime=0)); print('Region: %d ha Abraum' % ((L == ABRAUM).sum() * rc * rc / 1e4))
    # Bäume
    I = json.load(open(Q + 'kacheln/index.json')); n = 0
    for fn in glob.glob(Q + 'kacheln/k_*.bin'):
        u, q, o, xy, ty = rd(fn); k = at(kahl, xy[:, 0] / 2, xy[:, 1] / 2) & ((ty >= 16) | (ty == 8))
        if k.any():
            n += int(k.sum()); tr = xy[~k].tobytes() + ty[~k].tobytes(); v = b'KCH1' + struct.pack('<8I', q[0], q[1], len(tr), int((~k).sum()), *q[4:]) + u[36:o] + tr + u[o + q[2]:]; open(fn, 'wb').write(v); I['t'][os.path.basename(fn)[2:-4].replace('_', ',')] = hashlib.md5(v).hexdigest()[:8]
    json.dump(I, open(Q + 'kacheln/index.json', 'w'), separators=(',', ':')); print('Bäume und Sträucher im Abraum entfernt:', n)
    # Höhen
    d = json.load(open(Q + 'zg2/zg_net.json'))['dem']; Hz = np.cumsum(np.frombuffer(base64.b64decode(d['d']), '<i2').reshape(d['nz'], d['nx']).astype(np.int64), 1)
    p = Q + 'regionen/nord/dem.bin'; u = gzip.decompress(open(p, 'rb').read()); rx, rz, rc, nx, nz = struct.unpack('<ffiii', u[4:24]); R = np.cumsum(np.frombuffer(u[24:24 + nx * nz * 2], '<i2').reshape(nz, nx).astype(np.int64), 1).astype(float)
    zs = rz + np.arange(nz) * rc; xs = rx + np.arange(nx) * rc; ix = (NAHT - rx) / rc; a = int(ix); f = ix - a; diff = np.interp(zs, d['z0'] + np.arange(d['nz']) * 25, Hz[:, -1].astype(float)) - (R[:, a] * (1 - f) + R[:, a + 1] * f)
    I2 = nd.distance_transform_edt(maske(g, rx - rc / 2, rz - rc / 2, rc, nx, nz)) * rc; quer = nd.gaussian_filter1d(diff, 2); t = np.clip((xs - NAHT) / 1400, 0, 1); fx = np.where(xs < NAHT - rc, 0, 1 - t * t * (3 - 2 * t)); innen = I2[:, a + 1] > 0
    print('Stufe an der Naht in der Grube vorher: Mittel %.1f m, höchstens %.1f m' % (np.abs(diff[innen]).mean() / 10, np.abs(diff[innen]).max() / 10))
    if np.abs(diff[innen]).mean() > 150:
        N = R + quer[:, None] * fx[None] * np.clip(I2 / 150, 0, 1); e = N[:, a] * (1 - f) + N[:, a + 1] * f; r = np.interp(zs, d['z0'] + np.arange(d['nz']) * 25, Hz[:, -1].astype(float)) - e; print('nachher: Mittel %.1f m, höchstens %.1f m' % (np.abs(r[innen]).mean() / 10, np.abs(r[innen]).max() / 10))
        q = np.round(N).astype(np.int64); q = np.diff(np.concatenate([np.zeros((nz, 1), np.int64), q], 1), axis=1).astype('<i2'); open(p, 'wb').write(gzip.compress(u[:24] + q.tobytes() + u[24 + nx * nz * 2:], 9, mtime=0))
