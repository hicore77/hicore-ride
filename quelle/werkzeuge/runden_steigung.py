#!/usr/bin/env python3
# 0.481.0 Feste Runden einer Welt gegen die amtlichen Laserscan-Höhen: falsche Rampen, falsche Wellen, Höhenmeter. Dreiländereck.
# Aufruf: python3 runden_steigung.py DGM_ORDNER AUSGABE.json RH.json [RH.json …]     RH aus tests/trundenhoehe_snip.js, DGM_ORDNER aus zittau_dgm_holen.py (sn.npy, cz.npy)
# Rampe falsch = Steigung über 20 m im Spiel mindestens 8 Punkte steiler als die steilste echte im Umkreis von 25 m. Brücken, Unterführungen und 60 m daneben zählen dort nicht (im Geländemodell fehlt die Fahrbahn).
# Brücken extra: echte Fahrbahn = gerade Linie zwischen den Widerlagern; Ergebnis im Schlüssel bruecken.
import sys, os, json, base64
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zittau_dgm_holen import utm, E0, N1, C
from netz_steigung import buckel
def dgm_fn(od):   # Höhe über NN minus 300 (Spielhöhe) an Spielkoordinaten; Sachsen zuerst, sonst Tschechien (Höhensystem Bpv, Versatz an der Grenze gemessen und abgezogen)
    S = np.load(os.path.join(od, 'sn.npy'), mmap_mode='r'); Z = np.load(os.path.join(od, 'cz.npy'), mmap_mode='r') if os.path.exists(os.path.join(od, 'cz.npy')) else None; off = 0.0
    if Z is not None:
        r, c = slice(None, None, 7), slice(None, None, 7); u = np.asarray(S[r, c]) - np.asarray(Z[r, c]); u = u[np.isfinite(u)]
        if len(u) > 500: off = float(np.median(u)); print('Sachsen minus Tschechien an der Grenze: Mitte %.2f m, Streuung %.2f m, %d Punkte' % (off, 1.48 * np.median(np.abs(u - off)), len(u)))
    def f(x, z):
        e, n = utm(x, z); q = [(N1 - n) / C - .5, (e - E0) / C - .5]; a = nd.map_coordinates(S, q, order=1, cval=np.nan)
        if Z is not None: b = nd.map_coordinates(Z, q, order=1, cval=np.nan) + off; a = np.where(np.isfinite(a), a, b)
        return a - 300
    return f
def brueckenrampen(f, dateien):   # falsche Rampen auf und an Brücken und Treppen
    S = []; nb = 0
    for fn in dateien:
        d = json.load(open(fn)); A = np.frombuffer(base64.b64decode(d['d']), np.float32).reshape(-1, 4).astype(float); o = 0
        for R in d['runden']:
            a = A[o:o + R['p']]; o += R['p']; y = a[:, 2]; B = a[:, 3] >= 8; J, m = nd.label(B)
            if not m: continue
            r = f(a[:, 0], a[:, 1]); t = r.copy(); nb += m; hoch = lambda i: r[i] if np.isfinite(r[i]) else -1e9
            for j in range(1, m + 1):
                w = np.where(J == j)[0]; i0, i1 = w[0] - 2, w[-1] + 2
                if i0 < 0 or i1 >= len(y): continue
                l = max(range(max(0, i0 - 2), i0 + 2), key=hoch); q = max(range(i1 - 1, min(len(y), i1 + 3)), key=hoch); t[l:q + 1] = np.interp(np.arange(l, q + 1), [l, q], [r[l], r[q]])
            br = nd.maximum_filter1d(B.astype(int), 17) > 0; g = (y[4:] - y[:-4]) / .2; h = (t[4:] - t[:-4]) / .2; h = np.where(np.isfinite(h), h, 99); u = np.where(br[2:-2], np.abs(g) - nd.maximum_filter1d(np.abs(h), 9), 0); K, n = nd.label(u > 5)
            for j in range(1, n + 1):
                w = np.where(K == j)[0]; k = w[u[w].argmax()]; i = k + 2
                if u[k] <= 8: continue
                z = next((z for z in S if np.hypot(z['x'] - a[i, 0], z['z'] - a[i, 1]) < 60), None)
                if z: z['auch'].append([R['id'], int(i * 5)])
                else: S.append(dict(runde=R['n'], id=R['id'], m=int(i * 5), x=int(a[i, 0]), z=int(a[i, 1]), spiel=round(g[k]), echt_max=round(float(np.abs(h[max(0, k - 4):k + 5]).max())), lang=int(len(w) * 5), art=int(a[i, 3]), auch=[]))
    S.sort(key=lambda s: s['echt_max'] - abs(s['spiel'])); print(nb, 'Brücken und Treppen auf den Runden, falsche Rampen dort an', len(S), 'Orten'); return S
if __name__ == '__main__':
    f = dgm_fn(sys.argv[1]); out = []; stellen = []; G = [0.0] * 8
    for fn in sys.argv[3:]:
        d = json.load(open(fn)); A = np.frombuffer(base64.b64decode(d['d']), np.float32).reshape(-1, 4).astype(float); o = 0
        for R in d['runden']:
            a = A[o:o + R['p']]; o += R['p']; y = a[:, 2]; r = f(a[:, 0], a[:, 1]); br = nd.maximum_filter1d((a[:, 3] >= 8).astype(int), 25) > 0
            # Brücken fehlen im Geländemodell: tiefe schmale Kerben überspringen
            ok = np.isfinite(r); q = dict(id=R['id'], n=R['n'], rad=R['rad'], km=round(R['L'] / 1000, 1), gedeckt=round(100 * ok.mean())); L, n = nd.label(ok); hs = he = 0.0; b1 = e1 = b3 = e3 = f1 = 0; km = 0; ab = []; st = []
            for l in range(1, n + 1):
                s = np.where(L == l)[0]
                if len(s) < 40: continue
                Y, D, B = y[s], r[s], br[s]; km += len(s) * .005; ab.append((Y - D)[~B]); D = nd.gaussian_filter1d(D, 0.8); hs += np.maximum(np.diff(nd.gaussian_filter1d(Y, 2)), 0).sum(); he += np.maximum(np.diff(nd.gaussian_filter1d(D, 2)), 0).sum()
                b1 += len(buckel(Y, 1)); e1 += len(buckel(D, 1)); b3 += len(buckel(Y, .3)); e3 += len(buckel(D, .3))
                g = (Y[4:] - Y[:-4]) / .2; h = (D[4:] - D[:-4]) / .2; u = np.where(B[2:-2], 0, np.abs(g) - nd.maximum_filter1d(np.abs(h), 9)); J, m = nd.label(u > 5)
                for j in range(1, m + 1):
                    w = np.where(J == j)[0]; k = w[u[w].argmax()]; i = s[k + 2]
                    if u[k] > 8: stellen.append(dict(runde=R['n'], id=R['id'], m=int(i * 5), x=int(a[i, 0]), z=int(a[i, 1]), spiel=round(g[k]), echt=round(h[k]), echt_max=round(float(np.abs(h[max(0, k - 4):k + 5]).max())), lang=int(len(w) * 5), art=int(a[i, 3]))); st.append(i * 5)
            if not km: out.append(q); continue
            ab = np.concatenate(ab); q.update(km_geprueft=round(km, 1), ab5=round(float(np.percentile(ab, 5)), 1), ab50=round(float(np.median(ab)), 1), ab95=round(float(np.percentile(ab, 95)), 1), ab_max=round(float(np.abs(ab).max()), 1), hm_spiel=round(hs), hm_echt=round(he), wellen1=[round(b1 / km, 2), round(e1 / km, 2)], wellen30=[round(b3 / km, 2), round(e3 / km, 2)], rampen=len(st)); out.append(q); G = [G[0] + km, G[1] + hs, G[2] + he, G[3] + b1, G[4] + e1, G[5] + b3, G[6] + e3, G[7] + len(st)]
    S = []; stellen.sort(key=lambda s: -(abs(s['spiel']) - s['echt_max']))
    for s in stellen:   # gleiche Stelle auf mehreren Runden einmal
        t = next((t for t in S if np.hypot(t['x'] - s['x'], t['z'] - s['z']) < 60), None)
        if t: t.setdefault('auch', []).append([s['id'], s['m']])
        else: S.append(s)
    BR = brueckenrampen(f, sys.argv[3:]); json.dump(dict(runden=out, stellen=S, bruecken=BR), open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
    print('%.0f km geprüft, Höhenmeter Spiel %.0f echt %.0f, Wellen ab 1 m je km Spiel %.2f echt %.2f, ab 30 cm Spiel %.2f echt %.2f, falsche Rampen %d an %d Orten' % (G[0], G[1], G[2], G[3] / G[0], G[4] / G[0], G[5] / G[0], G[6] / G[0], G[7], len(S)))
    for s in S[:25] + BR: print(s)
