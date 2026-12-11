#!/usr/bin/env python3
"""0.211.0 Dreiländereck Teil 4 (Heiko 09.12.: Region wie Zittau füllen): Parkplätze, Laternen, Haltestellen, Bänke/Papierkörbe,
Tankstellen, Zäune/Mauern/Leitplanken und Hecken aus OpenStreetMap für Region Nord (außerhalb des Zittau-Rechtecks, dort gilt zg2/osm_obj.json).
Overpass ist aus der Claude-Cloud gesperrt → in der Higgsfield-Sandbox laufen lassen:
   python3 region_objekte.py holen    -> robj_roh.json (Overpass, out geom)
   python3 region_objekte.py packen   -> robj.json + robj.png (gzip als Graustufen-PNG für den Rückweg, 4 Byte Länge + gzip)
Ergebnis nach quelle/regionen/nord/objekte.json (build_gpu.py: window.RGOBJ). Format wie ZGOBJ (p Punkte je Art, a Flächen, l Linien) plus
fn = Zäune für gtFenceGen [Typ, x0,z0,x1,z1,…] (0 Maschendraht, 1 Holz, 2 Mauer, 3 Stützmauer, 4 Leitplanke) und
fuel = Tankstellen wie ZG_FUEL [cx,cz,Länge,Breite,Winkel,Farbe,Dach 0/1] (Farbe ohne Marken: b blau, g grün, r rot, w neutral).
Lizenz ODbL (Quelle im Spiel genannt)."""
import json, math, gzip, sys, time, collections, urllib.request, urllib.parse
BB = '50.795,14.28,51.27,15.06'
lat0, lon0 = 50.85, 14.74; K = 111320 * math.cos(lat0 * math.pi / 180)
def xy(la, lo): return [round((lo - lon0) * K, 1), round(-(la - lat0) * 111320, 1)]
X0, Z0, X1, Z1 = -8568, -12781, 5248, 6028
inz = lambda x, z: X0 <= x <= X1 and Z0 <= z <= Z1
HOSTS = ['overpass-api.de', 'overpass.private.coffee', 'maps.mail.ru/osm/tools/overpass']
UA = {'User-Agent': 'hicore-ride (game map tool)', 'Accept': 'application/json'}
QN = '[out:json][timeout:300];( node({b})[highway~"^(street_lamp|bus_stop)$"]; node({b})[amenity~"^(bench|waste_basket|shelter|fuel)$"]; node({b})[public_transport=platform][bus=yes]; ); out;'
QW = '[out:json][timeout:300];( way({b})[amenity~"^(parking|fuel|shelter)$"]; way({b})[building=roof]; way({b})[barrier~"^(fence|wall|city_wall|retaining_wall|guard_rail|hedge)$"]; ); out geom;'
def teile():   # Ausschnitt in 3 x 3 Teile, Overpass bricht große Abfragen mit 502/504 ab
    s, w, n, e = map(float, BB.split(','))
    for i in range(3):
        for j in range(3):
            yield '%.4f,%.4f,%.4f,%.4f' % (s + (n - s) * i / 3, w + (e - w) * j / 3, s + (n - s) * (i + 1) / 3, w + (e - w) * (j + 1) / 3)
def frage(q):
    for i in range(8):
        for h in HOSTS:
            try: return json.load(urllib.request.urlopen(urllib.request.Request('https://%s/api/interpreter' % h, urllib.parse.urlencode({'data': q}).encode(), UA), timeout=400))
            except Exception as ex: print('wiederholen', h, ex, flush=True)
        time.sleep(20)
    sys.exit('Overpass nicht erreichbar')
if sys.argv[1] == 'holen':
    E = {}
    import os
    for ti, b in enumerate(teile()):   # je Teil zwischenspeichern (Sandbox-Hintergrundjobs enden nach 15 min, dann einfach neu starten)
        fn = 'robj_teil%d.json' % ti
        if not os.path.exists(fn):
            T = []
            for q in (QN, QW): T += frage(q.replace('{b}', b))['elements']
            open(fn, 'w').write(json.dumps(T))
        for e in json.load(open(fn)): E[(e['type'], e['id'])] = e
        print(b, len(E), flush=True)
    open('robj_roh.json', 'w').write(json.dumps({'elements': list(E.values())})); print(len(E)); sys.exit()
if sys.argv[1] == 'fertig':   # lokal: robj.png (aus der Sandbox) -> quelle/regionen/nord/objekte.json, Abgleich mit Zittauer Daten
    import os, re
    from PIL import Image
    bb = Image.open(sys.argv[2]).tobytes(); n = int.from_bytes(bb[:4], 'big'); o = json.loads(gzip.decompress(bb[4:4 + n]))
    Q = os.path.dirname(os.path.abspath(__file__)) + '/../'
    zf = json.loads(re.search(r'const ZG_FUEL=(\[.*?\]);', open(Q + 'gpu/src.html').read()).group(1))
    n0 = len(o['fuel']); o['fuel'] = [f for f in o['fuel'] if all(math.hypot(f[0] - g[0], f[1] - g[1]) > 45 for g in zf)]   # Tankstellen aus tankstellen.py nicht doppelt
    OBX = (-8800, -12990, 5460, 6180)   # Zäune der Zittauer Kacheln (kacheln.py OB-Ausschnitt)
    def inob(f):
        xs = f[1::2]; zs = f[2::2]; mx = sum(xs) / len(xs); mz = sum(zs) / len(zs); return OBX[0] <= mx <= OBX[2] and OBX[1] <= mz <= OBX[3]
    nf0 = len(o['fn']); o['fn'] = [[f[0]] + [round(v * 2) / 2 for v in f[1:]] for f in o['fn'] if not inob(f)]
    H = []   # Haltestelle: bus_stop-Punkt und platform-Punkt derselben Kante zusammenfassen (20 m), Name behalten
    for q in sorted(o['p'].get('haltestelle', []), key=lambda q: -len(q)):
        if all(math.hypot(q[0] - h[0], q[1] - h[1]) > 20 for h in H): H.append(q)
    nh0 = len(o['p'].get('haltestelle', [])); o['p']['haltestelle'] = H; print('Haltestellen', nh0, '->', len(H))
    o['l'] = [[l[0], [round(v * 2) / 2 for v in l[1]]] for l in o['l']]
    o['a'] = [[a[0], [round(v * 2) / 2 for v in a[1]]] + a[2:] for a in o['a']]
    s = json.dumps(o, separators=(',', ':'), ensure_ascii=False).replace('.0,', ',').replace('.0]', ']')
    open(Q + 'regionen/nord/objekte.json', 'w').write(s)
    print('Tankstellen', n0, '->', len(o['fuel']), 'Zaeune', nf0, '->', len(o['fn']), {k: len(v) for k, v in o['p'].items()}, 'Flaechen', len(o['a']), 'Hecken', len(o['l']), 'Bytes', len(s)); sys.exit()
d = json.load(open('robj_roh.json'))
def farbe(n, b):
    s = ((n or '') + ' ' + (b or '')).lower()
    if 'aral' in s: return 'b'
    if 'bp' in s.split() or s.startswith('bp'): return 'g'
    if any(k in s for k in ('esso', 'orlen', 'eurooil', 'euroil', 'robin')): return 'r'
    if any(k in s for k in ('mol', 'slovnaft', 'benzina', 'papoil')): return 'g'
    return 'w'
def obb(pts):   # kleinstes gedrehtes Rechteck (Winkel in 2°-Schritten)
    best = None
    for k in range(90):
        a = k * math.pi / 180 * 2; c, s = math.cos(a), math.sin(a)
        us = [x * c + z * s for x, z in pts]; vs = [-x * s + z * c for x, z in pts]
        A = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or A < best[0]:
            u0, v0 = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
            best = (A, u0 * c - v0 * s, u0 * s + v0 * c, max(us) - min(us), max(vs) - min(vs), a)
    return best
P = collections.defaultdict(list); A = []; L = []; FN = []; FU = []; ROOF = []; c = collections.Counter()
TY = {'fence': None, 'wall': 2, 'city_wall': 2, 'retaining_wall': 3, 'guard_rail': 4}
for e in d['elements']:
    t = e.get('tags', {}); ty = e['type']
    if ty == 'node':
        x, z = xy(e['lat'], e['lon'])
        if inz(x, z): continue
        hw, am = t.get('highway'), t.get('amenity')
        if hw == 'street_lamp': P['laterne'].append([x, z]); c['laterne'] += 1
        elif hw == 'bus_stop' or (t.get('public_transport') == 'platform' and t.get('bus') == 'yes'):
            P['haltestelle'].append([x, z] + ([t['name']] if t.get('name') else [])); c['haltestelle'] += 1
        elif am in ('bench', 'waste_basket', 'shelter'):
            k = {'bench': 'bench', 'waste_basket': 'waste', 'shelter': 'shelter'}[am]; P[k].append([x, z]); c[k] += 1
        elif am == 'fuel': FU.append([x, z, t.get('name', ''), t.get('brand', '')])
        continue
    g = [xy(p['lat'], p['lon']) for p in e.get('geometry', []) if p]
    if len(g) < 2: continue
    mx = sum(p[0] for p in g) / len(g); mz = sum(p[1] for p in g) / len(g)
    if inz(mx, mz): continue
    fl = [v for p in g for v in p]; b = t.get('barrier'); am = t.get('amenity')
    if t.get('building') == 'roof': ROOF.append((mx, mz, g)); continue
    if b in TY:
        ft = t.get('fence_type', '')
        tyn = TY[b] if TY[b] is not None else (0 if ft in ('chain_link', 'metal', 'wire', 'mesh', 'railing', 'metal_bars') else 1)
        FN.append([tyn] + fl); c['zaun%d' % tyn] += 1; continue
    if b == 'hedge': L.append(['hedge', fl]); c['hecke'] += 1; continue
    if am == 'parking':
        if g[0] != g[-1] or len(g) < 4: continue
        a = ['parking', fl, t.get('name', ''), t.get('surface', ''), t.get('parking', '')]
        while len(a) > 2 and a[-1] == '': a.pop()
        A.append(a); c['parkplatz'] += 1
    elif am == 'shelter' and g[0] == g[-1]: A.append(['shelter', fl]); c['shelter_a'] += 1
    elif am == 'fuel': FU.append([mx, mz, t.get('name', ''), t.get('brand', '')])
# Tankstellen: doppelte (Punkt + Fläche) zusammenfassen, Dach (building=roof) bis 45 m
st = []
for f in FU:
    for s in st:
        if math.hypot(f[0] - s[0], f[1] - s[1]) < 40:
            if not s[3] and f[3]: s[2], s[3] = f[2], f[3]
            break
    else: st.append(list(f))
fuel = []; used = set()
for x, z, n, br in st:
    if any(k in (n or '').lower() for k in ('palivov', 'brennstoff', 'směnárna')): continue
    bi, bd = -1, 45
    for i, (rx, rz, g) in enumerate(ROOF):
        if i in used: continue
        dd = math.hypot(rx - x, rz - z)
        if dd < bd: bi, bd = i, dd
    if bi >= 0:
        used.add(bi); o = obb(ROOF[bi][2])
        L_, W_, a_ = o[3], o[4], o[5]
        if W_ > L_: L_, W_, a_ = W_, L_, a_ + math.pi / 2   # Länge entlang Winkel wie tankstellen.py
        a_ = math.atan2(math.sin(a_), math.cos(a_))
        if 30 < o[0] < 1500: fuel.append([round(o[1], 1), round(o[2], 1), round(L_, 1), round(W_, 1), round(a_, 3), farbe(n, br), 1]); c['tank_dach'] += 1; continue
    fuel.append([round(x, 1), round(z, 1), 14, 9, 0, farbe(n, br), 0]); c['tank'] += 1
out = {'p': P, 'a': A, 'l': L, 'fn': FN, 'fuel': fuel, 'src': 'OpenStreetMap (ODbL) ' + time.strftime('%Y-%m-%d') + ' Region Nord'}
s = json.dumps(out, separators=(',', ':'), ensure_ascii=False).encode(); open('robj.json', 'wb').write(s)
print(dict(c), len(s))
from PIL import Image
zz = gzip.compress(s, 9); bb = len(zz).to_bytes(4, 'big') + zz; w = 512; h = math.ceil(len(bb) / w); bb += bytes(w * h - len(bb))
Image.frombytes('L', (w, h), bb).save('robj.png'); print('png', len(zz), w, h)
