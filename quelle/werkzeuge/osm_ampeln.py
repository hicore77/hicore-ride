"""0.82.0: alle Ampel-Signalpunkte aus OpenStreetMap für die Welt Zittau (ZG_AMP2 in gpu/src.html).
Läuft in der Higgsfield-Sandbox (Overpass ist aus der Cloud gesperrt, braucht einen User-Agent; ist es überlastet (502/504), mehrfach versuchen):
   python3 osm_ampeln.py   -> druckt die Liste [x, z, Art, OSM-Knoten] zum Einsetzen als ZG_AMP2
Art: S = highway=traffic_signals (Kreuzungssignal), F = Fußgängersignal (crossing=traffic_signals oder traffic_signals=pedestrian_crossing),
     B = Bahnübergang auf einem Fußweg mit Lichtzeichen (railway=crossing), wird nicht gebaut.
Das Gebiet ist bewusst größer als die Karte (0.45.0 hatte 14,8146° O als Ostgrenze, dadurch fehlte die Görlitzer Straße). Punkte ohne befahrbare Straße
im Spiel verwirft ampBuild selbst und meldet sie in AMP.rep. Lizenz: ODbL.
"""
import json, math, time, urllib.request, urllib.parse, sys
BB = '50.75,14.55,51.0,14.95'
HOSTS = ['overpass-api.de', 'overpass.private.coffee']
UA = {'User-Agent': 'hicore-ride (game map tool)'}
Q = '[out:json][timeout:100];(node(%s)[highway=traffic_signals];node(%s)[crossing=traffic_signals];);out body;' % (BB, BB)
lat0, lon0 = 50.85, 14.74; K = 111320 * math.cos(lat0 * math.pi / 180)
r = None
for i in range(8):
  for h in HOSTS:
    try:
      r = json.load(urllib.request.urlopen(urllib.request.Request('https://%s/api/interpreter' % h, urllib.parse.urlencode({'data': Q}).encode(), UA), timeout=110)); break
    except Exception as ex: print('wiederholen', h, ex, file=sys.stderr)
  if r: break
  time.sleep(10)
if not r: sys.exit('Overpass nicht erreichbar')
out = []
for e in r['elements']:
  t = e.get('tags', {})
  if t.get('railway') in ('crossing', 'level_crossing') and t.get('highway') != 'traffic_signals': k = 'B'
  elif t.get('highway') == 'traffic_signals' and t.get('traffic_signals') != 'pedestrian_crossing': k = 'S'
  else: k = 'F'
  out.append([round((e['lon'] - lon0) * K, 1), round(-(e['lat'] - lat0) * 111320, 1), k, e['id']])
out.sort(key=lambda q: q[3])
print(len(out), 'Punkte', file=sys.stderr)
print(json.dumps(out, separators=(',', ':')))
