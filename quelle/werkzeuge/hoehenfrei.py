#!/usr/bin/env python3
# 0.38x Brücken und Unterführungen im ganzen Dreiländereck (Heiko 27.12.2026: „das ist keine Kreuzung, sondern dort ist, glaube ich, eigentlich eine Brücke“, B 178 bei Liebesdörfel).
# Findet alle Kreuzungen zweier Verkehrswege, die in OpenStreetMap nicht auf einer Höhe liegen (bridge/tunnel/layer über Overture Maps), ordnet sie dem Netz im Spiel zu und legt fest, wer oben liegt,
# wer sich bewegt (oben anheben / unten einschneiden), welche Wegstücke fehlen (Brücke, Stück unter der Straße). Die Höhen selbst rechnet das Spiel (hfApply in gpu/src.html).
# Aufruf:  hoehenfrei.py kreuz   /tmp/ov/seg.parquet → /tmp/arb/kreuz2.json (alle höhenfreien Kreuzungen, Quelle © OpenStreetMap-Mitwirkende, ODbL, über Overture Maps)
#          (Spielnetz: tests/thf_netz_snip.js in tbau.js → out/thf_netz.json)
#          hoehenfrei.py bau <thf_netz.json>  → regionen/nord/hf0.json, Liste /tmp/arb/hf_liste.json (jede Kreuzung mit Behandlung oder Grund)
#          hoehenfrei.py profil <thf_profil.json>  → regionen/nord/hf.json (Höhen je Kreuzung; Ausgabe von tests/thf_profil_snip.js)
#          hoehenfrei.py rampen <thf_rampen.json>  → hf.json um die Höhen angeschlossener Wege ergänzen (tests/thf_rampen_snip.js)
#          hoehenfrei.py luecken [plus] <lu.json …>  → hf.json Schlüssel g: befahrbare Strecken ohne gezeichneten Belag (tests/tfrei_luecke_snip.js)
#          hoehenfrei.py gleis <g.json>  → hf.json Schlüssel u: Wege, die ein Gleis auf gleicher Höhe queren (tests/tfrei_gleis_snip.js, Bau ohne u)
import json, math, sys, os, collections
LAT0, LON0 = 50.85, 14.74; KX = 111320 * math.cos(math.radians(LAT0)); KZ = 111320
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'regionen', 'nord', 'hf0.json')

def kreuz(ov='/tmp/ov/seg.parquet', ziel='/tmp/arb/kreuz2.json'):
    import pyarrow.parquet as pq, shapely
    from shapely import STRtree
    from shapely.ops import substring
    S = []
    for r in pq.read_table(ov, columns=['id', 'subtype', 'class', 'subclass', 'names', 'routes', 'road_flags', 'level_rules', 'connectors', 'geometry']).to_pylist():
        if r['subtype'] != 'road': continue
        g = shapely.from_wkb(r['geometry'])
        if g.geom_type != 'LineString' or len(g.coords) < 2: continue
        L = shapely.LineString([((x - LON0) * KX, (LAT0 - y) * KZ) for x, y in g.coords])
        ref = ''
        for q in r['routes'] or []:
            if q.get('ref') and (not ref or len(q['ref']) < len(ref)): ref = q['ref']
        S.append(dict(id=r['id'], c=r['class'], sub=r['subclass'], L=L, nm=(r['names'] or {}).get('primary') or '', ref=ref, cn={c['connector_id']: c['at'] for c in r['connectors'] or []},
                      fl=[(f['between'] or [0, 1], set(f['values'] or [])) for f in r['road_flags'] or []], lv=[(f['between'] or [0, 1], f['value']) for f in r['level_rules'] or []]))
    def at(s, f):
        b = t = l = 0; iv = None
        for bt, v in s['fl']:
            if bt[0] - 1e-6 <= f <= bt[1] + 1e-6:
                if 'is_bridge' in v: b = 1; iv = bt
                if 'is_tunnel' in v: t = 1; iv = bt
        for bt, v in s['lv']:
            if bt[0] - 1e-6 <= f <= bt[1] + 1e-6: l = v
        return b, t, (1 if b and l <= 0 else -1 if t and l >= 0 else l), iv
    I = STRtree([s['L'] for s in S]).query([s['L'] for s in S], predicate='intersects'); out = []
    # Verlauf über Segmentgrenzen hinweg: an den Enden das geradeste Anschlussstück anhängen
    EN = collections.defaultdict(list)
    for i, s in enumerate(S):
        P = s['L'].coords; EN[(round(P[0][0], 1), round(P[0][1], 1))].append((i, 0)); EN[(round(P[-1][0], 1), round(P[-1][1], 1))].append((i, 1))
    def lang(i, f0, R=170):   # Linie ± R m um die Stelle, ggf. mit Nachbarstücken; liefert Punkte und die Lage der Stelle
        s = S[i]; L = s['L']; a = f0 * L.length; P = list(L.coords); used = {i}
        def weiter(P, ende, rest):
            while rest > 0:
                p, q = (P[-1], P[-2]) if ende else (P[0], P[1]); hx, hz = p[0] - q[0], p[1] - q[1]; hl = math.hypot(hx, hz) or 1; best = None
                for j, e in EN[(round(p[0], 1), round(p[1], 1))]:
                    if j in used: continue
                    Q = list(S[j]['L'].coords); Q = Q[::-1] if e else Q; vx, vz = Q[1][0] - Q[0][0], Q[1][1] - Q[0][1]; vl = math.hypot(vx, vz) or 1; c = (hx * vx + hz * vz) / hl / vl + (0.1 if S[j]['c'] == s['c'] else 0)
                    if c > 0.8 and (best is None or c > best[0]): best = (c, j, Q)
                if not best: return P
                used.add(best[1]); P = P + best[2][1:] if ende else best[2][:0:-1] + P; rest -= S[best[1]]['L'].length
            return P
        n0 = len(P); P = weiter(P, 1, R - (L.length - a)); P2 = weiter(P, 0, R - a); add = shapely.LineString(P2[:len(P2) - len(P) + 1]).length if len(P2) > len(P) else 0
        G = shapely.LineString(P2); m = add + a; lo = max(0, m - R); return [(round(x, 2), round(z, 2)) for x, z in substring(G, lo, min(G.length, m + R)).coords], m - lo
    for a, b in zip(*I):
        if a >= b: continue
        A, B = S[a], S[b]; X = A['L'].intersection(B['L'])
        for p in (X.geoms if hasattr(X, 'geoms') else [X]):
            if p.geom_type != 'Point': continue
            fa = A['L'].project(p, normalized=True); fb = B['L'].project(p, normalized=True); qa = at(A, fa); qb = at(B, fb)
            if qa[2] == qb[2] or any(abs(A['cn'][k] - fa) * A['L'].length < 0.5 for k in set(A['cn']) & set(B['cn'])): continue
            def kurz(i, q, f):
                s = S[i]; L = s['L'].length; P, m = lang(i, f); iv = [round(m + (t - f) * L, 1) for t in q[3]] if q[3] else None
                return dict(c=s['c'], sub=s['sub'], ref=s['ref'], nm=s['nm'], br=q[0], tu=q[1], l=q[2], iv=iv, len=round((q[3][1] - q[3][0]) * L, 1) if q[3] else 0, P=P, m=round(m, 1))
            o, u = (kurz(a, qa, fa), kurz(b, qb, fb)) if qa[2] > qb[2] else (kurz(b, qb, fb), kurz(a, qa, fa))
            out.append(dict(x=round(p.x, 1), z=round(p.y, 1), o=o, u=u))
    # Autobahn (nur gezeichnet): Linien an Knoten geteilt
    ab = []
    for s in S:
        if s['c'] != 'motorway': continue
        t = sorted({0.0, 1.0} | set(s['cn'].values()))
        for q, w in zip(t, t[1:]):
            g = substring(s['L'], q, w, normalized=True)
            if g.geom_type == 'LineString' and g.length > 1: ab.append(dict(link=s['sub'] == 'link', tu=at(s, (q + w) / 2)[1], P=[(round(x, 2), round(z, 2)) for x, z in g.coords]))
    json.dump(dict(k=out, ab=ab), open(ziel, 'w')); print('Kreuzungen', len(out), 'Autobahnstücke', len(ab))

if __name__ == '__main__' and sys.argv[1:2] == ['kreuz']: kreuz()

RANG = {'motorway': 0, 'trunk': 1, 'primary': 2, 'secondary': 3, 'tertiary': 4}
# von Hand entschieden (x, z, Grund): bleibt, wie es ist
AUS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hoehenfrei_aus.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hoehenfrei_aus.json')) else []

def bau(netz, quelle='/tmp/arb/kreuz2.json'):
    import shapely
    from shapely.ops import substring
    N = json.load(open(netz)); Q = json.load(open(quelle)); C = 20; GS = collections.defaultdict(list); GR = collections.defaultdict(list)
    def rast(G, P, v):
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            for cx in range(int(math.floor((min(a[0], b[0]) - 6) / C)), int(math.floor((max(a[0], b[0]) + 6) / C)) + 1):
                for cz in range(int(math.floor((min(a[1], b[1]) - 6) / C)), int(math.floor((max(a[1], b[1]) + 6) / C)) + 1): G[(cx, cz)].append((v, i, a, b))
    for s in N['src']: s.append([(s[8][i], s[8][i + 1]) for i in range(0, len(s[8]), 2)]); rast(GS, s[9], s)
    for r in N['r']:
        if r[5] >= 0: continue
        r.append([(r[9][i], r[9][i + 1]) for i in range(0, len(r[9]), 3)]); rast(GR, r[10], r)
    def nah(G, x, z, dx, dz, R, cmin=0.86):
        best = None
        for v, i, a, b in G.get((int(math.floor(x / C)), int(math.floor(z / C))), ()):
            ex, ez = b[0] - a[0], b[1] - a[1]; ll = ex * ex + ez * ez or 1e-9; t = max(0, min(1, ((x - a[0]) * ex + (z - a[1]) * ez) / ll)); d = math.hypot(x - a[0] - ex * t, z - a[1] - ez * t)
            if d < R and abs(ex * dx + ez * dz) / math.sqrt(ll) > cmin and (best is None or d < best[0]): best = (d, v, i)
        return best
    def lage(q):   # was liegt im Spiel auf dieser Linie?
        L = shapely.LineString(q['P']); m = q['m']
        def pt(t):
            p = L.interpolate(max(0, min(L.length, t))); a = L.interpolate(max(0, t - 3)); b = L.interpolate(min(L.length, t + 3)); l = math.hypot(b.x - a.x, b.y - a.y) or 1; return p.x, p.y, (b.x - a.x) / l, (b.y - a.y) / l
        x, z, dx, dz = pt(m); r = nah(GR, x, z, dx, dz, 5 if q['c'] in RANG or True else 5)
        if r and (q['c'] in RANG or r[0] < 1.5): return dict(art='r', L=L, m=m, d=(dx, dz), w=r[1][2], r=r[1])
        cov = {}
        for t in range(int(max(0, m - 90)), int(min(L.length, m + 90)) + 1): x_, z_, ex, ez = pt(t); s = nah(GS, x_, z_, ex, ez, 2.4); cov[t] = s
        t0 = min(cov, key=lambda t: abs(t - m)); g0 = g1 = t0
        if cov[t0]: s = cov[t0][1]; return dict(art='B' if s[6] else 'w', L=L, m=m, d=(dx, dz), w=s[3], s=s)
        while g0 in cov and not cov[g0]: g0 -= 1
        while g1 in cov and not cov[g1]: g1 += 1
        if g0 not in cov or g1 not in cov or g1 - g0 > 130: return dict(art='-', L=L, m=m, d=(dx, dz), einseitig=(g0 in cov) or (g1 in cov))
        def ende(t, gegen):   # genaues Ende der Spiellinie
            s = cov[t][1]; x_, z_, _, _ = pt(t); E = [s[9][0], s[9][-1]]; e = min(E, key=lambda p: math.hypot(p[0] - x_, p[1] - z_)); return e if math.hypot(e[0] - x_, e[1] - z_) < 7 else None, s
        a, s0 = ende(g0, g1); b, s1 = ende(g1, g0)
        if not a or not b: return dict(art='-', L=L, m=m, d=(dx, dz), einseitig=True, grund='Ende nicht gefunden')
        mid = [p for p in substring(L, g0 + 2.5, g1 - 2.5).coords] if g1 - g0 > 6 else []; s = s0 if s0[3] <= s1[3] else s1
        return dict(art='L', L=L, m=m, d=(dx, dz), w=s[3], s=s, P=[a] + [(round(p[0], 2), round(p[1], 2)) for p in mid] + [b], g=(g0, g1))
    def an(g, t): p = g['L'].interpolate(max(0, min(g['L'].length, t))); return [round(p.x, 1), round(p.y, 1)]
    def stueck(g, t0, t1): return [[round(x, 1), round(z, 1)] for x, z in shapely.LineString(substring(g['L'], max(0, t0), min(g['L'].length, t1)).coords).simplify(0.4).coords]
    K = []; LI = []; F = []; B = []; ABP = []
    X = []
    for i, q in enumerate(Q['k']):
        o, u = q['o'], q['u']; go, gu = lage(o), lage(u); mo, mu = o['c'] == 'motorway', u['c'] == 'motorway'
        if mo: go['art'] = 'A'; go['w'] = 11 if o['sub'] != 'link' else 5
        if mu: gu['art'] = 'A'; gu['w'] = 11 if u['sub'] != 'link' else 5
        X.append(dict(i=i, x=q['x'], z=q['z'], o=o, u=u, go=go, gu=gu, grund=None))
    def raus(e, g):
        if not e['grund']: e['grund'] = g
    for e in X:
        o, u, go, gu = e['o'], e['u'], e['go'], e['gu']; A, U = go['art'], gu['art']
        for (x, z, g) in AUS:
            if math.hypot(x - e['x'], z - e['z']) < 12: raus(e, g)
        if u['tu'] and u['c'] == 'motorway' and u['len'] > 1000: raus(e, 'Tunnel Königshainer Berge: die Autobahn ist dort nicht gezeichnet, oben läuft alles normal')
        elif A == '-' and U == '-': raus(e, 'beide Wege gibt es im Spiel nicht')
        elif A == '-': raus(e, 'der obere Weg fehlt im Spiel (es gibt nichts, was falsch kreuzt)')
        elif U == '-': raus(e, 'der untere Weg fehlt im Spiel (es gibt nichts, was falsch kreuzt)')
        elif A in 'wBL' and U in 'wBL' and not (A == 'B' and U != 'B'): raus(e, 'zwei Fuß-, Rad- oder Ortswege ohne gezeichnete Brücke: im Spiel ebenerdig, nichts steht im Weg')
    # Gehwege, die auf der Straßenbrücke selbst liegen, zählen zur Straße
    for e in X:
        if e['grund'] or e['go']['art'] != 'r' or e['o']['c'] in RANG: continue
        if any(f is not e and not f['grund'] and f['go']['art'] == 'r' and f['o']['c'] in RANG and math.hypot(f['x'] - e['x'], f['z'] - e['z']) < 14 for f in X): raus(e, 'Gehweg auf der Straßenbrücke, mit der Straße erledigt')
    akt = [e for e in X if not e['grund']]
    HF = {'footway': 3.7, 'path': 3.7, 'cycleway': 3.7, 'steps': 3.7, 'bridleway': 3.9, 'pedestrian': 3.9, 'track': 4.9, 'service': 4.9}
    for e in akt:
        o, u, go, gu = e['o'], e['u'], e['go'], e['gu']; A, U = go['art'], gu['art']; ok = {'r': 0, 'A': 1}.get(A, 2); uk = {'r': 0, 'A': 1}.get(U, 2); e['ok'] = ok; e['uk'] = uk
        h = 5.9 if u['c'] in ('motorway', 'trunk') else 5.7 if uk == 0 else HF.get(u['c'], 5.4)
        if ok == 2: h = 5.3 if uk < 2 else 3.5 if u['c'] in ('footway', 'path', 'cycleway', 'steps', 'bridleway', 'pedestrian') else 4.2 if u['c'] == 'track' else 4.7   # Steg über einen Weg: Durchfahrt 2,6 bis 3,8 m unter dem Träger
        e['h'] = h
        if ok == 2: m = 2
        elif uk == 2: m = 1
        elif ok == 1: m = 1
        elif uk == 1: m = 2
        else:
            mitweg = any(f is not e and f['go']['art'] == 'r' and f['go'].get('r') and go.get('r') and f['go']['r'][0] == go['r'][0] and f['gu']['art'] in 'wL' and math.hypot(f['x'] - e['x'], f['z'] - e['z']) < 75 for f in akt)
            m = 1 if mitweg or RANG[u['c']] > RANG.get(o['c'], 9) else 2
        e['mv'] = m
        # Brückenenden aus OSM, wenn länger als die Mindestlänge; Verlauf unten
        ends = 0
        if ok < 2 and o['iv'] and 40 < o['len'] < 420: ends = an(go, o['iv'][0]) + an(go, o['iv'][1])
        e['ends'] = ends; uw = gu['w'] / 2; e['ul'] = stueck(gu, gu['m'] - 45, gu['m'] + 45)
        if U == 'L' : F.append([gu['s'][1], gu['s'][2], round(gu['w'], 1), gu['s'][4], gu['s'][5], [round(v, 2) for p in gu['P'] for v in p]]); e['lücke'] = 'unten geschlossen'
    # Wegbrücken: Stücke oben (neu oder Lücke), beide Richtungsfahrbahnen zusammen
    ob = [e for e in akt if e['ok'] == 2]; done = set()
    for e in ob:
        if id(e) in done: continue
        go = e['go']; L = go['L']; grp = []
        for f in ob:
            if id(f) in done or f['go']['art'] != go['art']: continue
            p = shapely.Point(f['x'], f['z'])
            if L.distance(p) < 1.5 and math.hypot(f['x'] - e['x'], f['z'] - e['z']) < 60: grp.append((f, L.project(p)))
        for f, _ in grp: done.add(id(f))
        t0 = min(t - f['gu']['w'] / 2 - 13 for f, t in grp); t1 = max(t + f['gu']['w'] / 2 + 13 for f, t in grp)
        if e['o']['iv'] and e['o']['len'] < 150: t0 = min(t0, e['o']['iv'][0]); t1 = max(t1, e['o']['iv'][1])
        if e['u']['tu'] and e['u']['len'] < 120 and go['art'] == 'w': br = e['u']['len']   # Grünbrücke/kurzer Tunnel: breites Deck
        else: br = 0
        s = go['s']; t0 = max(0, t0); t1 = min(L.length, t1)
        if go['art'] == 'L':
            t0 = min(t0, go['g'][0] - 0.0); t1 = max(t1, go['g'][1] + 0.0)
        if go['art'] == 'B':   # Brücke gibt es schon: Enden der Spiellinie
            P = s[9]; pe = list(P[0]) + list(P[-1])
        else:
            a, b = an(go, t0), an(go, t1); pe = a + b; mid = stueck(go, t0, t1); B.append([s[1], s[2], round(go['w'], 1), s[4], s[5], [v for p in mid for v in p], round(br, 1)])
        for f, _ in grp: f['ends'] = [round(v, 1) for v in pe]; f['brücke'] = 'vorhanden' if go['art'] == 'B' else 'neu'
    for e in akt:
        o, u = e['o'], e['u']
        K.append([e['x'], e['z'], e['ok'], round(e['go']['d'][0], 3), round(e['go']['d'][1], 3), e['uk'], round(e['gu']['d'][0], 3), round(e['gu']['d'][1], 3), e['h'], e['mv'], round(e['gu']['w'] / 2, 2), e['ends'], [v for p in e['ul'] for v in p], [round(v, 1) for p in stueck(e['go'], e['go']['m'] - 30, e['go']['m'] + 30) for v in p] if 1 in (e['ok'], e['uk']) else 0])
    # Autobahn: nur Stücke im Umkreis der Kreuzungen
    AP = [(e['x'], e['z']) for e in akt if 1 in (e['ok'], e['uk'])]; XL = []
    for s in Q['ab']:
        if s['tu'] and shapely.LineString(s['P']).length > 1000: continue
        L = shapely.LineString(s['P']); near = [L.project(shapely.Point(p)) for p in AP if L.distance(shapely.Point(p)) < 330]
        if not near: continue
        t0 = max(0, min(near) - 330); t1 = min(L.length, max(near) + 330)
        # lange Stücke ohne Kreuzung dazwischen weglassen
        T = sorted(near); cuts = [(t0, None)]; seg = []; a = max(0, T[0] - 330); b = min(L.length, T[0] + 330)
        for t in T[1:]:
            if t - 330 > b: seg.append((a, b)); a = t - 330
            b = min(L.length, t + 330)
        seg.append((a, b))
        for a, b in seg:
            G = substring(L, a, b)
            if G.geom_type == 'LineString' and G.length > 5: XL.append([1 if s['link'] else 0, [v for p in shapely.LineString(G.coords).simplify(0.15).coords for v in (round(p[0], 1), round(p[1], 1))]])
    # Bahnkreuzungen der Hauptstraßen: Höhe bleibt
    json.dump(dict(k=K, x=XL, b=B, f=F), open(OUT, 'w'), separators=(',', ':')); 
    n = lambda q: (q['ref'] + ' ' + q['nm']).strip() or q['c']
    json.dump([dict(i=e['i'], x=e['x'], z=e['z'], oben=n(e['o']), oc=e['o']['c'], unten=n(e['u']), uc=e['u']['c'], art=e['go']['art'] + '/' + e['gu']['art'], behandlung=None if e['grund'] else {1: 'oben angehoben', 2: 'unten eingeschnitten'}[e['mv']], brücke=e.get('brücke'), lücke=e.get('lücke'), grund=e['grund']) for e in X], open('/tmp/arb/hf_liste.json', 'w'), ensure_ascii=False, indent=0)
    print('Kreuzungen', len(X), 'behandelt', len(K), 'Autobahnstücke', len(XL), 'Wegbrücken neu', len(B), 'Lücken unten', len(F), 'Datei', os.path.getsize(OUT)); print(collections.Counter(e['grund'] for e in X if e['grund'])); print(collections.Counter((e['go']['art'] + '/' + e['gu']['art'], e['mv']) for e in akt))

if __name__ == '__main__' and sys.argv[1:2] == ['bau']: bau(sys.argv[2])


def profil(sitzung):   # Höhen rechnen lassen: laufende tbau.js-Sitzung (W=zittau, PRE='window.OLD_HF=1') im Ordner sitzung
    import time; name = 'hf_profil_%d' % time.time()   # jede Datei wird in der Sitzung nur einmal gelesen
    w = os.path.dirname(os.path.abspath(__file__)); aus = os.path.join(sitzung, 'out', name + '.json'); tmp = os.path.join(sitzung, name + '.tmp')
    if os.path.exists(aus): os.remove(aus)
    open(tmp, 'w').write('window.__HFK=' + open(OUT).read() + ';\n' + open(os.path.join(w, '..', 'tests', 'thf_profil_snip.js')).read())
    os.replace(tmp, os.path.join(sitzung, 'in', name + '.js'))
    for _ in range(150):
        if os.path.exists(aus) and os.path.getsize(aus): break
        time.sleep(0.2)
    time.sleep(0.5); r = json.load(open(aus))
    if 'fehler' in r: sys.exit(r['fehler'])
    ziel = os.path.join(os.path.dirname(OUT), 'hf.json'); hf = r['hf']
    if os.path.exists(ziel): alt = json.load(open(ziel)); hf['r'] = alt.get('r', []); hf['g'] = alt.get('g', []); hf['u'] = alt.get('u', [])   # Rampen einmündender Wege und Belaglücken behalten
    json.dump(hf, open(ziel, 'w'), separators=(',', ':'), ensure_ascii=False)
    tief = [b for b in r['B'] if b['nach'] < b['h'] - 0.25]
    print('Kreuzungen', len(r['B']), 'ausgelassen', r['aus'], 'zu niedrig', tief, 'steil', r['steil'], os.path.getsize(ziel), 'Bytes')


if __name__ == '__main__' and sys.argv[1:2] == ['profil']: profil(sys.argv[2])


def rampen(ergebnis):   # Ausgabe von tests/thf_rampen_snip.js (Bau mit hf.json) übernehmen, danach neu bauen
    ziel = os.path.join(os.path.dirname(OUT), 'hf.json'); hf = json.load(open(ziel)); r = json.load(open(ergebnis)); hf['r'] = r['r']
    json.dump(hf, open(ziel, 'w'), separators=(',', ':'), ensure_ascii=False); print(r['st'], os.path.getsize(ziel), 'Bytes')


if __name__ == '__main__' and sys.argv[1:2] == ['rampen']: rampen(sys.argv[2])


def luecken(*ergebnisse):   # Ausgaben von tests/tfrei_luecke_snip.js (liste:1): befahrbare Strecken ohne gezeichneten Belag. Bau OHNE g: Liste neu; erstes Wort 'plus' (Bau mit g): neue Stellen anhängen, an beiden Enden 1 m länger
    ziel = os.path.join(os.path.dirname(OUT), 'hf.json'); hf = json.load(open(ziel)); m = 0; plus = ergebnisse[:1] == ('plus',); g = hf.get('g', []) if plus else []; ergebnisse = ergebnisse[plus:]
    for e in ergebnisse:
        for w, sf, c, kind, L, inf, wid, P in json.load(open(e))['G']:
            Q = [P[0:2]]   # Punkte auf der Geraden weglassen, Stücke höchstens 6 m
            for i in range(2, len(P) - 2, 2):
                a, b, n = Q[-1], P[i:i + 2], P[i + 2:i + 4]; l1 = math.hypot(b[0] - a[0], b[1] - a[1]); l2 = math.hypot(n[0] - a[0], n[1] - a[1])
                if l1 < 0.3: continue
                ab = abs((n[0] - a[0]) * (b[1] - a[1]) - (n[1] - a[1]) * (b[0] - a[0])) / (l2 or 1)
                if l2 > 6 or ab > 0.05: Q.append(b)
            if math.hypot(P[-2] - Q[-1][0], P[-1] - Q[-1][1]) > 0.2: Q.append(P[-2:])
            if len(Q) < 2: continue
            if plus:
                for k, n in ((0, 1), (-1, -2)): dx, dz = Q[k][0] - Q[n][0], Q[k][1] - Q[n][1]; l = math.hypot(dx, dz) or 1; Q[k] = [round(Q[k][0] + dx / l, 1), round(Q[k][1] + dz / l, 1)]
            g.append([kind, c, w, sf, 0, [v for q in Q for v in q]]); m += L
    hf['g'] = g; json.dump(hf, open(ziel, 'w'), separators=(',', ':'), ensure_ascii=False); print(len(g), 'Stellen', round(m), 'm', os.path.getsize(ziel), 'Bytes')


if __name__ == '__main__' and sys.argv[1:2] == ['luecken']: luecken(*sys.argv[2:])


def gleis(ergebnis):   # Ausgabe von tests/tfrei_gleis_snip.js: Übergänge, an denen das Gleisbett im Weg steht
    ziel = os.path.join(os.path.dirname(OUT), 'hf.json'); hf = json.load(open(ziel)); r = json.load(open(ergebnis)); hf['u'] = r['u']
    json.dump(hf, open(ziel, 'w'), separators=(',', ':'), ensure_ascii=False); print(r['st'], len(hf['u']), 'Übergänge', os.path.getsize(ziel), 'Bytes')


if __name__ == '__main__' and sys.argv[1:2] == ['gleis']: gleis(sys.argv[2])
