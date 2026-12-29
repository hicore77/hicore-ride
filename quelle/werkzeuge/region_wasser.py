#!/usr/bin/env python3
# 0.158.0 Gewässer Dreiländereck (Heiko 09.12.2026: Neiße, Spree, Berzdorfer See, Talsperre Bautzen, alle Bäche, Gräben, Teiche, im Stil von Zittau).
# Quelle: Overture Maps base/water + base/infrastructure (OSM-abgeleitet, ODbL), vorher nach /tmp/ov geladen:
#   OVBB=14.28,15.06,50.795,51.27 python3 ovh.py release/<R>/theme=base/type=water/ /tmp/ov/water.parquet id,bbox,subtype,class,names,is_salt,is_intermittent,geometry,source_tags,level
#   ... theme=base/type=infrastructure/ /tmp/ov/infra.parquet id,bbox,subtype,class,names,geometry,source_tags      (ovh.py = overture_holen.py mit Rechteck aus OVBB)
#   0.478.0: mit DGM=<Ordner aus zittau_dgm_holen.py> kommen die Spiegel der Seen aus dem amtlichen Laserscan (vorher aus dem Ufer des 25-m-Geländes)
# Ausgabe quelle/regionen/nord/wasser.bin (gzip), Aufbau siehe pack(). Alles, was im Spiel global wäre (Spiegelhöhe in Fließrichtung, Wehre, Mündungen), wird hier vorab gerechnet;
# das Spiel entpackt nur die 2-km-Kacheln um den Fahrer (Linien wie Zittau ZF, Seen als Polygone mit fester Spiegelhöhe).
import sys, os, math, gzip, json, struct, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_nord import xz, X0, Z0, X1, Z1, OD
import pyarrow.parquet as pq
import shapely
from shapely import wkb
from shapely.geometry import Polygon, MultiPolygon, box, Point, LineString
from shapely.strtree import STRtree

LCDR = (-10400, -14500, -10400 + 2100 * 10, -14500 + 2250 * 10)   # Zittauer Landbedeckung/Gewässer (ZGWAS, LCD): dort gilt weiter alles aus Zittau
TILE = 2000.0
DEF = {'Lausitzer Neiße / Nysa Łużycka': 22, 'Lužická Nisa': 16, 'Spree': 14, 'Spréva': 10, 'Löbauer Wasser': 6, 'Mandau': 9, 'Mandava': 9, 'Landwasser': 4.5, 'Czerwona Woda': 6, 'Witka': 8, 'Smědá': 10, 'Wesenitz': 6, 'Křinice': 6, 'Kamenice': 6, 'Hoyerswerdaer Schwarzwasser': 5}

def load_dem():
    b = gzip.open(os.path.join(OD, 'dem.bin')).read(); m, x0, z0, c, nx, nz = struct.unpack('<4sffiii', b[:24])
    D = np.frombuffer(b[24:24 + nx * nz * 2], '<i2').reshape(nz, nx).astype(np.int64).cumsum(axis=1)
    return dict(x0=x0, z0=z0, c=c, nx=nx, nz=nz, H=D.astype(np.float64))
DEM = None
def demH(x, z):   # wie rgDemH im Spiel (Spielhöhe = NN - 300)
    d = DEM; gx = min(max((x - d['x0']) / d['c'], 0), d['nx'] - 1.001); gz = min(max((z - d['z0']) / d['c'], 0), d['nz'] - 1.001); ix = int(gx); iz = int(gz); fx = gx - ix; fz = gz - iz; H = d['H']
    return ((H[iz, ix] * (1 - fx) + H[iz, ix + 1] * fx) * (1 - fz) + (H[iz + 1, ix] * (1 - fx) + H[iz + 1, ix + 1] * fx) * fz) / 10

def inReg(x, z): return X0 <= x <= X1 and Z0 <= z <= Z1 and not (LCDR[0] <= x <= LCDR[2] and LCDR[1] <= z <= LCDR[3])
def proj(g):
    if g.geom_type == 'LineString': return [xz(*c) for c in g.coords]
    raise ValueError(g.geom_type)

def resamp(P, W, step=4.0):   # wie resamp in zfInit (zwei Chaikin-Schritte, dann alle 4 m)
    for it in range(2):
        Q = [P[0]]; V = [W[0]] if W else None
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            Q += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
            if V is not None: V += [W[i] * 0.75 + W[i + 1] * 0.25, W[i] * 0.25 + W[i + 1] * 0.75]
        Q.append(P[-1]);
        if V is not None: V.append(W[-1])
        P = Q; W = V
    R = [P[0]]; RW = [W[0]] if W else None; need = step
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; l = math.hypot(b[0] - a[0], b[1] - a[1]); t = 0.0
        while l - t >= need:
            t += need; f = t / l; R.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            if RW is not None: RW.append(W[i] + (W[i + 1] - W[i]) * f)
            need = step
        need -= l - t
    e = P[-1]; la = R[-1]
    if len(R) < 2 or math.hypot(e[0] - la[0], e[1] - la[1]) > step * 0.35:
        R.append(e)
        if RW is not None: RW.append(W[-1])
    else: R[-1] = e
    return R, RW

def main():
    global DEM
    DEM = load_dem(); st = collections.Counter()
    T = pq.read_table('/tmp/ov/water.parquet').to_pylist()
    # ---------- Flächen: Flussflächen (nur Breite), Seen/Teiche (eigene Wasserfläche) ----------
    rivA = []; lakes = []; REG = box(X0, Z0, X1, Z1).difference(box(*LCDR))
    def pxz(poly):
        ex = [xz(*c) for c in poly.exterior.coords]; ho = [[xz(*c) for c in r.coords] for r in poly.interiors]; return Polygon(ex, ho)
    for r in T:
        g = wkb.loads(r['geometry'])
        if 'Polygon' not in g.geom_type: continue
        sub, cl = r['subtype'], r['class']
        if sub == 'human_made' or cl in ('swimming_pool', 'reflecting_pool', 'fountain'): continue
        for pg in (g.geoms if g.geom_type == 'MultiPolygon' else [g]):
            p = pxz(pg)
            if not p.is_valid: p = p.buffer(0)
            if sub in ('river', 'stream') or cl == 'river': rivA.append(p); continue
            q = p.intersection(REG)
            if q.is_empty: continue
            for qq in (q.geoms if hasattr(q, 'geoms') else [q]):
                if qq.geom_type != 'Polygon' or qq.area < 150: continue
                lakes.append((qq, sub, cl, (r['names'] or {}).get('primary') or ''))
    print('Flussflächen', len(rivA), 'Seen/Teiche', len(lakes))
    RT = STRtree(rivA); rivB = [p.boundary for p in rivA]
    LT = STRtree([l[0] for l in lakes])
    # Spiegel je See: 15-%-Wert der Uferhöhen (alle 5 m) minus 0,25 m (wie zwInit)
    LK = []; nsc = 0; DGM = None
    if os.environ.get('DGM'): from runden_steigung import dgm_fn; DGM = dgm_fn(os.environ['DGM'])
    for k, (p, sub, cl, nm) in enumerate(lakes):
        ring = p.exterior; n = max(8, int(ring.length / 5)); hs = sorted(demH(*ring.interpolate(i / n, normalized=True).coords[0]) for i in range(n))
        L = hs[min(len(hs) - 1, int(len(hs) * 0.15))] - 0.25
        if DGM is not None:   # 0.478.0 Spiegel aus dem Laserscan, wo er über dem Wasser eine ebene Fläche zeigt
            q = p.buffer(-min(5, math.sqrt(p.area) / 6)); q = p if q.is_empty else q; bx = p.bounds; sc = max(4, min(25, math.sqrt(p.area) / 12))
            XX, ZZ = np.meshgrid(np.arange(bx[0], bx[2], sc), np.arange(bx[1], bx[3], sc)); XX = XX.ravel(); ZZ = ZZ.ravel(); i = shapely.contains_xy(q, XX, ZZ); h = DGM(XX[i], ZZ[i]) if i.sum() > 2 else np.zeros(0); h = h[np.isfinite(h)]
            if len(h) > 2 and np.percentile(h, 90) - np.percentile(h, 10) < 0.8: L = float(np.median(h)); nsc += 1
        ps = p.simplify(1.2 if p.area < 2e5 else 2.5, preserve_topology=True)
        if ps.is_empty or ps.geom_type != 'Polygon': ps = p
        LK.append(dict(p=ps, L=L, sub=sub, nm=nm, a=p.area))
    print('Seespiegel aus dem Laserscan', nsc, 'von', len(LK))
    # ---------- Linien ----------
    tunEnds = set(); ways = []
    for r in T:
        if r['subtype'] not in ('river', 'stream', 'canal'): continue
        g = wkb.loads(r['geometry'])
        if g.geom_type != 'LineString': continue
        stg = dict(r['source_tags'] or []); cl = r['class']
        tun = (r['level'] or 0) < 0 or stg.get('tunnel') in ('culvert', 'yes', 'flooded', 'building_passage') or stg.get('location') == 'underground' or stg.get('covered') == 'yes'
        cs = list(g.coords); a = (round(cs[0][0], 7), round(cs[0][1], 7)); b = (round(cs[-1][0], 7), round(cs[-1][1], 7))
        if tun: tunEnds.add(a); tunEnds.add(b); continue
        nm = (r['names'] or {}).get('primary') or ''
        wd = None
        try: wd = float(str(stg.get('width', '')).replace(',', '.').split()[0])
        except Exception: pass
        ways.append(dict(riv=r['subtype'] == 'river', gr=cl in ('ditch', 'drain'), cn=cl == 'canal', nm=nm, P=[xz(*c) for c in cs], a=a, b=b, inter=bool(r['is_intermittent']) or stg.get('intermittent') == 'yes', wd=wd, used=False))
    byA = collections.defaultdict(list); byB = collections.defaultdict(list)
    for w in ways: byA[w['a']].append(w); byB[w['b']].append(w)
    lines = []
    for w in ways:
        if w['used']: continue
        cur = w; seen = {id(w)}
        while True:
            prev = [q for q in byB[cur['a']] if not q['used'] and q['riv'] == cur['riv'] and q['gr'] == cur['gr'] and q['nm'] == cur['nm'] and id(q) not in seen]
            if len(prev) != 1: break
            cur = prev[0]; seen.add(id(cur))
        ch = [cur]; cur['used'] = True
        while True:
            nx = [q for q in byA[ch[-1]['b']] if not q['used'] and q['riv'] == cur['riv'] and q['gr'] == cur['gr'] and q['nm'] == cur['nm']]
            if not nx: break
            ch.append(nx[0]); nx[0]['used'] = True
        P = list(ch[0]['P'])
        for q in ch[1:]: P += q['P'][1:]
        wds = [q['wd'] for q in ch if q['wd']]
        lines.append(dict(gr=ch[0]['gr'], cn=ch[0]['cn'], riv=ch[0]['riv'], nm=ch[0]['nm'], P=P, ta=ch[0]['a'] in tunEnds, tb=ch[-1]['b'] in tunEnds, inter=all(q['inter'] for q in ch), wd=(sum(wds) / len(wds)) if wds else None))
    names = ['']; out = []
    def bankd(p):
        pt = Point(p); best = 1e9
        for i in RT.query(pt, predicate='dwithin', distance=40): best = min(best, rivB[i].distance(pt))
        return best
    L_ = lambda P: sum(math.dist(P[i], P[i + 1]) for i in range(len(P) - 1))
    for ln in lines:
        def flush(run, first, last):
            if len(run) < 2 or L_(run) < (30 if ln['riv'] else 60): return
            fl = (1 if ln['riv'] else 0) | (2 if (ln['ta'] and first) else 0) | (4 if (ln['tb'] and last) else 0) | (8 if ln['inter'] else 0)
            if ln['nm'] not in names: names.append(ln['nm'])
            w0 = ln['wd'] if (ln['wd'] and 0.3 <= ln['wd'] <= 60) else DEF.get(ln['nm'], 9 if ln['riv'] else 4 if ln['cn'] else 0.8 if ln['gr'] else (1.8 if ln['nm'] else 1.2))
            ws = None
            if ln['riv']:
                ws = []
                for q, p in enumerate(run):   # Breite quer zur Linie: Abstand zum linken + rechten Ufer der Flussfläche (sonst 2 × nächster Uferabstand)
                    b = bankd(p)
                    if b >= 40: ws.append(w0); continue
                    a = run[max(0, q - 1)]; c = run[min(len(run) - 1, q + 1)]; dx = c[0] - a[0]; dz = c[1] - a[1]; l = math.hypot(dx, dz) or 1; nx = -dz / l; nz = dx / l; dd = []
                    for sg in (-1, 1):
                        ray = LineString([p, (p[0] + nx * sg * 90, p[1] + nz * sg * 90)]); best = None
                        for i in RT.query(ray):
                            x = rivB[i].intersection(ray)
                            if x.is_empty: continue
                            for g in (x.geoms if hasattr(x, 'geoms') else [x]):
                                for cc in g.coords:
                                    d = math.hypot(cc[0] - p[0], cc[1] - p[1])
                                    if best is None or d < best: best = d
                        dd.append(best)
                    w = (dd[0] + dd[1]) if (dd[0] is not None and dd[1] is not None) else 2 * b
                    ws.append(min(70, max(4, w)))
                for it in range(2):
                    s = ws[:]
                    for i in range(len(ws)): a = sorted(s[max(0, i - 2):i + 3]); ws[i] = a[len(a) // 2]
            P, W = resamp(run, ws, 4.0)
            if len(P) < 3: return
            out.append(dict(fl=fl, ni=names.index(ln['nm']), w0=w0, riv=ln['riv'], P=P, W=W, nm=ln['nm']))
            st['km riv' if ln['riv'] else 'km graben' if ln['gr'] else 'km bach'] += L_(P) / 1000
        run = []; first = True
        for p in ln['P']:
            if inReg(*p): run.append(p)
            else: flush(run, first, False); run = []; first = False
        flush(run, first, True)
    print('Linien', len(out), {k: round(v) for k, v in st.items()})
    # ---------- Spiegelhöhe je Linie (wie zfInit, aber am Stück und vorab) ----------
    for s in out:
        P = s['P']; n = len(P); riv = s['riv']; w0 = s['w0']
        gy = np.array([demH(*p) for p in P])
        b = gy.copy()   # wie im Spiel: zweimal Mittel über ±5 Punkte (am Rand nur die vorhandenen)
        for it in range(2):
            o = np.empty(n)
            for i in range(n): a0 = max(0, i - 5); a1 = min(n, i + 6); o[i] = b[a0:a1].mean()
            b = o
        sm = b
        Dp = 1.5 if riv else min(0.6, 0.3 + 0.1 * w0); dep = 0.55 if riv else 0.2 + 0.06 * w0
        tg = sm - Dp
        inL = np.zeros(n, bool)
        for i, p in enumerate(P):
            pt = Point(p)
            for k in LT.query(pt):
                if LK[k]['p'].contains(pt): inL[i] = True; tg[i] = min(tg[i], LK[k]['L']); break
        WY = np.empty(n); pv = 1e9
        for i in range(n):
            v = min(tg[i], pv)
            if v < tg[i] - 1.5: v = tg[i] - 1.5
            WY[i] = v; pv = v
        for it in range(2):
            bb = WY.copy()
            for i in range(1, n - 1): WY[i] = min((bb[i - 1] + 2 * bb[i] + bb[i + 1]) / 4, tg[i])
        for i in range(1, n):
            if WY[i] > WY[i - 1]: WY[i] = WY[i - 1]
        s.update(sm=sm, WY=WY, WB=WY.copy(), inL=inL, dep=dep, SS=np.concatenate([[0], np.cumsum([math.dist(P[i], P[i + 1]) for i in range(n - 1)])]))
    # ---------- Wehre, Sohlrampen, Wasserfälle (Overture infrastructure weir/dam, water waterfall) ----------
    WRL = []
    for r in pq.read_table('/tmp/ov/infra.parquet', columns=['subtype', 'class', 'geometry', 'source_tags', 'names']).to_pylist():
        if r['subtype'] != 'water' or r['class'] not in ('weir', 'dam'): continue
        g = wkb.loads(r['geometry']); stg = dict(r['source_tags'] or [])
        c = g.centroid; x, z = xz(c.x, c.y); h = 0
        try: h = float(str(stg.get('height', '0')).replace(',', '.').split()[0])
        except Exception: h = 0
        WRL.append(dict(k='d' if r['class'] == 'dam' else ('r' if stg.get('weir') in ('step', 'ramp') or stg.get('waterway') == 'ramp' else 'w'), h=h, x=x, z=z, way=g.geom_type != 'Point', on=False))
    for r in T:
        if r['class'] == 'waterfall':
            g = wkb.loads(r['geometry']); x, z = xz(g.x, g.y); WRL.append(dict(k='f', h=0, x=x, z=z, way=False, on=False))
    WRL = [w for w in WRL if inReg(w['x'], w['z'])]
    wt = STRtree([Point(w['x'], w['z']) for w in WRL]) if WRL else None
    nW = 0
    for s in out:
        P = s['P']; n = len(P); riv = s['riv']; WY = s['WY']; HW = [w / 2 for w in s['W']] if s['W'] else [s['w0'] / 2] * n; R = []
        if not wt: s['WR'] = []; continue
        ls = LineString(P)
        for k in wt.query(ls, predicate='dwithin', distance=40):
            w = WRL[k]
            if w['on']: continue
            bi, bd = -1, 1e9
            for i in range(1, n - 2):
                d = math.hypot(P[i][0] - w['x'], P[i][1] - w['z'])
                if d < bd: bd = d; bi = i
            if bi < 0 or bd > (HW[bi] + (10 if w['way'] else 7) if riv else 4 + s['w0'] * 1.5): continue
            w['on'] = True; h = min(w['h'], 6) if w['h'] > 0 else (1.6 if riv else 2.4) if w['k'] == 'f' else 1.5 if w['k'] == 'd' else (0.6 if riv else 0.4) if w['k'] == 'r' else (1.1 if riv else 0.6)
            R.append([bi, h, w['k'], 14 if w['k'] == 'r' else 4])
        R.sort(key=lambda a: -a[0]); SS = s['SS']; sm = s['sm']
        for i, h, k, L in R:
            D0 = WY[min(n - 1, i + 1)]; C = D0 + h
            for q in range(i, -1, -1):
                d = SS[min(n - 1, i + 1)] - SS[q]; f = min(1, d / L); cap = sm[q] - (0.45 if riv else 0.2); v = min(D0 + h * f, max(cap, WY[q]))
                if WY[q] >= C or d > 900: break
                if v > WY[q]: WY[q] = v
        s['WR'] = R; nW += len(R)
    print('Wehre', len(WRL), 'gesetzt', nW)
    # ---------- Mündungen (wie zfJunctions) ----------
    G = collections.defaultdict(list); C = 12
    for si, s in enumerate(out):
        for i, p in enumerate(s['P']): G[(int(p[0] // C), int(p[1] // C))].append((si, i))
    def hw(s, j): return (s['W'][j] / 2) if s['W'] else s['w0'] / 2
    def near(si, x, z):
        b = None; bd = 1e9; cx = int(x // C); cz = int(z // C)
        for a in range(-2, 3):
            for c in range(-2, 3):
                for (t, j) in G.get((cx + a, cz + c), ()):
                    if t == si: continue
                    tt = out[t]; d = math.hypot(tt['P'][j][0] - x, tt['P'][j][1] - z) - hw(tt, j)
                    if d < bd: bd = d; b = (t, j)
        return b if bd < 2.5 else None
    ju = collections.Counter()
    for it in range(3):
        for si, s in enumerate(out):
            n = len(s['P']); e = n - 1; WY = s['WY']
            if not (s['fl'] & 4):
                b = near(si, *s['P'][e])
                if b:
                    tg = out[b[0]]['WY'][b[1]]
                    if WY[e] < tg - 0.02:
                        if tg - WY[e] > 2.5: ju['zu gross'] += 1
                        else:
                            i = e
                            while i >= 0 and WY[i] < tg: WY[i] = tg; i -= 1
                            ju['ende angehoben'] += 1
            if not (s['fl'] & 2):
                b = near(si, *s['P'][0])
                if b:
                    tg = out[b[0]]['WY'][b[1]]
                    if WY[0] > tg + 0.02:
                        if WY[0] - tg > 2.5: ju['zu gross'] += 1
                        else:
                            i = 0
                            while i < n and WY[i] > tg: WY[i] = tg; i += 1
                            ju['anfang gesenkt'] += 1
    for s in out:
        WY = s['WY']
        for i in range(1, len(WY)):
            if WY[i] > WY[i - 1]: WY[i] = WY[i - 1]
        s['WB'] = np.minimum(s['WB'], WY)
    print('Mündungen', dict(ju))
    BR = bruecken(out, T)
    for s in out:
        WY = s['WY']
        for i in range(1, len(WY)):
            if WY[i] > WY[i - 1]: WY[i] = WY[i - 1]
        s['WB'] = np.minimum(s['WB'], WY)
    pack(out, names, LK, WRL, BR)

# Brücken der gezeichneten Straßen (Ortsstraßen, Autobahn) und Fuß-/Radwegbrücken über Flüsse: side.bin lässt Brückenstücke aus (dort passt das Gelände nicht), hier kommen sie als Bauwerk.
# Nur Brücken über Wasser (die übrigen gehören zur Bahn-/Infrastruktur-Version). Spiegel darunter mindestens 1,6 m unter der niedrigeren Brückenrampe.
BRK = {'residential': (1, 5.5), 'unclassified': (1, 5.0), 'living_street': (1, 4.0), 'motorway': (2, 8.0), 'footway': (3, 3.0), 'cycleway': (3, 3.0), 'pedestrian': (3, 4.0), 'path': (3, 2.5)}
def bruecken(out, T):
    import shapely.ops
    from shapely.ops import substring
    wl = []; wk = []
    for r in T:
        if r['subtype'] in ('human_made',) or r['class'] in ('swimming_pool', 'fountain', 'spring', 'waterfall'): continue
        g = wkb.loads(r['geometry'])
        if g.geom_type == 'Point': continue
        try: gg = shapely.ops.transform(lambda x, y, z=None: xz(x, y), g)
        except Exception: continue
        wl.append(gg); wk.append(r['subtype'] == 'river' or r['class'] == 'river')
    WT = STRtree(wl)
    S = pq.read_table('/tmp/ov/seg.parquet', columns=['subtype', 'class', 'subclass', 'geometry', 'road_flags']).to_pylist()
    BR = []; stc = collections.Counter()
    for r in S:
        if r['subtype'] != 'road' or r['class'] not in BRK: continue
        rf = r['road_flags'] or []
        rng = [f['between'] or [0, 1] for f in rf if 'is_bridge' in (f['values'] or [])]
        if not rng: continue
        if r['class'] == 'motorway' and r['subclass'] not in (None, 'link'): continue
        g = wkb.loads(r['geometry'])
        for a, b in rng:
            part = substring(g, a, b, normalized=True)
            if part.geom_type != 'LineString' or len(part.coords) < 2: continue
            P = [xz(*c) for c in part.coords]
            if not all(inReg(*p) for p in (P[0], P[-1])): continue
            L = LineString(P)
            if L.length < 4 or L.length > 400: continue
            hit = [i for i in WT.query(L) if wl[i].intersects(L)]
            if not hit: continue
            k, w = BRK[r['class']]
            if k == 3 and (not any(wk[i] for i in hit) or L.length < 15): continue   # Fuß-/Radwegbrücken nur über Flüsse (Wahrzeichen wie die Altstadtbrücke Görlitz)
            ya = demH(*P[0]); yb = demH(*P[-1])
            BR.append(dict(P=[(round(x, 2), round(z, 2)) for x, z in L.simplify(0.4).coords], w=w, k=k, y=min(ya, yb))); stc[r['class']] += 1
    # Spiegel unter den Brücken
    BT = STRtree([LineString(b['P']).buffer(b['w'] / 2 + 1) for b in BR]) if BR else None; n = 0
    if BT:
        for s in out:
            P = s['P']; ls = LineString(P)
            for bi in BT.query(ls):
                b = BR[bi]; poly = LineString(b['P']).buffer(b['w'] / 2 + 1)
                if not poly.intersects(ls): continue
                for i, p in enumerate(P):
                    if poly.contains(Point(p)):
                        v = b['y'] - 1.6
                        if s['WY'][i] > v: s['WY'][i] = v; n += 1
    print('Brücken', len(BR), dict(stc), 'Spiegelpunkte gesenkt', n)
    return BR

def pack(out, names, LK, WRL, BR):
    # Kopf: 'RWS1', Länge+JSON (Namen, Statistik), Seen, Kacheltabelle, Kacheln
    tiles = collections.defaultdict(list)
    for di, s in enumerate(out):
        P = s['P']; n = len(P); ck = lambda i: (int(math.floor(P[i][0] / TILE)), int(math.floor(P[i][1] / TILE)))
        i0 = 0; k0 = ck(0)
        for i in range(1, n):
            k = ck(i)
            if k != k0 or i == n - 1:
                tiles[k0].append((di, i0, i)); i0 = i; k0 = k
    def enc_piece(di, i0, i1):
        s = out[di]; P = s['P']; riv = s['riv']; WY = s['WY']; WB = s['WB']; m = i1 - i0 + 1
        fl = s['fl'] & ~(2 | 4)
        if i0 == 0: fl |= s['fl'] & 2
        if i1 == len(P) - 1: fl |= s['fl'] & 4
        if s['inL'][i0:i1 + 1].any(): fl |= 64
        wr = [w for w in s['WR'] if i0 <= w[0] <= i1 - 2] if s['WR'] else []
        b = bytearray(struct.pack('<BHBHBif', fl, s['ni'], min(255, round(s['w0'] * 10)), m, len(wr), di, float(s['SS'][i0])))
        x = round(P[i0][0] * 4); z = round(P[i0][1] * 4); y = round(WY[i0] * 100)
        b += struct.pack('<iii', x, z, y)
        for i in range(i0 + 1, i1 + 1):
            nx_ = round(P[i][0] * 4); nz_ = round(P[i][1] * 4); ny = round(WY[i] * 100)
            dx, dz, dy = nx_ - x, nz_ - z, ny - y
            assert -128 <= dx <= 127 and -128 <= dz <= 127, (dx, dz)
            b += struct.pack('<bbh', dx, dz, max(-32768, min(32767, dy))); x, z, y = nx_, nz_, y + max(-32768, min(32767, dy))
        b += bytes(min(255, max(0, round((WY[i] - WB[i]) * 100))) | 0 for i in range(i0, i1 + 1))
        b += bytes((min(255, round(s['W'][i] * 2)) if riv else 0) for i in range(i0, i1 + 1)) if riv else b''
        b += bytes(1 if s['inL'][i] else 0 for i in range(i0, i1 + 1)) if fl & 64 else b''
        for (iw, h, k, L) in wr: b += struct.pack('<HBcB', iw - i0, min(255, round(h * 10)), k.encode(), L)
        return bytes(b)
    hdr = json.dumps(dict(n=names, src='Overture Maps base/water+infrastructure 2026-11-18 (OSM, ODbL)', tile=TILE, lcd=LCDR), ensure_ascii=False, separators=(',', ':')).encode()
    B = bytearray(b'RWS1' + struct.pack('<I', len(hdr)) + hdr)
    # Seen: Spiegel (cm), Art, Ringe (Außenring zuerst), Punkte in 0,5 m (erster absolut, dann Differenzen int16)
    SUBK = {'lake': 1, 'reservoir': 2, 'pond': 3, 'water': 4, 'canal': 5}
    B += struct.pack('<I', len(LK)); nv = 0
    for L in LK:
        p = L['p']; rings = [p.exterior] + list(p.interiors)
        B += struct.pack('<iBB', round(L['L'] * 100), SUBK.get(L['sub'], 0), len(rings))
        for r in rings:
            cs = list(r.coords)[:-1]; B += struct.pack('<I', len(cs)); x = round(cs[0][0] * 2); z = round(cs[0][1] * 2); B += struct.pack('<ii', x, z); nv += len(cs)
            for c in cs[1:]:
                nx_ = round(c[0] * 2); nz_ = round(c[1] * 2); dx = max(-32768, min(32767, nx_ - x)); dz = max(-32768, min(32767, nz_ - z)); B += struct.pack('<hh', dx, dz); x += dx; z += dz
    # Brücken: Art (1 Ortsstraße, 2 Autobahn, 3 Fuß/Rad), Breite*10, Punkte float32
    B += struct.pack('<I', len(BR))
    for b in BR:
        B += struct.pack('<BBH', b['k'], min(255, round(b['w'] * 10)), len(b['P']))
        for x, z in b['P']: B += struct.pack('<ff', x, z)
    TB = []; PL = bytearray()
    for k in sorted(tiles):
        o = len(PL); cnt = 0
        for (di, i0, i1) in tiles[k]:
            PL += enc_piece(di, i0, i1); cnt += 1
        TB.append((k[0], k[1], o, len(PL) - o, cnt))
    B += struct.pack('<I', len(TB))
    for (i, j, o, l, c) in TB: B += struct.pack('<hhIIH', i, j, o, l, c)
    B += PL
    fn = os.path.join(OD, 'wasser.bin'); open(fn, 'wb').write(gzip.compress(bytes(B), 9))
    print('wasser.bin', len(B), 'roh', os.path.getsize(fn), 'gz', 'Kacheln', len(TB), 'Stücke', sum(t[4] for t in TB), 'Seen', len(LK), 'Seepunkte', nv)

if __name__ == '__main__': main()
