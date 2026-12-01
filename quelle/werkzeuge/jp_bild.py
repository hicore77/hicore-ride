#!/usr/bin/env python3
"""0.54.0: Draufsicht Kreuzungsflächen (alt: Bänder + runder Fleck, neu: Bänder gekappt + Kreuzungsfläche) aus tests/tjpplan.js-JSON.
Aufruf: python3 jp_bild.py plan.json ausgabe.png [fenster_m]"""
import json, sys, math
from PIL import Image, ImageDraw, ImageFont

P = json.load(open(sys.argv[1]))
if len(sys.argv) > 5:  # Flächen aus dem Spiel (tests/tjp.js OUT=…) statt offline gerechnet
    G = json.load(open(sys.argv[5])); P['J0'] = P['J']; P['J'] = [dict(x=q['x'], z=q['z'], ring=q['ring'], arms=[]) for q in G['J'] if q['k'] == 'j']; P['F'] = [dict(area=0, ring=q['ring']) for q in G['J'] if q['k'] == 'f']; P['cut'] = G['cut']
OUT = sys.argv[2]; WIN = float(sys.argv[3]) if len(sys.argv) > 3 else 90
AMAX = float(sys.argv[4]) if len(sys.argv) > 4 else 1200
S = 6.0; PX = int(WIN * S)
EDG = {e['k']: e for e in P['edges']}; CUT = dict((k, d) for k, d in P['cut'])
GRASS = (104, 140, 78); ASPH = (78, 82, 88); ASPH2 = (92, 96, 102); PAVE = (176, 160, 136); LINE = (240, 240, 240)

def poly_inside(ring, x, z):
    ins = False; n = len(ring); j = n - 1
    for i in range(n):
        a = ring[i]; b = ring[j]
        if (a[2] > z) != (b[2] > z) and x < (b[0] - a[0]) * (z - a[2]) / ((b[2] - a[2]) or 1e-9) + a[0]: ins = not ins
        j = i
    return ins

def resample(Pts, d0, d1):
    """Punkte von Bogenlänge d0 bis L-d1, Randpunkte genau eingesetzt; jeweils (x,z,tx,tz)"""
    cl = [0.0]
    for i in range(1, len(Pts)): cl.append(cl[-1] + math.hypot(Pts[i][0] - Pts[i - 1][0], Pts[i][1] - Pts[i - 1][1]))
    L = cl[-1]; s0, s1 = d0, L - d1
    if s1 - s0 < 0.3: return []
    def at(s):
        i = 0
        while i < len(Pts) - 2 and cl[i + 1] < s: i += 1
        a, b = Pts[i], Pts[i + 1]; l = (cl[i + 1] - cl[i]) or 1; t = max(0, min(1, (s - cl[i]) / l))
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, (b[0] - a[0]) / l, (b[1] - a[1]) / l)
    out = [at(s0)]
    for i in range(len(Pts)):
        if s0 + 0.2 < cl[i] < s1 - 0.2: out.append(at(cl[i]))
    out.append(at(s1)); return out

def panel(site, new):
    im = Image.new('RGB', (PX, PX), GRASS); g = ImageDraw.Draw(im)
    cx, cz = site['x'], site['z']
    T = lambda x, z: ((x - cx) * S + PX / 2, (z - cz) * S + PX / 2)
    near = lambda pts: any(abs(p[0] - cx) < WIN and abs(p[1] - cz) < WIN for p in pts)
    Js = [J for J in P['J'] if abs(J['x'] - cx) < WIN and abs(J['z'] - cz) < WIN]
    loop = set(P['onLoop'])
    bands = []
    for e in P['edges']:
        pts = [(q[0], q[2] if len(q) > 2 and False else q[1]) for q in e['P']]
        pts = [(q[0], q[1]) for q in e['P']]
        if not near(pts): continue
        hw = e['w'] / 2
        if new and e['k'] not in loop:
            d0 = CUT.get('%d:0' % e['k'], 0); d1 = CUT.get('%d:1' % e['k'], 0)
            d0 = max(0, d0 - 0.5) if d0 else 0; d1 = max(0, d1 - 0.5) if d1 else 0
        else: d0 = d1 = 0
        R = resample(pts, d0, d1)
        bands.append((e, R, hw))
    # Pflasterstreifen (beidseitig 1,7 m) zuerst, damit Fahrbahn darüber liegt
    for e, R, hw in bands:
        for sg in (-1, 1):
            for i in range(len(R) - 1):
                a, b = R[i], R[i + 1]
                pa = [(a[0] + (-a[3]) * (hw) * sg, a[1] + a[2] * hw * sg), (a[0] + (-a[3]) * (hw + 1.7) * sg, a[1] + a[2] * (hw + 1.7) * sg)]
                pb = [(b[0] + (-b[3]) * (hw) * sg, b[1] + b[2] * hw * sg), (b[0] + (-b[3]) * (hw + 1.7) * sg, b[1] + b[2] * (hw + 1.7) * sg)]
                if new and any(poly_inside(J['ring'], q[0], q[1]) for J in Js for q in (pa[1], pb[1])): continue
                g.polygon([T(*pa[0]), T(*pa[1]), T(*pb[1]), T(*pb[0])], fill=PAVE)
    if not new:
        for J in [J for J in P.get('J0', P['J']) if abs(J['x'] - cx) < WIN and abs(J['z'] - cz) < WIN]:
            ad = [EDG[a['e']] for a in J['arms']]; r = max(e['w'] for e in ad) / 2 + 0.9
            x, z = T(J['x'], J['z']); g.ellipse([x - r * S, z - r * S, x + r * S, z + r * S], fill=ASPH2)
    else:
        for F in P.get('F', []):
            if F['area'] < AMAX and any(abs(q[0]-cx) < WIN and abs(q[2]-cz) < WIN for q in F['ring']):
                g.polygon([T(q[0], q[2]) for q in F['ring']], fill=(150, 150, 150))
                xs=[q[0] for q in F['ring']]; zs=[q[2] for q in F['ring']]
                for c in range(int((min(xs)+min(zs))//2*2)-2, int(max(xs)+max(zs))+2, 2):
                    pass
        mask = Image.new('L', (PX, PX), 0); gm = ImageDraw.Draw(mask)
        for F in P.get('F', []):
            if any(abs(q[0]-cx) < WIN and abs(q[2]-cz) < WIN for q in F['ring']): gm.polygon([T(q[0], q[2]) for q in F['ring']], fill=255)
        hat = Image.new('RGB', (PX, PX), (150, 150, 150)); gh = ImageDraw.Draw(hat); hat.paste(ASPH2, (0, 0, PX, PX))
        for c in range(-PX, 2 * PX, int(2 * S)): gh.line([(c, 0), (c - PX, PX)], fill=(235, 235, 230), width=int(0.6 * S))
        im.paste(hat, (0, 0), mask)
        for J in Js: g.polygon([T(q[0], q[2]) for q in J['ring']], fill=ASPH2)
    for e, R, hw in bands:
        col = ASPH if e['k'] in loop else (84, 88, 94)
        for i in range(len(R) - 1):
            a, b = R[i], R[i + 1]
            q = [(a[0] - a[3] * hw, a[1] + a[2] * hw), (a[0] + a[3] * hw, a[1] - a[2] * hw), (b[0] + b[3] * hw, b[1] - b[2] * hw), (b[0] - b[3] * hw, b[1] + b[2] * hw)]
            g.polygon([T(*p) for p in q], fill=col)
        if e['mk']:
            acc = 0
            for i in range(len(R) - 1):
                a, b = R[i], R[i + 1]; l = math.hypot(b[0] - a[0], b[1] - a[1])
                if int(acc / 3) % 2 == 0 and not (new and any(poly_inside(J['ring'], a[0], a[1]) for J in Js)): g.line([T(a[0], a[1]), T(b[0], b[1])], fill=LINE, width=2)
                acc += l
    if new:
        for J in Js: g.line([T(q[0], q[2]) for q in J['ring']] + [T(J['ring'][0][0], J['ring'][0][2])], fill=(255, 200, 60), width=1)
    g.rectangle([0, 0, PX - 1, 18], fill=(0, 0, 0)); g.text((4, 3), ('neu: ' if new else 'alt: ') + site['lab'], fill=(255, 255, 255))
    g.line([(10, PX - 12), (10 + 20 * S, PX - 12)], fill=(255, 255, 255), width=3); g.text((12, PX - 28), '20 m', fill=(255, 255, 255))
    return im

sites = P['sites']
W = Image.new('RGB', (PX * 2 + 10, (PX + 10) * len(sites)), (30, 30, 30))
for i, s in enumerate(sites):
    W.paste(panel(s, False), (0, i * (PX + 10))); W.paste(panel(s, True), (PX + 10, i * (PX + 10)))
W.save(OUT); print('ok', OUT, W.size)
