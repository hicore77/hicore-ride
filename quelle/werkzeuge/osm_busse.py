"""0.164.0 Linienbusse: Buslinien (OSM route=bus, Netze ZVON/VVO) für Zittau + Dreiländereck -> quelle/bus/bus.json (window.BUSL in zittau.js).
Läuft in der Higgsfield-Sandbox (Overpass ist aus der Cloud gesperrt):   python3 osm_busse.py holen   (rel.json, ca. 58 MB)
                                                                          python3 osm_busse.py         (bus.json)
Format je Linie: r = Liniennummer, t = Ziel (OSM to), c = 1 roter Regionalbus (DB Regio Bus Ost / RBO / OVO / RVSOE), sonst 0,
p = Punkte [x0,z0, dx,dz, ...] in m (Douglas-Peucker 3,5 m, höchstens 150 m Abstand), h = Halte [x,z (auf der Linie), px,pz (Bahnsteig, falls bekannt)].
Projektion wie Zittau (lat0 50,85 / lon0 14,74, x = Ost, z = Süd). Lizenz: ODbL (OpenStreetMap-Mitwirkende)."""
import json, math, collections, gzip, sys, time, urllib.request, urllib.parse
lat0, lon0 = 50.85, 14.74; K = 111320 * math.cos(lat0 * math.pi / 180)
f = lambda la, lo: ((lo - lon0) * K, (lat0 - la) * 111320)
BB = '50.75,14.28,51.27,15.06'
if len(sys.argv) > 1 and sys.argv[1] == 'holen':
    Q = '[out:json][timeout:170];rel[type=route][route=bus](%s);out geom;' % BB
    for i in range(6):
        for h in ['overpass-api.de', 'overpass.private.coffee', 'overpass.kumi.systems']:
            try:
                d = urllib.request.urlopen(urllib.request.Request('https://%s/api/interpreter' % h, urllib.parse.urlencode({'data': Q}).encode(), {'User-Agent': 'hicore-ride (game map tool)'}), timeout=175).read()
                open('rel.json', 'wb').write(d); print('ok', h, len(d)); sys.exit(0)
            except Exception as ex: print('wiederholen', h, ex)
        time.sleep(8)
    sys.exit('Overpass nicht erreichbar')

d = json.load(open('rel.json'))
R = [e for e in d['elements'] if e['type'] == 'relation']
NETOK = ('ZVON', 'VVO', 'Verkehrsverbund Oberelbe', 'ZVON;VVO')

def chain(ws):
    P = []
    for w in ws:
        g = [f(p['lat'], p['lon']) for p in w['geometry'] if p]
        if len(g) < 2: continue
        if not P: P = g[:]; continue
        a, b = P[0], P[-1]
        ds = [math.dist(b, g[0]), math.dist(b, g[-1]), math.dist(a, g[0]), math.dist(a, g[-1])]
        k = ds.index(min(ds))
        if len(P) == len(ws[0]['geometry']) and k >= 2: P = P[::-1]; k -= 2   # erste Kante falsch herum
        if min(ds) > 60: return None
        if k == 0: P += g[1:]
        elif k == 1: P += g[::-1][1:]
        else: return None
    return P

def dp(P, eps):
    if len(P) < 3: return P
    st = [(0, len(P) - 1)]; keep = {0, len(P) - 1}
    while st:
        i, j = st.pop(); a, b = P[i], P[j]; dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1e-9; bi = -1; bd = eps
        for k in range(i + 1, j):
            dd = abs((P[k][0] - a[0]) * dz - (P[k][1] - a[1]) * dx) / l
            if dd > bd: bd = dd; bi = k
        if bi >= 0: keep.add(bi); st += [(i, bi), (bi, j)]
    return [P[k] for k in sorted(keep)]

def dp2(P, eps):   # Ringlinien (Anfang = Ende) am fernsten Punkt teilen
    m = max(range(len(P)), key=lambda k: math.dist(P[0], P[k]))
    if m <= 0 or m >= len(P) - 1: return dp(P, eps)
    return dp(P[:m + 1], eps)[:-1] + dp(P[m:], eps)

X0 = (14.28 - lon0) * K; X1 = (15.06 - lon0) * K; Z0 = (lat0 - 51.27) * 111320; Z1 = (lat0 - 50.75) * 111320
out = []; seen = {}
for r in R:
    t = r['tags']; net = t.get('network', '')
    if net not in NETOK and 'ZVON' not in net: continue   # tschechische Netze und Fernbusse nicht
    ws = [m for m in r['members'] if m['type'] == 'way' and m['role'] in ('', 'forward', 'backward') and 'geometry' in m]
    P = chain(ws) if ws else None
    if not P: continue
    if sum(1 for p in P if X0 < p[0] < X1 and Z0 < p[1] < Z1) / len(P) < 0.3: continue
    cum = [0]
    for a, b in zip(P, P[1:]): cum.append(cum[-1] + math.dist(a, b))
    S = []
    for m in r['members']:
        if m['type'] != 'node' or 'lat' not in m or not (m['role'].startswith('stop') or m['role'].startswith('platform')): continue
        p = f(m['lat'], m['lon']); best = (1e9, 0)
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]; dx, dz = b[0] - a[0], b[1] - a[1]; ll = dx * dx + dz * dz or 1e-9; u = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / ll))
            dd = math.dist((a[0] + dx * u, a[1] + dz * u), p)
            if dd < best[0]: best = (dd, cum[i] + u * math.sqrt(ll))
        if best[0] < 30: S.append((best[1], m['role'][:4], p))
    S.sort(); H = []
    for s, ro, p in S:   # Haltepunkt (stop) und Bahnsteig (platform) innerhalb 45 m = ein Halt
        if H and s - H[-1]['s'] < 45:
            if ro == 'plat': H[-1]['pl'] = p
            if ro == 'stop': H[-1]['s'] = s
            continue
        H.append({'s': s, 'pl': p if ro == 'plat' else None})
    def at(sv):
        for i in range(len(P) - 1):
            if cum[i + 1] >= sv: u = (sv - cum[i]) / max(1e-9, cum[i + 1] - cum[i]); return (round(P[i][0] + (P[i + 1][0] - P[i][0]) * u), round(P[i][1] + (P[i + 1][1] - P[i][1]) * u))
        return (round(P[-1][0]), round(P[-1][1]))
    Q = dp2(P, 3.5); Rr = [Q[0]]
    for a, b in zip(Q, Q[1:]):
        n = int(math.dist(a, b) // 150)
        for k in range(1, n + 1): Rr.append((a[0] + (b[0] - a[0]) * k / (n + 1), a[1] + (b[1] - a[1]) * k / (n + 1)))
        Rr.append(b)
    Rr = [(round(x), round(z)) for x, z in Rr]
    key = (t.get('ref', ''), Rr[0], Rr[-1], len(Rr) // 10)
    if key in seen: continue
    seen[key] = 1
    fl = [Rr[0][0], Rr[0][1]]
    for a, b in zip(Rr, Rr[1:]): fl += [b[0] - a[0], b[1] - a[1]]
    op = t.get('operator', '')
    red = 1 if any(k in op for k in ('Deutsche Bahn', 'Regionalbus Oberlausitz', 'Omnibusverkehr Oberlausitz', 'Regionalverkehr Sächsische')) else 0
    out.append({'r': t.get('ref', ''), 't': t.get('to', ''), 'c': red, 'p': fl,
                'h': [list(at(h['s'])) + ([round(h['pl'][0]), round(h['pl'][1])] if h['pl'] else []) for h in H]})
js = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
open('bus.json', 'w').write(js)
print(len(out), 'Linien', len(js) // 1024, 'KB', len(gzip.compress(js.encode())) // 1024, 'KB gz', sum(len(o['p']) // 2 for o in out), 'Punkte')
