# 0.366.0 Feld-, Wald-, Wiesen-, Platten- und Fußwege mit Belag und Wegegrad aus OSM für alle Kartenwelten
# (Heiko 27.12.2026 15:16: „bitte überall dort entsprechende Wege machen, wo sie auch per OSM sozusagen so gekennzeichnet sind“).
#
#   python3 osm_wege.py karte     Weglinien je Gebiet aus Overture Maps (S3, OSM-Ableitung, ODbL): ARB/seg.pkl
#   python3 osm_wege.py merkmale  Merkmale dieser Wege (surface, tracktype, smoothness, width, access …) aus dem OSM-Planeten (offizieller S3-Spiegel, ODbL): ARB/tags.txt
#                                 liest nur den Weg-Abschnitt der Datei (ca. 30 GB durchlaufen, nichts davon gespeichert), 6 bis 8 Minuten, braucht g++ und zlib
#   python3 osm_wege.py bau       quelle/<welt>/ways.bin (Sächsische Schweiz, Dolomiten, ERZTALER 40 bis 150) und Betonplatten/Betonspuren in quelle/zg2/ways.bin
#
# Overture allein reicht nicht: dort gibt es nur sieben grobe Beläge, keinen Wegegrad und keine Betonplatten.
# ARB = Arbeitsordner (Umgebungsvariable ARB, sonst /tmp/osm_wege); nichts davon gehört ins Repo.
#
# ways.bin 'WAY2': N, je Weg <BBBBBBHIii: Klasse (10 track, 11 path, 12 footway, 13 cycleway, 14 bridleway), Breite*10, Belag sf, Wegegrad | smoothness<<4,
#   Flags (8 Brücke, 32 Belag geschätzt, 64 privat), 0, Punkte n, OSM-Wegnummer, Anfang x/z in 0,5 m; danach n-1 mal int16-Schritte in 0,5 m.
#   ('WAY1' in zg2: alles int16 ab 0; die ERZTALER-Karten sind dafür zu groß.)
# Belag sf wie WAY_SURF im Spiel, neu: 14 Betonplatten (concrete:plates), 15 Betonspuren (concrete:lanes, zwei Plattenreihen mit Gras dazwischen).
import sys, os, re, json, math, struct, pickle, collections, time, base64
Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
ARB = os.environ.get('ARB', '/tmp/osm_wege')
REL = 'release/2026-12-16.0'
PLANET = 'https://osm-planet-eu-central-1.s3.eu-central-1.amazonaws.com/planet/pbf/2026/planet-261221.osm.pbf'
BB = {'sax': (13.95, 50.845, 14.29, 50.975), 'erz': (13.42, 50.64, 13.86, 51.03), 'dolo': (11.90, 46.385, 12.22, 46.595), 'nord': (14.28, 50.79, 15.06, 51.275)}

# ---------------------------------------------------------------- karte
def karte():
    import fsspec, pyarrow.parquet as pq, pyarrow.compute as pc, urllib.request, concurrent.futures as cf
    B = 'https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'
    def keys(prefix):
        out = []; tok = None
        while True:
            u = B + '?list-type=2&prefix=' + prefix + ('&continuation-token=' + tok if tok else ''); s = urllib.request.urlopen(u).read().decode()
            out += re.findall('<Key>([^<]*)', s); m = re.search('<NextContinuationToken>([^<]*)', s)
            if not m: return out
            tok = m.group(1).replace('+', '%2B').replace('/', '%2F').replace('=', '%3D')
    fs = fsspec.filesystem('http'); COL = ['class', 'sources', 'geometry', 'bbox']; E4 = ('xmin', 'xmax', 'ymin', 'ymax')
    def scan(k):
        for _ in range(5):
            try:
                pf = pq.ParquetFile(fs.open(B + k, block_size=1 << 20)); md = pf.metadata; out = []
                ix = {n: next(j for j in range(md.num_columns) if md.schema.column(j).path == 'bbox.' + n) for n in E4}
                for i in range(md.num_row_groups):
                    s = {n: md.row_group(i).column(j).statistics for n, j in ix.items()}
                    hit = [w for w, b in BB.items() if not (s['xmin'].min > b[2] or s['xmax'].max < b[0] or s['ymin'].min > b[3] or s['ymax'].max < b[1])]
                    if not hit: continue
                    t = pf.read_row_group(i, columns=COL); bb = t.column('bbox').combine_chunks(); F = {n: pc.struct_field(bb, n) for n in E4}
                    for w in hit:
                        b = BB[w]; q = t.filter(pc.and_(pc.and_(pc.less(F['xmin'], b[2]), pc.greater(F['xmax'], b[0])), pc.and_(pc.less(F['ymin'], b[3]), pc.greater(F['ymax'], b[1]))))
                        if q.num_rows: out.append((w, q))
                return out
            except Exception as e: err = e; time.sleep(2)
        raise RuntimeError('%s: %s' % (k, err))
    R = {w: [] for w in BB}
    with cf.ThreadPoolExecutor(24) as ex:
        for o in ex.map(scan, [k for k in keys(REL + '/theme=transportation/type=segment/') if k.endswith('.parquet')]):
            for w, q in o: R[w] += q.drop(['bbox']).to_pylist()
    print({w: len(v) for w, v in R.items()}); pickle.dump(R, open(ARB + '/seg.pkl', 'wb'))

def osm_id(r):
    for x in r['sources']:
        q = x.get('record_id') or ''
        if q[:1] == 'w': return int(q[1:].split('@')[0])

# ---------------------------------------------------------------- merkmale
DEC = r'''
#include <zlib.h>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <string>
typedef const unsigned char* P;
static inline uint64_t vi(P&p){ uint64_t r=0;int s=0; for(;;){ unsigned c=*p++; r|=(uint64_t)(c&127)<<s; if(c<128) return r; s+=7; } }
/* ein OSMData-Block: Merkmale der gesuchten Wege als Zeilen id\x1fkey=wert\x1f… */
extern "C" long dec(P b,long n,const int64_t*W,long nw,char*out,long cap){
  P p=b,e=b+n,z=0; long zl=0,rl=0; while(p<e){ uint64_t t=vi(p); if((t&7)==0){ uint64_t v=vi(p); if(t==0x10) rl=v; } else { uint64_t l=vi(p); if(t==0x1a){z=p;zl=l;} p+=l; } }
  if(!z) return -1; std::vector<unsigned char> R(rl+16); uLongf dl=rl; if(uncompress(R.data(),&dl,z,zl)!=Z_OK) return -2;
  std::vector<std::pair<P,int>> S; std::string o; p=R.data(); e=p+dl; std::vector<std::pair<P,long>> G;
  while(p<e){ uint64_t t=vi(p); if((t&7)==0){ vi(p); continue; } uint64_t l=vi(p); P q=p,qe=p+l; p+=l;
    if(t==0x0a){ while(q<qe){ uint64_t u=vi(q); uint64_t m=vi(q); if(u==0x0a) S.push_back({q,(int)m}); q+=m; } } else if(t==0x12) G.push_back({q,(long)l}); }
  auto add=[&](std::pair<P,int> s){ for(int i=0;i<s.second;i++){ char c=s.first[i]; o+=(c=='\n'||c=='\r'||c=='\x1f')?' ':c; } };
  for(auto&g:G){ P q=g.first,qe=q+g.second; while(q<qe){ uint64_t t=vi(q); uint64_t l=vi(q); P w=q,we=q+l; q+=l; if(t!=0x1a) continue;
      if(*w!=0x08) return -3; w++; int64_t id=vi(w); if(!std::binary_search(W,W+nw,id)) continue;
      std::vector<uint32_t> K,V; while(w<we){ uint64_t u=vi(w); if((u&7)==0){ vi(w); continue; } uint64_t m=vi(w); P a=w,ae=w+m; w+=m; if(u==0x12) while(a<ae) K.push_back(vi(a)); else if(u==0x1a) while(a<ae) V.push_back(vi(a)); }
      o+=std::to_string(id); for(size_t i=0;i<K.size();i++){ o+='\x1f'; add(S[K[i]]); o+='='; add(S[V[i]]); } o+='\n'; } }
  if((long)o.size()>cap) return -4; memcpy(out,o.data(),o.size()); return o.size(); }
'''
def merkmale():
    import ctypes, subprocess, threading, zlib, requests, numpy as np, concurrent.futures as cf
    open(ARB + '/dec.cpp', 'w').write(DEC); subprocess.run(['g++', '-O2', '-shared', '-fPIC', '-o', ARB + '/dec.so', ARB + '/dec.cpp', '-lz'], check=True)
    L = ctypes.CDLL(ARB + '/dec.so'); L.dec.restype = ctypes.c_long; L.dec.argtypes = [ctypes.c_char_p, ctypes.c_long, ctypes.c_void_p, ctypes.c_long, ctypes.c_char_p, ctypes.c_long]
    W = np.array(sorted({i for l in pickle.load(open(ARB + '/seg.pkl', 'rb')).values() for i in map(osm_id, l) if i}), np.int64); print(len(W), 'Wegnummern', flush=True)
    SZ = int(requests.head(PLANET, timeout=60).headers['Content-Length']); loc = threading.local()
    def get(a, b):
        for k in range(6):
            try:
                if not hasattr(loc, 's'): loc.s = requests.Session()
                r = loc.s.get(PLANET, headers={'Range': 'bytes=%d-%d' % (a, b - 1)}, timeout=60)
                if r.status_code == 206 and len(r.content) == min(b, SZ) - a: return r.content
            except Exception: loc.s = requests.Session()
            time.sleep(0.5 * (k + 1))
        raise IOError((a, b))
    def vi(b, o):
        r = s = 0
        while True:
            c = b[o]; o += 1; r |= (c & 127) << s
            if c < 128: return r, o
            s += 7
    def hdr(b, p):   # Anfang der 4-Byte-Länge → (Beginn, Größe) des Blocks
        n = struct.unpack_from('>I', b, p)[0]; o = p + 4; e = o + n; ds = None
        while o < e:
            t, o = vi(b, o)
            if t in (0x0a, 0x12): l, o = vi(b, o); o += l
            else: ds, o = vi(b, o)
        return e, ds
    def art(a):   # n / w / r des ersten Blocks ab Byte a (die Datei ist nach Knoten, Wegen, Relationen sortiert)
        b = get(a, min(SZ, a + (1 << 21))); p = b.find(b'\x0a\x07OSMData')
        if p < 4: return 'r'
        s, ds = hdr(b, p - 4); bl = b[s:s + ds] if s + ds <= len(b) else get(a + s, a + s + ds); o = 0; raw = None
        while o < len(bl):
            t, o = vi(bl, o)
            if t == 0x10: _, o = vi(bl, o)
            else: l, o = vi(bl, o); raw = zlib.decompress(bl[o:o + l]) if t == 0x1a else raw; o += l
        o = 0
        while o < len(raw):
            t, o = vi(raw, o)
            if t & 7 == 0: _, o = vi(raw, o); continue
            l, o = vi(raw, o)
            if t == 0x12: return {0x0a: 'n', 0x12: 'n', 0x1a: 'w', 0x22: 'r'}[raw[o]]
            o += l
        return 'n'
    def grenze(vor, lo, hi):   # erste Stelle, deren Block nicht mehr zu 'vor' gehört (auf 64 MB genau)
        while hi - lo > 1 << 26:
            m = (lo + hi) // 2
            if art(m) in vor: lo = m
            else: hi = m
        return lo, hi
    a0 = grenze('n', 0, SZ)[0]; a1 = grenze('nw', a0, SZ)[1]; CH = 16 << 20; N = (a1 - a0 + CH - 1) // CH; t0 = time.time(); print('Weg-Abschnitt', a0, a1, N, 'Stücke', flush=True)
    def job(i):
        s = a0 + i * CH; e = min(SZ, s + CH); b = get(s, min(SZ, e + (3 << 20))); p = b.find(b'\x0a\x07OSMData') - 4; out = []; buf = ctypes.create_string_buffer(1 << 22)
        while 0 <= p < e - s:
            q, ds = hdr(b, p)
            if q + ds > len(b): b += get(s + len(b), min(SZ, s + q + ds + (1 << 20)))
            r = L.dec(b[q:q + ds], ds, W.ctypes.data, len(W), buf, 1 << 22)
            if r < 0: raise ValueError((i, p, r))
            if r: out.append(buf.raw[:r])
            p = q + ds
            if p + 4 >= len(b): break
        return b''.join(out)
    n = 0
    with open(ARB + '/tags.txt', 'wb') as O, cf.ThreadPoolExecutor(40) as ex:
        for i, o in enumerate(ex.map(job, range(N))):
            O.write(o); n += o.count(b'\n')
            if i % 100 == 0: print(i, N, n, round(time.time() - t0), 's', flush=True)
    print('fertig', n, 'von', len(W), 'Wegen')

def tags():
    T = {}
    for l in open(ARB + '/tags.txt', encoding='utf8', errors='replace'):
        if not re.match(r'\d+\x1f', l): continue
        p = l.rstrip('\n').split('\x1f'); T[int(p[0])] = dict(kv.partition('=')[::2] for kv in p[1:])
    return T

# ---------------------------------------------------------------- bau
WELT = {'sax': ('sax', 50.91, 14.11, 900, 1800), 'dolo': ('dolo', 46.49, 12.06, 3500, None), 'erz': ('erz', 50.845, 13.635, 900, 1800), 'erz40': ('erz', 50.845, 13.635, 900, 1800),
        'erz60': ('erz', 50.845, 13.635, 900, 1800), 'erz80': ('erz', 50.845, 13.635, 900, 1800), 'erz150': ('erz', 50.845, 13.635, 900, 1800)}   # Gebiet, Ursprung, Umkreis der Strecke (Kacheln sieht man bis 1750 m, im Hochgebirge auch Gegenhänge), Rand um das Netz (wie sax_bau/erz_bau)
CL = {'track': 10, 'path': 11, 'footway': 12, 'cycleway': 13, 'bridleway': 14}
SF = {'asphalt': 0, 'chipseal': 0, 'sett': 1, 'cobblestone': 1, 'unhewn_cobblestone': 1, 'cobblestone:flattened': 1, 'paving_stones': 2, 'paving_stones:lanes': 2, 'bricks': 2, 'brick': 2, 'concrete': 3, 'metal': 3,
      'compacted': 4, 'fine_gravel': 5, 'gravel': 6, 'pebblestone': 6, 'shells': 6, 'ground': 7, 'dirt': 7, 'earth': 7, 'mud': 7, 'soil': 7, 'clay': 7, 'dirt/sand': 7, 'woodchips': 7, 'grass': 8, 'grass_paver': 8,
      'sand': 9, 'rock': 10, 'stone': 10, 'rocks': 10, 'wood': 11, 'unpaved': 12, 'paved': 13, 'concrete:plates': 14, 'concrete_plates': 14, 'concrete:lanes': 15, 'concrete_lanes': 15, 'concrete:plates:lanes': 15}
SM = {'excellent': 1, 'good': 2, 'intermediate': 3, 'bad': 4, 'very_bad': 5, 'horrible': 6, 'very_horrible': 7, 'impassable': 8}
TT = {'grade1': 1, 'grade2': 2, 'grade3': 3, 'grade4': 4, 'grade5': 5}
def belag(t):   # 'grass;ground', 'gravel, grass' → erster bekannter Wert
    for s in re.split(r'[;,]', t.get('surface', '')):
        if s.strip().lower() in SF: return SF[s.strip().lower()]
def dp(P, eps):
    if len(P) < 3: return P
    a, b = P[0], P[-1]; dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz); im, md = 0, -1
    for i in range(1, len(P) - 1):
        d = abs((P[i][0] - a[0]) * dz - (P[i][1] - a[1]) * dx) / L if L > 1e-6 else math.hypot(P[i][0] - a[0], P[i][1] - a[1])
        if d > md: md, im = d, i
    return dp(P[:im + 1], eps)[:-1] + dp(P[im:], eps) if md > eps else [a, b]
def ketten(S):   # Stücke desselben OSM-Wegs wieder zusammensetzen
    S = [list(s) for s in S]; i = 0
    while i < len(S):
        j = i + 1; hit = False
        while j < len(S):
            a, b = S[i], S[j]
            if a[-1] == b[0]: S[i] = a + b[1:]
            elif a[0] == b[-1]: S[i] = b + a[1:]
            elif a[0] == b[0]: S[i] = b[::-1] + a[1:]
            elif a[-1] == b[-1]: S[i] = a + b[::-1][1:]
            else: j += 1; continue
            S.pop(j); hit = True; j = i + 1
        i += 1
    return S
def netz(w):   # Punkte der befahrbaren Straßen einer Runden-Welt (Viertelmeter-Schritte, siehe dec3 in gnData)
    import numpy as np
    n = json.load(open(Q + w + '/net.json')); P = []
    for e in n['edges']:
        a = np.frombuffer(base64.b64decode(e[5]), '<i2').reshape(-1, 3).astype(np.int64).cumsum(0); P.append(np.stack([(a[:, 0] + (e[7] if len(e) > 7 and e[7] else 0)) / 4, (a[:, 1] + (e[8] if len(e) > 8 and e[8] else 0)) / 4], 1))
    return np.concatenate(P), n['reg']
def side_lesen(p, s):
    b = open(p, 'rb').read(); N = struct.unpack_from('<I', b, 0)[0]; o = 4; R = []
    for _ in range(N):
        c, w, sf, fl, n = struct.unpack_from('<BBBBH', b, o); at = o + 2; o += 6; d = struct.unpack_from('<%dh' % (2 * n), b, o); o += 4 * n; x = z = 0; P = []
        for j in range(n): x += d[2 * j]; z += d[2 * j + 1]; P.append((x * s, z * s))
        R.append((c, w, sf, fl, P, at))
    return bytearray(b), R
def side_platten(datei, s, linien):
    """Betonplatten-Straßen (highway=service, unclassified, residential …): Belag der passenden Nebenstraße in side.bin auf 3 (Platten) oder 4 (Spuren)"""
    import numpy as np
    from scipy.spatial import cKDTree
    D = []; A = []
    for sf, P in linien:
        for a, b in zip(P, P[1:]):
            m = max(1, math.ceil(math.dist(a, b)))
            for t in range(m + 1): D.append((a[0] + (b[0] - a[0]) * t / m, a[1] + (b[1] - a[1]) * t / m)); A.append(sf)
    if not D: return 0, 0
    T = cKDTree(np.array(D)); buf, R = side_lesen(datei, s); n = 0; km = 0
    for c, w, sf, fl, P, at in R:
        if c >= 9: continue
        G = [P[0]]
        for a, b in zip(P, P[1:]):
            m = max(1, math.ceil(math.dist(a, b) / 3)); G += [(a[0] + (b[0] - a[0]) * t / m, a[1] + (b[1] - a[1]) * t / m) for t in range(1, m + 1)]
        d, i = T.query(np.array(G)); ok = d < 2.2
        neu = 0 if ok.mean() < 0.8 else 3 if collections.Counter(A[k] for k in i[ok]).most_common(1)[0][0] == 14 else 4
        if neu: buf[at] = neu; n += 1; km += sum(math.dist(a, b) for a, b in zip(P, P[1:])) / 1000
        elif sf > 2: buf[at] = 0
    open(datei, 'wb').write(bytes(buf)); return n, round(km, 1)
def side_ohne_wege(datei, s):
    """Klassen 7 (Feldweg) und 9 (Pfad, Fußweg) der Runden-Welten stehen jetzt mit Belag in ways.bin; Brücken bleiben draußen, die zeichnet ebenfalls ways.bin"""
    b, R = side_lesen(datei, s); K = [r for r in R if r[0] < 7]; o = bytearray(struct.pack('<I', len(K)))
    for c, w, sf, fl, P, at in R:
        e = at - 2 + 6 + 4 * len(P)
        if c < 7: o += b[at - 2:e]
    open(datei, 'wb').write(bytes(o)); return len(R) - len(K)
STR = ('service', 'unclassified', 'residential', 'living_street', 'tertiary', 'pedestrian', 'road')

def bau():
    import numpy as np
    from shapely import wkb
    from scipy.spatial import cKDTree
    from PIL import Image
    T = tags(); SEG = pickle.load(open(ARB + '/seg.pkl', 'rb')); GEO = {}
    print(len(T), 'Wege mit Merkmalen')
    for g, L in SEG.items():
        W = GEO[g] = collections.defaultdict(list)
        for r in L:
            i = osm_id(r); t = T.get(i)
            if t and t.get('highway') in CL or t and t.get('highway') in STR and belag(t) in (14, 15): W[i].append([tuple(p[:2]) for p in wkb.loads(r['geometry']).coords])
    def platten(g, lat0, lon0):
        kx = 111320 * math.cos(math.radians(lat0)); return [(belag(T[i]), [((x - lon0) * kx, (lat0 - y) * 111320) for x, y in s]) for i, S in GEO[g].items() if T[i]['highway'] in STR for s in S]
    for w, (g, lat0, lon0, nah, rand) in WELT.items():
        kx = 111320 * math.cos(math.radians(lat0)); xy = lambda p: ((p[0] - lon0) * kx, (lat0 - p[1]) * 111320)
        N, reg = netz(w); NT = cKDTree(N); m = json.load(open(Q + w + '/meta.json'))['lc']; LC = np.array(Image.open(Q + w + '/lc.png'))
        def wald(x, z): i, j = int((x - m[0]) // m[2]), int((z - m[1]) // m[2]); return 0 <= i < LC.shape[1] and 0 <= j < LC.shape[0] and LC[j, i] == 1
        out = []; st = collections.Counter(); weg = collections.Counter(); inf_km = 0
        for i, S in GEO[g].items():
            t = T[i]; h = t['highway']
            if h not in CL: continue
            c = CL[h]
            if 'sidewalk' in (t.get('footway'), t.get('cycleway'), t.get('path')) or 'crossing' in (t.get('footway'), t.get('cycleway'), t.get('path')): weg['Gehsteig/Überweg'] += 1; continue
            if t.get('area') == 'yes' or t.get('indoor') == 'yes' or t.get('level', '0') not in ('0', ''): weg['Fläche/innen'] += 1; continue
            if t.get('trail_visibility') == 'no': weg['im Gelände nicht zu sehen'] += 1; continue
            if t.get('tunnel', 'no') != 'no': weg['Tunnel'] += 1; continue
            K = []
            for s in S:
                P = [xy(p) for p in s]
                if rand and not any(reg[0] - rand < x < reg[2] + rand and reg[1] - rand < z < reg[3] + rand for x, z in P): continue
                if NT.query(np.array(P[::3] + [P[-1]]))[0].min() >= nah: continue
                if NT.query(np.array(P))[0].max() < 2.2: weg['ist selbst Strecke'] += 1; continue
                K.append(P)
            acc = t.get('access') in ('private', 'no')
            for P in ketten(K):
                L = sum(math.dist(a, b) for a, b in zip(P, P[1:]))
                if c == 10 and acc and L < 80: weg['Hofzufahrt privat < 80 m'] += 1; continue
                if L < 4: weg['kürzer als 4 m'] += 1; continue
                tt = TT.get(t.get('tracktype'), 0); sm = SM.get(t.get('smoothness'), 0); sf = belag(t); inf = 0
                if sf is None:   # ohne Belag in OSM: aus dem Wegegrad, sonst nach Wegart (Fußweg im Wald = Waldboden, sonst befestigt)
                    inf = 32; inf_km += L / 1000
                    if c == 10: sf = {1: 13, 2: 6, 3: 12, 4: 7, 5: 8}.get(tt, 12)
                    elif c in (12, 13): x, z = P[len(P) // 2]; sf = 7 if c == 12 and wald(x, z) else 13
                    else: sf = 7
                b = {10: 3.0 if tt < 3 else 2.6, 11: 1.3, 12: 2.0, 13: 2.4, 14: 2.0}[c]
                if t.get('trail_visibility') in ('bad', 'horrible'): b = 1.1
                try: b = max(0.8, min(6, float(t['width'].split()[0].replace(',', '.').rstrip('m'))))
                except Exception: pass
                fl = (8 if t.get('bridge', 'no') != 'no' else 0) | inf | (64 if acc else 0); A = dp(P, 0.5); G = [(round(x * 2), round(z * 2)) for x, z in A]
                D = [G[0]]
                for q in G[1:]:   # Schritte über 16 km gibt es nicht, gleiche Punkte fallen weg
                    if q != D[-1]: D.append(q)
                if len(D) < 2: continue
                out.append(struct.pack('<BBBBBBHIii', c, round(b * 10), sf, tt | sm << 4, fl, 0, len(D), i, *D[0]) + b''.join(struct.pack('<hh', q[0] - p[0], q[1] - p[1]) for p, q in zip(D, D[1:]))); st[c, sf] += L / 1000
        b = b'WAY2' + struct.pack('<I', len(out)) + b''.join(out); open(Q + w + '/ways.bin', 'wb').write(b)
        print('==', w, len(out), 'Wege', round(sum(st.values())), 'km,', len(b) // 1024, 'KB, Belag geschätzt', round(inf_km), 'km, weggelassen', dict(weg)); print('  km je Klasse/Belag', {k: round(v, 1) for k, v in sorted(st.items())})
        print('  aus side.bin entfernt', side_ohne_wege(Q + w + '/side.bin', 0.5 if w == 'dolo' else 1), 'alte Wege')
        print('  Plattenstraßen in side.bin', *side_platten(Q + w + '/side.bin', 0.5 if w == 'dolo' else 1, platten(g, lat0, lon0)), 'km')
    # Dreiländereck: vorhandene Wege behalten, nur Betonplatten/Betonspuren über die OSM-Wegnummer unterscheiden
    p = Q + 'zg2/ways.bin'; b = bytearray(open(p, 'rb').read()); o = 8; k = collections.Counter()
    for _ in range(struct.unpack_from('<I', b, 4)[0]):
        n, i = struct.unpack_from('<HI', b, o + 6); t = T.get(i); s = belag(t) if t else None
        if b[o + 2] in (3, 14, 15) and s in (3, 14, 15) and s != b[o + 2]: b[o + 2] = s; k[s] += 1
        elif s in (14, 15) and b[o + 2] != s: k['anderer Belag', b[o + 2], s] += 1; b[o + 2] = s; b[o + 4] &= ~32
        o += 12 + 4 * n
    open(p, 'wb').write(bytes(b)); print('Dreiländereck ways.bin umgestellt', dict(k)); print('  Plattenstraßen in side2.bin', *side_platten(Q + 'zg2/side2.bin', 0.5, platten('nord', 50.85, 14.74)), 'km')

if __name__ == '__main__':
    os.makedirs(ARB, exist_ok=True); {'karte': karte, 'merkmale': merkmale, 'bau': bau}[sys.argv[1]]()
