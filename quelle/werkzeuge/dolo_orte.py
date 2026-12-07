"""Dolomiten: Gebäude nach Daten (Typ, Geschosse, Traufe/First, Dach) statt Zufall.

Quellen (alle kommerziell nutzbar, siehe docs/DATENQUELLEN.md):
  - Regione del Veneto, Edifici del Veneto (feb2022, CTR 1:5000, WFS rv:edifici_veneto_feb2022), IODL 2.0,
    "Regione del Veneto – L.R. n. 28/76 - Formazione della Carta Tecnica Regionale". Grundriss + Nutzung (edi_uso).
  - OpenStreetMap (ODbL): Gebäude mit Art, Namen, Geschossen, Dachform; Hotels/Hütten als Punkte.
  - Microsoft Global ML Building Footprints (ODbL): geschätzte Höhe, nur als Hinweis (im Gebiet etwa halb so hoch wie echt).
Holen (Higgsfield-Sandbox, Cloud ist gesperrt): Overpass (siehe q.txt im Kopf von dolo_orte_holen.txt), WFS mit
  bbox=2990700,5140500,3019300,5162900 (EPSG:6876) und srsName=EPSG:4326, MS-Kacheln 120230200..203. Gepackt als
  roh.json {osm:[[typ,id,tags,geom]], ve:[[uso,ty,stat,jahr,[[x,z],..]]], ms:[[h,[[x,z],..]]]} in Spielkoordinaten.
Aufruf: python3 dolo_orte.py /pfad/roh.json   -> quelle/dolo/bld.b64 (+ dolo/bld_info.json Statistik)

Format bld.b64 wie Zittau (bldDecode): [n, k, hd, x0, z0, dx, dz ...]
  k: Bit 0-3 Klasse (wie dolo_bau: 0 Wohnhaus, 1 klein, 2 groß, 3 Stadel, 4 Kirche, 6 Hütte/Gasthaus, 7 Hütte),
     Bit 4-8 Haustyp HCODE (20.. Dolomiten), Bit 9-11 Dach (2 Sattel, 3 Walm, 1 flach)
  hd: Bit 0-9 Firsthöhe in dm, Bit 10-15 Traufhöhe in 0,5 m (beides über dem tiefsten Geländepunkt des Hauses)
"""
import json, math, struct, base64, os, sys, collections
from shapely.geometry import Polygon, Point
from shapely.strtree import STRtree

SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/user/dolo_roh/roh.json'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dolo')
D = json.load(open(SRC))

HC = dict(LAD=20, TABIA=21, CORT=22, CHALET=23, HOTEL=24, RIF=25, GAR=26, SHED=27, PUB=28, HALLE=29, APP=30, CASA=31)
BAS = (5870.0, -5277.0)          # Basilika Cortina (Zentrum)

def poly(P):
    try:
        p = Polygon(P)
        if not p.is_valid: p = p.buffer(0)
        if p.geom_type == 'MultiPolygon': p = max(p.geoms, key=lambda g: g.area)
        return p if p.area > 1 else None
    except Exception:
        return None

# ---------- OSM ----------
OB = []; PTS = []; RES = []
for o in D['osm']:
    t = o[2]
    if o[0] == 'w' and 'building' in t and len(o[3]) >= 4:
        p = poly(o[3])
        if p: OB.append((t, p, o[3]))
    elif o[0] == 'n' and (t.get('tourism') in ('hotel', 'guest_house', 'alpine_hut', 'apartment', 'chalet') or t.get('amenity') in ('restaurant', 'bar', 'cafe')):
        PTS.append((t, Point(o[3])))
    elif o[0] == 'w' and t.get('landuse') in ('residential', 'commercial', 'retail') and len(o[3]) >= 4:
        p = poly(o[3])
        if p: RES.append(p)
tO = STRtree([p for _, p, _ in OB])
MS = [(m[0], poly(m[1])) for m in D['ms']]; MS = [m for m in MS if m[1] is not None]; tM = STRtree([p for _, p in MS])
tR = STRtree(RES) if RES else None
tP = STRtree([p for _, p in PTS])

def best(tree, items, p, getp):
    b = None; ba = 0
    for i in tree.query(p):
        a = p.intersection(getp(items[i])).area
        if a > ba: ba = a; b = i
    return b, ba

# ---------- zusammenführen: Venetien zuerst, OSM ohne Gegenstück dazu ----------
B = []; used = set()
for v in D['ve']:
    p = poly(v[4])
    if not p: continue
    i, a = best(tO, OB, p, lambda o: o[1])
    t = {}
    if i is not None and a > 0.3 * min(p.area, OB[i][1].area): t = OB[i][0]; used.add(i)
    B.append(dict(src='ve', uso=v[0], ty=v[1], t=t, p=p))
for i, (t, p, P) in enumerate(OB):
    if i in used: continue
    hit = False
    for j in []: pass
    B.append(dict(src='osm', uso='', ty='', t=t, p=p))
# OSM-Gebäude, die eine Venetien-Fläche schon großteils abdeckt (Teilstücke), nicht doppelt
tV = STRtree([b['p'] for b in B if b['src'] == 've']); VE = [b for b in B if b['src'] == 've']
B2 = []
for b in B:
    if b['src'] == 'osm':
        ov = sum(b['p'].intersection(VE[j]['p']).area for j in tV.query(b['p']))
        if ov > 0.25 * b['p'].area: continue
    B2.append(b)
B = B2

def levels(t):
    try: return float(str(t.get('building:levels')).replace(',', '.').split(';')[0])
    except Exception: return None

def obb(p):
    r = p.minimum_rotated_rectangle; c = list(r.exterior.coords)
    a = math.dist(c[0], c[1]); b2 = math.dist(c[1], c[2]); return min(a, b2), max(a, b2)

st = collections.Counter(); bl = []; nb = 0; skip = collections.Counter()
for b in B:
    t = b['t']; p = b['p']; uso = b['uso']; A = p.area
    cx, cz = p.centroid.x, p.centroid.y
    if not (-14000 < cx < 14000 and -12000 < cz < 12000): skip['aussen'] += 1; continue
    bt = t.get('building', ''); am = t.get('amenity'); tour = t.get('tourism')
    if bt in ('ruins', 'collapsed', 'construction', 'roof', 'bunker') or uso in ('91',) or (uso == '13') or t.get('ruins') == 'yes':
        skip[bt or uso] += 1; continue
    if A < 6: skip['klein'] += 1; continue
    # Ort: Cortina (Talkessel), Zentrum, Dorf, Gebirge
    dC = math.dist((cx, cz), BAS)
    cort = dC < 2600 and cx > 3600
    zent = dC < 520
    inres = bool(tR) and any(RES[j].contains(p.centroid) for j in tR.query(p.centroid))
    # Punkte im Grundriss (Hotel, Hütte, Gaststätte)
    for j in tP.query(p):
        if p.contains(PTS[j][1]):
            tt = PTS[j][0]; tour = tour or tt.get('tourism'); am = am or tt.get('amenity')
    sh, lo = obb(p)
    lv = levels(t); rlv = levels({'building:levels': t.get('roof:levels')}) if t.get('roof:levels') else None
    # Microsoft-Hinweis (im Gebiet ca. halb so hoch wie echt)
    mh = 0
    for j in tM.query(p):
        if p.intersection(MS[j][1]).area > 0.3 * A: mh = max(mh, MS[j][0])
    # ---- Typ ----
    k = 0
    if bt in ('church', 'chapel', 'cathedral') or uso == '05' or am == 'place_of_worship':
        k = 4 if A > 40 else 7; hc = 0 if A > 40 else HC['SHED']
    elif tour in ('alpine_hut', 'wilderness_hut') or (am in ('restaurant', 'bar', 'cafe') and not cort and not inres):
        hc = HC['RIF']; k = 6
    elif tour in ('hotel', 'guest_house') or bt == 'hotel':
        hc = HC['HOTEL']; k = 2
    elif bt in ('apartments', 'residential') and A > 160:
        hc = HC['APP'] if cort else HC['CASA']; k = 2
    elif bt in ('school', 'hospital', 'public', 'civic', 'government', 'kindergarten', 'train_station', 'transportation', 'sport') or uso in ('0303', '0301', '03', '02', '1002', '12', '04', '06'):
        hc = HC['PUB']; k = 2
    elif bt in ('industrial', 'warehouse', 'retail', 'commercial', 'service', 'greenhouse') or uso in ('07', '08', '0802'):
        hc = HC['HALLE'] if A > 150 or bt != 'retail' else HC['CORT']; k = 2
    elif bt in ('farm_auxiliary', 'barn', 'stable', 'cowshed', 'farm', 'hay') or uso == '09':
        hc = HC['TABIA'] if A >= 45 else HC['SHED']; k = 3
    elif bt in ('garage', 'garages', 'carport') or uso == '0102':
        hc = HC['GAR'] if A < 90 else HC['TABIA']; k = 1
    elif bt in ('hut', 'shed', 'cabin', 'toilets') or uso == '95':
        hc = HC['SHED'] if A < 60 else HC['TABIA']; k = 7
    else:   # Wohnhaus (01 / yes / house)
        if A < 30: hc = HC['SHED']; k = 1
        elif zent: hc = HC['CORT']; k = 0
        elif cort: hc = HC['APP'] if A > 380 else HC['CHALET']; k = 0
        else: hc = HC['LAD'] if A < 230 else HC['CASA']; k = 0
    if k == 4:
        hd = 0; rf = 0
    else:
        # ---- Geschosse ----
        if lv is None:
            if hc == HC['HOTEL']: lv = 4 if cort else 3; lv += 1 if A > 700 else 0
            elif hc == HC['APP']: lv = 3 if A < 500 else 4
            elif hc == HC['CORT']: lv = 3 if A < 220 else 4
            elif hc == HC['CHALET']: lv = 2 if A < 150 else 3
            elif hc == HC['CASA']: lv = 3
            elif hc == HC['LAD']: lv = 2 if A < 150 else 3
            elif hc == HC['PUB']: lv = 2 if A < 300 else 3
            elif hc == HC['RIF']: lv = 2
            elif hc == HC['TABIA']: lv = 2
            elif hc == HC['HALLE']: lv = 1.6
            else: lv = 1
            if mh >= 7.5 and hc in (HC['LAD'], HC['CHALET'], HC['CASA'], HC['CORT'], HC['APP'], HC['HOTEL'], HC['PUB']): lv = max(lv, 3 if mh < 9.5 else 4)
            if mh and mh < 3.2 and hc in (HC['LAD'], HC['CHALET']) and A < 110: lv = 1.5
        lv = max(1, min(lv, 9))
        fh = 2.6 if hc in (HC['TABIA'], HC['SHED'], HC['GAR']) else 3.0
        ev = lv * fh + (0.6 if lv >= 2 else 0.3)
        if hc == HC['SHED']: ev = 2.4 if A < 25 else 3.0
        if hc == HC['GAR']: ev = 2.7
        # Dach: Sattel, Neigung je Typ (Alpen flach mit großem Überstand), Dachgeschoss erhöht den First
        sh_ = max(3.0, sh)
        pitch = {HC['TABIA']: 0.62, HC['SHED']: 0.55, HC['GAR']: 0.45, HC['HALLE']: 0.3, HC['HOTEL']: 0.5, HC['APP']: 0.55}.get(hc, 0.52)
        if rlv and rlv >= 1: pitch = max(pitch, 0.62)
        rise = min(sh_ / 2 * pitch, 7.5)
        rf = 2
        rs = t.get('roof:shape', '')
        if rs == 'flat': rf = 1; rise = 0
        elif rs in ('hipped', 'half-hipped') : rf = 3
        if hc == HC['GAR'] and A < 40 and cort: rf = 1; rise = 0
        ridge = ev + rise
        hu = (min(63, int(round(ev * 2))) << 10) | min(1023, int(round(ridge * 10)))
        hd = hu - 65536 if hu > 32767 else hu
    kk = k | (hc << 4) | (rf << 9)
    st[(hc, round(lv) if k != 4 else 0)] += 1
    P = list(p.exterior.coords)[:-1]
    if len(P) > 200: p2 = p.simplify(0.3); P = list(p2.exterior.coords)[:-1]
    if len(P) < 3: continue
    if Polygon(P).exterior.is_ccw: pass
    q0 = (round(P[0][0]), round(P[0][1])); arr = [len(P), kk, hd, q0[0], q0[1]]; qx, qz = round(q0[0] * 4), round(q0[1] * 4)
    for x, z in P[1:]:
        ix, iz = round(x * 4), round(z * 4); arr += [ix - qx, iz - qz]; qx, qz = ix, iz
    if max(abs(v) for v in arr[3:]) > 32000: skip['gross'] += 1; continue
    bl += arr; nb += 1
open(os.path.join(OUT, 'bld.b64'), 'w').write(base64.b64encode(struct.pack('<%dh' % len(bl), *bl)).decode())
inv = {v: k for k, v in HC.items()}
info = {'gebaeude': nb, 'ausgelassen': dict(skip), 'typen': {('%s/%s' % (inv.get(h, 'Kirche'), l)): n for (h, l), n in sorted(st.items())}}
json.dump(info, open(os.path.join(OUT, 'bld_info.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(info, ensure_ascii=False))
