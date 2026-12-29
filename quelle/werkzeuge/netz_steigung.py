#!/usr/bin/env python3
# 0.462.0 Steigungen und Wellen im ganzen befahrbaren Netz einer Kachelwelt messen, auf Wunsch gegen amtliche Laserscan-Höhen.
# Aufruf: python3 netz_steigung.py AUSGABE_ORDNER DUMP.json [DUMP.json …] [--dgm ORDNER]     DUMPs aus tests/tnetzdump_snip.js, ORDNER mit dgm10_*.npz (siehe werkzeuge/zittau_dgm.py)
# Netzkanten werden an Kreuzungen in der geradesten Richtung zu Ketten verbunden, sonst sähe man Buckel über Kreuzungen hinweg nicht.
import sys, os, json, base64, collections
import numpy as np
from scipy import ndimage as nd
def lade(files):
    K, A = [], []
    for f in files:
        d = json.load(open(f)); a = np.frombuffer(base64.b64decode(d['d']), np.float32).reshape(-1, 4); o = 0
        for k in d['kopf']: K.append(k); A.append(a[o:o + k[7]]); o += k[7]
    return K, A
ART = lambda k: {'r': 'Hauptstraße', 's': 'Ortsstraße', 'w': 'Weg'}[k[1]]
def ketten(K, A):
    inc = collections.defaultdict(list)
    for i, k in enumerate(K): inc[k[4]].append((i, 0)); inc[k[5]].append((i, 1))
    def ri(i, e):   # Richtung vom Knoten weg
        a = A[i]; m = min(len(a) - 1, 3); v = a[m, :2] - a[0, :2] if e == 0 else a[-1 - m, :2] - a[-1, :2]; return v / (np.hypot(*v) + 1e-6)
    mate = {}
    for n, L in inc.items():
        R = [(i, e, ri(i, e)) for i, e in L]; P = sorted((float(R[x][2] @ R[y][2]), x, y) for x in range(len(R)) for y in range(x) if (K[R[x][0]][1] == 'r') == (K[R[y][0]][1] == 'r')); u = set()
        for c, x, y in P:
            if c > -0.5: break
            if x in u or y in u: continue
            u |= {x, y}; mate[R[x][:2]] = R[y][:2]; mate[R[y][:2]] = R[x][:2]
    seen = set(); out = []
    for i in range(len(K)):
        if i in seen: continue
        s, e = i, 0; g = {i}
        while (s, e) in mate:   # zum Anfang laufen
            j, f = mate[(s, e)]
            if j in g: break
            g.add(j); s, e = j, 1 - f
        ch = []; 
        while s not in seen:
            seen.add(s); ch.append((s, e)); m = mate.get((s, 1 - e))
            if not m: break
            s, e = m
        out.append(ch)
    return out
def kette(ch, A):
    P, I = [], []
    for n, (i, e) in enumerate(ch):
        a = A[i] if e == 0 else A[i][::-1]; a = a[1:] if n else a; P.append(a); I.append(np.full(len(a), i))
    return np.concatenate(P), np.concatenate(I)
def auf5(P, I):   # genau alle 5 m
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]); t = np.arange(0, s[-1] + 1e-6, 5.0); j = np.clip(np.searchsorted(s, t), 0, len(s) - 1)
    return np.stack([np.interp(t, s, P[:, c]) for c in range(P.shape[1])], 1), I[j]
def buckel(y, p):   # Kuppen, die sich um mindestens p über beide Nachbarmulden heben: Stellen
    o = []; up = True; hi = lo = y[0]; ih = 0
    for i, v in enumerate(y):
        if up:
            if v > hi: hi, ih = v, i
            if v < hi - p:
                if hi - lo >= p: o.append(ih)
                up = False; lo = v
        else:
            if v < lo: lo = v
            if v > lo + p: up = True; hi, ih = v, i
    return o
if __name__ == '__main__':
    args = sys.argv[1:]; dg = args[args.index('--dgm') + 1] if '--dgm' in args else None; args = args[:args.index('--dgm')] if dg else args
    out = args[0]; os.makedirs(out, exist_ok=True); K, A = lade(args[1:]); C = ketten(K, A); print(len(K), 'Kanten,', len(C), 'Ketten')
    T = collections.defaultdict(lambda: collections.Counter()); S = []
    for ch in C:
        P, I = kette(ch, A); P, I = auf5(P, I)
        if len(P) < 5: continue
        k = K[I[len(I) // 2]]; geb = 'Nord' if (k[3] < 0 or k[8].startswith('#')) else 'Zittau'; a = ART(k); y = P[:, 2]; t = T[a]; t['km'] += len(P) * 0.005
        for p, nm in ((0.1, 'b10'), (0.3, 'b30'), (1.0, 'b100')): t[nm] += len(buckel(y, p))
        g = (y[4:] - y[:-4]) / 20 * 100
        for w in (10, 12, 15, 20, 25, 30, 40): t['s%d' % w] += float((np.abs(g) > w).sum()) * 0.005
    for a, t in T.items(): print(a, 'km %.0f' % t['km'], '| Buckel je km ab 10/30/100 cm: %.1f %.1f %.2f' % tuple(t[x] / t['km'] for x in ('b10', 'b30', 'b100')), '| km steiler als', {w: round(t['s%d' % w], 1) for w in (10, 12, 15, 20, 25, 30, 40)})
