# 0.382.0 Waldart (Nadel-, Misch-, Laubwald) für Dreiländereck, Sächsische Schweiz und ERZTALER
# (Heiko 27.12.2026 21:38: „irgendwo … wo wirklich fast nur oder nur Nadelbäume sind … Dass nicht überall Mischwald ist. Ich denke, das müsste bei OSM oder so zu sehen sein“).
#
# OSM allein reicht nicht: `leaf_type` steht im Dreiländereck nur an 7 % der Waldfläche, fast immer „mixed“ (Overture 2026-12-16, 1.223 km², Nadelwald 1,5 km²).
# Darum aus Satellitenbildern: Ende März/Anfang April tragen Laubbäume noch kein Laub, Nadelwald ist grün. Der Grünwert (NDVI) der Waldpixel hat zwei klar getrennte
# Gipfel (Laub 0,45, Nadel 0,75 bis 0,8). Median aus drei Aufnahmen gegen Schatten und Unterwuchs.
# Fichte und Kiefer lassen sich damit nicht trennen (SWIR und Red Edge geprüft, gleiche Werte in bekannten Fichten- und Kiefernwäldern): das bleibt die Mischung der Welt.
#
# Quellen: Sentinel-2 L2A (Copernicus, frei nutzbar, Hinweis „enthält veränderte Copernicus-Sentinel-Daten 2022/2025/2026“), Spiegel sentinel-cogs auf S3;
#          ESA WorldCover 2021 (CC BY 4.0) als Baummaske.
# Aufruf: python3 wald_art.py            (rasterio, numpy, scipy, pillow; ca. 1 min, lädt nur Ausschnitte)
# Ausgabe: quelle/zg2/nadel.png, quelle/sax/nadel.png, quelle/erz/nadel.png (alle ERZTALER) + nadel.json [x0, z0, Zelle, Breite, Höhe]
#          Graustufen (Palette, 4 Bit): 0 = keine Angabe, sonst (Wert/32 - 1) / 6 = Nadelanteil
import os, json, math, time, sys
import numpy as np, rasterio
import concurrent.futures as cf
from rasterio.warp import transform_bounds, transform, reproject, Resampling
from rasterio.windows import from_bounds
from rasterio.transform import from_origin
from scipy import ndimage as nd
from PIL import Image
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
S2 = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/33/U/'
WC = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_%s_Map.tif'
TAGE = {'VS': ['2026/3/S2C_33UVS_20260318_0_L2A', '2025/4/S2A_33UVS_20250404_1_L2A', '2022/3/S2A_33UVS_20220309_0_L2A'],
        'US': ['2026/3/S2C_33UUS_20260318_0_L2A', '2025/4/S2A_33UUS_20250404_0_L2A', '2022/3/S2A_33UUS_20220309_0_L2A']}
C = 40
# Welt: Ursprung lat/lon, x0, z0, x1, z1 (Weltmeter), Kachel(n)
WELT = {'zg2': (50.85, 14.74, -32400, -46800, 22600, 6120, ['VS']),
        'sax': (50.91, 14.11, -9000, -4000, 10000, 7520, ['VS']),
        'erz': (50.845, 13.635, -10500, -17320, 14300, 18520, ['VS', 'US'])}
ENV = dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MULTIRANGE='NO', GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='NO', GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='1')

def lesen(url, bb, crs):
    """Ausschnitt bb (in crs) aus einer COG-Datei, mit Wiederholung"""
    for i in range(6):
        try:
            with rasterio.Env(**ENV), rasterio.open(url) as r:
                b = bb if crs == r.crs else transform_bounds(crs, r.crs, *bb)
                b = (max(b[0], r.bounds[0]), max(b[1], r.bounds[1]), min(b[2], r.bounds[2]), min(b[3], r.bounds[3]))
                if b[0] >= b[2] or b[1] >= b[3]: return None
                w = from_bounds(*b, transform=r.transform).round_offsets().round_lengths()
                return r.read(1, window=w), r.window_transform(w), r.crs
        except Exception as e: err = e; time.sleep(1)
    raise err

def anteil(tile, bb):
    """Nadelanteil je 10-m-Pixel (nan = kein Baum) und Kernpixel (rundum Baum)"""
    crs = rasterio.crs.CRS.from_epsg(32633); bb = [max(bb[0], {'VS': 399960, 'US': 300000}[tile]), max(bb[1], 5590200), min(bb[2], {'VS': 509760, 'US': 409800}[tile]), min(bb[3], 5700000)]
    bb = [math.floor(bb[0] / 20) * 20, math.floor(bb[1] / 20) * 20, math.ceil(bb[2] / 20) * 20, math.ceil(bb[3] / 20) * 20]
    with cf.ThreadPoolExecutor(9) as ex: R = list(ex.map(lambda a: lesen(S2 + tile + '/' + a[0] + '/' + a[1] + '.tif', bb, crs), [(t, b) for t in TAGE[tile] for b in ('B04', 'B08', 'SCL')]))
    N = []
    for i in range(3):
        a, b, s = (R[i * 3 + j][0] for j in range(3)); a = a.astype('f4'); b = b.astype('f4'); s = s.repeat(2, 0).repeat(2, 1)
        n = (b - a) / np.maximum(b + a, 1); n[(a <= 0) | (b <= 0) | np.isin(s, (0, 1, 3, 8, 9, 10, 11))] = np.nan; N.append(np.clip((n - 0.50) / 0.17, 0, 1))
    T = R[0][1]; h, w = N[0].shape; wc = np.zeros((h, w), 'u1')
    for t in ('N48E012', 'N51E012', 'N48E015', 'N51E015'):
        q = lesen(WC % t, bb, crs)
        if q is None: continue
        o = np.zeros((h, w), 'u1'); reproject(q[0], o, src_transform=q[1], src_crs=q[2], dst_transform=T, dst_crs=crs, resampling=Resampling.nearest); wc = np.where(o > 0, o, wc)
    baum = wc == 10; m = np.nanmedian(np.stack(N), 0)
    # Borkenkäfer: 2022 noch Nadelwald, heute Kahlfläche; die Baummaske ist von 2021 und das Spiel zeigt dort Wald, also überwiegend der alte Bestand
    alt = N[2]; m = np.where(np.isfinite(alt) & (alt > 0.6) & (alt > m), 0.35 * m + 0.65 * alt, m)
    kern = nd.binary_erosion(baum, np.ones((3, 3), bool)) & np.isfinite(m)   # Baumreihen und Hecken neben grüner Wintersaat sehen sonst wie Nadelwald aus
    return m, baum, kern, T

def welt(name):
    la0, lo0, x0, z0, x1, z1, tiles = WELT[name]; kx = 111320 * math.cos(math.radians(la0)); kz = 111320; w = (x1 - x0) // C; h = (z1 - z0) // C
    ll = (lo0 + (x0 - 200) / kx, la0 - (z1 + 200) / kz, lo0 + (x1 + 200) / kx, la0 - (z0 - 200) / kz); bb = transform_bounds('EPSG:4326', 'EPSG:32633', *ll)
    S = np.zeros((h, w)); G = np.zeros((h, w)); K = np.zeros((h, w)); B = np.zeros((h, w))
    # 10-m-Punkte in Weltkoordinaten, je Zelle 4 x 4
    xs = x0 + (np.arange(w * 4) + 0.5) * C / 4; zs = z0 + (np.arange(h * 4) + 0.5) * C / 4; X, Z = np.meshgrid(xs, zs); E, Nn = transform('EPSG:4326', 'EPSG:32633', (lo0 + X / kx).ravel(), (la0 - Z / kz).ravel()); E = np.array(E); Nn = np.array(Nn)
    fertig = np.zeros(E.shape, bool)
    for t in tiles:
        m, baum, kern, T = anteil(t, bb); c = np.floor((E - T.c) / 10).astype(int); r = np.floor((T.f - Nn) / 10).astype(int); ok = (c >= 0) & (r >= 0) & (c < m.shape[1]) & (r < m.shape[0]) & ~fertig
        kk = np.zeros(E.shape, bool); vv = np.zeros(E.shape); bb_ = np.zeros(E.shape, bool); kk[ok] = kern[r[ok], c[ok]]; bb_[ok] = baum[r[ok], c[ok]]; vv[ok] = np.nan_to_num(m[r[ok], c[ok]]); fertig |= ok
        f = lambda a: a.reshape(h, 4, w, 4).sum((1, 3)); S += f(np.where(kk, vv, 0).reshape(h * 4, w * 4).astype('f8')); K += f(kk.reshape(h * 4, w * 4).astype('f8')); B += f(bb_.reshape(h * 4, w * 4).astype('f8'))
    print(name, 'abgedeckt', fertig.mean().round(4))
    g = lambda a: nd.gaussian_filter(a, 0.55); a = g(S) / np.maximum(g(K), 1e-9); hat = K >= 3
    d, (iy, ix) = nd.distance_transform_edt(~hat, return_indices=True); v = np.where(hat, a, a[iy, ix])   # Waldrand: nächster Bestand
    v = np.where(d > 2.5, 0.12, v); aus = nd.binary_dilation(B > 3, np.ones((3, 3), bool))   # Feldgehölze und Uferstreifen ohne Kernpixel: Laub
    o = np.where(aus, np.round(np.clip(v, 0, 1) * 6) + 1, 0).astype('u1'); im = Image.fromarray(o, 'P'); im.putpalette([q for i in range(8) for q in (i * 32,) * 3]); P = os.path.join(Q, name)
    im.save(P + '/nadel.png', optimize=True, bits=4); json.dump([x0, z0, C, int(w), int(h)], open(P + '/nadel.json', 'w')); W = B > 8
    print(name, o.shape, os.path.getsize(P + '/nadel.png'), 'Bytes; Waldzellen %d: Nadel (>80 %%) %.0f %%, Misch %.0f %%, Laub (<20 %%) %.0f %%' % (W.sum(), 100 * (v[W] > .8).mean(), 100 * ((v[W] <= .8) & (v[W] >= .2)).mean(), 100 * (v[W] < .2).mean()))

if __name__ == '__main__':
    import warnings; warnings.filterwarnings('ignore')
    for n in (sys.argv[1:] or WELT): welt(n)
