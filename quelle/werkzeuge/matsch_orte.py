#!/usr/bin/env python3
"""0.460.0 Matschstellen einer Welt speichern (Modul WPF in quelle/gpu/src.html, Liste ZGNET.nass).

Aufruf: python3 quelle/werkzeuge/matsch_orte.py sax|zittau AUSGABE.json
        (AUSGABE.json schreibt tests/tmatsch_orte_snip.js nach DIR/out/, Aufruf dort im Kopf), danach build_gpu.py
Schreibt quelle/sax/nass.json oder quelle/zg2/nass.json: [[x, z, Richtung, Art], …], Art 1 offen an Bach oder Senke,
2 nasser Wald, 3 trocknet im Sommer aus. Das Gravelparadies hat seine Liste in gwelt/net.json (gravelwelt_bau.py).
"""
import collections, json, os, sys

welt, datei = sys.argv[1:3]
Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
o = json.load(open(datei))
ziel = os.path.join(Q, {'sax': 'sax', 'zittau': 'zg2'}[welt], 'nass.json')
json.dump(o['nass'], open(ziel, 'w'), separators=(',', ':'))
print(ziel, len(o['nass']), 'Stellen', dict(collections.Counter(n[3] for n in o['nass'])), os.path.getsize(ziel), 'Byte')
for n, km, lose, z in o['runden']:
    print('%-42s %6.1f km, lose %5.1f km, %2d Stellen' % (n, km, lose, z))
