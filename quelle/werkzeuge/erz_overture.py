# Runden-Welt Osterzgebirge: Kartendaten aus Overture Maps (S3, OSM-Ableitung, ODbL) für den Korridor der ERZTALER-Strecken.
# Schreibt osmc.json.gz im Format von dolo_bau.py (['w',id,tags,[[lat,lon],..]], ['n',id,lat,lon,tags], ['r',id,tags,[[role,[[lat,lon],..]],..]]),
# Tags in OSM-Schreibweise nachgebildet (highway, building, landuse, waterway, natural, place ...), damit erz_bau.py wie mit OSM arbeitet.
#   python3 erz_overture.py ZIELORDNER     (ZIELORDNER enthält gpx/, Ergebnis ZIELORDNER/osmc.json.gz)
import sys, re, subprocess, json, gzip, math, glob, concurrent.futures as cf
import fsspec, pyarrow.parquet as pq, pyarrow as pa
import numpy as np
from shapely import wkb
from scipy import ndimage
REL = 'release/2026-11-18.0'
B = 'https://overturemaps-us-west-2.s3.amazonaws.com/'
X0, X1, Y0, Y1 = 13.46, float(__import__('os').environ.get('ERZ_X1', 13.81)), 50.665, 51.015   # 0.289.0: 150er reicht bis 13,82 °O -> ERZ_X1=13.85 ERZ_OSMC=osmc150.json.gz
SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/user/erz'
LAT0, LON0 = 50.845, 13.635; KX = 111320 * math.cos(math.radians(LAT0)); KY = 111320
def xy(la, lo): return ((lo - LON0) * KX, -(la - LAT0) * KY)
# Korridor: 2,1 km (Straßen, Häuser) bzw. 3,6 km (Flächen, Orte) um alle RTF-Strecken 40/60/80/100/150
C = 100.0; GX0, GZ0, NX, NZ = -30000, -36000, 600, 720
g1 = np.zeros((NZ, NX), bool); g2 = np.zeros((NZ, NX), bool)
for f in glob.glob(SRC + '/gpx/*RTF.gpx'):
    if not re.match(r'.*/(40|60|80|100|150)km', f): continue
    P = [xy(float(a), float(b)) for a, b in re.findall(r'<trkpt lat="([\d.]+)" lon="([\d.]+)"', open(f).read())]
    D = []
    for a, b in zip(P, P[1:]):
        n = max(1, int(math.dist(a, b) / 25))
        for i in range(n): D.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
    D = np.array(D); m = np.zeros((NZ, NX), bool); m[((D[:, 1] - GZ0) / C).astype(int), ((D[:, 0] - GX0) / C).astype(int)] = True
    for g, R in ((g1, 21), (g2, 36)):
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; g |= ndimage.binary_dilation(m, structure=xx * xx + yy * yy <= R * R)
def inc(lo, la, g):
    x, z = xy(la, lo); i = int((x - GX0) / C); j = int((z - GZ0) / C)
    return 0 <= i < NX and 0 <= j < NZ and g[j, i]
def keys(prefix):
    out = []; tok = None
    while True:
        u = B + '?list-type=2&prefix=' + prefix + ('&continuation-token=' + tok if tok else '')
        s = subprocess.run(['curl', '-s', u], capture_output=True, text=True).stdout
        out += re.findall('<Key>([^<]*)', s); m = re.search('<NextContinuationToken>([^<]*)', s)
        if not m: return out
        tok = m.group(1).replace('+', '%2B').replace('/', '%2F').replace('=', '%3D')
fs = fsspec.filesystem('http')
def stat_idx(md, name):
    for j in range(md.num_columns):
        if md.schema.column(j).path == name: return j
def scan(key, cols):
    for tries in range(4):
        try:
            f = fs.open(B + key, block_size=1 << 20); pf = pq.ParquetFile(f); md = pf.metadata
            ix = {n: stat_idx(md, 'bbox.' + n) for n in ('xmin', 'xmax', 'ymin', 'ymax')}
            rgs = []
            for i in range(md.num_row_groups):
                rg = md.row_group(i); s = {n: rg.column(j).statistics for n, j in ix.items()}
                if s['xmin'].min > X1 or s['xmax'].max < X0 or s['ymin'].min > Y1 or s['ymax'].max < Y0: continue
                rgs.append(i)
            if not rgs: return None
            t = pf.read_row_groups(rgs, columns=cols + ['bbox'])
            bb = t.column('bbox').to_pylist(); keep = [i for i, b in enumerate(bb) if b['xmin'] < X1 and b['xmax'] > X0 and b['ymin'] < Y1 and b['ymax'] > Y0]
            return t.take(keep)
        except Exception as ex:
            err = ex
    print('Fehler', key[-40:], err, flush=True); return None
def fetch(theme, cols):
    ks = [k for k in keys(REL + '/' + theme + '/') if k.endswith('.parquet')]
    res = []
    with cf.ThreadPoolExecutor(16) as ex:
        for t in ex.map(lambda k: scan(k, cols), ks):
            if t is not None and t.num_rows: res.append(t)
    rows = [r for t in res for r in t.to_pylist()]
    print(theme, len(ks), 'Dateien', len(rows), 'Zeilen', flush=True); return rows
def nm(r):
    n = r.get('names') or {}; return (n.get('primary') or '') if isinstance(n, dict) else ''
def lines(g):
    if g.geom_type == 'LineString': return [list(g.coords)]
    if g.geom_type == 'MultiLineString': return [list(x.coords) for x in g.geoms]
    return []
def polys(g):
    if g.geom_type == 'Polygon': return [g]
    if g.geom_type == 'MultiPolygon': return list(g.geoms)
    return []
R6 = lambda c: [round(c[1], 6), round(c[0], 6)]
OUT = []; nid = [0]
def wid(): nid[0] += 1; return nid[0]
def stags(r):
    st = r.get('source_tags')
    if isinstance(st, list): st = dict(st)
    return st or {}
# ---- Straßen/Bahnen/Wege ----
for r in fetch('theme=transportation/type=segment', ['id', 'names', 'subtype', 'class', 'subclass', 'road_surface', 'road_flags', 'rail_flags', 'width_rules', 'routes', 'geometry']):
    g = wkb.loads(r['geometry']); cs = lines(g)
    if not cs: continue
    t = {}
    if r['subtype'] == 'road':
        c = r.get('class') or 'unknown'
        t['highway'] = {'unknown': 'road'}.get(c, c)
        if r.get('subclass') == 'link': t['highway'] = c + '_link'
        if r.get('subclass') in ('driveway', 'parking_aisle', 'alley'): t['service'] = r['subclass'].replace('_', '-') if r['subclass'] != 'parking_aisle' else 'parking_aisle'
        if r.get('subclass') == 'sidewalk' or r.get('subclass') == 'crosswalk': t['footway'] = r['subclass']
        sf = r.get('road_surface') or []
        if sf: t['surface'] = sf[0].get('value') if isinstance(sf[0], dict) else str(sf[0])
        for fl in (r.get('road_flags') or []):
            v = fl.get('values') if isinstance(fl, dict) else None
            if v and 'is_bridge' in v and not fl.get('between'): t['bridge'] = 'yes'
            if v and 'is_tunnel' in v and not fl.get('between'): t['tunnel'] = 'yes'
        wr = r.get('width_rules') or []
        if wr and isinstance(wr[0], dict) and wr[0].get('value'): t['width'] = str(wr[0]['value'])
        rt = [x.get('ref') for x in (r.get('routes') or []) if isinstance(x, dict) and x.get('ref')]
        if rt: t['ref'] = rt[0]
    elif r['subtype'] == 'rail':
        t['railway'] = r.get('class') or 'rail'
        for fl in (r.get('rail_flags') or []):
            v = fl.get('values') if isinstance(fl, dict) else None
            if v and 'is_bridge' in v: t['bridge'] = 'yes'
            if v and 'is_tunnel' in v: t['tunnel'] = 'yes'
    else: continue
    n = nm(r)
    if n: t['name'] = n
    for c in cs:
        if not any(inc(lo, la, g1) for lo, la in c[::max(1, len(c) // 10)] + [c[-1]]): continue
        OUT.append(['w', wid(), t, [R6(p) for p in c]])
print('Wege', len(OUT), flush=True)
# ---- Gebäude ----
nb = 0
for r in fetch('theme=buildings/type=building', ['id', 'names', 'height', 'num_floors', 'subtype', 'class', 'roof_shape', 'roof_height', 'facade_material', 'roof_material', 'is_underground', 'geometry']):
    if r.get('is_underground'): continue
    g = wkb.loads(r['geometry'])
    for p in polys(g):
        c = list(p.exterior.coords)
        if not inc(c[0][0], c[0][1], g1): continue
        t = {'building': r.get('class') or ('yes' if not r.get('subtype') else {'agricultural': 'farm_auxiliary', 'religious': 'church', 'industrial': 'industrial', 'commercial': 'commercial', 'residential': 'house', 'outbuilding': 'shed', 'transportation': 'garage', 'education': 'school'}.get(r['subtype'], 'yes'))}
        if r.get('height'): t['height'] = '%.1f' % r['height']
        if r.get('num_floors'): t['building:levels'] = str(r['num_floors'])
        if r.get('roof_shape'): t['roof:shape'] = r['roof_shape']
        if r.get('roof_height'): t['roof:height'] = '%.1f' % r['roof_height']
        if r.get('facade_material'): t['building:material'] = r['facade_material']
        if r.get('roof_material'): t['roof:material'] = r['roof_material']
        n = nm(r)
        if n: t['name'] = n
        OUT.append(['w', wid(), t, [R6(q) for q in c]]); nb += 1
print('Gebäude', nb, flush=True)
# ---- Landnutzung, Wasser, Land (Gipfel, Felsen), Infrastruktur ----
for theme, key in (('theme=base/type=land_use', 'landuse'), ('theme=base/type=water', 'water'), ('theme=base/type=land', 'land'), ('theme=base/type=infrastructure', 'infra')):
    cnt = 0
    for r in fetch(theme, ['id', 'names', 'subtype', 'class', 'source_tags', 'elevation', 'geometry'] if key in ('land',) else ['id', 'names', 'subtype', 'class', 'source_tags', 'geometry']):
        g = wkb.loads(r['geometry']); st = stags(r); n = nm(r)
        # OSM-Tags aus source_tags übernehmen, sonst aus Klasse ableiten
        t = {k: v for k, v in st.items() if k in ('landuse', 'natural', 'waterway', 'water', 'leisure', 'amenity', 'man_made', 'power', 'historic', 'tourism', 'barrier', 'ele', 'name', 'width', 'tunnel', 'intermittent', 'aerialway', 'railway', 'highway', 'tower:type', 'summit:cross')}
        if not t:
            c = r.get('class') or ''; sub = r.get('subtype') or ''
            if key == 'landuse': t['landuse'] = c
            elif key == 'water': t.update({'waterway': c} if g.geom_type in ('LineString', 'MultiLineString') else {'natural': 'water', 'water': c})
            elif key == 'land': t['natural'] = c
            else: t['man_made'] = c
        if n and 'name' not in t: t['name'] = n
        if key == 'land' and r.get('elevation') and 'ele' not in t: t['ele'] = str(r['elevation'])
        if g.geom_type == 'Point':
            if not inc(g.x, g.y, g2): continue
            OUT.append(['n', wid(), round(g.y, 6), round(g.x, 6), t]); cnt += 1
        elif g.geom_type in ('LineString', 'MultiLineString'):
            for c in lines(g):
                if not any(inc(lo, la, g2) for lo, la in c[::max(1, len(c) // 10)] + [c[-1]]): continue
                OUT.append(['w', wid(), t, [R6(p) for p in c]]); cnt += 1
        else:
            for p in polys(g):
                c = list(p.exterior.coords)
                if not any(inc(lo, la, g2) for lo, la in c[::max(1, len(c) // 16)]): continue
                if p.interiors: OUT.append(['r', wid(), t, [['outer', [R6(q) for q in c]]] + [['inner', [R6(q) for q in i.coords]] for i in p.interiors]])
                else: OUT.append(['w', wid(), t, [R6(q) for q in c]])
                cnt += 1
    print(key, cnt, flush=True)
# ---- Orte (Divisionen: Stadt, Dorf, Ortsteil) ----
for r in fetch('theme=divisions/type=division', ['id', 'names', 'subtype', 'class', 'population', 'geometry']):
    if r.get('subtype') not in ('locality', 'neighborhood', 'macrohood', 'microhood'): continue
    g = wkb.loads(r['geometry'])
    if g.geom_type != 'Point' or not inc(g.x, g.y, g2): continue
    c = r.get('class') or ''
    pl = {'city': 'town', 'town': 'town', 'village': 'village', 'hamlet': 'hamlet'}.get(c, 'hamlet' if r['subtype'] != 'locality' else 'village')
    if r['subtype'] in ('neighborhood', 'microhood') and c not in ('village', 'hamlet'): pl = 'suburb'
    t = {'place': pl, 'name': nm(r)}
    if r.get('population'): t['population'] = str(r['population'])
    OUT.append(['n', wid(), round(g.y, 6), round(g.x, 6), t])
print('gesamt', len(OUT), {k: sum(1 for o in OUT if o[0] == k) for k in 'nwr'})
b = json.dumps(OUT, separators=(',', ':')).encode()
open(SRC + '/' + __import__('os').environ.get('ERZ_OSMC', 'osmc.json.gz'), 'wb').write(gzip.compress(b, 6)); print('MB', len(b) // 1e6)
