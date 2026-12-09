#!/usr/bin/env python3
# 0.160.0 Ortsnamen Dreiländereck für große Karte/Minikarte (Heiko 09.12.2026: „auf der Karte fehlen die ganzen Orte“).
# Quelle: Overture Maps divisions/division (OSM-abgeleitet, ODbL), Punkte subtype=locality, vorher nach /tmp/ov geladen:
#   OVBB=14.28,15.06,50.795,51.27 python3 ovh.py release/<R>/theme=divisions/type=division/ /tmp/ov/division.parquet id,bbox,subtype,class,names,population,country,geometry,admin_level
# Ausgabe quelle/regionen/nord/orte.json: [[rang, name, x, z], …], rang 0 Stadt (≥20.000 EW), 1 Kleinstadt, 2 Dorf, 3 Weiler, 4 Orts-/Stadtteil (neighborhood/macrohood, nur wenn kein gleichnamiger Ort ≤ 2 km).
# Im Zittau-Rechteck (ZREG) nur Orte, die ZGNET.pois noch nicht hat (gleicher Name ≤ 2 km gilt als vorhanden).
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_nord import xz, ZREG, X0, Z0, X1, Z1, OD
import pyarrow.parquet as pq
from shapely import wkb

FIX = {'Reichenbach/O.L.': ('Reichenbach', 1), 'Neugersdorf': (None, 1), 'Ebersbach': (None, 1), 'Großpostwitz': (None, 2), 'Baruth': (None, 2), 'Niedergurig': (None, 2), 'Guttau': (None, 2), 'Bautzen': (None, 0)}
SKIP = {'Kottmar', 'Vierkirchen', 'Neißeaue', 'Wilthen Stadt', 'Großpostwitz/Oberlausitz', 'Weißer Schöps/Neiße'}
RK = {'city': 0, 'town': 1, 'village': 2, 'hamlet': 3}

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ov/division.parquet'
    zg = json.load(open(os.path.join(OD, '..', '..', 'zg2', 'zg_net.json')))['pois']
    have = [(p[1], p[3], p[4]) for p in zg if p[0] in ('town', 'village', 'hamlet', 'city')]
    out = []
    for r in pq.read_table(src).to_pylist():
        sub = r['subtype']
        if sub not in ('locality', 'neighborhood', 'macrohood'): continue
        nm = (r['names'] or {}).get('primary') or ''
        if not nm or nm in SKIP: continue
        if ' - ' in nm: nm = nm.split(' - ')[0].strip()   # zweisprachig deutsch/sorbisch: deutscher Name
        cl = r['class']; pop = r['population'] or 0
        if sub != 'locality':
            if any(c.isdigit() for c in nm) or nm.startswith('Osiedle'): continue
            rk = 4
        elif nm in FIX and cl is None:
            n2, rk = FIX[nm]; nm = n2 or nm
        elif cl in RK:
            rk = RK[cl]
        else:   # Overture ohne Klasse: Gemeindeverbände („A-B“, „A/B“) weg, polnische Dörfer bleiben
            if '-' in nm or '/' in nm or r['country'] != 'PL': continue
            rk = 2
        if rk == 1 and pop >= 20000: rk = 0
        g = wkb.loads(r['geometry']); x, z = xz(g.x, g.y)
        if not (X0 < x < X1 and Z0 < z < Z1): continue
        if ZREG[0] - 1500 < x < ZREG[2] + 1500 and ZREG[1] - 1500 < z < ZREG[3] + 1500 and any(h[0] == nm and math.hypot(h[1] - x, h[2] - z) < 2000 for h in have): continue
        out.append([rk, nm, round(x, 1), round(z, 1), pop])
    out.sort(key=lambda o: (o[0], -o[4]))
    res = []
    for o in out:   # gleicher Name ≤ 2 km doppelt (Overture hat Orte teils zweimal)
        if any(q[1] == o[1] and math.hypot(q[2] - o[2], q[3] - o[3]) < (6000 if o[0] <= 1 else 2000) for q in res) or (o[0] == 4 and any(h[0] == o[1] and math.hypot(h[1] - o[2], h[2] - o[3]) < 2000 for h in have)): continue
        res.append(o)
    res = [o[:4] for o in res]
    json.dump(res, open(os.path.join(OD, 'orte.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    import collections
    print(len(res), collections.Counter(o[0] for o in res))
    print([o[1] for o in res if o[0] <= 1])

if __name__ == '__main__': main()
