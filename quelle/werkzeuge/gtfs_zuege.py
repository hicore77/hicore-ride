"""0.206.0 Zug- und Straßenbahnfahrplan aus GTFS Deutschland (gtfs.de, Daten DELFI e.V., CC BY 4.0) → quelle/bahn/fahrplan.json (window.ZUGFP).
Quellen: https://download.gtfs.de/germany/rv_free/latest.zip (Regionalverkehr: RB/RE, trilex, ODEG, ČD-Grenzlinien, Zittauer Schmalspurbahn „DRB“)
         https://download.gtfs.de/germany/nv_free/latest.zip (Nahverkehr: nur Straßenbahn Görlitz, route_type 0/900)
Aus der Cloud sind die Adressen gesperrt: in der Higgsfield-Sandbox ausführen, Ergebnis gzip+base64 in 3-KB-Stücken mit md5 holen (wie gtfs_busse.py).
Schritte:  python3 gtfs_zuege.py filtern rv.zip region_rv.json   (Halte im Rechteck 50,70–51,30 N / 14,25–15,10 O, Fahrten mit Halten darin)
           python3 gtfs_zuege.py filtern nv.zip region.json      (gleiches Format; gtfs_busse.py filtern erzeugt es schon)
           python3 gtfs_zuege.py                                  (→ zuege.json, als quelle/bahn/fahrplan.json ablegen)
Format: S = Halte [x, z, Name] (Spielkoordinaten, Halte im 30-m-Raster zusammengelegt), R = Linien [Name, 'zug'|'tram'], P = Halteverläufe [[Halt, Ankunft, Abfahrt] min ab Start],
        T = Fahrten [Verlauf, Startminute, Wochentage Bit0=Mo, Linie]. Wochentage aus der Referenzwoche Mo 07.12. – So 13.12.2026 (anpassen, wenn der Feed neuer ist).
Doppelte Fahrten (gleiche Halte, Startminute, Tage; z. B. ODEG und „ODEG HAFAS“) nur einmal. Die Zuordnung zu den Gleisen macht das Spiel (ZFP in src.html)."""
import csv, io, zipfile, json, sys, math, datetime, collections

def filtern(zf, out):
    z = zipfile.ZipFile(zf)
    def rd(n): return csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig'))
    LA0, LA1, LO0, LO1 = 50.70, 51.30, 14.25, 15.10
    stops = {}
    for r in rd('stops.txt'):
        try: la, lo = float(r['stop_lat']), float(r['stop_lon'])
        except ValueError: continue
        if LA0 < la < LA1 and LO0 < lo < LO1: stops[r['stop_id']] = [r['stop_name'], la, lo, r['parent_station']]
    rows = {}
    with z.open('stop_times.txt') as f:
        t = io.TextIOWrapper(f, 'utf-8-sig'); h = t.readline().strip().split(',')
        I = {k: h.index(k) for k in ('trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence')}
        for line in t:
            p = line.rstrip('\n').split(',')
            if p[I['stop_id']] in stops: rows.setdefault(p[I['trip_id']], []).append((int(p[I['stop_sequence']]), p[I['arrival_time']], p[I['departure_time']], p[I['stop_id']]))
    trips = {r['trip_id']: (r['route_id'], r['service_id']) for r in rd('trips.txt') if r['trip_id'] in rows}
    routes = {r['route_id']: (r['route_short_name'], r['route_type'], r['agency_id']) for r in rd('routes.txt')}
    ag = {r['agency_id']: r['agency_name'] for r in rd('agency.txt')}
    cal = {r['service_id']: r for r in rd('calendar.txt')}
    cd = {}
    for r in rd('calendar_dates.txt'): cd.setdefault(r['service_id'], []).append((r['date'], r['exception_type']))
    json.dump({'stops': stops, 'rows': rows, 'trips': trips, 'routes': routes, 'ag': ag, 'cal': cal, 'cd': cd}, open(out, 'w'))

def zuordnen():
    lat0, lon0 = 50.85, 14.74; K = 111320 * math.cos(lat0 * math.pi / 180)
    f = lambda la, lo: (round((lo - lon0) * K), round((lat0 - la) * 111320))
    DAYS = [datetime.date(2026, 12, 7) + datetime.timedelta(d) for d in range(7)]
    WD = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    def tmin(s):
        h, m, x = s.split(':'); return int(h) * 60 + int(m) + int(x) / 60
    S = []; Sidx = {}; P = []; Pidx = {}; T = []; R = []; Ridx = {}; seen = set(); st = collections.Counter()
    def src(fn, keep):
        D = json.load(open(fn))
        def mask(sid):
            m = 0; c = D['cal'].get(sid); ex = dict(D['cd'].get(sid, []))
            for i, d in enumerate(DAYS):
                ds = d.strftime('%Y%m%d'); on = bool(c and c['start_date'] <= ds <= c['end_date'] and c[WD[i]] == '1')
                if ex.get(ds) == '1': on = True
                if ex.get(ds) == '2': on = False
                if on: m |= 1 << i
            return m
        for tid, (rid, sid) in D['trips'].items():
            r = D['routes'].get(rid)
            if not r or not keep(r): st['typ'] += 1; continue
            rows = sorted(D['rows'].get(tid, []))
            if len(rows) < 2: st['kurz'] += 1; continue
            m = mask(sid)
            if not m: st['nicht_in_woche'] += 1; continue
            t0 = tmin(rows[0][2]); seq = []
            for q in rows:
                s = D['stops'][q[3]]; xy = f(s[1], s[2]); key = (round(xy[0] / 30), round(xy[1] / 30))
                if key not in Sidx: Sidx[key] = len(S); S.append([xy[0], xy[1], s[0]])
                seq.append((Sidx[key], round(tmin(q[1]) - t0, 1), round(tmin(q[2]) - t0, 1)))
            typ = 'tram' if r[1] in ('0', '900') else 'zug'
            sig = (tuple(x[0] for x in seq), round(t0), m)
            if sig in seen: st['doppelt'] += 1; continue
            seen.add(sig); pk = tuple(seq)
            if pk not in Pidx: Pidx[pk] = len(P); P.append([list(x) for x in seq])
            rk = (r[0], typ)
            if rk not in Ridx: Ridx[rk] = len(R); R.append([r[0], typ])
            T.append([Pidx[pk], round(t0, 1), m, Ridx[rk]]); st['ok_' + typ] += 1
    src('region_rv.json', lambda r: r[1] == '2' or r[1].startswith('10'))
    src('region.json', lambda r: r[1] in ('0', '900'))
    T.sort(key=lambda t: (t[3], t[1]))
    js = json.dumps({'v': 'DELFI e.V. via gtfs.de (rv_free + nv_free), Stand 05.12.2026, CC BY 4.0', 'S': S, 'R': R, 'P': P, 'T': T}, separators=(',', ':'), ensure_ascii=False)
    open('zuege.json', 'w').write(js)
    print(dict(st), 'Halte', len(S), 'Verläufe', len(P), 'Fahrten', len(T), 'Bytes', len(js.encode()))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'filtern': filtern(sys.argv[2], sys.argv[3])
    else: zuordnen()
