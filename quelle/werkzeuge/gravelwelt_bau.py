#!/usr/bin/env python3
"""Baut die erfundene Welt „Gravelparadies“ (Kennung gwelt) aus dem Entwurf (quelle/gwelt/entwurf.npz) im selben Datenformat wie quelle/sax.

  python3 werkzeuge/gravelwelt_bau.py [--bild /tmp/ordner]      (braucht numpy, scipy, pillow, contourpy, shapely; ca. 1 min)

Entwurf: Gelände 10 m (h in 5 cm), Seen, Gegenden, Wald, 133 Wege mit Höhen (höchstens 6 %), Wegarten, zehn Runden. x Ost, y Nord in m, Wegegebiet 0..10000 x 0..8000.
Spiel: x = (Ost - 5000) * S, z = -(Nord - 4000) * S. Alles ist aus festen Zufallszahlen gerechnet: gleicher Entwurf = gleiche Welt.
Erweitern: Entwurf um Wege/Gelände ergänzen (rundherum liegen 2,5 km fertige Landschaft ohne Wege), dieses Skript neu laufen lassen, danach build_gpu.py.
"""
import numpy as np, json, base64, struct, math, sys, os
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, vstack as spv, diags
from scipy.sparse.linalg import cg
from PIL import Image
import contourpy
from shapely.geometry import Polygon, LineString

HIER = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HIER, '..', 'gwelt') + '/'
BILD = sys.argv[sys.argv.index('--bild') + 1] + '/' if '--bild' in sys.argv else None
S, Y0, RA = 1.025, 250.0, 2500
GX0, GZ0, GX1, GZ1 = -7600, -6600, 7600, 6600            # 10-m-Gelände, Bodenklassen, Satellitenfarbe nah
FX0, FZ0, FNX, FNZ, FC = -18000, -16800, 1201, 1121, 30   # Fernsicht 30 m
D = np.load(OUT + 'entwurf.npz')
E, OFF, T = D['E'], D['off'], D['T']
def sp(e, n): return (np.asarray(e, float) - 5000) * S, -(np.asarray(n, float) - 4000) * S
PW = [np.stack(sp(*D['P'][a:b].T), 1) for a, b in zip(OFF, OFF[1:])]; HW = [D['hw'][a:b].astype(float) for a, b in zip(OFF, OFF[1:])]; TW = [T[a:b].copy() for a, b in zip(OFF, OFF[1:])]
def ent(z, x):   # Spielpunkt -> Zeile, Spalte im Entwurfsraster (Zellmitten)
    return ((-z / S + 4000) + RA) / 10 - .5, ((x / S + 5000) + RA) / 10 - .5
def noise(wl, seed, X, Z, o=3):
    r = np.random.default_rng(7000 + seed); g = r.normal(size=(int(40000 / wl) + 9, int(40000 / wl) + 9)); return nd.map_coordinates(g, [(Z + 20000) / wl + 2, (X + 20000) / wl + 2], order=o, mode='nearest').astype(np.float32)
sm01 = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))

# ---------- Wege: zwei Stellen, an denen sich Wege ohne Kreuzung fast berühren, auseinanderziehen ----------
def tausch(i, j, leg=42.):   # zwei Wege vom selben Knoten kreuzen sich unterwegs: Enden tauschen, an der Stelle zwei weite Bögen (Abstand rund 25 m). So kreuzt sich keine Runde selbst (40er und 50er)
    a0, a1 = D['E'][i][:2]; b0, b1 = D['E'][j][:2]; n = ({int(a0), int(a1)} & {int(b0), int(b1)}).pop(); fa, fb = int(a0) == n, int(b0) == n
    A, B = [[W[i] if fa else W[i][::-1] for W in (PW, HW, TW)], [W[j] if fb else W[j][::-1] for W in (PW, HW, TW)]]; X = LineString(A[0]).intersection(LineString(B[0])); X = max(getattr(X, 'geoms', [X]), key=lambda q: LineString(A[0]).project(q))
    def teil(W, von, bis): s = np.r_[0, np.cumsum(np.hypot(*np.diff(W[0], axis=0).T))]; m = (s >= von) & (s <= bis); return [w[m] for w in W]
    sa, sb = LineString(A[0]).project(X), LineString(B[0]).project(X); x = np.array([X.x, X.y])
    def fuege(U, V): t = np.linspace(0, 1, 16)[1:-1, None]; p, q = U[0][-1], V[0][0]; b = (1 - t) ** 2 * p + 2 * t * (1 - t) * x + t ** 2 * q; return [np.vstack([U[0], b, V[0]]), np.r_[U[1], U[1][-1] + (V[1][0] - U[1][-1]) * t[:, 0], V[1]], np.r_[U[2], np.where(t[:, 0] < .5, U[2][-1], V[2][0]), V[2]]]
    NA, NB = fuege(teil(B, 0, sb - leg), teil(A, sa + leg, 1e9)), fuege(teil(A, 0, sa - leg), teil(B, sb + leg, 1e9))
    for k, N, f in ((i, NA, fa), (j, NB, fb)): PW[k], HW[k], TW[k] = [w if f else w[::-1].copy() for w in N]
    print('Enden getauscht', i, j, 'Knoten', n, 'bei', np.round(x).tolist(), 'Abstand %.0f m' % LineString(NA[0][20:]).distance(LineString(NB[0][20:])))
for i, j in ((55, 98), (106, 123)): tausch(i, j)
def auseinander(i, j, soll=17., sig=45.):
    for _ in range(30):
        P, Q = PW[i], PW[j]; d, q = cKDTree(Q).query(P); ends = np.vstack([P[[0, -1]], Q[[0, -1]]]); frei = cKDTree(ends).query(P)[0] > 70; d = np.where(frei, d, 1e9); k = int(d.argmin())
        if d[k] >= soll: return round(float(d[k]), 1)
        a = P[k]; b = Q[q[k]]; tP = P[min(k + 3, len(P) - 1)] - P[max(k - 3, 0)]; n = np.array([-tP[1], tP[0]]) / np.hypot(*tP); s = np.sign(((a - b) * n).sum()) or 1; v = n * s * min(3., (soll - d[k]) / 2 + .3)
        for W, m, vz in ((P, a, 1), (Q, b, -1)):
            r = np.hypot(*(W - m).T); f = np.exp(-(r / sig) ** 2) * sm01(np.hypot(*(W - W[0]).T) / 60) * sm01(np.hypot(*(W - W[-1]).T) / 60); W += vz * v * f[:, None]
    return round(float(d[k]), 1)
paare = []
TR = [cKDTree(p) for p in PW]
for i in range(len(PW)):
    for j in range(i + 1, len(PW)):
        if (PW[i].max(0) + 20 < PW[j].min(0)).any() or (PW[j].max(0) + 20 < PW[i].min(0)).any(): continue
        en = np.vstack([PW[i][[0, -1]], PW[j][[0, -1]]]); d = TR[j].query(PW[i])[0]; d[cKDTree(en).query(PW[i])[0] < 70] = 1e9
        if d.min() < 14: paare.append((i, j, round(float(d.min()), 1), 'Kreuzung' if LineString(PW[i][15:-15]).crosses(LineString(PW[j][15:-15])) else auseinander(i, j)))   # echte Kreuzung auf gleicher Höhe: das Spiel macht daraus einen Knoten
print('Wege auseinandergezogen (Nr, Nr, vorher, nachher):', paare)

# ---------- Gelände 10 m ----------
nx, nz = (GX1 - GX0) // 10 + 1, (GZ1 - GZ0) // 10 + 1
gx = GX0 + 10. * np.arange(nx); gz = GZ0 + 10. * np.arange(nz); X, Z = np.meshgrid(gx, gz)
RC = ent(Z, X); hE = D['h'].astype(np.float32) / 20; lid = D['lid']; lvl = D['lvl']
nah = lambda a, o=1: nd.map_coordinates(a.astype(np.float32), RC, order=o, mode='nearest')
trock = np.where(lid >= 0, np.nan, hE); i0 = nd.distance_transform_edt(lid >= 0, return_distances=False, return_indices=True); hL = hE[tuple(i0)]   # Land unter dem Wasser vom Ufer aus fortgesetzt
H = nah(nd.gaussian_filter(hL, .8), 3)
H += .55 * noise(170, 1, X, Z) + .28 * noise(62, 2, X, Z)      # feine Unruhe, die im 10-m-Entwurf fehlt
# Seen und Moortümpel: Uferlinie aus dem geglätteten Abstand plus Rauschen, damit nichts nach Raster aussieht
lab, nl = nd.label(lid == 100, np.ones((3, 3))); SEEN = []
f5x = np.arange(GX0, GX1 + 1, 5.); f5z = np.arange(GZ0, GZ1 + 1, 5.)
def see(mask, y, name, unruhe):
    r, c = np.where(mask); e0, e1, n0, n1 = c.min() * 10 - RA, c.max() * 10 - RA + 10, r.min() * 10 - RA, r.max() * 10 - RA + 10
    (xa, xb), (zb, za) = sp([e0 - 60, e1 + 60], [n0 - 60, n1 + 60]); x = np.arange(math.floor(xa / 5) * 5, xb + 5, 5.); z = np.arange(math.floor(za / 5) * 5, zb + 5, 5.); XX, ZZ = np.meshgrid(x, z)
    sd = nd.distance_transform_edt(mask) - nd.distance_transform_edt(~mask); a, b = ent(ZZ, XX); d = nd.map_coordinates(nd.gaussian_filter(sd, 1.2), [a, b], order=1, mode='nearest') * 10 * S
    d = d + unruhe * (noise(95, 11, XX, ZZ) * .6 + noise(38, 12, XX, ZZ) * .4) + 2
    L = [q for q in contourpy.contour_generator(x, z, d).lines(0.0) if len(q) > 8]; L = [Polygon(q).buffer(0) for q in L]; g = max(L, key=lambda q: q.area)
    SEEN.append(dict(n=name, y=y, x=x, z=z, d=d, g=g, a=g.area))
NAMEN = ['Langer See', 'Schilfsee', 'Waldsee', 'Spiegelsee', 'Felsensee', 'Mühlteich', 'Birkenteich', 'Forellenteich', 'Hüttenteich', 'Südsee', 'Westsee', 'Nordteich', 'Kiefernteich', 'Fuchsteich', 'Kleiner See']
for i in range(15): see(lid == i, float(lvl[i]), NAMEN[i], 9)
for i in range(1, nl + 1): m = lab == i; see(m, float(np.median(hE[m])) - .1, '', 7)
print(len(SEEN), 'Gewässer', round(sum(s['a'] for s in SEEN) / 1e4), 'ha')
SD = np.full(H.shape, -1e3, np.float32); SY = np.zeros(H.shape, np.float32)   # Abstand zum Ufer (innen positiv), Spiegel
for s in SEEN:
    a, b = int(round((s['x'][0] - GX0) / 5)), int(round((s['z'][0] - GZ0) / 5)); d = s['d'][b % 2::2, a % 2::2]; i, j = (b + b % 2) // 2, (a + a % 2) // 2
    r0, r1, c0, c1 = max(i, 0), min(i + d.shape[0], nz), max(j, 0), min(j + d.shape[1], nx); d = d[r0 - i:r1 - i, c0 - j:c1 - j]; m = d > SD[r0:r1, c0:c1]; SD[r0:r1, c0:c1][m] = d[m]; SY[r0:r1, c0:c1][m] = s['y']
klein = np.zeros(H.shape, bool)
bett = SY - np.minimum(1.9, .30 + np.maximum(SD, 0) * .07)
ufer = SY + .18 + np.maximum(-SD, 0) * (.05 + .05 * sm01(noise(120, 13, X, Z) * .7 + .5))   # flaches Ufer, wechselnde Neigung
nu = SD > -60; w = sm01((-SD - 8) / 45); H = np.where(SD > 0, bett, np.where(nu, np.maximum(np.minimum(H, ufer) * (1 - w) + H * w, SY + .15 + np.minimum(-SD, 12) * .02), H))
H0 = H.copy()

# ---------- Wege formen das Gelände: 10-m-Punkte so verschieben, dass der gezeichnete Weg genau die Entwurfshöhe hat und quer eben liegt ----------
# ---------- Wegarten (Heiko 29.12.2026 00:43: „alle verschiedenen Wege …, vor allen Dingen halt viel und verschiedene Schotterarten, … richtig fein“, weiße Schotterstraßen wie beim Rennen Strade Bianche, Plattenwege, ganz schmale Pfade wie der Farnpfad, schmale Asphaltwege wie ein Radweg) ----------
# Nummer: Name, Breite, (Klasse, Belag, Wegegrad). Klasse 10 Weg, 11 Pfad, 13 Radweg; Belag wie SURF_DE im Spiel, 16 = weißer Schotter, 17 = Champagner-Schotter
WART = {0: ('Feinschotter', 3.0, (10, 5, 2)), 1: ('Feldweg Schotter', 3.0, (10, 4, 2)), 2: ('Waldweg', 3.0, (10, 5, 3)), 3: ('Wiesenweg', 2.8, (10, 5, 3)), 4: ('Pfad', 1.6, (11, 5, 0)), 5: ('Holzsteg', 2.2, (11, 11, 0)), 6: ('Radweg Asphalt', 2.5, (13, 0, 0)),
        7: ('weißer Schotter', 3.4, (10, 16, 1)), 8: ('Champagner-Schotter', 3.0, (10, 17, 1)), 9: ('grober Schotter', 3.0, (10, 6, 3)), 10: ('Betonplatten', 3.0, (10, 14, 1)), 11: ('Betonspuren', 3.0, (10, 15, 3)), 12: ('Erdweg', 2.8, (10, 7, 3)), 13: ('schmaler Pfad', 1.1, (11, 7, 0)), 14: ('heller Feldweg', 2.8, (10, 4, 2))}   # 14 war bis 0.446.0 ein Grasweg (10, 8, 4), Heiko 29.12.2026 08:17: „urplötzlich ist dann grüne Fläche“, darum Schotter
# Gegend 0 Seenland, 1 Moor und Schilf, 2 Felsenwald, 3 Höhen, 4 Großer Wald, 5 Felder und Wiesen: aus der Wegart des Entwurfs wird mit diesen Anteilen eine genauere
MISCH = {(0, 0): ((8, .5), (7, .18), (0, .22), (6, .10)), (0, 1): ((8, .55), (0, .45)), (0, 2): ((2, .5), (9, .25), (12, .25)), (0, 3): ((7, .5), (0, .3), (8, .2)), (0, 4): ((0, .5), (8, .28), (9, .12), (12, .10)), (0, 5): ((7, .55), (8, .25), (0, .12), (6, .08)),
         (1, 0): ((1, .5), (8, .5)), (1, 1): ((1, 1.),), (1, 2): ((1, .4), (12, .6)), (1, 3): ((7, .35), (1, .35), (12, .3)), (1, 4): ((2, .5), (12, .3), (1, .2)), (1, 5): ((7, .22), (1, .28), (10, .22), (11, .12), (12, .16)),
         (2, 1): ((2, .55), (8, .25), (12, .2)), (2, 2): ((2, .5), (9, .28), (12, .22)), (2, 4): ((2, .55), (12, .17), (8, .18), (9, .1)), (2, 3): ((2, .45), (7, .35), (9, .2)), (2, 0): ((2, .6), (8, .4)), (2, 5): ((2, .5), (7, .5)),
         **{(3, r): ((3, .8), (14, .2)) for r in range(6)}, **{(4, r): ((4, .55), (13, .45)) for r in range(6)}, (4, 2): ((13, .6), (4, .4)), (4, 4): ((13, .55), (4, .45))}
def glatt(t, m=16):   # Stücke unter 80 m dem längeren Nachbarn zuschlagen (Stege bleiben)
    t = t.copy()
    while True:
        c = np.r_[0, np.where(np.diff(t))[0] + 1, len(t)]; l = np.diff(c); k = [i for i in range(len(l)) if l[i] < m and t[c[i]] != 5]
        if not k or len(l) == 1: return t
        i = min(k, key=lambda i: l[i]); n = i + 1 if i == 0 or (i + 1 < len(l) and l[i + 1] > l[i - 1]) else i - 1; t[c[i]:c[i + 1]] = t[c[n]]
def wegarten():   # ein weiches Zufallsfeld sorgt dafür, dass benachbarte Wege oft denselben Belag haben (lange weiße Strecken) statt bunt durcheinander
    L = {}
    for w, t in enumerate(TW):
        t = TW[w] = glatt(t); c = np.r_[0, np.where(np.diff(t))[0] + 1, len(t)]
        for a, b in zip(c, c[1:]):
            p = PW[w][a:b]; z, x = ent(p[:, 1], p[:, 0]); g = int(np.bincount(D['reg'][np.clip(z.astype(int), 0, D['reg'].shape[0] - 1), np.clip(x.astype(int), 0, D['reg'].shape[1] - 1)], minlength=6).argmax()); m = p[len(p) // 2]
            if (int(t[a]), g) in MISCH: L.setdefault((int(t[a]), g), []).append((float((noise(1500, 40 + int(t[a]), m[:1], m[1:]) + .25 * noise(300, 60, m[:1], m[1:]))[0]), w, a, b, float(np.hypot(*np.diff(p, axis=0).T).sum())))
    for key, l in L.items():
        l.sort(); ges = sum(q[4] for q in l); s = 0.
        for _, w, a, b, ln in l:
            u = (s + ln / 2) / ges; s += ln; k = 0
            for art, an in MISCH[key]:
                if u < an or art == MISCH[key][-1][0]: TW[w][a:b] = art; break
                u -= an
wegarten()
BR = {k: v[1] for k, v in WART.items()}
def dicht(P, h, t, st=2.5):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, int(round(s[-1] / st)) + 1); u = np.linspace(0, s[-1], n); q = np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1)
    he = np.interp(u, s, h); he0 = he.copy(); he = nd.gaussian_filter1d(he, 12 / st, mode='nearest'); r = np.minimum(1, np.minimum(u, s[-1] - u) / 30); he = he * r + he0 * (1 - r)
    tg = np.gradient(nd.gaussian_filter1d(q, 2, axis=0, mode='nearest'), axis=0); tg /= np.hypot(*tg.T)[:, None] + 1e-9; return q, he, np.stack([-tg[:, 1], tg[:, 0]], 1), t[np.clip(np.round(np.interp(u, s, np.arange(len(P)))).astype(int), 0, len(P) - 1)], u
WD = [dicht(p, h, t) for p, h, t in zip(PW, HW, TW)]
def ueberWasser(q, he, u, t):   # am und über Wasser liegt der Weg mindestens 0,45 m über dem Spiegel (Holzstege 0,75), weich angehoben
    ko = np.stack([(q[:, 1] - GZ0) / 10, (q[:, 0] - GX0) / 10]); sd, sy = (nd.map_coordinates(a, ko, order=0) for a in (SD, SY)); d = np.where(sd > -22, np.maximum(sy + np.where(t == 5, .75, .45) - he, 0), 0)
    if d.max() <= 0: return he
    k = max(1, int(round(12 / (u[1] - u[0])))); return he + nd.gaussian_filter1d(nd.maximum_filter1d(d, 2 * k + 1), k * .6, mode='nearest')
WD = [(q, ueberWasser(q, he, u, t), nn, t, u) for q, he, nn, t, u in WD]
def maschen(q):   # Gewichte der drei Eckpunkte im Geländenetz (Diagonale wie im Spiel: u + v <= 1)
    u, v = (q[:, 0] - GX0) / 10, (q[:, 1] - GZ0) / 10; i, j = np.floor(u).astype(int), np.floor(v).astype(int); u, v = u - i, v - j; o = j * nx + i; k = u + v <= 1
    idx = np.where(k[:, None], np.stack([o, o + 1, o + nx], 1), np.stack([o + nx + 1, o + nx, o + 1], 1)); w = np.where(k[:, None], np.stack([1 - u - v, u, v], 1), np.stack([u + v - 1, 1 - u, 1 - v], 1)); return idx, w
Q = np.vstack([w[0] for w in WD]); dW, nW = cKDTree(Q).query(np.stack([X.ravel(), Z.ravel()], 1), distance_upper_bound=46); frei = np.where(np.isfinite(dW))[0]; nr = np.full(nx * nz, -1); nr[frei] = np.arange(len(frei))
STEGI = [nd.distance_transform_edt(np.r_[0, t == 5, 0])[1:-1] * 2.5 > 6 for q, he, nn, t, u in WD]   # Holzsteg ohne seine Enden: dort formt der Weg das Gelände nicht, unter den Bohlen bleibt Seegrund oder Moor
A, B_ = [], []
for (q, he, nn, t, u), st in zip(WD, STEGI):
    q, he, nn, t = q[~st], he[~st], nn[~st], t[~st]; b = np.array([BR[k] for k in t]) / 2
    for o, g in ((0, 6.), (1, 2.5), (-1, 2.5), (1.8, 1.), (-1.8, 1.)):
        off = np.sign(o) * (b + (0 if abs(o) < 1.5 else 1.4)) if o else np.zeros(len(q)); p = q + nn * off[:, None]; idx, w = maschen(p); z = he - (0 if abs(o) < 1.5 else .06); r = np.repeat(np.arange(len(p)), 3)
        A.append(coo_matrix((g * w.ravel(), (r, nr[idx.ravel()])), shape=(len(p), len(frei)))); B_.append(g * (z - (H0.ravel()[idx] * w).sum(1)))
c, r = frei % nx, frei // nx
for dx_, dz_ in ((1, 0), (0, 1)):   # Verschiebung soll weich auslaufen
    a, b = nr[np.clip(r - dz_, 0, nz - 1) * nx + np.clip(c - dx_, 0, nx - 1)], nr[np.clip(r + dz_, 0, nz - 1) * nx + np.clip(c + dx_, 0, nx - 1)]; n = len(frei); I = np.arange(n); g = .22
    A.append(coo_matrix((np.r_[np.full(n, -2 * g), np.full((a >= 0).sum(), g), np.full((b >= 0).sum(), g)], (np.r_[I, I[a >= 0], I[b >= 0]], np.r_[I, a[a >= 0], b[b >= 0]])), shape=(n, n))); B_.append(np.zeros(n))
A.append(diags(.02 + .5 * sm01((dW[frei] - 12) / 34)).tocoo()); B_.append(np.zeros(len(frei)))
A = spv(A).tocsr(); B_ = np.concatenate(B_); x, info = cg(A.T @ A, A.T @ B_, rtol=1e-7, maxiter=6000); H = H0.ravel().copy(); H[frei] += x
sq = np.vstack([w[0][st] for w, st in zip(WD, STEGI)]); sh = np.concatenate([w[1][st] for w, st in zip(WD, STEGI)]); d, k = cKDTree(sq).query(np.stack([X.ravel(), Z.ravel()], 1), distance_upper_bound=11.5); m = np.isfinite(d); H[m] = np.minimum(H[m], sh[k[m]] - .42)   # unter dem Holzsteg bleibt Luft
H = H.reshape(nz, nx); print('Wegbank: %d Punkte, Lösung %d, größte Verschiebung %.1f / %.1f m' % (len(frei), info, x.min(), x.max()))
H16 = np.round(H / .02).astype(int); HG = H16 * .02
def netzH(q): idx, w = maschen(q); return (HG.ravel()[idx] * w).sum(1)
def wegH(k): return np.where(STEGI[k], WD[k][1], netzH(WD[k][0]))   # Fahrhöhe: Gelände, auf Holzstegen die Entwurfshöhe
def steig(h, u, l=20): k = max(1, int(round(l / (u[1] - u[0])))); return np.abs(h[k:] - h[:-k]) / (u[k:] - u[:-k]) * 100 if len(h) > k else np.zeros(1)
fe = np.concatenate([wegH(k) - w[1] for k, w in enumerate(WD)]); st = np.concatenate([steig(wegH(k), w[4]) for k, w in enumerate(WD)]); qu = np.concatenate([np.abs(netzH(w[0] + w[2]) - netzH(w[0] - w[2])) for w in WD])
print('Weg gegen Entwurf: 95 %% unter %.2f m, größte Abweichung %.2f m; Steigung über 20 m: 99,9 %% unter %.1f, höchste %.1f %%; quer (2 m) 95 %% unter %.1f %%' % (np.percentile(np.abs(fe), 95), np.abs(fe).max(), np.percentile(st, 99.9), st.max(), np.percentile(qu, 95) * 50))
uw = np.concatenate([wegH(k) for k in range(len(WD))]); i, j = np.round((Q[:, 1] - GZ0) / 10).astype(int), np.round((Q[:, 0] - GX0) / 10).astype(int); nass = SD[i, j] > -15; print('Wege am/über Wasser: %.0f m, tiefster Abstand zum Spiegel %.2f m' % (nass.sum() * 2.5, (uw - SY[i, j])[nass].min()))

# ---------- Fernsicht 30 m: Entwurf innen, außen Mittelgebirge, das den Rand verdeckt ----------
fx = FX0 + FC * np.arange(FNX); fz = FZ0 + FC * np.arange(FNZ); XF, ZF = np.meshgrid(fx.astype(float), fz.astype(float)); XC, ZC = np.clip(XF, GX0, GX1), np.clip(ZF, GZ0, GZ1)
def weit(XF, ZF):
    XC, ZC = np.clip(XF, GX0, GX1), np.clip(ZF, GZ0, GZ1); out = np.hypot(XF - XC, ZF - ZC); w = np.arctan2(ZF, XF)
    rand = nd.map_coordinates(nd.gaussian_filter(H, 25), [(ZC - GZ0) / 10, (XC - GX0) / 10], order=1, mode='nearest'); innen = nd.map_coordinates(nd.gaussian_filter(H, 1.2), [(ZC - GZ0) / 10, (XC - GX0) / 10], order=1, mode='nearest')
    ring = sm01((out - 700) / 6200) * (190 + 70 * np.sin(w * 2 + .6) + 60 * np.sin(w * 3 - 1.1)) * (1 - .30 * sm01((out - 8200) / 2500))
    hu = 62 * noise(4200, 21, XF, ZF) + 40 * noise(1900, 22, XF, ZF) + 17 * noise(820, 23, XF, ZF) + 5.5 * noise(330, 24, XF, ZF) + 1.6 * noise(130, 25, XF, ZF)
    f = sm01(out / 2600); return np.where(out <= 0, innen, innen * (1 - sm01(out / 500)) + rand * sm01(out / 500) + ring + hu * f), out
HF, AUS = weit(XF, ZF); HF = np.maximum(HF, 150); print('Fernsicht %.0f bis %.0f m, Außenrand im Mittel %.0f m' % (HF.min(), HF.max(), np.concatenate([HF[0], HF[-1], HF[:, 0], HF[:, -1]]).mean()))

# ---------- Bodenklassen 10 m ----------
xm, zm = X[:-1, :-1] + 5, Z[:-1, :-1] + 5; RM = ent(zm, xm); lw, lh = nx - 1, nz - 1
mit = lambda a, o=1: nd.map_coordinates(a.astype(np.float32), RM, order=o, mode='nearest')
reg = mit(D['reg'], 0).astype(int); GE = np.stack([nd.gaussian_filter(mit(D['reg'] == i), 14) for i in range(6)]); GE /= GE.sum(0)
wald = nd.gaussian_filter(mit(D['forest']), 1.0) + .13 * noise(48, 31, xm, zm) + .05 * noise(21, 32, xm, zm) > .5
nassK = mit(D['wet']) > .5; SDM = nd.zoom(SD, 1, order=1)[:-1, :-1] * .5 + SD[1:, 1:] * .5; wasser = SDM > -2; wald &= ~wasser & (SDM < -9)
WAD, _ = cKDTree(Q).query(np.stack([xm.ravel(), zm.ravel()], 1), distance_upper_bound=60); WAD = np.where(np.isfinite(WAD), WAD, 60).reshape(xm.shape)
# Felder: verzerrte Rechtecke, zwei Drittel Acker, sonst Wiese; Ränder am Wald und am Wasser bleiben Wiese
def parzellen(x, z, s): ux = x + 330 * noise(3300, 41 + s, x, z) + 70 * noise(900, 42 + s, x, z) + 16 * noise(330, 46 + s, x, z); uz = z + 330 * noise(3300, 43 + s, x, z) + 70 * noise(900, 44 + s, x, z) + 16 * noise(330, 47 + s, x, z); fa = (ux * .94 + uz * .34) / 430; fb = (-ux * .34 + uz * .94) / 270; fb = fb + .37 * (np.floor(fa) % 3); i, j = np.floor(fa).astype(np.int64), np.floor(fb).astype(np.int64); return ((i * 73856093) ^ (j * 19349663)) & 0xffff
hp = parzellen(xm, zm, 0); offen = ~wald & ~wasser; wd = nd.distance_transform_edt(~wald)
acker = offen & (((GE[5] > .5) & (hp % 11 < 7)) | ((GE[5] <= .5) & ((GE[0] > .5) | (GE[3] > .5)) & (hp % 11 < 2))) & (wd > 1.5) & (SDM < -45) & ~nassK
acker = nd.binary_opening(acker, np.ones((3, 3)), iterations=2)
lc = np.zeros((lh, lw), np.uint8); lc[acker] = 3; lc[wald] = 1; lc[wasser] = 5
print('Boden: Wald %.0f, Acker %.0f, Wasser %.1f, Wiese %.0f %%' % tuple(100 * (lc == k).mean() for k in (1, 3, 5, 0)))

# ---------- kleiner Ring im Randwald: das Spiel braucht eine Hauptstrecke; vom Wegenetz aus nicht erreichbar ----------
QT = cKDTree(Q); best = None; hs = nd.gaussian_filter(H, 3); gr = np.hypot(*np.gradient(hs, 10.)); wm = nd.uniform_filter((lc == 1).astype(float), 61); gm = nd.maximum_filter(gr, 41); sdm = nd.maximum_filter(SD, 45)
for a in np.arange(-6200, 6201, 100.):
    for b in np.arange(-5400, 5401, 100.):
        i, j = int((b - GZ0) / 10), int((a - GX0) / 10); d = QT.query((a, b))[0]
        if d < 800 or sdm[i, j] > -40: continue
        k = wm[i, j] * 2 - gm[i, j] * 12 - max(0, d - 1400) / 2000 - max(abs(a), abs(b)) / 20000
        if best is None or k > best[0]: best = (k, a, b, d)
_, RX, RZ, d = best; print('Ring bei %d,%d, %.0f m neben dem nächsten Weg, Wald %.0f %%' % (RX, RZ, d, 100 * wm[int((RZ - GZ0) / 10), int((RX - GX0) / 10)]))
w = np.linspace(0, 2 * np.pi, 209)[:-1]; ring = np.stack([RX + 160 * np.cos(w), RZ + 160 * np.sin(w)], 1); rh = nd.map_coordinates(hs, [(ring[:, 1] - GZ0) / 10, (ring[:, 0] - GX0) / 10], order=1); rh = nd.gaussian_filter1d(rh, 14, mode='wrap')
for i in range(int((RZ - GZ0) / 10) - 24, int((RZ - GZ0) / 10) + 25):
    for j in range(int((RX - GX0) / 10) - 24, int((RX - GX0) / 10) + 25):
        p = (GX0 + 10 * j, GZ0 + 10 * i); a = math.atan2(p[1] - RZ, p[0] - RX) % (2 * math.pi); e = abs(math.hypot(p[0] - RX, p[1] - RZ) - 160); f = 1 - sm01((e - 9) / 40); H[i, j] += (rh[int(a / (2 * math.pi) * 208) % 208] - H[i, j]) * f
H16 = np.round(H / .02).astype(int); HG = H16 * .02

# ---------- Orte: Bänke, Schutzhütten, alte Hütten, Aussichtstürme, Angler, Felsen, fernes Dorf, nasse Stellen ----------
from PIL import ImageDraw
# kleine Teiche: Grund tiefer, sonst deckt das 10-m-Gelände die Hälfte der Fläche zu (nur abseits der Wege)
tb_ = (SD > 0) & (np.pad(WAD, ((0, 1), (0, 1)), 'edge')[:H.shape[0], :H.shape[1]] > 14); H = np.where(tb_, np.minimum(H, SY - np.minimum(2.6, 1.25 + SD * .07)), H); H16 = np.round(H / .02).astype(int); HG = H16 * .02
Rn = np.random.default_rng(2912); lcat = lambda a, x, z: a[np.clip(((np.asarray(z) - GZ0) / 10).astype(int), 0, lh - 1), np.clip(((np.asarray(x) - GX0) / 10).astype(int), 0, lw - 1)]
def abt(a, x, z): z = np.asarray(z, float); q = nd.map_coordinates(a, [(np.atleast_1d(z) - GZ0) / 10, (np.atleast_1d(np.asarray(x, float)) - GX0) / 10], order=1, mode='nearest'); return q if z.ndim else float(q[0])
hat = lambda x, z: abt(HG, x, z); sdat = lambda x, z: abt(SD, x, z)
# Hecken und Baumreihen auf Grenzen zwischen zwei Flurstücken, einzelne Bäume und kleine Gehölze auf den Wiesen (ein Waldfeld = 10 m)
gr_ = np.zeros(lc.shape, bool); gr_[:, :-1] |= hp[:, :-1] != hp[:, 1:]; gr_[:-1] |= hp[:-1] != hp[1:]; hk = (hp.astype(np.int64) * 7349 + np.roll(hp, -1, 1).astype(np.int64) * 911 + np.roll(hp, -1, 0).astype(np.int64) * 353) % 997 / 997.
moor_ = nd.binary_dilation(nassK, iterations=3); of_ = np.isin(lc, (0, 3)) & (WAD > 13) & (SDM < -14); hecke = gr_ & of_ & (hk < .42) & ~moor_ & (noise(75, 91, xm, zm) > -.28)
zz = np.random.default_rng(4411).random(lc.shape); einz = of_ & (lc == 0) & (zz < .0055) & (noise(420, 92, xm, zm) > -.1); grup = nd.binary_dilation(of_ & (lc == 0) & (zz > .9991), iterations=1) & of_ & (np.random.default_rng(8).random(lc.shape) < .7); birk = nassK & (WAD > 13) & (zz < .012)
lc[hecke | einz | grup | birk] = 1; print('Gehölze', int(hecke.sum()), int(einz.sum()), int(grup.sum()), int(birk.sum()))
KD = []   # Kandidaten alle 20 m: Weg, Punkt, Normale, Breite, Art, Gegend, Abstand zum nächsten Wegende
for k, (q, he, nn, t, u) in enumerate(WD):
    for i in range(4, len(q) - 4, 8): KD.append((k, *q[i], *nn[i], BR[int(t[i])] / 2, int(t[i]), int(lcat(reg, *q[i])), min(u[i], u[-1] - u[i]), he[i], abs(he[min(i + 6, len(he) - 1)] - he[max(i - 6, 0)]) / 30))
KD = np.array(KD); kx, kz, kn, kh = KD[:, 1:3], None, KD[:, 3:5], KD[:, 9]; HC = HG[:-1, :-1] + 17. * (lc == 1); DS = np.geomspace(14, 1500, 34)
def blick(P, h, ri):   # wie weit sieht man vom Punkt P (Auge 1,3 m) in Richtung ri, und wie viel davon ist Wasser
    p = P[:, None] + ri[:, None] * DS[None, :, None]; w = (lcat(HC, p[..., 0], p[..., 1]) - (h[:, None] + 1.3)) / DS; m = np.maximum.accumulate(w, 1); frei = (w >= m - 1e-6) & (np.minimum.accumulate(m < .12, 1)); return (frei * np.gradient(DS)).sum(1), (frei * (lcat(lc, p[..., 0], p[..., 1]) == 5) * np.gradient(DS)).sum(1)
BL = {}
for sg in (1, -1):
    R3 = [blick(kx, kh, np.stack([kn[:, 0] * sg * math.cos(a) - kn[:, 1] * sg * math.sin(a), kn[:, 0] * sg * math.sin(a) + kn[:, 1] * sg * math.cos(a)], 1)) for a in (-.5, 0, .5)]; BL[sg] = (np.minimum(sum(q[0] for q in R3) / 3, 900), sum(q[1] for q in R3) / 3)
ORTE = []; BEL = [ring[0]]   # belegte Plätze
def frei(p, r): return np.hypot(*(np.array(BEL) - p).T).min() > r
def setze(art, x, z, ri, *mehr): ORTE.append([art, round(float(x), 1), round(float(z), 1), round(float(math.atan2(ri[0], ri[1])), 3), *mehr]); BEL.append(np.array([x, z]))   # ri = Blickrichtung (Vorderseite, +z im eigenen Rahmen)
def such(n, wert, abst, bau, gleich=None):   # beste Plätze der Reihe nach, mit Mindestabstand untereinander
    da = []; c = 0
    for i in np.argsort(-wert):
        if c >= n or wert[i] <= -1e8: break
        if da and np.hypot(*(np.array(da) - kx[i]).T).min() < abst: continue
        if bau(i): da.append(kx[i]); c += 1
    return c
wegfern = lambda x, z: QT.query((x, z))[0]
def eben(x, z, r): a = np.linspace(0, 6.283, 9)[:-1]; h = hat(x + r * np.cos(a), z + r * np.sin(a)); return float(h.max() - h.min())
def seite(i, fn):   # bessere Wegseite zuerst
    for sg in ((1, -1) if BL[1][0][i] + 3 * BL[1][1][i] >= BL[-1][0][i] + 3 * BL[-1][1][i] else (-1, 1)):
        if fn(i, sg): return True
    return False
fest = np.isin(KD[:, 6], (5,)); rand = KD[:, 8] > 14
# Felsgruppen stehen im Entwurf fest (34), alles andere hält Abstand
for x_, y_, *w in D['fels']: p = np.array(sp(x_, y_)); BEL.append(p); ORTE.append(['fels', round(float(p[0]), 1), round(float(p[1]), 1), 0., [round(float(v), 2) for v in w]])
def licht(x, z, r):   # Lichtung im Wald
    lc[(np.hypot(xm - x, zm - z) < r) & ((lc == 1) | (lc == 3))] = 0
hoehe = kh - nd.map_coordinates(nd.gaussian_filter(HG, 40), [(kx[:, 1] - GZ0) / 10, (kx[:, 0] - GX0) / 10], order=1)
best = lambda i: np.maximum(BL[1][0][i], BL[-1][0][i])
# zwei Aussichtstürme aus Holz auf den Höhen
such(2, np.where(rand & ~fest & (KD[:, 7] == 3), hoehe, -1e9), 2600, lambda i: seite(i, lambda i, sg: (lambda p: eben(*p, 5) < 1.6 and wegfern(*p) > 7 and sdat(*p) < -30 and frei(p, 60) and (setze('turm', *p, -kn[i] * sg), licht(*p, 26)) is not None)(kx[i] + kn[i] * sg * 11)))
# Schutzhütten: am Waldrand oder an der Wiese, Blick zum Weg hin offen
wn = nd.uniform_filter((lc == 1).astype(float), 13); wnk = lcat(wn, kx[:, 0], kx[:, 1])
such(9, np.where(rand & ~fest & (KD[:, 8] < 90), 1 - np.abs(wnk - .45) * 2 + np.maximum(BL[1][0], BL[-1][0]) / 900 + Rn.random(len(KD)) * .6, -1e9), 2100, lambda i: seite(i, lambda i, sg: (lambda p: eben(*p, 4) < .9 and wegfern(*p) > 5.4 and sdat(*p) < -14 and frei(p, 90) and (setze('schutz', *p, kn[i] * sg), licht(*p, 14)) is not None)(kx[i] - kn[i] * sg * 6.4)))
# alte Holzhütten auf kleinen Lichtungen, eine davon am See
such(6, np.where(rand & (KD[:, 8] > 60) & (wnk > .55) & ~fest, wnk + Rn.random(len(KD)), -1e9), 2300, lambda i: seite(i, lambda i, sg: (lambda p: eben(*p, 6) < 1.3 and wegfern(*p) > 13 and sdat(*p) < -16 and frei(p, 120) and (setze('huette', *p, kn[i] * sg), licht(*p, 19)) is not None)(kx[i] - kn[i] * sg * (15 + 7 * Rn.random()))))
# verlassene, eingefallene Hütten tiefer im Wald und im Moor
such(4, np.where(rand & (KD[:, 8] > 80) & (wnk > .3) & ~fest & np.isin(KD[:, 7], (1, 2, 4)), Rn.random(len(KD)), -1e9), 2400, lambda i: seite(i, lambda i, sg: (lambda p: eben(*p, 6) < 1.6 and wegfern(*p) > 26 and sdat(*p) < -14 and frei(p, 140) and (setze('ruine', *p, kn[i] * sg), licht(*p, 24), licht(*(kx[i] - kn[i] * sg * 16), 11)) is not None)(kx[i] - kn[i] * sg * (30 + 12 * Rn.random()))))
# Bänke mit Blick
def bank(i, sg):
    p = kx[i] - kn[i] * sg * (KD[i, 5] + 1.25); q = kx[i] + kn[i] * sg * (KD[i, 5] + 1.25); p = p if Rn.random() < .5 or sdat(*q) > -5 else q
    if eben(*p, 2) > .7 or wegfern(*p) < KD[i, 5] + .9 or sdat(*p) > -3 or not frei(p, 70): return False
    setze('bank', *p, kn[i] * sg); licht(*p, 7); return True
such(44, np.where(rand & ~fest, np.maximum(BL[1][0] + 5 * BL[1][1], BL[-1][0] + 5 * BL[-1][1]), -1e9), 620, lambda i: seite(i, bank))
# Überraschungen (siehe GWO in src.html, nie verraten): alte Moorbahn mit Loren, Steinmännchen
nkk = lcat(nassK, kx[:, 0], kx[:, 1])
def lore(i, sg):
    n = kn[i] * sg; t_ = np.array([-n[1], n[0]]); p = kx[i] + n * (KD[i, 5] + 7.5); u_ = np.arange(-30, 31, 6.); q = p + t_[None] * u_[:, None]; h = hat(q[:, 0], q[:, 1])
    if np.ptp(h) > 1.6 or QT.query(q)[0].min() < 4.6 or max(sdat(*k) for k in q) > -4 or not frei(p, 90): return False
    ORTE.append(['lore', round(float(p[0]), 1), round(float(p[1]), 1), round(float(math.atan2(-t_[1], t_[0])), 3)]); BEL.append(p); licht(*p, 15); licht(*q[2], 12); licht(*q[-3], 12); return True
such(2, np.where(rand & (nkk | (KD[:, 7] == 1)) & ~fest, nkk * 1. + Rn.random(len(KD)), -1e9), 2500, lambda i: seite(i, lore))
such(3, np.where(rand & (KD[:, 7] == 3) & ~fest, hoehe / 20 + best(np.arange(len(KD))) / 500 + Rn.random(len(KD)), -1e9), 1500, lambda i: seite(i, lambda i, sg: (lambda p: eben(*p, 3) < .9 and wegfern(*p) > 4.4 and sdat(*p) < -8 and frei(p, 60) and (setze('stein', *p, kn[i] * sg), licht(*p, 9)) is not None)(kx[i] + kn[i] * sg * (KD[i, 5] + 4.2))))
# Angler: im Boot, am kleinen Steg, im Schilf stehend
NS = {}
def angler(art, n, dmin, dmax, abst):
    cand = []; g = [(s_, q) for s_ in SEEN if s_['a'] > (9000 if art == 'boot' else 2500) for q in np.array(s_['g'].exterior.coords)[::3]]
    for s_, q in g:
        c = np.array(s_['g'].representative_point().coords[0]); v = c - q; v = v / (np.hypot(*v) + 1e-9)
        for e in ((18, 26, 34) if art == 'boot' else (0,)):
            p = q + v * e; d, k = QT.query(p)
            if dmin < d < dmax and (art != 'boot' or 9 < sdat(*p) < 60) and frei(p, 200): cand.append((Rn.random() + (.8 if s_['n'] and not NS.get(s_['n']) else 0), p, v, k, s_['n'], s_['y']))
    c = 0; da = []
    for w, p, v, k, name, y in sorted(cand, key=lambda q: -q[0]):
        if c >= n: break
        if da and np.hypot(*(np.array(da) - p).T).min() < abst or NS.get((art, name)): continue
        ri = v if art != 'boot' else np.array([math.sin(7. * p[0]), math.cos(7. * p[0])]); setze(art, *p, ri, round(y - Y0, 2)); NS[(art, name)] = NS[name] = 1; da.append(p); c += 1
    return c
angler('boot', 4, 22, 75, 900); angler('angelsteg', 4, 8, 40, 900); angler('schilfangler', 4, 6, 30, 900)
# fernes Dorf: am Hang gegenüber, 1,2 bis 2,2 km vom nächsten Weg
gr2 = np.stack(np.gradient(nd.gaussian_filter(HG, 6), 10.)); cc = []
for a in np.arange(-7000, 7001, 200.):
    for b in np.arange(-6000, 6001, 200.):
        d = QT.query((a, b))[0]
        if not 1150 < d < 2100 or math.hypot(a - RX, b - RZ) < 1300 or max(abs(a) - 7300, abs(b) - 6300) > 0: continue
        i, j = int((b - GZ0) / 10), int((a - GX0) / 10); g = gr2[:, i, j]; st_ = math.hypot(*g); p = np.array([a, b]); v = -p / np.hypot(*p); tal = -(g[1] * v[0] + g[0] * v[1]) / (st_ + 1e-9)
        if .035 < st_ < .13 and tal > .5: sb = blick(p[None] + v[None] * 60, HG[i:i + 1, j] - 60 * st_ + 5, v[None])[0][0]; cc.append((sb / 900 + tal - abs(st_ - .07) * 8, a, b, st_))
cc.sort(reverse=True); DORF = []
if cc:
    _, a, b, st_ = cc[0]; DORF = [a, b]; v = -np.array([a, b]) / math.hypot(a, b); q_ = np.array([-v[1], v[0]]); lc[(np.abs((xm - a) * q_[0] + (zm - b) * q_[1]) < 150) & (np.abs((xm - a) * v[0] + (zm - b) * v[1]) < 80)] = 0; vor = (xm - a) * v[0] + (zm - b) * v[1]; lc[(np.abs((xm - a) * q_[0] + (zm - b) * q_[1]) < 230) & (vor > 0) & (vor < 380) & (lc == 1)] = 0
    for i_, (l_, t_) in enumerate(((0, 0), (34, -14), (-31, -9), (67, 6), (-64, 4), (17, 27), (-20, 30), (49, 33), (-52, -33), (6, -38), (92, -20))): p = np.array([a, b]) + q_ * (l_ + 5 * Rn.random()) + v * (t_ + 5 * Rn.random()); DORF.append([round(float(p[0]), 1), round(float(p[1]), 1), round(float(math.atan2(v[0], v[1]) + (Rn.random() - .5) * .7), 2), 'kirche' if i_ == 0 else 'haus'])
    print('Dorf bei %d,%d, %.0f m vom Weg, Hang %.0f %%' % (a, b, QT.query((a, b))[0], st_ * 100))
# nasse Stellen auf unbefestigten Wegen: Moor und Feuchtwiese (1), feuchter Wald (2), flach, in einer Senke, nicht an Kreuzungen
NASS = []; nk = lcat(nassK, kx[:, 0], kx[:, 1]); senk = -(kh - nd.map_coordinates(nd.gaussian_filter(HG, 9), [(kx[:, 1] - GZ0) / 10, (kx[:, 0] - GX0) / 10], order=1)); ok = (KD[:, 8] > 30) & np.isin(KD[:, 6], (0, 1, 2, 3, 4, 9, 12, 13, 14)) & (KD[:, 10] < .012)
def nassb(i): NASS.append([round(float(kx[i, 0]), 1), round(float(kx[i, 1]), 1), round(float(math.atan2(kn[i, 0], -kn[i, 1])), 3), 1 if nk[i] or KD[i, 7] == 1 and wnk[i] < .5 else 2]); return True
such(64, np.where(ok & (nk | (KD[:, 7] == 1) | (wnk > .6)), senk + 1.2 * nk + .8 * np.isin(KD[:, 6], (12, 13, 2)) + .5 * Rn.random(len(KD)), -1e9), 420, nassb)
# Felsgruppen aus einzelnen Blöcken (Format wie quelle/sax fels2, gebaut von saxqBlock): Reihen mit Lücken, höchster Block in der Mitte, ein paar einzelne Türme und Sturzblöcke
def rh16(a): return base64.b64encode(np.asarray(a, dtype='<i2').tobytes()).decode()
Rf = np.random.default_rng(778); FB = []; FS = []; MB = [None] * len(WD)
halb = lambda x, z: 1.9   # halbe Wegbreite, grob
def block(x, z, a, b, hd, hh, ort, form):
    r = math.hypot(a, b); d = QT.query((x, z))[0]
    if d < r + 2.3 or sdat(x, z) > -r - 1: return False
    w = np.linspace(0, 6.283, 9)[:-1]; hs = hat(x + r * np.cos(w), z + r * np.sin(w)); lo = float(np.min(hs)); FB.append([round(x * 2), round(z * 2), round(a * 10), round(b * 10), round((hd % 6.283) * 1000), round((float(np.mean(hs)) + hh - Y0) * 10), round((lo - Y0) * 10), ort | form << 4 | (0 if d < 45 else 1) << 8, int(Rf.integers(1, 30000))]); return True
for o in ORTE:
    if o[0] != 'fels': continue
    c = np.array(o[1:3]); R_ = o[4][0]; d, k = QT.query(c); q = QT.data[k]; v = (c - q) / (d + 1e-9); start = q + v * min(d, 9.) if d < R_ + 40 else c; tief = lcat(reg, *c) == 2; ort = int(Rf.choice([0, 10, 14, 0] if lcat(lc, *c) == 1 else [12, 13])); hm = 5.5 + 7.5 * Rf.random() + (2.5 if tief else 0); quer = math.atan2(v[1], v[0]) + math.pi / 2 + .5 * (Rf.random() - .5); reihen = 2 + int(Rf.random() < .6)
    for rr in range(reihen):
        th = quer + .35 * (Rf.random() - .5); u = np.array([math.cos(th), math.sin(th)]); m = start + v * (4 + rr * (9 + 5 * Rf.random())); L = R_ * (.55 + .5 * Rf.random()); s = -L
        while s < L:
            a, b = 2.2 + 3.2 * Rf.random(), 1.9 + 2.4 * Rf.random(); s += a * 1.75 + (3.5 + 6 * Rf.random() if Rf.random() < .3 else 0); p = m + u * s + v * 2.4 * (Rf.random() - .5); hh = hm * (1 - .55 * (s / L) ** 2) * (.62 + .55 * Rf.random()) * (.8 if rr == 0 else 1.1)
            block(float(p[0]), float(p[1]), a, b, math.pi / 2 - th + .3 * (Rf.random() - .5), max(1.8, hh), ort, int(Rf.choice([0, 0, 0, 1, 5])))
    for _ in range(2): p = start + v * (2 + 16 * Rf.random()) + np.array([-v[1], v[0]]) * R_ * 1.4 * (Rf.random() - .5); a = 1.7 + 1.1 * Rf.random(); block(float(p[0]), float(p[1]), a, a * .9, Rf.random() * 6, hm * (.8 + .6 * Rf.random()), ort, 2)
    for _ in range(26):
        p = start + v * (22 * Rf.random() - 3) + np.array([-v[1], v[0]]) * R_ * 2.1 * (Rf.random() - .5); z0 = .25 + 1.0 * Rf.random() ** 2.2
        if QT.query(p)[0] > z0 * 1.7 + 1.9 and sdat(*p) < -2: FS.append([round(float(p[0]) * 2), round(float(p[1]) * 2), round(z0 * 100)])
# Im Felsenwald dazu alle gut 100 m etwas am Weg: Blockfelder, kleine Felsgruppen und ab und zu ein Durchlass zwischen zwei Türmen (eigene Zufallszahlen, der Rest der Welt bleibt gleich)
Rk = np.random.default_rng(4711); Rf, Rfels = Rk, Rf; GROSS = np.array([o[1:3] for o in ORTE if o[0] == 'fels']); BELP = np.array([list(b)[:2] for b in BEL] + [list(b)[:2] for b in NASS]); BL_ = []; zl = [0, 0, 0]
def brocken(p, z0):
    if QT.query(p)[0] > z0 * 1.7 + 1.9 and sdat(*p) < -2: FS.append([round(float(p[0]) * 2), round(float(p[1]) * 2), round(z0 * 100)])
for i in Rk.permutation(np.flatnonzero((KD[:, 7] == 2) & (KD[:, 8] > 25))):
    c = kx[i]
    if lcat(lc, *c) != 1 or np.hypot(*(GROSS - c).T).min() < 75 or np.hypot(*(BELP - c).T).min() < 22 or (BL_ and np.hypot(*(np.array(BL_) - c).T).min() < 105): continue
    BL_.append(c); sg = 1 if Rk.random() < .5 else -1; nv = kn[i]; tv = np.array([-nv[1], nv[0]]); hw = KD[i, 5]; w = Rk.random(); ort = int(Rk.choice([0, 10, 14])); art = 0 if w < .5 else 1 if w < .82 else 2; zl[art] += 1
    if art == 1:
        for j in range(2 + int(Rk.random() < .6)): a = 1.6 + 1.5 * Rk.random(); block(*(float(v) for v in c + nv * sg * (hw + 4.5 + a + 3 * Rk.random()) + tv * (j * 5.2 - 4 + 2 * Rk.random())), a, a * (.7 + .3 * Rk.random()), Rk.random() * 6, 2.4 + 3.4 * Rk.random(), ort, int(Rk.choice([0, 0, 1, 5])))
    if art == 2:
        for q_ in (-1, 1): a = 1.9 + 1.2 * Rk.random(); block(*(float(v) for v in c + nv * q_ * (hw + 2.4 + a * 1.35 + .8 * Rk.random()) + tv * 3 * (Rk.random() - .5)), a, a * .92, Rk.random() * 6, 5.2 + 3.6 * Rk.random(), ort, 2 if Rk.random() < .4 else 0)
    for _ in range((10, 6, 5)[art] + int(4 * Rk.random())): z0 = .3 + 1.25 * Rk.random() ** 1.8; brocken(c + nv * (sg if Rk.random() < .75 else -sg) * (hw + 2.2 + z0 * 1.7 + 11 * Rk.random() ** 1.5) + tv * 26 * (Rk.random() - .5), z0)
Rf = Rfels; print('Felsenwald: %d Blockfelder, %d Felsgruppen, %d Durchlässe' % tuple(zl))
FELS2 = {'n': len(FB), 'd': rh16(np.array(FB).ravel()), 'st': rh16(np.array(FS).ravel())}
# Shelter (Heiko 29.12.2026: „ab und zu an Seen … sogenannte Shelter … wie in Dänemark und Schweden“) und Zeltplatz: nach allem anderen gesetzt, eigene Zufallszahlen, der Rest der Welt bleibt gleich
Rs = np.random.default_rng(2912); o_ = np.r_[0, np.cumsum(D['rn'])]; RVON = {}   # Weg -> {Runde: Fahrtrichtung}
for r_, (a, b) in enumerate(zip(o_, o_[1:])):
    for k, d in D['ro'][a:b]: RVON.setdefault(int(k), {})[r_] = 1 if d else -1
FSP = cKDTree(np.vstack([np.array(FS)[:, :2] / 2., np.array(FB)[:, :2] / 2.])); BELQ = np.array([list(b)[:2] for b in BEL] + [list(b)[:2] for b in NASS] + [list(b) for b in BL_]); SHP = []; hohl = lambda p, r, m: all(eben(*(p + r * np.array([math.cos(w), math.sin(w)])), 1.5) < m for w in np.arange(6) * 1.047)
def zumsee(p): g = np.array([sdat(p[0] + 4, p[1]) - sdat(p[0] - 4, p[1]), sdat(p[0], p[1] + 4) - sdat(p[0], p[1] - 4)], float); return g / (np.hypot(*g) or 1.)
def plaetze(n, abst, fn, wert):   # der Reihe nach der beste Platz; Runden, die noch keinen haben, zählen mehr
    hat_ = {}; da = []
    for _ in range(n):
        best_ = None
        for i in np.argsort(-wert):
            if wert[i] <= -1e8: break
            if da and np.hypot(*(np.array(da) - kx[i]).T).min() < abst: continue
            q = sum(1. / (1 + 2.2 * hat_.get(r_, 0)) for r_ in RVON.get(int(KD[i, 0]), {})); z = q + wert[i]
            if best_ and z <= best_[0]: continue
            f = fn(i)
            if f: best_ = (z, i, f)
        if not best_: break
        _, i, f = best_; f(); da.append(kx[i])
        for r_ in RVON.get(int(KD[i, 0]), {}): hat_[r_] = hat_.get(r_, 0) + 1
    print('  je Runde', [hat_.get(r_, 0) for r_ in range(len(D['rn']))])
ld_ = -np.array([sdat(*q) for q in kx]); ra_ = Rs.random(len(KD))
def zelt(i):
    for sg in (1, -1):
        for d in (27, 23, 31):
            p = kx[i] + kn[i] * sg * d; l = -sdat(*p)
            if not 19 < l < 60 or wegfern(*p) < 21 or eben(*p, 9) > 1.0 or eben(*p, 15) > 1.7 or lcat(nassK, *p) or np.hypot(*(BELQ - p).T).min() < 60 or FSP.query(p)[0] < 20 or (SHP and np.hypot(*(np.array(SHP) - p).T).min() < 900): continue
            if min(-sdat(*(p + 15 * np.array([math.cos(w), math.sin(w)]))) for w in np.arange(8) * .785) < 3: continue
            def f(p=p): setze('zelt', *p, zumsee(p)); licht(*p, 24); licht(*((p + kx[i]) / 2), 13); SHP.append(p)
            return f
plaetze(2, 3500, zelt, np.where(rand & ~fest & (ld_ > 25) & (ld_ < 100) & (wnk < .55), ra_ * .5 + np.minimum(np.maximum(BL[1][1], BL[-1][1]), 300) / 400, -1e9))
def shelter(i):
    rv = RVON.get(int(KD[i, 0]), {}); s_ = 1 if sum(rv.values()) >= 0 else -1; tv = np.array([-kn[i][1], kn[i][0]]); q0 = WD[int(KD[i, 0])][0]; j = int(np.argmin(np.hypot(*(q0 - kx[i]).T))); tw = q0[min(j + 3, len(q0) - 1)] - q0[max(j - 3, 0)]; tv = tv if tv @ tw > 0 else -tv; v = tv * s_
    for sg in (1, -1):
        for d in (KD[i, 5] + 8.5, KD[i, 5] + 10.5, KD[i, 5] + 7.4):
            p = kx[i] + kn[i] * sg * d; l = -sdat(*p); zs = zumsee(p)
            if not 8.5 < l < 42 or zs @ (kn[i] * sg) < .2 or lcat(nassK, *p) or eben(*p, 3.2) > .5: continue
            n = -v * .82 + zs * .57; n /= np.hypot(*n); fe = p + n * 4.7
            if wegfern(*p) < 7.6 or wegfern(*fe) < 5.6 or -sdat(*fe) < 4.5 or -sdat(*(fe + n * 2.4)) < 2.6 or eben(*fe, 2.6) > .6 or abs(float(hat(*p) - hat(*fe))) > .45 or np.hypot(*(BELQ - p).T).min() < 45 or FSP.query(fe)[0] < 9 or (SHP and np.hypot(*(np.array(SHP) - p).T).min() < 900): continue
            def f(p=p, n=n, fe=fe): setze('shelter', *p, n); licht(*p, 9); licht(*fe, 9); licht(*((p + kx[i]) / 2), 8); SHP.append(p)
            return f
plaetze(8, 1500, shelter, np.where(rand & ~fest & (ld_ > 15) & (ld_ < 60) & (KD[:, 8] > 45), ra_ * .5 + np.minimum(np.maximum(BL[1][1], BL[-1][1]), 300) / 400 + (np.isin(KD[:, 7], (0, 2)) * .2), -1e9))
# Schilf: flaches Ufer der Seen und nasse Moorflächen, beides fleckig und nur dort, wo man es vom Weg sieht
gx_, gz_ = np.meshgrid(np.arange(GX0 + 300, GX1 - 300, 2.6), np.arange(GZ0 + 300, GZ1 - 300, 2.6)); gx_, gz_ = gx_.ravel(), gz_.ravel(); w_ = lcat(WAD, gx_, gz_); n_ = lcat(nassK, gx_, gz_); sd_ = np.zeros(len(gx_), np.float32); nah = (lcat(nd.minimum_filter(np.abs(SD[:-1, :-1]), 3), gx_, gz_) < 12); sd_[:] = -99; sd_[nah] = abt(SD, gx_[nah], gz_[nah])
jit = Rf.random((2, len(gx_))) * 2.2 - 1.1; fl1 = noise(46, 81, gx_[None], gz_[None])[0]; fl2 = noise(33, 82, gx_[None], gz_[None])[0]; DW = nd.distance_transform_edt(WAD > 55) * 10 + 55   # Abstand zum Weg auch weit draußen, grob
dw_ = np.where(w_ < 59, w_, lcat(DW, gx_, gz_)); see = nah & (sd_ > -1.6) & (sd_ < 5.5 + 5 * fl1) & (fl1 > -.12) & (dw_ < 260) & (w_ > 1.9); see &= Rf.random(len(gx_)) < np.where(dw_ < 90, .95, .5)
mo = n_ & (sd_ < -1.5) & (fl2 > np.where(dw_ < 28, .17, .24)) & (w_ > 2.1) & (dw_ < 58) & (lcat(lc, gx_, gz_) != 1); mo &= Rf.random(len(gx_)) < np.where(dw_ < 28, .85, .34)
ST_ = np.vstack([q[np.asarray(t) == 5] for q, he, nn, t, u in WD]); ds_, _ = cKDTree(ST_).query(np.stack([gx_, gz_], 1), distance_upper_bound=26)   # beiderseits der Stege dichter Gürtel mit Lücken
mo |= (ds_ < 24) & (sd_ < -.5) & (w_ > 1.9) & (fl2 > -.10 + .012 * np.clip(ds_, 0, 24)) & (Rf.random(len(gx_)) < .72) & (lcat(lc, gx_, gz_) != 1)
frei_ = QT.query(np.stack([gx_ + jit[0], gz_ + jit[1]], 1))[0] ** 2 - 1.5625 > 1.85 ** 2; frei_ &= np.min([np.hypot(gx_ + jit[0] - o[1], gz_ + jit[1] - o[2]) - (19 if o[0] == 'zelt' else 8.5) for o in ORTE if o[0] in ('shelter', 'zelt')], 0) > 0; see &= frei_; mo &= frei_   # nach dem Verwackeln noch einmal: nichts auf den Bohlen
pk = lambda m: rh16(np.round(np.stack([(gx_ + jit[0])[m], (gz_ + jit[1])[m]], 1) * 2).astype(int).ravel()); SCHILF = {'see': pk(see), 'moor': pk(mo)}; print('Felsblöcke', len(FB), 'Sturzblöcke', len(FS), 'Schilf See', int(see.sum()), 'Moor', int(mo.sum()))
print('Orte', {a: sum(o[0] == a for o in ORTE) for a in sorted({o[0] for o in ORTE})}, 'nasse Stellen', len(NASS))

# ---------- Felsenschlucht (Heiko 29.12.2026 10:37: „wie eine Felsenschlucht … richtig massiv … wo wir sozusagen mittendrin durchfahren … ein bisschen durchschlängeln“): auf Weg 66 im Felsenwald ----------
# Steht nach allem anderen und hat eigene Zufallszahlen, der Rest der Welt bleibt gleich. Der Weg pendelt um eine ruhige Achse, daneben steigt ein bewaldetes Felsplateau auf; die Wände baut das Spiel (Modul SCH) aus den Stützwerten.
SW, SA, SE = 66, 235., 668.; q0, h0, _, t0_, u0 = WD[SW]; assert np.hypot(*(q0[0] - (-2578, -3600))) < 5 and len(q0) == 378, (q0[0], len(q0))
Rs = np.random.default_rng(1217); rmp = lambda a, b: sm01((u0 - a) / (b - a)); ra = rmp(SA - 95, SA - 35) * (1 - rmp(SE + 35, SE + 95)); ax = q0 * (1 - ra[:, None]) + nd.gaussian_filter1d(q0, 18, axis=0, mode='nearest') * ra[:, None]   # Achse: Weg ohne seine kurzen Bögen
ta = np.gradient(nd.gaussian_filter1d(ax, 3, axis=0, mode='nearest'), axis=0); ta /= np.hypot(*ta.T)[:, None]; na = np.stack([-ta[:, 1], ta[:, 0]], 1)
lam = 86 + 12 * np.sin(u0 / 61.) + 6 * np.sin(u0 / 23. + 1); ph = np.cumsum(2 * math.pi / lam * 2.5); pm = (7.0 + 1.2 * np.sin(u0 / 47. + 2)) * rmp(SA - 12, SA + 34) * (1 - rmp(SE - 34, SE + 12)) * np.sin(ph - ph[int(SA / 2.5)]); qn = ax + na * pm[:, None]
def kruemm(q): d1 = np.gradient(q, axis=0); d2 = np.gradient(d1, axis=0); return (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / (np.hypot(*d1.T) ** 3 + 1e-9)
kr_s = nd.gaussian_filter1d(kruemm(qn), 2); un = np.r_[0, np.cumsum(np.hypot(*np.diff(qn, axis=0).T))]; iS = (u0 > SA - 30) & (u0 < SE + 30); print('Schlucht: Weg %.0f m statt %.0f m, engster Bogen %.0f m, Steigung höchstens %.1f %%' % (un[-1], u0[-1], 1 / np.abs(kr_s[iS]).max(), np.abs(np.gradient(h0, un))[iS].max() * 100))
# Lichte Weite je Seite: innen im Bogen steht der Fels dicht am Weg, außen ist Platz für Laub, Farn und Sturzblöcke; ein Kessel in der Mitte, zwei Engstellen, an den Enden ein Trichter
co = 1 / np.sqrt(1 + np.gradient(pm, 2.5) ** 2); kg = np.clip(kr_s / .045, -1, 1); gl = lambda m, b: np.exp(-((u0 - m) / b) ** 2); eng = gl(345, 13) + gl(562, 12); kes = gl(452, 21); tri = (1 - rmp(SA, SA + 26)) + rmp(SE - 26, SE)
def weite(g, s): return (3.4 + 2.6 * sm01(.5 - .62 * g) + .7 * nd.gaussian_filter1d(Rs.standard_normal(len(u0)), 5) * 3) * (1 - .9 * np.minimum(1, eng)) + 3.1 * .9 * np.minimum(1, eng) + kes * (5.5 if g[int(452 / 2.5)] < 0 else 1.5) + tri * 5.5
wP, wM = np.maximum(3.1, weite(kg, 1)), np.maximum(3.1, weite(-kg, -1)); oP, oM = pm + wP / co, pm - wM / co
hW = (15.5 + 2.2 * np.sin(u0 / 38.) + 1.4 * np.sin(u0 / 17. + .6)) * (.52 + .48 * rmp(SA, SA + 62)) * (.52 + .48 * (1 - rmp(SE - 62, SE)))   # Wandhöhe über dem Weg
# Gelände: alle 10-m-Eckpunkte, deren Dreiecke den Boden der Schlucht berühren, liegen auf Weghöhe, dahinter steigt das Plateau auf und läuft nach außen aus
WD[SW] = (qn, h0, np.stack([-np.gradient(qn[:, 1]), np.gradient(qn[:, 0])], 1) / np.hypot(*np.gradient(qn, axis=0).T)[:, None], t0_, un); PW[SW] = qn; TW[SW] = t0_
iG = np.flatnonzero((u0 > SA - 140) & (u0 < SE + 140)); bx = [int((qn[iG, 0].min() - 160 - GX0) / 10), int((qn[iG, 0].max() + 160 - GX0) / 10), int((qn[iG, 1].min() - 160 - GZ0) / 10), int((qn[iG, 1].max() + 160 - GZ0) / 10)]; gX, gZ = X[bx[2]:bx[3], bx[0]:bx[1]], Z[bx[2]:bx[3], bx[0]:bx[1]]; gP = np.stack([gX.ravel(), gZ.ravel()], 1)
def achse(P):   # Lage zur Achse: Länge und Seite
    k = cKDTree(ax).query(P)[1]; v = P - ax[k]; return u0[k] + (v * ta[k]).sum(1), (v * na[k]).sum(1)
gs, go = achse(gP); an = cKDTree(np.vstack([w[0] for k, w in enumerate(WD) if k != SW])).query(gP)[0]
def plateau(s, o, an):   # Anhebung über dem alten Gelände
    e = sm01((s - SA + 3) / 17) * .55 + sm01((s - SA - 6) / 62) * .45; f = sm01((SE + 3 - s) / 17) * .55 + sm01((SE - 6 - s) / 62) * .45; return np.interp(s, u0, 15.5 + 2.2 * np.sin(u0 / 38.) + 1.4 * np.sin(u0 / 17. + .6)) * e * f * (1 - sm01((np.abs(o) - 42) / 80)) * sm01((an - 26) / 50)
Hn = HG[bx[2]:bx[3], bx[0]:bx[1]].ravel().copy(); Ho = Hn.copy(); ru = 1.5 * noise(46, 91, gX, gZ).ravel() + .7 * noise(24, 92, gX, gZ).ravel(); pl = plateau(gs, go, an); Hn += pl * (1 + .06 * ru) + ru * np.minimum(1, pl / 8)
bo = []; 
for i in np.flatnonzero((u0 > SA - 45) & (u0 < SE + 45)):
    a, b = (oM[i] - 1.9, oP[i] + 1.9) if SA <= u0[i] <= SE else (pm[i] - 9, pm[i] + 9)
    bo.append(ax[i] + na[i] * np.arange(a, b + .4, .8)[:, None]); bo.append((ax[i] + ax[min(i + 1, len(ax) - 1)]) / 2 + na[i] * np.arange(a, b + .4, .8)[:, None])
idx, _ = maschen(np.vstack(bo)); jj, ii = idx.ravel() // nx, idx.ravel() % nx; bm = np.zeros((nz, nx), bool); bm[jj, ii] = True; bm = bm[bx[2]:bx[3], bx[0]:bx[1]].ravel()
d_, k_ = cKDTree(qn).query(gP); v_ = gP - qn[k_]; tn = np.stack([WD[SW][2][:, 1], -WD[SW][2][:, 0]], 1); lg = np.clip((v_ * tn[k_]).sum(1), -4, 4); hq = h0[k_] + lg * np.gradient(h0, un)[k_]   # Weghöhe an der nächsten Stelle, in Wegrichtung geneigt
Hn[bm] = hq[bm] - .03 + .05 * np.clip(d_[bm] - 9, 0, 12) ; HL = H.copy(); HL[bx[2]:bx[3], bx[0]:bx[1]] = Hn.reshape(gX.shape); H16_ = np.round(HL / .02).astype(int)
gl_ = lambda P, A: nd.map_coordinates(A, [(P[:, 1] - GZ0) / 10, (P[:, 0] - GX0) / 10], order=1, mode='nearest')
dH = HL - H; H, H16 = HL, H16_; HG = H16 * .02; hs_ = netzH(qn); print('  Boden: %d Eckpunkte, Weg gegen Soll %.2f m, Steigung über 20 m höchstens %.1f %%, quer %.1f %%, Plateau bis %.1f m über altem Gelände' % (bm.sum(), np.abs(hs_ - h0)[iS].max(), steig(hs_, un)[(u0[:-8] > SA - 60) & (u0[:-8] < SE + 60)].max(), (np.abs(netzH(qn + WD[SW][2]) - netzH(qn - WD[SW][2]))[iS] * 50).max(), dH.max()))
HF += nd.map_coordinates(nd.gaussian_filter(dH, 1.2), [(np.clip(ZF, GZ0, GZ1) - GZ0) / 10, (np.clip(XF, GX0, GX1) - GX0) / 10], order=1, mode='nearest') * (AUS <= 0)
# vorhandene Blöcke und Steine: was in der Schlucht stünde, weicht; was am Hang des Plateaus steht, steigt mit
def heb(L, x, z, sp, r):
    P = np.array([[l[0] / 2, l[1] / 2] for l in L]); s_, o_ = achse(P); nah_ = (s_ > SA - 14) & (s_ < SE + 14) & (np.abs(o_) < 34); d = gl_(P, dH); out = []
    for l, n_, v in zip(L, nah_, d):
        if n_ and np.hypot(*(ax[iG] - np.array(l[:2]) / 2).T).min() < 60: continue
        l = list(l)
        for k in sp: l[k] = int(round(l[k] + v * 10))
        out.append(l)
    return out
n0 = len(FB), len(FS); FB[:] = heb(FB, 0, 1, (5, 6), 0); FS[:] = heb(FS, 0, 1, (), 0)
dq = cKDTree(qn)
def sblock(s, o, a, b, dr, top, ort, form):   # Block an der Stelle s längs, o quer zur Achse
    k = int(round(s / 2.5)); p = ax[k] + na[k] * o + ta[k] * (s - u0[k]); r = math.hypot(a, b); w = np.linspace(0, 6.283, 9)[:-1]; lo = float(gl_(p + r * np.stack([np.cos(w), np.sin(w)], 1), HG).min())
    if dq.query(p)[0] < r * .8 + 2.6: return
    FB.append([round(p[0] * 2), round(p[1] * 2), round(a * 10), round(b * 10), round(((math.atan2(ta[k][0], ta[k][1]) + dr) % 6.283) * 1000), round((top - Y0) * 10), round((lo - Y0) * 10), ort | form << 4, int(Rs.integers(1, 30000))])
for e, s_, vz in ((0, SA, 1), (1, SE, -1)):   # Felsfront links und rechts der beiden Eingänge, nach außen niedriger und lückiger
    k = int(s_ / 2.5)
    for sg, o0 in ((1, oP[k]), (-1, -oM[k])):
        o = o0 + 6.5
        while o < 46: a, b = 3.0 + 2.2 * Rs.random(), 2.6 + 2.0 * Rs.random(); o += a * .8; sblock(s_ + vz * (6.5 + 5 * Rs.random()), sg * o, b, a, .5 * (Rs.random() - .5), h0[k] + (11.5 - .13 * o) * (.78 + .4 * Rs.random()), int(Rs.choice([0, 10, 14])), int(Rs.choice([0, 0, 0, 5]))); o += a * .85 + (5 * Rs.random() if Rs.random() < .35 else 0)
for sg in (1, -1):   # Türme und Zinnen auf dem Rand
    s_ = SA + 24 + 14 * Rs.random()
    while s_ < SE - 24:
        k = int(s_ / 2.5); a = 1.9 + 1.5 * Rs.random(); sblock(s_, (oP[k] if sg > 0 else oM[k]) + sg * (a + 3.2 + 4 * Rs.random()), a, a * (.75 + .3 * Rs.random()), 6 * Rs.random(), h0[k] + hW[k] + 2.2 + 4.6 * Rs.random(), int(Rs.choice([0, 4, 10, 14])), int(Rs.choice([0, 0, 0, 1, 1, 3, 5, 2]))); s_ += 12 + 34 * Rs.random()
ns = len(FS)
for _ in range(900):   # Sturzblöcke am Wandfuß, nur wo Platz ist
    s_ = Rs.uniform(SA - 16, SE + 16); k = int(s_ / 2.5); sg = 1 if Rs.random() < .5 else -1; z0 = .22 + 1.0 * Rs.random() ** 2.4; e_ = oP[k] if sg > 0 else -oM[k]; o = sg * (e_ - z0 * .4 - .9 * Rs.random()) if SA < s_ < SE else sg * Rs.uniform(4, 16); p = ax[k] + na[k] * o + ta[k] * (s_ - u0[k])
    if dq.query(p)[0] > z0 * 1.6 + 2.7 and all(abs(p[0] * 2 - f[0]) + abs(p[1] * 2 - f[1]) > 2.2 * z0 + 1.2 for f in FS[ns:]): FS.append([round(float(p[0]) * 2), round(float(p[1]) * 2), round(z0 * 100)])
    if len(FS) - ns > 150: break
print('  Blöcke %d statt %d, Steine %d statt %d (davon %d in der Schlucht)' % (len(FB), n0[0], len(FS), n0[1], len(FS) - ns)); FELS2 = {'n': len(FB), 'd': rh16(np.array(FB).ravel()), 'st': rh16(np.array(FS).ravel())}
for n_ in NASS:   # nasse Stellen auf dem verlegten Stück mitnehmen
    p = np.array(n_[:2]); d, k = cKDTree(q0).query(p)
    if d < 3 and np.hypot(*(q0[k] - qn[k])) > .3: g_ = WD[SW][2][k]; n_[0], n_[1], n_[2] = round(float(qn[k, 0]), 1), round(float(qn[k, 1]), 1), round(float(math.atan2(g_[0], -g_[1])), 3)
m_ = np.flatnonzero((u0 >= SA) & (u0 <= SE)); yw = netzH(qn); SCHL = {'st': 2.5, 'd': [[round(float(v), 3) for v in (ax[i, 0], ax[i, 1], na[i, 0], na[i, 1], pm[i], oM[i], oP[i], yw[i] - Y0, hW[i])] for i in m_], 'eng': [345 - SA, 562 - SA], 'kessel': 452 - SA}

# ---------- Einkehr am See (Heiko 29.12.2026 11:39 und 11:40: kleine Einkehr „als Holzhütte mit Ausschank und ein paar Tischen“, „ein Pickup daneben stehen haben“) ----------
# Vier Plätze, jede Runde ab 20 km kommt an einem vorbei: gerader, fast ebener Weg, Wasser gegenüber, Hütte rechts in Fahrtrichtung. Der Platz wird eben gezogen, dahinter steht ein Gehölz, zum See hin bleibt der Blick frei.
# Steht wie die Schlucht nach allem anderen und hat eigene Zufallszahlen. Eintrag: Art, Platzmitte am Wegrand x z, Richtung zum Weg, halbe Wegbreite, Wegart
EIN = [(3, 190., -1), (85, 930., -1), (125, 112., 1), (88, 118., -1)]   # Weg, Meter ab Weganfang, Fahrtrichtung (1 = wie der Weg gezeichnet ist)
def frame(w, s_, vz):   # Punkt auf dem Weg, Fahrtrichtung, rechts davon (Spiel: x Ost, z Süd)
    q, _, _, t, u = WD[w]; k = int(np.argmin(np.abs(u - s_))); a, b = q[max(k - 6, 0)], q[min(k + 6, len(q) - 1)]; f = (b - a) / np.hypot(*(b - a)) * vz; m = q[max(k - 6, 0):k + 7].mean(0); return m, f, np.array([-f[1], f[0]]), int(t[k])
def weg_von(L, m, f, r, fn):   # Steine, Schilf: alles streichen, was im Platzrahmen (u längs, v nach rechts) stört
    P = np.array([[l[0] / 2, l[1] / 2] for l in L]) - m; return [l for l, u_, v_ in zip(L, P @ f, P @ r) if not fn(u_, v_)]
SCH = {k: np.frombuffer(base64.b64decode(v), '<i2').reshape(-1, 2) for k, v in SCHILF.items()}
for w_, s_, vz in EIN:
    m, f, r, t_ = frame(w_, s_, vz); hb = BR[t_] / 2; uu, vv = np.meshgrid(np.arange(-14, 14.1, 1.), np.arange(-hb - 1.2, 19.1, 1.)); idx, _ = maschen(m + uu.ravel()[:, None] * f + vv.ravel()[:, None] * r); idx = np.unique(idx); yp = float(netzH(m + np.arange(-10, 11, 2.)[:, None] * f).mean()); vor = H.ravel()[idx].copy()
    H.ravel()[idx] = yp; H16.ravel()[idx] = int(round(yp / .02)); HG.ravel()[idx] = H16.ravel()[idx] * .02
    du, dv = (xm - m[0]) * f[0] + (zm - m[1]) * f[1], (xm - m[0]) * r[0] + (zm - m[1]) * r[1]; n_ = noise(38, 95, xm, zm); lc[(np.abs(du) < 19) & (dv > -6) & (dv < 20) & (lc != 5)] = 0; lc[(np.abs(du) < 17) & (dv <= 0) & (dv > -75) & (lc != 5)] = 0   # Platz und Blick zum See
    lc[(dv > 21 + 2 * n_) & (dv < 47 + 9 * n_) & (np.abs(du) < 34 + 9 * n_) & np.isin(lc, (0, 3)) & (WAD > 13) & (SDM < -12)] = 1; hp[(np.abs(du) < 19) & (np.abs(dv) < 20)] = 0
    stoert = lambda u_, v_: abs(u_) < 15 and -3 < v_ < 21; FS[:] = weg_von(FS, m, f, r, stoert); n0 = len(FB); FB[:] = weg_von(FB, m, f, r, stoert); assert len(FB) == n0
    for k in SCH: q_ = SCH[k] / 2. - m; u_, v_ = q_ @ f, q_ @ r; SCH[k] = SCH[k][~((np.abs(u_) < 15) & (v_ > -3) & (v_ < 21) | (np.abs(u_) < 11) & (v_ <= 0) & (v_ > -60))]
    o_ = m + r * hb; ORTE.append(['einkehr', round(float(o_[0]), 2), round(float(o_[1]), 2), round(float(math.atan2(-r[0], -r[1])), 4), round(hb, 2), t_]); print('Einkehr an Weg %d bei %.0f,%.0f: %s, Boden um höchstens %.2f m bewegt, Wasser geradeaus in %.0f m' % (w_, *m, list(WART.values())[t_][0], np.abs(vor - yp).max(), next((e for e in range(2, 90) if sdat(*(m - r * e)) > 0), -1)))
FELS2 = {'n': len(FB), 'd': rh16(np.array(FB).ravel()), 'st': rh16(np.array(FS).ravel())}; SCHILF = {k: rh16(v.ravel()) for k, v in SCH.items()}
assert all(np.hypot(n_[0] - o[1], n_[1] - o[2]) > 18 for n_ in NASS for o in ORTE if o[0] == 'einkehr')

# ---------- Satellitenfarbe (Mittelwerte und Streuung an quelle/sax gemessen) ----------
def farbe(k, x, z, h, ge, feucht, hp, fein):
    n1, n2, n3 = noise(700, 51, x, z), noise(210, 52, x, z), noise(70, 53, x, z); n4 = noise(24, 54, x, z, 1) if fein else 0; v = .45 * n1 + .35 * n2 + .3 * n3; F = np.zeros(k.shape + (3,), np.float32)
    wi = np.stack([56 + 13 * v, 80 + 9 * v, 40 + 8 * v], -1) + (ge[3] * 9 - ge[1] * 0)[..., None] * [1.2, .5, .4]; wi = wi * (1 - .55 * feucht[..., None]) + np.stack([70 + 9 * v, 70 + 7 * v, 44 + 5 * v], -1) * .55 * feucht[..., None]
    nd_ = nadel(x, z, ge); wa = np.stack([31 - 9 * nd_, 47 - 9 * nd_, 24 - 4 * nd_], -1) * (1 + .13 * v + .10 * n4)[..., None]
    pal = np.array([[150, 126, 84], [128, 108, 74], [176, 148, 98], [74, 88, 44], [60, 82, 40], [164, 140, 92], [112, 96, 66], [138, 118, 80]], np.float32); ac = pal[hp % 8] * (1 + .05 * v)[..., None]
    F[:] = wi; F[k == 1] = wa[k == 1]; F[k == 3] = ac[k == 3]; F[k == 5] = (30, 39, 25); return F * (1 + (.05 * n4 if fein else 0))[..., None] if fein else F
def nadel(x, z, ge): return np.clip(sum(ge[i] * v for i, v in enumerate((.34, .46, .76, .34, .72, .24))) + .24 * noise(950, 61, x, z) + .10 * noise(300, 62, x, z), 0, 1)
feu = nd.gaussian_filter(nassK.astype(np.float32), 2)
wild = (lc == 0) & (noise(230, 87, xm, zm) + .5 * noise(70, 88, xm, zm) > -.08) & ~nassK
KR = np.zeros(lc.shape, np.uint8); KR[wild] = 3; KR[nassK & (lc != 1) & (lc != 3)] = 1; KR[(SDM > -16) & (lc == 0) & (KR != 1)] = 2; KR[wasser] = 0; KR[WAD > 58.5] = 0
kr_ = KR.ravel(); st_ = np.flatnonzero(np.r_[True, kr_[1:] != kr_[:-1]]); ln_ = np.diff(np.r_[st_, len(kr_)]); KRB = bytearray()
for v_, n_k in zip(kr_[st_], ln_):
    while n_k > 0: m_ = min(int(n_k), 16383); KRB += bytes([int(v_) << 6 | m_ >> 8, m_ & 255]); n_k -= m_
KRAUT = [GX0, GZ0, 10, lc.shape[1], lc.shape[0], base64.b64encode(bytes(KRB)).decode()]; print("Kraut", {k: int((KR == k).sum()) for k in (1, 2, 3)}, len(KRB), 'Byte')
SN = farbe(lc, xm, zm, None, GE, feu, hp, True); m1, m2 = noise(60, 55, xm, zm), noise(26, 56, xm, zm); tm = (np.clip(feu * 1.6, 0, 1) * np.clip(.86 + .7 * m1 + .5 * m2, .3, 1) * (lc != 5))[..., None]; SN = SN * (1 - tm) + (np.stack([78 + 30 * m1, 62 + 20 * m1, 38 + 10 * m1], -1)) * tm; uf = (np.clip(1 - np.abs(SDM + 3) / 9, 0, 1) * (lc != 5) * .8)[..., None]; SN = SN * (1 - uf) + np.array([92., 80, 56]) * uf; SN = np.stack([nd.gaussian_filter(SN[..., i], .6) for i in range(3)], -1)
wg_ = (nd.gaussian_filter(wild.astype(np.float32), 1.2) * np.clip(.55 + 1.1 * noise(38, 89, xm, zm) + .6 * noise(120, 90, xm, zm), 0, 1) * (lc == 0))[..., None]; SN = SN * (1 - .62 * wg_) + np.array([128., 118, 62]) * .62 * wg_
xg, zg = XF[:-1, :-1] + 15, ZF[:-1, :-1] + 15; hf = HF[:-1, :-1]; gf = np.hypot(*np.gradient(nd.gaussian_filter(HF, 2), 30.))[:-1, :-1]
ku = noise(1500, 71, xg, zg) * .55 + noise(520, 72, xg, zg) * .40 + noise(180, 73, xg, zg) * .2 + np.clip((gf - .09) * 7, -.7, 1.4) + np.clip((hf - 330) / 160, -.3, .7) > -.05; pf = parzellen(xg, zg, 0); kf = np.where(ku, 1, np.where((pf % 11 < 5) & (noise(2600, 75, xg, zg) > -.35), 3, 0)).astype(np.uint8)
in_ = (xg > GX0) & (xg < GX1) & (zg > GZ0) & (zg < GZ1); li, lj = np.clip(((zg - GZ0) / 10).astype(int), 0, lh - 1), np.clip(((xg - GX0) / 10).astype(int), 0, lw - 1); rau = noise(260, 74, xg, zg) * 260 + 250; ran = np.minimum(np.minimum(xg - GX0, GX1 - xg), np.minimum(zg - GZ0, GZ1 - zg)); kf = np.where(in_, lc[li, lj], kf)
gE = np.stack([np.where(in_, GE[i][li, lj], (0, 0, .15, .35, .3, .2)[i]) for i in range(6)]); SF = farbe(kf, xg, zg, None, gE, np.where(in_, feu[li, lj], 0), pf, False)

# ---------- Ausgabe ----------
png = lambda a, f, **k: Image.fromarray(a).save(OUT + f, optimize=True, **k)
png(lc, 'lc.png'); Image.fromarray(np.clip(SN, 0, 255).astype(np.uint8)).save(OUT + 'sat_near.jpg', quality=78); Image.fromarray(np.clip(SF, 0, 255).astype(np.uint8)).save(OUT + 'sat_far.jpg', quality=78)
basis = int(H16.min()) - 50; u = H16 - basis; assert 0 <= u.min() and u.max() < 65536; png(np.stack([(u >> 8).astype(np.uint8), (u & 255).astype(np.uint8), np.zeros(u.shape, np.uint8)], -1), 'dem10.png')
fw, fh = (GX1 - GX0) // 40, (GZ1 - GZ0) // 40; xn, zn = np.meshgrid(GX0 + 20. + 40 * np.arange(fw), GZ0 + 20. + 40 * np.arange(fh)); png(np.where(True, 1 + np.round(6 * nadel(xn, zn, GE[:, 2::4, 2::4])), 0).astype(np.uint8), 'nadel.png'); json.dump([GX0, GZ0, 40, fw, fh], open(OUT + 'nadel.json', 'w'))
b64 = lambda b: base64.b64encode(b).decode()
wb = (lc == 1).reshape(fh, 4, fw, 4).mean((1, 3)) > .5; json.dump({'res': [GX0, GZ0, 40, fw, fh, b64(np.packbits(np.zeros(fw * fh, np.uint8)).tobytes())], 'forest': [GX0, GZ0, 40, fw, fh, b64(np.packbits(wb.astype(np.uint8).ravel()).tobytes())], 'cl': [], 'climbs': []}, open(OUT + 'res.json', 'w'), separators=(',', ':'))
# Seen: Rand 7 m ins Land hinaus, dort steht das Gelände über dem Spiegel und schneidet das Wasser ab
lakes, lakeY = [], []
for s in SEEN:
    g = s['g'].buffer(7).simplify(1.2); g = max(g.geoms, key=lambda q: q.area) if g.geom_type != 'Polygon' else g; lakes.append([round(float(v), 1) for p in list(g.exterior.coords)[:-1] for v in p]); lakeY.append(round(s['y'] - Y0 - .25, 2))   # das Spiel zeichnet Teiche 25 cm über diesem Wert
R16 = np.round((HF - Y0) * 10).astype(np.int32); dd = np.diff(np.c_[np.zeros(FNZ, np.int32), R16], axis=1); assert np.abs(dd).max() < 32767
KN = [0, 52, 104, 156]; YR = lambda i: round(float(rh[i]) - Y0, 2)
def encp(P, hh):
    out = []; px, pz, py = round(P[0][0] * 4), round(P[0][1] * 4), 0
    for (x_, z_), y in zip(P, hh): ix, iz, iy = round(x_ * 4), round(z_ * 4), round((y - Y0) * 10); out += [ix - px, iz - pz, iy - py]; px, pz, py = ix, iz, iy
    return b64(struct.pack('<%dh' % len(out), *out))
ED = []
for a in range(4):
    ii = [i % 208 for i in range(KN[a], KN[a] + 53)]; P = ring[ii]; ED.append([a, (a + 1) % 4, 4, 'Randweg', round(float(np.hypot(*np.diff(P, axis=0).T).sum()), 1), encp(P.tolist(), rh[ii].tolist()), 3.0, round(P[0][0] * 4), round(P[0][1] * 4)])
alle = np.vstack([Q, ring]); REG = [int(math.floor(alle[:, 0].min())) - 50, int(math.floor(alle[:, 1].min())) - 50, int(math.ceil(alle[:, 0].max())) + 50, int(math.ceil(alle[:, 1].max())) + 50]
net = {'lat0': -26.3, 'lon0': -129.6, 'Y0': Y0, 'reg': REG, 'nodes': [[round(float(ring[i][0]), 2), round(float(ring[i][1]), 2), YR(i)] for i in KN], 'edges': ED, 'loop': [[a, 0] for a in range(4)], 'pois': [], 'streams': [], 'lakes': lakes, 'lakeY': lakeY, 'crosses': [], 'dem': {'x0': FX0, 'z0': FZ0, 'cell': FC, 'nx': FNX, 'nz': FNZ, 'd': b64(dd.astype('<i2').tobytes())}, 'rocks': {'cliff': [], 'bare': [], 'peak': []}, 'rails': []}
json.dump({'lc': [GX0, GZ0, 10, lw, lh], 'satN': [GX0, GZ0, 10, lw, lh], 'satF': [FX0, FZ0, FC, FNX - 1, FNZ - 1], 'peaks': [], 'runde': {'km': 1.0, 'up': 2, 'start': [round(float(v), 1) for v in ring[0]]}, 'netz_km': round(sum(len(w[0]) for w in WD) * 2.5 / 1000, 1), 'dem2': [GX0, GZ0, 10, nx, nz, round(basis * .02 + 1200 - Y0, 2), .02]}, open(OUT + 'meta.json', 'w'))
open(OUT + 'side.bin', 'wb').write(struct.pack('<I', 0)); open(OUT + 'bld.b64', 'w').write('')
# (das Spiel rechnet beim 10-m-Modell immer H*s + b - 1200, siehe gdemH0 und sax_dgm.py)
# Wege: je zusammenhängende Wegart ein Eintrag
ART = {k: v[2] for k, v in WART.items()}
WAYS = []; STK = {}; STEGE = []; kmT = np.zeros(len(WART))
for w, (P, t) in enumerate(zip(PW, TW)):
    t = glatt(t); c = np.r_[0, np.where(np.diff(t))[0] + 1, len(t) - 1]; c[-1] = len(t) - 1; c = [k for i, k in enumerate(c) if i == 0 or k > c[i - 1]]
    for a, b in zip(c, c[1:]):
        k = int(t[a]); q = P[a:b + 1]; STK.setdefault(w, []).append((q[0], q[len(q) // 2] if len(q) > 2 else (q[0] + q[-1]) / 2, q[-1])); kmT[k] += np.hypot(*np.diff(q, axis=0).T).sum(); s = np.array(LineString(q).simplify(.3).coords); r = [s[0]]
        if k == 5: sw = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, int(math.ceil((sw[b] - sw[a]) / 4)) + 1); STEGE.append([900001 + len(WAYS), *np.round(q[0], 1).tolist(), np.round(np.interp(np.linspace(sw[a], sw[b], n), WD[w][4], wegH(w)) - Y0, 2).tolist()])   # Holzsteg: Kennung, Anfang, Deckhöhe alle rund 4 m
        for p in s[1:]:
            m = max(1, math.ceil(math.hypot(*(p - r[-1])) / 22)); f = r[-1]; r += [f + (p - f) * i / m for i in range(1, m + 1)]
        r = np.round(np.array(r) * 2).astype(int); r = r[np.r_[True, np.abs(np.diff(r, axis=0)).sum(1) > 0]]; WAYS.append((ART[k], BR[k], r))
bin_ = b'WAY2' + struct.pack('<I', len(WAYS))
for i, ((c, sf, tt), b, r) in enumerate(WAYS): bin_ += struct.pack('<BBBBBBHIii', c, round(b * 10), sf, tt, 8 if sf == 11 else 0, 0, len(r), 900001 + i, *map(int, r[0])) + np.diff(r, axis=0).astype('<i2').tobytes()
net.update({'stege': STEGE, 'orte': ORTE, 'nass': NASS, 'dorf': DORF, 'fels2': FELS2, 'schilf': SCHILF, 'kraut': KRAUT, 'schlucht': SCHL}); json.dump(net, open(OUT + 'net.json', 'w'), separators=(',', ':'), ensure_ascii=False)
open(OUT + 'ways.bin', 'wb').write(bin_); print(len(WAYS), 'Wegstücke, km je Art', dict(zip((v[0] for v in WART.values()), np.round(kmT / 1000, 1).tolist())))
# Runden: je Wegstück Anfang und ein Punkt in der Mitte (erzwingt genau dieses Stück, siehe rdgVia), Ausgabe für RD_DEF.gwelt
o = np.r_[0, np.cumsum(D['rn'])]; RU = []
def anteile(ps, t):   # unbefestigter Anteil in %, km je Belag, Gegenden der Reihe nach
    z, x = ent(ps[:, 1], ps[:, 0]); g = D['reg'][np.clip(z.astype(int), 0, D['reg'].shape[0] - 1), np.clip(x.astype(int), 0, D['reg'].shape[1] - 1)]; c = np.r_[0, np.where(np.diff(g))[0] + 1, len(g)]; f = []
    for a, b in zip(c, c[1:]):
        if b - a > 160 and (not f or f[-1] != int(g[a])): f.append(int(g[a]))
    return {'gr': int(round(100 - 100 * np.isin(t, (6, 10, 11)).mean())), 'folge': f, 'belag': {WART[k][0]: round(n * 2.5 / 1000, 1) for k, n in enumerate(np.bincount(t, minlength=len(WART))) if n > 40}}
for a, b in zip(o, o[1:]):
    ps, hh, w = [], [], []
    for k, d in D['ro'][a:b]:
        q, z = WD[k][0], wegH(k); q, z = (q, z) if d else (q[::-1], z[::-1]); ps.append(q); hh.append(z); w += [[*np.round(p[0 if d else 2]).astype(int).tolist(), 2, *np.round(p[1]).astype(int).tolist()] for p in (STK[k] if d else STK[k][::-1])]
    ps, hh = np.vstack(ps), np.concatenate(hh); g = nd.gaussian_filter1d(hh, 4, mode='wrap'); RU.append({'km': round(float(np.hypot(*np.diff(ps, axis=0).T).sum()) / 1000, 1), 'up': int(round(np.maximum(np.diff(g), 0).sum())), 'w': w, 'k': [[int(E[k][0 if d else 1]), int(E[k][1 if d else 0])] for k, d in D['ro'][a:b]], 'sprung': round(float(np.hypot(*(np.diff(ps, axis=0)).T).max()), 1)}); RU[-1].update(anteile(ps, np.concatenate([WD[k][3] if d else WD[k][3][::-1] for k, d in D['ro'][a:b]])))
json.dump({'runden': RU, 'knoten': [[round(float(v), 1) for v in sp(*n)] for n in D['N']]}, open(OUT + 'runden.json', 'w'), separators=(',', ':')); [print('Runde', i, r['km'], r['up'], r['gr'], r['folge'], {k: float(v) for k, v in r['belag'].items()} if '-v' in sys.argv else '', r['sprung']) for i, r in enumerate(RU)]
print({f: os.path.getsize(OUT + f) for f in sorted(os.listdir(OUT))})
if BILD:
    os.makedirs(BILD, exist_ok=True); gy, gxx = np.gradient(H, 10.); sh = np.clip(1 + 2.2 * (gxx * .7 + gy * .7), .4, 1.6)[:-1, :-1]; im = np.clip(SN * 1.7 * sh[..., None], 0, 255).astype(np.uint8); im[WAD < 9] = (240, 60, 40); Image.fromarray(im).save(BILD + 'nah.png')
    gy, gxx = np.gradient(HF, 30.); sh = np.clip(1 + 2.2 * (gxx * .7 + gy * .7), .4, 1.6)[:-1, :-1]; Image.fromarray(np.clip(SF * 1.7 * sh[..., None], 0, 255).astype(np.uint8)).save(BILD + 'fern.png')
