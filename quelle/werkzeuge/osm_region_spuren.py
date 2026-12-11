"""0.209.0: Fahrstreifen/Abbiegespuren (turn:lanes, lanes, destination:lanes) der Hauptstraßen in der Region Dreiländereck aus OpenStreetMap, Format wie quelle/zt/zt2.json (ZGZT):
[{Schlüssel abgekürzt}, [[x, z], ...]]. Abkürzungen: turn:lanes -> tl, destination -> ds, :lanes -> :l, :forward -> :f, :backward -> :b, cycleway -> cw.
Läuft in der Higgsfield-Sandbox (Overpass ist aus der Claude-Cloud gesperrt): python3 osm_region_spuren.py -> rspuren.json + rspuren.png (gzip als Graustufen-PNG).
In der Cloud: PNG lesen (4 Byte Länge + gzip) -> quelle/regionen/nord/spuren.json. build_gpu.py hängt es als window.RGZT an. Lizenz: ODbL.
"""
import json, math, gzip, time, sys, urllib.request, urllib.parse
BB = '50.795,14.28,51.27,15.06'
HOSTS = ['overpass-api.de', 'overpass.private.coffee', 'maps.mail.ru/osm/tools/overpass']
UA = {'User-Agent': 'hicore-ride (game map tool)', 'Accept': 'application/json'}
Q = '[out:json][timeout:300];(way(%s)[highway~"^(trunk|primary|secondary|tertiary|unclassified|residential)(_link)?$"][~"^(turn:lanes|destination:lanes)"~"."];way(%s)[highway~"^(trunk|primary|secondary)(_link)?$"][lanes];);out geom;' % (BB, BB)
lat0, lon0 = 50.85, 14.74; K = 111320 * math.cos(lat0 * math.pi / 180)
r = None
for i in range(8):
  for h in HOSTS:
    try:
      r = json.load(urllib.request.urlopen(urllib.request.Request('https://%s/api/interpreter' % h, urllib.parse.urlencode({'data': Q}).encode(), UA), timeout=320))
      if len(r.get('elements', [])) > 50: break
      r = None
    except Exception as ex: print('wiederholen', h, ex, flush=True)
  if r: break
  time.sleep(15)
if not r: sys.exit('Overpass nicht erreichbar')
def ab(k):
  for a, b in (('turn:lanes', 'tl'), ('destination', 'ds'), (':lanes', ':l'), (':forward', ':f'), (':backward', ':b'), ('cycleway', 'cw')): k = k.replace(a, b)
  return k
KEEP = ('lanes', 'oneway', 'ref', 'turn:lanes', 'destination')
out = [['M', 0, 0]]
for e in r['elements']:
  if e['type'] != 'way' or 'geometry' not in e: continue
  t = {ab(k): v for k, v in e.get('tags', {}).items() if k.startswith(KEEP) and not k.startswith('lanes:') or k in ('lanes',)}
  if not any(k.startswith('tl') or k.startswith('ds:l') or k == 'lanes' for k in t): continue
  P = [[round((p['lon'] - lon0) * K), round(-(p['lat'] - lat0) * 111320)] for p in e['geometry']]
  out.append([t, P])
s = json.dumps(out, separators=(',', ':'), ensure_ascii=False).encode(); open('rspuren.json', 'wb').write(s)
from PIL import Image
z = gzip.compress(s, 9); b = len(z).to_bytes(4, 'big') + z; w = 512; h = math.ceil(len(b) / w); b += bytes(w * h - len(b))
Image.frombytes('L', (w, h), b).save('rspuren.png'); print(len(out), len(s), len(z))
