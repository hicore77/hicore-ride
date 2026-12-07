"""Version Dörfer (Heiko 07.12.2026: Dolomiten-Orte wie in echt, Gärten und was ringsherum steht):
Ergänzungen zu dolo/osm_obj.json, die build_gpu.py beim Bauen in DLDATA.ZGOBJ einmischt:
  - Wegkreuze und Bildstöcke (capitelli) der Regione del Veneto, WFS rv:capitelli_croci_isolate_v2 (IODL 2.0),
    man_ty 020601 = croce isolata -> 'kreuz', 0206 = capitello/tabernacolo -> 'bildstock'.
    Doppelte (unter 8 m untereinander oder unter 15 m zu einem OSM-Punkt gleicher Art) fallen weg.
  - Gartenzäune nach Regel (OSM hat im Gebiet nur gut 150 Zäune): Holzzaun (Typ 1) um einen Teil der Wohnhäuser in Dörfern,
    Garten = gedrehtes Rechteck des Hauses + 5 m, ohne Straßen (halbe Breite + 1,6 m) und fremde Häuser, Nachbargärten vereinigt,
    Tor an der Stelle zur nächsten Straße; gezogen wird nur die Straßenseite (Vorgartenzaun, --ring = ganzer Garten). Ausgabe als 'fg' (Zaunlinien wie 'fn').
Holen der Kreuze in der Higgsfield-Sandbox:
  https://idt2-geoserver.regione.veneto.it/geoserver/wfs?service=WFS&version=1.1.0&request=GetFeature&typeName=rv:capitelli_croci_isolate_v2
  &outputFormat=application/json&srsName=EPSG:4326&bbox=2990700,5140500,3019300,5162900,EPSG:6876
  umgerechnet in Spielkoordinaten [x, z, man_ty] (cap.json, 407 Punkte nach Entdoppeln gleicher Koordinaten).
Aufruf: python3 dolo_doerfer.py /pfad/cap.json  -> quelle/dolo/doerfer.json
Braucht shapely."""
import json, math, sys, os, base64, struct, random
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union
from shapely.strtree import STRtree

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dolo')
cap = json.load(open(sys.argv[1]))
obj = json.load(open(os.path.join(D, 'osm_obj.json')))

# ---- Wegkreuze / Bildstöcke ----
add = {'kreuz': [], 'bildstock': []}
for x, z, ty in cap:
    k = 'kreuz' if ty == '020601' else 'bildstock'
    if any(math.hypot(x - q[0], z - q[1]) < 8 for kk in add for q in add[kk]): continue
    if any(math.hypot(x - q[0], z - q[1]) < 15 for q in obj['p'].get(k, [])): continue
    add[k].append([round(x, 1), round(z, 1)])
print('kreuz', len(add['kreuz']), 'bildstock', len(add['bildstock']), '(OSM:', len(obj['p'].get('kreuz', [])), len(obj['p'].get('bildstock', [])), ')')

# ---- Gebäude (bld.b64, Format siehe dolo_orte.py) ----
b = base64.b64decode(open(os.path.join(D, 'bld.b64')).read().strip()); a = struct.unpack('<%dh' % (len(b) // 2), b); i = 0; B = []
while i < len(a):
    n, k, hd, x, z = a[i:i + 5]; P = [(x, z)]; qx, qz = round(x * 4), round(z * 4); i += 5
    for j in range(1, n): qx += a[i]; qz += a[i + 1]; i += 2; P.append((qx / 4, qz / 4))
    p = Polygon(P)
    if not p.is_valid: p = p.buffer(0)
    if p.is_empty or p.area < 4: continue
    B.append((k & 15, (k >> 4) & 31, p))
print('gebaeude', len(B))
tB0 = STRtree([p for _, _, p in B])
for k in add:   # Punkte in einem Gebäude (z. B. Capitello = Kapelle, schon als Gebäude da) fallen weg
    add[k] = [q for q in add[k] if not any(B[j][2].buffer(1.0).contains(Point(q)) for j in tB0.query(Point(q).buffer(1.0)))]
print('ohne Punkte in Gebaeuden: kreuz', len(add['kreuz']), 'bildstock', len(add['bildstock']))

# ---- Straßen: Hauptnetz (net.json) + Nebenstraßen (side.bin, ohne Wege/Pfade c 8/9) ----
net = json.load(open(os.path.join(D, 'net.json'))); R = []
for e in net['edges']:
    raw = base64.b64decode(e[5]); v = struct.unpack('<%dh' % (len(raw) // 2), raw); x, z = (e[7] or 0), (e[8] or 0); L = []
    for q in range(0, len(v), 3): x += v[q]; z += v[q + 1]; L.append((x / 4, z / 4))
    if len(L) > 1: R.append(LineString(L).buffer(e[6] / 2 + 1.6, cap_style=2))
sb = open(os.path.join(D, 'side.bin'), 'rb').read(); N = struct.unpack_from('<I', sb, 0)[0]; o = 4
for r in range(N):
    c, w, sf, fl, n = struct.unpack_from('<BBBBH', sb, o); o += 6; x = z = 0; L = []
    for q in range(n): dx, dz = struct.unpack_from('<hh', sb, o); o += 4; x += dx; z += dz; L.append((x / 2, z / 2))
    if fl & 16 or n < 2 or c in (8, 9): continue
    ww = max(2.4, min(9, w / 10 * (0.85 if c >= 7 else 0.9)))
    R.append(LineString(L).buffer(ww / 2 + 1.6, cap_style=2))
print('strassen', len(R))
tR = STRtree(R)

# ---- Gärten ----
HOUSE = {20, 22, 23}          # D_LAD, D_CORT, D_CHALET
BAS = (5872.5, -5270.5)
cen = [p.centroid for _, _, p in B]; tB = STRtree([p for _, _, p in B]); tC = STRtree(cen)
G = []; gates = []; RU = []
for idx, (k, hc, p) in enumerate(B):
    if hc not in HOUSE or not (50 <= p.area <= 600): continue
    c = cen[idx]
    if math.dist((c.x, c.y), BAS) < 600: continue                       # Cortina-Zentrum: Gehwege/Plätze statt Gärten
    if len(tC.query(c.buffer(80))) < 6: continue                         # nur in Dörfern (mindestens 6 Gebäude im Umkreis 80 m)
    rnd = random.Random(int(c.x * 7 + c.y * 13));
    if rnd.random() > 0.6: continue
    g = p.minimum_rotated_rectangle.buffer(5, join_style=2)
    near = [R[j] for j in tR.query(g)]
    if near: g = g.difference(unary_union(near))
    oth = [B[j][2] for j in tB.query(g) if j != idx]
    if oth: g = g.difference(unary_union([q.buffer(1.5, join_style=2) for q in oth]))
    if g.is_empty: continue
    if g.geom_type != 'Polygon': g = max(g.geoms, key=lambda q: q.area if q.intersects(p) else q.area * 0.01)
    if not g.intersects(p) or g.area < p.area * 1.6: continue
    G.append(g)
    if near:
        rr = unary_union(near); pa, pb = None, None
        from shapely.ops import nearest_points
        pa, pb = nearest_points(g.exterior, rr.boundary); gates.append(pa); RU.extend(near)
print('gaerten', len(G))
U = unary_union(G)
cid = set()
for g in G: cid.update(int(j) for j in tB.query(g.buffer(2)))
cut = unary_union([B[j][2].buffer(1.0, join_style=2) for j in cid] + [gp.buffer(1.8) for gp in gates])
lines = U.boundary.difference(cut)
if '--ring' not in sys.argv:   # nur die Straßenseite (Vorgartenzaun), wie im Ort meist zu sehen; ganze Gartenringe wären ca. 160 km Zaun
    ids = {id(r): r for r in RU}; lines = lines.intersection(unary_union(list(ids.values())).buffer(1.2))
FG = []; tot = 0
for L in (lines.geoms if hasattr(lines, 'geoms') else [lines]):
    if L.length < 3: continue
    L = L.simplify(0.3); co = []
    for x, z in L.coords: co += [round(x, 1), round(z, 1)]
    FG.append([1, co]); tot += L.length
print('zaunlinien', len(FG), 'laenge km', round(tot / 1000, 1))
s = json.dumps({'p': add, 'fg': FG, 'src': 'Regione del Veneto capitelli_croci_isolate_v2 (IODL 2.0); Gartenzäune nach Regel'}, separators=(',', ':'))
open(os.path.join(D, 'doerfer.json'), 'w').write(s); print('bytes', len(s))
