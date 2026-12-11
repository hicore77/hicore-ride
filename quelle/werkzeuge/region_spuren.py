#!/usr/bin/env python3
"""0.210.0 Abbiegespuren Region Nord: Rohdaten aus osm_region_spuren.py (rspuren.json, OSM-Wege mit lanes/turn:lanes,
Abkürzungen wie ZGZT: tl, :f, :b, ds) auf das filtern, was das Spiel für Pfeile/Einordnen braucht:
Wege mit turn:lanes (mind. 2 Spuren), nicht ganz im Zittau-Rechteck (dort gilt zt/zt2.json), nur Schlüssel tl/tl:f/tl:b/lanes/oneway/ref.
Zielangaben je Spur (destination:lanes) bleiben draußen: Vorwegweiser je Weg wären je ein eigenes Schildbild (ca. 0,8 MB GPU),
die Region hat dafür die Tabellenwegweiser (0.209.0).
Aufruf: python3 region_spuren.py rspuren.json  ->  quelle/regionen/nord/spuren.json"""
import json, sys, os
X0, Z0, X1, Z1 = -8568, -12781, 5248, 6028
src = json.load(open(sys.argv[1]))
inz = lambda p: X0 <= p[0] <= X1 and Z0 <= p[1] <= Z1
KEEP = ('tl', 'tl:f', 'tl:b', 'lanes', 'oneway', 'ref')
out = [['M', 0, 0]]
for w in src[1:]:
  t, P = w
  tl = [t[k] for k in ('tl', 'tl:f', 'tl:b') if k in t]
  if not tl or max(len(v.split('|')) for v in tl) < 2 or all(inz(p) for p in P) or len(P) < 2: continue
  out.append([{k: t[k] for k in KEEP if k in t}, P])
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'regionen', 'nord', 'spuren.json')
s = json.dumps(out, separators=(',', ':'), ensure_ascii=False); open(dst, 'w').write(s); print(len(out) - 1, 'Wege', len(s), 'Bytes')
