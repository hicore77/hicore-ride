#!/usr/bin/env python3
"""0.426.0/0.439.0 Plätze für die Bodenwellen (Modul KUP in quelle/gpu/src.html, KUP_DEF) aus den Messfahrten wählen.

Aufruf: python3 quelle/werkzeuge/kuppen_wahl.py [--ab 250] [--staemme runden.json] teil1.json teil2.json …
        (die JSON-Dateien schreibt tests/tkup_orte_snip.js nach DIR/out/, runden.json schreibt tests/tast_runden_snip.js)
Ausgabe: wie viele Sprünge jede Runde bekommt, dann die Zeile für KUP_DEF.

Bedingungen: mindestens 43 km/h, 28 m neben Kreuzungen, auf 30 m gerade (höchstens 0,14 rad), 3 bis 17 % bergab,
Weg mindestens 1,9 m breit, kein Gras und keine Platten (Beläge RAUS), nicht auf Brücken, neben Straßen, Bahnen oder Häusern,
Wellen mindestens --ab Meter auseinander und mindestens STAMM Meter neben jedem Baumstamm (AST).
Zweiter Durchgang: Runden, die danach weniger als einen Sprung je SOLL km haben, bekommen auch Stellen ab 40 km/h,
wenn --fuellen gesetzt ist (Dreiländereck; in der Sächsischen Schweiz nicht nötig).
"""
import argparse, collections, json, math

RAUS = (8, 10, 11, 14, 15)
STAMM = 100
SOLL = 10

ap = argparse.ArgumentParser()
ap.add_argument('teile', nargs='+')
ap.add_argument('--ab', type=float, default=250, help='Mindestabstand zweier Wellen in m')
ap.add_argument('--staemme', help='Ausgabe von tast_runden_snip.js: Abstand zu den Baumstämmen halten')
ap.add_argument('--fuellen', action='store_true', help='Runden mit wenigen Sprüngen auch ab 40 km/h füllen')
A = ap.parse_args()
AB = A.ab

runden = []
for t in A.teile:
    runden += json.load(open(t))['r']
runden.sort(key=lambda r: r['km'])
staemme = {(s[1], s[2]) for r in json.load(open(A.staemme))['r'] for s in r['s']} if A.staemme else set()


def punkte(r, vmin):
    for p in r['s']:
        s, x, z, h, v, g, dn, kr, sf, w = p[:10]
        if v < vmin or dn < 28 or kr > .14 or g < (3 if vmin >= 43 else 1) or g > 17 or w < 1.9 or sf in RAUS:
            continue
        if len(p) > 10 and p[10]:
            continue
        yield (x, z, h, v, g, kr)


def note(c):
    """beste zuerst: schnell, gerade, rund 8 % Gefälle"""
    return -(min(c[3], 50) - c[5] * 60 - abs(c[4] - 8) * 0.4)


feld = collections.defaultdict(list)
wahl = []


def nahe(x, z):
    i, j = int(x // AB), int(z // AB)
    return [a for di in (-1, 0, 1) for dj in (-1, 0, 1) for a in feld[(i + di, j + dj)]]


def nimm(kand):
    n = 0
    for c in sorted(kand, key=note):
        if any(math.hypot(c[0] - a[0], c[1] - a[1]) <= AB for a in nahe(c[0], c[1])):
            continue
        if any(abs(c[0] - a[0]) < STAMM and abs(c[1] - a[1]) < STAMM for a in staemme):
            continue
        wahl.append(c)
        feld[(int(c[0] // AB), int(c[1] // AB))].append(c)
        n += 1
    return n


def spruenge(r):
    km, last = [], -99
    for p in r['s']:
        for a in nahe(p[1], p[2]):
            if math.hypot(p[1] - a[0], p[2] - a[1]) < 3 and math.cos(p[3] - a[2]) > .7 and p[0] - last > 30 and p[4] > 40:
                last = p[0]
                km.append(round(p[0] / 1000, 2))
    return km


nimm(c for r in runden for c in punkte(r, 43))
if A.fuellen:
    print('nachgefüllt:', sum(nimm(punkte(r, 40)) for r in runden if len(spruenge(r)) < max(1, r['km'] / SOLL)))

summe = 0
for r in runden:
    km = spruenge(r)
    summe += len(km)
    print(r['id'], r['n'], r['km'], 'km:', len(km), km)
print(len(runden), 'Runden,', len(wahl), 'Wellen, im Mittel alle', round(sum(r['km'] for r in runden) / max(1, summe), 1), 'km ein Sprung')
print('[' + ','.join('[%s,%s,%s]' % (round(c[0], 1), round(c[1], 1), round(c[2], 2)) for c in sorted(wahl)) + ']')
