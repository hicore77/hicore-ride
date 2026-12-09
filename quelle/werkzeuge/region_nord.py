#!/usr/bin/env python3
# 0.148.0 Region Nord (Löbau, Görlitz, Bautzen und alles dazwischen; Heiko 08.12.2026): Daten fürs Spiel in Zittau-Koordinaten.
# Projektion wie Zittau (lat0 50.85 / lon0 14.74, x = Ost, z = Süd, Meter, y = Höhe über NN - 300).
# Aufruf: python3 region_nord.py dem HGT_DIR | lc WORLDCOVER_DIR | ...   Ausgabe nach quelle/regionen/nord/
import sys, os, math, gzip, json, struct, numpy as np
LAT0, LON0, Y0 = 50.85, 14.74, 300.0
KX = 111320 * math.cos(math.radians(LAT0)); KZ = 111320
BB = (50.795, 14.28, 51.27, 15.06)             # s, w, n, e (Rechteck ohne das Zittau-Rechteck ZREG)
def xz(lon, lat): return ((lon - LON0) * KX, (LAT0 - lat) * KZ)
def ll(x, z): return (LON0 + x / KX, LAT0 - z / KZ)
X0, Z0, X1, Z1 = -32400, -46800, 22600, 6100   # Rechteck der Region; innen liegt Zittau (ZREG), dort gilt weiter alles aus Zittau
OD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'regionen', 'nord'); os.makedirs(OD, exist_ok=True)
# Zittau-Rechteck (Straßennetz zg_net.json reg) und Höhenmodell: dort gilt weiter alles aus Zittau
ZREG = (-8568, -12781, 5248, 6028); ZDEM = (-10393, -14506, -10393 + 840 * 25, -14506 + 901 * 25)

def gauss2(a, sig):
    r = int(sig * 3); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='edge'), k, 'valid'), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='edge'), k, 'valid'), 1, a)

def dem(hd):
    # SRTM 1" Mosaik lat 50..52, lon 14..16, wie zgfull.py mit sigma 1,6 geglättet
    M = np.full((7201, 7201), np.nan)
    for la, lo in [(50, 14), (51, 14), (50, 15), (51, 15)]:
        f = os.path.join(hd, 'N%02dE%03d.hgt.gz' % (la, lo)); S = np.frombuffer(gzip.open(f).read(), '>i2').reshape(3601, 3601).astype(np.float64)
        r0 = (52 - (la + 1)) * 3600; c0 = (lo - 14) * 3600; M[r0:r0 + 3601, c0:c0 + 3601] = S
    M[M < -100] = np.nan; M = np.where(np.isnan(M), np.nanmean(M), M)
    lon_a, lat_b = ll(X0 - 2000, Z0 - 2000); lon_b, lat_a = ll(X1 + 2000, Z1 + 2000)
    r0, r1 = int((52 - lat_b) * 3600), int((52 - lat_a) * 3600) + 2; c0, c1 = int((lon_a - 14) * 3600), int((lon_b - 14) * 3600) + 2
    SUB = gauss2(M[r0:r1, c0:c1], 1.6)
    G = 25.0; nx = int((X1 - X0) / G) + 1; nz = int((Z1 - Z0) / G) + 1
    xs = X0 + np.arange(nx) * G; zs = Z0 + np.arange(nz) * G
    lon = LON0 + xs / KX; lat = LAT0 - zs / KZ
    fx = (lon - 14) * 3600 - c0; fy = (52 - lat) * 3600 - r0
    ix = np.floor(fx).astype(int); iy = np.floor(fy).astype(int); tx = fx - ix; ty = fy - iy
    A = SUB[iy][:, ix] * (1 - tx) + SUB[iy][:, ix + 1] * tx; B = SUB[iy + 1][:, ix] * (1 - tx) + SUB[iy + 1][:, ix + 1] * tx
    H = A * (1 - ty[:, None]) + B * ty[:, None]
    q = np.round((H - Y0) * 10).astype(np.int64); q = np.diff(np.concatenate([np.zeros((q.shape[0], 1), np.int64), q], axis=1), axis=1).astype('<i2')   # Zeilen-Deltas wie zg_net.json
    open(os.path.join(OD, 'dem.bin'), 'wb').write(gzip.compress(struct.pack('<4sffiii', b'RDM2', X0, Z0, int(G), nx, nz) + q.tobytes(), 9))
    np.save('/tmp/rn_dem.npy', H)
    print('dem', nx, nz, 'Höhe', round(H.min()), round(H.max()), 'Datei', os.path.getsize(os.path.join(OD, 'dem.bin')))

def lc(wd):
    # ESA WorldCover 10 m -> Klassen wie lc10.png im Spiel: 1 Baum, 2 Wiese, 3 Acker, 4 Siedlung, 5 Wasser (0 = nichts)
    import tifffile
    MAP = np.zeros(256, 'u1'); MAP[10] = 1; MAP[20] = 2; MAP[30] = 2; MAP[40] = 3; MAP[50] = 4; MAP[60] = 2; MAP[80] = 5; MAP[90] = 2; MAP[100] = 2
    C = 20.0; nx = int((X1 - X0) / C); nz = int((Z1 - Z0) / C)
    xs = X0 + (np.arange(nx) + 0.5) * C; zs = Z0 + (np.arange(nz) + 0.5) * C
    lon = LON0 + xs / KX; lat = LAT0 - zs / KZ; out = np.zeros((nz, nx), 'u1')
    for t, (la0, lo0) in {'N48E012': (48, 12), 'N51E012': (51, 12), 'N48E015': (48, 15), 'N51E015': (51, 15)}.items():
        A = tifffile.imread(os.path.join(wd, t + '.tif'))
        res = 1 / 12000; row = np.floor((la0 + 3 - lat) / res).astype(int); col = np.floor((lon - lo0) / res).astype(int)
        mr = (row >= 0) & (row < A.shape[0]); mc = (col >= 0) & (col < A.shape[1])
        if not mr.any() or not mc.any(): continue
        R = np.where(mr)[0]; Cc = np.where(mc)[0]
        sub = A[row[R]][:, col[Cc]]; out[np.ix_(R, Cc)] = MAP[sub]; del A
        print(t, len(R), len(Cc))
    open(os.path.join(OD, 'lc.bin'), 'wb').write(gzip.compress(struct.pack('<4sffiii', b'RLC1', X0, Z0, int(C), nx, nz) + out.tobytes(), 9))
    np.save('/tmp/rn_lc.npy', out)
    print('lc', nx, nz, np.bincount(out.ravel(), minlength=6), os.path.getsize(os.path.join(OD, 'lc.bin')))


# ======================= Netz (befahrbar) =======================
# Quelle Overture Maps (OSM-abgeleitet, transportation/segment), vorher mit ov_holen (siehe unten) nach /tmp/ov geladen.
ZKA = (-10400, -14500, 10600, 8000)   # Zittau-Datenrechteck (Kacheln, Landbedeckung, Nebenstraßen): Häuser/Boden dort kommen aus Zittau
FAHRK = {'trunk': 0, 'primary': 0, 'secondary': 1, 'tertiary': 2}   # Heiko 08.12. 22:41: befahrbar nur B/S/K (PL DK/DW/DP) und Ortsdurchfahrten; unclassified/residential nur gezeichnet
WDEF = {0: 7.0, 1: 6.5, 2: 5.8, 3: 4.8, 4: 5.0}
STEP = 5.0
RSTEP = 10.0   # Regionskanten alle 10 m (Landstraßen; halbiert Punkte, Raster und Speicher gegenüber 5 m)
ZQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'zg2')

def zittau_roads():
    """Zittau-Hauptnetz (Kanten mit Punkten) und Nebenstraßen als Punktwolke für den Abgleich (Raster 10 m)."""
    import base64
    d = json.load(open(os.path.join(ZQ, 'zg_net.json')))
    def dec(s, x0, z0):
        a = struct.unpack('<%dh' % (len(base64.b64decode(s)) // 2), base64.b64decode(s)); x, z, y = x0, z0, 0; o = []
        for i in range(0, len(a), 3): x += a[i]; z += a[i + 1]; y += a[i + 2]; o.append((x / 4, z / 4, y / 10))
        return o
    E = [dec(e[5], e[7], e[8]) for e in d['edges']]
    u = open(os.path.join(ZQ, 'side2.bin'), 'rb').read(); N = struct.unpack('<I', u[:4])[0]; o = 4; S = []; SFI = []   # SFI: Index in side2.bin je Eintrag von S
    for r in range(N):
        c, w, sf, fl, n = struct.unpack('<BBBBH', u[o:o + 6]); o += 6; x = z = 0; P = []
        for j in range(n):
            dx, dz = struct.unpack('<hh', u[o:o + 4]); o += 4; x += dx; z += dz; P.append((x / 2, z / 2))
        if not fl & 16: S.append((c, P)); SFI.append(r)
    G = {}
    def put(x, z, v):
        G.setdefault((int(x // 10), int(z // 10)), []).append(v)
    def dens(P, tag):
        for a, b in zip(P, P[1:]):
            L = math.dist(a[:2], b[:2]); m = max(1, int(L / 3))
            for s in range(m + 1): f = s / m; put(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, tag)
    for k, P in enumerate(E): dens(P, ('E', k))
    for k, (c, P) in enumerate(S): dens(P, ('S', k))
    zittau_roads.SFI = SFI
    return d, E, S, G

def netz(ovd='/tmp/ov'):
    import pyarrow.parquet as pq, shapely, collections
    d, ZE, ZS, ZG = zittau_roads()
    Hd = np.load('/tmp/rn_dem.npy')   # Region 25 m (vor Delta-Kodierung), Zittau-Höhen über dessen eigenes Raster
    zd = d['dem']; import base64
    raw = np.frombuffer(base64.b64decode(zd['d']), '<i2').astype(np.int64).reshape(zd['nz'], zd['nx']); ZH = np.cumsum(raw, axis=1) / 10.0
    def H(x, z):   # wie gdemH0 im Spiel (Zittau-Raster, außerhalb Region-Raster), Höhe über NN
        if ZDEM[0] <= x <= ZDEM[2] - 25 and ZDEM[1] <= z <= ZDEM[3] - 25:
            gx = (x - zd['x0']) / 25; gz = (z - zd['z0']) / 25; i = int(gx); j = int(gz); fx = gx - i; fz = gz - j
            return (ZH[j, i] * (1 - fx) + ZH[j, i + 1] * fx) * (1 - fz) + (ZH[j + 1, i] * (1 - fx) + ZH[j + 1, i + 1] * fx) * fz + Y0
        gx = min(max((x - X0) / 25, 0), Hd.shape[1] - 1.001); gz = min(max((z - Z0) / 25, 0), Hd.shape[0] - 1.001); i = int(gx); j = int(gz); fx = gx - i; fz = gz - j
        return (Hd[j, i] * (1 - fx) + Hd[j, i + 1] * fx) * (1 - fz) + (Hd[j + 1, i] * (1 - fx) + Hd[j + 1, i + 1] * fx) * fz
    def zitt_near(x, z, r=7.0, kinds=('E', 'S')):
        best = None
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for v in ZG.get((int(x // 10) + a, int(z // 10) + b), ()):
                    pass
        # genauer Abstand über die Linienstücke
        cand = set()
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                cand.update(ZG.get((int(x // 10) + a, int(z // 10) + b), ()))
        for t, k in cand:
            if t not in kinds: continue
            P = ZE[k] if t == 'E' else ZS[k][1]
            for p, q in zip(P, P[1:]):
                vx, vz = q[0] - p[0], q[1] - p[1]; L2 = vx * vx + vz * vz or 1e-9
                f = max(0, min(1, ((x - p[0]) * vx + (z - p[1]) * vz) / L2)); dd = math.hypot(p[0] + vx * f - x, p[1] + vz * f - z)
                if dd < r and (best is None or dd < best[0]): best = (dd, t, k)
        return best
    T = pq.read_table(os.path.join(ovd, 'seg.parquet'), columns=['id', 'subtype', 'class', 'subclass', 'names', 'routes', 'road_flags', 'geometry', 'sources', 'access_restrictions'])
    ways = []; drawn = []; st = collections.Counter()
    PROMO = set(json.load(open('/tmp/rn_promo.json'))) if os.path.exists('/tmp/rn_promo.json') else set()
    for r in T.to_pylist():
        if r['subtype'] != 'road': continue
        cl = r['class']; sub = r['subclass']
        g = shapely.from_wkb(r['geometry'])
        if g.geom_type != 'LineString': continue
        P = [xz(lo, la) for lo, la in g.coords]
        if not any(X0 <= x <= X1 and Z0 <= z <= Z1 for x, z in P): continue
        # Brücke/Tunnel je Stück (between = Anteil der Länge)
        cum = [0.0]
        for a, b in zip(P, P[1:]): cum.append(cum[-1] + math.dist(a, b))
        Lt = cum[-1] or 1; fl = [0] * len(P)
        for f in (r['road_flags'] or []):
            v = set(f['values'] or []); bt = f['between'] or [0, 1]
            if v & {'is_bridge', 'is_tunnel'}:
                for i in range(len(P)):
                    if bt[0] - 1e-6 <= cum[i] / Lt <= bt[1] + 1e-6: fl[i] |= (1 if 'is_bridge' in v else 2)
        ref = ''
        for rt in (r['routes'] or []):
            if rt.get('ref') and (not ref or len(rt['ref']) < len(ref)): ref = rt['ref']
        nm = (r['names'] or {}).get('primary') or ''
        osm = ''
        for s in (r['sources'] or []):
            if s.get('dataset') == 'OpenStreetMap' and s.get('record_id'): osm = s['record_id'].split('@')[0]
        ow = 0   # 0.155.0 (Heiko 09.12., Görlitz Zittauer Straße: getrennte Richtungsfahrbahnen sind Einbahnstraßen): OSM oneway über Overture access_restrictions (heading), nur Kfz allgemein
        for a_ in (r['access_restrictions'] or []):
            w_ = a_.get('when') or {}
            if a_.get('access_type') != 'denied' or not w_.get('heading') or w_.get('vehicle') or w_.get('during') or w_.get('using') or w_.get('recognized'): continue
            if w_.get('mode') and not set(w_['mode']) & {'vehicle', 'motor_vehicle', 'car'}: continue
            if a_.get('between') and (a_['between'][1] - a_['between'][0]) < 0.9: continue
            ow = 1 if w_['heading'] == 'backward' else -1
        if os.environ.get('OLD_RGOW'): ow = 0
        o = {'cl': cl, 'sub': sub, 'P': P, 'fl': fl, 'ref': ref, 'nm': nm, 'osm': osm, 'thru': cl == 'trunk', 'ow': ow}   # 0.151.0: B178 auch durch das Zittau-Rechteck (fehlte dort ganz)
        if r['id'] in PROMO and cl not in FAHRK: o['cl'] = 'tertiary'; o['promo'] = True; ways.append(o); st['fahr Anschluss ' + cl] += 1; continue   # 0.151.0 Anschluss Zittauer Randstraßen
        if cl in FAHRK and sub != 'driveway': ways.append(o); st['fahr ' + cl] += 1
        elif cl in ('motorway', 'residential', 'living_street', 'pedestrian', 'service', 'track', 'unknown', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified'):
            drawn.append(o); st['zeichnen ' + cl] += 1
    print(dict(st))
    # --- Abgleich mit Zittau: Stützpunkte, die auf einer Zittauer Straße liegen, fallen weg (dort gilt Zittau) ---
    import collections as _c
    _deg = _c.Counter()
    for e in d['edges']: _deg[e[0]] += 1; _deg[e[1]] += 1
    BN = [(n[0], n[1]) for i, n in enumerate(d['nodes']) if _deg[i] == 1 and min(n[0] - ZREG[0], ZREG[2] - n[0], n[1] - ZREG[1], ZREG[3] - n[1]) < 400]   # Enden des Zittauer Hauptnetzes: dort dürfen Regionsstraßen ins Zittau-Rechteck hinein bis ans Hauptnetz
    def dens5(o):
        P = o['P']; F = o['fl']; Q = [P[0]]; G = [F[0]]
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]; m = max(1, int(math.dist(a, b) / 5))
            for s_ in range(1, m + 1): f = s_ / m; Q.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); G.append(F[i + 1] if s_ == m else F[i] & F[i + 1])
        return dict(o, P=Q, fl=G)
    def zcut(o, r=6.0, kinds=('E', 'S')):
        if kinds == ('E',) or o.get('promo'): o = dens5(o)   # 0.151.0 Anschlussstücke: nur dort weg, wo Zittau die Straße schon hat (auch Nebenstraßen), sonst auch im Zittau-Rechteck (Grenzstraßen zickzacken über die Linie)
        P = o['P']; keep = []
        for (x, z) in P:
            inz = ZKA[0] - 400 <= x <= ZKA[2] + 400 and ZKA[1] - 400 <= z <= ZKA[3] + 400
            inreg = ZREG[0] < x < ZREG[2] and ZREG[1] < z < ZREG[3]
            if o.get('promo'): inreg = False
            if inreg and kinds == ('E',) and (o.get('thru') or min(math.hypot(x - a, z - b) for a, b in BN) < 700): inreg = False
            # 0.155.0 (Heiko 09.12.: Großhennersdorf, alte B178/K 8610 Richtung Oberseifersdorf endete an der Grenze des Zittau-Rechtecks): Haupt-/Kreisstraßen laufen
            # im 4-km-Randstreifen des Zittau-Rechtecks weiter, bis das Zittauer Hauptnetz sie übernimmt (zitt_near). Stadt Zittau ausgenommen (dort bleibt das Zittauer Netz). Alt: OLD_BAND=1
            if inreg and kinds == ('E',) and not os.environ.get('OLD_BAND') and min(x - ZREG[0], ZREG[2] - x, z - ZREG[1], ZREG[3] - z) < 4000 and not (1800 < x < 8900 and -8300 < z < -1000): inreg = False
            keep.append(not inreg and not (inz and zitt_near(x, z, r, kinds)))
        runs = []; cur = None
        for i, k in enumerate(keep):
            if k:
                if cur is None: cur = [i]
                else: cur.append(i)
            elif cur is not None: runs.append(cur); cur = None
        if cur is not None: runs.append(cur)
        out = []
        for R_ in runs:
            a, b = R_[0], R_[-1]
            # an den Schnittstellen den Zittauer Anschluss suchen: Nachbarpunkt einbeziehen, wenn er auf einer Zittauer Straße liegt
            Q = list(range(max(0, a - 1), min(len(P), b + 2)))
            out.append(dict(o, P=[P[i] for i in Q], fl=[o['fl'][i] for i in Q], ja=a > 0, jb=b < len(P) - 1))
        return out
    W2 = []
    for o in ways: W2 += zcut(o, 6.0 if (o.get('promo') or os.environ.get('OLD_BAND')) else 10.0, ('E', 'S') if o.get('promo') else ('E',))
    if not os.environ.get('OLD_BAND'):   # 0.155.0: kurze Reststücke ganz im Zittau-Rechteck (Versatz zur Zittauer Straße) weglassen
        def _len(o): return sum(math.dist(a, b) for a, b in zip(o['P'], o['P'][1:]))
        W2 = [o for o in W2 if not (all(ZREG[0] < x < ZREG[2] and ZREG[1] < z < ZREG[3] for x, z in o['P']) and (o.get('ja') or o.get('jb')) and _len(o) < 80)]
    print('befahrbar Stücke nach Zittau-Abgleich', len(W2))
    # Zittauer Nebenstraßen, die jetzt unter einer befahrbaren Regionsstraße liegen (≥ 60 % der Punkte in 8 m): im Spiel abschalten
    RG_ = {}
    for i, o in enumerate(W2):
        P = o['P']
        for a, b in zip(P, P[1:]):
            L = math.dist(a, b); m = max(1, int(L / 4))
            for s_ in range(m + 1): f = s_ / m; RG_.setdefault((int((a[0] + (b[0] - a[0]) * f) // 10), int((a[1] + (b[1] - a[1]) * f) // 10)), set()).add(i)
    def rnear(x, z, r=8.0):
        for ii in (-1, 0, 1):
            for jj in (-1, 0, 1):
                for i in RG_.get((int(x // 10) + ii, int(z // 10) + jj), ()):
                    P = W2[i]['P']
                    for p, q in zip(P, P[1:]):
                        vx, vz = q[0] - p[0], q[1] - p[1]; L2 = vx * vx + vz * vz or 1e-9
                        f = max(0, min(1, ((x - p[0]) * vx + (z - p[1]) * vz) / L2))
                        if math.hypot(p[0] + vx * f - x, p[1] + vz * f - z) < r: return True
        return False
    off = []
    for k, (c, P) in enumerate(ZS):
        if c > 4: continue   # Fuß-/Radwege und Wirtschaftswege neben der Straße bleiben
        D = []
        for a, b in zip(P, P[1:]):
            L = math.dist(a, b); m = max(1, int(L / 5))
            for s_ in range(m): f = s_ / m; D.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        D.append(P[-1])
        if sum(rnear(x, z) for x, z in D) >= 0.6 * len(D): off.append(zittau_roads.SFI[k])
    print('Zittauer Nebenstraßen unter Regionsstraßen (abgeschaltet)', len(off))
    json.dump(off, open('/tmp/rn_sideoff.json', 'w'))
    json.dump({'ways': [[o['cl'], o['sub'], o['ref'], o['nm'], o['osm'], [round(c, 2) for p in o['P'] for c in p], o['fl'], o['ja'], o['jb'], o.get('ow', 0)] for o in W2]}, open('/tmp/rn_ways.json', 'w'))
    D2 = []
    for o in drawn: D2 += zcut(o, 5.0)
    json.dump({'ways': [[o['cl'], o['sub'], o['ref'], o['nm'], o['osm'], [round(c, 2) for p in o['P'] for c in p], o['fl']] for o in D2]}, open('/tmp/rn_drawn.json', 'w'))
    print('gezeichnet Stücke', len(D2))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] in ('netz',):
    netz(*sys.argv[2:])

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] in ('dem', 'lc'):
    {'dem': dem, 'lc': lc}[sys.argv[1]](*sys.argv[2:])

def graph():
    import collections, base64
    d, ZE, ZS, ZG = zittau_roads()
    W = json.load(open('/tmp/rn_ways.json'))['ways']
    ZN = d['nodes']; deg = collections.Counter()
    for e in d['edges']: deg[e[0]] += 1; deg[e[1]] += 1
    # Anschlusspunkte in Zittau: Knoten des Hauptnetzes (alle) und Enden der Nebenstraßen
    OFF = set(json.load(open('/tmp/rn_sideoff.json'))) if os.path.exists('/tmp/rn_sideoff.json') else set(); SFI = zittau_roads.SFI
    AN = [('N', i, n[0], n[1]) for i, n in enumerate(ZN)] + [('S', k, P[0][0], P[0][1]) for k, (c, P) in enumerate(ZS) if SFI[k] not in OFF] + [('S', k, P[-1][0], P[-1][1]) for k, (c, P) in enumerate(ZS) if SFI[k] not in OFF]
    AG = {}
    for a in AN: AG.setdefault((int(a[2] // 50), int(a[3] // 50)), []).append(a)
    def anschl(x, z, r):
        best = None
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for a in AG.get((int(x // 50) + i, int(z // 50) + j), ()):
                    dd = math.hypot(a[2] - x, a[3] - z)
                    if dd < r and (best is None or dd < best[0] or (a[0] == 'N' and best[1][0] != 'N' and dd < best[0] + 8)): best = (dd, a)
        return best
    st = collections.Counter(); ways = []; TEE = []; MISS = []
    def tee(x, z, r):   # 0.155.0: nächster Punkt auf einer Zittauer Hauptstraße (Kanteninneres); das Spiel teilt die Kante dort (rgTee)
        best = None
        for i in (-2, -1, 0, 1, 2):
            for j in (-2, -1, 0, 1, 2):
                for t, k in ZG.get((int(x // 10) + i, int(z // 10) + j), ()):
                    if t != 'E': continue
                    Q = ZE[k]
                    for p, q in zip(Q, Q[1:]):
                        vx, vz = q[0] - p[0], q[1] - p[1]; L2 = vx * vx + vz * vz or 1e-9
                        f = max(0, min(1, ((x - p[0]) * vx + (z - p[1]) * vz) / L2)); px, pz = p[0] + vx * f, p[1] + vz * f; dd = math.hypot(px - x, pz - z)
                        if dd < r and (best is None or dd < best[0]): best = (dd, (round(px, 2), round(pz, 2)))
        return best[1] if best else None
    for cl, sub, ref, nm, osm, flat, fl, ja, jb, *rest in W:
        ow = rest[0] if rest else 0
        P = [(flat[i], flat[i + 1]) for i in range(0, len(flat), 2)]
        if len(P) < 2: continue
        for end, flag in ((0, ja), (-1, jb)):
            if not flag: continue
            b = anschl(P[end][0], P[end][1], 30)
            if b: P[end] = (b[1][2], b[1][3]); st['Anschluss ' + b[1][0]] += 1
            elif not os.environ.get('OLD_BAND') and (t := tee(P[end][0], P[end][1], 20)): P[end] = t; TEE.append(t); st['Anschluss T'] += 1
            else: st['Anschluss fehlt'] += 1; MISS.append([round(P[end][0]), round(P[end][1]), ref, nm])
        ways.append(dict(c=FAHRK[cl], ref=ref, nm=nm, osm=osm, p=P, f=fl[:len(P) - 1] or [0], sub=sub, ow=ow))
    if os.path.exists('/tmp/rn_conn.json'):   # 0.151.0: Zittauer Ende liegt neben einer Regionsstraße -> kurzes Verbindungsstück bis auf deren Stützpunkt
        for x, z, vx, vz in json.load(open('/tmp/rn_conn.json')):
            b = anschl(x, z, 3)
            if b: x, z = b[1][2], b[1][3]
            ways.append(dict(c=2, ref='', nm='', osm='', p=[(x, z), (vx, vz)], f=[0], sub='conn')); st['Verbindungsstück'] += 1
    print(dict(st)); print('ohne Anschluss', MISS)
    json.dump(TEE, open('/tmp/rn_tee.json', 'w')); json.dump(MISS, open('/tmp/rn_miss.json', 'w'))
    json.dump(ways, open('/tmp/rn_w2.json', 'w'))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'graph': graph()

def graph2():
    """Wege -> Graph wie zgfull.py (Knoten an gemeinsamen Punkten, 2er-Knoten zusammenlegen, kurze Stücke zusammenziehen, Höhen), Ausgabe net.json zum Anhängen an zg_net.json."""
    import collections, base64
    d = json.load(open(os.path.join(ZQ, 'zg_net.json'))); NZ = len(d['nodes'])
    ways = json.load(open('/tmp/rn_w2.json'))
    RBW = set(json.load(open('/tmp/rn_rb.json'))) if os.path.exists('/tmp/rn_rb.json') else set()   # OSM-Kreisel (Weg-IDs)
    key = lambda p: (round(p[0] * 4), round(p[1] * 4))
    # Anschlusspunkte an Zittau merken (Ende liegt genau auf einer Zittauer Nebenstraßen-Ende/Knoten)
    W0 = json.load(open('/tmp/rn_ways.json'))['ways']
    # --- Kreisel: Ringe aus OSM-Kreiselwegen zu einem Mittelknoten zusammenfassen ---
    rbs = []
    rw = [w for w in ways if w['osm'] in RBW]
    if rw:
        pts = collections.defaultdict(list)   # Kreisel-Teile nach Nähe gruppieren
        grp = []
        for w in rw:
            cx = sum(p[0] for p in w['p']) / len(w['p']); cz = sum(p[1] for p in w['p']) / len(w['p'])
            for g in grp:
                if any(math.dist(q, p) < 2 for q in g['ends'] for p in (w['p'][0], w['p'][-1])): g['w'].append(w); g['ends'] += [w['p'][0], w['p'][-1]]; break
            else: grp.append({'w': [w], 'ends': [w['p'][0], w['p'][-1]]})
        for g in grp:
            P = [p for w in g['w'] for p in w['p']]; cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P)
            r = sum(math.dist(p, (cx, cz)) for p in P) / len(P)
            if r > 40: continue
            rbs.append([round(cx, 1), round(cz, 1), round(r, 1)])
            ck = (cx, cz)
            ring = set(id(w) for w in g['w'])
            # alle Wege, die am Ring enden, auf den Mittelpunkt führen
            ringpts = set(key(p) for w in g['w'] for p in w['p'])
            for w in ways:
                if id(w) in ring: continue
                for end in (0, -1):
                    if key(w['p'][end]) in ringpts: w['p'][end] = ck
            for w in g['w']: w['drop'] = True
        ways = [w for w in ways if not w.get('drop')]
    print('Kreisel', len(rbs))
    # --- Knoten ---
    cnt = collections.Counter()
    for w in ways:
        for q in w['p']: cnt[key(q)] += 1
    ends = set()
    for w in ways: ends.add(key(w['p'][0])); ends.add(key(w['p'][-1]))
    nodekeys = {k for k, c in cnt.items() if c >= 2} | ends
    E = []
    for w in ways:
        cur = [w['p'][0]]; cf = []
        for j, q in enumerate(w['p'][1:]):
            cur.append(q); cf.append(w['f'][min(j, len(w['f']) - 1)] if w['f'] else 0)
            if key(q) in nodekeys:
                E.append({'a': key(cur[0]), 'b': key(q), 'p': cur, 'c': w['c'], 'nm': (w['ref'] + '|' + w['nm']), 'f': cf, 'w': WDEF[w['c']], 'ow': w.get('ow', 0)}); cur = [q]; cf = []
    # Anschlussknoten (an Zittauer Nebenstraßen): Enden der Stücke, die beim Zittau-Abgleich abgeschnitten wurden
    anch = set()
    for cl, sub, ref, nm, osm, flat, fl, ja, jb, *rest in W0:
        pass
    import re
    def adj():
        A = collections.defaultdict(list)
        for i, e in enumerate(E):
            if e is None: continue
            A[e['a']].append(i); A[e['b']].append(i)
        return A
    # Anschlüsse = Endpunkte, die genau auf einem Zittauer Nebenstraßen-Ende liegen
    _, ZE, ZS, _ = zittau_roads()
    zend = set(key(P[0]) for c, P in ZS) | set(key(P[-1]) for c, P in ZS) | set(key((n[0], n[1])) for n in d['nodes'])
    anch = {k for k in nodekeys if k in zend}
    if os.path.exists('/tmp/rn_tee.json') and not os.environ.get('OLD_BAND'): anch |= {key(t) for t in json.load(open('/tmp/rn_tee.json'))} & nodekeys   # 0.155.0 T-Einmündungen auf Zittauer Hauptstraßen
    print('Anschlüsse an Zittau', len(anch))
    def elen(e): return sum(math.dist(e['p'][j], e['p'][j + 1]) for j in range(len(e['p']) - 1))
    # 2er-Knoten zusammenlegen
    A = adj(); changed = True
    while changed:
        changed = False
        for k, L in list(A.items()):
            L = [i for i in L if E[i] is not None]
            if len(L) != 2 or L[0] == L[1] or k in anch: continue
            e1, e2 = E[L[0]], E[L[1]]
            p1 = e1['p'] if e1['b'] == k else e1['p'][::-1]; a1 = e1['a'] if e1['b'] == k else e1['b']; f1 = e1['f'] if e1['b'] == k else e1['f'][::-1]
            p2 = e2['p'] if e2['a'] == k else e2['p'][::-1]; b2 = e2['b'] if e2['a'] == k else e2['a']; f2 = e2['f'] if e2['a'] == k else e2['f'][::-1]
            if a1 == k or b2 == k: continue
            o1 = e1.get('ow', 0) if e1['b'] == k else -e1.get('ow', 0); o2 = e2.get('ow', 0) if e2['a'] == k else -e2.get('ow', 0)
            if o1 != o2: continue   # 0.155.0: Einbahn und Gegenverkehr nicht zu einer Kante zusammenlegen
            l1, l2 = elen(e1), elen(e2)
            E[L[0]] = {'a': a1, 'b': b2, 'p': p1 + p2[1:], 'c': min(e1['c'], e2['c']), 'nm': e1['nm'] if l1 >= l2 else e2['nm'], 'f': f1 + f2, 'w': (e1['w'] * l1 + e2['w'] * l2) / max(1, l1 + l2), 'ow': o1}
            E[L[1]] = None; A = adj(); changed = True; break
    E = [e for e in E if e is not None and len(e['p']) >= 2]
    # Sackgassen (nicht an Zittau angeschlossen) wiederholt entfernen; Heikos Regel: nur Straßen von Ort zu Ort befahrbar
    for it in range(200):
        A = adj(); deg = {k: len(v) for k, v in A.items()}
        n0 = len(E); E = [e for e in E if not ((deg[e['a']] == 1 and e['a'] not in anch) or (deg[e['b']] == 1 and e['b'] not in anch))]
        if len(E) == n0: break
    # nur Teile, die mit Zittau verbunden sind
    A = adj(); seen = {}; comp = 0
    for k in A:
        if k in seen: continue
        stck = [k]; seen[k] = comp
        while stck:
            u = stck.pop()
            for i in A[u]:
                for v in (E[i]['a'], E[i]['b']):
                    if v not in seen: seen[v] = comp; stck.append(v)
        comp += 1
    okc = {seen[k] for k in anch if k in seen}
    E = [e for e in E if seen[e['a']] in okc]
    # nochmal 2er-Knoten nach dem Kürzen
    A = adj(); changed = True
    while changed:
        changed = False
        for k, L in list(A.items()):
            L = [i for i in L if E[i] is not None]
            if len(L) != 2 or L[0] == L[1] or k in anch: continue
            e1, e2 = E[L[0]], E[L[1]]
            p1 = e1['p'] if e1['b'] == k else e1['p'][::-1]; a1 = e1['a'] if e1['b'] == k else e1['b']; f1 = e1['f'] if e1['b'] == k else e1['f'][::-1]
            p2 = e2['p'] if e2['a'] == k else e2['p'][::-1]; b2 = e2['b'] if e2['a'] == k else e2['a']; f2 = e2['f'] if e2['a'] == k else e2['f'][::-1]
            if a1 == k or b2 == k: continue
            o1 = e1.get('ow', 0) if e1['b'] == k else -e1.get('ow', 0); o2 = e2.get('ow', 0) if e2['a'] == k else -e2.get('ow', 0)
            if o1 != o2: continue   # 0.155.0: Einbahn und Gegenverkehr nicht zu einer Kante zusammenlegen
            l1, l2 = elen(e1), elen(e2)
            E[L[0]] = {'a': a1, 'b': b2, 'p': p1 + p2[1:], 'c': min(e1['c'], e2['c']), 'nm': e1['nm'] if l1 >= l2 else e2['nm'], 'f': f1 + f2, 'w': (e1['w'] * l1 + e2['w'] * l2) / max(1, l1 + l2), 'ow': o1}
            E[L[1]] = None; A = adj(); changed = True; break
    E = [e for e in E if e is not None]
    # sehr kurze Verbindungsstücke (< 30 m) zusammenziehen (nicht an Anschlüssen)
    for it in range(2000):
        sh = [e for e in E if e['a'] != e['b'] and elen(e) < 30 and e['a'] not in anch and e['b'] not in anch]
        if not sh: break
        e0 = sh[0]; a, b = e0['a'], e0['b']; E.remove(e0)
        m = ((a[0] + b[0]) / 8, (a[1] + b[1]) / 8); mk = key(m)
        for e in E:
            for end in ('a', 'b'):
                if e[end] in (a, b):
                    e[end] = mk
                    if end == 'a': e['p'][0] = m
                    else: e['p'][-1] = m
    E = [e for e in E if not (e['a'] == e['b'] and elen(e) < 60)]
    tot = sum(elen(e) for e in E)
    print('Kanten', len(E), 'km', round(tot / 1000, 1), 'nach Klasse', {c: round(sum(elen(e) for e in E if e['c'] == c) / 1000) for c in (0, 1, 2, 4)})
    json.dump({'E': [{**e, 'a': list(e['a']), 'b': list(e['b'])} for e in E], 'rb': rbs, 'anch': [list(k) for k in anch]}, open('/tmp/rn_g.json', 'w'))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'graph2': graph2()

def export():
    """Höhen wie zgfull.py, Ausgabe quelle/regionen/nord/net.json (Knoten/Kanten zum Anhängen an zg_net.json)."""
    import base64
    G = json.load(open('/tmp/rn_g.json')); E = G['E']
    for e in E: e['a'] = tuple(e['a']); e['b'] = tuple(e['b'])
    d = json.load(open(os.path.join(ZQ, 'zg_net.json'))); NZ = len(d['nodes'])
    Hd = np.load('/tmp/rn_dem.npy'); zd = d['dem']
    raw = np.frombuffer(base64.b64decode(zd['d']), '<i2').astype(np.int64).reshape(zd['nz'], zd['nx']); ZH = np.cumsum(raw, axis=1) / 10.0
    def H(x, z):
        if zd['x0'] <= x <= zd['x0'] + (zd['nx'] - 1.001) * 25 and zd['z0'] <= z <= zd['z0'] + (zd['nz'] - 1.001) * 25:
            gx = (x - zd['x0']) / 25; gz = (z - zd['z0']) / 25; i = int(gx); j = int(gz); fx = gx - i; fz = gz - j
            return (ZH[j, i] * (1 - fx) + ZH[j, i + 1] * fx) * (1 - fz) + (ZH[j + 1, i] * (1 - fx) + ZH[j + 1, i + 1] * fx) * fz + Y0
        gx = min(max((x - X0) / 25, 0), Hd.shape[1] - 1.001); gz = min(max((z - Z0) / 25, 0), Hd.shape[0] - 1.001); i = int(gx); j = int(gz); fx = gx - i; fz = gz - j
        return (Hd[j, i] * (1 - fx) + Hd[j, i + 1] * fx) * (1 - fz) + (Hd[j + 1, i] * (1 - fx) + Hd[j + 1, i + 1] * fx) * fz
    def resample(p, f):
        seg = [0.0]
        for j in range(len(p) - 1): seg.append(seg[-1] + math.dist(p[j], p[j + 1]))
        L = seg[-1]; n = max(2, int(round(L / RSTEP)) + 1); out = []; fl = []; j = 0
        for i in range(n):
            s = L * i / (n - 1)
            while j < len(p) - 2 and seg[j + 1] < s: j += 1
            t = (s - seg[j]) / max(1e-9, seg[j + 1] - seg[j]); out.append((p[j][0] + (p[j + 1][0] - p[j][0]) * t, p[j][1] + (p[j + 1][1] - p[j][1]) * t)); fl.append(f[min(j, len(f) - 1)] if f else 0)
        return out, fl, L
    def smooth1(v, sig):
        r = max(1, int(sig * 3)); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
        return np.convolve(np.pad(v, r, mode='edge'), k, 'valid')
    nodes = {}
    for e in E: e['P'], e['F'], e['L'] = resample(e['p'], e['f'])
    # 0.156.0 (Heiko 09.12. Görlitz Zittauer Straße „komisch gekreuzt, eingeengt“): treffen sich beide Richtungsfahrbahnen in genau einem Knoten
    # (nur die 4 Einbahnstücke, z. B. Mittelstreifen-Lücke in OSM), wird er in zwei Knoten je Fahrtrichtung geteilt. Alt: OLD_RGPINCH
    import collections as _c
    inc = _c.defaultdict(list)
    for e in E: inc[e['a']].append(e); inc[e['b']].append(e)
    npin = 0
    for k, L4 in list(inc.items()):
        if os.environ.get('OLD_RGPINCH') or len(L4) != 4 or any(not e.get('ow') or e['a'] == e['b'] for e in L4): continue
        ins = [e for e in L4 if (e['b'] if e['ow'] > 0 else e['a']) == k]; outs = [e for e in L4 if (e['a'] if e['ow'] > 0 else e['b']) == k]
        if len(ins) != 2 or len(outs) != 2: continue
        def dv(e, atk, into):   # Fahrtrichtung am Knoten
            P = e['P']; q0, q1 = (P[-2], P[-1]) if atk == 'b' else (P[1], P[0])
            v = (q1[0] - q0[0], q1[1] - q0[1]) if into else (q0[0] - q1[0], q0[1] - q1[1]); l = math.hypot(*v) or 1; return (v[0] / l, v[1] / l)
        side = lambda e: 'b' if e['b'] == k else 'a'
        pairs = []
        for ei in ins:
            vi = dv(ei, side(ei), True); best = max(outs, key=lambda eo: sum(a * b for a, b in zip(vi, dv(eo, side(eo), False))))
            pairs.append((ei, best))
        if pairs[0][1] is pairs[1][1]: continue
        for ei, eo in pairs:
            qi = ei['P'][-2] if side(ei) == 'b' else ei['P'][1]; qo = eo['P'][-2] if side(eo) == 'b' else eo['P'][1]
            np_ = ((qi[0] + qo[0]) / 2, (qi[1] + qo[1]) / 2); nk = (round(np_[0] * 4), round(np_[1] * 4))
            for e in (ei, eo):
                if side(e) == 'b': e['P'][-1] = np_; e['b'] = nk
                else: e['P'][0] = np_; e['a'] = nk
        npin += 1
    print('Engstellen getrennter Fahrbahnen geteilt', npin)
    for k in {e['a'] for e in E} | {e['b'] for e in E}:
        x, z = k[0] / 4, k[1] / 4
        hs = [H(x + 25 * math.cos(a), z + 25 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]] + [H(x, z)] * 4
        nodes[k] = {'x': x, 'z': z, 'y': float(np.mean(hs))}
    # 0.151.0: Regionsknoten bis 3 m neben einem Zittauer Hauptknoten werden dieser Knoten (vorher nur bei genau gleicher Lage: 0,5–1 m daneben blieb Sackgasse)
    ZG3 = {}
    for i_, n_ in enumerate(d['nodes']): ZG3.setdefault((int(n_[0] // 10), int(n_[1] // 10)), []).append(i_)
    AL = {}
    for k in nodes:
        x, z = k[0] / 4, k[1] / 4; b = None
        for a_ in (-1, 0, 1):
            for c_ in (-1, 0, 1):
                for i_ in ZG3.get((int(x // 10) + a_, int(z // 10) + c_), ()):
                    dd = math.hypot(d['nodes'][i_][0] - x, d['nodes'][i_][1] - z)
                    if dd < 3.0 and (b is None or dd < b[0]): b = (dd, i_)
        if b and b[0] > 1e-3: AL[k] = b[1]; nodes[k]['x'], nodes[k]['z'] = d['nodes'][b[1]][0], d['nodes'][b[1]][1]
    for e in E:
        if e['a'] in AL: e['P'][0] = (nodes[e['a']]['x'], nodes[e['a']]['z'])
        if e['b'] in AL: e['P'][-1] = (nodes[e['b']]['x'], nodes[e['b']]['z'])
    print('Knoten nahe Zittau zusammengelegt', len(AL))
    MAXG = 0.30
    for e in E:
        P = e['P']; h = np.array([H(x, z) for x, z in P]); F = e['F']; i = 0
        while i < len(F):
            if F[i]:
                j = i
                while j < len(F) and F[j]: j += 1
                a, b = max(0, i - 1), min(len(h) - 1, j + 1); h[a:b + 1] = np.linspace(h[a], h[b], b - a + 1); i = j
            else: i += 1
        h = smooth1(h, 35 / RSTEP); ya, yb = nodes[e['a']]['y'], nodes[e['b']]['y']; n = len(h); s = np.arange(n) * e['L'] / max(1, n - 1)
        ra = min(e['L'] * 0.5, 160.0)
        wa = np.clip(1 - s / ra, 0, 1); wa = wa * wa * (3 - 2 * wa); wb = np.clip(1 - (e['L'] - s) / ra, 0, 1); wb = wb * wb * (3 - 2 * wb)
        h = h + (ya - h[0]) * wa + (yb - h[-1]) * wb; h[0], h[-1] = ya, yb
        for it in range(40):
            g = np.diff(h) / RSTEP
            if np.abs(g).max() <= MAXG: break
            h2 = smooth1(h, 3); bad = np.zeros(n, bool)
            for q in np.where(np.abs(g) > MAXG)[0]: bad[max(1, q - 4):min(n - 1, q + 6)] = True
            h = np.where(bad, h2, h); h[0], h[-1] = ya, yb
        e['H'] = h
    ZK = {(round(n[0] * 4), round(n[1] * 4)): i for i, n in enumerate(d['nodes'])}   # Anschluss genau auf Zittauer Hauptknoten: dessen Index und Höhe
    ZK.update(AL)
    for k in nodes:
        if k in ZK: nodes[k]['y'] = d['nodes'][ZK[k]][2] + Y0
    nk = [k for k in nodes if k not in ZK]; NI = {k: NZ + i for i, k in enumerate(nk)}; NI.update({k: ZK[k] for k in nodes if k in ZK})
    print('gemeinsame Knoten mit Zittau', sum(1 for k in nodes if k in ZK))
    def encp(P, Hh):
        out = []; px, pz = round(P[0][0] * 4), round(P[0][1] * 4); py = 0
        for (x, z), y in zip(P, Hh):
            ix, iz, iy = round(x * 4), round(z * 4), round((y - Y0) * 10); out += [ix - px, iz - pz, iy - py]; px, pz, py = ix, iz, iy
        return base64.b64encode(struct.pack('<%dh' % len(out), *out)).decode()
    # 0.155.0: Einbahn (OSM über Overture) und Spuren. Getrennte Richtungsfahrbahn = gegenläufige Einbahnkante bis 40 m daneben, parallel.
    # B/S (c<=1) dort zweispurig (Heiko 09.12.: Görlitz Zittauer Straße 2×2 Spuren), sonst einspurig; Breite Spuren·3,25+0,5 (wie Zittau ow.bin).
    import collections
    dg = collections.Counter()
    for e in E: dg[e['a']] += 1; dg[e['b']] += 1
    for e in E:   # Einbahn bis an den Kartenrand/Sackgasse: dort käme man nicht mehr heraus (Spiel-Prüfung starke Zusammenhangskomponente) → beidseitig
        if e.get('ow') and (dg[e['a']] == 1 or dg[e['b']] == 1): e['ow'] = 0
    # Einbahnkanten außerhalb der größten starken Zusammenhangskomponente (Kartenrand: Rückweg abgeschnitten) → beidseitig
    for _ in range(3):
        nb = collections.defaultdict(list)
        for e in E:
            if e['a'] == e['b']: continue
            if e.get('ow', 0) >= 0: nb[e['a']].append(e['b'])
            if e.get('ow', 0) <= 0: nb[e['b']].append(e['a'])
        idx = {}; low = {}; on = set(); st = []; comp = {}; c = [0]; n_ = [0]
        for s0 in list(nb):
            if s0 in idx: continue
            cs = [(s0, iter(nb[s0]))]; idx[s0] = low[s0] = n_[0]; n_[0] += 1; st.append(s0); on.add(s0)
            while cs:
                v, it = cs[-1]; w = next(it, None)
                if w is not None:
                    if w not in idx: idx[w] = low[w] = n_[0]; n_[0] += 1; st.append(w); on.add(w); cs.append((w, iter(nb.get(w, ()))))
                    elif w in on: low[v] = min(low[v], idx[w])
                else:
                    cs.pop()
                    if cs: low[cs[-1][0]] = min(low[cs[-1][0]], low[v])
                    if low[v] == idx[v]:
                        while True:
                            w = st.pop(); on.discard(w); comp[w] = c[0]
                            if w == v: break
                        c[0] += 1
        big = collections.Counter(comp.values()).most_common(1)[0][0]
        fl = [e for e in E if e.get('ow') and not (comp.get(e['a']) == big and comp.get(e['b']) == big)]
        print('Einbahn außerhalb Hauptkomponente → beidseitig', len(fl))
        if not fl: break
        for e in fl: e['ow'] = 0
    OG = collections.defaultdict(list)
    for i, e in enumerate(E):
        if not e.get('ow'): continue
        P = e['P']; sg = e['ow']
        for j in range(len(P) - 1):
            dx, dz = (P[j + 1][0] - P[j][0]) * sg, (P[j + 1][1] - P[j][1]) * sg; l = math.hypot(dx, dz) or 1
            OG[(int(P[j][0] // 50), int(P[j][1] // 50))].append((i, P[j][0], P[j][1], dx / l, dz / l))
    ndual = 0
    for i, e in enumerate(E):
        e['ln'] = 0
        if not e.get('ow'): continue
        P = e['P']; sg = e['ow']; m = n_ = 0
        for j in range(0, len(P) - 1, max(1, (len(P) - 1) // 12)):
            n_ += 1; dx, dz = (P[j + 1][0] - P[j][0]) * sg, (P[j + 1][1] - P[j][1]) * sg; l = math.hypot(dx, dz) or 1; dx, dz = dx / l, dz / l; x, z = P[j]
            hit = False
            for a_ in (-1, 0, 1):
                for c_ in (-1, 0, 1):
                    for (k2, x2, z2, ex, ez) in OG.get((int(x // 50) + a_, int(z // 50) + c_), ()):
                        if k2 != i and ex * dx + ez * dz < -0.8 and math.hypot(x2 - x, z2 - z) < 40: hit = True; break
                    if hit: break
                if hit: break
            m += hit
        e['dual'] = bool(n_ and m >= 0.5 * n_); ndual += e['dual']
    # kurze Inseln (Kreisel-Zufahrten, Abbiegetrichter) bleiben einspurig: zusammenhängende Strecke getrennter Fahrbahnen unter 150 m je Richtung
    par = list(range(len(E)))
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    byN = collections.defaultdict(list)
    for i, e in enumerate(E):
        if e.get('dual'): byN[e['a']].append(i); byN[e['b']].append(i)
    for l in byN.values():
        for i in l[1:]: par[fd(i)] = fd(l[0])
    gl = collections.Counter()
    for i, e in enumerate(E):
        if e.get('dual'): gl[fd(i)] += e['L']
    for i, e in enumerate(E):
        if not e.get('ow'): continue
        e['ln'] = 2 if e['dual'] and e['c'] <= 1 and gl[fd(i)] >= 300 and not os.environ.get('OLD_RGLN') else 1
        e['w'] = e['ln'] * 3.25 + 0.5
    print('Einbahn', sum(1 for e in E if e.get('ow')), 'davon getrennte Fahrbahn', ndual, 'zweispurig', sum(1 for e in E if e['ln'] == 2))
    # Brücken je Kante (für spätere Bauwerke): Anteil
    out = {'nodes': [[round(nodes[k]['x'], 2), round(nodes[k]['z'], 2), round(nodes[k]['y'] - Y0, 2)] for k in nk],
           'edges': [[NI[e['a']], NI[e['b']], e['c'], e['nm'], round(e['L'], 1), encp(e['P'], e['H']), round(e['w'], 1), round(e['P'][0][0] * 4), round(e['P'][0][1] * 4)] + ([e['ow'], e['ln']] if e.get('ow') else []) for e in E],
           'rb': G['rb'], 'nz': NZ, 'reg': [X0, Z0, X1, Z1],
           'sideOff': json.load(open('/tmp/rn_sideoff.json')) if os.path.exists('/tmp/rn_sideoff.json') else []}
    pl = []
    import pyarrow.parquet as pq
    gm = max(float(np.abs(np.diff(e['H']) / RSTEP).max()) for e in E)
    json.dump(out, open(os.path.join(OD, 'net.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
    print('Knoten', len(nodes), 'Kanten', len(E), 'max Steigung', round(gm * 100, 1), '% Datei', os.path.getsize(os.path.join(OD, 'net.json')))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'export': export()

def side():
    """Gezeichnete Straßen (nicht befahrbar, Heiko 08.12.): Ortsstraßen, kleine Ortsverbindungen, verkehrsberuhigt, Gassen, Autobahn.
    Enden an befahrbaren Regionsstraßen 0,3 m im Fahrbahnrand, Stücke je 500-m-Geländekachel (wie SIDE_IDX im Spiel), Mündungen für das Bankett.
    Ausgabe regionen/nord/side.bin (gzip): b'RSD1', nT, nM; Mündungen nM×(x,z,hw) float32; Kacheln nT×(i int16, j int16, off u32, cnt u16); Stücke: c u8, w*10 u8, n u16, n×(dx,dz) int16 (Meter*20 ab Kachelecke)."""
    import shapely, collections, base64
    from shapely.strtree import STRtree
    G = json.load(open(os.path.join(OD, 'net.json')))
    d = json.load(open(os.path.join(ZQ, 'zg_net.json')))
    def dec(s, x0, z0):
        a = struct.unpack('<%dh' % (len(base64.b64decode(s)) // 2), base64.b64decode(s)); x, z = x0, z0; o = []
        for i in range(0, len(a), 3): x += a[i]; z += a[i + 1]; o.append((x / 4, z / 4))
        return o
    polys = []
    for e in G['edges']:
        P = dec(e[5], e[7], e[8])
        if len(P) >= 2: polys.append(shapely.LineString(P).buffer(e[6] / 2 - 0.3, cap_style='flat'))
    for e in d['edges']:   # Zittauer Hauptstraßen am Rand ebenso
        P = dec(e[5], e[7], e[8])
        if len(P) >= 2: polys.append(shapely.LineString(P).buffer((e[6] or 6.5) / 2 - 0.3, cap_style='flat'))
    T = STRtree(polys)
    KL = {'residential': (4, 5.5), 'unclassified': (4, 5.0), 'living_street': (5, 4.0), 'motorway': (0, 8.0)}
    D = json.load(open('/tmp/rn_drawn.json'))['ways']
    tiles = collections.defaultdict(list); mouths = []; st = collections.Counter(); S = 500.0; SEG = 6.0
    def emit(c, w, P):
        # auf 6 m teilen, an Kachelgrenzen teilen (letzter Punkt gehört noch dazu, wie cut() im Spiel)
        Q = []
        for a, b in zip(P, P[1:]):
            m = max(1, math.ceil(math.dist(a, b) / SEG))
            for t in range(m): Q.append((a[0] + (b[0] - a[0]) * t / m, a[1] + (b[1] - a[1]) * t / m))
        Q.append(P[-1]); run = []; tk = None
        for q in Q:
            k = (math.floor(q[0] / S), math.floor(q[1] / S))
            if run and k != tk: run.append(q); tiles[tk].append((c, w, run)); run = [run[-2]]
            run.append(q); tk = k
        if len(run) >= 2: tiles[tk].append((c, w, run))
    for cl, sub, ref, nm, osm, flat, fl in D:
        if cl not in KL or (cl == 'motorway' and sub not in (None, 'link')): continue
        if cl == 'service': continue
        c, w = KL[cl]
        if cl == 'motorway' and sub == 'link': w = 5.0
        P = [(flat[i], flat[i + 1]) for i in range(0, len(flat), 2)]
        # Brücken/Tunnel auslassen (dort passt das Gelände nicht)
        runs = []; cur = []
        for i, p in enumerate(P):
            if fl[i] if i < len(fl) else 0:
                if len(cur) >= 2: runs.append(cur)
                cur = []
            else: cur.append(p)
        if len(cur) >= 2: runs.append(cur)
        for R in runs:
            L = shapely.LineString(R); hit = T.query(L)
            if len(hit):
                U = shapely.union_all([polys[h] for h in hit]); L2 = L.difference(U)
                parts = [g for g in getattr(L2, 'geoms', [L2]) if g.geom_type == 'LineString' and not g.is_empty and g.length > 2.0]
                for g in parts:
                    co = list(g.coords)
                    for e in (co[0], co[-1]):
                        if U.distance(shapely.Point(e)) < 0.05: mouths.append((e[0], e[1], w / 2))
                    emit(c, w, co); st[cl] += g.length
            else:
                emit(c, w, R); st[cl] += L.length
    out = bytearray(); tab = []
    for (i, j), L in sorted(tiles.items()):
        off = len(out); ox, oz = i * S, j * S
        for c, w, run in L:
            out += struct.pack('<BBH', c, min(255, int(round(w * 10))), len(run))
            for x, z in run: out += struct.pack('<hh', int(round((x - ox) * 20)), int(round((z - oz) * 20)))
        tab.append((i, j, off, len(L)))
    hdr = struct.pack('<4sII', b'RSD1', len(tab), len(mouths)) + b''.join(struct.pack('<fff', *m) for m in mouths) + b''.join(struct.pack('<hhIH', *t) for t in tab)
    open(os.path.join(OD, 'side.bin'), 'wb').write(gzip.compress(hdr + bytes(out), 9))
    print('gezeichnet km', {k: round(v / 1000) for k, v in st.items()}, 'Kacheln', len(tab), 'Mündungen', len(mouths), 'Datei', os.path.getsize(os.path.join(OD, 'side.bin')))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'side': side()

# Orte mit Altstadt (Mittelpunkt lon, lat, Radius Altstadt m, Radius Gründerzeit m)
STADT = {'Görlitz': (14.9869, 51.1556, 650, 2200), 'Bautzen': (14.4250, 51.1810, 550, 1900), 'Löbau': (14.6667, 51.0993, 350, 1100),
         'Zgorzelec': (15.0060, 51.1500, 300, 1500), 'Ebersbach': (14.5890, 51.0110, 200, 700), 'Neugersdorf': (14.6090, 50.9790, 200, 700),
         'Herrnhut': (14.7420, 51.0170, 220, 500), 'Ostritz': (14.9320, 51.0140, 200, 450), 'Reichenbach': (14.8000, 51.1430, 200, 450),
         'Bernstadt': (14.8280, 51.0430, 180, 400), 'Weißenberg': (14.6600, 51.1960, 180, 400), 'Wilthen': (14.3930, 51.0970, 200, 600),
         'Neusalza-Spremberg': (14.5360, 51.0400, 180, 450), 'Schirgiswalde': (14.4290, 51.0790, 200, 500), 'Bogatynia': (14.9580, 50.9060, 300, 900)}

def haeuser(ovd='/tmp/ov'):
    """Häuser der Region als Pakete (2 km wie Zittau-Kacheln, Koordinaten je Paket): regionen/nord/kc/r_i_j.bin + kc.json.
    Klasse k wie werkzeuge/kacheln.py (0 Haus, 1 klein, 2 groß, 3 Landwirtschaft, 4 Kirche, 5 Halle), Haustyp (HCODE, Bits 4-8) aus Lage/Dichte/Größe gewürfelt
    (Baukasten: Altstadt, Gründerzeit, Villa, Umgebinde, Fachwerk, Siedlung, DDR-Block, Platte, Neubau, Scheune, Stall, Halle, Garage, Schuppen, Gasthof)."""
    import pyarrow.parquet as pq, shapely, collections, hashlib
    HC = {n: i for i, n in enumerate(['', 'UMG', 'FACH', 'GZ', 'VILLA', 'BLOCK', 'PLATTE', 'ALTHAUS', 'SIED', 'DDR58', 'DDR65', 'NEU', 'SCHEUNE', 'HALLE', 'FAKTOR', 'GASTHOF', 'MFH', 'GARAGE', 'SCHUPPEN', 'STALL'])}
    ST = {k: (xz(lo, la), r1, r2) for k, (lo, la, r1, r2) in STADT.items()}
    def area(P): return abs(sum(x1 * z2 - x2 * z1 for (x1, z1), (x2, z2) in zip(P, P[1:] + P[:1]))) / 2
    def rnd(cx, cz, s=0):
        v = math.sin(cx * 12.9898 + cz * 78.233 + s * 37.719) * 43758.5453; return v - math.floor(v)
    t = pq.read_table(os.path.join(ovd, 'bld.parquet'), columns=['geometry', 'subtype', 'class', 'height', 'num_floors', 'is_underground'])
    B = []
    for g, s, c, hh, nf, ug in zip(*[t.column(n).to_pylist() for n in ['geometry', 'subtype', 'class', 'height', 'num_floors', 'is_underground']]):
        if ug: continue
        g = shapely.from_wkb(g)
        if g.geom_type == 'MultiPolygon': g = max(g.geoms, key=lambda q: q.area)
        if g.geom_type != 'Polygon': continue
        g = g.simplify(0.000004); P = [xz(lo, la) for lo, la in list(g.exterior.coords)[:-1]]
        if len(P) < 3 or len(P) > 200: continue
        cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P)
        if not (X0 < cx < X1 and Z0 < cz < Z1): continue
        if ZKA[0] < cx < ZKA[2] and ZKA[1] < cz < ZKA[3]: continue   # Zittau-Datenrechteck: dort Zittauer Häuser
        A = area(P)
        if A < 6: continue
        B.append([P, cx, cz, A, s, c, hh, nf])
    # Dichte (Gebäude je 100-m-Zelle, Mittel über 3×3)
    cnt = collections.Counter((int(cx // 100), int(cz // 100)) for _, cx, cz, *_ in B)
    def dens(cx, cz): i, j = int(cx // 100), int(cz // 100); return sum(cnt.get((i + a, j + b), 0) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9
    tiles = collections.defaultdict(list); stat = collections.Counter(); S = 2000
    for P, cx, cz, A, s, c, hh, nf in B:
        k = 4 if s == 'religious' and c in ('church', 'chapel', 'religious', None) and A > 80 else 3 if s == 'agricultural' or c in ('barn', 'farm_auxiliary', 'greenhouse', 'stable', 'cowshed') else \
            1 if A < 30 or c in ('garage', 'garages', 'shed', 'allotment_house', 'carport', 'roof', 'hut', 'shelter') else \
            2 if c in ('apartments', 'industrial', 'warehouse', 'retail', 'office', 'school', 'hotel') or s in ('industrial', 'education') or A > 600 else 0
        dn = dens(cx, cz); r = rnd(cx, cz)
        dst = min(((math.hypot(cx - p[0], cz - p[1]), r1, r2) for p, r1, r2 in ST.values()), key=lambda q: q[0])
        alt = dst[0] < dst[1]; gz = dst[0] < dst[2]; sued = cz > -26000   # Süden (Oberland): Umgebindeland
        L = max(math.dist(P[i], P[(i + 1) % len(P)]) for i in range(len(P)))
        if k == 1: ty = 'GARAGE' if (c in ('garage', 'garages', 'carport') or (A < 40 and r < 0.5)) else 'SCHUPPEN'
        elif k == 3: ty = 'STALL' if A > 400 and r < 0.5 else 'SCHEUNE'
        elif k == 5 or (k == 2 and (c in ('industrial', 'warehouse') or s == 'industrial' or A > 1500)): ty = 'HALLE'; k = 5 if k != 2 else 2
        elif k == 2: ty = 'PLATTE' if (L > 45 and A > 500 and not alt) else 'BLOCK' if not alt else 'ALTHAUS'
        elif k == 4: ty = ''
        else:
            if alt: ty = 'ALTHAUS'
            elif gz and dn > 2.5: ty = 'GZ' if r < 0.55 else 'MFH' if r < 0.8 else 'VILLA'
            elif dn > 3.5: ty = 'MFH' if r < 0.18 else 'DDR58' if r < 0.3 else 'SIED' if r < 0.65 else 'NEU'
            else:   # Dorf
                if A > 140 and r < 0.12: ty = 'GASTHOF' if rnd(cx, cz, 2) < 0.3 else 'FACH'
                elif sued: ty = 'UMG' if r < 0.35 else 'FACH' if r < 0.5 else 'SIED' if r < 0.7 else 'NEU'
                else: ty = 'FACH' if r < 0.3 else 'SIED' if r < 0.55 else 'NEU' if r < 0.8 else 'DDR65'
        stat[ty or 'Kirche'] += 1
        hd = int(round(hh * 10)) if hh else int(nf * 30) if nf else 0
        kk = k | (HC.get(ty, 0) << 4)
        I, J = math.floor(cx / S), math.floor(cz / S); ox, oz = I * S, J * S
        X = int(round((P[0][0] - ox) * 4)); Z = int(round((P[0][1] - oz) * 4)); arr = [len(P), kk, min(hd, 800), X, Z]; qx, qz = X, Z
        for x, z in P[1:]:
            nx_ = int(round((x - ox) * 4)); nz_ = int(round((z - oz) * 4)); arr += [nx_ - qx, nz_ - qz]; qx, qz = nx_, nz_
        if max(abs(v) for v in arr[3:]) > 32000: continue
        tiles[(I, J)].append(arr)
    KD = os.path.join(OD, 'kc'); import shutil; shutil.rmtree(KD, ignore_errors=True); os.makedirs(KD)
    idx = {}; tot = 0
    for (I, J), L in sorted(tiles.items()):
        b = np.array([v for a in L for v in a], '<i2').tobytes(); data = b'RKC1' + struct.pack('<II', len(L), len(b)) + b
        open(os.path.join(KD, 'r_%d_%d.bin' % (I, J)), 'wb').write(data); idx['%d,%d' % (I, J)] = hashlib.md5(data).hexdigest()[:8]; tot += len(data)
    json.dump({'S': S, 't': idx}, open(os.path.join(OD, 'kc.json'), 'w'))
    print('Häuser', len(B), 'Pakete', len(idx), 'MB', round(tot / 1e6, 1), dict(stat.most_common()))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'haeuser': haeuser()

def rand(maxlen=6000.0):
    """0.151.0 (Heiko 08.12. 22:20: jede Straße der alten Zittau-Welt an das Regionsnetz anschließen): Zittauer Straßenenden am Rand (aus dem Spiel, /tmp/rn_ends.json)
    werden über die echte Fortsetzung in Overture (auch Orts-/Nebenstraßen) bis zum nächsten befahrbaren Regionsweg verlängert. Diese Overture-Stücke werden befahrbar (/tmp/rn_promo.json)."""
    import pyarrow.parquet as pq, shapely, heapq, collections
    ENDS = json.load(open('/tmp/rn_ends.json'))
    W = json.load(open('/tmp/rn_ways.json'))['ways']
    # befahrbare Regionslinien als 10-m-Raster
    WG = {}
    for w in W:
        f = w[5]; P = [(f[i], f[i + 1]) for i in range(0, len(f), 2)]
        for a, b in zip(P, P[1:]):
            m = max(1, int(math.dist(a, b) / 4))
            for s_ in range(m + 1): t = s_ / m; WG.setdefault((int((a[0] + (b[0] - a[0]) * t) // 10), int((a[1] + (b[1] - a[1]) * t) // 10)), True)
    def onW(x, z):
        return any(WG.get((int(x // 10) + i, int(z // 10) + j)) for i in (-1, 0, 1) for j in (-1, 0, 1))
    OK = {'residential', 'unclassified', 'living_street', 'tertiary', 'secondary', 'primary', 'trunk'}
    T = pq.read_table('/tmp/ov/seg.parquet', columns=['id', 'subtype', 'class', 'subclass', 'connectors', 'geometry', 'access_restrictions'])
    V = {}; ADJ = collections.defaultdict(list); VG = {}; PCS = []; import shapely.ops
    for r in T.to_pylist():
        if r['subtype'] != 'road' or r['class'] not in OK or r['subclass'] == 'driveway': continue
        g = shapely.from_wkb(r['geometry'])
        if g.geom_type != 'LineString': continue
        P = [xz(lo, la) for lo, la in g.coords]
        if not any(X0 - 50 <= x <= X1 and Z0 - 50 <= z <= Z1 for x, z in P): continue
        L = shapely.LineString(P); Lt = L.length
        cs = sorted(r['connectors'] or [], key=lambda c: c['at'])
        for c0, c1 in zip(cs, cs[1:]):
            a = L.interpolate(c0['at'] * Lt); b = L.interpolate(c1['at'] * Lt)
            V[c0['connector_id']] = (a.x, a.y); V[c1['connector_id']] = (b.x, b.y)
            ln = max(0.1, (c1['at'] - c0['at']) * Lt)
            ADJ[c0['connector_id']].append((c1['connector_id'], ln, r['id'])); ADJ[c1['connector_id']].append((c0['connector_id'], ln, r['id']))
            PCS.append((c0['connector_id'], c1['connector_id'], r['id'], shapely.ops.substring(L, c0['at'] * Lt, c1['at'] * Lt)))
    TR = shapely.STRtree([q[3] for q in PCS])
    for k, (x, z) in V.items(): VG.setdefault((int(x // 50), int(z // 50)), []).append(k)
    def nearV(x, z, r):
        best = None
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in VG.get((int(x // 50) + i, int(z // 50) + j), ()):
                    d = math.hypot(V[k][0] - x, V[k][1] - z)
                    if d < r and (best is None or d < best[0]): best = (d, k)
        return best
    def inZ(x, z): return ZREG[0] + 30 < x < ZREG[2] - 30 and ZREG[1] + 30 < z < ZREG[3] - 30
    promo = set(); st = collections.Counter(); rep = []; CONN = []
    for e in ENDS:
        x, z = e[1], e[2]
        if onW(x, z):
            b = None
            for w in W:
                f = w[5]
                for i in range(0, len(f), 2):
                    d_ = math.hypot(f[i] - x, f[i + 1] - z)
                    if d_ < 25 and (b is None or d_ < b[0]): b = (d_, f[i], f[i + 1])
            if b and b[0] > 0.5: CONN.append([x, z, b[1], b[2]])
            st['schon verbunden' + (' (Stück %.0f m)' % b[0] if b else '')] += 1; continue
        pt = shapely.Point(x, z); ci = TR.query(pt, predicate='dwithin', distance=25)
        if not len(ci): st['keine Fortsetzung'] += 1; rep.append(e + ['keine']); continue
        q = min((PCS[i] for i in ci), key=lambda q: q[3].distance(pt)); f = q[3].project(pt)
        D = {q[0]: f, q[1]: q[3].length - f}; PR = {q[0]: ('*', q[2]), q[1]: ('*', q[2])}; Q = [(D[q[0]], q[0]), (D[q[1]], q[1])]; hit = None
        while Q:
            d, u = heapq.heappop(Q)
            if d > D.get(u, 1e18): continue
            ux, uz = V[u]
            if d > 0 and not inZ(ux, uz) and onW(ux, uz): hit = u; break
            if d > maxlen: break
            for v, ln, sid in ADJ[u]:
                vx, vz = V[v]
                if inZ(vx, vz) and d > 80: continue   # nicht quer durch Zittau (nur nach außen fortsetzen)
                nd = d + ln
                if nd < D.get(v, 1e18): D[v] = nd; PR[v] = (u, sid); heapq.heappush(Q, (nd, v))
        if hit is None: st['kein Ziel'] += 1; rep.append(e + ['kein Ziel']); continue
        u = hit; ids = []
        while u in PR and u != '*': u, sid = PR[u]; ids.append(sid)
        promo.update(ids); st['angeschlossen'] += 1; rep.append(e + ['ok', round(D[hit]), len(ids)])
    print(dict(st), 'Overture-Stücke befahrbar:', len(promo))
    for r_ in rep: print(r_)
    json.dump(sorted(promo), open('/tmp/rn_promo.json', 'w')); json.dump(CONN, open('/tmp/rn_conn.json', 'w'))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'rand': rand()
