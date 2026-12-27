# Regenjacke Stoffsimulation, Schritt 3 (0.353.0 neu): Stoff über die aufgezeichnete Bewegung (tests/tjkcap.js) rechnen und backen, je ein Lauf für Anziehen (an) und Ausziehen (aus).
# Löser: positionsbasiert (Kanten, Biegung, Selbstkollision, Körperkollision mit Reibung, Schwerkraft, Fahrtwind mit Böen und Windschatten hinter dem Rücken), numba.
# Was die Jacke führt (Raten in 1/s, 0 = frei fallend, HART = fest):
#   Ärmel gleiten am Arm entlang: dA/dC = wie weit Armloch/Bündchen Richtung Fingerspitze verschoben sind (0 = angezogen, 0,65 = Arm draußen)
#   Hände halten Stoffstellen (Kragen, Revers, Saum, Bündchen), Rumpfteile werden bereichsweise angelegt oder gelöst, Reißverschluss folgt der rechten Hand
#   Knäuel: Stoff wird in eine schrumpfende Kugel an den Händen gedrückt
#   Trikottasche (0.359.0): Knäuel wird durch die Öffnung geschoben und zwischen Haut und Taschenstoff flach gedrückt (Netz der Tasche je Bild aus tjkcap.js, Feld ta)
#   Zweiter Ärmel (0.359.0): Armloch wartet hinter dem Rücken, der Arm fährt hinein, der Ärmel rutscht nach JK2.AN.S den Arm hoch (Feld sl)
# Aufruf: /tmp/bv/bin/python jacke_sim.py an|aus /tmp/jkcap /tmp/jk/mesh.npz /tmp/jk/an.npz [../rtex/jacke_an.bin]
import sys, json, time, numpy as np
from numba import njit
from scipy.spatial import cKDTree

ID, cap, meshf, outf = sys.argv[1:5]; AN = ID == 'an'
R = json.load(open(cap + '/rest.json')); D = json.load(open(cap + '/' + ID + '.json')); FR = D['fr']; NF = D['NF']; FPS = D['FPS']
B = R['bones']; J0 = np.array(R['joints']); ji = {n: i for i, n in enumerate(B)}
Prest = np.array(R['rest']).reshape(-1, 3); SI = np.array(R['si'], int).reshape(-1, 4); SW = np.array(R['sw']).reshape(-1, 4); SW /= SW.sum(1, keepdims=True); BF = np.array(R['idx']).reshape(-1, 3)
MA = np.array([f['m'] for f in FR]).reshape(NF, -1, 4, 4).transpose(0, 1, 3, 2)   # Bild × Knochen × 4 × 4
Ph = np.concatenate([Prest, np.ones((len(Prest), 1))], 1)
def body(f):
    q = np.zeros_like(Prest)
    for k in range(4): q += np.einsum('nij,nj->ni', MA[f][SI[:, k], :3], Ph) * SW[:, k:k + 1]
    return q
hand_b = {ji['LeftHand'], ji['RightHand']}
colv = np.unique(np.round(Prest, 5), axis=0, return_index=True)[1]; colv = colv[~np.isin(SI[colv, 0], list(hand_b))]   # Kollisionspunkte (ohne Nahtdoppel, ohne ausgeblendete Hände)
key = np.round(Prest * 1e5).astype(np.int64); _, ci, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); canon = ci[inv.ravel()]; BFc = canon[BF]
def bnorm(P):
    n = np.zeros_like(P); fn = np.cross(P[BFc[:, 1]] - P[BFc[:, 0]], P[BFc[:, 2]] - P[BFc[:, 0]])
    for k in range(3): np.add.at(n, BFc[:, k], fn)
    return n[canon] / (np.linalg.norm(n[canon], axis=1, keepdims=True) + 1e-12)

# ---- Jacke
M = np.load(meshf); be, F = np.unique(M['F'].astype(np.int64), return_inverse=True); F = F.reshape(-1, 3); V0, bT, bary = M['V'][be], M['bodyTri'][be], M['bary'][be]; N = len(V0)   # nur Punkte, die zu einem Dreieck gehören (lose Punkte fielen sonst ins Bodenlose)
E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); Eu, iv = np.unique(E, axis=0, return_inverse=True); iv = iv.ravel()
opp = np.concatenate([F[:, 2], F[:, 0], F[:, 1]]); od = np.argsort(iv, kind='stable'); same = np.where(iv[od][1:] == iv[od][:-1])[0]; Bend = np.stack([opp[od][same], opp[od][same + 1]], 1)
WEIT = 1.06   # Schnitt etwas weiter als der Körper
FS = abs(np.linalg.det(MA[0, ji['Hips'], :3, :3])) ** (1 / 3)   # Maßstab der Figur (Radfahrerin 0,965)
L0 = np.linalg.norm(V0[Eu[:, 0]] - V0[Eu[:, 1]], axis=1) * WEIT * FS; LB = np.linalg.norm(V0[Bend[:, 0]] - V0[Bend[:, 1]], axis=1) * WEIT * FS
x, y, z = V0.T; ax = np.abs(x)
domw = np.zeros((N, len(B)))
for c in range(3):
    for k in range(4): np.add.at(domw, (np.arange(N), SI[bT[:, c], k]), SW[bT[:, c], k] * bary[:, c])
armw = {1: domw[:, [ji['LeftArm'], ji['LeftForeArm'], ji['LeftHand']]].sum(1), -1: domw[:, [ji['RightArm'], ji['RightForeArm'], ji['RightHand']]].sum(1)}
ARM = {}
for sd, nm in ((1, 'Left'), (-1, 'Right')):
    a, b, c = J0[ji[nm + 'Arm']], J0[ji[nm + 'ForeArm']], J0[ji[nm + 'Hand']]; u1 = (b - a); l1 = np.linalg.norm(u1); u1 /= l1; u2 = (c - b); l2 = np.linalg.norm(u2); u2 /= l2
    t1 = (V0 - a) @ u1; t2 = (V0 - b) @ u2; d1 = np.linalg.norm(V0 - a - np.clip(t1, 0, l1)[:, None] * u1, axis=1); d2 = np.linalg.norm(V0 - b - np.clip(t2, 0, None)[:, None] * u2, axis=1)
    up = d1 <= d2; s = np.where(up, np.clip(t1, -0.05, l1), l1 + np.clip(t2, 0, None)); mid = np.where(up[:, None], a + np.clip(t1, -0.05, l1)[:, None] * u1, b + np.clip(t2, 0, None)[:, None] * u2)
    slv = (armw[sd] > 0.5) & (x * sd > 0.14); ARM[sd] = dict(a=a, b=b, u1=u1, u2=u2, l1=l1, L=l1 + l2, s=s, off=V0 - mid, slv=slv, Ls=s[slv].max(), i1=ji[nm + 'Arm'], i2=ji[nm + 'ForeArm'])
sleeve = ARM[1]['slv'] | ARM[-1]['slv']; ytop = y[ax < 0.12].max()
shL = ~sleeve & (x > 0.06) & (y > 1.36); shR = ~sleeve & (x < -0.06) & (y > 1.36); back = ~sleeve & (z < -0.035); front = ~sleeve & ~back; collar = ~sleeve & (y > ytop - 0.09)
def patch(p, r): d = np.linalg.norm(V0 - np.array(p), axis=1); m = d < r; return m if m.sum() > 3 else d <= np.sort(d)[5]
PT = dict(colL=patch((0.055, 1.50, 0.0), 0.04), colR=patch((-0.055, 1.50, 0.0), 0.04), lapL=patch((0.02, 1.36, 0.10), 0.045), lapR=patch((-0.02, 1.36, 0.10), 0.045), hemL=patch((0.02, 0.99, 0.12), 0.04), hemR=patch((-0.02, 0.99, 0.12), 0.04),
          cuffR=ARM[-1]['slv'] & (ARM[-1]['s'] > ARM[-1]['Ls'] - 0.035), cuffL=ARM[1]['slv'] & (ARM[1]['s'] > ARM[1]['Ls'] - 0.035), schL=patch((0.13, 1.47, -0.05), 0.045), schR=patch((-0.13, 1.47, -0.05), 0.045), mitL=patch((0.02, 1.15, 0.11), 0.045))
print(ID, 'Maßstab %.3f' % FS, 'Punkte', N, 'Dreiecke', len(F), 'Ärmel', ARM[1]['slv'].sum(), ARM[-1]['slv'].sum(), 'Armlänge', round(ARM[1]['L'], 3), 'Ärmellänge', round(ARM[1]['Ls'], 3), {k: int(v.sum()) for k, v in PT.items()})

def sst(a, b, t): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def pw(t, *k):   # stückweise glatt: (Zeit, Wert), …
    if t <= k[0][0]: return k[0][1]
    for (a, va), (b, vb) in zip(k, k[1:]):
        if t < b: return va + (vb - va) * sst(a, b, t)
    return k[-1][1]
HART = 3000.0

def worn(P, NR, off):
    A, Bb, C = P[bT[:, 0]], P[bT[:, 1]], P[bT[:, 2]]; n = NR[bT[:, 0]] * bary[:, :1] + NR[bT[:, 1]] * bary[:, 1:2] + NR[bT[:, 2]] * bary[:, 2:3]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return A * bary[:, :1] + Bb * bary[:, 1:2] + C * bary[:, 2:3] + n * off, n
def armpose(f, sd, dA, dC, gr=0.10):
    """Ärmelpunkte am Arm verschoben: Ziel und Anteil am Arm (0 hinter den Fingerspitzen)"""
    A = ARM[sd]; m = A['slv']; s = np.clip(A['s'][m], 0, None); q = s / A['Ls']; s2 = s + dA * (1 - q) + dC * q; of = A['off'][m].copy(); r = np.linalg.norm(of, axis=1, keepdims=True)
    hd = np.clip((s2 - A['L'] + 0.05) / 0.06, 0, 1)[:, None]; rz = np.maximum(r * (1.12 if dA > 0.01 else 1.0), hd * 0.056); of *= rz / np.maximum(r, 1e-6)
    p1 = A['a'] + s2[:, None] * A['u1'] + of; p2 = A['b'] + (s2 - A['l1'])[:, None] * A['u2'] + of; w = np.clip((s2 - A['l1']) / 0.08 + 0.5, 0, 1); w = (w * w * (3 - 2 * w))[:, None]
    M1, M2 = MA[f][A['i1']], MA[f][A['i2']]; q1 = p1 @ M1[:3, :3].T + M1[:3, 3]; q2 = p2 @ M2[:3, :3].T + M2[:3, 3]
    return q1 * (1 - w) + q2 * w, np.clip((A['L'] + gr - s2) / 0.05, 0, 1)

@njit(cache=True, fastmath=True)
def edges(X, I, L, k, lo):
    for e in range(len(I)):
        a, b = I[e, 0], I[e, 1]; dx = X[b, 0] - X[a, 0]; dy = X[b, 1] - X[a, 1]; dz = X[b, 2] - X[a, 2]; l = (dx * dx + dy * dy + dz * dz) ** 0.5 + 1e-9
        kk = k if l > L[e] else k * lo; c = (l - L[e]) / l * 0.5 * kk; X[a, 0] += c * dx; X[a, 1] += c * dy; X[a, 2] += c * dz; X[b, 0] -= c * dx; X[b, 1] -= c * dy; X[b, 2] -= c * dz
@njit(cache=True, fastmath=True)
def selfcol(X, V, h, k):
    n = len(X); H = 8191; head = -np.ones(H, np.int64); nxt = -np.ones(n, np.int64); C = np.floor(X / h).astype(np.int64)
    for i in range(n):
        q = (C[i, 0] * 73856093 ^ C[i, 1] * 19349663 ^ C[i, 2] * 83492791) % H; nxt[i] = head[q]; head[q] = i
    for i in range(n):
        for a in range(-1, 2):
            for b in range(-1, 2):
                for c in range(-1, 2):
                    j = head[((C[i, 0] + a) * 73856093 ^ (C[i, 1] + b) * 19349663 ^ (C[i, 2] + c) * 83492791) % H]
                    while j >= 0:
                        if j > i:
                            dx = X[j, 0] - X[i, 0]; dy = X[j, 1] - X[i, 1]; dz = X[j, 2] - X[i, 2]; d2 = dx * dx + dy * dy + dz * dz
                            if d2 < h * h and d2 > 1e-14:
                                r2 = (V[j, 0] - V[i, 0]) ** 2 + (V[j, 1] - V[i, 1]) ** 2 + (V[j, 2] - V[i, 2]) ** 2
                                if r2 > 4 * h * h:
                                    d = d2 ** 0.5; m = (h - d) / d * 0.5 * k; X[i, 0] -= m * dx; X[i, 1] -= m * dy; X[i, 2] -= m * dz; X[j, 0] += m * dx; X[j, 1] += m * dy; X[j, 2] += m * dz
                        j = nxt[j]
def vnorm(X):
    n = np.zeros_like(X); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    for k in range(3): n[:, 0] += np.bincount(F[:, k], fn[:, 0], N); n[:, 1] += np.bincount(F[:, k], fn[:, 1], N); n[:, 2] += np.bincount(F[:, k], fn[:, 2], N)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
rng = np.random.default_rng(3)
knit = 0.62 + 0.38 * (0.5 + 0.5 * np.sin(x * 41 + y * 23 + 1.3) * np.sin(y * 37 - z * 29 + 0.7) * np.sin(z * 47 + x * 17))   # Knäuel unregelmäßig statt Kugel

# ---- Ablaufplan: Ziel g, Rate r je Punkt; Knäuel (Mitte, Radius); Wandstärke der getragenen Jacke
OV = np.array([0.062, 0.078, 0.013])   # Halbmaße des Bündels in der Tasche: quer, hoch, dick
def hinein(k, H, c0):   # k 0 = in der Hand, 1 = unten in der mittleren Tasche; dazwischen über die Öffnung und von oben hinein, dabei flach gedrückt
    o, a, n = H['or'], H['oa'], H['on']; ob, un = o + a * 0.055 + n * 0.030, o - a * 0.070 + n * 0.004; k1, k2 = sst(0.0, 0.35, k), sst(0.3, 1.0, k); c = c0 * (1 - k1) + (ob * (1 - k2) + un * k2) * k1; w = sst(0.15, 0.6, k)
    return c, (np.stack([np.cross(a, n), a, n]), 1 - w + w * OV / 0.075)
def plan(t, f, W, WN, H, Cc):
    g = W.copy(); r = np.zeros(N); kug = None
    def halt(p, h, a, b, an=0.35, weich=0.6):   # Hand h hält Stelle p von a bis b, vorher zieht der Stoff heran
        k = sst(a - an, a, t) * (1 - sst(b, b + 0.08, t))
        if k <= 0: return
        m = PT[p]; c = H[h]; g[m] = c + (W[m] - W[m].mean(0)) * weich if t < 0 else c + (V0[m] - V0[m].mean(0)) * weich; r[m] = np.maximum(r[m], HART * k ** 3)
    def fest(m, k, rate=60.0):   # Bereich an den Körper legen (k 0..1)
        k = np.asarray(k) * np.ones(m.sum()); rr = np.where(k >= 0.999, HART, rate * k ** 2); q = rr > r[m]; i = np.where(m)[0][q]; r[i] = rr[q]; g[i] = W[i]
    def aermel(sd, dA, dC, rate, gr=0.10):
        A = ARM[sd]; p, a = armpose(f, sd, dA, dC, gr); i = np.where(A['slv'])[0]; k0 = 1 - sst(0.0, 0.05, max(dA, dC)); g[i] = p * (1 - k0) + W[i] * k0; rr = np.where(k0 > 0.99, HART, rate) * a; r[i] = np.maximum(r[i], rr)
    top = (ytop - y) / 0.62
    if AN:
        if t < 5.0:
            c, ell = hinein(1 - sst(2.25, 2.62, t), H, H['R'] + np.array([0, -0.015, 0.01])); c = c * (1 - 0.5 * sst(3.6, 4.0, t)) + (H['L'] + np.array([0, -0.015, 0.01])) * 0.5 * sst(3.6, 4.0, t); kug = (c, pw(t, (2.2, 0.075), (2.6, 0.085), (4.2, 0.095), (4.5, 0.2), (4.95, 0.9)), ell)
        halt('colL', 'L', 4.5, 6.3); halt('colR', 'R', 4.5, 8.3)
        nach = sst(11.0, 11.9, t) * (1 - sst(12.8, 13.5, t))   # der rechte Arm sucht hinten den Ärmel: die Jacke gibt links nach und rutscht ein Stück von der Schulter
        if t > 6.7: aermel(1, pw(t, (6.7, 0.64), (8.1, 0.0)) + 0.07 * nach, pw(t, (6.7, 0.64), (8.2, 0.0)) + 0.05 * nach, 45)
        fest(shL, sst(7.7, 8.3, t) * (1 - 0.8 * nach))
        frei = ~(ARM[1]['slv'] | shL) & (r < HART * 0.5)
        if 8.2 < t < 13.8:   # Tür-Schwung um die linke Schulter: vorn → außen → hinter den Rücken, danach locker hinter dem Rücken im Wind
            ps = np.radians(pw(t, (8.2, -265), (9.6, -35), (10.5, 0))); pv = H['SL'] + np.array([0.02, 0, 0]); rs = np.clip((0.18 - x) / 0.36, 0, 1)   # 0 linke Schulter … 1 rechte Schulter
            hae = 1 - sst(9.9, 10.8, t) * 0.75; d2 = W - pv + WN * (0.03 + 0.05 * rs * hae)[:, None] + np.stack([0 * x, -0.13 * rs * hae, -0.05 * rs * hae], 1)   # solange die rechte Schulter frei ist, hängt die rechte Hälfte tiefer und weiter hinten
            tg = pv + np.stack([d2[:, 0] * np.cos(ps) + d2[:, 2] * np.sin(ps), d2[:, 1], -d2[:, 0] * np.sin(ps) + d2[:, 2] * np.cos(ps)], 1); rt = pw(t, (8.2, 0), (8.6, 7), (9.5, 6), (10.2, 1.6), (11.0, 1.6), (11.5, 0.7), (13.3, 0.7), (13.8, 0)); oben = 0.12 + 0.88 * np.clip((0.42 - top) / 0.3, 0, 1)   # geführt wird vor allem der obere Rücken, der Rest hängt und weht
            m = frei & ~(ARM[-1]['slv']); g[m] = tg[m]; r[m] = np.maximum(r[m], (rt * oben)[m]); m = frei & ARM[-1]['slv']; g[m] = tg[m]; r[m] = np.maximum(r[m], rt * (0.12 if t < 9.6 else 0.0))
        halt('colR', 'R', 9.8, 10.7, 0.3)
        kb = collar & back; fest(kb, np.clip((x[kb] + 0.14) / 0.28 + sst(9.3, 10.6, t) * 1.4 - 1.0 + 0.4 * sst(10.4, 10.7, t) - 1.5 * sst(10.9, 11.6, t) * (1 - sst(12.9, 13.6, t)), 0, 1))   # rechts gibt der Kragen nach, solange die Jacke schräg hinter dem Rücken hängt
        halt('mitL', 'L', 9.3, 13.85, 0.5)
        A = ARM[-1]
        if 11.1 < t < 12.35:   # Armloch wartet dort, wo die Hand gleich ankommt: hinter der rechten Hüfte, offen nach oben
            p, a = armpose(int(12.35 * FPS), -1, 0.58, 0.58); i = np.where(A['slv'] & (A['s'] < 0.09))[0]; q = A['s'][A['slv']] < 0.09; g[i] = p[q]; r[i] = np.maximum(r[i], 22.0 * sst(11.1, 11.8, t))
        if t > 12.1: aermel(-1, H['sl'][0], H['sl'][1], 60 * sst(12.1, 12.3, t), 0.17)
        fest(shR, sst(13.2, 13.9, t)); fest(back, np.clip(sst(13.6, 15.0, t) * 2.0 - top[back], 0, 1))
        halt('lapL', 'L', 14.45, 15.05); halt('lapR', 'R', 14.45, 15.05); halt('hemL', 'L', 15.35, 17.35); halt('hemR', 'R', 15.35, 16.1)
        yz = 0.95 + (y[front].max() - 0.95) * pw(t, (16.1, 0.0), (17.4, 1.0)) if t < 17.4 else 9
        seite = np.clip((ax[front] - 0.05) / 0.06, 0, 1); k = sst(14.85, 15.55, t) * seite; k = np.where(y[front] < yz, np.maximum(k, sst(15.75, 16.1, t)), k * (0.55 + 0.45 * seite)); fest(front, np.where(t > 17.45, 1.0, k), 90)
        off = pw(t, (13.9, 0.02), (17.45, 0.014), (18.45, 0.004))
        if t >= 17.45: r[:] = HART
    else:
        off = pw(t, (0.7, 0.004), (1.6, 0.012), (3.0, 0.016))
        yz = 0.93 + (y[front].max() + 0.02 - 0.93) * (1 - pw(t, (1.6, 0.0), (2.8, 1.0)))
        if t < 1.6: r[:] = HART
        else:
            un = np.clip((y[front] - yz) / 0.10, 0, 1); auf = np.clip(un * (1 + 1.5 * sst(2.4, 3.4, t)) - np.clip((ax[front] - 0.02) / 0.13, 0, 1) * (1 - sst(3.0, 3.7, t)), 0, 1); fest(front, (1 - auf) * (1 - sst(3.6, 4.1, t)), 90)
            fest(back, np.clip(1.6 * (1 - sst(3.9, 4.6, t)) - 0.6 * (1 - top[back]), 0, 1)); fest(shL | shR | (collar & back), 1 - sst(3.95, 4.35, t))
        halt('lapL', 'L', 3.6, 4.95); halt('lapR', 'R', 3.6, 4.95)
        if t < 10.6:
            dA = pw(t, (3.95, 0.0), (5.2, 0.24), (6.2, 0.27), (9.4, 0.27), (10.4, 0.72)); dC = pw(t, (4.6, 0.0), (6.2, 0.02), (9.4, 0.04), (10.2, 0.72)); aermel(1, dA, dC, 60)
        if t < 7.8:
            dA = pw(t, (3.95, 0.0), (5.2, 0.24), (6.5, 0.27), (7.6, 0.72)); dC = pw(t, (4.6, 0.0), (6.2, 0.02), (6.5, 0.03), (7.3, 0.72)); aermel(-1, dA, dC, 60)
        halt('cuffR', 'L', 6.5, 7.75, 0.25, 0.8)
        if 7.4 < t < 9.3:   # Jacke hängt am linken Arm und weht nach hinten, soll nicht vor den Bauch geraten
            pass
        halt('schL', 'R', 9.3, 13.4, 0.35); halt('schR', 'L', 10.85, 11.0, 0.35)
        if t > 11.0:
            c = (H['R'] * 0.5 + np.array([H['R'][0] + 0.09, H['R'][1] - 0.01, H['R'][2]]) * 0.5) + np.array([0, -0.05, 0.0]); k = sst(13.4, 13.9, t); c = c * (1 - k) + (H['R'] + np.array([0.03 * (1 - sst(14.0, 14.4, t)), -0.02, 0.01])) * k; c, ell = hinein(sst(15.3, 16.0, t), H, c)
            kug = (c, pw(t, (11.2, 0.85), (11.85, 0.42), (12.2, 0.40), (12.65, 0.24), (13.0, 0.23), (13.45, 0.135), (14.0, 0.092), (15.3, 0.085), (15.9, 0.075)), ell)
    return g, r, kug, off

# ---- Lauf
t0, t1 = (2.2, 18.55) if AN else (0.7, 16.3); fA, fB = int(round(t0 * FPS)), int(round(t1 * FPS)); SUB, IT = 14, 5
def H_(f):
    q = FR[f]; C, d, n = np.array(q['C']), np.array(q['d']), np.array(q['n']); h = {}
    for s in 'LR': h[s] = np.array(q[s]['c']) if q[s] else np.array(q['w' + s])
    for a, b in (('or', 'p'), ('oa', 'a'), ('on', 'n')): h[a] = np.array(q['or'][b])
    h['sl'] = np.array(q.get('sl', [0, 0])); P = MA[f][ARM[1]['i1']]; h['SL'] = P[:3, :3] @ ARM[1]['a'] + P[:3, 3]; return h
P1 = body(fA); N1 = bnorm(P1); W1, WN1 = worn(P1, N1, 0.012); H1 = H_(fA); X = W1.copy(); V = np.zeros_like(X); gust = np.zeros(3); out = []; tst = time.time()
def innen(X, H, ta, bt, Pb, NB_):   # in der Tasche: Stoff unterhalb der Öffnung zwischen Haut und Taschenstoff halten
    o, a, n = H['or'], H['oa'], H['on']; q = X - o; u, v, w = q @ np.cross(a, n), q @ a, q @ n; m = np.where((v < 0.004) & (v > -0.2) & (np.abs(u) < 0.09))[0]
    if len(m) == 0: return X
    X = X.copy(); dd, ii = bt.query(X[m]); pe = np.sum((X[m] - Pb[ii]) * NB_[ii], 1); X[m] += NB_[ii] * np.maximum(0, 0.0015 - pe)[:, None]
    if ta is not None:
        T = ta - o; tu, tv, tw = T @ np.cross(a, n), T @ a, T @ n; k = cKDTree(np.stack([tu, tv], 1)); q = X[m] - o; d3, i3 = k.query(np.stack([q @ np.cross(a, n), q @ a], 1), k=4); g = 1 / (d3 + 1e-4); lim = (tw[i3] * g).sum(1) / g.sum(1) - 0.0025; X[m] -= n * np.maximum(0, q @ n - lim)[:, None]
    return X
def lauf(X, V, gfun, n, dt, wind, tree, Pb, NB_, Vb, tas=None):
    global gust
    for s in range(n):
        g, r, kug, u = gfun((s + 1) / n); nX = vnorm(X); gust = gust * np.exp(-dt / 0.22) + rng.normal(0, 1, 3) * np.array([1.5, 0.9, 1.6]) * (2 * dt / 0.22) ** 0.5
        wf = np.array([0, 0, -7.0]) + gust; ph = u * 9.0; loc = np.stack([np.sin(X[:, 2] * 14 + ph * 2.1), 0.6 * np.sin(X[:, 0] * 11 + X[:, 2] * 9 + ph * 1.7), 0 * X[:, 0]], 1) * 1.3
        sch = np.where((X[:, 2] < -0.30) & (np.abs(X[:, 0]) < 0.22), 0.45, 1.0) * np.where((X[:, 2] > -0.05) & (np.abs(X[:, 0]) < 0.2), 0.55, 1.0)   # Windschatten hinter dem Rücken, Stau vor der Brust
        rel = (wf + loc) * sch[:, None] * wind - V; vn = np.sum(rel * nX, 1, keepdims=True); a = nX * np.clip(vn * np.abs(vn) * 0.34 + vn * 0.8, -45, 45); a[:, 1] -= 9.81
        V = (V + a * dt) * (1 - 0.9 * dt); X0 = X.copy(); X = X + V * dt; w = 1 - np.exp(-r * dt); wi = 1 - (1 - np.minimum(w, 0.9999)) ** (1 / IT)
        for it in range(IT):
            edges(X, Eu, L0, 1.0, 0.75); edges(X, Bend, LB, 0.14, 0.6); q = (g - X) * wi[:, None]; l = np.linalg.norm(q, axis=1, keepdims=True); X += q * np.minimum(1, 5.0 * dt / IT / np.maximum(l, 1e-9)) if s >= 0 else q
            if kug is not None:
                c, Rb, ell = kug; d = X - c; l = np.linalg.norm(d if ell is None else d @ ell[0].T / ell[1], axis=1); Ri = Rb * knit if Rb < 0.3 else Rb * (knit * max(0.0, (0.5 - Rb) / 0.2) + 1 - max(0.0, (0.5 - Rb) / 0.2)) if Rb < 0.5 else np.full(N, Rb); m = l > Ri; X[m] = X[m] + (c + d[m] * (Ri[m] / l[m])[:, None] - X[m]) * 0.35
            if tas is not None: X = innen(X, *tas)
        selfcol(X, V0, 0.0105 if kug is None or kug[1] > 0.3 else 0.007, 0.6)
        frei = r < HART * 0.9
        if tree is not None:
            fr = 1.0; Pu = Pb + Vb * (u - tree[1]); dd, ii = tree[0].query(X, distance_upper_bound=0.075); ok = np.isfinite(dd) & frei
            if kug is not None and kug[1] < 0.12: ok &= False
            i = np.where(ok)[0]; j = ii[ok]; pe = np.sum((X[i] - Pu[j]) * NB_[j], 1); m = pe < 0.010; i, j, pe = i[m], j[m], pe[m]; X[i] += NB_[j] * np.minimum(0.010 - pe, 6.0 * dt)[:, None]
            dv = (X[i] - X0[i]) - Vb[j] * dt; tn = dv - np.sum(dv * NB_[j], 1, keepdims=True) * NB_[j]; X[i] -= tn * 0.25
        V = (X - X0) / dt; l = np.linalg.norm(V, axis=1, keepdims=True); V *= np.minimum(1, 7.0 / np.maximum(l, 1e-9))
        if kug is not None and kug[1] < 0.2: V *= 0.9
    return X, V
if AN:   # Knäuel vorab zusammendrücken: von der hängenden Jacke in eine schrumpfende Kugel, dann in die Tasche setzen
    c0 = W1.mean(0); X = W1.copy()
    for q in range(75):
        Rb = 0.5 * (1 - q / 60) + 0.075 if q < 60 else 0.075
        X, V = lauf(X, V, lambda u: (X, np.zeros(N), (c0, Rb, None), u), 10, 1 / 300, 0.0, None, None, None, None)
    c1, el1 = hinein(1.0, H1, c0); X = X - c0 + c1; bt = cKDTree(P1[colv]); ta1 = np.array(FR[fA]['ta']).reshape(-1, 3)
    for q in range(30): X, V = lauf(X, V * 0.5, lambda u: (X, np.zeros(N), (c1, 0.075, (el1[0], 1 + (el1[1] - 1) * min(1, q / 20))), u), 6, 1 / 300, 0.0, None, None, None, None, (H1, ta1, bt, P1[colv], N1[colv]))
    V[:] = 0; print('Knäuel', np.linalg.norm(X - X.mean(0), axis=1).max().round(3))
deg = np.bincount(Eu.ravel(), minlength=N)[:, None]
def glatt(X, kug):   # Knäuel für die Ausgabe glätten, sonst stachelig (die Netzpunkte springen von Lage zu Lage)
    if kug is None or kug[1] > 0.45: return X.copy()
    k = min(1.0, (0.45 - kug[1]) / 0.25); Y = X.copy()
    for _ in range(3):
        m = np.zeros_like(Y)
        for c in range(3): m[:, c] = np.bincount(Eu[:, 0], Y[Eu[:, 1], c], N) + np.bincount(Eu[:, 1], Y[Eu[:, 0], c], N)
        Y = Y * (1 - 0.55 * k) + m / deg * 0.55 * k
    if kug[2] is not None and kug[2][1].min() < 0.99: return Y
    c = X.mean(0); f = np.linalg.norm(X - c, axis=1).mean() / max(1e-6, np.linalg.norm(Y - c, axis=1).mean()); return c + (Y - c) * (1 + (f - 1) * 0.85)
kl = None
for f in range(fA, fB + 1):
    out.append(glatt(X, plan(f / FPS, f, W1, WN1, H1, None)[2]).astype(np.float32))
    if f == fB: break
    P0, N0, H0 = P1, N1, H1; P1 = body(f + 1); N1 = bnorm(P1); H1 = H_(f + 1); Pc = P0[colv]; Vb = (P1[colv] - Pc) * FPS; tree = (cKDTree((Pc + P1[colv]) / 2), 0.5 / FPS); ta = f / FPS
    offn = [None]
    def gf(u):
        t = ta + u / FPS; off = gf.off; Wa, na = worn(P0, N0, off); Wb, _ = worn(P1, N1, off); W = Wa * (1 - u) + Wb * u; H = {k: H0[k] * (1 - u) + H1[k] * u for k in H0}; g, r, kug, gf.off = plan(t, f if u < 0.5 else f + 1, W, na, H, None); return g, r, kug, u / FPS
    gf.off = kl if kl is not None else (0.02 if AN else 0.004)
    cc = plan(ta, f, W1, WN1, H0, None)[2]
    if cc is not None and cc[1] < 0.2: k1 = plan(ta + 1 / FPS, f + 1, W1, WN1, H1, None)[2]; gl = (k1[0] - cc[0]) / SUB   # Knäuel starr mit der Hand mitnehmen, kein Nachziehen
    else: gl = None
    if gl is not None:
        tn = FR[f + 1].get('ta'); tas = (H1, np.array(tn).reshape(-1, 3) if tn else None, cKDTree(P1[colv]), P1[colv], N1[colv]) if cc[2] is not None and cc[2][1].min() < 0.99 else None
        for s in range(SUB): X = X + gl; X, V = lauf(X, V * 0.5, lambda u, s=s: gf((s + 1) / SUB), 1, 1 / FPS / SUB, 0.5, tree, Pc, N0[colv], Vb, tas)
    else: X, V = lauf(X, V, gf, SUB, 1 / FPS / SUB, 1.0, tree, Pc, N0[colv], Vb)
    kl = gf.off
    if (f - fA) % 45 == 0:
        el = np.linalg.norm(X[Eu[:, 0]] - X[Eu[:, 1]], axis=1) / L0; print('t %.2f' % ta, 'Dehnung 99%% %.2f max %.2f' % (np.percentile(el, 99), el.max()), 'v %.1f' % np.abs(V).max(), 'Rechenzeit %.0f s' % (time.time() - tst), flush=True)
out = np.array(out); np.savez(outf, X=out, F=F, V0=V0, f0=fA, FPS=FPS); print('gespeichert', outf, out.shape, 'Rechenzeit %.0f s' % (time.time() - tst))
