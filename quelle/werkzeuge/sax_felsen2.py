#!/usr/bin/env python3
# 0.378.0 Sächsische Schweiz: Felsblöcke entlang der echten Felskanten (Heiko 27.12.2026 20:15: „Nicht zu gleichmäßig … schau an die Orte, wo du weißt, dass dort solche Felsen sind“).
# Ersetzt das Aussehen der 900 gleichartigen Felskörper aus sax_felsen.py (net['sand'], bleibt für die Sperre steiler Wege im Netz unverändert erhalten).
# Liest quelle/sax/net.json (OSM natural=cliff, Gipfel, Höhenmodell) und die Wege des Spiels (aus der Testsitzung, siehe unten), schreibt net['fels2']:
#   {'n':Anzahl, 'd':base64 int16 je Block [x*2, z*2, halbe Breite*10, halbe Tiefe*10, Richtung*1000, oben*10, Fuß*10, Ort | Form<<4 | Feinheit<<8, Zufall]}
#   Ort 0–15 = ORT (eigene Schichtung, Farbe, Höhe je Massiv), Form 0 Pfeiler der Wand, 1 Turm, 2 Nadel, 3 Kopf (Türme mit eingeschnürtem Hals), 4 Barbarine, 5 niedrige Bank, Feinheit 0 nah am Weg, 1 mittel, 2 fern.
# Vorbilder (nur angesehen, nichts kopiert): freie Fotos auf Wikimedia Commons, Kategorien Pfaffenstein, Barbarine, Papststein, Kleinhennersdorfer Stein, Bielatal, dazu Heikos Vorlagen.
# 0.413.0: Höhen aus dem amtlichen 10-m-Raster (sax/dem10_roh.png aus sax_dgm.py, DGM1 © GeoSN). Die Wandhöhe ist damit gemessen statt je Ort geschätzt: Fuß = Gelände 6 bis 14 m vor der Kante, Oberkante = Hochfläche dahinter
#   plus eine kleine Krone (KRONE). Die Spalten Wandhöhe und Überstand in ORT gelten nur noch außerhalb des Rasters bzw. für freistehende Gipfel. Am Ende wird das Gelände unter den Blöcken auf Fußhöhe gelegt und als
#   sax/dem10.png geschrieben (das liest das Spiel), sonst stünde vor jeder Wand eine grüne Rampe, weil das Geländenetz nur alle 10 m einen Punkt hat.
# Aufruf: 1. Wege: DIR=/tmp/f1 W=sax BIKE=gravel GFX=0 node tests/tbau.js, dann tests/tfelswege_snip.js nach /tmp/f1/in/ kopieren → /tmp/f1/out/tfelswege_snip.json
#         2. python3 werkzeuge/sax_felsen2.py /tmp/f1/out/tfelswege_snip.json [dgm5.npz]   3. python3 build_gpu.py
import base64, json, math, os, random, struct, sys
import numpy as np
from PIL import Image

Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
P = os.path.join(Q, 'sax', 'net.json')
net = json.load(open(P))
WEGE = json.load(open(sys.argv[1]))
if isinstance(WEGE, str): WEGE = json.loads(WEGE)
dm = net['dem']
_d = np.frombuffer(base64.b64decode(dm['d']), dtype='<i2').reshape(dm['nz'], dm['nx']).astype(np.int64)
HG = np.cumsum(_d, axis=1) / 10.0
X0, Z0, C, NX, NZ = dm['x0'], dm['z0'], dm['cell'], dm['nx'], dm['nz']


_m = json.load(open(os.path.join(Q, 'sax', 'meta.json')))['dem2']; _q = np.asarray(Image.open(os.path.join(Q, 'sax', 'dem10_roh.png')).convert('RGB')).astype(np.int64)
XF, ZF, CF, NXF, NZF, BF, SF = _m; BF += net['Y0'] - 1200; HF = (_q[..., 0] * 256 + _q[..., 1]) * SF + BF - net['Y0']


def fein10(x, z): return XF < x < XF + (NXF - 1) * CF and ZF < z < ZF + (NZF - 1) * CF


def hh(x, z):
    if fein10(x, z):
        u = (x - XF) / CF; v = (z - ZF) / CF; i = int(u); j = int(v); fu = u - i; fv = v - j
        return float((HF[j, i] * (1 - fu) + HF[j, i + 1] * fu) * (1 - fv) + (HF[j + 1, i] * (1 - fu) + HF[j + 1, i + 1] * fu) * fv)
    u = (x - X0) / C; v = (z - Z0) / C; i = int(u); j = int(v)
    if i < 0 or j < 0 or i >= NX - 1 or j >= NZ - 1: return 0.0
    fu = u - i; fv = v - j
    return (HG[j, i] * (1 - fu) + HG[j, i + 1] * fu) * (1 - fv) + (HG[j + 1, i] * (1 - fu) + HG[j + 1, i + 1] * fu) * fv


# ---- Wege und Straßen: Abstandssuche im 24-m-Raster (Strecken, nicht nur Punkte)
WG = {}; RW = {}
for v, kind, w, p in WEGE:
    for i in range(0, len(p) - 2, 2):
        ax, az, bx, bz = p[i], p[i + 1], p[i + 2], p[i + 3]
        s = (ax, az, bx, bz, w / 2 + (2.8 if kind == 'r' else 2.3 if kind == 's' else 1.9), v)
        n = max(1, int(math.hypot(bx - ax, bz - az) / 12))
        for t in range(n + 1):
            k = (int((ax + (bx - ax) * t / n) // 24), int((az + (bz - az) * t / n) // 24)); WG.setdefault(k, set()).add(s)
            if v >= 1: RW.setdefault((int((ax + (bx - ax) * t / n) // 100), int((az + (bz - az) * t / n) // 100)), []).append((ax + (bx - ax) * t / n, az + (bz - az) * t / n, v))


def segd(x, z, s):
    ax, az, bx, bz = s[:4]; dx = bx - ax; dz = bz - az; l = dx * dx + dz * dz
    t = 0 if l == 0 else max(0, min(1, ((x - ax) * dx + (z - az) * dz) / l))
    return math.hypot(x - ax - dx * t, z - az - dz * t)


def wfrei(x, z):  # freier Abstand bis zur Wegkante samt Saum
    fest = math.hypot(x + 3468, z + 938) < 330  # Wehrgänge und Treppen in der Festung Königstein (nicht befahrbar) halten den Felsen nicht auf
    i = int(x // 24); j = int(z // 24); b = 48.0
    for a in (-1, 0, 1):
        for c in (-1, 0, 1):
            for s in WG.get((i + a, j + c), ()):
                if not (fest and s[5] == 0): b = min(b, segd(x, z, s) - s[4])
    return b


def sicht(x, z, v, lim=900):  # Abstand zur nächsten Runde (v=2) bzw. zum erreichbaren Netz (v=1)
    i = int(x // 100); j = int(z // 100); b = lim
    for r in range(int(lim // 100) + 2):
        if (r - 1) * 100 > b: break
        for a in range(-r, r + 1):
            for c in ((-r, r) if abs(a) != r else range(-r, r + 1)):
                for q in RW.get((i + a, j + c), ()):
                    if q[2] >= v:
                        d = math.hypot(q[0] - x, q[1] - z)
                        if d < b: b = d
    return b


# ---- Orte: Nummer, Mitte, Umkreis, Wandhöhe (Mittel, Streuung), Blockbreite, Lücken, Anteil Türme/Nadeln/Köpfe, zweite Reihe, Überstand über das Hinterland
ORT = [
    ('Wald', None, 0, (9, 4), (6, 15), 0.16, (0.10, 0.02, 0.05), 0.12, 3.5),
    ('Königstein', (-3468, -938), 560, (30, 3), (11, 21), 0.0, (0.02, 0.0, 0.0), 0.35, 15),
    ('Pfaffenstein', (-2100, 1180), 520, (34, 7), (8, 18), 0.08, (0.13, 0.05, 0.06), 0.45, 21),
    ('Quirl', (-3050, 600), 620, (17, 5), (10, 21), 0.08, (0.05, 0.0, 0.03), 0.25, 10),
    ('Gohrisch', (110, 980), 380, (30, 8), (6, 14), 0.13, (0.20, 0.08, 0.08), 0.5, 20),
    ('Papststein', (735, 1010), 300, (26, 6), (8, 17), 0.07, (0.08, 0.02, 0.05), 0.85, 16),
    ('Hunskirche', (782, 797), 130, (25, 6), (6, 11), 0.18, (0.35, 0.1, 0.2), 0.35, 19),
    ('Kleinhennersdorfer Stein', (1250, 330), 640, (10, 4), (8, 19), 0.13, (0.05, 0.0, 0.03), 0.12, 4),
    ('Lilienstein', (-1760, -2250), 560, (35, 9), (10, 21), 0.09, (0.12, 0.05, 0.05), 0.35, 20),
    ('Elbhang', None, 0, (20, 8), (9, 20), 0.10, (0.04, 0.0, 0.0), 0.1, 6),
    ('Lasensteine', (3150, 1900), 900, (15, 5), (7, 16), 0.12, (0.12, 0.03, 0.10), 0.2, 7),
    ('Nikolsdorfer Wände', (-5550, 1350), 950, (15, 5), (7, 15), 0.14, (0.20, 0.05, 0.10), 0.2, 8),
    ('Zschirnsteine', (4250, 4450), 700, (30, 6), (12, 24), 0.07, (0.10, 0.03, 0.04), 0.1, 11),
    ('Schrammsteine', (6550, -250), 900, (42, 12), (12, 24), 0.12, (0.28, 0.14, 0.10), 0.1, 22),
    ('Katzfels und Signal', (-900, 4150), 900, (18, 6), (7, 16), 0.13, (0.18, 0.05, 0.10), 0.2, 10),
    ('Lampertsstein', (-2750, 3750), 700, (19, 6), (8, 17), 0.12, (0.14, 0.04, 0.08), 0.2, 10),
]
ELBE = [(net['elbe'][i], net['elbe'][i + 1]) for i in range(0, len(net['elbe']), 2)]


def ort(x, z):
    if math.hypot(x - ORT[6][1][0], z - ORT[6][1][1]) < ORT[6][2]: return 6
    b = 0; bd = 1.0
    for i, o in enumerate(ORT):
        if o[1]:
            d = math.hypot(x - o[1][0], z - o[1][1]) / o[2]
            if d < bd: bd = d; b = i
    if b: return b
    if hh(x, z) < -45 and min(math.hypot(x - a, z - c) for a, c in ELBE) < 900: return 9
    return 0


rnd = random.Random(27122)
OUT = []; GR = {}; BANK = []  # BANK: Block, Richtung zur Hochseite, Höhe davor und dahinter


def ecken(x, z, a, b, hd, f=1.0):
    ux, uz, vx, vz = math.sin(hd), math.cos(hd), math.cos(hd), -math.sin(hd)
    return [(x + ux * a * f * p + vx * b * f * q, z + uz * a * f * p + vz * b * f * q) for p, q in ((1, 0), (.86, .86), (0, 1), (-.86, .86), (-1, 0), (-.86, -.86), (0, -1), (.86, -.86))]


RAND = []
for i in range(24):
    c = math.cos(i / 24 * 6.2832); s = math.sin(i / 24 * 6.2832); RAND.append((math.copysign(abs(c) ** 0.4, c), math.copysign(abs(s) ** 0.4, s)))


def rand(x, z, a, b, hd):  # Umriss für den Abstand zu Wegen: 24 Punkte, wie im Spiel gerundetes Rechteck
    ux, uz, vx, vz = math.sin(hd), math.cos(hd), math.cos(hd), -math.sin(hd)
    return [(x + ux * a * p + vx * b * q, z + uz * a * p + vz * b * q) for p, q in RAND]


def innen(o, x, z, m=0.0):
    dx = x - o[0]; dz = z - o[1]; s = math.sin(o[4]); c = math.cos(o[4])
    return abs(dx * s + dz * c) < o[2] + m and abs(dx * c - dz * s) < o[3] + m


def belegt(x, z, a, b, hd):  # wie viele Eckpunkte stecken schon in einem Block
    i = int(x // 30); j = int(z // 30); n = 0; E = ecken(x, z, a, b, hd, 0.72) + [(x, z)]
    L = [o for p in (-1, 0, 1) for q in (-1, 0, 1) for o in GR.get((i + p, j + q), ()) if abs(o[0] - x) + abs(o[1] - z) < 45]
    for ex, ez in E:
        if any(innen(o, ex, ez) for o in L): n += 1
    return n / len(E)


def setze(x, z, a, b, hd, top, ot, form, fein, maxb=0.34, foot=None, zur=None):
    if zur:  # Weg direkt am Wandfuß: Block zur Hochseite rücken
        for _ in range(6):
            if min(wfrei(ex, ez) for ex, ez in rand(x, z, a, b, hd)) >= 0: break
            x += zur[0] * 1.1; z += zur[1] * 1.1
    for _ in range(4):  # an Wegen schmaler machen, sonst weglassen
        f = min(wfrei(ex, ez) for ex, ez in rand(x, z, a, b, hd)); f = min(f, wfrei(x, z) - min(a, b) * 0.9)
        if f >= 0: break
        a *= 0.82; b *= 0.82
        if min(a, b) < 1.7: return False
    else: return False
    if belegt(x, z, a, b, hd) > maxb: return False
    if foot is None: foot = min(hh(ex, ez) for ex, ez in ecken(x, z, a, b, hd, 1.15))
    hi = max(hh(ex, ez) for ex, ez in ecken(x, z, a, b, hd, 0.8))
    if top < hi + 0.8: top = hi + 0.8 + rnd.random() * 1.5
    if top - foot < 1.6: return False
    o = [x, z, a, b, hd, top, foot - 1.5, ot | form << 4 | fein << 8, rnd.randint(0, 32000)]
    OUT.append(o); GR.setdefault((int(x // 30), int(z // 30)), []).append(o); return True


def fein(dr, dn, ot):
    d = min(dr, dn * 1.6)
    return 0 if d < 13 else 1 if d < 45 else 2


# Barbarine (43 m, freistehend am Südrand des Pfaffensteins) zuerst, mit angelehnter Schulter
PK = {p[0]: p for p in net['rocks']['peak'] if p[0]}
bx, bz = PK['Barbarine'][1:3]; b0 = min(hh(bx + 12 * math.cos(a), bz + 12 * math.sin(a)) for a in np.linspace(0, 6.28, 12))
setze(bx, bz, 5.2, 4.6, 0.5, b0 + 43, 2, 4, 0); setze(bx - 5.2, bz + 3.4, 4.0, 3.4, 0.9, b0 + 25, 2, 0, 0, 0.8)

# ---- Felskanten
K = []
for L in net['rocks']['cliff']:
    pts = [(L[i], L[i + 1]) for i in range(0, len(L), 2)]
    if len(pts) < 2: continue
    rs = [pts[0]]; acc = 0
    for (ax, az), (cx, cz) in zip(pts, pts[1:]):
        l = math.hypot(cx - ax, cz - az); t = 2 - acc
        while t <= l: rs.append((ax + (cx - ax) * t / l, az + (cz - az) * t / l)); t += 2
        acc = l - (t - 2)
    if len(rs) < 4: continue
    ln = (len(rs) - 1) * 2; mx, mz = rs[len(rs) // 2]; ot = ort(mx, mz); big = ot not in (0, 9); weit = ot in (1, 2, 3, 4, 5, 6, 8, 12)
    dr = min(sicht(q[0], q[1], 2) for q in (rs[0], rs[len(rs) // 2], rs[-1])); dn = min(sicht(q[0], q[1], 1, 500) for q in (rs[0], rs[len(rs) // 2], rs[-1]))
    # Höhensprung quer zur Kante; OSM: rechts der Laufrichtung ist unten (nachgemessen: 88 % passt zum Höhenmodell, sonst entscheidet ein deutliches Gefälle)
    rel = []
    for k in range(2, len(rs) - 2, 3):
        (ax, az), (cx, cz) = rs[k - 2], rs[k + 2]; l = math.hypot(cx - ax, cz - az) or 1; nx, nz = (cz - az) / l, -(cx - ax) / l
        rel.append(hh(rs[k][0] + nx * 22, rs[k][1] + nz * 22) - hh(rs[k][0] - nx * 22, rs[k][1] - nz * 22))
    R = float(np.median(rel)) if rel else 0; side = 1
    if R < -7: side = -1
    R = abs(R)
    # Auswahl nach Sicht: im Wald sieht man niedrige Felsen nur vom Weg aus (rund 100 bis 200 m), die Massive auch von weitem
    if ot == 13:
        if ln < 30 or R < 14: continue
    elif weit:
        if dr > 1500 and dn > 400 and R < 10: continue
        if dr > 500 and dn > 120 and (R < 6 or ln < 20): continue
    elif dr > 40 + R * 1.6 and dn > 11 + R * 0.5: continue  # R ist jetzt die echte Stufe (rund doppelt so hoch wie im groben Modell)
    if not big and R < 3 and ln < 14 or dr > 60 and dn > 30 and ln < 12: continue
    K.append([ot, rs, side, R, dr, dn, ln, big])
# lange, hohe und wegnahe Kanten zuerst, damit sie den Platz bekommen
K.sort(key=lambda s: -(min(s[6], 120) * (0.4 + s[3] / 12) * (1.6 if s[7] else 1) * math.exp(-min(s[4], s[5] * 1.5) / 500)))
stat = {}; KRONE = 2.2; STUFE = []; ohne = 0
for ot, rs, side, R, dr0, dn0, ln, big in K:
    nm, _, _, (hm, hs), (w0, w1), gap, (pt, pn, pk), row2, ueb = ORT[ot]
    n = len(rs); k = 0; lvl = rnd.gauss(0, 0.5)  # Höhe wandert langsam entlang der Kante
    nied = nied0 = not big and (R < 6 or ln < 24)
    dreh = rnd.gauss(0, 0.05); grp = 0; gtop = 0.0; gvor = 0.0
    while k < n - 2:
        # Rhythmus: Wandabschnitte aus 1 bis 7 dicht verzahnten Pfeilern mit fast gleicher Oberkante, dazwischen Schluchten und Sprünge in Höhe und Tiefe
        neu = grp <= 0
        if neu:
            grp = 1 + int(rnd.random() ** 1.3 * (ORT[ot][8] > 5 and 7 or 4)); lvl = max(-1.3, min(1.3, lvl * 0.7 + rnd.gauss(0, 0.6))); gvor = rnd.gauss(0, 1.3) if not nied else rnd.gauss(0, 0.6)
            if rnd.random() < min(0.9, gap * 4.5): k += 1 + int(rnd.random() ** 2 * (4 if big else 7))
            if k >= n - 2: break
        grp -= 1
        w = w0 + (w1 - w0) * rnd.random() ** 1.5
        if rnd.random() < 0.16: w *= 0.55
        span = max(1, int(round(w * 0.96 / 2))); k1 = min(n - 1, k + span)
        (ax, az), (cx, cz) = rs[k], rs[k1]; l = math.hypot(cx - ax, cz - az)
        if l < 1.2: k = k1; continue
        w = l * (1.24 + rnd.random() * 0.26 if big else 1.14 + rnd.random() * 0.24); tx, tz = (cx - ax) / l, (cz - az) / l; nx, nz = tz * side, -tx * side  # zur Hochseite
        mx, mz = (ax + cx) / 2, (az + cz) / 2
        tief = w * (0.42 + rnd.random() * 0.3); tief = max(2.4, min(9, tief))
        vor = gvor + (rnd.gauss(0, 0.55) if not nied else rnd.gauss(0, 0.4))
        if rnd.random() < 0.08: vor += 1.5 + rnd.random() * 2.5  # zurückspringende Nische
        x = mx + nx * (tief * 0.85 + vor); z = mz + nz * (tief * 0.85 + vor)
        amt = fein10(mx, mz); nied = nied0
        if amt:  # gemessene Wand
            hl = min(hh(mx - nx * d, mz - nz * d) for d in (6, 10, 14)); hu = max(hh(mx + nx * d, mz + nz * d) for d in (9, 15)); J = hu - hl
            if J < 1.3: k = k1; grp = 0; ohne += 1; continue  # hier ist in Wirklichkeit keine Stufe
            nied = J < 4.5; kr = (0.5 + rnd.random() * 0.8) if nied else max(0.8, KRONE + 0.9 * lvl + rnd.gauss(0, 0.5)); top = hu + kr
            if neu or nied: gtop = top
            else: top = gtop = gtop + max(-1.8, min(1.8, top - gtop))
            top = max(hu + 0.6, min(top, hu + 2 * KRONE + 1)); STUFE.append((ot, J))
        else:
            hl = min(hh(mx - nx * 5, mz - nz * 5), hh(mx - nx * 10, mz - nz * 10)); hu = hh(mx + nx * 14, mz + nz * 14)
            H = (min(R * 0.75, 7) + 1.5) * (0.8 + 0.25 * lvl + rnd.random() * 0.25) if nied else hm + hs * lvl + rnd.gauss(0, hs * 0.08)
            if not big and not nied: H = min(H, R * 1.15 + 5)
            top = hl + max(1.8, H)
            if neu: gtop = top
            else: top = gtop = gtop + max(-1.5, min(1.5, top - gtop))  # Oberkante läuft im Abschnitt fast eben durch
            top = min(top, max(hu, hl) + ueb * (0.8 + 0.2 * lvl)); top = max(top, hu + 0.7 + rnd.random() * 0.7)
        form = 5 if nied else 0; r = rnd.random()
        if not nied and top - hl > 9:
            if r < pn: form = 2; top += 2 + rnd.random() * 5
            elif r < pn + pk: form = 3; top += rnd.random() * 4
            elif r < pn + pk + pt: form = 1; top += rnd.random() * 5
        dl = min(dr0, sicht(mx, mz, 2, 330)); dnl = min(dn0, sicht(mx, mz, 1, 220)); fe = fein(dl, dnl, ot)
        a = w / 2; b = tief; hd = math.atan2(tx, tz) + dreh + rnd.gauss(0, 0.07)
        if form == 2: a *= 0.72; b = a * (0.8 + rnd.random() * 0.4)
        ok = setze(x, z, a, b, hd, top, ot, form, fe, zur=(nx, nz))
        if not ok and not nied: ok = setze(mx + nx * b * 0.5, mz + nz * b * 0.5, a * 0.9, b * 0.55, hd, top, ot, 0, fe, zur=(nx, nz))  # schmaler Streifen zwischen zwei Wegen (Patrouillenweg am Königstein)
        if ok and amt: BANK.append((OUT[-1], nx, nz, hl, hu))
        # zweite Reihe: nach hinten versetzt und meist höher (Stufen am Papststein, Kronen am Pfaffenstein)
        if ok and not nied and rnd.random() < row2:
            q = tief * (1.75 + rnd.random() * 0.5) + vor; s = (rnd.random() - 0.5) * w * 0.8; x2 = mx + nx * q + tx * s; z2 = mz + nz * q + tz * s
            t2 = max(hh(x2, z2) + 0.8 + rnd.random() * 2, top + (2 + rnd.random() * 5 if ot in (5, 2, 4) else rnd.gauss(0, 2)))
            setze(x2, z2, a * (0.7 + rnd.random() * 0.45), tief * (0.7 + rnd.random() * 0.4), hd + rnd.gauss(0, 0.12), min(t2, hh(x2, z2) + (6.5 if amt else ueb * 1.25)), ot, 0, max(fe, 1), 0.3)
        k = k1
    s = stat.setdefault(nm, [0, 0.0]); s[0] += 1; s[1] += ln / 1000

# ---- benannte Klettergipfel an ihrer echten Stelle (OSM): Turm, Nadel, Scheibe, Kegel nach dem Namen
ng = 0
for p in net['rocks']['peak']:
    nm, x, z = p[0], p[1], p[2]
    if not nm or p[4] != 'peak' or nm in ('Barbarine',): continue
    ot = ort(x, z)
    if sicht(x, z, 2) > 890 and ot not in (2, 4, 5, 6, 8, 12, 13): continue
    L = [o for i in (-1, 0, 1) for j in (-1, 0, 1) for o in GR.get((int(x // 30) + i, int(z // 30) + j), ())]
    if not L: continue  # Kuppen ohne Fels (Bergnamen)
    if nm in ('Pfaffenstein', 'Quirl', 'Gohrisch', 'Papststein', 'Lilienstein', 'Königstein', 'Kleinhennersdorfer Stein') or 'berg' in nm or 'hübel' in nm: continue
    nb = max(L, key=lambda o: -math.hypot(o[0] - x, o[1] - z)); h0 = min(hh(x + 9 * math.cos(a), z + 9 * math.sin(a)) for a in np.linspace(0, 6.28, 8))
    l = nm.lower(); form = 2 if 'nadel' in l or 'spitze' in l else 3 if any(s in l for s in ('kopf', 'kappe', 'wächter', 'zwerg', 'papst', 'kelch')) else 1
    r = 2.6 if form == 2 else 3.2 + rnd.random() * 1.8; e = 2.0 if 'scheibe' in l else 1.0 + rnd.random() * 0.4
    H = max(7, min(ORT[ot][3][0] * (0.8 + rnd.random() * 0.35), 38)); top = h0 + H
    if fein10(x, z): um = max(hh(x + d * math.cos(a), z + d * math.sin(a)) for d in (0, 8, 16) for a in np.linspace(0, 6.28, 9)); top = max(um + 1, min(top, um + 9))
    fe = fein(sicht(x, z, 2, 330), sicht(x, z, 1, 220), ot)
    if innen(nb, x, z, 1.0):  # Gipfel sitzt auf einem Block der Wand: diesen Block zum Turm machen
        f0 = nb[7] >> 4 & 15
        if f0 in (0, 1): nb[7] = nb[7] & ~0xF0 | form << 4; nb[5] += 1.5 + rnd.random() * 4; ng += 1
        continue
    if setze(x, z, r * e, r, rnd.random() * 3.1, top, ot, form, fe, 0.45): ng += 1

A = []
for x, z, a, b, hd, top, foot, fl, sd in OUT:
    hd = math.atan2(math.sin(hd), math.cos(hd)); A += [round(x * 2), round(z * 2), round(a * 10), round(b * 10), round(hd * 1000), round(top * 10), round(foot * 10), fl, sd]

# ---- Sturzblöcke am Wandfuß (nur nah am Weg sichtbar), Halbmesser in m, frei von Wegen und nicht in einem Block
ST = []
for o in OUT:
    q = o[7] >> 8; ot = o[7] & 15
    if q > 1: continue
    gross = ot in (3, 7)
    for _ in range(int(rnd.random() * (1.6 if q else 3.0) + (0.6 if gross else 0))):
        t = rnd.random() * 6.283; d = 1.12 + rnd.random() * 0.5; c = math.cos(t) * (o[2] * d + 1); s = math.sin(t) * (o[3] * d + 1); sh = math.sin(o[4]); ch = math.cos(o[4])
        x = o[0] + sh * c + ch * s; z = o[1] + ch * c - sh * s; r = 0.35 + rnd.random() ** 2.4 * (3.2 if gross else 2.3)
        if hh(x, z) > o[6] + 4 or wfrei(x, z) < r * 1.7 - 1.0: continue
        if any(innen(p, x, z, 0.2) for i in (-1, 0, 1) for j in (-1, 0, 1) for p in GR.get((int(x // 30) + i, int(z // 30) + j), ())): continue
        ST += [round(x * 2), round(z * 2), round(r * 100)]
# ---- Gelände unter den Wänden: Netzpunkte unter und dicht vor einem Block auf Fußhöhe, dicht dahinter auf Höhe der Hochfläche. Der Sprung liegt so im Block und nicht als Rampe davor
HB = HF.copy(); nu = no = 0; tief = {}; hoch = {}
for o, nx, nz, hl, hu in BANK:
    x, z, a, b, hd, top, foot = o[:7]; r = math.hypot(a + 5, b + 11); tx, tz = nz, -nx
    for j in range(max(0, math.ceil((z - r - ZF) / CF)), min(NZF, int((z + r - ZF) / CF) + 1)):
        for i in range(max(0, math.ceil((x - r - XF) / CF)), min(NXF, int((x + r - XF) / CF) + 1)):
            dx = XF + i * CF - x; dz = ZF + j * CF - z; q = dx * nx + dz * nz; l = abs(dx * tx + dz * tz)
            if l > a + 4: continue
            if -b - 9 < q < 0.45 * b: tief[(j, i)] = min(tief.get((j, i), 1e9), hl + 0.3)
            elif 0.45 * b <= q < b + 7 and l < a + 1: hoch[(j, i)] = max(hoch.get((j, i), -1e9), min(hu - 0.3, top - 1.0))
# Wege behalten ihre echte Höhe: ein Netzpunkt im Abstand d darf höchstens 0,25 d über oder unter die Höhe des nächsten Wegs verschoben werden (Weg am Wandfuß: Punkt darf runter, Weg auf der Kante: nicht)
_g = np.load(sys.argv[2])['h'].astype(float) / 10 - net['Y0'] if len(sys.argv) > 2 else None
def hweg(x, z):
    if _g is not None:
        u = (x - XF) / 5; w = (z - ZF) / 5; i = int(u); j = int(w); q = _g[j:j + 2, i:i + 2]
        if q.shape == (2, 2) and q.min() > -250: return float((q[0, 0] * (1 - u + i) + q[0, 1] * (u - i)) * (1 - w + j) + (q[1, 0] * (1 - u + i) + q[1, 1] * (u - i)) * (w - j))
    return hh(x, z)
def grenze(x, z):  # (tiefste, höchste) erlaubte Höhe
    lo, ho = -1e9, 1e9
    for a in (-1, 0, 1):
        for c in (-1, 0, 1):
            for s in WG.get((int(x // 24) + a, int(z // 24) + c), ()):
                dx = s[2] - s[0]; dz = s[3] - s[1]; l = dx * dx + dz * dz; t = 0 if l == 0 else max(0, min(1, ((x - s[0]) * dx + (z - s[1]) * dz) / l)); px = s[0] + dx * t; pz = s[1] + dz * t; d = math.hypot(x - px, z - pz)
                if d < 15: y = hweg(px, pz); lo = max(lo, y - 0.25 * d - 0.2); ho = min(ho, y + 0.25 * d + 0.2)
    return lo, ho
for (j, i), v in hoch.items():
    if (j, i) in tief or v <= HB[j, i]: continue
    v = min(v, HB[j, i] + 12, max(HB[j, i], grenze(XF + i * CF, ZF + j * CF)[1]))
    if v > HB[j, i]: HB[j, i] = v; no += 1
for (j, i), v in tief.items():
    v = max(v, min(HB[j, i], grenze(XF + i * CF, ZF + j * CF)[0]))
    if v < HB[j, i]: HB[j, i] = v; nu += 1
v = np.clip(np.round((HB + net['Y0'] - BF) / SF), 0, 65535).astype(np.uint16); Image.fromarray(np.dstack([v >> 8, v & 255, 0 * v]).astype(np.uint8), 'RGB').save(os.path.join(Q, 'sax', 'dem10.png'), optimize=True)
print('Gelände an Wänden: Punkte tiefer', nu, 'höher', no, '| Kanten ohne Stufe ausgelassen', ohne)
for i, o in enumerate(ORT):
    J = [q[1] for q in STUFE if q[0] == i]
    if J: print(f'  gemessene Wandhöhe {o[0]:26s} 10/50/90 % {np.percentile(J, [10, 50, 90]).round(1)} m')
b64 = lambda v: base64.b64encode(np.array(v, dtype='<i2').tobytes()).decode()
net['fels2'] = {'n': len(OUT), 'd': b64(A), 'st': b64(ST)}
json.dump(net, open(P, 'w'), separators=(',', ':'))
print('Kanten', len(K), 'Blöcke', len(OUT), 'Gipfel', ng, 'Sturzblöcke', len(ST) // 3, 'Bytes', len(net['fels2']['d']))
print('Feinheit', {f: sum(1 for o in OUT if o[7] >> 8 == f) for f in (0, 1, 2)}, 'Form', {f: sum(1 for o in OUT if o[7] >> 4 & 15 == f) for f in range(6)})
for i, o in enumerate(ORT):
    B = [q for q in OUT if q[7] & 15 == i]
    if B: print(f'{o[0]:26s} {len(B):5d} Blöcke  Höhe {np.percentile([q[5]-q[6]-1.5 for q in B],[10,50,90]).round(1)}  Breite {np.percentile([q[2]*2 for q in B],[10,50,90]).round(1)}  Kanten {stat.get(o[0])}')
