#!/usr/bin/env python3
"""0.394.0 (Heiko 27.12.2026: Objekte in allen Welten): Straßenmöbel und andere Objekte aus OpenStreetMap für ERZTALER (alle Runden) und Sächsische Schweiz,
gleiches Format wie zg2/osm_obj.json (window.ZGOBJ, siehe osm_objekte.py und dolo_objekte.py): p Punkte je Art, a Flächen, l Linien, fn Zäune/Mauern/Leitplanken für die Kacheln
(gtFenceGen: 0 Maschendraht, 1 Holz, 2 Mauer, 3 Stützmauer, 4 Leitplanke), cz tschechische Landesfläche.
Eingabe: ARB/sax.jsonl.gz und ARB/erz.jsonl.gz aus osm_auszug.py. Runden: nur was man von der Strecke aus sieht (Reichweite R je Art), sonst wären es im Erzgebirge 77.000 Objekte.
   python3 runden_objekte.py   -> quelle/sax/osm_obj.json, quelle/erz*/osm_obj.json (build_gpu.py hängt sie als ZGOBJ an die Weltdaten)
Lizenz: ODbL (Quelle im Spiel genannt). Braucht numpy, scipy, shapely."""
import json, math, collections, sys, os, gzip, base64
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)); ARB = os.environ.get('ARB', '/tmp/osm_auszug')
src = open(H + '/osm_objekte.py').read(); exec(src[src.index('def kind'):src.index("if sys.argv[1]==")])   # gleiche Arten wie Zittau
INF = {('highway','street_lamp'):'laterne',('power','pole'):'strommast',('power','tower'):'hochspannung',('highway','bus_stop'):'haltestelle',('emergency','fire_hydrant'):'hydrant',
       ('amenity','post_box'):'briefkasten',('barrier','gate'):'tor',('barrier','swing_gate'):'tor',('barrier','lift_gate'):'schranke',('barrier','bollard'):'poller',('barrier','block'):'blockstein',
       ('barrier','cycle_barrier'):'drehkreuz',('amenity','recycling'):'container',('amenity','vending_machine'):'automat',('amenity','charging_station'):'ladesaeule',('amenity','fountain'):'brunnen',
       ('highway','give_way'):'vorfahrt',('highway','stop'):'stopp',('power','substation'):'umspann',('power','transformer'):'umspann'}
LIN = {('power','minor_line'):'leitung',('power','line'):'hleitung'}
# Reichweite ab Strecke in Metern; Rest 350 m
R = dict(hochspannung=1200, hleitung=1200, strommast=700, leitung=700, parking=550, camp=700, laterne=380, funkmast=1500, grenzstein=60, hydrant=150, waste=220, bench=280, tafel=250, info=250, strand=700, hochsitz=450, steg=500, gebuesch=300, stein=250)
RF = 260   # Zäune, Mauern, Leitplanken
def art(t, w):
    for (a, b), k in INF.items():
        if t.get(a) == b and not w: return k
    if t.get('man_made') in ('mast', 'tower') and t.get('tower:type') == 'communication' and not w: return 'funkmast'
    for (a, b), k in LIN.items():
        if t.get(a) == b and w: return k
    if w and t.get('power') in ('substation', 'transformer') : return None   # Fläche mit Zaun, das Haus darin steht schon in der Gebäudeliste
    return kind(t)
def kanten(w):   # Punkte der befahrbaren Strecke
    out = []
    for e in json.load(open(H + '/../' + w + '/net.json'))['edges']:
        a = np.frombuffer(base64.b64decode(e[5]), np.int16).reshape(-1, 3).astype(np.int64); q = np.cumsum(a, 0); out.append(np.stack([(q[:, 0] + (e[7] or 0)) / 4, (q[:, 1] + (e[8] or 0)) / 4], 1))
    return np.concatenate(out)
def welt(w, El, cz):
    N = json.load(open(H + '/../' + w + '/net.json')); KX = 111320 * math.cos(math.radians(N['lat0'])); xy = lambda g: [(round((g[i] - N['lon0']) * KX, 1), round(-(g[i + 1] - N['lat0']) * 111320, 1)) for i in range(0, len(g), 2)]
    S = kanten(w); TR = cKDTree(S); nah0 = lambda P, r: TR.query(np.array(P), distance_upper_bound=r)[0].min() < r
    M = json.load(open(H + '/../' + w + '/meta.json'))['lc']; rx0, rz0, rx1, rz1 = M[0], M[1], M[0] + M[2] * M[3], M[1] + M[2] * M[4]
    nah = (lambda P, r: any(rx0 < p[0] < rx1 and rz0 < p[1] < rz1 for p in P)) if w == 'sax' else nah0   # Sächsische Schweiz: seit 0.368.0 sind auch die Wege befahrbar, also das ganze Gebiet
    RZ = 700 if w == 'sax' else RF
    P = collections.defaultdict(list); A = []; L = []; FN = []; PED = []; c = collections.Counter(); sh = []; seen = set()
    for e in El:
        t = e['k']; W = e['t'] == 'w'; g = xy(e['g'])
        if t.get('indoor') in ('yes', 'room') or (t.get('level', '0').split(';')[0] not in ('0', '') and t.get('level', '0').lstrip('-').replace('.', '').isdigit() and float(t['level']) != 0) or t.get('location') in ('indoor', 'underground'): continue
        if W and (t.get('highway') == 'pedestrian' or t.get('place') == 'square' or (t.get('highway') == 'footway' and t.get('area') == 'yes')):
            sf = t.get('surface', ''); zu = len(g) > 3 and g[0] == g[-1] and (t.get('area') == 'yes' or t.get('place') == 'square')
            if sf in ('unpaved', 'ground', 'dirt', 'gravel', 'fine_gravel', 'grass', 'compacted') or not nah(g, 300): continue
            if zu: PED.append((Polygon(g).buffer(0), sf))
            continue
        b = t.get('barrier')
        if W and b in ('fence', 'wall', 'city_wall', 'retaining_wall', 'guard_rail'):
            if not nah0(g, RZ): continue
            ft = t.get('fence_type', '') or t.get('material', ''); ty = 4 if b == 'guard_rail' else 3 if b == 'retaining_wall' else 2 if b in ('wall', 'city_wall') else 1 if ft in ('wood', 'split_rail', 'pole', 'rail', 'picket', 'slats') else 0
            for i in range(0, len(g) - 1, 40):   # nur der Teil an der Strecke
                q = g[i:i + 41]
                if len(q) > 1 and nah0(q, RZ): FN.append([ty, [v for p in q for v in p]]); c['zaun%d' % ty] += 1
            continue
        k = art(t, W)
        if not k or k in ('fence', 'wall', 'hedge', 'baumreihe', 'gebuesch', 'turm:', 'track') or (k == 'parking' and not W): continue
        if k in ('sehensw', 'aussicht') and W: continue
        if not nah(g, R.get(k, 350)): continue
        nm = t.get('name', '')
        if not W:
            q = list(g[0]); d = None
            if (k, *q) in seen: continue
            seen.add((k, *q))
            try: d = round(float(t.get('direction', '')))
            except ValueError: d = {'N':0,'NNE':22,'NE':45,'ENE':68,'E':90,'ESE':112,'SE':135,'SSE':158,'S':180,'SSW':202,'SW':225,'WSW':248,'W':270,'WNW':292,'NW':315,'NNW':338}.get(t.get('direction', ''))
            P[k].append(q + ([d] if d is not None else []) + ([nm] if nm and (k in ('sehensw', 'rastplatz', 'aussicht', 'denkmal', 'turm:observation', 'shelter', 'camp', 'haltestelle')) else [])); c[k] += 1
            if k == 'shelter': sh.append(q)
        else:
            fl = [v for p in g for v in p]; zu = g[0] == g[-1]; c[k] += 1
            if k in ('leitung', 'hleitung') or (k == 'steg' and not zu): L.append([k, fl]); continue
            if not zu: c[k] -= 1; continue
            a = [k, fl, nm, t.get('surface', ''), t.get('parking', '') if k == 'parking' else '']
            while len(a) > 2 and a[-1] == '': a.pop()
            A.append(a)
    # Leitungen nur mit den Masten, die auch da sind: Abschnitte außerhalb der Reichweite weg
    L2 = []
    for k, f in L:
        q = [(f[i], f[i + 1]) for i in range(0, len(f), 2)]; r = R.get(k, 500) + 400; d = TR.query(np.array(q))[0] < (r if w != 'sax' else 1e9); i = 0
        while i < len(q):
            if d[i]:
                j = i
                while j + 1 < len(q) and d[j + 1]: j += 1
                if j > i: L2.append([k, [v for p in q[i:j + 1] for v in p]])
                i = j
            i += 1
    # Punkt- und Flächeneintrag derselben Hütte, desselben Spielplatzes: Fläche gewinnt
    for k in ('shelter', 'spielplatz', 'rastplatz', 'camp'):
        F = [Polygon([(a[1][i], a[1][i + 1]) for i in range(0, len(a[1]), 2)]).buffer(6) for a in A if a[0] == k and len(a[1]) >= 8]
        if k in P: P[k] = [q for q in P[k] if not any(f.contains(__import__('shapely.geometry', fromlist=['Point']).Point(q[0], q[1])) for f in F)]
    by = collections.defaultdict(list)
    for g, sf in PED: by['sett' if sf in ('sett', 'cobblestone', 'unhewn_cobblestone') else 'asphalt' if sf in ('asphalt', 'concrete') else 'paving_stones'].append(g)
    done = None
    for sf in ('paving_stones', 'sett', 'asphalt'):
        if not by[sf]: continue
        u = unary_union(by[sf]); u = u.difference(done) if done is not None else u; done = u if done is None else done.union(u)
        for p in getattr(u, 'geoms', [u]):
            if p.geom_type == 'Polygon' and p.area >= 25: A.append(['platz', [v for q in p.simplify(0.4).exterior.coords for v in (round(q[0], 1), round(q[1], 1))], '', sf]); c['platz'] += 1
    O = {'p': P, 'a': A, 'l': L2, 'fn': FN, 'src': 'OpenStreetMap (ODbL) 2026-12-21'}
    if cz: 
        q = [xy(f) for f in cz]; b = box(S[:, 0].min() - 3000, S[:, 1].min() - 3000, S[:, 0].max() + 3000, S[:, 1].max() + 3000); u = unary_union([Polygon(f).buffer(0) for f in q]).intersection(b).simplify(8)
        O['cz'] = [[round(v) for p in g.exterior.coords for v in p] for g in getattr(u, 'geoms', [u]) if g.geom_type == 'Polygon' and g.area > 1e4]
    s = json.dumps(O, separators=(',', ':'), ensure_ascii=False); open(H + '/../' + w + '/osm_obj.json', 'w').write(s); print(w, len(s), len(gzip.compress(s.encode())), sorted(c.items(), key=lambda x: -x[1]), 'cz', len(O.get('cz', [])))
if __name__ == '__main__':
    cz = json.load(open(ARB + '/cz.json')) if os.path.exists(ARB + '/cz.json') else None
    for q, W in (('sax', ['sax']), ('erz', ['erz', 'erz40', 'erz60', 'erz80', 'erz150'])):
        El = [json.loads(l) for l in gzip.open(ARB + '/' + q + '.jsonl.gz', 'rt', encoding='utf8')]; print(q, len(El))
        for w in W: welt(w, El, cz)
