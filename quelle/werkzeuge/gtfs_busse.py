"""0.201.0 Busfahrplan für die Linien aus bus.json (werkzeuge/osm_busse.py).
Quelle: GTFS Deutschland Nahverkehr von gtfs.de (Daten DELFI e.V., Lizenz CC BY 4.0), https://download.gtfs.de/germany/nv_free/latest.zip (ca. 350 MB).
Aus der Cloud gesperrt: in der Higgsfield-Sandbox laufen lassen (nv.zip und bus.json im selben Ordner), Ergebnis fahrplan.json (ca. 100 KB, 19 KB gz) nach quelle/bus/.
  python3 gtfs_busse.py filtern   # Halte im Rechteck 50,70–51,30° N / 14,25–15,10° O, deren stop_times, Fahrten, Linien, Kalender → region.json
  python3 gtfs_busse.py           # Fahrten den OSM-Linien zuordnen → fahrplan.json
Zuordnung: route_short_name = OSM-ref, Busse (route_type 3/7xx), Halte der Fahrt in Reihenfolge ≤ 75 m an den OSM-Halten, mindestens die Hälfte getroffen.
Format: {"v": Quelle, "L": {OSM-Linienindex: {"P": [[Abfahrt je OSM-Halt in Zehntelminuten ab erstem bedientem Halt, −1 = nicht bedient]], "T": [[Muster, Start in Minuten, Wochentage Bit0=Mo]]}}}
Wochentage aus der Referenzwoche Mo 07.12. – So 13.12.2026 (anpassen, wenn der Feed neuer ist)."""
import csv, io, zipfile, json, sys, math, collections, datetime, gzip

def filtern():
    z = zipfile.ZipFile('nv.zip')
    def rd(n): return csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig'))
    LA0, LA1, LO0, LO1 = 50.70, 51.30, 14.25, 15.10
    stops = {}
    for r in rd('stops.txt'):
        try: la, lo = float(r['stop_lat']), float(r['stop_lon'])
        except: continue
        if LA0 < la < LA1 and LO0 < lo < LO1: stops[r['stop_id']] = [r['stop_name'], la, lo, r['parent_station']]
    rows = {}
    with z.open('stop_times.txt') as f:
        t = io.TextIOWrapper(f, 'utf-8-sig'); t.readline()
        for line in t:
            p = line.split(',')
            if p[3] in stops: rows.setdefault(p[0], []).append((int(p[4]), p[1], p[2], p[3]))
    trips = {r['trip_id']: (r['route_id'], r['service_id']) for r in rd('trips.txt') if r['trip_id'] in rows}
    routes = {r['route_id']: (r['route_short_name'], r['route_type'], r['agency_id']) for r in rd('routes.txt')}
    ag = {r['agency_id']: r['agency_name'] for r in rd('agency.txt')}
    cal = {r['service_id']: r for r in rd('calendar.txt')}
    cd = {}
    for r in rd('calendar_dates.txt'): cd.setdefault(r['service_id'], []).append((r['date'], r['exception_type']))
    json.dump({'stops': stops, 'rows': rows, 'trips': trips, 'routes': routes, 'ag': ag, 'cal': cal, 'cd': cd}, open('region.json', 'w'))
    print('Halte', len(stops), 'Fahrten', len(rows))

def zuordnen():
    D = json.load(open('region.json')); B = json.load(open('bus.json'))
    lat0, lon0 = 50.85, 14.74; K = 111320 * math.cos(lat0 * math.pi / 180)
    f = lambda la, lo: ((lo - lon0) * K, (lat0 - la) * 111320)
    SXY = {k: f(v[1], v[2]) for k, v in D['stops'].items()}
    DAYS = [datetime.date(2026, 12, 7) + datetime.timedelta(d) for d in range(7)]
    WD = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    def mask(sid):
        m = 0; c = D['cal'].get(sid); ex = dict(D['cd'].get(sid, []))
        for i, d in enumerate(DAYS):
            ds = d.strftime('%Y%m%d'); on = bool(c and c['start_date'] <= ds <= c['end_date'] and c[WD[i]] == '1')
            if ex.get(ds) == '1': on = True
            if ex.get(ds) == '2': on = False
            if on: m |= 1 << i
        return m
    def tsec(s):
        h, m, x = s.split(':'); return int(h) * 3600 + int(m) * 60 + int(x)
    L = []
    for l in B:
        p = l['p']; P = [(p[0], p[1])]
        for i in range(2, len(p), 2): P.append((P[-1][0] + p[i], P[-1][1] + p[i + 1]))
        cum = [0]
        for a, b in zip(P, P[1:]): cum.append(cum[-1] + math.dist(a, b))
        def proj(x, z):
            best = (1e9, 0)
            for i in range(len(P) - 1):
                a, b = P[i], P[i + 1]; dx, dz = b[0] - a[0], b[1] - a[1]; ll = dx * dx + dz * dz or 1e-9; u = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / ll))
                d = math.dist((a[0] + dx * u, a[1] + dz * u), (x, z))
                if d < best[0]: best = (d, cum[i] + u * math.sqrt(ll))
            return best
        L.append({'ref': l['r'], 'H': [(h[0], h[1]) for h in l['h']], 'Hp': [(h[2], h[3]) if len(h) > 3 else None for h in l['h']], 'Hs': [proj(h[0], h[1])[1] for h in l['h']]})
    byref = collections.defaultdict(list)
    for li, x in enumerate(L): byref[x['ref']].append(li)
    stat = collections.Counter(); out = collections.defaultdict(list); RAD = 75
    for tid, rows in D['rows'].items():
        rid, sid = D['trips'][tid]; rs, rt, ag = D['routes'][rid]
        if not (rt == '3' or rt.startswith('7')): stat['nichtbus'] += 1; continue
        rows.sort(); m = mask(sid)
        if not m: stat['nicht_in_woche'] += 1; continue
        cand = byref.get(rs)
        if not cand: stat['ohne_osm'] += 1; continue
        T = [(SXY[r[3]], tsec(r[1]), tsec(r[2])) for r in rows]
        best = None
        for li in cand:
            H = L[li]['H']; Hp = L[li]['Hp']; k0 = 0; mt = []
            for hi, h in enumerate(H):
                bk, bd = -1, RAD
                for k in range(k0, min(len(T), k0 + 6)):
                    d = min(math.dist(T[k][0], h), math.dist(T[k][0], Hp[hi]) if Hp[hi] else 1e9)
                    if d < bd: bd, bk = d, k
                if bk >= 0: mt.append((hi, bk)); k0 = bk + 1
            sc = len(mt) / max(1, min(len(H), len(T)))
            if len(mt) >= 2 and (best is None or sc > best[0]): best = (sc, li, mt)
        if not best or best[0] < 0.5: stat['kein_match'] += 1; continue
        sc, li, mt = best; Hs = L[li]['Hs']; tm = [None] * len(L[li]['H'])
        for hi, k in mt: tm[hi] = (T[k][1], T[k][2])
        idx = [hi for hi, _ in mt]
        for a, b in zip(idx, idx[1:]):
            for hi in range(a + 1, b):
                u = (Hs[hi] - Hs[a]) / max(1, Hs[b] - Hs[a]); t = tm[a][1] + (tm[b][0] - tm[a][1]) * u; tm[hi] = (t, t)
        t0 = tm[idx[0]][1]
        out[li].append((tuple(-1 if x is None else round((x[1] - t0) / 6) for x in tm), round(t0 / 60), m)); stat['ok'] += 1
    FP = {}
    for li, arr in out.items():
        pats = []; pi = {}; dd = {}
        for pat, t0, m in sorted(arr, key=lambda x: x[1]):
            if pat not in pi: pi[pat] = len(pats); pats.append(list(pat))
            dd[(pi[pat], t0)] = dd.get((pi[pat], t0), 0) | m
        FP[li] = {'P': pats, 'T': [[a, b, m] for (a, b), m in sorted(dd.items(), key=lambda x: x[0][1])]}
    js = json.dumps({'v': 'DELFI e.V. via gtfs.de, Stand 05.12.2026, CC BY 4.0', 'L': FP}, separators=(',', ':'))
    open('fahrplan.json', 'w').write(js)
    print(dict(stat), 'Linien mit Fahrplan', len(FP), 'von', len(L), len(js) // 1024, 'KB', len(gzip.compress(js.encode())) // 1024, 'KB gz')

if __name__ == '__main__':
    filtern() if sys.argv[1:] == ['filtern'] else zuordnen()
