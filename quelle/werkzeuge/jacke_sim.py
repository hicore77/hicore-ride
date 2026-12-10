# 0.189.0 Regenjacke Stoffsimulation, Schritt 2: Stoff über die aufgezeichnete Anzieh-Bewegung simulieren und backen.
# Eigener Löser (positionsbasiert: Kanten, Biegung, Schwerkraft, Fahrtwind mit Flattern, Kollision mit dem Körper, Haltepunkte in den Händen,
# Stück für Stück an die getragene Form gebunden: linker Ärmel, rechter Ärmel, Rücken, Vorderteile, Reißverschluss von unten).
# Aufruf: /tmp/bv/bin/python jacke_sim.py /tmp/jkcap /tmp/jk/mesh.npz /tmp/jk/sim.npz [bis_tt]
import sys, json, numpy as np
from scipy.spatial import cKDTree

cap, meshf, outf = sys.argv[1], sys.argv[2], sys.argv[3]
TT_END = float(sys.argv[4]) if len(sys.argv) > 4 else 12.0
M = np.load(meshf); V0, F = M['V'], M['F']; bT, bary, bodyF = M['bodyTri'], M['bary'], M['bodyF']
H = json.load(open(cap + '/hands.json')); FPS = H['FPS']; hands = H['hands']
R = json.load(open(cap + '/rest.json')); NB = R['n']
raw = np.memmap(cap + '/frames.bin', dtype=np.float32, mode='r'); NFcap = raw.size // (NB * 3)
def body(f): return np.asarray(raw[f * NB * 3:(f + 1) * NB * 3]).reshape(NB, 3).astype(np.float64)

# kleine Inseln weg
par = np.arange(len(V0))
def fr(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for t in F:
    for a, b in ((t[0], t[1]), (t[1], t[2])): par[fr(a)] = fr(b)
roots = np.array([fr(i) for i in range(len(V0))]); main = np.bincount(roots).argmax(); keep = roots == main
idx = -np.ones(len(V0), int); idx[keep] = np.arange(keep.sum())
F = idx[F]; F = F[(F >= 0).all(1)]; V0 = V0[keep]; bT = bT[keep]; bary = bary[keep]; N = len(V0)
print('Jacke', N, 'Punkte', len(F), 'Dreiecke; Aufnahme', NFcap, 'Bilder')

# Kanten + Biegepaare
E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
Eu, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel()
opp = np.concatenate([F[:, 2], F[:, 0], F[:, 1]])
order = np.argsort(inv, kind='stable'); si = inv[order]; so = opp[order]
same = np.where(si[1:] == si[:-1])[0]; Bend = np.stack([so[same], so[same + 1]], 1)
L0 = np.linalg.norm(V0[Eu[:, 0]] - V0[Eu[:, 1]], axis=1); LB = np.linalg.norm(V0[Bend[:, 0]] - V0[Bend[:, 1]], axis=1)
print('Kanten', len(Eu), 'Biegepaare', len(Bend))

def worn(Pb, off=0.016):
    A, B, C = Pb[bT[:, 0]], Pb[bT[:, 1]], Pb[bT[:, 2]]
    n = np.cross(B - A, C - A); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; NRM[0] = n
    return A * bary[:, :1] + B * bary[:, 1:2] + C * bary[:, 2:3] + n * off

# Bereiche (Ruhelage: +x links, +z vorn)
x, y, z = V0[:, 0], V0[:, 1], V0[:, 2]; ax = np.abs(x)
s_arm = np.clip((ax - 0.17) / 0.30, 0, 1); sleeve = ax > 0.19
ytop = y[ax < 0.12].max()
def near(p, r): return np.linalg.norm(V0 - np.array(p), axis=1) < r
colL = near((0.06, 1.53, -0.03), 0.035); colR = near((-0.06, 1.53, -0.03), 0.035)
shL = (~sleeve) & (x > 0.04) & (y > 1.40); shR = (~sleeve) & (x < -0.04) & (y > 1.40)
collarB = (~sleeve) & (y > ytop - 0.07) & (z < 0.0); SNAP = {}; NRM = [None]; Q = ~((sleeve & (x > 0)) | shL); back = (~sleeve) & (z < -0.01); front = (~sleeve) & ~back; zipz = front & (ax < 0.05)
print('Kragen L/R', colL.sum(), colR.sum(), 'Schulter', shL.sum(), shR.sum(), 'Rücken', back.sum(), 'vorn', front.sum(), 'Zip', zipz.sum())

def sst(a, b, t): u = min(1, max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def ramp(val, fill, soft=0.12): return np.clip((fill * (1 + soft) - val) / soft, 0, 1)   # 1 wo val < fill
cL0 = V0[colL].mean(0); cR0 = V0[colR].mean(0)

def schedule(tt, T, hl, hr):
    """Zielpunkt und Bindungsgewicht je Jackenpunkt zur Ablaufzeit tt"""
    g = T.copy(); w = np.zeros(N)
    fL, fR, fB, fF, fZ = sst(4.9, 6.3, tt), sst(8.6, 9.6, tt), sst(9.3, 9.9, tt), sst(9.8, 10.6, tt), sst(10.7, 11.7, tt)
    # Ärmel und Schultern
    m = sleeve & (x > 0); w[m] = np.maximum(w[m], ramp(s_arm[m], fL)); w[shL] = np.maximum(w[shL], fL)
    m = sleeve & (x < 0); w[m] = np.maximum(w[m], ramp(s_arm[m], fR)); w[shR] = np.maximum(w[shR], fR)
    # Rücken von oben, Vorderteile von oben, Reißverschluss von unten
    w[back] = np.maximum(w[back], ramp((ytop - y[back]) / 0.66, fB))
    fo = front & ~zipz; w[fo] = np.maximum(w[fo], ramp((ytop - y[fo]) / 0.66, fF))
    w[zipz] = np.maximum(w[zipz], ramp((y[zipz] - 0.94) / 0.66, fZ) * fF)
    # Halten: linker Kragen bis der Arm hineinfährt, rechter Kragen bis zum Loslassen hinter der Schulter
    offL = (V0[colL] - cL0) * 0.6; offR = (V0[colR] - cR0) * 0.6
    hold = lambda h: h + np.array([0, 0.0, 0.03])
    if tt < 5.6:
        k = sst(4.9, 5.6, tt); g[colL] = (hold(hl) + offL) * (1 - k) + T[colL] * k; w[colL] = 1
    if tt < 6.3:
        g[colR] = hold(hr) + offR; w[colR] = 1
    # Jacke um die linke Seite hinter den Rücken schwingen (der linke Arm steckt schon im Ärmel), dann hängt sie locker hinten und flattert
    if tt >= 6.3 and SNAP.get('S') is not None:
        D = T[Q] + NRM[0][Q] * 0.06
        if tt < 7.7:
            u = sst(6.3, 7.6, tt); S0 = SNAP['S']; mid = (S0 + D) / 2; LS = T[shL].mean(0) + np.array([0.32, -0.12, -0.08]); C = mid + (LS - mid.mean(0))
            g[Q] = (1 - u) ** 2 * S0 + 2 * (1 - u) * u * C + u * u * D; w[Q] = np.maximum(w[Q], 0.55)
        else:
            g[Q] = np.where(w[Q][:, None] > 0, g[Q], D); wq = np.where(sleeve[Q] & (x[Q] < 0), 0.0, 0.06); w[Q] = np.maximum(w[Q], wq)
    # nach dem Loslassen liegt der Kragen hinten am Hals, der Rest hängt hinter dem Rücken und flattert
    kc = sst(7.5, 8.0, tt); w[collarB] = np.maximum(w[collarB], kc)
    if tt >= 11.75: w[:] = 1
    return g, w

frames = [i for i, h in enumerate(hands) if h['tt'] is not None and 3.3 <= h['tt'] <= TT_END and i < NFcap]
fA, fB = frames[0], frames[-1]; print('Bilder', fA, '…', fB)
P0 = body(fA); T0 = worn(P0); hl = np.array(hands[fA]['L']); hr = np.array(hands[fA]['R'])
# Anfang: Jacke hängt gerafft zwischen den Händen (Kragen an den Händen), fällt dann auseinander
cc = (T0[colL].mean(0) + T0[colR].mean(0)) / 2; mid = (hl + hr) / 2 + np.array([0, 0.02, 0.03])
X = cc + (T0 - cc) * np.array([0.8, 0.35, 0.6]); X += mid - cc; Vv = np.zeros_like(X)
GR = np.array([0, -9.81, 0]); WIND = np.array([0, 0, -7.5])   # Fahrtwind in Fahrer-Koordinaten (30 km/h ≈ 8 m/s)
SUB, IT, rng = 12, 3, np.random.default_rng(1)
out = []
def normals(X):
    n = np.zeros_like(X); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    for k in range(3): np.add.at(n, F[:, k], fn)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def solve(X, idxs, L, k):
    a, b = idxs[:, 0], idxs[:, 1]; d = X[b] - X[a]; l = np.linalg.norm(d, axis=1) + 1e-12
    c = ((l - L) / l)[:, None] * d * 0.5 * k; acc = np.zeros_like(X); cnt = np.zeros(len(X))
    np.add.at(acc, a, c); np.add.at(acc, b, -c); np.add.at(cnt, a, 1); np.add.at(cnt, b, 1)
    return X + acc / np.maximum(cnt, 1)[:, None] * 1.6
Pn = body(fA)
for f in range(fA, fB + 1):
    tt0, tt1 = hands[f]['tt'], hands[min(f + 1, fB)]['tt']
    Pa, Pn = Pn, body(min(f + 1, fB)); Ta, Tn = worn(Pa), worn(Pn)
    hla, hlb = np.array(hands[f]['L']), np.array(hands[min(f + 1, fB)]['L']); hra, hrb = np.array(hands[f]['R']), np.array(hands[min(f + 1, fB)]['R'])
    bn = np.zeros_like(Pn); fb = np.cross(Pn[bodyF[:, 1]] - Pn[bodyF[:, 0]], Pn[bodyF[:, 2]] - Pn[bodyF[:, 0]])
    for k in range(3): np.add.at(bn, bodyF[:, k], fb)
    bn /= np.linalg.norm(bn, axis=1, keepdims=True) + 1e-12; tree = cKDTree(Pn)
    dt = 1.0 / FPS / SUB
    for s in range(SUB):
        u = (s + 1) / SUB; tt = tt0 + (tt1 - tt0) * u; T = Ta + (Tn - Ta) * u
        if tt >= 6.3 and 'S' not in SNAP: SNAP['S'] = X[Q].copy()
        g, w = schedule(tt, T, hla + (hlb - hla) * u, hra + (hrb - hra) * u)
        nX = normals(X); rel = Vv - (WIND + rng.normal(0, 1.6, 3))
        aero = -nX * (np.sum(rel * nX, 1, keepdims=True)) * 1.4   # Luft drückt senkrecht auf die Stofffläche → Flattern
        Vv = (Vv + (GR + aero) * dt) * 0.996; Xp = X + Vv * dt
        for it in range(IT):
            Xp = solve(Xp, Eu, L0, 1.0); Xp = solve(Xp, Bend, LB, 0.08)
            Xp = Xp + (g - Xp) * w[:, None]
        # Körper: nicht eindringen (nächster Hautpunkt + Normale)
        dd, ii = tree.query(Xp, distance_upper_bound=0.06); ok = np.isfinite(dd)
        if ok.any():
            j = ii[ok]; pen = np.sum((Xp[ok] - Pn[j]) * bn[j], 1); m = pen < 0.007
            sel = np.where(ok)[0][m]; Xp[sel] += bn[j[m]] * (0.007 - pen[m])[:, None]
        Xp = Xp + (g - Xp) * w[:, None]
        Vv = (Xp - X) / dt; X = Xp
    out.append(X.astype(np.float32).copy())
    if (f - fA) % 30 == 0: print('Bild', f, 'tt %.2f' % tt1, 'gebunden %.2f' % w.mean(), 'max |v| %.1f' % np.abs(Vv).max())
np.savez(outf, X=np.array(out), F=F, f0=fA, V0=V0, tt=np.array([hands[f]['tt'] for f in range(fA, fB + 1)]))
print('gespeichert', outf, len(out), 'Bilder')

# ---- Spieldatei: data/jacke.bin (jedes 2. Bild, int16), Streifen je Punkt, Bezugspunkt Brust je Bild (Fahrer lehnt sich in Kurven / anderer Lenkergriff → Jacke wird mitverschoben)
if len(sys.argv) > 5:
    import struct
    Xo = np.array(out)[::2]; NFo = len(Xo); SC = 1 / 12000.0
    ttv = np.array([hands[f]['tt'] for f in range(fA, fB + 1)])[::2]
    yy, ss = V0[:, 1], s_arm; bk = (V0[:, 2] < -0.02) & ~sleeve
    band = lambda v, a, b: (v >= a) & (v <= b)
    stripe = ((band(yy, 1.29, 1.325) | band(yy, 1.04, 1.056)) & bk) | (sleeve & band(ss, 0.80, 0.825))
    # Bezugspunkt: Körperpunkt in der Brustmitte (Ruhelage x≈0, y≈1.35, vorn)
    Prest = np.array(R['rest']).reshape(-1, 3); ref = int(np.argmin(np.linalg.norm(Prest - np.array([0, 1.30, -0.12]), axis=1)))
    refp = np.array([body(f)[ref] for f in range(fA, fB + 1)])[::2]
    q = np.clip(np.round(Xo / SC), -32767, 32767).astype('<i2')
    with open(sys.argv[5], 'wb') as fo:
        fo.write(struct.pack('<4s6I2f', b'JK01', N, len(F), NFo, ref, 15, fA, SC, 0.0))
        fo.write(F.astype('<u2').tobytes()); fo.write(stripe.astype('u1').tobytes())
        if (N + len(F) * 3 * 2) % 2: pass
        fo.write(ttv.astype('<f4').tobytes()); fo.write(refp.astype('<f4').tobytes()); fo.write(q.tobytes()); fo.write(V0.astype('<f4').tobytes())   # 0.190.0: Ruhelage je Punkt hinten angehängt → Reflexstreifen je Bildpunkt wie an der getragenen Jacke
    import os; print('Spieldatei', sys.argv[5], os.path.getsize(sys.argv[5]) // 1024, 'KB, Bilder', NFo, 'Bezugspunkt', ref)
