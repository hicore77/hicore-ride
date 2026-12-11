#!/usr/bin/env python3
"""0.208.0 Radweg-Inseln anschließen: kurze Verbindungsstücke an regionen/nord/rad.json anhängen.
Gemessen im Spiel (Inseln je Rad, nächster Knoten des großen Netzes, Schnipsel wie tests/tradinsel_snip.js): fünf Inseln enden 3–4 m neben
einem Netzknoten, ohne verbunden zu sein (Knoten werden im Spiel erst unter 0,9 m zusammengelegt, lose Enden neben Hauptstraßen schnappt
OLD_RADSNAP nicht an). Je Insel ein gerades Radwegstück von Knoten zu Knoten (Enden genau auf den Knoten, kind w, Klasse 13, 2,5 m, Asphalt).
Nach einem Neulauf von region_rad.py erneut ausführen (doppelte Stücke werden erkannt), danach tests/tnetpre_bau.js und build_gpu.py."""
import json, base64, struct, os, sys
P = os.path.join(os.path.dirname(__file__), '..', 'regionen', 'nord', 'rad.json')
# (Name, Inselknoten, Netzknoten), Spielkoordinaten in m
CON = [
    ('Hertigswalde (2,8 km Radweg)', (-29689.5, -12039.0), (-29686.5, -12039.5)),
    ('Chřibská', (-17857.5, -1036.5), (-17854.5, -1036.0)),
    ('Weigsdorf-Köblitz', (-18674.0, -27230.0), (-18677.24, -27227.64)),
    ('bei Ottendorf', (-32012.5, -8160.5), (-32012.5, -8156.5)),
    ('Seifhennersdorf', (-8826.5, -9150.0), (-8826.0, -9146.5)),
]
R = json.load(open(P)); buf = bytearray(base64.b64decode(R['l']))
# vorhandene Linien lesen (Kopf <BBBBHH, Start <ii in halben Metern, dann <hh je Punkt)
o = 0; lines = []
while o < len(buf):
    k, w, sf, fl, n, rs = struct.unpack_from('<BBBBHH', buf, o); o += 8; x, z = struct.unpack_from('<ii', buf, o); o += 8; pts = [(x, z)]
    for _ in range(n - 1): dx, dz = struct.unpack_from('<hh', buf, o); o += 4; x += dx; z += dz; pts.append((x, z))
    lines.append(pts)
assert len(lines) == R['n'], (len(lines), R['n'])
have = {(p[0], p[-1]) for p in lines if len(p) == 2}
add = 0
for nm, a, b in CON:
    A = (int(round(a[0] * 2)), int(round(a[1] * 2))); B = (int(round(b[0] * 2)), int(round(b[1] * 2)))
    if (A, B) in have or (B, A) in have: print('schon da:', nm); continue
    buf += struct.pack('<BBBBHH', 0 * 64 + 13, 25, 0, 0, 2, 0); buf += struct.pack('<ii', *A); buf += struct.pack('<hh', B[0] - A[0], B[1] - A[1]); add += 1; print('angeschlossen:', nm)
R['n'] += add; R['l'] = base64.b64encode(bytes(buf)).decode()
json.dump(R, open(P, 'w'), ensure_ascii=False, separators=(',', ':'))
print('Linien', R['n'], 'neu', add)
