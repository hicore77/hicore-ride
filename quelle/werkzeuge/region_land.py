#!/usr/bin/env python3
"""0.209.0: Länderraster (Deutschland/Polen/Tschechien) für Region Nord + Zittau, 250-m-Zellen, aus den OSM-Staatsgrenzen (admin_level=2, Overpass in der Sandbox:
   way(50.70,14.20,51.35,15.15)[boundary=administrative][admin_level=2];out geom; -> Linien in Zittau-Koordinaten als grenze.json).
Aufruf: python3 region_land.py grenze.json  ->  quelle/regionen/nord/land.json  {x0,z0,c,nx,nz,r:[Wert,Anzahl,...]} (0 DE, 1 PL, 2 CZ, zeilenweise lauflängenkodiert).
Das Spiel nimmt es für Farbe der Wegweiser/Ortstafeln (blau/weiß in CZ/PL). Lizenz der Grenzen: ODbL."""
import sys, os, json
from shapely.geometry import LineString, Point, box
from shapely.ops import polygonize, unary_union
X0, Z0, X1, Z1, C = -32400, -46800, 22600, 6100, 250
L = json.load(open(sys.argv[1]))
lines = [LineString(p) for p in L if len(p) >= 2]
B = box(X0 - 2000, Z0 - 2000, X1 + 2000, Z1 + 2000)
faces = list(polygonize(unary_union(lines + [B.exterior])))
SAMP = [(0, 17642, -34099), (0, -4973, -27243), (0, 4000, -5500), (0, -21956, -36837), (0, -9193, -9424), (0, -11114, -17600), (0, 3000, -2000),
        (1, 18829, -33140), (1, 15035, -6425), (1, 21435, -44059), (1, 19500, -20000),
        (2, -12866, -11329), (2, 7286, -248), (2, 16085, 3641), (2, -20169, -17056), (2, -22732, 5631), (2, -16428, -7187)]
fc = []
for f in faces:
  if not f.intersects(B): fc.append(None); continue
  v = [k for k, x, z in SAMP if f.contains(Point(x, z))]
  if v: fc.append(max(set(v), key=v.count)); continue
  rp = f.representative_point(); fc.append(min(SAMP, key=lambda s: (s[1] - rp.x) ** 2 + (s[2] - rp.y) ** 2)[0])
print('Flächen', len(faces), [(round(f.area / 1e6), c) for f, c in zip(faces, fc) if c is not None and f.area > 1e6])
nx, nz = (X1 - X0) // C, (Z1 - Z0) // C
from shapely.prepared import prep
P = [(prep(f), c) for f, c in zip(faces, fc) if c is not None]
G = []
for j in range(nz):
  for i in range(nx):
    pt = Point(X0 + (i + 0.5) * C, Z0 + (j + 0.5) * C); v = 0
    for pf, c in P:
      if pf.contains(pt): v = c; break
    G.append(v)
R = []
for v in G:
  if R and R[-2] == v: R[-1] += 1
  else: R += [v, 1]
OD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'regionen', 'nord')
json.dump({'x0': X0, 'z0': Z0, 'c': C, 'nx': nx, 'nz': nz, 'r': R}, open(os.path.join(OD, 'land.json'), 'w'), separators=(',', ':'))
print('Raster', nx, nz, 'Läufe', len(R) // 2, 'Anteile', {k: G.count(k) for k in (0, 1, 2)})
