#!/usr/bin/env python3
# 0.418.0 Vergleicht jeden Meter der 75 Runden der Sächsischen Schweiz mit dem amtlichen Geländemodell. Aufruf: python3 sax_dgm_pruef.py AUSGABE_VON_tdgm_snip.json dgm5.npz
# Soll: Spiel minus DGM 5/95 % innerhalb ±0,25 m; „steiler als echt“ (20 m) über 15 Prozentpunkte: 0 Stellen. Bekannt und unvermeidlich (Stützmauer neben der Bundesstraße, 10-m-Gelände): r50a/r50b in der Altstadt Königstein, 24 statt 13 % auf 20 m.
import json, sys
import numpy as np
from scipy import ndimage as nd
h = np.load(sys.argv[2])['h'].astype(float) / 10; h[h < -3000] = -9999
def dgm(x, z): return nd.map_coordinates(h, [(z + 4000) / 5, (x + 9000) / 5], order=1) - 300
n = 0; A = []; F = {5: [], 20: []}; S = []
for e in json.load(open(sys.argv[1])):
    a = np.array(e['l'])
    if len(a) < 12 or e['br']: continue   # Brücken fehlen im Geländemodell
    y, d = a[:, 2], dgm(a[:, 0], a[:, 1])
    if (d < -250).any(): continue
    n += len(a); A.append(y - d)
    for w in F:
        if len(a) <= w: continue
        s, t = (y[w:] - y[:-w]) / w * 100, (d[w:] - d[:-w]) / w * 100; m = nd.maximum_filter1d(np.abs(t), 25); q = np.abs(s) - m; j = int(q.argmax())
        F[w].append((round(q[j]), round(s[j]), round(t[j]), e['r'], e['s'] + j, int(a[j, 0]), int(a[j, 1]), e.get('wid')))
        if w == 20: j = int(np.abs(s).argmax()); S.append((round(abs(s[j])), round(m[j]), e['r'], e['s'] + j, int(a[j, 0]), int(a[j, 1]), e.get('wid')))
A = np.concatenate(A); print('%.0f km, Spiel minus DGM 1/5/50/95/99 %%: %s m' % (n / 1000, np.percentile(A, [1, 5, 50, 95, 99]).round(2)))
for w, f in F.items():
    f.sort(key=lambda x: -x[0]); print('%d m steiler als echt: über 8 Punkte %d, über 15 Punkte %d Stellen [Punkte, Spiel %%, echt %%, Runde, Meter, x, z, OSM-Weg]' % (w, sum(x[0] > 8 for x in f), sum(x[0] > 15 for x in f))); [print('  ', x) for x in f[:8]]
print('steilste 20 m [Spiel %, echt %, Runde, Meter, x, z, OSM-Weg]'); [print('  ', x) for x in sorted(S, key=lambda x: -x[0])[:15]]
