#!/usr/bin/env python3
"""0.395.0 (Heiko 27.12.2026: Objekte in allen Welten): Tankstellen für ERZTALER, Sächsische Schweiz und Dolomiten aus OpenStreetMap, gleiches Format wie ZG_FUEL
[x, z, Länge, Breite, Winkel, Farbe, 1 = mit Dach]. Dach = building=roof (oder ein überdachtes Haus der Tankstelle) bis 45 m neben amenity=fuel, kleinstes Rechteck darum.
Nur Tankstellen mit gefundenem Dach und bis 500 m neben der Strecke. Firmen, Autogas- und Hoftankstellen ohne Dach bleiben weg.
Eingabe: ARB/<gebiet>.jsonl.gz aus osm_auszug.py; schreibt den Schlüssel "fuel" in quelle/{sax,erz*,dolo}/osm_obj.json. Lizenz ODbL."""
import json, math, gzip, os, base64
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, Point
H = os.path.dirname(os.path.abspath(__file__)); ARB = os.environ.get('ARB', '/tmp/osm_auszug'); Q = H + '/../'
def strecke(w):
    out = []
    for e in json.load(open(Q + w + '/net.json'))['edges']:
        a = np.frombuffer(base64.b64decode(e[5]), np.int16).reshape(-1, 3).astype(np.int64); q = np.cumsum(a, 0); out.append(np.stack([(q[:, 0] + (e[7] or 0)) / 4, (q[:, 1] + (e[8] or 0)) / 4], 1))
    return cKDTree(np.concatenate(out))
def lade(g):
    F, R = [], []
    for l in gzip.open(ARB + '/' + g + '.jsonl.gz', 'rt'):
        o = json.loads(l); k = o['k']
        if k.get('amenity') == 'fuel': F.append(o)
        if o['t'] == 'w' and (k.get('building') in ('roof', 'canopy') or k.get('man_made') == 'canopy' or k.get('building:part') == 'roof') and len(o['g']) >= 8: R.append(o)
    return F, R
def welt(w, F, R):
    N = json.load(open(Q + w + '/net.json')); KX = 111320 * math.cos(math.radians(N['lat0'])); xy = lambda g: [((g[i] - N['lon0']) * KX, -(g[i + 1] - N['lat0']) * 111320) for i in range(0, len(g), 2)]
    TR = strecke(w); RP = [Polygon(xy(o['g'])).buffer(0) for o in R]; out = []; weg = 0
    for o in F:
        p = xy(o['g']); c = Polygon(p).centroid if len(p) > 3 else Point(p[0])
        if TR.query([c.x, c.y])[0] > 500: continue
        fl = Polygon(p).buffer(3) if len(p) > 3 else c.buffer(1); b = None
        for q in RP:
            d = q.distance(fl)
            if d < 45 and 45 < q.area < 900 and (b is None or d < b[0]): b = (d, q)
        if b is None and len(p) > 3 and o['k'].get('building') == 'roof': b = (0, Polygon(p).buffer(0))
        if b is None: weg += 1; continue
        r = np.array(b[1].minimum_rotated_rectangle.exterior.coords)[:4]; e = [r[1] - r[0], r[2] - r[1]]; l = [float(np.hypot(*v)) for v in e]; i = 0 if l[0] >= l[1] else 1
        L, W = l[i], l[1 - i]
        if W < 4.5 or L > 60 or W > 30: weg += 1; continue
        m = r.mean(0); f = [round(float(m[0]), 1), round(float(m[1]), 1), round(L, 1), round(W, 1), round(math.atan2(e[i][1], e[i][0]), 3), 'bgrw'[int(abs(m[0] * 7 + m[1] * 13)) % 4], 1]
        if all(math.hypot(f[0] - v[0], f[1] - v[1]) > 15 for v in out): out.append(f)
    P = Q + w + '/osm_obj.json'; D = json.load(open(P)); D['fuel'] = out; json.dump(D, open(P, 'w'), ensure_ascii=False, separators=(',', ':')); print(w, len(out), 'ohne Dach weggelassen', weg, out[:3])
if __name__ == '__main__':
    for g, W in (('sax', ['sax']), ('erz', ['erz', 'erz40', 'erz60', 'erz80', 'erz150']), ('dolo', ['dolo'])):
        F, R = lade(g)
        for w in W: welt(w, F, R)
