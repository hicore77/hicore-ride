#!/usr/bin/env python3
# 0.427.0 Dreiländereck: Bäume und Sträucher aus den Nutzfeldern nehmen, auf Grasland stehen lassen (Heiko 28.12.2026: „nur wegmachen, wenn sie wirklich in richtigen Feldern wie Getreide,
# Raps oder so weiter sind … Wenn es irgendwie nur Grasland ist …, dann kann natürlich auch ein Baum stehen. Oder ein Strauch.“)
# Die meisten sind Fehlerkennungen aus dem Luftbild (dop_baeume.py hält Maisreihen und Ackerstruktur für kleine Kronen). Ob eine Fläche wirklich beackert wird, sagt der Verlauf über das Jahr:
# Acker liegt irgendwann kahl (Grünwert NDVI unter 0,3), Grasland nie. Zweitkleinster NDVI aus 24 wolkenfreien Sentinel-2-Aufnahmen 2025/2026; sichere Äcker liegen zu 99,5 % unter 0,33,
# sichere Wiesen zu 86 % darüber. Dazu OSM-Landnutzung (Wiese/Obstwiese/Garten: Schwelle 0,27).
#   1. Dauergrün ab 0,5 ha, das im Spiel Acker war, wird Wiese (mit vielen Luftbildbäumen und Wald laut WorldCover: Wald). Die Bäume bleiben, es wächst dort kein Korn mehr.
#   2. Grüne Inseln im Feld ab 4 Zellen mit Luftbildbäumen (Hecken, Feldgehölze) werden als Gehölz eingetragen: das Korn endet davor, die Bäume bleiben.
#   3. In dem, was dann noch Korn ist, fallen Luftbildbäume (Typ >= 16), Luftbildsträucher (8) und einzelne OSM-Bäume/-Büsche/-Obstbäume (0, 5, 7) weg.
#      Es bleiben: alles am Feldrand, direkt an Wegen (Mitte bis 3 m, OSM-Bäume 5 m) und Straßen (6 bzw. 8 m), OSM-Baumreihen (4), Hecken (6), Wahrzeichenbäume (1 bis 3).
# Schreibt zg2/lc10.png, zg2/dop_maske.png, kacheln/k_*.bin und kacheln/index.json. Danach: build_gpu.py, tests/tnetpre_bau.js, build_gpu.py.
# Nach dop_einfuegen.py oder dop_gebiet.py + feld_maske.py erneut laufen lassen. feld_maske.py danach NICHT noch einmal: es verlangt 50 m Feldbreite und nähme den Äckern an den eingetragenen Hecken
# die Randstreifen (75 ha), außerdem würde der Tagebau Turów (740 ha, bisher braun) zur grünen Wiese.
# Aufruf: python3 overture_holen.py release/<Stand>/theme=base/type=land_use/ landuse.parquet geometry,bbox,subtype,class
#         python3 overture_holen.py release/<Stand>/theme=transportation/type=segment/ seg.parquet geometry,bbox,subtype,class
#         python3 feld_baeume.py landuse.parquet seg.parquet [nur-zaehlen]     (rasterio, numpy, scipy, Pillow, shapely, pyarrow; ca. 1 min)
# Quellen: „enthält veränderte Copernicus-Sentinel-Daten 2025/2026“, OpenStreetMap (ODbL, über Overture), ESA WorldCover 2021 (CC BY 4.0).
import sys, os, json, math, glob, struct, hashlib, collections
import numpy as np, scipy.ndimage as nd, shapely, rasterio, pyarrow.parquet as pq
import concurrent.futures as cf
from PIL import Image, ImageDraw
from rasterio.warp import transform_bounds, transform
from wald_art import lesen, S2
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
X0, Z0, W, H, C = -10400, -14500, 2100, 2250, 10
LA, LO, KZ = 50.85, 14.74, 111320; KX = KZ * math.cos(math.radians(LA))
SZENEN = '''2025/3/S2B_33UVS_20250308_0 2025/3/S2B_33UVS_20250328_0 2025/4/S2A_33UVS_20250404_1 2025/4/S2B_33UVS_20250427_0 2025/5/S2C_33UVS_20250512_0 2025/6/S2A_33UVS_20250613_0
 2025/8/S2A_33UVS_20250812_0 2025/8/S2C_33UVS_20250820_0 2025/9/S2A_33UVS_20250921_0 2026/10/S2B_33UVS_20261016_0 2026/3/S2B_33UVS_20260303_0 2026/3/S2B_33UVS_20260313_0
 2026/3/S2C_33UVS_20260318_0 2026/4/S2A_33UVS_20260429_1 2026/4/S2B_33UVS_20260422_0 2026/4/S2C_33UVS_20260407_1 2026/5/S2A_33UVS_20260529_1 2026/5/S2B_33UVS_20260502_0
 2026/6/S2C_33UVS_20260626_0 2026/8/S2A_33UVS_20260827_1 2026/8/S2B_33UVS_20260810_0 2026/8/S2C_33UVS_20260805_0 2026/8/S2C_33UVS_20260815_0 2026/9/S2A_33UVS_20260926_1'''.split()
GRAS = {'agriculture/meadow', 'managed/grass', 'horticulture/orchard', 'horticulture/allotments', 'horticulture/garden', 'park/park', 'cemetery/cemetery', 'horticulture/plant_nursery'}
FARBE = {1: (20, 110, 30), 2: (120, 200, 90), 3: (230, 210, 120), 4: (200, 60, 60), 5: (40, 90, 220), 7: (250, 120, 60)}

def kahl():
    """zweitkleinster NDVI (in Hundertstel) je 10-m-Zelle, Wolken und Schatten ausgenommen"""
    ll = (LO + (X0 - 100) / KX, LA - (Z0 + H * C + 100) / KZ, LO + (X0 + W * C + 100) / KX, LA - (Z0 - 100) / KZ); crs = rasterio.crs.CRS.from_epsg(32633)
    bb = [round(v / 20) * 20 for v in transform_bounds('EPSG:4326', crs, *ll)]
    with cf.ThreadPoolExecutor(16) as ex: R = list(ex.map(lambda a: lesen(S2 + 'VS/' + a[0] + '_L2A/' + a[1] + '.tif', bb, crs), [(t, b) for t in SZENEN for b in ('B04', 'B08', 'SCL')]))
    X, Z = np.meshgrid(X0 + (np.arange(W) + 0.5) * C, Z0 + (np.arange(H) + 0.5) * C); E, N = transform('EPSG:4326', crs, (LO + X / KX).ravel(), (LA - Z / KZ).ravel()); T = R[0][1]
    P = [((T.f - np.array(N)) / 10 - 0.5).reshape(H, W), ((np.array(E) - T.c) / 10 - 0.5).reshape(H, W)]; V = np.empty((len(SZENEN), H, W), np.int16)
    for i in range(len(SZENEN)):
        a, b, s = (R[i * 3 + j][0].astype('f4') for j in range(3)); s = s.repeat(2, 0).repeat(2, 1)[:a.shape[0], :a.shape[1]]
        weg = nd.binary_dilation((a <= 0) | (b <= 0) | np.isin(s, (0, 1, 3, 8, 9, 10, 11)), iterations=2); n = nd.map_coordinates((b - a) / np.maximum(a + b, 1), P, order=1, mode='nearest')
        V[i] = np.where(nd.map_coordinates(weg.astype('f4'), P, order=0, mode='nearest') > 0, 200, n * 100)
    V.partition(1, axis=0); return V[1].astype('f4')

def malen(datei, art):
    """OSM-Flächen (True = Grasland laut Karte) bzw. Abstand zu Straßen und Wegen in m (2-m-Raster)"""
    pt = lambda c, z: [(((lo - LO) * KX - X0) / z - 0.5, ((LA - la) * KZ - Z0) / z - 0.5) for lo, la in c]; R = pq.read_table(datei).to_pylist()
    if art == 'gras':
        im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); L = []
        for r in R:
            g = shapely.from_wkb(r['geometry']); L += [(p.area, r['subtype'] + '/' + r['class'], p) for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon']
        for _, n, p in sorted(L, key=lambda q: -q[0]): d.polygon(pt(p.exterior.coords, C), fill=1 if n in GRAS else 0)
        return np.asarray(im) > 0
    A = []
    for klein in (False, True):
        im = Image.new('L', (W * 5, H * 5), 0); d = ImageDraw.Draw(im)
        for r in R:
            if r['subtype'] == 'road' and (r['class'] in ('track', 'path', 'footway', 'cycleway', 'bridleway', 'steps', 'pedestrian')) == klein: d.line(pt(shapely.from_wkb(r['geometry']).coords, 2), fill=1)
        A.append(nd.distance_transform_edt(np.asarray(im) == 0).astype('f4') * 2)
    return A

def bestand(acker, wald):
    """Feldpflanzen wie im Spiel (saxFeldTex/zfrPaket, 0.422.0): Acker geglättet, Wald zählt 1,3-fach; Pflanzen ab 0,555"""
    a = np.arange(-3, 4); G = np.exp(-(a[:, None] ** 2 + a[None] ** 2) / 5.12).astype('f4'); f = lambda q: nd.convolve(q.astype('f4'), G, mode='nearest')
    s = f(acker) / f(np.where(wald & ~acker, 1.3, 1.0)); s[wald & ~acker] = np.minimum(s[wald & ~acker], 0.38); return s

def rd(fn):   # wie dop_einfuegen.py
    u = open(fn, 'rb').read(); h = struct.unpack('<8I', u[4:36]); o = 36 + h[0]; nt = h[3]
    return u, h, o, np.frombuffer(u[o:o + 4 * nt], '<i2').reshape(-1, 2), np.frombuffer(u[o + 4 * nt:o + 5 * nt], 'u1')

if __name__ == '__main__':
    zahl = 'nur-zaehlen' in sys.argv; low = kahl(); karte = malen(sys.argv[1], 'gras'); dS, dW = malen(sys.argv[2], 'wege')
    im = np.asarray(Image.open(Q + 'zg2/lc10.png').convert('RGB')).copy(); lc = np.zeros((H, W), np.uint8)
    for k, f in FARBE.items(): lc[(im == f).all(-1)] = k
    dx, dz = json.load(open(Q + 'zg2/dop_maske.json')); dop = np.asarray(Image.open(Q + 'zg2/dop_maske.png').convert('RGB')).copy(); i0, j0 = (dx - X0) // C, (dz - Z0) // C; hh, ww = min(dop.shape[0], H - j0), min(dop.shape[1], W - i0)
    D = np.zeros((H, W, 3), np.uint8); D[j0:j0 + hh, i0:i0 + ww] = dop[:hh, :ww]
    pk = np.asarray(Image.open(Q + 'zg2/park.png').convert('RGB'))[..., 0]; pj, pi = np.nonzero(pk); park = np.zeros((H, W), bool); park[(-7400 + pj * 4 + 2 - Z0) // C, (3000 + pi * 4 + 2 - X0) // C] = True
    acker = ((lc == 3) & ~park) | ((((lc == 2) | ((lc == 1) & (D[..., 0] == 127))) & ~park) & (D[..., 1] >= 170))   # wie gnLC + zgMdrAcker
    F = [(fn,) + rd(fn) for fn in sorted(glob.glob(Q + 'kacheln/k_*.bin'))]; dicht = np.zeros((H, W), 'f4')
    zelle = lambda xy: (((xy[:, 1] / 2 - Z0) // C).astype(int).clip(0, H - 1), ((xy[:, 0] / 2 - X0) // C).astype(int).clip(0, W - 1))
    for _, _, _, _, xy, ty in F: np.add.at(dicht, zelle(xy[ty >= 16]), 1)
    # 1. Dauergrün
    G5 = nd.median_filter(low, 5); lab, _ = nd.label(acker & ((G5 >= 33) | (karte & (G5 >= 27))), np.ones((3, 3))); s = np.bincount(lab.ravel()); s[0] = 0; gras = s[lab] >= 50
    zuwald = gras & (lc == 1) & (nd.uniform_filter(dicht, 5) >= 0.15); nutz = acker & ~gras
    # 2. Hecken und Feldgehölze im Nutzfeld, nicht an der Straße (dort ist es die Baumreihe am Rand)
    lab, _ = nd.label(nutz & (low >= 30) & (low - nd.percentile_filter(low, 30, 9) >= 10) & (dS[2::5, 2::5] > 12), np.ones((3, 3))); s = np.bincount(lab.ravel()); b = np.bincount(lab.ravel(), weights=nd.uniform_filter(dicht, 3).ravel()); ok = (s >= 4) & (b >= 0.12 * s); ok[0] = False; geh = ok[lab]
    print('Acker %d ha, davon Dauergrün %d ha (Wald %d ha), Hecken/Gehölze %d ha in %d Gruppen' % (acker.sum() / 100, gras.sum() / 100, zuwald.sum() / 100, geh.sum() / 100, ok.sum()))
    w2 = zuwald | geh; lc[gras] = 2; lc[w2] = 1; D[..., 1][gras | geh] = 85; D[..., 0][w2] = 254
    for k in (1, 2): im[(gras | geh) & (lc == k)] = FARBE[k]
    # dabei abgetrennte Reste unter 0,8 ha: auch Wiese
    lab, _ = nd.label(acker & ~(gras | geh)); s = np.bincount(lab.ravel()); nah = np.zeros(len(s), bool); nah[np.unique(lab[nd.binary_dilation(gras | geh, np.ones((3, 3)))])] = True; rest = (nah & (s < 80))[lab] & (lab > 0)
    im[rest & (lc == 3)] = FARBE[2]; lc[rest & (lc == 3)] = 2; D[..., 1][rest] = 85; print('abgetrennte Reste %d ha' % (rest.sum() / 100))
    acker &= ~(gras | geh | rest); wald = np.where(D[..., 0] > 200, True, np.where(D[..., 0] > 60, False, lc == 1)); S = bestand(acker, wald)
    # 3. Bäume im Korn
    IDX = json.load(open(Q + 'kacheln/index.json')); Z = collections.Counter()
    for fn, u, h, o, xy, ty in F:
        x, z = xy[:, 0] / 2, xy[:, 1] / 2; korn = nd.map_coordinates(S, [(z - Z0) / C - 0.5, (x - X0) / C - 0.5], order=1, mode='nearest') > 0.55
        j2, i2 = ((z - Z0) // 2).astype(int).clip(0, H * 5 - 1), ((x - X0) // 2).astype(int).clip(0, W * 5 - 1); osm = ty < 8; weg = (dS[j2, i2] <= np.where(osm, 8, 6)) | (dW[j2, i2] <= np.where(osm, 5, 3)); frei = np.isin(ty, (0, 5, 7, 8)) | (ty >= 16); raus = korn & frei & ~weg; j, i = zelle(xy)
        Z['alle'] += len(ty); Z['weg'] += int(raus.sum()); Z['  Strauch Luftbild'] += int((raus & (ty == 8)).sum()); Z['  Baum Luftbild'] += int((raus & (ty >= 16)).sum()); Z['  OSM Baum/Busch'] += int((raus & (ty < 8)).sum())
        Z['bleibt: Dauergrün'] += int((frei & gras[j, i]).sum()); Z['bleibt: Hecke/Gehölz'] += int((frei & geh[j, i]).sum()); Z['bleibt: am Weg'] += int((korn & frei & weg).sum()); Z['bleibt: OSM-Baumreihe/Hecke'] += int((korn & ~frei).sum())
        if raus.any() and not zahl:
            nt = h[3]; k = ~raus; tr = xy[k].tobytes() + ty[k].tobytes(); q = b'KCH1' + struct.pack('<8I', h[0], h[1], len(tr), int(k.sum()), *h[4:]) + u[36:o] + tr + u[o + h[2]:]
            open(fn, 'wb').write(q); IDX['t'][os.path.basename(fn)[2:-4].replace('_', ',')] = hashlib.md5(q).hexdigest()[:8]
    for k, v in Z.items(): print('%-30s %7d' % (k, v))
    if not zahl:
        json.dump(IDX, open(Q + 'kacheln/index.json', 'w'), separators=(',', ':')); Image.fromarray(im).save(Q + 'zg2/lc10.png', optimize=True); dop[:hh, :ww] = D[j0:j0 + hh, i0:i0 + ww]; Image.fromarray(dop).save(Q + 'zg2/dop_maske.png', optimize=True)
