# Welt Sächsische Schweiz (0.268.0, „Elbsandstein echt“, Heiko 20.12.2026): linkes Elbufer Königstein – Bad Schandau (Bahnhof) – Krippen – Papstdorf –
# Gohrisch – Pfaffendorf (Pfaffenstein) – Cunnersdorf – Struppen – Leupoldishain. Alle Haupt-, Staats-, Kreis- und Gemeindeverbindungsstraßen des linken Ufers
# sind befahrbar (Netz mit Kreuzungen, Runden im Spiel über RD_DEF.sax), alle anderen Straßen und Wege nur sichtbar. Keine Fähre, rechtes Ufer nur Kulisse.
# Abgeleitet von erz_bau.py (gleiches Datenformat: net.json, side.bin, bld.b64, res.json, lc.png, sat_near.jpg, sat_far.jpg, meta.json).
# Eingaben (Ordner SRC, Standard /home/user/sax):
#   osmc.json.gz      Overture-Auszug (werkzeuge/sax_overture.py)
#   dem_N50_00_E013_00.tif, dem_N50_00_E014_00.tif  Copernicus GLO-30 (copernicus-dem-30m S3)
#   wc_N48E012.tif                                  ESA WorldCover 2021 10 m
#   s2_VS.tif                                       Sentinel-2 L2A TCI 33UVS 2025-08-12 (sentinel-cogs S3), wolkenfrei
# Ausgabe: quelle/sax/
import json, math, struct, base64, os, sys, heapq, re, gzip
import numpy as np
from collections import defaultdict
from PIL import Image, ImageDraw
import tifffile
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, Point
import networkx as nx

SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/user/sax'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sax')
os.makedirs(OUT, exist_ok=True)
LAT0, LON0, Y0 = 50.91, 14.11, 300.0          # eigener Weltursprung bei Gohrisch; y = Höhe über NN - 300 wie Zittau
KX = 111320 * math.cos(math.radians(LAT0)); KY = 111320
def xy(la, lo): return ((lo - LON0) * KX, -(la - LAT0) * KY)
def ll(x, z): return (LAT0 - z / KY, LON0 + x / KX)
BX = (-7000, 8500, -2300, 5600)   # befahrbares Netz liegt in diesem Rechteck (x0, x1, z0, z1)

# ---------------- Höhenmodell (Copernicus GLO-30, DSM) ----------------
print('DEM laden')
DT = {lo: tifffile.imread(os.path.join(SRC, 'dem_N50_00_E%03d_00.tif' % lo)).astype(np.float32) for lo in (13, 14)}   # 3600 x 2400 (über 50° N 1,5 Bogensekunden in der Länge)
def dem_ll(la, lo):
    la = np.asarray(la, np.float64); lo = np.asarray(lo, np.float64); out = np.zeros(np.broadcast(la, lo).shape, np.float32)
    for t, A in DT.items():
        m = (lo >= t) & (lo < t + 1)
        if not m.any(): continue
        ny, nx_ = A.shape
        fx = (lo[m] - t) * nx_ - 0.5; fy = (51 - la[m]) * ny - 0.5
        out[m] = ndimage.map_coordinates(A, [fy, fx], order=1, mode='nearest')
    return out
GC = 30.0; GX0, GZ0 = -22000.0, -16000.0; GNX, GNZ = 1468, 1135
gx = GX0 + np.arange(GNX) * GC; gz = GZ0 + np.arange(GNZ) * GC
X, Z = np.meshgrid(gx, gz); LA, LO = ll(X, Z)
H = dem_ll(LA, LO)
print('DEM', H.shape, H.min(), H.max())

# ---------------- WorldCover ----------------
print('WorldCover laden')
la_min, la_max = LAT0 - 17000 / KY, LAT0 + 17000 / KY
lo_min, lo_max = LON0 - 23000 / KX, LON0 + 23000 / KX
WCA = []
for t0, fn in ((48, 'wc_N48E012.tif'),):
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
# Kronendach aus dem Oberflächenmodell herausrechnen (Copernicus ist ein DSM): Kiefern-/Fichtenwald der Sächsischen Schweiz ca. 20–25 m, Radar dringt teils ein -> HY m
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
O = json.loads(gzip.open(os.path.join(SRC, 'osmc.json.gz')).read())
W = {o[1]: o for o in O if o[0] == 'w'}
NODES = [o for o in O if o[0] == 'n']
HW = [o for o in W.values() if 'highway' in o[2]]
print('Wege', len(W), 'Straßen', len(HW), 'Knoten', len(NODES))
# Elbe als Kette (Fließrichtung Ost -> West), linkes Ufer = Fläche südlich davon
riv = [[xy(*p) for p in o[3]] for o in W.values() if o[2].get('waterway') == 'river' and 'Elbe' in o[2].get('name', '')]
ch = max(riv, key=lambda r: max(p[0] for p in r))
if ch[0][0] < ch[-1][0]: ch = ch[::-1]
rest = [r for r in riv if r is not ch]
while rest:
    best = None
    for r in rest:
        for rr in (r, r[::-1]):
            d = math.dist(ch[-1], rr[0])
            if best is None or d < best[0]: best = (d, r, rr)
    ch = ch + best[2][1:]; rest = [r for r in rest if r is not best[1]]
ELBE = ch
LB = Polygon(ELBE + [(ELBE[-1][0] - 20000, 40000), (ELBE[0][0] + 20000, 40000)]).buffer(0)
def links(x, z): return LB.contains(Point(x, z))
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

# ---------------- befahrbares Netz: alle Verbindungsstraßen des linken Ufers ----------------
RCL = ('primary', 'secondary', 'tertiary', 'unclassified', 'primary_link', 'secondary_link', 'tertiary_link')
G = defaultdict(set); WI = {}
inb = lambda x, z: BX[0] < x < BX[1] and BX[2] < z < BX[3]
for o in HW:
    t = o[2]
    if t['highway'] not in RCL or t.get('access') == 'no': continue
    g = [tuple(p) for p in o[3]]
    for a, b in zip(g, g[1:]):
        pa, pb = xy(*a), xy(*b); m = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
        if not inb(*m) or not links(*m): continue
        G[a].add(b); G[b].add(a); WI[(a, b)] = WI[(b, a)] = t
seen = set(); comps = []
for s0 in G:
    if s0 in seen: continue
    st = [s0]; c = []; seen.add(s0)
    while st:
        u = st.pop(); c.append(u)
        for v in G[u]:
            if v not in seen: seen.add(v); st.append(v)
    comps.append(c)
main = set(max(comps, key=len))
ch_ = True
while ch_:
    ch_ = False
    for u in list(main):
        if len([v for v in G[u] if v in main]) <= 1: main.discard(u); ch_ = True
deg = lambda u: len([v for v in G[u] if v in main])
jn = set(u for u in main if deg(u) != 2)
RAW = []; used = set()
for s0 in jn:
    for v in G[s0]:
        if v not in main or (s0, v) in used: continue
        path = [s0, v]; used.add((s0, v)); used.add((v, s0))
        while path[-1] not in jn:
            u = path[-1]; nx_ = [w for w in G[u] if w in main and w != path[-2]]
            if not nx_: break
            path.append(nx_[0]); used.add((u, nx_[0])); used.add((nx_[0], u))
        P = [xy(*p) for p in path]
        RAW.append((path, P, sum(math.dist(a, b) for a, b in zip(P, P[1:]))))
# Kreuzungsbereiche (Kanten < 70 m, Anschlussstellen) zu einem Knoten zusammenziehen
par = {}
def fnd(u):
    while par.get(u, u) != u: u = par[u]
    return u
for path, P, L in RAW:
    if L < 70: par[fnd(path[0])] = fnd(path[-1])
grp = defaultdict(list)
for u in jn: grp[fnd(u)].append(u)
CEN = {r: (sum(xy(*u)[0] for u in v) / len(v), sum(xy(*u)[1] for u in v) / len(v)) for r, v in grp.items()}
best = {}
for i, (path, P, L) in enumerate(RAW):
    a, b = fnd(path[0]), fnd(path[-1])
    if a == b: continue
    k = (min(a, b), max(a, b))
    if k not in best or RAW[best[k]][2] > L: best[k] = i
gm = nx.MultiGraph()
for k, i in best.items(): gm.add_edge(fnd(RAW[i][0][0]), fnd(RAW[i][0][-1]), key=i)
while True:
    d_ = [n_ for n_ in gm if gm.degree(n_) <= 1]
    if not d_: break
    gm.remove_nodes_from(d_)
# Grad-2-Knoten (nach dem Zusammenziehen) auflösen: Kanten verketten
def chainP(i, a):   # Punkte der Rohkante i, beginnend am Knoten a, Enden auf die Knotenmitte gezogen
    path, P, L = RAW[i]; Q = list(P) if fnd(path[0]) == a else list(P[::-1]); b = fnd(path[-1]) if fnd(path[0]) == a else fnd(path[0])
    ca, cb = CEN[a], CEN[b]
    if math.dist(Q[0], ca) > 0.5: Q = [ca] + Q
    if math.dist(Q[-1], cb) > 0.5: Q = Q + [cb]
    return Q, b
EL = []   # [a, b, Punkte, Info-Liste]
done = set()
for u in gm:
    if gm.degree(u) == 2: continue
    for _, v, i in gm.edges(u, keys=True):
        if i in done: continue
        Q, b = chainP(i, u); infos = [WI.get((p, q), {}) for p, q in zip(RAW[i][0], RAW[i][0][1:])]; done.add(i)
        while gm.degree(b) == 2:
            nxt = [k for _, _, k in gm.edges(b, keys=True) if k not in done]
            if not nxt: break
            Q2, b2 = chainP(nxt[0], b); Q = Q + Q2[1:]; infos += [WI.get((p, q), {}) for p, q in zip(RAW[nxt[0]][0], RAW[nxt[0]][0][1:])]; done.add(nxt[0]); b = b2
        EL.append([u, b, Q, infos])
NODE_K = sorted(set([e[0] for e in EL] + [e[1] for e in EL]), key=lambda r: CEN[r])
NI = {r: i for i, r in enumerate(NODE_K)}
print('Netz: Knoten', len(NODE_K), 'Kanten', len(EL), 'km', round(sum(sum(math.dist(a, b) for a, b in zip(e[2], e[2][1:])) for e in EL) / 1000, 1))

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
STEP = 5.0; MAXG = 0.15
DEFW = {1: 7.2, 2: 6.4, 3: 5.6, 4: 4.8}
CLS = {'primary': 1, 'secondary': 2, 'tertiary': 3, 'unclassified': 4, 'primary_link': 1, 'secondary_link': 2, 'tertiary_link': 3}
def edge_line(a, b, Q):
    FP = np.array(resample(Q, 2.5))
    for _ in range(3):
        Z_ = FP.copy(); Z_[1:-1] = (FP[:-2] + 2 * FP[1:-1] + FP[2:]) / 4; FP = Z_
    FPs = np.array(resample([tuple(p) for p in FP], STEP)); FPs[0] = CEN[a]; FPs[-1] = CEN[b]
    hr = demxz(FPs[:, 0], FPs[:, 1]).astype(np.float64); n = len(FPs)
    w1 = min(13, n | 1); w2 = min(31, n | 1)
    hm = ndimage.minimum_filter1d(hr, w1, mode='nearest'); hm = ndimage.median_filter(hm, w2, mode='nearest')
    h = 0.3 * hm + 0.7 * ndimage.median_filter(hr, w2, mode='nearest')
    return FPs, hr, ndimage.gaussian_filter1d(h, 8, mode='nearest')
LINES = [edge_line(a, b, Q) for a, b, Q, infos in EL]
# Knotenhöhe = Mittel der geglätteten Kantenenden (alle Kanten sehen am Knoten gleich hoch an), Kontrolle gegen das Gelände
ENDS = defaultdict(list)
for (a, b, Q, infos), (FPs, hr, h) in zip(EL, LINES):
    ENDS[a].append(float(np.mean(h[:4]))); ENDS[b].append(float(np.mean(h[-4:])))
NH = {r: float(np.mean(v)) for r, v in ENDS.items()}
EDGES = []
for (a, b, Q, infos), (FPs, hr, h) in zip(EL, LINES):
    n = len(FPs)
    t_ = np.linspace(0, 1, n); h = h + (NH[a] - h[0]) * (1 - t_) + (NH[b] - h[-1]) * t_
    for it in range(400):
        g_ = np.diff(h) / STEP
        if np.abs(g_).max() <= MAXG: break
        h2 = ndimage.gaussian_filter1d(h, 5, mode='nearest'); bad = np.zeros(n, bool)
        for q in np.where(np.abs(g_) > MAXG)[0]: bad[max(1, q - 6):min(n - 1, q + 8)] = True
        h = np.where(bad, h2, h); h[0] = NH[a]; h[-1] = NH[b]
    # Rest an den Enden: Steigung von den Knoten aus nach innen begrenzen (Knoten bleiben fest)
    for _ in range(3):
        for i in range(1, n): h[i] = min(max(h[i], h[i - 1] - MAXG * STEP * 1.02), h[i - 1] + MAXG * STEP * 1.02) if i < n - 1 else h[i]
        for i in range(n - 2, -1, -1): h[i] = min(max(h[i], h[i + 1] - MAXG * STEP * 1.02), h[i + 1] + MAXG * STEP * 1.02) if i > 0 else h[i]
    hg = ndimage.gaussian_filter1d(h, 2, mode='nearest'); h[2:-2] = hg[2:-2]
    c = min([CLS.get(t.get('highway'), 4) for t in infos if t] or [4]); c = min(4, c)
    refs = [t.get('ref', '') for t in infos if t.get('ref')]; nms = [t.get('name', '') for t in infos if t.get('name')]
    ref = max(set(refs), key=refs.count) if refs else ''; nmx = max(set(nms), key=nms.count) if nms else ''
    wv = []
    for t in infos:
        try: wv.append(float(str(t.get('width', '')).replace(',', '.').split()[0]))
        except Exception: pass
    w = max(DEFW[c] * 0.85, min(8.0, float(np.median(wv)))) if wv else DEFW[c]
    pa_, pb_ = place_near(*FPs[0], kinds=('town', 'village', 'hamlet')), place_near(*FPs[-1], kinds=('town', 'village', 'hamlet'))
    nm = (ref + '|' if ref else '') + (pa_ + ' – ' + pb_ if pa_ != pb_ else (nmx or pa_))
    L = float(np.hypot(*(FPs[1:] - FPs[:-1]).T).sum())
    EDGES.append({'a': NI[a], 'b': NI[b], 'nm': nm, 'c': c, 'w': round(w, 1), 'P': [tuple(p) for p in FPs], 'H': h, 'L': L, 'hr': hr})
    print('  %-48s %d %.1f %.2f km, Gelände-Abstand 5/50/95 %%: %s, steilste %.1f %%' % (nm[:48], c, w, L / 1000, [round(float(np.percentile(h - hr, q)), 1) for q in (5, 50, 95)], float(np.abs(np.diff(h)).max() / STEP * 100)))
nodes = [[round(CEN[r][0], 2), round(CEN[r][1], 2), round(NH[r] - Y0, 2)] for r in NODE_K]
def encp(P, Hh):
    out = []; px, pz = round(P[0][0] * 4), round(P[0][1] * 4); py = 0
    for (x, z), y in zip(P, Hh):
        ix, iz, iy = round(x * 4), round(z * 4), round((y - Y0) * 10); out += [ix - px, iz - pz, iy - py]; px, pz, py = ix, iz, iy
    return base64.b64encode(struct.pack('<%dh' % len(out), *out)).decode()
ALLP = np.array([p for e in EDGES for p in e['P']]); GTREE = cKDTree(ALLP)
REG = [math.floor(ALLP[:, 0].min()) - 50, math.floor(ALLP[:, 1].min()) - 50, math.ceil(ALLP[:, 0].max()) + 50, math.ceil(ALLP[:, 1].max()) + 50]
net = {'lat0': LAT0, 'lon0': LON0, 'Y0': Y0, 'reg': REG, 'nodes': nodes,
       'edges': [[e['a'], e['b'], e['c'], e['nm'], round(e['L'], 1), encp(e['P'], e['H']), e['w'], round(e['P'][0][0] * 4), round(e['P'][0][1] * 4)] for e in EDGES]}
# Standardrunde (loop): Elbe und Papstdorf über Wegpunkte; Kanten in Fahrtrichtung
gs = nx.Graph()
for k, e in enumerate(EDGES):
    if not gs.has_edge(e['a'], e['b']) or EDGES[gs[e['a']][e['b']]['k']]['L'] > e['L']: gs.add_edge(e['a'], e['b'], k=k, w=e['L'])
def nnode(x, z): return min(range(len(nodes)), key=lambda i: math.hypot(nodes[i][0] - x, nodes[i][1] - z))
def loop_of(wp):
    ns = [nnode(*p) for p in wp]; out = []; usedk = set()
    for a, b in zip(ns, ns[1:] + ns[:1]):
        g2 = nx.Graph(); g2.add_nodes_from(gs)
        for u, v, d in gs.edges(data=True):
            if d['k'] not in usedk: g2.add_edge(u, v, **d)
        p = nx.shortest_path(g2, a, b, weight='w')
        for u, v in zip(p, p[1:]):
            k = g2[u][v]['k']; usedk.add(k); out.append([k, 0 if EDGES[k]['a'] == u else 1])
    return out
KOE, BSB, KRI, KLH, PAP, GOH, PFA = (-2500, -990), (1700, -1240), (3920, 380), (2560, 360), (1400, 1500), (-250, -300), (-1950, 330)
net['loop'] = loop_of([KOE, BSB, KRI, KLH, PAP, GOH, PFA])
print('Standardrunde', round(sum(EDGES[k]['L'] for k, _ in net['loop']) / 1000, 1), 'km')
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
    if ww in ('stream', 'river', 'canal') and t.get('tunnel') not in ('culvert', 'yes') and len(P) > 1 and 'Elbe' not in t.get('name', ''):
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
# 0.268.0 Elbe: Flussfläche (Overture water/river) in 1,2-km-Felder zerlegt, jedes Feld eben auf seiner tiefsten Uferhöhe (Gefälle ca. 0,2 m/km)
from shapely.geometry import box as sbox
from shapely.ops import unary_union
rpol = []
for o in O:
    t = o[2]
    if o[0] == 'w' and t.get('natural') == 'water' and t.get('water') == 'river' and len(o[3]) > 3:
        rpol.append(Polygon([xy(*q) for q in o[3]]).buffer(0))
    elif o[0] == 'r' and t.get('natural') == 'water' and t.get('water') == 'river':
        for role, g in o[3]:
            if role == 'outer' and len(g) > 3: rpol.append(Polygon([xy(*q) for q in g]).buffer(0))
RU = unary_union([p for p in rpol if p.area > 2000]) if rpol else None
nel = 0
if RU is not None:
    T = 1200
    for gx_ in range(int((BX[0] - 3000) // T), int((BX[1] + 3000) // T) + 1):
        for gz_ in range(int((BX[2] - 3000) // T), int((BX[3] + 3000) // T) + 1):
            part = RU.intersection(sbox(gx_ * T, gz_ * T, (gx_ + 1) * T, (gz_ + 1) * T))
            for pp in getattr(part, 'geoms', [part]):
                if pp.is_empty or pp.geom_type != 'Polygon' or pp.area < 500: continue
                Q = simp(list(pp.exterior.coords)[:-1], 4.0)
                if len(Q) >= 3: lak.append([round(v, 1) for q in Q for v in q]); nel += 1
print('Elbe-Felder', nel)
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
        if INB(x, z, 6000) and ele >= 330: pois.append(['peak', t.get('name'), str(round(ele)), round(x, 1), round(z, 1)])
q = np.round((H - Y0) * 10).astype(np.int64); d = np.diff(np.concatenate([np.zeros((GNZ, 1), np.int64), q], axis=1), axis=1)
assert np.abs(d).max() < 32767
net['dem'] = {'x0': GX0, 'z0': GZ0, 'cell': GC, 'nx': GNX, 'nz': GNZ, 'd': base64.b64encode(d.astype('<i2').tobytes()).decode()}
ROUTESEG = set()
for k_, i_ in best.items():
    if gm.has_edge(fnd(RAW[i_][0][0]), fnd(RAW[i_][0][-1]), key=i_):
        pth = RAW[i_][0]
        for a_, b_ in zip(pth, pth[1:]): ROUTESEG.add((a_, b_)); ROUTESEG.add((b_, a_))
# Anschlussstücke in zusammengezogenen Kreuzungen (Rampen, kurze Verbinder) auch nicht als Nebenstraße zeichnen
for path_, P_, L_ in RAW:
    if L_ < 70 and fnd(path_[0]) in gm:
        for a_, b_ in zip(path_, path_[1:]): ROUTESEG.add((a_, b_)); ROUTESEG.add((b_, a_))
# ---------------- Nebenstraßen (nur sichtbar; befahrbar ist das Netz oben) ----------------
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
RC = 40; rx0, rz0 = -11000, -6000; rw, rh = 550, 350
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
def inres(x, z):
    gi, gj = int((x - rx0) / RC), int((z - rz0) / RC); return 0 <= gi < rw and 0 <= gj < rh and resm[max(0, gj - 1):gj + 2, max(0, gi - 1):gi + 2].any()
# Ortstafeln: je Ort die Stellen, an denen eine Kante den Ortsbereich verlässt (Tafel steht in Fahrtrichtung „hinein“)
cl = []
for p in pois:
    if p[0] not in ('town', 'village', 'hamlet'): continue
    if p[0] == 'hamlet' and any(q[0] in ('town', 'village') and math.hypot(q[3] - p[3], q[4] - p[4]) < 1100 for q in pois): continue
    for e in EDGES:
        P = e['P']; n = len(P)
        din = [math.hypot(q[0] - p[3], q[1] - p[4]) < (1400 if p[0] == 'town' else 800) and inres(*q) for q in P]
        for k in range(1, n):
            if din[k] != din[k - 1]:
                # Übergang: k-1 -> k; Tafel an der Ortsgrenze, Richtung „forward“ wenn Fahrt in Kantenrichtung hineinführt
                q = P[k] if din[k] else P[k - 1]
                nb_ = place_near(*q, kinds=('town', 'village', 'hamlet'))
                if nb_ != p[1]: continue
                if any(c_[2] == p[1] and math.hypot(c_[0] - q[0], c_[1] - q[1]) < 150 for c_ in cl): continue
                cl.append([round(q[0]), round(q[1]), p[1], 'forward' if din[k] else 'backward'])
# Bergwertungen: Anstiege je Kante in beiden Richtungen (mind. 60 Hm, 600 m, 3 %)
climbs = []
for e in EDGES:
    for rev in (False, True):
        P = e['P'][::-1] if rev else e['P']; h = e['H'][::-1] if rev else e['H']; n = len(P)
        hs = ndimage.gaussian_filter1d(h, 10, mode='nearest')
        lo_ = 0
        for i in range(1, n):
            if hs[i] < hs[lo_] - 0.5 and i - lo_ < 3: lo_ = i
            if hs[i] < hs[lo_]: lo_ = i
        a = int(np.argmin(hs[:max(2, n // 1)])) if False else None
        # größter Anstieg: Minimum vor Maximum
        best = (0, 0, 0); mn = 0
        for i in range(n):
            if hs[i] < hs[mn]: mn = i
            if hs[i] - hs[mn] > best[0]: best = (hs[i] - hs[mn], mn, i)
        hm_, a, b = best
        L = (b - a) * STEP
        if hm_ < 60 or L < 600 or hm_ / L < 0.03: continue
        a_ = place_near(*P[a], kinds=('town', 'village', 'hamlet')); b_ = place_near(*P[b], kinds=('town', 'village', 'hamlet'))
        nm = (b_ if a_ == b_ else a_ + ' – ' + b_)
        climbs.append({'name': nm, 'hm': round(float(hm_)), 'len': round(L), 'p': [[round(P[q][0], 1), round(P[q][1], 1), round(float(h[q]) - Y0, 1)] for q in range(a, b + 1, 2)]})
        print('Bergwertung', nm, round(L), 'm', round(float(hm_)), 'hm', round(float(hm_) / L * 100, 1), '%')
res = {'res': [rx0, rz0, RC, rw, rh, base64.b64encode(bits).decode()], 'forest': [rx0, rz0, RC, rw, rh, base64.b64encode(fbits).decode()], 'cl': cl, 'climbs': climbs}
json.dump(res, open(os.path.join(OUT, 'res.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print('Ortstafeln', len(cl), sorted(set(c[2] for c in cl)))

# ---------------- Sandstein (für Felsformationen), Elbe, Bahn, Campingplätze ----------------
INB2 = lambda x, z, m=0: BX[0] - 3000 - m < x < BX[1] + 3000 + m and BX[2] - 3000 - m < z < BX[3] + 3000 + m
NEAR2 = lambda P, d=2500: any(GTREE.query(q)[0] < d for q in P[::4] + [P[-1]])
rk = {'cliff': [], 'bare': [], 'peak': []}
for o in W.values():
    t = o[2]; P = [xy(*q) for q in o[3]]
    if not P or not NEAR2(P): continue
    if t.get('natural') == 'cliff' and len(P) > 1: rk['cliff'].append([round(v) for q in simp(P, 4.0) for v in q])
    elif t.get('natural') in ('bare_rock', 'rock', 'stone') and len(P) > 3: rk['bare'].append([round(v) for q in simp(P, 4.0) for v in q])
for o in NODES:
    t = o[4]
    if t.get('natural') in ('peak', 'rock', 'stone') or t.get('climbing') or t.get('sport') == 'climbing':
        x, z = xy(o[2], o[3])
        if INB2(x, z): rk['peak'].append([t.get('name', ''), round(x, 1), round(z, 1), round(float(demxz(x, z)) - Y0, 1), t.get('natural', '')])
net['rocks'] = rk
net['elbe'] = [round(v, 1) for q in simp(ELBE, 5.0) for v in q]
rails = []
for o in W.values():
    t = o[2]
    if t.get('railway') in ('rail', 'light_rail', 'narrow_gauge') and t.get('tunnel') != 'yes':
        P = [xy(*q) for q in o[3]]
        if any(INB2(x, z) for x, z in P): rails.append([1 if t.get('bridge') == 'yes' else 0] + [round(v, 1) for q in simp(P, 3.0) for v in q])
net['rails'] = rails
camp = []
for o in list(W.values()) + NODES:
    t = o[2] if o[0] == 'w' else o[4]
    if t.get('tourism') in ('camp_site', 'caravan_site'):
        if o[0] == 'w': P = [xy(*q) for q in o[3]]; x = sum(p[0] for p in P) / len(P); z = sum(p[1] for p in P) / len(P)
        else: x, z = xy(o[2], o[3]); P = []
        if INB2(x, z): camp.append({'name': t.get('name', ''), 'x': round(x), 'z': round(z), 'poly': [round(v, 1) for q in P for v in q]})
net['camp'] = camp
print('Sandstein: Kanten', len(rk['cliff']), 'Flächen', len(rk['bare']), 'Punkte', len(rk['peak']), '| Bahn', len(rails), '| Camping', [c['name'] for c in camp])
json.dump(net, open(os.path.join(OUT, 'net.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print('net.json', os.path.getsize(os.path.join(OUT, 'net.json')) // 1024, 'KB')
# ---------------- Landbedeckung 10 m (Spielklassen) ----------------
# 0 Wiese, 1 Wald, 3 Acker, 4 bebaut, 5 Wasser, 6 Fels, 7 Gebüsch, 8 Schnee, 9 Geröll, 10 Bergwiese (hoch)
LC0x, LC0z, LCc = -9000, -4000, 10
LCw, LCh = 1900, 1150
lxs = LC0x + (np.arange(LCw) + 0.5) * LCc; lzs = LC0z + (np.arange(LCh) + 0.5) * LCc
LX, LZ = np.meshgrid(lxs, lzs); la3, lo3 = ll(LX, LZ)
wc = wc_at(la3, lo3)
lc = np.zeros(wc.shape, np.uint8)
lc[wc == 10] = 1; lc[wc == 20] = 7; lc[wc == 40] = 3; lc[wc == 50] = 4; lc[wc == 60] = 0; lc[wc == 70] = 8; lc[wc == 80] = 5; lc[wc == 90] = 0
hl = demxz(LX, LZ)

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
S2 = {'VS': (tifffile.TiffFile(os.path.join(SRC, 's2_VS.tif')), 399960.0)}
SUN_EL, SUN_AZ = 52.4, 159.6   # 12.08.2025 10:17 UTC
def sat_grid(x0, z0, cell, w, h_, level):
    xs_ = x0 + (np.arange(w) + 0.5) * cell; zs_ = z0 + (np.arange(h_) + 0.5) * cell; XX, ZZ = np.meshgrid(xs_, zs_)
    la, lo = ll(XX, ZZ); E, N = tr.transform(lo, la); s = 10.0 * (2 ** level)
    out = np.zeros(XX.shape + (3,), np.float32)
    for key in ('VS',):
        T, e0 = S2[key]; m = E >= e0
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
        'runde': {'km': round(sum(EDGES[k]['L'] for k, _ in net['loop']) / 1000, 1), 'up': round(sum(float(np.clip(np.diff(EDGES[k]['H'] if d == 0 else EDGES[k]['H'][::-1]), 0, None).sum()) for k, d in net['loop'])), 'start': list(nodes[EDGES[net['loop'][0][0]]['a' if net['loop'][0][1] == 0 else 'b']][:2])},
        'netz_km': round(sum(e['L'] for e in EDGES) / 1000, 1)}
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'), ensure_ascii=False)
print('fertig', meta['runde'], 'Netz', meta['netz_km'], 'km')
