#!/usr/bin/env python3
# 0.462.0 Höhenmeter der festen Runden (up in RD_DEF, quelle/gpu/src.html) nach einer Änderung an den Höhen neu eintragen. Aufruf: python3 runden_hm.py trundenhm_snip.json   (aus tests/trundenhm_snip.js)
import json, os, re, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gpu', 'src.html'); s = open(p, encoding='utf8').read(); q = json.load(open(sys.argv[1])); n = 0
for i, (alt, neu, km, kn) in q['o'].items():
    if abs(alt - neu) < 5: continue
    m = re.search(r"\{id:'%s',[^\n]*?\bup:(\d+)" % re.escape(i), s)
    if not m or int(m.group(1)) != alt: print('nicht gefunden', i, alt, neu); continue
    s = s[:m.start(1)] + str(neu) + s[m.end(1):]; n += 1; print('%-14s %5d → %5d Hm%s' % (i, alt, neu, '' if abs(km - kn) < .15 else '  LÄNGE %s statt %s km' % (kn, km)))
open(p, 'w', encoding='utf8').write(s); print(n, 'Runden geändert', 'fehlt:', q['fehlt'])
