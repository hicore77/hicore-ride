# Wege ohne Dauerwellen (0.410.0, Heiko 28.12.2026: „im Wald so wellig auf und bergab … aller gefühlt 10 Meter“). Rechnet einmal am Rechner, wie die 10-m-Geländepunkte
# unter Wegen und Nebenstraßen verschoben werden müssen, damit der Weg ruhig läuft. Das Spiel liest nur das Ergebnis (Modul WGL in src.html).
# Aufruf: python3 wege_glatt.py DUMP.json ../sax/wege_glatt [HUB] [MU] [dgm5.npz] [LA] [../sax/net.json]     DUMP.json aus tests/twegdump_snip.js (mit window.OLD_WGL=1)
#   0.418.0: mit dgm5.npz (amtliches Geländemodell, siehe sax_dgm.py) wird der Weg zusätzlich auf seine echte Höhe gezogen: Kurven im Höhenverlauf bleiben, wo sie echt sind, nur das Zittern des 10-m-Netzes verschwindet.
#   LA = Gewicht der echten Höhe gegen die Ruhe: 0,3 lässt Wellen ab rund 40 m Länge stehen, größer = genauer und unruhiger. HUB darf dann groß sein (Vorgabe 2,5 m), weil das Ziel gemessen ist. Benutzt für 0.418.0: HUB 5, MU 0.01, LA 0.3 und net.json; Ränder der Hauptstraßen kommen aus dem Dump (R)
#   Gesucht ist die Verschiebung mit der kleinsten Krümmung entlang aller Wege (samt Kreuzungen), die kein Geländepunkt um mehr als HUB Meter ändert. Kleine Wellen verschwinden dadurch ganz,
#   echte Hügel und steile Rampen bleiben (höchstens HUB daneben). MU hält das Gelände daneben zusammen: größer = nur kurze Wellen weg.
# Neu laufen lassen, wenn sich Höhenmodell, Wegenetz oder Hauptstraßen der Welt ändern. Danach build_gpu.py, tests/twellen_snip.js, trdx_snip.js, twgnlage_snip.js.
# Format: Graubild AUSGABE.png, ein Bildpunkt je 10-m-Geländepunkt, Wert 128 = unverändert, Schritt 2 cm; AUSGABE.json = [erste Spalte, erste Zeile (je mal 10 m), Schritt in m]
import sys, os, json, base64, time
import numpy as np
from PIL import Image
from collections import defaultdict
from scipy import sparse as sp
from scipy.sparse.linalg import splu
src, out = sys.argv[1], sys.argv[2]; HUB = float(sys.argv[3]) if len(sys.argv) > 3 else 0.7; DGM = sys.argv[5] if len(sys.argv) > 5 else None; LA = float(sys.argv[6]) if len(sys.argv) > 6 else 0.3; MU = float(sys.argv[4]) if len(sys.argv) > 4 else 0.01
d = json.load(open(src)); C = d['C']; t0 = time.time()
b = lambda k, t: np.frombuffer(base64.b64decode(d[k]), t)
P = b('P', np.float32).reshape(-1, 2).astype(float); E = b('E', np.int32).reshape(-1, 4); V = b('V', np.float32).reshape(-1, 4); H = V[:, 2].astype(float); tol = V[:, 3].astype(float) * HUB
VI = V[:, 0].astype(int); VJ = V[:, 1].astype(int); i0, j0 = VI.min(), VJ.min(); W, HH = VI.max() - i0 + 1, VJ.max() - j0 + 1
G = np.full(W * HH, -1); G[(VJ - j0) * W + VI - i0] = np.arange(len(V)); N = len(V); vid = lambda i, j: G[(j - j0) * W + i - i0]
# Punkt -> Dreieck des Geländenetzes (gleiche Teilung wie terrMeshY0)
gx, gz = np.floor(P[:, 0] / C).astype(int), np.floor(P[:, 1] / C).astype(int); u, v = P[:, 0] / C - gx, P[:, 1] / C - gz; lo = u + v <= 1
I = np.where(lo[:, None], np.stack([vid(gx, gz), vid(gx + 1, gz), vid(gx, gz + 1)], 1), np.stack([vid(gx + 1, gz + 1), vid(gx, gz + 1), vid(gx + 1, gz)], 1))
B = np.where(lo[:, None], np.stack([1 - u - v, u, v], 1), np.stack([u + v - 1, 1 - u, 1 - v], 1)); assert (I >= 0).all()
M = sp.csr_matrix((B.ravel(), (np.repeat(np.arange(len(P)), 3), I.ravel())), shape=(len(P), N))
# Krümmungszeilen: innen Punkte im Abstand 5 m, am Knoten über alle halbwegs geraden Paare hinweg. Einheit: Höhe der zweiten Differenz bei 5 m
R, Cc, A, r = [], [], [], 0
def row(p, q, s, a, c):   # q Mitte, p/s Nachbarn im Abstand a/c
    global r
    k = 2 * 25 / (a + c); R.extend((r, r, r)); Cc.extend((p, q, s)); A.extend((k / a, -k / a - k / c, k / c)); r += 1
arm = defaultdict(list)
for a, bb, o, n in E:
    st = float(np.hypot(*(P[o + 1] - P[o]))) or 0.1; k = 2 if n > 4 else 1
    for i in range(k, n - k): row(o + i - k, o + i, o + i + k, st * k, st * k)
    k = min(2, n - 1)
    for nd, m, q in ((a, o, o + k), (bb, o + n - 1, o + n - 1 - k)): arm[nd].append((m, q, P[q] - P[m], max(0.5, st * k)))
for nd, L in arm.items():
    for x in range(len(L)):
        for y in range(x):
            (m, p, dp, a), (_, q, dq, c) = L[x], L[y]
            if dp @ dq < -0.35 * np.hypot(*dp) * np.hypot(*dq): row(p, m, q, a, c)
K = sp.csr_matrix((A, (R, Cc)), shape=(r, len(P))) @ M
# Zusammenhalt der Verschiebung im Netz (außerhalb der Liste = 0)
e = []; own = np.arange(N)
for di, dj in ((1, 0), (0, 1), (1, -1)):
    for s in (1, -1):
        ii, jj = VI + s * di, VJ + s * dj; ok = (ii >= i0) & (ii < i0 + W) & (jj >= j0) & (jj < j0 + HH); nb = np.full(N, -1); nb[ok] = vid(ii[ok], jj[ok]); e.append((nb, s))
Lp = sp.lil_matrix((N, N)); dg = np.zeros(N); rr, cc = [], []
for nb, s in e: dg += 1; m = nb >= 0; rr.append(own[m]); cc.append(nb[m])
Lp = sp.diags(dg) - sp.csr_matrix((np.ones(sum(map(len, rr))), (np.concatenate(rr), np.concatenate(cc))), shape=(N, N))
S = (K.T @ K + MU * Lp).tocsc(); g = -(K.T @ (K @ H)); SCHRITT = 0.02
if DGM:   # echte Höhe der Wegmitte (5-m-Raster, dm über NN, Nullhöhe des Spiels 300 m); Brücken und Lücken im Laserscan (mehr als 4 m daneben) zählen nicht
    from scipy import ndimage as nd
    h5 = np.load(DGM)['h'].astype(float) / 10; ko = [(P[:, 1] + 4000) / 5, (P[:, 0] + 9000) / 5]; Y = nd.map_coordinates(h5, ko, order=1, cval=-3276.8) - 300; r0 = Y - M @ H
    gut = (Y > -250) & (np.abs(r0) < 4.0)
    if len(sys.argv) > 7:   # neben Hauptstraßen (bis 45 m) zieht das Spiel das Gelände auf Straßenhöhe: dort liegen Seitenstraßen bis 7 m neben der echten Höhe, auch das zählt
        from scipy.spatial import cKDTree
        q = []
        for x in json.load(open(sys.argv[7]))['edges']: a = np.frombuffer(base64.b64decode(x[5]), '<i2').reshape(-1, 3).astype(int).cumsum(0); q.append(np.stack([(a[:, 0] + x[7]) / 4, (a[:, 1] + x[8]) / 4], 1))
        gut |= (Y > -250) & (np.abs(r0) < 8.0) & (cKDTree(np.concatenate(q)).query(P)[0] < 45)
    WM = sp.diags(np.where(gut, LA, 0.0)); S = (S + M.T @ WM @ M).tocsc(); g = g + M.T @ (WM @ np.where(gut, r0, 0)); SCHRITT = max(0.02, HUB / 125)
    print('Echte Höhe: Spiel minus DGM 1/5/50/95/99 %% vorher %s m, gültig %.1f %%' % (np.percentile(-r0[gut], [1, 5, 50, 95, 99]).round(2), 100 * gut.mean()))
free = tol > 1e-4; F = np.where(free)[0]; S = S[F][:, F]; g = g[F]; t = tol[F]
rho = 0.3; LU = splu((S + rho * sp.identity(len(F), format='csc')).tocsc(), permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True), diag_pivot_thresh=0.0); print('zerlegt', round(time.time() - t0, 1), 's, frei', len(F))
def loesen(ob, laut):   # kleinste Krümmung mit Grenzen -t … ob je Geländepunkt (ADMM)
    z = np.zeros(len(F)); y = np.zeros(len(F))
    for it in range(300):
        x = LU.solve(g + rho * (z - y)); z0 = z; z = np.clip(x + y, -t, ob); y = y + x - z
    if laut: print('Abweichung cm', round(100 * np.abs(x - z).max(), 2), 'Schritt', round(100 * np.abs(z - z0).max(), 2))
    return z
z = loesen(t, True)
D = np.zeros(N); D[F] = z
if 'R' in d:   # Straßenränder (x, z, höchste erlaubte Geländehöhe): kein angehobener Punkt daneben darf das Gelände auf die Hauptstraße ragen lassen
    Q = b('R', np.float32).reshape(-1, 3).astype(float); gx, gz = np.floor(Q[:, 0] / C).astype(int), np.floor(Q[:, 1] / C).astype(int); ok = (gx >= i0) & (gz >= j0) & (gx + 1 < i0 + W) & (gz + 1 < j0 + HH); Q, gx, gz = Q[ok], gx[ok], gz[ok]
    u, v = Q[:, 0] / C - gx, Q[:, 1] / C - gz; lo = (u + v <= 1)[:, None]; I = np.where(lo, np.stack([vid(gx, gz), vid(gx + 1, gz), vid(gx, gz + 1)], 1), np.stack([vid(gx + 1, gz + 1), vid(gx, gz + 1), vid(gx + 1, gz)], 1))
    B = np.where(lo, np.stack([1 - u - v, u, v], 1), np.stack([u + v - 1, 1 - u, 1 - v], 1)); ok = (I >= 0).all(1); Q, I, B = Q[ok], I[ok], B[ok]; D0 = D.copy()
    def senken(D):
        for it in range(60):
            h = (B * (H + D)[I]).sum(1); up = np.maximum(D[I], 0); s0 = (B * up).sum(1); zu = np.minimum(h - Q[:, 2], s0); m = (zu > 0.01) & (s0 > 0.01)
            if not m.any(): break
            f = np.ones(N); np.minimum.at(f, I[m].ravel(), np.repeat(1 - zu[m] / s0[m], 3)); D = np.where(D > 0, D * f, D)
        return D
    for rd in range(4):   # gesenkte Punkte bekommen ihre neue Höhe als Obergrenze, dann neu rechnen: der Weg gleicht die fehlende Höhe auf seiner ganzen Länge aus statt mit einem Knick
        D1 = senken(D); ob = np.where((D - D1)[F] > 0.02, D1[F], t if rd == 0 else ob); D = np.zeros(N); D[F] = loesen(ob, False)
    D = senken(D)
    print('Straßenränder: %d Geländepunkte gesenkt, höchstens %.1f m' % ((D0 - D > 0.02).sum(), (D0 - D).max()))
q = np.clip(np.round(D / SCHRITT), -127, 127) * SCHRITT * 100; m0, m1 = M @ H, M @ (H + q / 100)
if DGM: print('nachher %s m' % np.percentile((m1 - Y)[gut], [1, 5, 50, 95, 99]).round(2))
print('Verschiebung cm 50/90/99/max', np.percentile(np.abs(q[free]), [50, 90, 99, 100]), 'am Anschlag %.1f %%' % (100 * (np.abs(D[F]) > 0.98 * t).mean()), '| Krümmung', round(float(np.sqrt(np.mean((K @ H) ** 2))) * 100, 2), '->', round(float(np.sqrt(np.mean((K @ (H + q / 100)) ** 2))) * 100, 2), 'cm')
full = np.zeros(W * HH, np.int16); full[(VJ - j0) * W + VI - i0] = np.round(q / 100 / SCHRITT)
Image.fromarray((full + 128).astype(np.uint8).reshape(HH, W), 'L').save(out + '.png', optimize=True); json.dump([int(i0), int(j0), SCHRITT], open(out + '.json', 'w'))
print('Datei', os.path.getsize(out + '.png'), 'Bytes', W, 'x', HH, round(time.time() - t0, 1), 's')
