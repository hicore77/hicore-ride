#!/usr/bin/env python3
# 0.161.0 Radwege Dreiländereck (Heiko 09.12.2026: „Radwegenetz unbedingt mit rein … auch zwischen Ortschaften, damit ich nicht auf der Hauptstraße fahren müsste“,
# Rundweg Berzdorfer See, Oder-Neiße-Radweg durchs Neißetal Hirschfelde – St. Marienthal, Talsperre Bautzen, Routen D4/D12/Spreeradweg usw. mit Radwegweisern).
# Quellen (beide OSM-abgeleitet, ODbL):
#   Overture Maps transportation/segment (wie region_nord.py/region_bahn.py): /tmp/ov/seg.parquet, Gewässer /tmp/ov/water.parquet (für Brücken wie region_wasser.py)
#   OSM-Radrouten (route=bicycle, lcn/rcn/ncn/icn) im Rechteck der Region: Liste über waymarkedtrails (api/v1/list/by_area, bbox in EPSG:3857), Mitglieder über
#   die OSM-API relation/<id>/full (beides nur aus der Higgsfield-Sandbox erreichbar) → /tmp/rad/rels.json [[rid, ref, name, network, route, [OSM-Weg-IDs]], …]
# Auswahl außerhalb der Zittauer Wegedaten: alle Radwege (cycleway, Wege mit bicycle=designated) und jeder Abschnitt einer Radroute, der keine befahrbare
# Regionsstraße ist (Feld-/Waldwege, Pfade, Ortsstraßen, Zufahrten). Lose Enden und abgetrennte Stücke werden über die kürzeste Verbindung im übrigen
# Overture-Netz (Ortsstraßen, Wirtschaftswege) angeschlossen. Im Zittauer Wegegebiet gilt weiter ways.bin/side2.bin; Enden am Rand werden an die Zittauer Linie gelegt.
# Ausgabe quelle/regionen/nord/rad.json → window.RGRAD (zittau.js, synchron, weil rgBuildWays/netpre sie beim Netzaufbau braucht).
import sys, os, math, json, struct, collections, base64, heapq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_nord import xz, X0, Z0, X1, Z1, OD, ZREG
import pyarrow.parquet as pq
import shapely
from shapely import wkb
from shapely.geometry import LineString, Point, box
from shapely.ops import substring
from shapely.strtree import STRtree

Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OVD = os.environ.get('OVD', '/tmp/ov')
RELS = os.environ.get('RELS', '/tmp/rad/rels.json')
DRIVE = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary'}
# Klasse im Spiel: kind 'w' c 10 Feld-/Waldweg, 11 Pfad, 12 Fußweg, 13 Radweg, 14 Reitweg; kind 's' c 25 Nebenstraße, 24 Wohnstraße (verkehrsberuhigt)
SURF = {'paved': 0, 'paving_stones': 2, 'gravel': 5, 'unpaved': 12, 'dirt': 7, 'metal': 13}
REGB = box(X0, Z0, X1, Z1)


def zittau_lines():
    """Linien, die das Spiel in Zittau als Wege/Nebenstraßen ins Netz nimmt (rgBuildWays SRC), genau wie dort dekodiert."""
    L = []
    b = open(os.path.join(Q, 'zg2', 'ways.bin'), 'rb').read(); N = struct.unpack_from('<I', b, 4)[0]; o = 8
    for r in range(N):
        c, w, sf, tt, fl = b[o], b[o + 1], b[o + 2], b[o + 3], b[o + 4]; n = struct.unpack_from('<H', b, o + 6)[0]; o += 12; x = z = 0; P = []
        for j in range(n):
            dx, dz = struct.unpack_from('<hh', b, o); o += 4; x += dx; z += dz; P.append((x / 2, z / 2))
        if fl & 16 or n < 2: continue
        L.append(('w', P))
    so = set(json.load(open(os.path.join(OD, 'net.json'))).get('sideOff') or [])
    b = open(os.path.join(Q, 'zg2', 'side2.bin'), 'rb').read(); N = struct.unpack_from('<I', b, 0)[0]; o = 4
    for r in range(N):
        c, w, sf, fl, n = struct.unpack_from('<BBBBH', b, o); o += 6; x = z = 0; P = []
        for j in range(n):
            dx, dz = struct.unpack_from('<hh', b, o); o += 4; x += dx; z += dz; P.append((x / 2, z / 2))
        if fl & 16 or n < 2 or r in so or c in (8, 9): continue
        L.append(('s', P))
    return L


def main():
    rels = json.load(open(RELS))
    wr = collections.defaultdict(set)
    for ri, r in enumerate(rels):
        for w in r[5]: wr[w].add(ri)
    T = pq.read_table(os.path.join(OVD, 'seg.parquet'), columns=['id', 'subtype', 'class', 'subclass', 'geometry', 'sources', 'access_restrictions', 'road_surface', 'road_flags', 'connectors', 'names', 'routes']).to_pylist()
    segs = []
    for s in T:
        if s['subtype'] != 'road' or s['class'] in ('steps', 'motorway') or s['class'] is None: continue
        g = wkb.loads(s['geometry']); P = [xz(*c[:2]) for c in g.coords]
        L = LineString(P)
        if not L.intersects(REGB): continue
        ids = []; rngs = []
        for q in (s['sources'] or []):
            rid = q.get('record_id') or ''
            if rid.startswith('w'):
                ids.append(int(rid[1:].split('@')[0])); rngs.append(q.get('between') or [0, 1])
        rt = set()
        for i in ids: rt |= wr.get(i, set())
        ar = s['access_restrictions'] or []
        bd = any(a['access_type'] == 'designated' and a['when'] and a['when'].get('mode') and 'bicycle' in a['when']['mode'] for a in ar)
        ba = any(a['access_type'] in ('allowed', 'designated') and 'bicycle' in ((a['when'] or {}).get('mode') or []) for a in ar)
        cd = any(a['access_type'] == 'denied' and set((a['when'] or {}).get('mode') or []) & {'car', 'motor_vehicle', 'vehicle'} for a in ar)
        bden = any(a['access_type'] == 'denied' and 'bicycle' in ((a['when'] or {}).get('mode') or []) for a in ar)
        priv = any(a['access_type'] == 'denied' and not (a['when'] or {}).get('mode') for a in ar)
        rs = s['road_surface'] or []; sfv = rs[0]['value'] if rs else None
        rf = s['road_flags'] or []
        br = [f['between'] or [0, 1] for f in rf if 'is_bridge' in (f['values'] or [])]
        tu = [f['between'] or [0, 1] for f in rf if 'is_tunnel' in (f['values'] or [])]
        con = [(c['connector_id'], c['at']) for c in (s['connectors'] or [])]
        nm = (s['names'] or {}).get('primary') if s['names'] else None
        land = None
        for r in (s['routes'] or []):
            nw = (r.get('network') or '').lower(); ref = r.get('ref') or ''
            if nw.startswith('cz'): land = 'cz'
            elif nw.startswith('pl'): land = 'pl'
            elif nw.startswith('de') or nw == 'bab' or ref[:2] in ('S ', 'K ', 'B '): land = 'de'
        segs.append(dict(id=s['id'], cl=s['class'], sub=s['subclass'], L=L, rt=rt, bd=bd, ba=ba, cd=cd, bden=bden, priv=priv, sf=sfv, br=br, tu=tu, con=con, nm=nm, land=land))
    print('Segmente in der Region', len(segs))

    # ---------- Auswahl ----------
    def want(s):
        if s['cl'] in DRIVE: return False
        if s['cl'] == 'cycleway' or s['bd']: return True
        if s['rt'] and not s['priv']: return True
        # für Räder frei und für Autos gesperrt (z. B. Rundweg Berzdorfer See: Wirtschaftsweg, bicycle=yes, motor_vehicle=no), befestigte freigegebene Wirtschafts-/Gehwege
        if s['ba'] and not s['priv'] and (s['cd'] or (s['cl'] in ('track', 'service', 'path', 'footway') and s['sf'] in ('paved', 'paving_stones'))): return True
        return False
    sel = [want(s) for s in segs]

    # ---------- Netz über die Overture-Verbinder (für Lückenschluss) ----------
    adj = collections.defaultdict(list)   # Verbinder -> [(Segment, Nachbar-Verbinder, Länge)]
    for i, s in enumerate(segs):
        c = sorted(s['con'], key=lambda a: a[1])
        if len(c) < 2: continue
        for (ca, ta), (cb, tb) in zip(c, c[1:]):
            l = s['L'].length * (tb - ta)
            adj[ca].append((i, cb, l)); adj[cb].append((i, ca, l))
    drive_n = set(); sel_n = collections.Counter()
    for i, s in enumerate(segs):
        for c, _ in s['con']:
            if s['cl'] in DRIVE: drive_n.add(c)
    def deg_sel():
        d = collections.Counter()
        for i, s in enumerate(segs):
            if sel[i]:
                for c, at in s['con']: d[c] += 1 if at in (0, 1) or at < 1e-6 or at > 1 - 1e-6 else 2   # Verbinder mitten im Segment: Weg geht dort weiter
        return d
    # Kosten der Wege für den Lückenschluss: Ortsstraßen/Wirtschaftswege bevorzugt, Pfade teurer, private Wege und Fußwege meiden
    COST = {'residential': 1.0, 'unclassified': 1.0, 'living_street': 1.0, 'service': 1.3, 'track': 1.4, 'path': 2.0, 'footway': 2.5, 'pedestrian': 1.5, 'bridleway': 3, 'cycleway': 1.0}
    def segcost(i):
        s = segs[i]
        if s['cl'] in DRIVE: return 1.0
        if s['priv'] or s['bden']: return 20.0
        return COST.get(s['cl'], 3.0)
    def reach(src_nodes, targets, maxd):
        """kürzester Weg von src_nodes zu einem Ziel (gewichtete Länge <= maxd); liefert Liste von Segmenten oder None"""
        dist = {}; prev = {}; hq = []
        for n in src_nodes: dist[n] = 0; heapq.heappush(hq, (0, n))
        while hq:
            d, n = heapq.heappop(hq)
            if d > dist.get(n, 1e18): continue
            if n in targets and n not in src_nodes:
                path = []
                while n in prev: i, m = prev[n]; path.append(i); n = m
                return path
            if d > maxd: break
            for i, m, l in adj[n]:
                if sel[i]: continue
                nd = d + l * segcost(i)
                if nd < dist.get(m, 1e18): dist[m] = nd; prev[m] = (i, n); heapq.heappush(hq, (nd, m))
        return None
    added = 0
    # 0. gleicher Name wie ein ausgewählter Weg (z. B. Seerundweg Berzdorfer See: kurze Stücke ohne Rad-Angabe zwischen freigegebenen Abschnitten)
    for rnd in range(6):
        names = collections.defaultdict(set)
        for i, s in enumerate(segs):
            if sel[i] and s['nm']:
                for c, _ in s['con']: names[c].add(s['nm'])
        n0 = added
        for i, s in enumerate(segs):
            if sel[i] or not s['nm'] or s['cl'] not in ('service', 'track', 'path', 'footway', 'cycleway') or s['priv'] or s['bden'] or s['L'].length > 1500: continue
            if any(s['nm'] in names.get(c, ()) for c, _ in s['con']): sel[i] = 'gap'; added += 1
        if added == n0: break
    print('gleicher Name', added)
    # 1. lose Enden (Grad 1 im Radnetz, nicht an befahrbarer Straße): bis 700 m gewichtet zum nächsten Rad-/Straßenknoten
    for rnd in range(2):
        dg = deg_sel(); tgt = set(dg) | drive_n
        for c, k in list(dg.items()):
            if k != 1 or c in drive_n: continue
            p = reach({c}, tgt, 1000)
            if p:
                for i in p:
                    if not sel[i]: sel[i] = 'gap'; added += 1
    # 2. Bestandteile ohne Straßenanschluss: bis 3 km gewichtet an andere Teile/Straßen
    def comps():
        par = {}
        def f(x):
            while par.get(x, x) != x: par[x] = par.get(par[x], par[x]); x = par[x]
            return x
        for i, s in enumerate(segs):
            if not sel[i]: continue
            c = [a for a, _ in s['con']]
            for a in c[1:]:
                ra, rb = f(c[0]), f(a)
                if ra != rb: par[ra] = rb
        G = collections.defaultdict(set)
        for i, s in enumerate(segs):
            if sel[i]:
                for a, _ in s['con']: G[f(a)].add(a)
        return list(G.values())
    for rnd in range(2):
        C = comps(); allsel = set().union(*C) if C else set()
        for comp in C:
            if comp & drive_n: continue
            tgt = (allsel - comp) | drive_n
            p = reach(comp, tgt, 3000)
            if p:
                for i in p:
                    if not sel[i]: sel[i] = 'gap'; added += 1
    print('Lückenschluss: Segmente', added)

    # ---------- 3. Inseln im Spiel (0.162.1, Heiko 09.12.: „man muss zu den Radwegen hinkommen“) ----------
    # tests/tradinsel_snip.js schreibt je Rad die Teilnetze außerhalb des großen Netzes (Knoten) und die Knoten des großen Netzes → /tmp/rad/inseln.json.
    # Für jede Insel kürzester Weg über alle Overture-Wege (Ortsstraßen bevorzugt, fürs Rennrad unbefestigt teurer) bis zu einem Knoten des großen Netzes; die Stücke kommen als Lückenschluss dazu.
    import glob
    IJ = sorted(glob.glob(os.environ.get('INSELN', '/tmp/rad/inseln*.json'))); IJ = [f for f in IJ if 'ergebnis' not in f]; ISL_RES = []
    if IJ:
        D = {'typ': collections.defaultdict(list), 'big': {}}
        for f in IJ:
            d = json.load(open(f)); D['big'][f] = d['big']
            for b, L in d['typ'].items():
                for I in L: I['lauf'] = f; D['typ'][b].append(I)
        cpos = {}
        for s in segs:
            for c, at in s['con']:
                if c not in cpos: q = s['L'].interpolate(at, normalized=True); cpos[c] = (q.x, q.y)
        grid = collections.defaultdict(list)
        for c, (x, z) in cpos.items(): grid[(int(x // 8), int(z // 8))].append(c)
        def near(x, z, r=4.0):
            out = []
            for gx in range(int((x - r) // 8), int((x + r) // 8) + 1):
                for gz in range(int((z - r) // 8), int((z + r) // 8) + 1):
                    for c in grid.get((gx, gz), ()):
                        px, pz = cpos[c]
                        if (px - x) ** 2 + (pz - z) ** 2 <= r * r: out.append(c)
            return out
        BIGC = {}
        for f, B in D['big'].items():
            BIGC[f] = set()
            for x, z in B: BIGC[f].update(near(x, z))
        UNP = ('gravel', 'unpaved', 'dirt', 'ground', 'grass', 'sand')
        def cost(i, road):
            k = segcost(i)
            if road and segs[i]['sf'] in UNP and not (segs[i]['cl'] == 'cycleway' or segs[i]['bd'] or segs[i]['rt']): k *= 4
            return k
        def reach2(src, road, bigc, maxd=4000):
            dist = {}; prev = {}; hq = []
            for n in src: dist[n] = 0; heapq.heappush(hq, (0, n))
            while hq:
                d, n = heapq.heappop(hq)
                if d > dist.get(n, 1e18): continue
                if n in bigc and n not in src:
                    path = []
                    while n in prev: i, m = prev[n]; path.append(i); n = m
                    return path, d
                if d > maxd: break
                for i, m, l in adj[n]:
                    nd = d + l * cost(i, road)
                    if nd < dist.get(m, 1e18): dist[m] = nd; prev[m] = (i, n); heapq.heappush(hq, (nd, m))
            return None, None
        n3 = 0
        for b in ('mtb', 'gravel', 'road'):
            for I in D['typ'].get(b, []):
                bigc = BIGC[I['lauf']]; src = set()
                for x, z in I['n']: src.update(near(x, z))
                cx = sum(p[0] for p in I['n']) / len(I['n']); cz = sum(p[1] for p in I['n']) / len(I['n'])
                r = dict(rad=b, m=I['m'], x=round(cx), z=round(cz), lauf=os.path.basename(I['lauf']))
                if not src: r['ergebnis'] = 'keine Overture-Knoten'; ISL_RES.append(r); continue
                if src & bigc: r['ergebnis'] = 'berührt Netz (Belag)'; ISL_RES.append(r); continue
                path, d = reach2(src, b == 'road', bigc)
                if path is None: r['ergebnis'] = 'kein Weg bis 4 km'; ISL_RES.append(r); continue
                new = [i for i in path if not sel[i]]
                for i in new: sel[i] = 'gap'; n3 += 1
                r['ergebnis'] = 'angeschlossen'; r['weg_m'] = round(sum(segs[i]['L'].length for i in new)); r['ueber'] = sorted(set(segs[i]['cl'] for i in new))
                ISL_RES.append(r)
        added += n3
        print('Inseln aus dem Spiel: Segmente', n3, collections.Counter((r['rad'], r['ergebnis']) for r in ISL_RES))
        json.dump(ISL_RES, open('/tmp/rad/inseln_ergebnis.json', 'w'), ensure_ascii=False)

    # ---------- Belag kurzer Stücke ohne Angabe (Rennrad soll den Seerundweg nicht wegen 80 m ohne surface verlassen) ----------
    # gleicher Name: Belag des Nachbarn übernehmen; bis 250 m zwischen zwei befestigten Stücken: befestigt. Sonst bleibt der Belag offen (Rennrad dort nicht).
    byc = collections.defaultdict(list)
    for i, s in enumerate(segs):
        if sel[i]:
            for c, _ in s['con']: byc[c].append(i)
    PAVED = ('paved', 'paving_stones')
    nfix = 0
    for rnd in range(3):
        for i, s in enumerate(segs):
            if not sel[i] or s['sf'] not in (None, 'unknown') or s['cl'] in DRIVE: continue
            ends = [c for c, t in s['con'] if t < 1e-6 or t > 1 - 1e-6]
            nb = [[segs[j] for j in byc[c] if j != i] for c in ends]
            same = [q for L in nb for q in L if q['nm'] and q['nm'] == s['nm'] and q['sf'] not in (None, 'unknown')]
            if same: s['sf'] = same[0]['sf']; nfix += 1; continue
            if s['L'].length < 250 and len(nb) == 2 and all(any(q['sf'] in PAVED or q['cl'] in DRIVE for q in L) for L in nb): s['sf'] = 'paved'; s['sfg'] = 1; nfix += 1
    print('Belag ergänzt', nfix)

    # ---------- Zittauer Gebiet ----------
    ZL = zittau_lines()
    zx0 = min(p[0] for k, P in ZL if k == 'w' for p in P); zx1 = max(p[0] for k, P in ZL if k == 'w' for p in P)
    zz0 = min(p[1] for k, P in ZL if k == 'w' for p in P); zz1 = max(p[1] for k, P in ZL if k == 'w' for p in P)
    ZWB = box(*ZREG)   # Zittau-Rechteck: dort gilt nur Zittau; außerhalb fallen nur Stücke weg, die eine Zittauer Linie schon abdeckt (3 m)
    ZG = [LineString(P) for k, P in ZL]; ZT = STRtree(ZG)
    ZBUF = None
    print('Zittauer Wegegebiet', round(zx0), round(zz0), round(zx1), round(zz1), 'Linien', len(ZG))

    # ---------- Wasser für Brücken (wie region_wasser.bruecken) ----------
    W = pq.read_table(os.path.join(OVD, 'water.parquet'), columns=['subtype', 'class', 'geometry']).to_pylist()
    wl = []; wk = []
    for r in W:
        if r['subtype'] in ('human_made',) or r['class'] in ('swimming_pool', 'fountain', 'spring', 'waterfall'): continue
        g = wkb.loads(r['geometry'])
        if g.geom_type == 'Point': continue
        try: gg = shapely.transform(g, lambda a: __import__('numpy').column_stack(xz(a[:, 0], a[:, 1])))
        except Exception: continue
        wl.append(gg); wk.append(r['subtype'] == 'river' or r['class'] == 'river')
    WT = STRtree(wl)
    BRK = {'residential': 1, 'unclassified': 1, 'living_street': 1, 'footway': 3, 'cycleway': 3, 'pedestrian': 3, 'path': 3}
    def rw_deck(cl, part):   # baut region_wasser.py an dieser Stelle schon ein Brückendeck?
        if cl not in BRK: return False
        L = LineString(part)
        if L.length < 4 or L.length > 400: return False
        hit = [i for i in WT.query(L) if wl[i].intersects(L)]
        if not hit: return False
        if BRK[cl] == 3 and (not any(wk[i] for i in hit) or L.length < 15): return False
        return True

    # ---------- Linien bilden ----------
    rsets = {}; rsl = []
    def rsid(rt):
        k = tuple(sorted(rt))
        if k not in rsets: rsets[k] = len(rsl); rsl.append(list(k))
        return rsets[k]
    out = []; st = collections.Counter(); nodeck = 0; snaps = 0
    def attr(s):
        cl = s['cl']; sf = SURF.get(s['sf'])
        if cl in ('residential', 'unclassified', 'living_street', 'pedestrian'):
            return 's', (24 if cl in ('living_street', 'pedestrian') else 25), (5.5 if cl == 'residential' else 5.0 if cl == 'unclassified' else 4.0), (0 if sf is None else sf)
        if cl == 'cycleway': return 'w', 13, 2.5, (13 if sf is None else sf)
        if s['cd'] and s['ba'] and cl in ('track', 'service', 'path') and sf in (0, 2): return 'w', 13, 3.0, sf   # Radweg auf gesperrtem Wirtschaftsweg
        if s['bd'] and cl in ('path', 'footway'): return 'w', 13, 2.5, (255 if sf is None else sf)
        if cl == 'track': return 'w', 10, 3.0, (255 if sf is None else sf)
        if cl == 'service': return 'w', 10, 3.2, (255 if sf is None else sf)
        if cl == 'path': return 'w', 11, 2.0, (255 if sf is None else sf)
        if cl == 'footway': return 'w', 12, 2.0, (255 if sf is None else sf)
        if cl == 'bridleway': return 'w', 14, 2.0, (255 if sf is None else sf)
        return 'w', 11, 2.0, (255 if sf is None else sf)
    for i, s in enumerate(segs):
        if not sel[i]: continue
        # Lückenschluss über Straßen der Klasse trunk…tertiary bleibt als Linie: wo das Spiel die Straße hat, fallen die Punkte auf der Fahrbahn weg; wo nicht (Teile CZ/PL, Zittau-Rechteck), verbindet sie
        kind, c, w, sf = attr(s)
        L = s['L']
        # Abschnitte: Tunnel weg, Brücken eigene Stücke
        cuts = sorted(set([0.0, 1.0] + [v for a in s['br'] + s['tu'] for v in a]))
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 1e-6: continue
            m = (a + b) / 2
            if any(x <= m <= y for x, y in s['tu']) and s['L'].length * (b - a) > 80: st['tunnel'] += 1; continue   # 0.162.1: kurze Unterführungen (≤ 80 m) bleiben als Weg, sonst Insel
            isbr = any(x <= m <= y for x, y in s['br'])
            part = substring(L, a, b, normalized=True)
            if part.geom_type != 'LineString' or part.length < 1: continue
            # Region und Zittauer Gebiet
            g = part.intersection(REGB)
            if g.is_empty: continue
            if isbr:
                if not g.equals(part) or ZWB.intersects(part): continue
                if any(ZG[h].distance(part) < 3 for h in ZT.query(part.buffer(3))): continue
                nd = rw_deck(s['cl'], list(part.coords))
                nodeck += nd
                out.append(dict(kind=kind, c=c, w=w, sf=sf, br=1, nd=nd, rs=rsid(s['rt']), P=list(part.coords), gap=sel[i] == 'gap', nm=s['nm']))
                st['brücken'] += 1; continue
            g = g.difference(ZWB)
            hit = ZT.query(g.buffer(3))
            if len(hit): g = g.difference(shapely.union_all([ZG[h].buffer(3, cap_style='flat') for h in hit]))
            for gg in getattr(g, 'geoms', [g]):
                if gg.geom_type != 'LineString' or gg.length < 4: continue
                P = list(gg.coords)
                # neue Enden (abgeschnitten) an die nächste Zittauer Linie legen
                for end in (0, -1):
                    p = Point(P[end])
                    if part.boundary.distance(p) < 0.05: continue   # ursprüngliches Ende
                    near = [h for h in ZT.query(p.buffer(30))]
                    if not near: continue
                    h = min(near, key=lambda h: ZG[h].distance(p))
                    if ZG[h].distance(p) > 30: continue
                    q = ZG[h].interpolate(ZG[h].project(p)).coords[0]
                    if end == 0: P.insert(0, q)
                    else: P.append(q)
                    snaps += 1
                out.append(dict(kind=kind, c=c, w=w, sf=sf, br=0, nd=0, rs=rsid(s['rt']), P=P, gap=sel[i] == 'gap', nm=s['nm']))
                st[(kind, c)] += gg.length
    print('Linien', len(out), 'Brücken ohne eigenes Deck', nodeck, 'an Zittau gelegt', snaps)
    print({str(k): round(v / 1000, 1) if isinstance(v, float) else v for k, v in st.items()})
    return out, rels, rsl, segs, sel


def places():
    P = [[r[0], r[1], r[2], r[3]] for r in json.load(open(os.path.join(OD, 'orte.json'))) if r[0] <= 2]
    for nm, x, z, t, pop, de in json.load(open(os.path.join(Q, 'zg2', 'schilder.json')))['pl']:
        rk = 0 if (pop or 0) >= 20000 else {'t': 1, 'v': 2}.get(t, 3)
        if rk > 2 or any(q[1] == nm and math.hypot(q[2] - x, q[3] - z) < 1500 for q in P): continue
        P.append([rk, nm, x, z])
    return P


def signs(segs, rels, sel):
    """Radwegweiser (grün-weiß, HBR-Art) an Knoten des Radroutennetzes und Zwischenwegweiser (Routenplaketten) längs der Routen.
    Ziel je Arm: erster Ort (Dorf und größer) längs der Route, dazu ein Fernziel (Stadt/Kleinstadt), Entfernung auf 0,1 km."""
    PL = places(); RAD = {0: 2500, 1: 1300, 2: 750}
    grid = collections.defaultdict(list)
    for p in PL: grid[(int(p[2] // 2000), int(p[3] // 2000))].append(p)
    def town(x, z, maxrk=2):
        best = None
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for p in grid.get((int(x // 2000) + a, int(z // 2000) + b), ()):
                    if p[0] > maxrk: continue
                    d = math.hypot(p[2] - x, p[3] - z)
                    if d < RAD[p[0]] and (best is None or d / RAD[p[0]] < best[0]): best = (d / RAD[p[0]], p)
        return best[1] if best else None
    R = [i for i, s in enumerate(segs) if s['rt'] and not s['priv']]
    adj = collections.defaultdict(list); pos = {}
    for i in R:
        s = segs[i]; c = sorted(s['con'], key=lambda a: a[1])
        for (a, ta), (b, tb) in zip(c, c[1:]):
            if tb - ta < 1e-9: continue
            l = s['L'].length * (tb - ta)
            adj[a].append((b, i, ta, tb, l)); adj[b].append((a, i, tb, ta, l))
        for a, t in c: pos[a] = s['L'].interpolate(t, normalized=True).coords[0]
    def dirv(i, t0, t1):   # Richtung ab t0 Richtung t1, über die ersten 25 m
        L = segs[i]['L']; ln = L.length or 1; d = min(abs(t1 - t0), 25 / ln) * (1 if t1 > t0 else -1)
        p = L.interpolate(t0, normalized=True); q = L.interpolate(t0 + d, normalized=True)
        return math.atan2(q.y - p.y, q.x - p.x)
    def follow(n0, arm, maxd=40000):
        """vom Knoten n0 über arm=(m,i,…) die Route entlang; liefert [(Ort, km)] nah + fern"""
        rs = segs[arm[1]]['rt']; home = town(*pos[n0]); prevn = n0; cur = arm; d = 0; seen = {n0}; near = None; far = None
        ang = dirv(arm[1], arm[2], arm[3])
        while d < maxd:
            m, i, ta, tb, l = cur; d += l
            if m in seen: break
            seen.add(m); pn = prevn; prevn = m
            t = town(*pos[m])
            if t and t is not home and (not home or t[1] != home[1]):
                if near is None:
                    if d < 800: home = t   # Ort direkt am Wegweiser: nächsten nehmen
                    else: near = (t, d)
                elif t[0] <= 1 and t[1] != near[0][1] and d > near[1] + 2500: far = (t, d); break
                if near and near[0][0] <= 1 and d > 3000: break
            if near and d > near[1] + 25000: break
            nx = [a for a in adj[m] if not (a[1] == i and a[0] == pn)]
            if not nx: break
            a_in = dirv(i, tb, ta) + math.pi   # Fahrtrichtung am Knoten
            def score(a):
                ov = len(segs[a[1]]['rt'] & rs); da = abs((dirv(a[1], a[2], a[3]) - a_in + math.pi) % (2 * math.pi) - math.pi)
                return (-ov, da)
            cur = min(nx, key=score)
            if not (segs[cur[1]]['rt'] & rs): break
        r = []
        if near: r.append((near[0][1], round(near[1] / 1000, 1)))
        if far: r.append((far[0][1], round(far[1] / 1000, 1)))
        return r
    # Netz für die Zielsuche: Radwege, Routen, befahrbare Straßen (Straße 1,4-fach); Ziel je Arm = Orte, deren kürzester Weg über diesen Arm beginnt
    NG = collections.defaultdict(list); npos = {}
    for i, s in enumerate(segs):
        if not (sel[i] or s['rt'] or s['cl'] in DRIVE): continue
        if s['priv']: continue
        c = sorted(s['con'], key=lambda a: a[1]); f = 1.4 if (s['cl'] in DRIVE and not s['rt']) else 1.0
        for (a, ta), (b, tb) in zip(c, c[1:]):
            l = s['L'].length * (tb - ta)
            if l <= 0: continue
            NG[a].append((b, l * f, l)); NG[b].append((a, l * f, l))
        for a, t in c: npos[a] = s['L'].interpolate(t, normalized=True).coords[0]
    tn = collections.defaultdict(list)   # Knoten -> Orte, in deren Umkreis er liegt
    for n, p in npos.items():
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for q in grid.get((int(p[0] // 2000) + a, int(p[1] // 2000) + b), ()):
                    if math.hypot(q[2] - p[0], q[3] - p[1]) < RAD[q[0]] * 0.6: tn[n].append(q)
    def dests(n0, arms):
        home = town(*pos[n0]); first = {}; dist = {n0: 0}; real = {n0: 0}; hq = []
        for k, a in enumerate(arms):
            m = a[0]; l = segs[a[1]]['L'].length * abs(a[3] - a[2])
            if l < dist.get(m, 1e18): dist[m] = l; real[m] = l; first[m] = k; heapq.heappush(hq, (l, m))
        best = {}
        while hq:
            d, n = heapq.heappop(hq)
            if d > dist.get(n, 1e18): continue
            if d > 30000: break
            for q in tn.get(n, ()):
                if (home and q[1] == home[1]) or real[n] < 900: continue
                k = first[n]; key = (k, q[1])
                if key not in best: best[key] = (real[n], q)
            for m, w, l in NG[n]:
                nd = d + w
                if nd < dist.get(m, 1e18): dist[m] = nd; real[m] = real[n] + l; first[m] = first[n]; heapq.heappush(hq, (nd, m))
        res = []; my = land(*pos[n0])
        for k in range(len(arms)):
            L = sorted([v for (kk, nm), v in best.items() if kk == k], key=lambda v: v[0])
            L = [v for v in L if v[1][4] == my] or L
            if not L: res.append([]); continue
            near = L[0]; far = next((v for v in L if v[1][0] <= 1 and v[0] > near[0] + 2500 and v[1][1] != near[1][1]), None)
            if near[1][0] <= 1: far = None
            r = [(near[1][1], round(near[0] / 1000, 1))]
            if far: r.append((far[1][1], round(far[0] / 1000, 1)))
            res.append(r)
        return res
    # Land je 2-km-Zelle aus den Straßennummern (cz:/pl:/DE, S/K/B), Lücken vom nächsten Nachbarn; Ziele bevorzugt im eigenen Land (deutsche Schilder nennen Görlitz statt Zgorzelec)
    LV = collections.defaultdict(collections.Counter)
    for s_ in segs:
        if s_['land']:
            p = s_['L'].interpolate(0.5, normalized=True); LV[(int(p.x // 2000), int(p.y // 2000))][s_['land']] += 1
    LC = {k: v.most_common(1)[0][0] for k, v in LV.items()}
    def land(x, z):
        k = (int(x // 2000), int(z // 2000))
        if k in LC: return LC[k]
        for r in range(1, 6):
            V = collections.Counter(LC[(k[0] + a, k[1] + b)] for a in range(-r, r + 1) for b in range(-r, r + 1) if (k[0] + a, k[1] + b) in LC)
            if V: return V.most_common(1)[0][0]
        return 'de'
    PLN = {'Zgorzelec', 'Bogatynia', 'Pieńsk', 'Sulików', 'Zawidów', 'Radomierzyce', 'Trzciniec', 'Działoszyn', 'Jędrzychowice', 'Ręczyn'}
    for p in PL:
        nm = p[1]
        p.append('pl' if nm in PLN or any(ch in nm for ch in 'ąćęłńśźżĄĆĘŁŃŚŹŻ') else 'cz' if any(ch in nm for ch in 'ěščřůťďňĚŠČŘŮŤĎŇ') else land(p[2], p[3]))
    out = []; used = []; ST_SG = collections.Counter()
    junc = [n for n in adj if len(adj[n]) >= 3 and X0 < pos[n][0] < X1 and Z0 < pos[n][1] < Z1]
    def drive_near(n): return any(segs[a[1]]['cl'] in DRIVE for a in adj[n])
    for n in junc:
        x, z = pos[n]
        if any(math.hypot(x - u[0], z - u[1]) < 80 for u in used): ST_SG["nah"] += 1; continue
        arms = []; A = adj[n]; DS = dests(n, A)
        for a, dest in zip(A, DS):
            ang = dirv(a[1], a[2], a[3])
            if not dest: continue
            arms.append([ang, sorted(segs[a[1]]['rt']), dest])
        if len(arms) < 2: ST_SG["arme<2"] += 1; continue
        # zwei Arme mit gleicher Route geradeaus: kein Wegweiser nötig
        rsets = set(tuple(a[1]) for a in arms)
        if len(arms) == 2 and len(rsets) == 1: ST_SG["gerade"] += 1; continue
        angs = sorted(a[0] for a in arms); gaps = [((angs[(k + 1) % len(angs)] - angs[k]) % (2 * math.pi), angs[k]) for k in range(len(angs))]
        g, a0 = max(gaps); bis = a0 + g / 2; hw = 4.2 if drive_near(n) else 1.9; off = min(14.0, (hw + 1.0) / max(0.3, math.sin(min(g, math.pi) / 2)))   # Abstand zu beiden Nachbararmen mind. Halbbreite + 1 m
        sx, sz = x + math.cos(bis) * off, z + math.sin(bis) * off
        out.append([round(sx, 1), round(sz, 1), [[round(a[0], 3), a[1], a[2]] for a in arms[:5]], land(x, z)]); used.append((x, z))
    # Zwischenwegweiser alle 1,5 km längs jeder Route, nicht näher als 400 m an einem Wegweiser
    pl = []; PT = []
    for i in R:
        s = segs[i]
        if s['cl'] in DRIVE and s['L'].length < 300: continue
        L = s['L']; acc = 700.0
        while acc < L.length:
            p = L.interpolate(acc); q = L.interpolate(min(L.length, acc + 5))
            if X0 < p.x < X1 and Z0 < p.y < Z1 and not any(math.hypot(p.x - u[0], p.y - u[1]) < 400 for u in used) and not any(math.hypot(p.x - u[0], p.y - u[1]) < 1200 for u in PT[-60:]):
                ang = math.atan2(q.y - p.y, q.x - p.x); off = 5.5 if s['cl'] in DRIVE else 2.4
                pl.append([round(p.x - math.sin(ang) * off, 1), round(p.y + math.cos(ang) * off, 1), round(ang, 3), sorted(s['rt']), land(p.x, p.y)]); PT.append((p.x, p.y))
            acc += 1500
    print('Radwegweiser', len(out), 'Zwischenwegweiser', len(pl), dict(ST_SG), 'Knoten', len(junc))
    return out, pl


def pack(out, rels, rsl, signs, rounds):
    buf = bytearray(); nd = []
    KD = {'w': 0, 's': 1}
    for li, o in enumerate(out):
        P = LineString(o['P']).simplify(0.4).coords if not o['br'] else o['P']
        P = [(int(round(x * 2)), int(round(z * 2))) for x, z in P]
        Q = [P[0]] + [p for a, p in zip(P, P[1:]) if p != a]
        if len(Q) < 2: Q = [P[0], P[-1]]
        buf += struct.pack('<BBBBHH', KD[o['kind']] * 64 + o['c'], min(255, int(o['w'] * 10)), o['sf'], (8 if o['br'] else 0) | (4 if o['gap'] else 0), len(Q), o['rs'])
        buf += struct.pack('<ii', *Q[0])
        for a, b in zip(Q, Q[1:]): buf += struct.pack('<hh', b[0] - a[0], b[1] - a[1])
        if o['nd']: nd.append(li)
    R = dict(v=1, n=len(out), l=base64.b64encode(bytes(buf)).decode(), nd=nd,
             r=[[r[1], r[2], r[3]] for r in rels], rs=rsl, sg=signs, rd=rounds)
    p = os.path.join(OD, 'rad.json')
    json.dump(R, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('rad.json', os.path.getsize(p), 'Bytes, Linien', len(out))


if __name__ == '__main__':
    out, rels, rsl, segs, sel = main()
    import pickle
    pickle.dump((out, rels, rsl), open('/tmp/rad/out.pkl', 'wb'))
    sg, pl = signs(segs, rels, sel)
    pack(out, rels, rsl, [sg, pl], [])
