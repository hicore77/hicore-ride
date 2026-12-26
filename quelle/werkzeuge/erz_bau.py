# Runden-Welt Osterzgebirge (0.259.0): ERZTALER-RTF 100 km als befahrbare Strecke, alles andere nur sichtbar (Regel Heiko 13.12.2026).
# Gleiches Datenformat wie werkzeuge/dolo_bau.py (net.json, side.bin, bld.b64, res.json, lc.png, sat_near.jpg, sat_far.jpg, meta.json).
# Eingaben (Ordner SRC, Standard /home/user/erz):
#   osmc.json.gz      OSM-Auszug Korridor (Geofabrik Sachsen + Overpass Cínovec, in der Higgsfield-Sandbox mit werkzeuge/erz_osm.py)
#   gpx/100km ERZTALER RTF.gpx (und 40/60/80/150)   Strecken des Veranstalters, NUR zur Streckenwahl (Map-Matching aufs OSM-Netz)
#   dem_N50_00_E013_00.tif, dem_N51_00_E013_00.tif  Copernicus GLO-30 (copernicus-dem-30m S3)
#   wc_N48E012.tif, wc_N51E012.tif                  ESA WorldCover 2021 10 m
#   s2_US.tif, s2_VS.tif                            Sentinel-2 L2A TCI 33UUS/33UVS 2025-08-12 (sentinel-cogs S3), wolkenfrei
# Ausgabe: quelle/erz/
import json, math, struct, base64, os, sys, heapq, re, gzip
import numpy as np
from collections import defaultdict
from PIL import Image, ImageDraw
import tifffile
from scipy import ndimage
from scipy.spatial import cKDTree

SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/user/erz'
RUNDE = os.environ.get('RUNDE', '100')
# 0.286.0: je Runde eigener Ordner (100 = quelle/erz wie bisher, sonst quelle/erz40, erz60, erz80 …); ERZ_OUT überschreibt (Vergleichslauf)
OUT = os.environ.get('ERZ_OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'erz' if RUNDE == '100' else 'erz' + RUNDE)
os.makedirs(OUT, exist_ok=True)
LAT0, LON0, Y0 = 50.845, 13.635, 300.0          # eigener Weltursprung (Zittern fern vom Ursprung, 0.234.0); y = Höhe über NN - 300 wie Zittau
KX = 111320 * math.cos(math.radians(LAT0)); KY = 111320
def xy(la, lo): return ((lo - LON0) * KX, -(la - LAT0) * KY)
def ll(x, z): return (LAT0 - z / KY, LON0 + x / KX)

# ---------------- Strecke (GPX nur als Vorgabe) ----------------
def gpx_pts(f):
    s = open(f).read(); return [(float(a), float(b)) for a, b in re.findall(r'<trkpt lat="([\d.]+)" lon="([\d.]+)"', s)]
GPX = gpx_pts(os.path.join(SRC, 'gpx', '%skm ERZTALER RTF.gpx' % RUNDE))
GP = np.array([xy(*p) for p in GPX])
print('GPX', len(GPX), 'Punkte', round(sum(np.hypot(*(GP[1:] - GP[:-1]).T)) / 1000, 2), 'km')
def dens(P, st):
    D = []
    for a, b in zip(P, P[1:]):
        n = max(1, int(math.dist(a, b) / st))
        for i in range(n): D.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
    D.append(tuple(P[-1])); return np.array(D)
GD = dens([tuple(p) for p in GP], 8.0); GTREE = cKDTree(GD)
GCUM = np.concatenate([[0], np.cumsum(np.hypot(*(GD[1:] - GD[:-1]).T))])

# ---------------- Höhenmodell (Copernicus GLO-30, DSM) ----------------
print('DEM laden')
DT = {la: tifffile.imread(os.path.join(SRC, 'dem_N%d_00_E013_00.tif' % la)).astype(np.float32) for la in (50, 51)}   # 3600 Zeilen x 2400 Spalten (über 50° N 2 Bogensekunden in der Länge)
def dem_ll(la, lo):
    la = np.asarray(la, np.float64); lo = np.asarray(lo, np.float64); out = np.zeros(np.broadcast(la, lo).shape, np.float32)
    for t, A in DT.items():
        m = (la >= t) & (la < t + 1)
        if not m.any(): continue
        ny, nx = A.shape
        fx = (lo[m] - 13) * nx - 0.5; fy = (t + 1 - la[m]) * ny - 0.5
        out[m] = ndimage.map_coordinates(A, [fy, fx], order=1, mode='nearest')
    return out
GC = 30.0; GX0, GZ0 = -19500.0, -26500.0; GNX, GNZ = 1301, 1801
gx = GX0 + np.arange(GNX) * GC; gz = GZ0 + np.arange(GNZ) * GC
X, Z = np.meshgrid(gx, gz); LA, LO = ll(X, Z)
H = dem_ll(LA, LO)
print('DEM', H.shape, H.min(), H.max())

# ---------------- WorldCover ----------------
print('WorldCover laden')
la_min, la_max = LAT0 + 27500 / KY, LAT0 - 27500 / KY
la_min, la_max = min(la_min, la_max), max(la_min, la_max)
lo_min, lo_max = LON0 - 20500 / KX, LON0 + 20500 / KX
WCA = []
for t0, fn in ((48, 'wc_N48E012.tif'), (51, 'wc_N51E012.tif')):
    A = tifffile.imread(os.path.join(SRC, fn))   # 36000x36000, oben = t0+3
    r0 = max(0, int((t0 + 3 - la_max) * 12000)); r1 = min(36000, int((t0 + 3 - la_min) * 12000) + 1)
    c0 = int((lo_min - 12) * 12000); c1 = int((lo_max - 12) * 12000) + 1
    if r1 > r0: WCA.append((t0, r0, c0, A[r0:r1, c0:c1].copy()))
    del A
def wc_at(la, lo):
    la = np.asarray(la); lo = np.asarray(lo); out = np.zeros(la.shape, np.uint8)
    for t0, r0, c0, A in WCA:
        m = (la >= t0) & (la < t0 + 3)
        if not m.any(): continue
        r = np.clip(((t0 + 3 - la[m]) * 12000).astype(int) - r0, 0, A.shape[0] - 1); c = np.clip(((lo[m] - 12) * 12000).astype(int) - c0, 0, A.shape[1] - 1)
        out[m] = A[r, c]
    return out
# Kronendach aus dem Oberflächenmodell herausrechnen (Copernicus ist ein DSM): Fichtenwald im Erzgebirge ca. 20–25 m, Radar dringt teils ein -> HY m
tf = np.zeros(H.shape, np.float32)
for oy in (-0.3, 0.0, 0.3):
    for ox in (-0.3, 0.0, 0.3):
        la2, lo2 = ll(X + ox * GC, Z + oy * GC); tf += (wc_at(la2, lo2) == 10)
tf /= 9; tf = ndimage.gaussian_filter(tf, 1.2)
H = H - 12.0 * tf
# bebaute Flächen (Häuser im DSM) leicht absenken
bu = np.zeros(H.shape, np.float32)
la2, lo2 = ll(X, Z); bu += (wc_at(la2, lo2) == 50); bu = ndimage.gaussian_filter(bu, 1.0)
H = H - 4.0 * bu
H = ndimage.gaussian_filter(H, 0.6)
def demxz(x, z):
    sc = np.ndim(x) == 0; x = np.atleast_1d(np.asarray(x, np.float64)); z = np.atleast_1d(np.asarray(z, np.float64))
    r = ndimage.map_coordinates(H, [((z - GZ0) / GC).ravel(), ((x - GX0) / GC).ravel()], order=1, mode='nearest').reshape(x.shape)
    return float(r[0]) if sc else r

# ---------------- OSM ----------------
print('OSM laden')
O = json.loads(gzip.open(os.path.join(SRC, os.environ.get('ERZ_OSMC', 'osmc.json.gz'))).read())   # 0.289.0: 150er mit eigenem, nach Osten erweitertem Auszug
W = {o[1]: o for o in O if o[0] == 'w'}
NODES = [o for o in O if o[0] == 'n']
HW = [o for o in W.values() if 'highway' in o[2]]
print('Wege', len(W), 'Straßen', len(HW), 'Knoten', len(NODES))
# Map-Matching: Straßengraph, Kosten wachsen mit Abstand zur GPX-Linie
CLS = {'motorway': 0, 'trunk': 0, 'primary': 1, 'secondary': 2, 'tertiary': 3, 'unclassified': 4, 'residential': 4, 'living_street': 5, 'service': 6,
       'primary_link': 2, 'secondary_link': 3, 'tertiary_link': 3, 'track': 7, 'cycleway': 8, 'road': 4}
G = defaultdict(list); SEGW = {}
for o in HW:
    t = o[2]; c = CLS.get(t['highway'])
    if c is None or c == 0: continue
    if t.get('access') == 'no': continue
    g = [tuple(p) for p in o[3]]
    for a, b in zip(g, g[1:]):
        pa, pb = xy(*a), xy(*b); L = math.dist(pa, pb)
        if L < 0.01: continue
        mid = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2); d = GTREE.query(mid)[0]
        f = 1 + (d / 22.0) ** 2
        if d > 120: f *= 40
        if c >= 6: f *= 1.6
        G[a].append((b, L * f, o[1])); G[b].append((a, L * f, o[1])); SEGW[(a, b)] = SEGW[(b, a)] = o[1]
GK = list(G); GKT = cKDTree(np.array([xy(*k) for k in GK]))
def dj(s, t):
    D = {s: 0}; pr = {}; h = [(0, s)]
    while h:
        d, u = heapq.heappop(h)
        if u == t: break
        if d > D[u]: continue
        for v, w, wid in G[u]:
            nd = d + w
            if nd < D.get(v, 1e18): D[v] = nd; pr[v] = u; heapq.heappush(h, (nd, v))
    p = [t]
    while p[-1] != s: p.append(pr[p[-1]])
    return p[::-1]
# Wegpunkte alle ca. 700 m entlang der GPX-Linie
WPI = [0]
for i in range(1, len(GD)):
    if GCUM[i] - GCUM[WPI[-1]] >= 700: WPI.append(i)
if WPI[-1] != len(GD) - 1: WPI.append(len(GD) - 1)
WPK = [GK[GKT.query(GD[i])[1]] for i in WPI]
ROUTE = []
for a, b in zip(WPK, WPK[1:]):
    if a == b: continue
    p = dj(a, b); ROUTE += p if not ROUTE else p[1:]
# kurze Hin-und-zurück-Stücke (Wegpunkt auf Nebenstraße gefangen) entfernen
def cut_spurs(R):
    changed = True
    while changed:
        changed = False; seen = {}
        for i, k in enumerate(R):
            if k in seen and i - seen[k] < 60 and i != len(R) - 1:
                j = seen[k]; L = sum(math.dist(xy(*R[q]), xy(*R[q + 1])) for q in range(j, i))
                if L < 900: R = R[:j] + R[i:]; changed = True; break
            seen[k] = i
    return R
# 0.286.0: GPX der 40er endet 134 m vor dem Start -> Runde über das Straßennetz schließen (vorher sprang die Strecke gerade quer übers Feld zum Start)
if ROUTE[0] != ROUTE[-1]:
    _gap = math.dist(xy(*ROUTE[0]), xy(*ROUTE[-1])); _cl = dj(ROUTE[-1], ROUTE[0]); ROUTE += _cl[1:]
    print('Runde geschlossen: Lücke', round(_gap), 'm, über', len(_cl) - 1, 'Straßenstücke', round(sum(math.dist(xy(*_cl[q]), xy(*_cl[q + 1])) for q in range(len(_cl) - 1))), 'm')
ROUTE = cut_spurs(ROUTE)
from collections import Counter as _Ctr
_dup = [k for k, v in _Ctr(tuple(sorted(q)) for q in zip(ROUTE, ROUTE[1:])).items() if v > 1]
print('Straßenstücke doppelt (Hin und zurück wie im GPX, z. B. Zubringer am Start, Stiche zu Kontrollen):', len(_dup))
RP = [xy(*k) for k in ROUTE]
RL = sum(math.dist(a, b) for a, b in zip(RP, RP[1:]))
dmax = max(GTREE.query(p)[0] for p in RP)
print('Strecke OSM', len(ROUTE), 'Knoten', round(RL / 1000, 2), 'km, größter Abstand zur GPX', round(dmax), 'm')
ROUTESEG = set()
for a, b in zip(ROUTE, ROUTE[1:]): ROUTESEG.add((a, b)); ROUTESEG.add((b, a))
WINFO = {}
for o in HW: WINFO[o[1]] = o[2]
SEGINFO = [WINFO.get(SEGW.get((a, b)), {}) for a, b in zip(ROUTE, ROUTE[1:])]
# Orte (für Namen)
PLACES = []
for o in NODES:
    t = o[4]
    if t.get('place') in ('town', 'village', 'hamlet', 'suburb', 'isolated_dwelling', 'locality') and t.get('name'):
        x, z = xy(o[2], o[3]); PLACES.append((t['place'], t.get('name:de') or t['name'], x, z))
def place_near(x, z, kinds=('town', 'village')):
    best = (1e18, '')
    for k, nm, px, pz in PLACES:
        if k not in kinds: continue
        d = math.hypot(px - x, pz - z) * (0.6 if k == 'town' else 1.0)
        if d < best[0]: best = (d, nm)
    return best[1]
# Kanten: Abschnitte gleicher Straßenklasse (mind. 600 m), Breite aus OSM
def seg_cls(t):
    c = CLS.get(t.get('highway', ''), 4)
    return 4 if c >= 4 else c
DEFW = {1: 7.2, 2: 6.4, 3: 5.6, 4: 4.8}
runs = []   # [i0, i1, cls]
for i, t in enumerate(SEGINFO):
    c = seg_cls(t)
    if runs and runs[-1][2] == c: runs[-1][1] = i + 1
    else: runs.append([i, i + 1, c])
def rlen(r): return sum(math.dist(RP[q], RP[q + 1]) for q in range(r[0], r[1]))
changed = True
while changed and len(runs) > 1:
    changed = False
    for k, r in enumerate(runs):
        if rlen(r) < 600:
            if k == 0: runs[1][0] = r[0]
            elif k == len(runs) - 1: runs[-2][1] = r[1]
            else:
                a, b = runs[k - 1], runs[k + 1]
                if rlen(a) >= rlen(b): a[1] = r[1]
                else: b[0] = r[0]
            runs.pop(k); changed = True; break
    # gleiche Nachbarn verschmelzen
    k = 1
    while k < len(runs):
        if runs[k][2] == runs[k - 1][2]: runs[k - 1][1] = runs[k][1]; runs.pop(k); changed = True
        else: k += 1
# zu lange Kanten teilen (max ca. 9 km), damit Namen/Orte stimmen
R2 = []
for r in runs:
    L = rlen(r); n = max(1, int(round(L / 9000)))
    if n == 1: R2.append(r); continue
    cut = [r[0]]; acc = 0; tgt = L / n
    for q in range(r[0], r[1]):
        acc += math.dist(RP[q], RP[q + 1])
        if acc >= tgt * len(cut) and len(cut) < n: cut.append(q + 1)
    cut.append(r[1])
    for a, b in zip(cut, cut[1:]): R2.append([a, b, r[2]])
runs = R2
def resample(P, step):
    out = [P[0]]; acc = 0
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b)
        if L < 1e-6: continue
        t = step - acc
        while t <= L: out.append((a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L)); t += step
        acc = L - (t - step)
    if math.dist(out[-1], P[-1]) > 0.5: out.append(P[-1])
    else: out[-1] = P[-1]
    return out
def smooth1(h, r):
    r = max(1, int(r)); k = np.exp(-0.5 * (np.arange(-3 * r, 3 * r + 1) / r) ** 2); k /= k.sum()
    return np.convolve(np.pad(h, 3 * r, mode='edge'), k, 'valid')
STEP = 5.0; MAXG = 0.16
# ganze Runde am Stück glätten (Linie und Höhe), dann in Kanten teilen: keine Knicke an Kantengrenzen
FP = np.array(resample(RP, 2.5)); idx_of = cKDTree(FP)
for _ in range(2):
    Q = FP.copy(); Q[1:-1] = (FP[:-2] + 2 * FP[1:-1] + FP[2:]) / 4; FP = Q
FPs = resample([tuple(p) for p in FP], STEP); FPs[-1] = FPs[0] = tuple(FP[0])
FPs = np.array(FPs); n = len(FPs)
hr = demxz(FPs[:, 0], FPs[:, 1]).astype(np.float64)
# Kronendach/Brücken: gleitendes Minimum über 60 m, dann Median über 150 m, dann Gauß (Heiko: geglättete Steigungen, nicht jedes GPS-Zittern)
hm = ndimage.minimum_filter1d(hr, 13, mode='wrap'); hm = ndimage.median_filter(hm, 31, mode='wrap')
# 0.260.0: Gewicht Minimum 0,65→0,2: Straße lag im Ort bis 2–3 m unter dem Gelände (Graben am Start)
h = 0.2 * hm + 0.8 * ndimage.median_filter(hr, 31, mode='wrap')
h = ndimage.gaussian_filter1d(h, 8, mode='wrap')
for it in range(120):
    g = np.diff(h) / STEP
    if np.abs(g).max() <= MAXG: break
    h2 = ndimage.gaussian_filter1d(h, 5, mode='wrap'); bad = np.zeros(n, bool)
    for q in np.where(np.abs(g) > MAXG)[0]: bad[max(0, q - 6):min(n, q + 8)] = True
    h = np.where(bad, h2, h)
h[-1] = h[0]
_dd = h - hr; print('Straße minus Gelände (m): 5/50/95 %', [round(float(np.percentile(_dd, q)), 1) for q in (5, 50, 95)])
gq = np.abs(np.diff(h)) / STEP; qi = int(np.argmax(gq)); print('steilste Stelle bei km', round(qi * STEP / 1000, 2), place_near(*FPs[qi], kinds=('town','village','hamlet')), 'Steigung über 200 m', round(float(np.abs(h[min(n-1,qi+20)] - h[max(0,qi-20)]) / 200 * 100), 1), '%')
print('Runde', round((n - 1) * STEP / 1000, 2), 'km, Höhenmeter', round(float(np.clip(np.diff(h), 0, None).sum())), 'min', round(h.min()), 'max', round(h.max()), 'größte Steigung', round(float(np.abs(np.diff(h)).max() / STEP * 100), 1), '%')
# Kantengrenzen auf die geglättete Linie übertragen
FT = cKDTree(FPs); bnd = [0]
for r in runs[1:]:
    p = RP[r[0]]; cand = FT.query(p, k=8)[1]
    lo_ = bnd[-1] + 20; ok = [c for c in cand if c > lo_]
    bnd.append(min(ok) if ok else lo_)
bnd.append(n - 1)
EDGES = []
for k, r in enumerate(runs):
    i0, i1 = bnd[k], bnd[k + 1]
    if i1 - i0 < 4: continue
    P = [tuple(p) for p in FPs[i0:i1 + 1]]; Hh = h[i0:i1 + 1]
    infos = SEGINFO[r[0]:r[1]]
    refs = [t.get('ref', '') for t in infos if t.get('ref')]; nms = [t.get('name', '') for t in infos if t.get('name')]
    ref = max(set(refs), key=refs.count) if refs else ''; nmx = max(set(nms), key=nms.count) if nms else ''
    wv = []
    for t in infos:
        try: wv.append(float(str(t.get('width', '')).replace(',', '.').split()[0]))
        except Exception: pass
    w = max(DEFW[r[2]] * 0.85, min(8.0, float(np.median(wv)))) if wv else DEFW[r[2]]
    a = place_near(*P[0]); b = place_near(*P[-1])
    nm = (ref + '|' if ref else '') + (a + ' – ' + b if a != b else (nmx or a))
    EDGES.append({'nm': nm, 'c': r[2], 'w': round(w, 1), 'P': P, 'H': Hh})
# Knoten
nodes = [];
def nkey(p): return (round(p[0], 1), round(p[1], 1))
NI = {}
for e in EDGES:
    for p, y in ((e['P'][0], e['H'][0]), (e['P'][-1], e['H'][-1])):
        k = nkey(p)
        if k not in NI: NI[k] = len(nodes); nodes.append([round(p[0], 2), round(p[1], 2), round(float(y) - Y0, 2)])
def encp(P, Hh):
    out = []; px, pz = round(P[0][0] * 4), round(P[0][1] * 4); py = 0
    for (x, z), y in zip(P, Hh):
        ix, iz, iy = round(x * 4), round(z * 4), round((y - Y0) * 10); out += [ix - px, iz - pz, iy - py]; px, pz, py = ix, iz, iy
    return base64.b64encode(struct.pack('<%dh' % len(out), *out)).decode()
xs = FPs[:, 0]; zs = FPs[:, 1]
REG = [math.floor(xs.min()) - 50, math.floor(zs.min()) - 50, math.ceil(xs.max()) + 50, math.ceil(zs.max()) + 50]
for e in EDGES: print(' ', e['nm'], e['c'], e['w'], round(sum(math.dist(a, b) for a, b in zip(e['P'], e['P'][1:])) / 1000, 2), 'km')
net = {'lat0': LAT0, 'lon0': LON0, 'Y0': Y0, 'reg': REG, 'nodes': nodes,
       'edges': [[NI[nkey(e['P'][0])], NI[nkey(e['P'][-1])], e['c'], e['nm'], round(sum(math.dist(a, b) for a, b in zip(e['P'], e['P'][1:])), 1), encp(e['P'], e['H']), e['w'], round(e['P'][0][0] * 4), round(e['P'][0][1] * 4)] for e in EDGES]}
net['loop'] = [[k, 0] for k in range(len(EDGES))]
print('Kanten', len(EDGES), 'Knoten', len(nodes), 'REG', REG)

# Orte, Gipfel
INB = lambda x, z, m=2500: REG[0] - m < x < REG[2] + m and REG[1] - m < z < REG[3] + m
pois = []
for o in NODES:
    t = o[4]; x, z = xy(o[2], o[3])
    if t.get('place') in ('town', 'village', 'hamlet') and INB(x, z):
        nm = t.get('name:de') or t.get('name') or ''
        pois.append([t['place'], nm, '', round(x, 1), round(z, 1)])
net['pois'] = pois
crs = []
for o in NODES:
    t = o[4]
    ty = 'cross' if t.get('man_made') == 'cross' or t.get('historic') == 'wayside_cross' else 'shrine' if t.get('historic') == 'wayside_shrine' else ''
    if not ty: continue
    x, z = xy(o[2], o[3])
    if INB(x, z, 1500): crs.append([ty, round(x, 1), round(z, 1), 1 if t.get('summit:cross') == 'yes' else 0])
def simp(P, tol=3.0):
    if len(P) < 3: return P
    out = [P[0]]
    for q in P[1:-1]:
        if math.dist(q, out[-1]) >= tol: out.append(q)
    out.append(P[-1]); return out
stl = []; lak = []
for o in W.values():
    t = o[2]; ww = t.get('waterway'); P = [xy(*q) for q in o[3]]
    if not P or not any(INB(x, z, 1500) for x, z in P): continue
    if ww in ('stream', 'river', 'canal') and t.get('tunnel') not in ('culvert', 'yes') and len(P) > 1:
        wd = 9.0 if ww == 'river' else 2.2
        try: wd = min(14.0, max(1.2, float(str(t.get('width')).split()[0]))) if t.get('width') else wd
        except Exception: pass
        Q = simp(P); stl.append([round(wd, 1)] + [round(v, 1) for q in Q for v in q])
    elif (t.get('natural') == 'water' or t.get('landuse') == 'reservoir') and len(P) > 3 and t.get('water') not in ('river', 'stream'):
        Q = simp(P, 2.0); lak.append([round(v, 1) for q in Q for v in q])
for o in O:
    if o[0] == 'r' and (o[2].get('natural') == 'water' or o[2].get('landuse') == 'reservoir') and o[2].get('water') not in ('river', 'stream'):
        for role, g in o[3]:
            if role == 'outer' and len(g) > 3:
                P = [xy(*q) for q in g]
                if any(INB(x, z, 1500) for x, z in P): lak.append([round(v, 1) for q in simp(P, 2.0) for v in q])
net['streams'] = stl; net['lakes'] = lak; print('Bäche', len(stl), 'Seen', len(lak))
net['crosses'] = crs
peaks = []
for o in NODES:
    t = o[4]
    if t.get('natural') == 'peak' and t.get('name'):
        x, z = xy(o[2], o[3]); ele = t.get('ele', '')
        try: ele = float(str(ele).replace(',', '.').split()[0])
        except Exception: ele = float(demxz(x, z))
        peaks.append([t.get('name'), round(x), round(z), round(ele)])
        if INB(x, z, 6000) and ele >= 760: pois.append(['peak', t.get('name'), str(round(ele)), round(x, 1), round(z, 1)])
q = np.round((H - Y0) * 10).astype(np.int64); d = np.diff(np.concatenate([np.zeros((GNZ, 1), np.int64), q], axis=1), axis=1)
assert np.abs(d).max() < 32767
net['dem'] = {'x0': GX0, 'z0': GZ0, 'cell': GC, 'nx': GNX, 'nz': GNZ, 'd': base64.b64encode(d.astype('<i2').tobytes()).decode()}
net['gpx'] = os.path.basename('%skm ERZTALER RTF' % RUNDE)
json.dump(net, open(os.path.join(OUT, 'net.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print('net.json', os.path.getsize(os.path.join(OUT, 'net.json')) // 1024, 'KB')

# ---------------- Nebenstraßen (nur sichtbar, Regel Heiko: nur die Strecke ist befahrbar) ----------------
SIDEC = {'motorway': 0, 'trunk': 0, 'primary': 1, 'secondary': 2, 'tertiary': 3, 'unclassified': 4, 'residential': 4, 'living_street': 5, 'service': 6,
         'primary_link': 2, 'secondary_link': 3, 'tertiary_link': 3, 'track': 7, 'path': 9, 'footway': 9, 'cycleway': 9, 'pedestrian': 5, 'bridleway': 9, 'road': 4}
SIDEW = {0: 7.5, 1: 6.6, 2: 6.0, 3: 5.4, 4: 4.6, 5: 4.0, 6: 3.4, 7: 2.8, 9: 1.5}
side = []
for o in HW:
    t = o[2]; c = SIDEC.get(t['highway'])
    if c is None or len(o[3]) < 2: continue
    if t.get('tunnel') in ('yes', 'building_passage'): continue
    if t.get('highway') == 'service' and t.get('service') in ('parking_aisle', 'drive-through'): continue
    g = [tuple(p) for p in o[3]]
    # nur die Teile, die nicht zur Strecke gehören
    runs_ = [[g[0]]]
    for a, b in zip(g, g[1:]):
        if (a, b) in ROUTESEG: runs_.append([b])
        else: runs_[-1].append(b)
    try: w = float(str(t.get('width', '')).replace(',', '.').split()[0])
    except Exception: w = SIDEW[c]
    w = max(1.2, min(9, w))
    sfc = t.get('surface', '')
    if c == 7 or c == 9: sf = 0 if sfc in ('asphalt', 'paved', 'concrete') else 2
    else: sf = 1 if sfc in ('paving_stones', 'sett', 'cobblestone') else 2 if sfc in ('gravel', 'fine_gravel', 'compacted', 'unpaved', 'ground', 'dirt') else 0
    fl = 8 if t.get('bridge') == 'yes' else 0
    for g2 in runs_:
        if len(g2) < 2: continue
        P = [xy(*p) for p in g2]
        if not any(INB(x, z, 1800) for x, z in P): continue
        if c >= 7 and not any(GTREE.query((x, z))[0] < 900 for x, z in P[::3] + [P[-1]]): continue   # Feld-/Waldwege nur nahe der Strecke
        side.append((c, w, sf, fl, P))
SS = 1   # 1 m je Einheit (Spiel: ZGSIDE_S=1), 0,5 m wie Zittau/Dolomiten reicht für 33 km Nord-Süd nicht in int16
buf = bytearray(struct.pack('<I', len(side)))
for c, w, sf, fl, P in side:
    buf += struct.pack('<BBBBH', c, int(round(w * 10)), sf, fl, len(P)); px = pz = 0
    for x, z in P:
        ix, iz = round(x * SS), round(z * SS); buf += struct.pack('<hh', ix - px, iz - pz); px, pz = ix, iz
open(os.path.join(OUT, 'side.bin'), 'wb').write(bytes(buf)); print('Nebenstraßen', len(side), len(buf) // 1024, 'KB')

# ---------------- Gebäude ----------------
def area(P): return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
# Haustyp-Codes wie im Spiel (HCODE); 20-29 nur in der Welt erz belegt (ERZ_HCODE in src.html)
HCODE = ['', 'UMG', 'FACH', 'GZ', 'VILLA', 'BLOCK', 'PLATTE', 'ALTHAUS', 'SIED', 'DDR58', 'DDR65', 'NEU', 'SCHEUNE', 'HALLE', 'FAKTOR', 'GASTHOF', 'MFH', 'GARAGE', 'SCHUPPEN', 'STALL',
         'E_SCHULE', 'E_AMT', 'E_FEUER', 'E_EFH', 'E_MFH', 'E_GEWERBE', 'E_HOTEL', 'E_LANDW', 'E_BAHN', 'E_GARTEN']
HC_E = {n: i for i, n in enumerate(HCODE)}
ECODE = {b: HC_E[c] for c, L in {'E_SCHULE': ('school', 'kindergarten', 'college', 'university'), 'E_AMT': ('civic', 'government', 'public', 'townhall', 'office'),
         'E_FEUER': ('fire_station',), 'E_EFH': ('house', 'detached', 'bungalow', 'semidetached_house'), 'E_MFH': ('apartments', 'terrace', 'dormitory'),
         'E_GEWERBE': ('retail', 'industrial', 'warehouse', 'service', 'manufacture', 'supermarket'), 'E_HOTEL': ('hotel', 'guest_house'), 'E_LANDW': ('farm', 'farm_auxiliary', 'cowshed', 'stable'),
         'E_BAHN': ('train_station', 'transportation'), 'E_GARTEN': ('allotment_house', 'cabin', 'hut')}.items() for b in L}
ECODE.update({'garage': HC_E['GARAGE'], 'garages': HC_E['GARAGE'], 'carport': HC_E['GARAGE'], 'shed': HC_E['SCHUPPEN'], 'barn': HC_E['SCHEUNE'], 'greenhouse': HC_E['SCHUPPEN']})
DACH = {'flat': 1, 'gabled': 2, 'hipped': 3, 'half_hipped': 4, 'skillion': 5, 'pyramidal': 6, 'mansard': 7, 'gambrel': 7, 'saltbox': 2, 'round': 7}
DST = {}
bl = []; nb = 0; BMAX = float(os.environ.get('BMAX', '1300'))   # Häuser bis 1,3 km neben der Strecke
blds = [(o[2], o[3]) for o in W.values() if 'building' in o[2]] + [(o[2], g) for o in O if o[0] == 'r' and 'building' in o[2] for role, g in o[3] if role == 'outer']
for t, geo in blds:
    if len(geo) < 4: continue
    P = [xy(*p) for p in geo]
    if P[0] == P[-1] or math.dist(P[0], P[-1]) < 0.01: P = P[:-1]
    if len(P) < 3 or len(P) > 200: continue
    cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P)
    if GTREE.query((cx, cz))[0] > BMAX: continue
    A = area(P)
    if A < 6: continue
    b = t.get('building'); am = t.get('amenity'); tour = t.get('tourism')
    k = 4 if (b in ('church', 'chapel', 'cathedral') or am == 'place_of_worship') and A > 40 else \
        3 if b in ('barn', 'farm_auxiliary', 'stable', 'cowshed', 'hay', 'farm', 'sty') and A < 600 else \
        7 if b in ('hut', 'cabin', 'shed') and A < 160 else \
        6 if tour in ('alpine_hut', 'wilderness_hut', 'chalet') or am == 'restaurant' and A < 600 else \
        1 if A < 28 or b in ('garage', 'garages', 'carport', 'roof') else \
        2 if b in ('apartments', 'hotel', 'commercial', 'retail', 'industrial', 'school', 'office', 'public', 'warehouse', 'hospital', 'kindergarten', 'civic', 'government') or A > 450 else 0
    hh = t.get('height'); nf = t.get('building:levels')
    try: hd = int(float(str(hh).split()[0]) * 10) if hh else int(float(nf) * 30) if nf else 0
    except Exception: hd = 0
    hd = min(hd, 800)
    # 0.261.0 Erzgebirgs-Häuser: k Bit 4-8 Haustyp (HCODE, 20-29 = Erzgebirge-Codes im Spiel), Bit 9-11 Dachform, dann hd gepackt: Bit 0-9 First dm, 10-15 Traufe 0,5 m.
    # LoD2 Sachsen/Denkmalliste sind aus der Cloud nicht erreichbar: Höhe aus OSM/Overture (height, building:levels, roof:height), sonst Spielwerte.
    hc = ECODE.get(b, 0)
    if b in ('residential', 'yes') and A > 380: hc = HC_E['E_MFH'] if b == 'residential' else 0
    if b == 'commercial': hc = HC_E['E_GEWERBE'] if A > 300 else 0
    if b == 'barn' and A >= 600: hc = HC_E['E_LANDW']
    rs = DACH.get(t.get('roof:shape'), 0)
    hgt = hd / 10 if hh else (float(nf) * 2.9 + 1.2 if nf and str(nf).replace('.', '').isdigit() else 0)
    if hgt and not rs and k in (0, 2) and hgt > 4.2 and 40 < A < 1500 and b not in ('industrial', 'warehouse', 'commercial', 'retail', 'garage', 'garages'): rs = 2   # Erzgebirge: geneigtes Dach ist Regel, Neigung ca. 45°
    if rs and hgt:
        bl_ = 0; ang = 0
        for q in range(len(P)):
            a_, b_ = P[q], P[(q + 1) % len(P)]; l_ = math.dist(a_, b_)
            if l_ > bl_: bl_ = l_; ang = math.atan2(b_[1] - a_[1], b_[0] - a_[0])
        vs = [-x * math.sin(ang) + z * math.cos(ang) for x, z in P]; hw = (max(vs) - min(vs)) / 2
        if rs == 1: ev = hgt
        else:
            try: rh = float(t.get('roof:height')) if t.get('roof:height') else None
            except Exception: rh = None
            if rh is None: rh = min(hw * (2 if rs == 5 else 1) * 1.0, hgt * 0.55)
            ev = max(2.4, hgt - rh)
        hd = (min(63, round(ev * 2)) << 10) | min(1023, round(hgt * 10)); hd = hd - 65536 if hd >= 32768 else hd
        DST[rs] = DST.get(rs, 0) + 1
    k = k | (hc << 4) | (rs << 9)
    q0 = (round(P[0][0]), round(P[0][1])); arr = [len(P), k, hd, q0[0], q0[1]]; qx, qz = round(q0[0] * 4), round(q0[1] * 4)
    for x, z in P[1:]:
        ix, iz = round(x * 4), round(z * 4); arr += [ix - qx, iz - qz]; qx, qz = ix, iz
    if max(abs(v) for v in arr) > 32000: continue
    bl += arr; nb += 1
open(os.path.join(OUT, 'bld.b64'), 'w').write(base64.b64encode(struct.pack('<%dh' % len(bl), *bl)).decode()); print('Gebäude', nb, 'Dachform je Code', DST)

# ---------------- Orte (innerorts), Ortstafeln, Wald, Bergwertungen ----------------
RC = 40; rx0, rz0 = -13000, -20000; rw, rh = 650, 1000
img = Image.new('L', (rw, rh), 0); dr = ImageDraw.Draw(img)
for o in W.values():
    t = o[2]
    if t.get('landuse') in ('residential', 'commercial', 'retail', 'village_green') and len(o[3]) > 3:
        dr.polygon([((x - rx0) / RC, (z - rz0) / RC) for x, z in (xy(*p) for p in o[3])], fill=1)
for o in O:
    if o[0] == 'r' and o[2].get('landuse') in ('residential', 'commercial', 'retail'):
        for role, g in o[3]:
            if role == 'outer' and len(g) > 3: dr.polygon([((x - rx0) / RC, (z - rz0) / RC) for x, z in (xy(*p) for p in g)], fill=1)
cnt = np.zeros((rh, rw), np.int32); i = 0
while i < len(bl):
    nn = bl[i]; x, z = bl[i + 3], bl[i + 4]; gi, gj = int((x - rx0) / RC), int((z - rz0) / RC)
    if 0 <= gi < rw and 0 <= gj < rh: cnt[gj, gi] += 1
    i += 5 + 2 * (nn - 1)
dens_ = ndimage.uniform_filter(cnt.astype(np.float32), 5) * 25
resm = (np.array(img) > 0) | (dens_ >= 9)
resm = ndimage.binary_opening(resm, iterations=1)
bits = np.packbits(resm.astype(np.uint8).ravel()).tobytes()
gxr = rx0 + (np.arange(rw) + 0.5) * RC; gzr = rz0 + (np.arange(rh) + 0.5) * RC; XR, ZR = np.meshgrid(gxr, gzr); la2, lo2 = ll(XR, ZR)
fo = (wc_at(la2, lo2) == 10)
fbits = np.packbits(fo.astype(np.uint8).ravel()).tobytes()
# Ortstafeln: Ortsgrenze entlang der Runde
cl = []
def inres(x, z):
    gi, gj = int((x - rx0) / RC), int((z - rz0) / RC); return 0 <= gi < rw and 0 <= gj < rh and resm[max(0, gj - 1):gj + 2, max(0, gi - 1):gi + 2].any()
FT2 = cKDTree(FPs)
for p in pois:
    if p[0] not in ('town', 'village', 'hamlet'): continue
    d, j = FT2.query((p[3], p[4]))
    if d > (500 if p[0] != 'hamlet' else 160): continue
    if p[0] == 'hamlet' and any(q[0] in ('town', 'village') and math.hypot(q[3] - p[3], q[4] - p[4]) < (1900 if q[0] == 'town' else 1100) for q in pois): continue
    if not inres(*FPs[j]): continue
    for dirn in (1, -1):
        k = j
        while 0 < k < n - 1 and inres(*FPs[k]) and abs(k - j) < 800: k += dirn
        if 0 < k < n - 1:
            # Tafel gehört zu der Kante, in der der Punkt liegt (Spiel sucht die nächste Kante)
            cl.append([round(FPs[k][0]), round(FPs[k][1]), p[1], 'forward' if dirn < 0 else 'backward'])
# Bergwertungen: größte Anstiege der Runde automatisch (mind. 90 Hm), Name nach Ort/Gipfel oben
CUM = np.arange(n) * STEP
climbs = []
hs = ndimage.gaussian_filter1d(h, 20, mode='wrap')
# Wendepunkte mit 35 m Hysterese (lange Kammanstiege mit kleinen Senken bleiben ein Anstieg), mind. 100 Hm und 2 %
def _ext(HY):
    ext = [0]; up = None
    for i in range(1, n):
        j = ext[-1]
        if up is None:
            if abs(hs[i] - hs[j]) > HY: up = hs[i] > hs[j]; ext.append(i)
        elif up:
            if hs[i] >= hs[ext[-1]]: ext[-1] = i
            elif hs[ext[-1]] - hs[i] > HY: ext.append(i); up = False
        else:
            if hs[i] <= hs[ext[-1]]: ext[-1] = i
            elif hs[i] - hs[ext[-1]] > HY: ext.append(i); up = True
    ext[0] = 0
    return [(a, b) for a, b in zip(ext, ext[1:]) if h[b] - h[a] >= 100 and (b - a) * STEP >= 600 and (h[b] - h[a]) / ((b - a) * STEP) >= 0.02]
# Kandidaten aus 12 m und 35 m Hysterese, größte Höhenmeter zuerst, ohne Überlappung
cand = sorted(set(_ext(12) + _ext(35)), key=lambda ab: -(h[ab[1]] - h[ab[0]]))
pick = []
for a, b in cand:
    if all(b <= c or a >= d for c, d in pick): pick.append((a, b))
for a, b in sorted(pick):
    hm_ = h[b] - h[a]; L = (b - a) * STEP
    a_ = place_near(*FPs[a], kinds=('town', 'village', 'hamlet')); b_ = place_near(*FPs[b], kinds=('town', 'village', 'hamlet'))
    nm = (b_ if a_ == b_ else a_ + ' – ' + b_)
    S = list(range(a, b + 1, 2))
    climbs.append({'name': nm, 'hm': round(hm_), 'len': round(L), 'p': [[round(FPs[q][0], 1), round(FPs[q][1], 1), round(h[q] - Y0, 1)] for q in S]})
    print('Bergwertung', nm, 'km', round(a * STEP / 1000, 1), round(L), 'm', round(hm_), 'hm', round(hm_ / L * 100, 1), '%')
res = {'res': [rx0, rz0, RC, rw, rh, base64.b64encode(bits).decode()], 'forest': [rx0, rz0, RC, rw, rh, base64.b64encode(fbits).decode()], 'cl': cl, 'climbs': climbs}
json.dump(res, open(os.path.join(OUT, 'res.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print('Ortstafeln', len(cl), sorted(set(c[2] for c in cl)))

# ---------------- Landbedeckung 10 m (Spielklassen) ----------------
# 0 Wiese, 1 Wald, 3 Acker, 4 bebaut, 5 Wasser, 6 Fels, 7 Gebüsch, 8 Schnee, 9 Geröll, 10 Bergwiese (hoch)
LC0x, LC0z, LCc = -10500, -17300, 10
LCw, LCh = (2480 if RUNDE == '150' else 2080), 3580   # 0.289.0: 150er reicht im Osten bis x 12,7 km -> Nah-Satellit/Landbedeckung 4 km breiter (eigene Bilder)
lxs = LC0x + (np.arange(LCw) + 0.5) * LCc; lzs = LC0z + (np.arange(LCh) + 0.5) * LCc
LX, LZ = np.meshgrid(lxs, lzs); la3, lo3 = ll(LX, LZ)
wc = wc_at(la3, lo3)
lc = np.zeros(wc.shape, np.uint8)
lc[wc == 10] = 1; lc[wc == 20] = 7; lc[wc == 40] = 3; lc[wc == 50] = 4; lc[wc == 60] = 0; lc[wc == 70] = 8; lc[wc == 80] = 5; lc[wc == 90] = 0
hl = demxz(LX, LZ)
lc[(lc == 0) & (hl > 720)] = 10   # Bergwiesen am Kamm (Zinnwald, Altenberg, Oberbärenburg)
im = Image.new('L', (LCw, LCh), 0); d2 = ImageDraw.Draw(im)
def poly(g, v):
    pts = [((x - LC0x) / LCc, (z - LC0z) / LCc) for x, z in (xy(*p) for p in g)]
    if len(pts) >= 3: d2.polygon(pts, fill=v)
for o in W.values():
    t = o[2]; nt = t.get('natural'); lu = t.get('landuse')
    if nt == 'scree': poly(o[3], 9)
    elif nt == 'bare_rock': poly(o[3], 6)
    elif lu == 'farmland': poly(o[3], 3)
    elif lu in ('meadow', 'grass') or nt == 'grassland': poly(o[3], 0)
    elif lu == 'forest' or nt == 'wood': poly(o[3], 1)
for o in W.values():
    t = o[2]
    if t.get('natural') == 'water' or t.get('landuse') in ('reservoir', 'basin'): poly(o[3], 5)
for o in O:
    if o[0] == 'r':
        t = o[2]; v = 5 if (t.get('natural') == 'water' or t.get('landuse') == 'reservoir') else 1 if (t.get('landuse') == 'forest' or t.get('natural') == 'wood') else 3 if t.get('landuse') == 'farmland' else None
        if v is None: continue
        for role, g in o[3]:
            if role == 'outer' and len(g) > 2: poly(g, v if v != 0 else 0)
ov = np.array(im)
# OSM-Flächen nur dort, wo WorldCover nicht Wasser/bebaut sagt; Wasser aus OSM immer
lc = np.where((ov == 5) | ((ov > 0) & (lc != 4) & (lc != 5)), ov, lc)
lc = np.where((ov == 0) & (lc == 0) & (np.array(im) == 0), lc, lc)
lcim = Image.fromarray(lc); d3 = ImageDraw.Draw(lcim)
for o in W.values():
    if o[2].get('natural') in ('cliff',) and len(o[3]) > 1:
        d3.line([((x - LC0x) / LCc, (z - LC0z) / LCc) for x, z in (xy(*p) for p in o[3])], fill=6, width=2)
lc = np.array(lcim); lcim.save(os.path.join(OUT, 'lc.png'), optimize=True)
print('lc.png', os.path.getsize(os.path.join(OUT, 'lc.png')) // 1024, 'KB', np.bincount(lc.ravel(), minlength=11))

# ---------------- Satellitenbild (Sentinel-2, 2 Kacheln UTM 33), Schatten herausgerechnet ----------------
print('Satellitenbild')
from pyproj import Transformer
tr = Transformer.from_crs(4326, 32633, always_xy=True)
S2 = {'US': (tifffile.TiffFile(os.path.join(SRC, 's2_US.tif')), 300000.0), 'VS': (tifffile.TiffFile(os.path.join(SRC, 's2_VS.tif')), 399960.0)}
SUN_EL, SUN_AZ = 52.4, 159.6   # 12.08.2025 10:17 UTC
def sat_grid(x0, z0, cell, w, h_, level):
    xs_ = x0 + (np.arange(w) + 0.5) * cell; zs_ = z0 + (np.arange(h_) + 0.5) * cell; XX, ZZ = np.meshgrid(xs_, zs_)
    la, lo = ll(XX, ZZ); E, N = tr.transform(lo, la); s = 10.0 * (2 ** level)
    out = np.zeros(XX.shape + (3,), np.float32)
    for key in ('US', 'VS'):
        T, e0 = S2[key]; m = (E >= e0 + 300) if key == 'VS' else (E < 399960 + 300)
        if key == 'US': m = E < 405000
        if key == 'VS': m = E >= 405000
        if not m.any(): continue
        A = T.series[0].levels[level].asarray()
        fc = (E[m] - e0) / s - 0.5; fr = (5700000 - N[m]) / s - 0.5
        for ch in range(3): out[..., ch][m] = ndimage.map_coordinates(A[:, :, ch].astype(np.float32), [fr, fc], order=1, mode='nearest')
        del A
    hz = demxz(XX, ZZ); gzz, gxx = np.gradient(hz, cell)
    nx_, ny_, nz_ = -gxx, np.ones_like(hz), -gzz; nl = np.sqrt(nx_ ** 2 + ny_ ** 2 + nz_ ** 2)
    az = math.radians(SUN_AZ); el = math.radians(SUN_EL)
    sx, sy, sz = math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el)
    cosi = (nx_ * sx + ny_ * sy + nz_ * sz) / nl
    f = np.clip(cosi, 0.12, 1.0) / math.sin(el); f = ndimage.gaussian_filter(f, 1.0)
    corr = np.clip(f, 0.25, 1.6) ** -0.5
    out = out * corr[..., None]
    # Sommer-Sentinel ist im Mittelgebirge dunkel und gesättigt: leicht aufhellen, Blaustich raus
    r_, g_, b_ = out[..., 0], out[..., 1], out[..., 2]
    ex = np.clip(b_ - np.maximum(r_, g_), 0, None); out[..., 2] = b_ - ex * 0.6
    l2 = out.mean(-1, keepdims=True); kn = 175.0
    comp = np.where(l2 > kn, kn + (l2 - kn) * 0.45, l2); out = out * (comp / np.maximum(l2, 1))
    out = out * 1.12
    bl2 = np.stack([ndimage.gaussian_filter(out[..., c], 1.2) for c in range(3)], -1); out = out + (out - bl2) * (0.6 if cell > 15 else 0.4)
    return np.clip(out, 0, 255).astype(np.uint8)
near_img = sat_grid(LC0x, LC0z, LCc, LCw, LCh, 0)
Image.fromarray(near_img).save(os.path.join(OUT, 'sat_near.jpg'), quality=80)
far_img = sat_grid(GX0, GZ0, GC, GNX - 1, GNZ - 1, 1)
Image.fromarray(far_img).save(os.path.join(OUT, 'sat_far.jpg'), quality=80)
print('sat', os.path.getsize(os.path.join(OUT, 'sat_near.jpg')) // 1024, os.path.getsize(os.path.join(OUT, 'sat_far.jpg')) // 1024, 'KB')
meta = {'lc': [LC0x, LC0z, LCc, LCw, LCh], 'satN': [LC0x, LC0z, LCc, LCw, LCh], 'satF': [GX0, GZ0, GC, GNX - 1, GNZ - 1], 'peaks': peaks,
        'runde': {'km': round((n - 1) * STEP / 1000, 1), 'up': round(float(np.clip(np.diff(h), 0, None).sum())), 'start': [round(FPs[0][0], 1), round(FPs[0][1], 1)]}}
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'), ensure_ascii=False)
print('fertig', meta['runde'])
