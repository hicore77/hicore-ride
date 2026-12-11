"""0.209.0: Schilder + Ampeln aus OpenStreetMap für die Region Dreiländereck (Region Nord, regionen/nord), gleiches Format wie osm_schilder.py (ZGSCH) und osm_ampeln.py (ZG_AMP2).
Läuft in der Higgsfield-Sandbox (Overpass ist aus der Claude-Cloud gesperrt):
   python3 osm_region_schilder.py holen    -> rs.json  (Overpass, mehrere Server, wiederholt bei 502/504)
   python3 osm_region_schilder.py packen   -> rschilder.json und rschilder_<n>.png (gzip als Graustufen-PNG zum Übertragen, je höchstens 480 KB)
In der Cloud: PNG(s) lesen (4 Byte Länge + gzip, Teile aneinanderhängen) -> quelle/regionen/nord/schilder.json. build_gpu.py hängt es als window.RGSCH an.
Fahrtrichtung der Zeichen: aus der Geometrie der Elternstraße (way(bn) out geom), nicht über die OSM-API (zu viele Abfragen für die Region).
Format wie osm_schilder.py, dazu
  amp = [[x, z, Art, OSM-Knoten], ...]   Art S/F/B wie osm_ampeln.py
Lizenz: ODbL.
"""
import json, math, gzip, collections, sys, os, time, urllib.request, urllib.parse
BB = '50.795,14.28,51.27,15.06'; WEIT = '50.60,14.0,51.45,15.40'
HOSTS = ['overpass-api.de', 'overpass.private.coffee', 'maps.mail.ru/osm/tools/overpass', 'overpass.osm.jp']
UA = {'User-Agent': 'hicore-ride (game map tool)', 'Accept': 'application/json'}
Q = '''[out:json][timeout:600][maxsize:1073741824];
(node(%(b)s)[traffic_sign]; node(%(b)s)[highway~"^(give_way|stop)$"];)->.s;
.s out body;
way(bn.s)[highway]; out geom;
(node(%(b)s)[place~"^(city|town|village|hamlet|suburb)$"]; node(%(w)s)[place~"^(city|town|village)$"];); out body;
(node(%(b)s)[highway=traffic_signals]; node(%(b)s)[crossing=traffic_signals];); out body;
way(%(b)s)[highway][~"^destination"~"."]; out geom;
''' % {'b': BB, 'w': WEIT}
lat0, lon0 = 50.85, 14.74; K = 111320 * math.cos(lat0 * math.pi / 180)
def xy(la, lo): return [round((lo - lon0) * K, 1), round(-(la - lat0) * 111320, 1)]
cmd = sys.argv[1] if len(sys.argv) > 1 else ''
if cmd == 'holen':
  for i in range(10):
    for h in HOSTS:
      try:
        r = json.load(urllib.request.urlopen(urllib.request.Request('https://%s/api/interpreter' % h, urllib.parse.urlencode({'data': Q}).encode(), UA), timeout=640))
        if len(r.get('elements', [])) > 500: json.dump(r, open('rs.json', 'w')); print('ok', h, len(r['elements']), flush=True); sys.exit()
        print('zu wenig', h, len(r.get('elements', [])), r.get('remark', ''), flush=True)
      except Exception as ex: print('wiederholen', h, ex, flush=True)
    time.sleep(15)
  sys.exit('Overpass nicht erreichbar')
if cmd != 'packen': sys.exit(__doc__)
d = json.load(open('rs.json')); E = d['elements']
RANK = {'trunk': 0, 'primary': 1, 'secondary': 2, 'tertiary': 3, 'unclassified': 4, 'residential': 5, 'living_street': 6, 'service': 7, 'track': 8}
nodes = {}; ways = []
for e in E:
  if e['type'] == 'node': nodes[e['id']] = e
  elif e['type'] == 'way' and 'geometry' in e: ways.append(e)
par = collections.defaultdict(list)
for w in ways:
  for j, nid in enumerate(w.get('nodes', [])): par[nid].append((w, j))
def wdir(n):
  ws = [(w, j) for w, j in par.get(n['id'], []) if 'highway' in w.get('tags', {})]
  if not ws: return None
  ws.sort(key=lambda q: RANK.get(q[0]['tags']['highway'].replace('_link', ''), 9)); w, j = ws[0]; G = w['geometry']
  a = G[max(0, j - 1)]; b = G[min(len(G) - 1, j + 1)]
  pa = xy(a['lat'], a['lon']); pb = xy(b['lat'], b['lon']); dx, dz = pb[0] - pa[0], pb[1] - pa[1]; l = math.hypot(dx, dz)
  return [dx / l, dz / l, w['tags']['highway']] if l >= 0.5 else None
def trav(n, t):
  dr = t.get('traffic_sign:direction') or t.get('direction') or ''; w = wdir(n)
  if dr in ('forward', 'backward'):
    if not w: return [0, 0], dr
    s = 1 if dr == 'forward' else -1; return [round(s * w[0], 3), round(s * w[1], 3)], dr
  try: a = float(dr) * math.pi / 180; return [round(-math.sin(a), 3), round(math.cos(a), 3)], 'deg'
  except: return [0, 0], dr
vz = []; cl = []; c = collections.Counter(); amp = []
for e in nodes.values():
  t = e.get('tags', {}); p = xy(e['lat'], e['lon'])
  if t.get('highway') == 'traffic_signals' or t.get('crossing') == 'traffic_signals':
    if t.get('railway') in ('crossing', 'level_crossing') and t.get('highway') != 'traffic_signals': k = 'B'
    elif t.get('highway') == 'traffic_signals' and t.get('traffic_signals') != 'pedestrian_crossing': k = 'S'
    else: k = 'F'
    amp.append(p + [k, e['id']])
  ts = t.get('traffic_sign')
  if not ts and t.get('highway') not in ('give_way', 'stop'): continue
  tv, dr = trav(e, t)
  if ts == 'city_limit' or (ts or '').replace('DE:', '').split(',')[0].split(';')[0] in ('310', '311'):
    cl.append(p + [t.get('name', ''), t.get('name:prefix', ''), tv[0], tv[1], 1 if dr == 'both' else 0]); c['cl:' + ('dir' if tv != [0, 0] else 'nodir')] += 1; continue
  w = wdir(e); vz.append(p + [tv[0], tv[1], ts or ('DE:205' if t.get('highway') == 'give_way' else 'DE:206'), t.get('side', '')[:1], (w[2] if w else '')]); c['vz:' + ('dir' if tv != [0, 0] else 'nodir')] += 1
ds = []; OKH = {'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'trunk', 'primary_link', 'secondary_link', 'tertiary_link', 'trunk_link', 'living_street'}
seen = set()
for e in ways:
  t = e.get('tags', {})
  if e['id'] in seen or t.get('highway') not in OKH: continue
  if not any(k.startswith('destination') for k in t): continue
  seen.add(e['id']); g = [xy(p['lat'], p['lon']) for p in e['geometry']]
  def add(kind, names, rev, ref, col):
    G = g[::-1] if rev else g; a = G[min(2, len(G) - 1)]; b = G[max(0, len(G) - 3)]
    ds.append([kind, G[0][0], G[0][1], a[0], a[1], G[-1][0], G[-1][1], b[0], b[1], names, ref or '', col or '', t.get('ref', '')])
  for suf, rev in ((':forward', False), (':backward', True), ('', False)):
    v = t.get('destination' + suf)
    if v: add('p', v, rev, t.get('destination:ref' + suf), t.get('destination:colour' + suf))
    v = t.get('destination:lanes' + suf)
    if v: add('l', v, rev, t.get('destination:ref:lanes' + suf), t.get('destination:colour:lanes' + suf))
pl = []
for e in nodes.values():
  t = e.get('tags', {})
  if 'place' in t and t.get('name'):
    try: pop = int(t.get('population', '0').replace('.', '').replace(' ', ''))
    except: pop = 0
    p = xy(e['lat'], e['lon']); pl.append([t['name'], round(p[0]), round(p[1]), t['place'][0], pop, t.get('name:de', '')])
amp.sort(key=lambda q: q[3])
print(c, 'vz', len(vz), 'cl', len(cl), 'ds', len(ds), 'pl', len(pl), 'amp', len(amp), collections.Counter(a[2] for a in amp))
s = json.dumps({'vz': vz, 'cl': cl, 'ds': ds, 'pl': pl, 'amp': amp, 'src': 'OpenStreetMap (ODbL) ' + d['osm3s']['timestamp_osm_base'][:10]}, separators=(',', ':'), ensure_ascii=False).encode()
open('rschilder.json', 'wb').write(s)
from PIL import Image
z = gzip.compress(s, 9); b = len(z).to_bytes(4, 'big') + z; CH = 480 * 1024; w = 512
for i in range(0, len(b), CH):
  part = b[i:i + CH]; h = math.ceil(len(part) / w); part += bytes(w * h - len(part))
  Image.frombytes('L', (w, h), part).save('rschilder_%d.png' % (i // CH), optimize=False)
print(len(s), len(z), 'Teile', math.ceil(len(b) / CH))
