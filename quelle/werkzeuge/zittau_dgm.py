#!/usr/bin/env python3
# 0.480.0 Dreiländereck auf amtliche Laserscan-Höhen stellen (Heiko 29.12.2026: „ob wir dort zu steile Rampen drin haben oder zu viel Wellen“). Vorher SRTM 1" (30 m, Radar, Baumkronen mitgemessen): Wege im Wald 10 bis 20 m zu hoch, falsche Rampen.
# Quellen: Sachsen DGM1 © GeoSN, dl-de/by-2-0; Tschechien DMR 5G © ČÚZK, CC BY 4.0 (Laden: zittau_dgm_holen.py). Ohne Laserscan (Polen) bleibt SRTM, weich angeschlossen.
# Das Raster des Spiels bleibt gleich groß (25 m). Die Werte sind so gewählt, dass das Gelände zwischen den Rasterpunkten dem Laserscan möglichst nahe kommt (kleinste Quadrate), auf Straßen und Wegen 20-fach gewichtet.
# Aufruf (Reihenfolge einhalten):
#   zittau_dgm.py gelaende DGM_ORDNER ALT_ORDNER DUMP.json …   ALT_ORDNER = zg_net.json, net.json, dem.bin vor der Umstellung (SRTM), DUMPs aus tests/tnetzdump_snip.js. Schreibt zg2/zg_net.json (dem), regionen/nord/dem.bin
#   zittau_dgm.py strassen DGM_ORDNER ALT_ORDNER SEG.parquet    Hauptstraßen und Knoten: Laserscan quer gemittelt, Brücken und Tunnel (Overture/OSM) gerade durchgezogen. Schreibt zg2/zg_net.json, regionen/nord/net.json
# Danach region_wasser.py, region_bahn.py (Overture 2026-11-18, liegt in den Projektdateien unter dreilaendereck/overture-2026-11-18), hoehenfrei.py profil und rampen, Bau, tnetpre_bau.js; siehe docs/TESTS.md „Höhen Dreiländereck“.
import sys, os, json, base64, gzip, struct, time, collections
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from scipy.sparse import coo_matrix, identity, diags
from scipy.sparse.linalg import cg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zittau_dgm_holen import utm, E0, N1, C
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); ZP = os.path.join(Q, 'zg2', 'zg_net.json'); OD = os.path.join(Q, 'regionen', 'nord'); Y0 = 300.0
G = {}
def quellen(od):
    S = np.load(os.path.join(od, 'sn.npy'), mmap_mode='r'); Z = np.load(os.path.join(od, 'cz.npy'), mmap_mode='r'); r = slice(None, None, 7); u = np.asarray(S[r, r]) - np.asarray(Z[r, r]); u = u[np.isfinite(u)]
    G.update(S=S, Z=Z, off=float(np.median(u))); print('Sachsen minus Tschechien an der Grenze: %.2f m (Streuung %.2f), wird abgezogen' % (G['off'], 1.48 * np.median(np.abs(u - G['off']))))
def scan(x, z):   # Laserscan (5-m-Mittel) an Spielkoordinaten, Spielhöhe; NaN = keine Daten
    e, n = utm(x, z); a, b = (N1 - n) / C - .5, (e - E0) / C - .5; i0, j0 = max(0, int(np.min(a)) - 2), max(0, int(np.min(b)) - 2); i1, j1 = int(np.max(a)) + 3, int(np.max(b)) + 3
    if i1 <= i0 or j1 <= j0 or i0 >= G['S'].shape[0] or j0 >= G['S'].shape[1]: return np.full(np.shape(x), np.nan)
    s = np.asarray(G['S'][i0:i1, j0:j1], np.float64); t = np.asarray(G['Z'][i0:i1, j0:j1], np.float64) + G['off']; return nd.map_coordinates(np.where(np.isfinite(s), s, t), [a - i0, b - j0], order=1, cval=np.nan) - Y0
def lies_z(f):
    d = json.load(open(f)); m = d['dem']; return d, np.cumsum(np.frombuffer(base64.b64decode(m['d']), '<i2').astype(np.int64).reshape(m['nz'], m['nx']), 1) / 10, (m['x0'], m['z0'])
NORD = -48100
def lies_r(f):
    b = gzip.open(f).read(); m, x0, z0, c, nx, nz = struct.unpack('<4sffiii', b[:24]); H = np.frombuffer(b[24:24 + nx * nz * 2], '<i2').reshape(nz, nx).astype(np.int64).cumsum(1) / 10; k = max(0, int(round((z0 - NORD) / c)))   # Nordrand: vier Gravelrunden (Hohe Dubrau, Quitzdorf) fahren bis z = -47942, das alte Raster endete bei -46800
    return np.vstack([np.repeat(H[:1], k, 0), H]), (x0, z0 - k * c), struct.pack('<4sffiii', m, x0, z0 - k * c, c, nx, nz + k)
def delta(H): q = np.round(H * 10).astype(np.int64); d = np.diff(q, axis=1, prepend=0); assert np.abs(d).max() < 32768; return d.astype('<i2').tobytes()
def feld(x0, z0, nx, nz):   # 5-m-Feld um Rasterstück, 100 m Rand
    X, Z = np.meshgrid(np.arange(x0 - 100, x0 + (nx - 1) * 25 + 100.1, 5), np.arange(z0 - 100, z0 + (nz - 1) * 25 + 100.1, 5)); F = scan(X.ravel(), Z.ravel()).reshape(X.shape); return X, Z, F
def glatt(a):   # Stufe 1: 9-m-Mittel an den Rasterpunkten und Deckung
    x0, z0, nx, nz = a; X, Z, F = feld(x0, z0, nx, nz); ok = np.isfinite(F); w = nd.gaussian_filter(ok.astype(float), 1.8); m = nd.gaussian_filter(np.where(ok, F, 0), 1.8) / np.maximum(w, 1e-3); s = (slice(20, 20 + 5 * nz, 5), slice(20, 20 + 5 * nx, 5)); return np.where(w[s] > .5, m[s], np.nan)
def anschluss(gut, grob):   # wie sax_dgm.py: am Rand der Daten klingt der Unterschied nach außen aus, erst der örtliche (120 m), dann der mittlere (900 m)
    ok = np.isfinite(gut); D = np.where(ok, gut - grob, 0); w = nd.gaussian_filter(ok.astype(float), 12); mit = nd.gaussian_filter(D, 12) / np.maximum(w, 1e-6)
    dist, (j, i) = nd.distance_transform_edt(~ok, return_indices=True); dist *= 25; nah = nd.gaussian_filter(D, 2)[j, i] / np.maximum(nd.gaussian_filter(ok.astype(float), 2)[j, i], 1e-6); a = np.exp(-(dist / 120) ** 2)
    return np.where(ok, np.nan_to_num(gut), grob + (nah * a + mit * (1 - a)) * np.exp(-dist / 900))
NACH = 2
def ausgleich(a):   # Stufe 2: Rasterwerte, deren bilineare Fläche Laserscan und Wege am besten trifft; Vorgabe (9-m-Mittel) hält sie ruhig
    x0, z0, nx, nz, H0, W = a; X, Z, F = feld(x0, z0, nx, nz); m = np.isfinite(F) & (X >= x0) & (X < x0 + (nx - 1) * 25 - .1) & (Z >= z0) & (Z < z0 + (nz - 1) * 25 - .1); x, z, f = X[m], Z[m], F[m]
    if len(x) < 50: return H0
    u = (slice(20, 20 + 5 * nz, 5), slice(20, 20 + 5 * nx, 5)); lo = np.minimum(nd.minimum_filter(np.where(np.isfinite(F), F, 1e4), 11)[u], H0).ravel() - 4; hi = np.maximum(nd.maximum_filter(np.where(np.isfinite(F), F, -1e4), 11)[u], H0).ravel() + 4   # keine Zacken: höchstens 4 m über/unter dem, was der Laserscan im Umkreis von 25 m zeigt
    w = np.r_[np.ones(len(x)), np.full(len(W), 20.)]; gx = (np.r_[x, W[:, 0]] - x0) / 25; gz = (np.r_[z, W[:, 1]] - z0) / 25; f = np.r_[f, W[:, 2]]; i = gx.astype(int); j = gz.astype(int); p = gx - i; q = gz - j; r = np.arange(len(gx)); k = j * nx + i
    B = coo_matrix((np.r_[(1 - p) * (1 - q), p * (1 - q), (1 - p) * q, p * q], (np.r_[r, r, r, r], np.r_[k, k + 1, k + nx, k + nx + 1])), (len(r), nx * nz)).tocsr(); h = H0.ravel(); lam = np.full(nx * nz, 40.); w0 = w.copy(); nW = len(x)
    for run in range(1 + NACH):   # in Schluchten und an Felswänden trifft das Raster die schmale Sohle nicht: dort zählen in weiteren Durchgängen die Wege mehr und die Wände daneben weniger
        T = B.T @ diags(w); h, _ = cg(T @ B + diags(lam), T @ f + lam * H0.ravel(), x0=h, maxiter=150, rtol=1e-6); h = np.clip(h, lo, hi)
        if run == NACH or not len(W): break
        e = np.abs(B[nW:] @ h - f[nW:]); w[nW:] = np.minimum(np.maximum(w[nW:], w0[nW:] * (1 + (e / .2) ** 2)), 2000); b = np.zeros(nx * nz, bool); s = np.where(e > .3)[0] + nW
        for o in (0, 1, nx, nx + 1): b[k[s] + o] = True
        lam[b] = np.maximum(lam[b] * .4, 6); m = (b[k[:nW]].astype(int) + b[k[:nW] + 1] + b[k[:nW] + nx] + b[k[:nW] + nx + 1]) >= 3; w[:nW][m] = np.maximum(w[:nW][m] * .3, .05)
    return h.reshape(nz, nx)
def raster(alt, org, W, name, P):
    nz, nx = alt.shape; x0, z0 = org; K = 160; R = 12; st = [(j, i) for j in range(0, nz, K) for i in range(0, nx, K)]; t = time.time()
    gut = np.empty(alt.shape)
    for (j, i), g in zip(st, P.map(glatt, [(x0 + i * 25, z0 + j * 25, min(K, nx - i), min(K, nz - j)) for j, i in st], 1)): gut[j:j + K, i:i + K] = g
    v = anschluss(gut, alt); D = alt - gut; print('%s: Laserscan deckt %.1f %%, SRTM minus Laserscan 5/50/95 %%: %s m' % (name, 100 * np.isfinite(gut).mean(), np.nanpercentile(D, [5, 50, 95]).round(1)))
    neu = v.copy(); A = []
    for j, i in st:
        a, b, c, d = max(0, j - R), min(nz, j + K + R), max(0, i - R), min(nx, i + K + R); X, Z = x0 + c * 25, z0 + a * 25; m = (W[:, 0] >= X) & (W[:, 0] < X + (d - c - 1) * 25 - .1) & (W[:, 1] >= Z) & (W[:, 1] < Z + (b - a - 1) * 25 - .1); A.append((X, Z, d - c, b - a, v[a:b, c:d], W[m]))
    for (j, i), h in zip(st, P.imap(ausgleich, A, 1)): neu[j:j + K, i:i + K] = h[j - max(0, j - R):, i - max(0, i - R):][:min(K, nz - j), :min(K, nx - i)]
    print('%s: Ausgleich verschiebt 5/95 %%: %s m, %d s' % (name, np.percentile(neu - v, [5, 95]).round(2), time.time() - t)); return neu
def widerlager(K, A):   # Höhe der Wege im Laserscan; an Wegbrücken fehlt dort die Fahrbahn und der Bacheinschnitt reicht bis vor die Brücke: Kerbe zwischen den Widerlagern gerade überbrücken, auf der Brücke selbst zählt nur das Ende
    S = [scan(a[:, 0].astype(float), a[:, 1].astype(float)) for a in A]; inc = collections.defaultdict(list); n = 0; m = 0
    for j, k in enumerate(K): inc[k[4]].append(j); inc[k[5]].append(j)
    def arm(j, kn):   # Fortsetzung der Brücke über den Knoten kn hinaus: geradester Anschluss, 9 Punkte vom Knoten weg (über weitere Knoten)
        R = []; alt = {j}
        while len(R) < 9:
            a = A[j]; p, q = (a[0], a[min(2, len(a) - 1)]) if K[j][4] == kn else (a[-1], a[max(-3, -len(a))]); d = p[:2] - q[:2]; best = None
            for i in inc[kn]:
                if i in alt or K[i][6] == 1: continue
                r = np.arange(len(A[i])) if K[i][4] == kn else np.arange(len(A[i]))[::-1]; v = A[i][r[min(2, len(r) - 1)], :2] - A[i][r[0], :2]; c = float(d @ v / (np.hypot(*d) * np.hypot(*v) + 1e-9))
                if best is None or c > best[0]: best = (c, i, r)
            if not best: break
            _, j, r = best; alt.add(j); kn = K[j][5] if K[j][4] == kn else K[j][4]; R += [(j, b) for b in (r[1:] if R else r)]
        return R[:9]
    neu = {}
    for j, k in enumerate(K):
        if k[6] != 1 or k[1] == 'r': continue
        r0, r1 = arm(j, k[4]), arm(j, k[5]); P = r0[::-1] + [(j, r) for r in range(len(A[j]))] + r1; h = np.array([S[a][b] for a, b in P]); a0, a1 = len(r0), len(r0) + len(A[j]) - 1; n += 1
        if not len(r0) or not len(r1) or not np.isfinite(h).all(): neu.update({(j, r): np.nan for r in range(1, len(A[j]) - 1)}); continue
        def rand(v):   # Widerlager: erster Punkt vom Knoten weg, ab dem der Weg nicht mehr deutlich steiler steigt als weiter hinten (höchstens 25 m)
            d = np.diff(v); g = max(float(np.median(d[-5:])), 0) if len(d) else 0
            return next((t for t in range(min(6, len(d))) if d[t] < g + .6), min(5, len(v) - 1))
        l = a0 - 1 - rand(h[:a0][::-1]); q = a1 + 1 + rand(h[a1 + 1:]); g = np.interp(np.arange(l, q + 1), [l, q], [h[l], h[q]])
        for t in range(l + 1, q):
            if a0 < t < a1: neu[P[t]] = np.nan
            elif g[t - l] > h[t]: neu[P[t]] = g[t - l]; m += 1
    for (j, r), v in neu.items(): S[j][r] = v
    print('Wegbrücken', n, 'Punkte an den Widerlagern angehoben', m); return S
def gelaende(dg, alt, *dumps):
    from netz_steigung import lade
    quellen(dg); K, A = lade(dumps); W = []; S = widerlager(K, A)
    for j, (k, a) in enumerate(zip(K, A)):   # Wege und Ortsstraßen: Verlauf im Laserscan, längs 12 m geglättet
        if k[1] == 'r': continue
        h = S[j]; ok = np.isfinite(h)
        if ok.sum() < 3: continue
        g = nd.gaussian_filter1d(np.where(ok, h, 0), 2.5, mode='nearest') / np.maximum(nd.gaussian_filter1d(ok.astype(float), 2.5, mode='nearest'), 1e-3); W.append(np.c_[a[ok, 0], a[ok, 1], g[ok]])
    W = np.concatenate(W); print('Wegpunkte', len(W))
    d, Zh, zo = lies_z(os.path.join(alt, 'zg_net.json')); Rh, ro, kopf = lies_r(os.path.join(alt, 'dem.bin'))
    with Pool(4) as P: zn = raster(Zh, zo, W, 'Zittau', P); rn = raster(Rh, ro, W, 'Region', P)
    cur = json.load(open(ZP)); cur['dem']['d'] = base64.b64encode(delta(zn)).decode(); json.dump(cur, open(ZP, 'w'), separators=(',', ':'), ensure_ascii=False)
    open(os.path.join(OD, 'dem.bin'), 'wb').write(gzip.compress(kopf + delta(rn), 9, mtime=0)); print('dem.bin', os.path.getsize(os.path.join(OD, 'dem.bin')), 'zg_net.json', os.path.getsize(ZP))
# ---------- Hauptstraßen
MAXG = {'z': .22, 'r': .18}   # höchste Steigung (Bergstraßen im Zittauer Gebirge)
def lip(h, g):   # Mittel aus oberer und unterer Hüllkurve mit höchstens g je Punkt (g = Feld)
    u, o = h.copy(), h.copy()
    for i in range(1, len(h)): u[i] = max(u[i], u[i - 1] - g[i - 1]); o[i] = min(o[i], o[i - 1] + g[i - 1])
    for i in range(len(h) - 2, -1, -1): u[i] = max(u[i], u[i + 1] - g[i]); o[i] = min(o[i], o[i + 1] + g[i])
    return (u + o) / 2
def bruecken(seg):   # Brücken- und Tunnelstücke der Straßen aus Overture, Raster 20 m
    import pyarrow.parquet as pq, shapely
    KX = 111320 * np.cos(np.radians(50.85)); R = collections.defaultdict(list); n = 0
    for r in pq.read_table(seg, columns=['subtype', 'class', 'road_flags', 'geometry']).to_pylist():
        if r['subtype'] != 'road' or r['class'] in ('footway', 'path', 'steps', 'cycleway', 'track', 'pedestrian', 'bridleway'): continue
        for f in r['road_flags'] or []:
            if not set(f['values'] or []) & {'is_bridge', 'is_tunnel'}: continue
            g = shapely.from_wkb(r['geometry']); a, b = f['between'] or [0, 1]; L = shapely.LineString([((x - 14.74) * KX, (50.85 - y) * 111320) for x, y in g.coords]); p = [L.interpolate(t, normalized=True) for t in np.linspace(a, b, max(2, int(L.length * (b - a) / 2) + 1))]; n += 1
            for i, q in enumerate(p): o = p[min(i + 1, len(p) - 1)]; v = p[max(i - 1, 0)]; l = np.hypot(o.x - v.x, o.y - v.y) or 1; R[(int(q.x // 20), int(q.y // 20))].append((q.x, q.y, (o.x - v.x) / l, (o.y - v.y) / l))
    print('Brücken und Tunnel', n); return R
def strassen(dg, alt, seg):
    quellen(dg); az, Zo, zo = lies_z(os.path.join(alt, 'zg_net.json')); Ro, ro, _ = lies_r(os.path.join(alt, 'dem.bin')); an = json.load(open(os.path.join(alt, 'net.json'))); cz = json.load(open(ZP)); cn = json.load(open(os.path.join(OD, 'net.json'))); _, Zn, _ = lies_z(ZP); Rn, _, _ = lies_r(os.path.join(OD, 'dem.bin'))
    bi = lambda H, o, x, z: nd.map_coordinates(H, [(np.asarray(z) - o[1]) / 25, (np.asarray(x) - o[0]) / 25], order=1, mode='nearest')
    def D(x, z): x, z = np.asarray(x, float), np.asarray(z, float); i = (x >= zo[0]) & (z >= zo[1]) & (x <= zo[0] + (Zo.shape[1] - 1) * 25) & (z <= zo[1] + (Zo.shape[0] - 1) * 25); return np.where(i, bi(Zn - Zo, zo, x, z), bi(Rn - Ro, ro, x, z))   # Verschiebung des Geländes
    def GH(x, z): x, z = np.asarray(x, float), np.asarray(z, float); i = (x >= zo[0]) & (z >= zo[1]) & (x <= zo[0] + (Zo.shape[1] - 1) * 25) & (z <= zo[1] + (Zo.shape[0] - 1) * 25); return np.where(i, bi(Zn, zo, x, z), bi(Rn, ro, x, z))
    BR = bruecken(seg); NN = az['nodes'] + an['nodes']; E = []
    for art, d in (('z', az), ('r', an)):
        for e in d['edges']:
            a = np.frombuffer(base64.b64decode(e[5]), '<i2').reshape(-1, 3).astype(int).cumsum(0); x, z, y = (a[:, 0] + e[7]) / 4, (a[:, 1] + e[8]) / 4, a[:, 2] / 10; s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]
            t = np.linspace(0, s[-1], max(2, int(round(s[-1] / 5)) + 1)); X, Z = np.interp(t, s, x), np.interp(t, s, z); tx, tz = np.gradient(X), np.gradient(Z); l = np.hypot(tx, tz) + 1e-9; tx, tz = tx / l, tz / l
            q = np.stack([scan(X + k * tz, Z - k * tx) for k in (-1.6, 0, 1.6)]); ok = np.isfinite(q).all(0); h = np.where(ok, np.median(np.nan_to_num(q), 0), np.interp(t, s, y) + D(X, Z)); b = np.zeros(len(t), bool)
            for i in range(len(t)):
                g, k = int(X[i] // 20), int(Z[i] // 20)
                b[i] = any(np.hypot(p[0] - X[i], p[1] - Z[i]) < 5 and abs(p[2] * tx[i] + p[3] * tz[i]) > .85 for u in (-1, 0, 1) for v in (-1, 0, 1) for p in BR.get((g + u, k + v), ()))
            b = nd.binary_dilation(nd.binary_closing(np.pad(b, 4), iterations=2)[4:-4], iterations=1)   # Rampenkopf dazu
            c = nd.grey_closing(np.pad(h, 12, mode='edge'), 9)[12:-12]; b |= (c - h > 1.0)   # schmale tiefe Kerbe (bis 40 m) ohne Brücke in OSM: Durchlass oder fehlende Brücke
            E.append(dict(art=art, e=e, a=a, s=s, t=t, X=X, Z=Z, h=h, b=b, y=y, ok=ok, st=t[1] - t[0]))
    N = [None] * len(NN); inc = collections.defaultdict(list)
    for k, q in enumerate(E): inc[q['e'][0]].append((k, 0)); inc[q['e'][1]].append((k, 1))
    v = scan(np.array([n[0] for n in NN]), np.array([n[1] for n in NN])); v = np.where(np.isfinite(v), v, np.array([n[2] for n in NN]) + D([n[0] for n in NN], [n[1] for n in NN])); fl = np.zeros(len(NN), bool)
    for n, L in inc.items(): m = [E[k]['b'][0 if s == 0 else -1] for k, s in L]; fl[n] = sum(m) * 2 >= len(m) and any(m)   # Knoten auf der Brücke
    def br(q, a, b):   # Brückenstücke gerade zwischen den Enden; Kantenenden auf der Brücke = Knotenhöhe
        h = q['h'].copy(); L, n = nd.label(q['b'])
        for j in range(1, n + 1):
            w = np.where(L == j)[0]; i, k = w[0] - 1, w[-1] + 1; h0 = h[i] if i >= 0 else a; h1 = h[k] if k < len(h) else b; h[w] = np.interp(w, [max(i, 0) if i >= 0 else 0, min(k, len(h) - 1)], [h0, h1]) if len(h) > 1 else h0
        return h
    for it in range(60):   # Knoten auf Brücken: gewichtetes Mittel der nächsten festen Punkte
        for n in np.where(fl)[0]:
            s = w = 0
            for k, e in inc[n]:
                q = E[k]; b, h = (q['b'], q['h']) if e == 0 else (q['b'][::-1], q['h'][::-1]); f = np.where(~b)[0]; i = f[0] if len(f) else len(b) - 1; hh = h[i] if len(f) else v[q['e'][1 - e]]; g = 1 / max(1, i); s += hh * g; w += g
            v[n] = s / w
    NH = v.copy(); fix = fl.copy()
    for it in range(14):
        end = [[] for _ in NN]
        for q in E:
            h = br(q, NH[q['e'][0]], NH[q['e'][1]]); n = len(h); r = np.clip(1 - np.arange(n) / min(16, max(1, n - 1)), 0, 1); r = r * r * (3 - 2 * r)
            h = nd.gaussian_filter1d(h, 3.0 if q['art'] == 'r' else 2.5, mode='nearest'); h = h + (NH[q['e'][0]] - h[0]) * r + (NH[q['e'][1]] - h[-1]) * r[::-1]; h = lip(h, np.full(n, MAXG[q['art']] * q['st'])); h[1:-1] = nd.gaussian_filter1d(h, 1.2, mode='nearest')[1:-1]; q['H'] = h; end[q['e'][0]].append(h[0]); end[q['e'][1]].append(h[-1])
        NH = np.array([np.mean(a) if a else NH[i] for i, a in enumerate(end)])
    st = collections.defaultdict(list); Yz = round
    for q in E:
        h = np.interp(q['s'], q['t'], q['H']); h[0], h[-1] = NH[q['e'][0]], NH[q['e'][1]]; a = q['a'].copy(); a[:, 2] = np.round(h * 10); q['neu'] = base64.b64encode(np.diff(a, axis=0, prepend=np.zeros((1, 3), int)).astype('<i2').tobytes()).decode()
        g = np.abs(np.diff(h)) / np.maximum(np.diff(q['s']), 1); st[q['art']].append([np.percentile(q['y'] - h, 50), np.abs(q['y'] - h).max(), g.max(), (np.abs(np.diff(q['y'])) / np.maximum(np.diff(q['s']), 1)).max(), np.abs(h - GH(np.interp(q['s'], q['t'], q['X']), np.interp(q['s'], q['t'], q['Z'])))[~np.interp(q['s'], q['t'], q['b'].astype(float)).astype(bool)].max(initial=0), q['b'].sum() * 5])
    for a, l in st.items(): l = np.array(l); print(a, 'Kanten', len(l), 'alt minus neu, Mitte je Kante 5/50/95 %%: %s m, größte %.1f m; steilste Stelle neu %.0f %% (alt %.0f %%), Kanten über 12 %%: %d (alt %d); neben dem Geländeraster höchstens %.1f m (99 %% %.1f); Brücken %.1f km' % (np.percentile(l[:, 0], [5, 50, 95]).round(1), l[:, 1].max(), 100 * l[:, 2].max(), 100 * l[:, 3].max(), (l[:, 2] > .12).sum(), (l[:, 3] > .12).sum(), l[:, 4].max(), np.percentile(l[:, 4], 99), l[:, 5].sum() / 1000))
    k = 0
    for d in (cz, cn):
        for e in d['edges']: assert e[:2] == E[k]['e'][:2] and e[7:9] == E[k]['e'][7:9]; e[5] = E[k]['neu']; k += 1
    nz = len(az['nodes']); cz['nodes'] = [[n[0], n[1], round(float(h), 2)] for n, h in zip(az['nodes'], NH[:nz])]; cn['nodes'] = [[n[0], n[1], round(float(h), 2)] for n, h in zip(an['nodes'], NH[nz:])]
    json.dump(cz, open(ZP, 'w'), separators=(',', ':'), ensure_ascii=False); json.dump(cn, open(os.path.join(OD, 'net.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
    print('Knoten auf Brücken', int(fl.sum()), 'zg_net.json', os.path.getsize(ZP), 'net.json', os.path.getsize(os.path.join(OD, 'net.json')))
if __name__ == '__main__': {'gelaende': gelaende, 'strassen': strassen}[sys.argv[1]](*sys.argv[2:])
