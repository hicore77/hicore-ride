#!/usr/bin/env python3
# 0.159.0 Eisenbahnnetz Dreiländereck (Heiko 09.12.2026: „ganze Infrastruktur … Schienennetz“, wie in der alten Zittauer Welt).
# Quelle: Overture Maps transportation/segment (subtype rail) + base/infrastructure (Bahnhöfe, Haltepunkte, Bahnsteige), OSM-abgeleitet (ODbL), Release 2026-11-18:
#   OVBB=14.28,15.06,50.795,51.27 python3 ovh.py release/<R>/theme=transportation/type=segment/ /tmp/ov/seg.parquet id,bbox,subtype,class,subclass,geometry,road_flags,rail_flags,names,level_rules,connectors
#   OVBB=… python3 ovh.py release/<R>/theme=base/type=infrastructure/ /tmp/ov/infra.parquet id,bbox,subtype,class,names,geometry,source_tags      (ovh.py = overture_holen.py mit Rechteck aus OVBB)
# Ausgabe quelle/regionen/nord/bahn.bin (gzip). Alles, was längs der Strecke global ist (Höhenprofil mit höchstens 2 % Neigung, Brücken waagerecht, Kreuzungen mit
# Straßen: Bahnübergang = Straßenhöhe, Bahnbrücke ≥ 6,4 m über der Straße, Straßenbrücke ≥ 6,6 m über dem Gleis, Zwillingsgleise gleich hoch, Fahrwege für Züge),
# wird hier vorab gerechnet. Das Spiel baut nur die Stücke im Umkreis des Fahrers.
#   0.480.0: mit DGM=<Ordner aus zittau_dgm_holen.py> liegen die Gleise auf der Höhe des amtlichen Laserscans (vorher geglättetes 25-m-Gelände, bis 14 m daneben, Bahndamm doppelt gerechnet)
# Gleise im Zittau-Rechteck (ZREG) und bis 20 m neben den Zittauer Gleisen (zgdb.json, zsb.json) entfallen: dort gilt weiter ZSB.
import sys, os, math, gzip, json, struct, collections, base64
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_nord import xz, X0, Z0, X1, Z1, OD, ZREG
import pyarrow.parquet as pq
import shapely
from shapely import wkb
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree

Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
STEP = 5.0
GS = {'n': 0.020, 's': 0.040}   # höchste Neigung Normal-/Schmalspur
OVD = os.environ.get('OVD', '/tmp/ov')

# ---------- Höhe wie gdemH0 im Spiel (Zittau-Raster, außerhalb dem.bin), Spielhöhe = NN - 300 ----------
def load_dems():
    d = json.load(open(os.path.join(Q, 'zg2', 'zg_net.json')))['dem']
    raw = np.frombuffer(base64.b64decode(d['d']), '<i2').astype(np.int64).reshape(d['nz'], d['nx']); ZH = np.cumsum(raw, axis=1) / 10.0
    b = gzip.open(os.path.join(OD, 'dem.bin')).read(); m, x0, z0, c, nx, nz = struct.unpack('<4sffiii', b[:24])
    R = np.frombuffer(b[24:24 + nx * nz * 2], '<i2').reshape(nz, nx).astype(np.int64).cumsum(axis=1) / 10.0
    return dict(z=d, ZH=ZH, cell=d.get('cell', 25), r=dict(x0=x0, z0=z0, c=c, nx=nx, nz=nz, H=R))
DM = None; LS = None   # LS = Laserscan
def H(x, z):
    d = DM['z']; c = DM['cell']; ZH = DM['ZH']
    if d['x0'] <= x <= d['x0'] + (d['nx'] - 1) * c and d['z0'] <= z <= d['z0'] + (d['nz'] - 1) * c:
        gx = min((x - d['x0']) / c, d['nx'] - 1.001); gz = min((z - d['z0']) / c, d['nz'] - 1.001); i = int(gx); j = int(gz); fx = gx - i; fz = gz - j
        return (ZH[j, i] * (1 - fx) + ZH[j, i + 1] * fx) * (1 - fz) + (ZH[j + 1, i] * (1 - fx) + ZH[j + 1, i + 1] * fx) * fz
    r = DM['r']; gx = min(max((x - r['x0']) / r['c'], 0), r['nx'] - 1.001); gz = min(max((z - r['z0']) / r['c'], 0), r['nz'] - 1.001); i = int(gx); j = int(gz); fx = gx - i; fz = gz - j; Hh = r['H']
    return (Hh[j, i] * (1 - fx) + Hh[j, i + 1] * fx) * (1 - fz) + (Hh[j + 1, i] * (1 - fx) + Hh[j + 1, i + 1] * fx) * fz

def auffuellen(h, x, z):   # Täler unter Talbrücken: kein Gleis ist steiler als 3 %; nicht über 400 m (Kippen bei Turów) und nicht im Steinbruch bei Königshain
    from scipy import ndimage as nd
    u = h.copy(); n = len(h)
    for i in range(1, n): u[i] = max(u[i], u[i - 1] - 0.03 * STEP)
    for i in range(n - 2, -1, -1): u[i] = max(u[i], u[i + 1] - 0.03 * STEP)
    J, m = nd.label(u - h > 0.8)
    for l in range(1, m + 1):
        w = np.where(J == l)[0]
        if len(w) * STEP > 400 or np.hypot(x[w] - 7930, z[w] + 36750).min() < 260: u[w] = h[w]
    return np.where(u - h > 0.8, u, h)
def gleishoehe(x, z, F):   # Schienenhöhe aus dem Laserscan: Lücken über das Gelände, Kerben an Brücken (auch ohne Brücken-Kennung) bis 35 m gerade überbrückt
    from scipy import ndimage as nd
    g = np.array([H(a, b) for a, b in zip(x, z)]); s = LS(x, z); ok = np.isfinite(s)
    if not ok.any(): return g
    k = np.arange(len(g)); h = np.where(ok, s, g + np.interp(k, k[ok], (s - g)[ok]) * np.exp(-np.abs(k - k[ok][np.abs(k[:, None] - k[ok][None]).argmin(1)]) / 40.0)) if len(g) < 6000 or ok.all() else np.where(ok, s, g)
    n = len(h); i = 0
    while i < n:
        if F[i] & 3:
            j = i
            while j < n and F[j] & 3: j += 1
            a, b = h[max(0, i - 3):i], h[j:min(n, j + 3)]; w = max if F[i] & 1 else min; va = w(a) if len(a) else None; vb = w(b) if len(b) else None
            if va is None: va = vb
            if vb is None: vb = va
            if va is not None: h[i:j] = np.linspace(va, vb, j - i + 2)[1:-1]
            i = j
        else: i += 1
    if n > 9:
        o = nd.grey_opening(h, 7, mode='nearest'); h = auffuellen(np.where(h - o > 0.8, o, h), x, z); c = nd.grey_closing(h, 7, mode='nearest'); h = np.where(c - h > 0.8, c, h)
    return h

def nd_label(m):
    from scipy import ndimage as nd
    return nd.label(m)[1]

def breiter(m, k):
    from scipy import ndimage as nd
    return nd.maximum_filter1d(m.astype(np.uint8), 2 * k + 1, mode='constant') > 0

def smooth1(v, sig):
    if len(v) < 3: return v.copy()
    r = max(1, int(sig * 3)); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    return np.convolve(np.pad(v, r, mode='edge'), k, 'valid')

def resamp(P, F, step=STEP):
    cum = [0.0]
    for a, b in zip(P, P[1:]): cum.append(cum[-1] + math.dist(a, b))
    L = cum[-1]; n = max(2, int(round(L / step)) + 1); out = []; fl = []; j = 0
    for i in range(n):
        s = L * i / (n - 1)
        while j < len(P) - 2 and cum[j + 1] < s: j += 1
        t = (s - cum[j]) / max(1e-9, cum[j + 1] - cum[j])
        out.append((P[j][0] + (P[j + 1][0] - P[j][0]) * t, P[j][1] + (P[j + 1][1] - P[j][1]) * t)); fl.append(F[j] & F[j + 1] if t > 0.02 and t < 0.98 else (F[j] if t <= 0.02 else F[j + 1]))
    return out, fl, L

# ---------- Straßen im Spiel: befahrbares Netz (net.json, mit Höhen) und gezeichnete Ortsstraßen (side.bin) ----------
def game_roads():
    d = json.load(open(os.path.join(OD, 'net.json'))); R = []
    for e in d['edges']:
        raw = base64.b64decode(e[5]) if e[5] else b''
        v = struct.unpack('<%dh' % (len(raw) // 2), raw); x, z, y = e[7], e[8], 0; P = []
        for i in range(0, len(v), 3):
            x += v[i]; z += v[i + 1]; y += v[i + 2]; P.append((x / 4, z / 4, y / 10))
        if len(P) >= 2: R.append(dict(k='net', P=P, w=e[6], c=e[2]))
    b = gzip.open(os.path.join(OD, 'side.bin')).read(); assert b[:4] == b'RSD1'
    nT, nM = struct.unpack('<II', b[4:12]); o = 12 + nM * 12; TT = []
    for t in range(nT):
        i, j, off, cnt = struct.unpack('<hhIH', b[o:o + 10]); o += 10; TT.append((i, j, off, cnt))
    base = o
    for (i, j, off, cnt) in TT:
        p = base + off; ox, oz = i * 500, j * 500
        for r in range(cnt):
            c, w, n = struct.unpack('<BBH', b[p:p + 4]); p += 4; P = []
            for q in range(n):
                a, bb = struct.unpack('<hh', b[p:p + 4]); p += 4; P.append((ox + a / 20, oz + bb / 20, None))
            if len(P) >= 2: R.append(dict(k='side', P=P, w=w / 10, c=c))
    return R

def zittau_pts():
    P = []
    zg = json.load(open(os.path.join(Q, 'zg2', 'zgdb.json')))
    for l in zg['lines']: P += [(p[0], p[1]) for p in l['P']]
    zs = json.load(open(os.path.join(Q, 'zsb', 'zsb.json')))
    for l in zs['lines'][:3]: P += [tuple(p) for p in l]
    return np.array(P)

def main():
    global DM, LS
    DM = load_dems()
    if os.environ.get('DGM'): from runden_steigung import dgm_fn; LS = dgm_fn(os.environ['DGM'])
    ZP = zittau_pts(); ZG = collections.defaultdict(list)
    for k, (x, z) in enumerate(ZP): ZG[(int(x // 20), int(z // 20))].append(k)
    def znear(x, z, r):
        best = None
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for k in ZG.get((int(x // 20) + a, int(z // 20) + b), ()):
                    dd = math.hypot(ZP[k][0] - x, ZP[k][1] - z)
                    if dd < r and (best is None or dd < best[0]): best = (dd, k)
        return best
    T = pq.read_table(os.path.join(OVD, 'seg.parquet'), columns=['id', 'subtype', 'class', 'geometry', 'rail_flags', 'road_flags', 'names', 'connectors']).to_pylist()
    pieces = []; st = collections.Counter()
    for r in T:
        if r['subtype'] != 'rail' or r['class'] in ('tram', 'light_rail', 'subway', 'monorail', 'funicular'): continue
        g = wkb.loads(r['geometry'])
        if g.geom_type != 'LineString': continue
        P = [xz(*c) for c in g.coords]
        cum = [0.0]
        for a, b in zip(P, P[1:]): cum.append(cum[-1] + math.dist(a, b))
        Lt = cum[-1] or 1
        F = [0] * len(P); gone = [False] * len(P)
        for f in (r['rail_flags'] or []):
            v = set(f['values'] or []); bt = f['between'] or [0, 1]
            for i in range(len(P)):
                if bt[0] - 1e-6 <= cum[i] / Lt <= bt[1] + 1e-6:
                    if 'is_abandoned' in v: gone[i] = True
                    if 'is_bridge' in v: F[i] |= 1
                    if 'is_tunnel' in v: F[i] |= 2
                    if 'is_disused' in v: F[i] |= 16
                    if 'is_passenger' in v: F[i] |= 32
        # an inneren Verbindungspunkten teilen (Abzweige mitten im Stück)
        cuts = sorted(set(round(c['at'], 6) for c in (r['connectors'] or []) if 0.0005 < c['at'] < 0.9995))
        gauge = 's' if r['class'] == 'narrow_gauge' else 'n'
        nm = (r['names'] or {}).get('primary') or ''
        # Punkte an den Teilungen einfügen
        PP = []; FF = []; GG = []
        ci = 0
        for i in range(len(P)):
            if i > 0:
                while ci < len(cuts) and cuts[ci] * Lt < cum[i] - 1e-6:
                    s = cuts[ci] * Lt
                    if s > cum[i - 1] + 1e-6:
                        t = (s - cum[i - 1]) / (cum[i] - cum[i - 1]); PP.append((P[i - 1][0] + (P[i][0] - P[i - 1][0]) * t, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * t)); FF.append(F[i - 1] & F[i]); GG.append(gone[i - 1] or gone[i]); PP.append('CUT'); FF.append(0); GG.append(False)
                    ci += 1
            PP.append(P[i]); FF.append(F[i]); GG.append(gone[i])
        # in Stücke zerlegen: Schnitt, entfallen (aufgegeben, Zittau, außerhalb)
        cur = []; cf = []; why = []
        def flush(endwhy):
            if len(cur) >= 2:
                L = sum(math.dist(a, b) for a, b in zip(cur, cur[1:]))
                if L >= 8: pieces.append(dict(P=list(cur), F=list(cf), g=gauge, nm=nm, za=why[0] if why else None, zb=endwhy))
        k = 0; prevwhy = None
        while k < len(PP):
            p = PP[k]
            if p == 'CUT':
                if not cur: k += 1; continue
                last = cur[-1]; lf = cf[-1]; flush(None); cur[:] = [last]; cf[:] = [lf]; why[:] = [None]; k += 1; continue
            x, z = p; w = None
            if GG[k]: w = 'weg'
            elif not (X0 <= x <= X1 and Z0 <= z <= Z1): w = 'rand'
            elif ZREG[0] < x < ZREG[2] and ZREG[1] < z < ZREG[3]: w = 'zittau'
            elif znear(x, z, 20): w = 'zittau'
            if w:
                if cur: flush(w); cur[:] = []; cf[:] = []; why[:] = []
                prevwhy = w
            else:
                if not cur: why[:] = [prevwhy]
                cur.append(p); cf.append(FF[k]); prevwhy = None
            k += 1
        flush(None)
        st[(gauge, r['class'])] += 1
    print('Stücke', len(pieces), dict(st))
    # an Zittauer Gleise anschließen: Ende, das wegen Zittau abgeschnitten wurde, bis 45 m an den nächsten Zittauer Gleispunkt verlängern
    nsnap = 0
    for pc in pieces:
        for end in ('a', 'b'):
            if pc['z' + end] != 'zittau': continue
            p = pc['P'][0] if end == 'a' else pc['P'][-1]; q = pc['P'][1] if end == 'a' else pc['P'][-2]
            b = znear(p[0], p[1], 45)
            if not b: continue
            zp = tuple(ZP[b[1]])
            # nur, wenn der Zittauer Punkt grob in Fortsetzungsrichtung liegt
            vx, vz = p[0] - q[0], p[1] - q[1]; wx, wz = zp[0] - p[0], zp[1] - p[1]
            if vx * wx + vz * wz <= 0: continue
            if end == 'a': pc['P'].insert(0, zp); pc['F'].insert(0, pc['F'][0])
            else: pc['P'].append(zp); pc['F'].append(pc['F'][-1])
            pc['snap' + end] = 1; nsnap += 1
    print('an Zittau angeschlossen', nsnap)
    # ---------- Ketten: Stücke über Knoten mit genau zwei Enden (gleiche Spur/Status) zusammenfügen ----------
    key = lambda p: (round(p[0] * 2), round(p[1] * 2))
    inc = collections.defaultdict(list)
    for i, pc in enumerate(pieces): inc[key(pc['P'][0])].append((i, 0)); inc[key(pc['P'][-1])].append((i, 1))
    used = [False] * len(pieces); chains = []
    def cls(pc): return (pc['g'], bool(pc['F'][len(pc['F']) // 2] & 16))
    for i0 in range(len(pieces)):
        if used[i0]: continue
        used[i0] = True; P = list(pieces[i0]['P']); F = list(pieces[i0]['F']); c0 = cls(pieces[i0]); sa = pieces[i0].get('snapa'); sb = pieces[i0].get('snapb'); nm = pieces[i0]['nm']
        for direction in (1, 0):
            while True:
                endp = P[-1] if direction else P[0]; L = inc[key(endp)]
                if len(L) != 2: break
                nxt = [(j, e) for (j, e) in L if not used[j]]
                if len(nxt) != 1 or cls(pieces[nxt[0][0]]) != c0: break
                j, e = nxt[0]; used[j] = True; Q2 = pieces[j]['P']; F2 = pieces[j]['F']
                if direction:
                    if e == 1: Q2 = Q2[::-1]; F2 = F2[::-1]; sb = pieces[j].get('snapa')
                    else: sb = pieces[j].get('snapb')
                    P += Q2[1:]; F += F2[1:]
                else:
                    if e == 0: Q2 = Q2[::-1]; F2 = F2[::-1]; sa = pieces[j].get('snapb')
                    else: sa = pieces[j].get('snapa')
                    P = Q2[:-1] + P; F = F2[:-1] + F
                nm = nm or pieces[j]['nm']
        chains.append(dict(P=P, F=F, g=c0[0], dis=c0[1], sa=sa, sb=sb, nm=nm))
    print('Ketten', len(chains))
    # auf 5 m legen
    for c in chains:
        c['P'], c['F'], c['L'] = resamp(c['P'], c['F'])
        c['x'] = np.array([p[0] for p in c['P']]); c['z'] = np.array([p[1] for p in c['P']]); c['F'] = np.array(c['F'], dtype=np.int32)
    chains = [c for c in chains if c['L'] >= 12]
    km = collections.Counter()
    for c in chains: km[(c['g'], c['dis'])] += c['L'] / 1000
    print('km', {k: round(v, 1) for k, v in km.items()})
    # ---------- Kreuzungen mit Straßen des Spiels ----------
    RD = game_roads(); print('Spielstraßen', len(RD))
    RG = collections.defaultdict(list)
    for ri, r in enumerate(RD):
        P = r['P']
        for q in range(len(P) - 1):
            a, b = P[q], P[q + 1]
            for gx in range(int(min(a[0], b[0]) // 40), int(max(a[0], b[0]) // 40) + 1):
                for gz in range(int(min(a[1], b[1]) // 40), int(max(a[1], b[1]) // 40) + 1): RG[(gx, gz)].append((ri, q))
    # Overture-Straßen mit Brücken-/Tunnel-Flag (um die Art der Kreuzung zu bestimmen)
    OB = []
    for r in T:
        if r['subtype'] != 'road': continue
        fl = r['road_flags'] or []
        if not any(set(f['values'] or []) & {'is_bridge', 'is_tunnel'} for f in fl): continue
        g = wkb.loads(r['geometry'])
        if g.geom_type != 'LineString': continue
        P = [xz(*c) for c in g.coords]; cum = [0.0]
        for a, b in zip(P, P[1:]): cum.append(cum[-1] + math.dist(a, b))
        Lt = cum[-1] or 1; segs = []
        for f in fl:
            v = set(f['values'] or []); bt = f['between'] or [0, 1]
            if 'is_bridge' in v or 'is_tunnel' in v:
                pts = [P[i] for i in range(len(P)) if bt[0] - 1e-6 <= cum[i] / Lt <= bt[1] + 1e-6]
                # Endpunkte des Bereichs genau einsetzen
                def at(f_):
                    s = f_ * Lt
                    for i in range(len(P) - 1):
                        if cum[i] <= s <= cum[i + 1]:
                            t = (s - cum[i]) / max(1e-9, cum[i + 1] - cum[i]); return (P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t)
                    return P[-1]
                pts = [at(bt[0])] + pts + [at(bt[1])]
                if len(pts) >= 2: OB.append((LineString(pts), 'b' if 'is_bridge' in v else 't'))
    obT = STRtree([g for g, _ in OB])
    def seg_x(a, b, c, d):
        r_x, r_z = b[0] - a[0], b[1] - a[1]; s_x, s_z = d[0] - c[0], d[1] - c[1]; den = r_x * s_z - r_z * s_x
        if abs(den) < 1e-9: return None
        t = ((c[0] - a[0]) * s_z - (c[1] - a[1]) * s_x) / den; u = ((c[0] - a[0]) * r_z - (c[1] - a[1]) * r_x) / den
        if 0 <= t <= 1 and 0 <= u <= 1: return t, u
        return None
    X = []   # Kreuzungen
    for ci, c in enumerate(chains):
        x, z = c['x'], c['z']
        for i in range(len(x) - 1):
            a = (x[i], z[i]); b = (x[i + 1], z[i + 1]); seen = set()
            for gx in range(int(min(a[0], b[0]) // 40), int(max(a[0], b[0]) // 40) + 1):
                for gz in range(int(min(a[1], b[1]) // 40), int(max(a[1], b[1]) // 40) + 1):
                    for (ri, q) in RG.get((gx, gz), ()):
                        if (ri, q) in seen: continue
                        seen.add((ri, q)); r = RD[ri]; p0, p1 = r['P'][q], r['P'][q + 1]
                        h = seg_x(a, b, p0, p1)
                        if not h: continue
                        t, u = h; px, pz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                        ry = (p0[2] + (p1[2] - p0[2]) * u) if r['k'] == 'net' else None
                        rl = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1
                        X.append(dict(ci=ci, i=i + t, x=px, z=pz, ri=ri, k=r['k'], w=r['w'], rc=r['c'], ry=ry, rtx=(p1[0] - p0[0]) / rl, rtz=(p1[1] - p0[1]) / rl))
    # doppelte (gleiche Straße mehrfach dicht beieinander) zusammenfassen
    X.sort(key=lambda q: (q['ci'], q['i'])); X2 = []
    for q in X:
        if X2 and X2[-1]['ci'] == q['ci'] and abs(X2[-1]['i'] - q['i']) < 2.5 and X2[-1]['ri'] == q['ri']: continue
        X2.append(q)
    X = X2
    nt = collections.Counter()
    for q in X:
        c = chains[q['ci']]; i = int(round(q['i'])); i = min(max(i, 0), len(c['F']) - 1)
        rail_br = bool(c['F'][max(0, i - 1):i + 2].max() & 1); rail_tu = bool(c['F'][max(0, i - 1):i + 2].max() & 2)
        road_br = road_tu = False
        for j in obT.query(Point(q['x'], q['z']).buffer(6)):
            g, t = OB[j]
            if g.distance(Point(q['x'], q['z'])) < 6:
                if t == 'b': road_br = True
                else: road_tu = True
        if rail_br or road_tu: q['t'] = 'over'
        elif road_br or rail_tu: q['t'] = 'under'
        else: q['t'] = 'level'
        if q['ry'] is None:
            q['ry'] = H(q['x'], q['z'])
            if LS and q['t'] != 'level':   # Straße unter der Bahnbrücke = Boden an der Kreuzung (das Raster trägt dort den Bahndamm); Straße über dem Gleis = Mitte aus 20 m davor und dahinter
                e = [0.0] if q['t'] == 'over' else [-20.0, 20.0]; v = LS(q['x'] + np.array(e) * q['rtx'], q['z'] + np.array(e) * q['rtz'])
                if np.isfinite(v).all(): q['ry'] = float(v.mean()); q['ls'] = 1
        if LS and q['t'] == 'level':   # ohne Brücken-Kennung, aber in Wirklichkeit auf zwei Höhen
            if 'hr' not in c: c['hr'] = gleishoehe(c['x'], c['z'], c['F'])
            v = float(LS(np.array([q['x']]), np.array([q['z']]))[0]) if q['k'] == 'side' else q['ry']; d = float(c['hr'][i]) - v
            if np.isfinite(d) and d > (2.0 if q['k'] == 'side' else 3.2):
                q['t'] = 'over'; q['ry'] = v; q['ls'] = 1; nt['ohne Kennung, Gleis oben'] += 1; tx, tz = c['x'][min(i + 1, len(c['x']) - 1)] - c['x'][max(0, i - 1)], c['z'][min(i + 1, len(c['x']) - 1)] - c['z'][max(0, i - 1)]
                sa = max(0.35, abs(q['rtx'] * tz - q['rtz'] * tx) / (math.hypot(tx, tz) or 1)); m = int(math.ceil((max(q['w'], 4) / 2 / sa + 1.5) / STEP)); c['F'][max(0, i - m):i + m + 1] |= 1; del c['hr']
            elif np.isfinite(d) and d < -3.5: q['t'] = 'under'; q['ry'] = v; q['ls'] = 1; nt['ohne Kennung, Gleis unten'] += 1
        nt[(q['t'], q['k'])] += 1
    if LS: print('Kreuzungen aus dem Laserscan', {k: v for k, v in nt.items() if isinstance(k, str)})
    # Uneinheitliche Daten: Nebengleis ohne Brücken-Flag unter derselben Straße wie ein Hauptgleis mit Brücke → gleiche Art; Ortsstraße dicht neben befahrbarer Straße am selben Gleis entfällt
    XG = collections.defaultdict(list)
    for q in X: XG[(int(q['x'] // 30), int(q['z'] // 30))].append(q)
    nre = 0
    for q in X:
        if q['t'] != 'level': continue
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for o in XG.get((int(q['x'] // 30) + a, int(q['z'] // 30) + b), ()):
                    if o['t'] != 'level' and (o['ri'] == q['ri'] or (o['k'] == q['k'] == 'net' and abs(o['ry'] - q['ry']) < 1.5)) and math.hypot(o['x'] - q['x'], o['z'] - q['z']) < 30:
                        q['t'] = o['t']; nre += 1; break
                if q['t'] != 'level': break
            if q['t'] != 'level': break
    drop = set()
    for q in X:
        if q['t'] == 'level' and q['k'] == 'side':
            for o in X:
                if o is not q and o['ci'] == q['ci'] and o['k'] == 'net' and abs(o['i'] - q['i']) * STEP < 22: drop.add(id(q)); break
    X = [q for q in X if id(q) not in drop]
    print('Kreuzungen umgestuft', nre, 'Ortsstraßen-Übergänge neben Hauptstraße entfallen', len(drop))
    nt = collections.Counter((q['t'], q['k']) for q in X)
    print('Kreuzungen', dict(nt))
    # ---------- Höhen ----------
    ends = collections.defaultdict(list)
    for ci, c in enumerate(chains):
        F = c['F']; h = gleishoehe(c['x'], c['z'], F) if LS else np.array([H(x, z) for x, z in zip(c['x'], c['z'])])
        # Brücken/Tunnel: geradlinig zwischen den Enden
        i = 0; n = len(h)
        while i < n:
            if F[i] & 3 and not LS:
                j = i
                while j < n and F[j] & 3: j += 1
                a, b = max(0, i - 1), min(n - 1, j)
                if F[i] & 1 and not F[i] & 2:   # Brücke: über den höchsten Punkt der Enden (Talbrücke waagerecht)
                    h[a:b + 1] = np.linspace(h[a], h[b], b - a + 1)
                else: h[a:b + 1] = np.linspace(h[a], h[b], b - a + 1)
                i = j
            else: i += 1
        c['h0'] = h.copy()
        ends[key((c['x'][0], c['z'][0]))].append((ci, 0)); ends[key((c['x'][-1], c['z'][-1]))].append((ci, 1))
    for rnd in range(4 if LS else 0):   # Talbrücke über mehrere Stücke: am Knoten gilt die höchste Seite
        for k, L in ends.items():
            v = max(chains[ci]['h0'][-e] for ci, e in L)
            for ci, e in L: chains[ci]['h0'][-e] = v
        for c in chains: c['h0'] = auffuellen(c['h0'], c['x'], c['z'])
    if LS:   # Lücke im Damm ab 2 m Tiefe (5-m-Mittel) = Brücke, auch ohne Kennung (Feldweg oder Bach unten durch)
        nb = 0
        for c in chains:
            s = LS(c['x'], c['z']); m = np.isfinite(s) & (c['h0'] - np.where(np.isfinite(s), s, 0) > 2.0) & ((c['F'] & 2) == 0)
            if not m.any(): continue
            m = breiter(m, 1) | breiter(np.isfinite(s) & (c['h0'] - np.where(np.isfinite(s), s, 0) > 5), 3)   # hohe Widerlager stehen senkrecht: 15 m weiter, sonst rutscht die Böschung auf den Weg darunter
            m &= (c['F'] & 2) == 0; nb += int(nd_label(m & ((c['F'] & 1) == 0))); c['F'][m] |= 1
        print('Bahnbrücken ohne Kennung aus dem Laserscan', nb)
    for c in chains: c['y'] = smooth1(c['h0'], (15 if LS else 50) / STEP)
    XC = collections.defaultdict(list)
    for q in X: XC[q['ci']].append(q)
    def envelope(c, lo, hi, g):   # Abweichung am Zwangspunkt weich auslaufen lassen (Rampe höchstens ca. g)
        y = c['y']; n = len(y); s = np.arange(n) * c['L'] / max(1, n - 1)
        eq = {i for i, _ in lo} & {i for i, _ in hi}
        for it in range(4):
            for (i, v) in lo:
                d = v - y[i]
                if i in eq or d > 0.01:
                    R = max(100.0, 1.5 * abs(d) / g); w = np.clip(1 - np.abs(s - s[i]) / R, 0, 1); y[:] = y + d * w * w * (3 - 2 * w)
            for (i, v) in hi:
                if i in eq: continue
                d = v - y[i]
                if d < -0.01:
                    R = max(100.0, 1.5 * abs(d) / g); w = np.clip(1 - np.abs(s - s[i]) / R, 0, 1); y[:] = y + d * w * w * (3 - 2 * w)
    def constraints(ci):
        c = chains[ci]; lo = []; hi = []
        for q in XC[ci]:
            i = int(round(q['i'])); i = min(max(i, 0), len(c['y']) - 1)
            if q['t'] == 'level':
                if LS and q['k'] == 'side' and abs(c['h0'][i] - q['ry']) > 1.2: q['ry'] = float(c['h0'][i])   # Ortsstraße folgt dem 25-m-Gelände, das den Bahndamm nicht kennt: Gleis bleibt auf echter Höhe, der Übergang wird im Spiel angerampt
                lo.append((i, q['ry'])); hi.append((i, q['ry']))
            elif q['t'] == 'over': lo.append((i, q['ry'] + ((5.2 if q['k'] == 'side' else 6.0) if LS else 6.4)))
            else:
                deck = q['ry'] + (2.0 if q['k'] == 'side' and not q.get('ls') else 0.0); q['deck'] = deck; hi.append((i, deck - (6.2 if LS else 6.6)))
        return lo, hi
    def pin(ci, ny, ra_max=300.0):
        c = chains[ci]; y = c['y']; n = len(y); s = np.arange(n) * c['L'] / max(1, n - 1); ra = min(c['L'] * 0.5, ra_max)
        ka = key((c['x'][0], c['z'][0])); kb = key((c['x'][-1], c['z'][-1]))
        wa = np.clip(1 - s / ra, 0, 1); wa = wa * wa * (3 - 2 * wa); wb = np.clip(1 - (c['L'] - s) / ra, 0, 1); wb = wb * wb * (3 - 2 * wb)
        ya, yb = ny.get(ka, y[0]), ny.get(kb, y[-1])
        y[:] = y + (ya - y[0]) * wa + (yb - y[-1]) * wb
    def node_y():
        ny = {}
        for k, L in ends.items():
            if len(L) < 2: continue
            ny[k] = float(np.mean([chains[ci]['y'][0 if e == 0 else -1] for ci, e in L]))
        return ny
    DBG = int(os.environ.get('DBG', '-1')); DBI = int(os.environ.get('DBI', '0'))
    def dbg(tag):
        if DBG >= 0: c = chains[DBG]; print('DBG', tag, [round(float(v), 1) for v in c['y'][max(0, DBI - 6):DBI + 7:2]], 'h0', round(float(c['h0'][DBI]), 1))
    dbg('glatt')
    for rnd in range(7):
        for ci, c in enumerate(chains):
            lo, hi = constraints(ci); envelope(c, lo, hi, 0.015)
        ny = node_y()
        if rnd < 6:
            for ci in range(len(chains)): pin(ci, ny, 300.0 if rnd == 0 else 150.0)
    mm = 0.0
    for k, L in ends.items():
        if len(L) >= 2:
            v = [chains[ci]['y'][0 if e == 0 else -1] for ci, e in L]; mm = max(mm, max(v) - min(v))
    print('größter Höhenunterschied an Knoten vor Ausgleich', round(mm, 2))
    dbg('runden')
    # Neigung begrenzen (wie export in region_nord: dort glätten, wo zu steil)
    for ci, c in enumerate(chains):
        y = c['y']; n = len(y); g = GS[c['g']] + (0.01 if LS else 0)
        lo, hi = constraints(ci); fix = set(i for i, _ in lo) | set(i for i, _ in hi) | {0, n - 1}
        for it in range(60):
            d = np.abs(np.diff(y)) / STEP
            if d.max() <= g * 1.05: break
            y2 = smooth1(y, 3); bad = np.zeros(n, bool)
            for q in np.where(d > g)[0]: bad[max(1, q - 4):min(n - 1, q + 6)] = True
            for i in fix: bad[i] = False
            y[:] = np.where(bad, y2, y)
    dbg('neigung')
    # Zwillingsgleise (bis 6 m nebeneinander, parallel): gleiche Höhe, Abstand merken (Brücken mit gemeinsamem Überbau)
    PG = collections.defaultdict(list)
    for ci, c in enumerate(chains):
        for i in range(len(c['x'])): PG[(int(c['x'][i] // 10), int(c['z'][i] // 10))].append((ci, i))
    def tang(c, i):
        a = max(0, i - 1); b = min(len(c['x']) - 1, i + 1); tx, tz = c['x'][b] - c['x'][a], c['z'][b] - c['z'][a]; l = math.hypot(tx, tz) or 1; return tx / l, tz / l
    for c in chains: c['tw'] = np.zeros(len(c['x']), dtype=np.int8)
    for it in range(2):
        newy = [c['y'].copy() for c in chains]
        for ci, c in enumerate(chains):
            for i in range(len(c['x'])):
                x, z = c['x'][i], c['z'][i]; tx, tz = tang(c, i); best = None
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        for (cj, j) in PG.get((int(x // 10) + a, int(z // 10) + b), ()):
                            if cj == ci: continue
                            d2 = chains[cj]; dx, dz = d2['x'][j] - x, d2['z'][j] - z; lat = -dx * tz + dz * tx; al = dx * tx + dz * tz
                            if abs(al) > 3.2 or abs(lat) > 6.0 or abs(lat) < 2.5: continue
                            ux, uz = tang(d2, j)
                            if abs(ux * tx + uz * tz) < 0.94: continue
                            if best is None or abs(lat) < abs(best[0]): best = (lat, cj, j)
                if best:
                    newy[ci][i] = (c['y'][i] + chains[best[1]]['y'][best[2]]) / 2
                    if it == 1: c['tw'][i] = int(max(-127, min(127, round(best[0] * 10))))
        for ci, c in enumerate(chains): c['y'] = newy[ci]
    ny = node_y()
    for ci, c in enumerate(chains):
        for e, idx in ((0, 0), (1, -1)):
            k = key((c['x'][idx], c['z'][idx]))
            if k in ny: c['y'][idx] = ny[k]
    dbg('zwilling')
    # Bahnübergänge exakt auf Straßenhöhe, Brückenfreiheit prüfen
    bad = collections.Counter()
    for q in X:
        c = chains[q['ci']]; i = int(round(q['i'])); i = min(max(i, 0), len(c['y']) - 1); y = c['y'][i]
        if q['t'] == 'level':
            if abs(y - q['ry']) > 0.6:
                bad['ue_hoehe'] += 1
                if os.environ.get('DIAG'): print('UE', round(y - q['ry'], 2), q['k'], 'kette', q['ci'], 'i', i, 'n', len(c['y']), 'L', round(c['L']), 'x', round(q['x']), round(q['z']), 'andere', [(o['t'], round(o['i'] - q['i'])) for o in XC[q['ci']] if o is not q and abs(o['i'] - q['i']) < 120])
            # Gleis um den Übergang ±2 Punkte genau auf Straßenhöhe
            for o in range(-2, 3):
                j = i + o
                if 0 <= j < len(c['y']): c['y'][j] = q['ry'] + (c['y'][j] - y) * (abs(o) / 3.0)
            q['y'] = float(q['ry'])
        elif q['t'] == 'over':
            q['y'] = float(y)
            if y - q['ry'] < 5.6:
                bad['bruecke_niedrig'] += 1
                if os.environ.get('DIAG'): print('BR', round(y - q['ry'], 2), q['k'], 'i', i, 'n', len(c['y']), 'x', round(q['x']), round(q['z']), [(o['t'], round(o['i'] - q['i'])) for o in XC[q['ci']] if o is not q and abs(o['i'] - q['i']) < 120])
        else:
            q['y'] = float(y)
            if q['deck'] - y < 6.0: bad['strassenbruecke_niedrig'] += 1
    print('Prüfung Kreuzungen', dict(bad))
    for c in chains:
        c['F'] = c['F'].copy()
    for q in X:   # Bahnübergang im Gleis markieren (keine Schwellen/Schotter in der Fahrbahn)
        c = chains[q['ci']]; i = int(round(q['i']))
        sa = abs(q['rtx'] * 0 + 1)
        for o in range(-3, 4):
            j = i + o
            if 0 <= j < len(c['F']) and q['t'] == 'level':
                c['F'][j] |= 4
    # ---------- Bahnhöfe, Haltepunkte, Bahnsteige ----------
    I = pq.read_table(os.path.join(OVD, 'infra.parquet'), columns=['subtype', 'class', 'names', 'geometry', 'source_tags']).to_pylist()
    TP = []
    for ci, c in enumerate(chains):
        for i in range(len(c['x'])): TP.append((c['x'][i], c['z'][i], ci, i))
    TPA = np.array([(a, b) for a, b, _, _ in TP]); from scipy.spatial import cKDTree
    KD = cKDTree(TPA)
    ST = []
    for r in I:
        if r['class'] not in ('railway_station', 'railway_halt'): continue
        g = wkb.loads(r['geometry']); p = g.representative_point() if g.geom_type != 'Point' else g
        x, z = xz(p.x, p.y)
        if not (X0 <= x <= X1 and Z0 <= z <= Z1) or (ZREG[0] < x < ZREG[2] and ZREG[1] < z < ZREG[3]): continue
        d, k = KD.query((x, z))
        if d > 80: continue
        tags = dict(r['source_tags'] or {})
        if tags.get('railway') in ('abandoned', 'disused') or tags.get('disused:railway'): continue
        nm = (r['names'] or {}).get('primary') or ''
        ST.append(dict(n=nm, x=round(x, 1), z=round(z, 1), k=1 if r['class'] == 'railway_station' else 2, ci=TP[k][2], i=TP[k][3]))
    print('Bahnhöfe/Haltepunkte', len(ST))
    # Bahnsteige: nur neben Gleisen (bis 12 m), nicht im Gleis (Abstand Gleismitte ≥ 1,7 m)
    trackbuf = shapely.unary_union([LineString(list(zip(c['x'], c['z']))).buffer(1.72, cap_style=2) for c in chains if not c['dis']])
    PL = []
    for r in I:
        if r['class'] != 'platform': continue
        tags = dict(r['source_tags'] or {})
        if tags.get('railway') != 'platform' and tags.get('train') != 'yes': continue
        g = wkb.loads(r['geometry'])
        if g.geom_type == 'Point': continue
        G = shapely.ops.transform(lambda lo, la, zz=None: xz(lo, la), g) if False else None
        if g.geom_type == 'LineString':
            P = [xz(*cc) for cc in g.coords]; ls = LineString(P)
            if ls.length < 15: continue
            # Bahnsteigkante: Streifen 3 m vom Gleis weg (Seite aus dem Mittelpunkt)
            m = ls.interpolate(0.5, normalized=True); d, k = KD.query((m.x, m.y))
            if d > 12: continue
            c = chains[TP[k][2]]; i = TP[k][3]; tx, tz = tang(c, i); lat = -(m.x - c['x'][i]) * tz + (m.y - c['z'][i]) * tx; sd = 1 if lat >= 0 else -1
            poly = ls.buffer(-sd * 3.2, single_sided=True, cap_style=2) if abs(lat) >= 1.6 else ls.offset_curve(sd * (1.75 - abs(lat))).buffer(-sd * 3.0, single_sided=True, cap_style=2)
        else:
            poly = shapely.geometry.shape({'type': 'Polygon', 'coordinates': [[xz(*cc) for cc in g.exterior.coords]]}) if g.geom_type == 'Polygon' else None
            if poly is None or poly.area < 20: continue
            m = poly.representative_point(); d, k = KD.query((m.x, m.y))
            if d > 15: continue
        poly = poly.difference(trackbuf)
        if poly.is_empty: continue
        polys = [poly] if poly.geom_type == 'Polygon' else [p for p in getattr(poly, 'geoms', []) if p.geom_type == 'Polygon']
        for p in polys:
            if p.area < 15: continue
            p = p.simplify(0.25); m = p.representative_point(); d, k = KD.query((m.x, m.y))
            if not (X0 <= m.x <= X1 and Z0 <= m.y <= Z1) or (ZREG[0] < m.x < ZREG[2] and ZREG[1] < m.y < ZREG[3]): continue
            c = chains[TP[k][2]]; y = float(c['y'][TP[k][3]])
            PL.append(dict(R=[[round(a, 2), round(b, 2)] for a, b in list(p.exterior.coords)[:-1]], y=round(y + 0.17 + 0.55, 2)))
    print('Bahnsteige', len(PL))
    # ---------- Fahrwege für Züge: geradeste Fortsetzung über Weichen, nur Normalspur in Betrieb ----------
    act = [ci for ci, c in enumerate(chains) if c['g'] == 'n' and not c['dis']]
    EN = collections.defaultdict(list)
    for ci in act:
        c = chains[ci]; EN[key((c['x'][0], c['z'][0]))].append((ci, 0)); EN[key((c['x'][-1], c['z'][-1]))].append((ci, 1))
    def dirv(ci, e, out=True):   # Richtung beim Verlassen des Knotens in die Kette hinein
        c = chains[ci]; n = len(c['x']); k = min(4, n - 1)
        if e == 0: a, b = 0, k
        else: a, b = n - 1, n - 1 - k
        vx, vz = c['x'][b] - c['x'][a], c['z'][b] - c['z'][a]; l = math.hypot(vx, vz) or 1; return vx / l, vz / l
    vis = set(); RUNS = []
    for ci in sorted(act, key=lambda c: -chains[c]['L']):
        if ci in vis: continue
        run = [(ci, 0)]; vis.add(ci)
        for side in (1, 0):
            while True:
                cj, rv = run[-1] if side else run[0]
                # Ende, an dem wir weiterlaufen
                if side: e = 0 if rv else 1
                else: e = 1 if rv else 0
                c = chains[cj]; idx = 0 if e == 0 else -1; k = key((c['x'][idx], c['z'][idx]))
                vin = dirv(cj, e); vin = (-vin[0], -vin[1])   # Fahrtrichtung beim Ankommen am Knoten
                best = None
                for (ck, ek) in EN.get(k, ()):
                    if ck == cj: continue
                    vo = dirv(ck, ek); dot = vin[0] * vo[0] + vin[1] * vo[1]
                    if dot < 0.82: continue
                    sc = dot + (0 if ck not in vis else -0.5) + min(chains[ck]['L'], 2000) / 20000
                    if best is None or sc > best[0]: best = (sc, ck, ek)
                if not best or best[1] in [r[0] for r in run]: break
                _, ck, ek = best
                if side: run.append((ck, 1 if ek == 1 else 0))
                else: run.insert(0, (ck, 0 if ek == 1 else 1))
                vis.add(ck)
        L = sum(chains[c]['L'] for c, _ in run)
        if L >= 3000: RUNS.append(run)
    # Halte je Fahrweg
    RJ = []
    for run in RUNS:
        s0 = 0; stops = []; pts = set((c, ) for c, _ in run)
        # Halt an jedem Bahnhof, an dem der Fahrweg auf irgendeinem Gleis bis 70 m vorbeiführt (große Bahnhöfe: Parallelgleise)
        best = {}
        for (c, rv) in run:
            cx = np.asarray(chains[c]['x']); cz = np.asarray(chains[c]['z']); n = len(cx)
            for sti, s in enumerate(ST):
                d = np.hypot(cx - s['x'], cz - s['z']); i = int(np.argmin(d))
                if d[i] < 70:
                    ii = i if not rv else n - 1 - i; ss = round(s0 + ii * chains[c]['L'] / max(1, n - 1), 1)
                    if sti not in best or d[i] < best[sti][1]: best[sti] = (ss, float(d[i]))
            s0 += chains[c]['L']
        stops = [[v[0], k] for k, v in best.items()]
        stops.sort(); RJ.append(dict(c=[c * 2 + rv for c, rv in run], L=round(s0, 1), s=stops))
    print('Fahrwege', len(RJ), 'km', round(sum(r['L'] for r in RJ) / 1000, 1), 'längster', round(max(r['L'] for r in RJ) / 1000, 1), 'Halte', sum(len(r['s']) for r in RJ))
    # ---------- Ausgabe ----------
    XO = []
    for q in X:
        if q['t'] == 'level' and q['k'] == 'side' and q['w'] < 2.5: continue
        XO.append([q['ci'], round(q['i'], 2), round(q['x'], 2), round(q['z'], 2), round(q['y'], 2), {'level': 0, 'over': 1, 'under': 2}[q['t']], 0 if q['k'] == 'net' else 1, round(q['w'], 1), round(q['rtx'], 3), round(q['rtz'], 3), round(q.get('deck', q['y']), 2), q['rc']])
    hdr = dict(src='Overture Maps transportation/segment rail + base/infrastructure 2026-11-18 (OSM, ODbL)', step=STEP, st=[[s['n'], s['x'], s['z'], s['k']] for s in ST], x=XO, pl=PL, runs=RJ,
               nm=[c['nm'] for c in chains])
    hb = json.dumps(hdr, ensure_ascii=False, separators=(',', ':')).encode()
    B = bytearray(b'RBN1' + struct.pack('<I', len(hb)) + hb + struct.pack('<I', len(chains)))
    npt = 0
    for c in chains:
        n = len(c['x']); fl = (1 if c['g'] == 's' else 0) | (2 if c['dis'] else 0) | (4 if c['sa'] else 0) | (8 if c['sb'] else 0)
        B += struct.pack('<BIiii', fl, n, round(c['x'][0] * 4), round(c['z'][0] * 4), round(c['y'][0] * 10)); npt += n
        x, z, y = round(c['x'][0] * 4), round(c['z'][0] * 4), round(c['y'][0] * 10)
        for i in range(1, n):
            nx_, nz_, ny_ = round(c['x'][i] * 4), round(c['z'][i] * 4), round(c['y'][i] * 10)
            dx, dz, dy = nx_ - x, nz_ - z, max(-32767, min(32767, ny_ - y))
            B += struct.pack('<hhh', dx, dz, dy); x, z, y = nx_, nz_, y + dy
        B += bytes(int(f) & 255 for f in c['F'])
        B += c['tw'].astype(np.int8).tobytes()
    fn = os.path.join(OD, 'bahn.bin'); open(fn, 'wb').write(gzip.compress(bytes(B), 9))
    print('bahn.bin roh', len(B), 'gz', os.path.getsize(fn), 'Punkte', npt)

if __name__ == '__main__': main()
