#!/usr/bin/env python3
# 0.144.x Region-Kacheln (Vorbereitung Löbau/Görlitz/Bautzen, Heiko 08.12.2026): OSM-Ausschnitt einer Region -> 1-km-Kacheln im Spielkoordinatensystem von Zittau.
# Gleiche Projektion wie Zittau (lat0 50.85 / lon0 14.74, x = Ost, z = Süd, Meter), damit neue Regionen nahtlos an das Zittauer Gebirge anschließen.
# Kachelraster = Kachel-Verwalter ZK im Spiel (1000 m, Schlüssel floor(x/1000),floor(z/1000)); jede Kachel enthält nur, was ihre Mitte/ihren Anfang hat.
# Heikos Regeln (08.12.): befahrbar nur Straßen von Ort zu Ort (B/L/K = trunk/primary/secondary/tertiary, Ortsverbindungen unclassified, Ortsdurchfahrten),
# Ortsstraßen/Sackgassen/Wirtschaftswege/Autobahn nur gezeichnet; Gravel/MTB später. Häuser: Grundriss + Höhe/Geschosse/Dach (für den Haus-Baukasten).
#
# Aufruf (nur Python-Standardbibliothek):
#   python3 region_kacheln.py loebau --holen            # OSM über Overpass holen (Teilflächen, Spiegel), dann Kacheln schreiben
#   python3 region_kacheln.py loebau --osm datei.json   # vorhandenen Overpass-JSON-Auszug nehmen
#   python3 region_kacheln.py 51.06,14.60,51.16,14.76 --name test --holen
# Ausgabe: quelle/regionen/<name>/index.json (Kachelliste, Statistik) + k_<i>_<j>.json.gz
# Hinweis: aus der Claude-Cloud ist Overpass gesperrt; im Higgsfield-Sandbox geht der Spiegel maps.mail.ru (langsam, bei 504 kleiner teilen).
import sys, os, json, gzip, math, time, urllib.request, urllib.parse, collections

LAT0, LON0 = 50.85, 14.74
KX = 111320 * math.cos(math.radians(50.85)); KZ = 111320; TS = 1000
def xz(lon, lat): return ((lon - LON0) * KX, (LAT0 - lat) * KZ)

REGIONEN = {   # lat0, lon0, lat1, lon1 (grob, Stadt + Umland)
  'loebau':   (51.05, 14.58, 51.15, 14.76),
  'goerlitz': (51.10, 14.90, 51.20, 15.05),
  'bautzen':  (51.13, 14.35, 51.23, 14.50),
}
SPIEGEL = ['https://maps.mail.ru/osm/tools/overpass/api/interpreter', 'https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']

FAHR = {'trunk', 'trunk_link', 'primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link', 'unclassified'}
ZEICHNEN = {'motorway', 'motorway_link', 'residential', 'living_street', 'service', 'track', 'road', 'pedestrian'}
KLASSE = {'trunk': 0, 'primary': 1, 'secondary': 2, 'tertiary': 3, 'unclassified': 4, 'residential': 5, 'living_street': 6, 'service': 7, 'track': 8, 'motorway': 9, 'road': 5, 'pedestrian': 6}

def holen(bb, teile=3):
    """Overpass in teile×teile Teilflächen; bei Fehler Teilfläche vierteln."""
    out = {'elements': []}; seen = set()
    def q(b):
        s, w, n, e = b
        return ('[out:json][timeout:120];(way["highway"~"^(trunk|primary|secondary|tertiary|unclassified|motorway|residential|living_street|service|track|road|pedestrian)(_link)?$"](%f,%f,%f,%f);way["building"](%f,%f,%f,%f);way["natural"="water"](%f,%f,%f,%f);'
                'way["waterway"~"river|stream|canal"](%f,%f,%f,%f);node["place"~"town|village|city|hamlet"](%f,%f,%f,%f););out tags geom;') % ((s, w, n, e) * 5)
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'regionen', '_cache'); os.makedirs(cache, exist_ok=True)
    def nimm(d):
        for el in d.get('elements', []):
            k = (el['type'], el['id'])
            if k not in seen: seen.add(k); out['elements'].append(el)
    def eins(b, tiefe=0):
        cf = os.path.join(cache, '%.5f_%.5f_%.5f_%.5f.json.gz' % b)   # fertige Teilflächen merken: erneuter Aufruf macht nur die fehlenden
        if os.path.exists(cf): nimm(json.load(gzip.open(cf, 'rt'))); return
        for u in SPIEGEL:
            try:
                r = urllib.request.urlopen(urllib.request.Request(u, data=urllib.parse.urlencode({'data': q(b)}).encode(), headers={'User-Agent': 'region-kacheln/1'}), timeout=200)
                d = json.load(r); nimm(d); gzip.open(cf, 'wt').write(json.dumps(d))
                print('  Teil', b, len(d.get('elements', [])), 'Elemente', file=sys.stderr); return
            except Exception as ex:
                print('  Fehler', u, b, str(ex)[:80], file=sys.stderr); time.sleep(3)
        if tiefe < 2:
            s, w, n, e = b; ms, mw = (s + n) / 2, (w + e) / 2
            for c in [(s, w, ms, mw), (s, mw, ms, e), (ms, w, n, mw), (ms, mw, n, e)]: eins(c, tiefe + 1)
        else: out.setdefault('fehlt', []).append(b); print('  FEHLT (später erneut aufrufen):', b, file=sys.stderr)
    s, w, n, e = bb
    for a in range(teile):
        for c in range(teile):
            eins((s + (n - s) * a / teile, w + (e - w) * c / teile, s + (n - s) * (a + 1) / teile, w + (e - w) * (c + 1) / teile))
    return out

def zahl(v, d=None):
    try: return float(str(v).split(';')[0].replace(',', '.').replace('m', '').strip())
    except Exception: return d

def main():
    a = sys.argv[1:]
    if not a: print(__doc__ or 'siehe Kopf'); return
    reg = a[0]; name = a[a.index('--name') + 1] if '--name' in a else reg
    bb = REGIONEN[reg] if reg in REGIONEN else tuple(float(v) for v in reg.split(','))
    if '--osm' in a: osm = json.load(open(a[a.index('--osm') + 1]))
    elif '--holen' in a:
        osm = holen(bb); roh = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'regionen', name, 'osm_roh.json.gz')
        os.makedirs(os.path.dirname(roh), exist_ok=True); gzip.open(roh, 'wt').write(json.dumps(osm))
    else: raise SystemExit('--osm DATEI oder --holen angeben')
    X0, Z0 = xz(bb[1], bb[2]); X1, Z1 = xz(bb[3], bb[0])
    tiles = collections.defaultdict(lambda: {'s': [], 'h': [], 'w': [], 'f': [], 'o': []})
    st = collections.Counter(); km = collections.Counter()
    key = lambda x, z: (math.floor(x / TS), math.floor(z / TS))
    inside = lambda x, z: X0 <= x <= X1 and Z0 <= z <= Z1
    for el in osm['elements']:
        t = el.get('tags', {})
        if el['type'] == 'node':
            x, z = xz(el['lon'], el['lat'])
            if inside(x, z): tiles[key(x, z)]['o'].append([t.get('place'), t.get('name', ''), round(x, 1), round(z, 1)]); st['orte'] += 1
            continue
        g = el.get('geometry') or []
        P = [xz(p['lon'], p['lat']) for p in g if p]
        if len(P) < 2: continue
        P = [(round(x, 1), round(z, 1)) for x, z in P]
        if 'highway' in t:
            hw = t['highway']
            if hw in FAHR: stufe = 'befahrbar'
            elif hw in ZEICHNEN: stufe = 'gezeichnet'
            else: st['weg_spaeter'] += 1; continue   # Pfade/Radwege/Treppen: Gravel/MTB später
            # Weg an Kachelgrenzen zerlegen: jedes Teilstück gehört der Kachel seines Anfangs (wie mk85 im Spiel), Punkte doppelt an der Naht
            seg = [P[0]]; k0 = key(*P[0]); L = 0
            for p in P[1:]:
                L += math.hypot(p[0] - seg[-1][0], p[1] - seg[-1][1]); seg.append(p); k = key(*p)
                if k != k0 or p is P[-1]:
                    if inside(*seg[0]): tiles[k0]['s'].append([KLASSE.get(hw.replace('_link', ''), 5), 1 if stufe == 'befahrbar' else 0, t.get('ref', ''), t.get('name', ''), t.get('surface', ''), int(zahl(t.get('lanes'), 0) or 0), 1 if t.get('oneway') == 'yes' else 0, 1 if t.get('bridge') else 0, [c for q in seg for c in q]])
                    seg = [p]; k0 = k
            if inside(*P[0]): km[stufe] += L / 1000; km[hw] += L / 1000
        elif 'building' in t:
            cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P)
            if not inside(cx, cz): continue
            h = zahl(t.get('height')); lv = zahl(t.get('building:levels'))
            tiles[key(cx, cz)]['h'].append([t.get('building'), h, lv, t.get('roof:shape', ''), t.get('roof:levels', ''), [c for q in P for c in q]]); st['haeuser'] += 1
        elif t.get('natural') == 'water':
            cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P)
            if inside(cx, cz): tiles[key(cx, cz)]['w'].append([t.get('water', ''), t.get('name', ''), [c for q in P for c in q]]); st['seen'] += 1
        elif 'waterway' in t:
            if inside(*P[0]): tiles[key(*P[0])]['f'].append([t['waterway'], t.get('name', ''), [c for q in P for c in q]]); st['fluesse'] += 1
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'regionen', name); os.makedirs(od, exist_ok=True)
    idx = []; groessen = []
    for (i, j), T in sorted(tiles.items()):
        b = gzip.compress(json.dumps(T, separators=(',', ':'), ensure_ascii=False).encode(), 9)
        open(os.path.join(od, 'k_%d_%d.json.gz' % (i, j)), 'wb').write(b); groessen.append(len(b))
        idx.append({'i': i, 'j': j, 'bb': [i * TS, j * TS, (i + 1) * TS, (j + 1) * TS], 'n': {k: len(v) for k, v in T.items() if v}, 'bytes': len(b)})
    stat = {'region': name, 'bbox_latlon': bb, 'bbox_xz': [round(X0), round(Z0), round(X1), round(Z1)], 'flaeche_km2': round((X1 - X0) * (Z1 - Z0) / 1e6, 1),
            'kacheln': len(idx), 'bytes_gesamt': sum(groessen), 'bytes_max': max(groessen or [0]), 'bytes_mittel': round(sum(groessen) / max(1, len(groessen))),
            'km': {k: round(v, 1) for k, v in km.most_common()}, 'anzahl': dict(st), 'fehlende_teilflaechen': osm.get('fehlt', [])}
    json.dump({'stand': time.strftime('%Y-%m-%d'), 'projektion': {'lat0': LAT0, 'lon0': LON0, 'ts': TS}, 'stat': stat, 'kacheln': idx}, open(os.path.join(od, 'index.json'), 'w'), ensure_ascii=False)
    print(json.dumps(stat, ensure_ascii=False, indent=1))

if __name__ == '__main__': main()
