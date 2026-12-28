#!/usr/bin/env python3
"""0.399.0 Art der Denkmale (Schlüssel `dt` in quelle/<welt>/osm_obj.json, ein Buchstabe je Eintrag in p.denkmal).

Quelle: OSM-Auszüge /mnt/project-files/osm-auszug/{nord,sax,erz,dolo}.jsonl.gz (werkzeuge/osm_auszug.py), Merkmale historic=memorial/monument, memorial=*, Inschrift, Beschreibung.
p Tafel, w Kriegerdenkmal, o Obelisk/Säule, t Stein, s Stele, b Büste, u Statue, k Skulptur, c Kreuz, l Stolperstein, - unbekannt (dann entscheidet im Spiel der Name).
Nach jedem Lauf von osm_objekte.py, dolo_objekte.py oder runden_objekte.py neu starten (die schreiben osm_obj.json ohne dt). Aufruf: python3 quelle/werkzeuge/denkmal_art.py
"""
import gzip, json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)) + '/..'
AUS = os.environ.get('AUSZUG', '/mnt/project-files/osm-auszug')
ART = [('stolper', 'l'), ('plaque|tafel|high_water', 'p'), ('war_memorial', 'w'), ('obelisk|column|distanz|meilen', 'o'), ('statue', 'u'), ('sculpt|vehicle|arch', 'k'), ('bust', 'b'), ('stele|mordwange|grave', 's'), ('cross', 'c'), ('stone|monolith', 't')]
def art(k):
    m = (k.get('memorial') or k.get('memorial:type') or '').lower(); tx = ' '.join(str(k.get(a, '')) for a in ('name', 'description', 'description:de', 'inscription', 'note')).lower()
    for p, b in ART:
        if re.search(p, m): return b
    if re.search(r'gefallen|krieg|padl|caduti|obět|válk|opfer', tx): return 'w'
    return '-'
def lesen(f):
    L = []
    with gzip.open('%s/%s.jsonl.gz' % (AUS, f), 'rt', encoding='utf8') as h:
        for z in h:
            if 'memorial' not in z and 'monument' not in z: continue
            d = json.loads(z); k = d.get('k') or {}
            if k.get('historic') not in ('memorial', 'monument') and 'memorial' not in k: continue
            g = d['g']; n = len(g) // 2; L.append((sum(g[0::2]) / n, sum(g[1::2]) / n, art(k)))
    return L
if __name__ == '__main__':
    C = {}
    for w, f in (('zg2', 'nord'), ('sax', 'sax'), ('erz', 'erz'), ('erz40', 'erz'), ('erz60', 'erz'), ('erz80', 'erz'), ('erz150', 'erz'), ('dolo', 'dolo')):
        p = '%s/%s/osm_obj.json' % (H, w); D = json.load(open(p, encoding='utf8')); Q = D['p'].get('denkmal') or []
        if not Q: continue
        if w == 'zg2': la, lo = 50.85, 14.74
        else: N = json.load(open('%s/%s/net.json' % (H, w), encoding='utf8')); la, lo = N['lat0'], N['lon0']
        KX = 111320 * math.cos(math.radians(la)); L = C.get(f) or C.setdefault(f, lesen(f)); P = [((x - lo) * KX, -(y - la) * 111320, a) for x, y, a in L]; s = ''; fern = 0
        for q in Q:
            b = min(P, key=lambda e: (e[0] - q[0]) ** 2 + (e[1] - q[1]) ** 2); d = math.hypot(b[0] - q[0], b[1] - q[1]); s += b[2] if d < 4 else '-'; fern += d >= 4
        D['dt'] = s; json.dump(D, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(w, len(Q), 'ohne Treffer', fern, {a: s.count(a) for a in sorted(set(s))})
