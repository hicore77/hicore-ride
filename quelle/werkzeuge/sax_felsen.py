#!/usr/bin/env python3
# 0.268.0 Sächsische Schweiz: Sandsteinfelsen an den echten Stellen.
# Liest quelle/sax/net.json (OSM-Felskanten natural=cliff aus sax_bau.py, Gipfel, Höhenmodell, Straßen)
# und schreibt net['sand'] = Liste von Felskörpern [x, z, r, oben (Spiel-y), Art 0 Wand/1 Turm, Streckung e, Richtung hd, Kluft-Zufall].
# Auswahl: Felskanten mit echtem Höhensprung im Gelände, nach Sichtbarkeit von den Straßen (nah und hoch zuerst), dazu die bekannten Felsen
# (Pfaffenstein mit Barbarine, Papststein, Gohrischstein, Kleinhennersdorfer Stein, Quirl, Königstein) auch etwas weiter weg.
# Aufruf: python3 werkzeuge/sax_felsen.py [quelle/sax]
import base64, json, math, os, random, sys
import numpy as np

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'sax')
P = os.path.join(D, 'net.json')
net = json.load(open(P))
dm = net['dem']
d = np.frombuffer(base64.b64decode(dm['d']), dtype='<i2').reshape(dm['nz'], dm['nx']).astype(np.int64)
HG = np.cumsum(d, axis=1) / 10.0  # Spiel-y (Meter über Y0)
X0, Z0, C, NX, NZ = dm['x0'], dm['z0'], dm['cell'], dm['nx'], dm['nz']


def hh(x, z):
    u = (x - X0) / C; v = (z - Z0) / C
    i = int(math.floor(u)); j = int(math.floor(v))
    if i < 0 or j < 0 or i >= NX - 1 or j >= NZ - 1: return 0.0
    fu = u - i; fv = v - j
    a = HG[j, i] * (1 - fu) + HG[j, i + 1] * fu; b = HG[j + 1, i] * (1 - fu) + HG[j + 1, i + 1] * fu
    return a * (1 - fv) + b * fv


# Straßen (befahrbares Netz) als Punktwolke im 50-m-Raster
def edge_pts(e):
    raw = base64.b64decode(e[5]); a = np.frombuffer(raw, dtype='<i2').reshape(-1, 3).astype(np.float64)
    x = e[7] / 4 + np.cumsum(a[:, 0]) / 4; z = e[8] / 4 + np.cumsum(a[:, 1]) / 4
    return np.stack([x, z], 1)


RD = {}
for e in net['edges']:
    try: pts = edge_pts(e)
    except Exception: continue
    for x, z in pts[::2]:
        RD.setdefault((int(x // 50), int(z // 50)), []).append((x, z))


def road_d(x, z, lim=1200):
    best = lim; ci, cj = int(x // 50), int(z // 50); R = int(lim // 50) + 1
    for rr in range(R + 1):
        if rr * 50 - 50 > best: break
        for i in range(ci - rr, ci + rr + 1):
            for j in range(cj - rr, cj + rr + 1):
                if max(abs(i - ci), abs(j - cj)) != rr: continue
                for px, pz in RD.get((i, j), ()):
                    dd = math.hypot(px - x, pz - z)
                    if dd < best: best = dd
    return best


FAMOUS = {}
for p in net['rocks']['peak']:
    if p[0] in ('Pfaffenstein', 'Barbarine', 'Papststein', 'Gohrischstein', 'Kleinhennersdorfer Stein', 'Quirl', 'Königstein', 'Lilienstein', 'Gorisch', 'Kanstein'):
        FAMOUS[p[0]] = (p[1], p[2])
print('bekannte Felsen', FAMOUS)


def famous_d(x, z):
    return min([math.hypot(x - a, z - b) for a, b in FAMOUS.values()] or [1e9])


rnd = random.Random(268)
segs = []  # Kandidaten-Abschnitte je Felskante
for L in net['rocks']['cliff']:
    pts = [(L[i], L[i + 1]) for i in range(0, len(L), 2)]
    if len(pts) < 2: continue
    # gleichmäßig 4 m
    rs = [pts[0]]; acc = 0
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        l = math.hypot(bx - ax, bz - az); t = 4 - acc
        while t <= l:
            rs.append((ax + (bx - ax) * t / l, az + (bz - az) * t / l)); t += 4
        acc = l - (t - 4)
    if len(rs) < 3: continue
    ln = (len(rs) - 1) * 4
    mx = sum(p[0] for p in rs) / len(rs); mz = sum(p[1] for p in rs) / len(rs)
    dr = road_d(mx, mz); fd = famous_d(mx, mz)
    if dr > 1100 and fd > 700: continue
    # Höhensprung quer zur Kante (beide Seiten 25 m)
    rel = []; up = 0
    for k in range(1, len(rs) - 1):
        (ax, az), (bx, bz) = rs[k - 1], rs[k + 1]; l = math.hypot(bx - ax, bz - az) or 1
        nx, nz = -(bz - az) / l, (bx - ax) / l  # links
        hl = hh(rs[k][0] + nx * 25, rs[k][1] + nz * 25); hr = hh(rs[k][0] - nx * 25, rs[k][1] - nz * 25)
        rel.append(abs(hl - hr)); up += 1 if hl > hr else -1
    R = float(np.percentile(rel, 70)) if rel else 0
    if R < 5 and fd > 400: continue
    vis = (R + 6) * math.exp(-dr / 420) * min(1.0, ln / 60) + (25 if fd < 600 else 0) * math.exp(-fd / 500)
    segs.append([vis, rs, 1 if up >= 0 else -1, R, dr, ln])
segs.sort(key=lambda s: -s[0])
print('Felskanten Kandidaten', len(segs), 'Länge', round(sum(s[5] for s in segs) / 1000, 1), 'km')

OUT = []; BUDGET = int(os.environ.get('SAX_FELS_N', 900)); used_len = 0
GRID = {}


def free(x, z, r):
    for i in range(int(x // 40) - 1, int(x // 40) + 2):
        for j in range(int(z // 40) - 1, int(z // 40) + 2):
            for (a, b, rr) in GRID.get((i, j), ()):
                if math.hypot(a - x, b - z) < (rr + r) * 0.55: return False
    return True


for vis, rs, side, R, dr, ln in segs:
    if len(OUT) >= BUDGET: break
    k = 0; n = len(rs)
    while k < n - 1 and len(OUT) < BUDGET:
        # Kluft: manchmal Lücke
        if rnd.random() < 0.12: k += 1 + int(rnd.random() * 2); continue
        r = 5.5 + rnd.random() ** 1.4 * 8.5
        e = 1.05 + rnd.random() * 0.75
        span = max(1, int(round(r * e * 2 * (0.55 + rnd.random() * 0.3) / 4)))  # überlappend, Klüfte kommen aus den Lücken
        k1 = min(n - 1, k + span); kc = (k + k1) // 2
        (ax, az), (bx, bz) = rs[k], rs[k1]
        l = math.hypot(bx - ax, bz - az)
        if l < 2: k = k1; continue
        tx, tz = (bx - ax) / l, (bz - az) / l; nx, nz = -tz * side, tx * side  # zur Hochseite
        cx, cz = rs[kc]; sh = r * (0.35 + rnd.random() * 0.35)
        x, z = cx + nx * sh, cz + nz * sh
        if road_d(x, z, 60) < r * 1.36 + 4: k = k1; continue
        if not free(x, z, r * 1.36 * e): k = k1; continue
        hu = max(hh(x + nx * 22, z + nz * 22), hh(x, z)); hd_ = hh(x - nx * 22, z - nz * 22)
        relh = max(hu - hd_, 4)
        # Höhe über dem Fuß: aus dem Geländesprung, stark gestreut (Heiko 20.12.: nicht gleichmäßig hoch und breit)
        # Das 30-m-Höhenmodell rundet Tafelberge zu Kuppen ab, echte Wände sind 20-50 m senkrecht und ragen über den Wald (Bäume 20-30 m).
        Hx = min(52, max(12, relh * (0.8 + rnd.random() * 0.7) + rnd.random() * 10))
        top = max(hd_ + Hx, hu + 5 + rnd.random() * rnd.random() * 16)
        kind = 1 if (rnd.random() < 0.3 or r < 7.5) else 0
        if kind: top += rnd.random() * rnd.random() * 14  # einzelne Türme ragen höher
        top = min(top, hd_ + r * (4.2 if kind else 3.4) * (0.85 + rnd.random() * 0.3))  # schlanke Nadeln höchstens ca. 4:1, sonst wirken sie wie Säulen
        top = max(top, hu + 2)
        hd = math.atan2(tx, tz)
        OUT.append([round(x, 1), round(z, 1), round(r, 1), round(top, 1), kind, round(e, 2), round(hd, 3), rnd.randint(0, 999)])
        GRID.setdefault((int(x // 40), int(z // 40)), []).append((x, z, r * 1.36 * e))
        used_len += l; k = k1

# Barbarine: freistehende Felsnadel (ca. 43 m) am Südrand des Pfaffensteins
if 'Barbarine' in FAMOUS:
    bx, bz = FAMOUS['Barbarine']; b0 = min(hh(bx + 15 * math.cos(a), bz + 15 * math.sin(a)) for a in np.linspace(0, 6.28, 12))
    OUT = [o for o in OUT if math.hypot(o[0] - bx, o[1] - bz) > 14]
    OUT.append([bx, bz, 4.2, round(b0 + 43, 1), 2, 1.15, 0.4, 7])
print('Felskörper', len(OUT), 'Wandlänge', round(used_len / 1000, 1), 'km', 'Arten', {k: sum(1 for o in OUT if o[4] == k) for k in (0, 1, 2)})
net['sand'] = OUT
print('Höhe über Fuß Median', round(float(np.median([o[3]-hh(o[0],o[1]) for o in OUT])),1))
json.dump(net, open(P, 'w'), separators=(',', ':'))
