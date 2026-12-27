#!/usr/bin/env python3
"""0.394.0 Vollständiger OSM-Auszug für die Kartenwelten, direkt aus dem Planeten (offizieller S3-Spiegel, ODbL), ohne Overpass und ohne Sandbox.
Overture kennt keine Schutzhütten, Picknicktische, Spielplatzgeräte, Wegkreuze und Hochsitze; hier stehen alle Merkmale.
   python3 osm_auszug.py knoten   liest den Knoten-Abschnitt (ca. 50 GB durchlaufen, nichts davon gespeichert): ARB/kn.bin (id, Länge, Breite aller Knoten in den Gebieten) und ARB/kn.txt (Knoten mit Merkmalen)
   python3 osm_auszug.py wege     liest den Weg-Abschnitt (ca. 30 GB): ARB/wg.txt (Wege der Gebiete mit Merkmalen aus WK und allen Punkten)
   python3 osm_auszug.py packen   ARB/<gebiet>.jsonl.gz, je Zeile {"t":"n"|"w","id":…,"g":[lon,lat,…],"k":{…}}
ARB = Arbeitsordner (Umgebungsvariable ARB, sonst /tmp/osm_auszug). Braucht g++, zlib, requests, numpy."""
import sys, os, re, json, gzip, struct, time, zlib, ctypes, subprocess, threading, concurrent.futures as cf
import requests, numpy as np
ARB = os.environ.get('ARB', '/tmp/osm_auszug'); os.makedirs(ARB, exist_ok=True)
PLANET = 'https://osm-planet-eu-central-1.s3.eu-central-1.amazonaws.com/planet/pbf/2026/planet-261221.osm.pbf'
BB = {'sax': (13.95, 50.845, 14.29, 50.975), 'erz': (13.42, 50.64, 13.86, 51.03), 'dolo': (11.90, 46.385, 12.22, 46.595), 'nord': (14.28, 50.79, 15.06, 51.275)}
WK = 'amenity leisure tourism historic man_made emergency power barrier aerialway attraction playground shelter_type memorial fountain landuse=cemetery natural=spring natural=stone natural=rock natural=tree_row railway=signal railway=level_crossing highway=pedestrian highway=footway highway=raceway place=square building=roof building=church building=chapel bridge:structure waterway=weir waterway=dam'
DEC = r'''
#include <zlib.h>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <string>
typedef const unsigned char* P; typedef std::pair<P,int> SV;
static inline uint64_t vi(P&p){ uint64_t r=0;int s=0; for(;;){ unsigned c=*p++; r|=(uint64_t)(c&127)<<s; if(c<128) return r; s+=7; } }
static inline int64_t zz(uint64_t v){ return (int64_t)(v>>1)^-(int64_t)(v&1); }
static int oeffnen(P b,long n,std::vector<unsigned char>&R,uLongf&dl){ P p=b,e=b+n,z=0; long zl=0,rl=0; while(p<e){ uint64_t t=vi(p); if((t&7)==0){ uint64_t v=vi(p); if(t==0x10) rl=v; } else { uint64_t l=vi(p); if(t==0x1a){z=p;zl=l;} p+=l; } }
  if(!z) return -1; R.resize(rl+16); dl=rl; return uncompress(R.data(),&dl,z,zl)==Z_OK?0:-2; }
struct Blk{ std::vector<SV> S; std::vector<std::pair<P,long>> G; int64_t gr=100,la=0,lo=0; };
static void kopf(std::vector<unsigned char>&R,uLongf dl,Blk&B){ P p=R.data(),e=p+dl; while(p<e){ uint64_t t=vi(p); if((t&7)==0){ uint64_t v=vi(p); if(t==0x88) B.gr=v; else if(t==0x98) B.la=(int64_t)v; else if(t==0xa0) B.lo=(int64_t)v; continue; } uint64_t l=vi(p); P q=p,qe=p+l; p+=l;
    if(t==0x0a){ while(q<qe){ uint64_t u=vi(q); uint64_t m=vi(q); if(u==0x0a) B.S.push_back({q,(int)m}); q+=m; } } else if(t==0x12) B.G.push_back({q,(long)l}); } }
static void add(std::string&o,SV s){ for(int i=0;i<s.second;i++){ char c=s.first[i]; o+=(c=='\n'||c=='\r'||c=='\x1f')?' ':c; } }
/* Knoten: K = nb Rechtecke (lon0,lat0,lon1,lat1) in 1e-7 Grad; bin: id,lon,lat als int64,int32,int32; txt: id\x1flon\x1flat\x1fkey=wert… */
extern "C" long knoten(P b,long n,const int64_t*K,long nb,char*bin,long*nbin,long cb,char*txt,long ct){ std::vector<unsigned char> R; uLongf dl; int f=oeffnen(b,n,R,dl); if(f) return f; Blk B; kopf(R,dl,B); std::string o; long w=0;
  int64_t gx0=K[0],gy0=K[1],gx1=K[2],gy1=K[3]; for(long i=1;i<nb;i++){ gx0=std::min(gx0,K[i*4]); gy0=std::min(gy0,K[i*4+1]); gx1=std::max(gx1,K[i*4+2]); gy1=std::max(gy1,K[i*4+3]); }
  auto drin=[&](int64_t x,int64_t y){ if(x<gx0||x>gx1||y<gy0||y>gy1) return false; for(long i=0;i<nb;i++) if(x>=K[i*4]&&x<=K[i*4+2]&&y>=K[i*4+1]&&y<=K[i*4+3]) return true; return false; };
  for(auto&g:B.G){ P q=g.first,qe=q+g.second; while(q<qe){ uint64_t t=vi(q); uint64_t l=vi(q); P a=q,ae=q+l; q+=l; if(t!=0x12) continue; P I=0,Ie=0,LA=0,LO=0,KV=0,KVe=0; while(a<ae){ uint64_t u=vi(a); if((u&7)==0){ vi(a); continue; } uint64_t m=vi(a); if(u==0x0a){I=a;Ie=a+m;} else if(u==0x42) LA=a; else if(u==0x4a) LO=a; else if(u==0x52){KV=a;KVe=a+m;} a+=m; }
      int64_t id=0,la=0,lo=0; while(I<Ie){ id+=zz(vi(I)); la+=zz(vi(LA)); lo+=zz(vi(LO)); int64_t x=(B.lo+B.gr*lo)/100,y=(B.la+B.gr*la)/100; bool d=drin(x,y),erst=true; if(d){ if(w+16>cb) return -4; int32_t xx=x,yy=y; memcpy(bin+w,&id,8); memcpy(bin+w+8,&xx,4); memcpy(bin+w+12,&yy,4); w+=16; }
        if(KV&&KV<KVe) for(;;){ uint32_t k=vi(KV); if(!k) break; uint32_t v=vi(KV); if(d){ if(erst){ o+=std::to_string(id)+'\x1f'+std::to_string(x)+'\x1f'+std::to_string(y); erst=false; } o+='\x1f'; add(o,B.S[k]); o+='='; add(o,B.S[v]); } } if(d&&!erst) o+='\n'; } } }
  *nbin=w; if((long)o.size()>ct) return -5; memcpy(txt,o.data(),o.size()); return o.size(); }
/* Wege: N = sortierte Knotennummern der Gebiete; Schlüssel WK (key oder key=wert) */
extern "C" long wege(P b,long n,const int64_t*N,long nn,const char*wk,char*txt,long ct){ std::vector<unsigned char> R; uLongf dl; int f=oeffnen(b,n,R,dl); if(f) return f; Blk B; kopf(R,dl,B); std::string o; std::vector<std::pair<std::string,std::string>> Q; { std::string s(wk); size_t i=0; while(i<s.size()){ size_t j=s.find(' ',i); if(j==std::string::npos) j=s.size(); std::string t=s.substr(i,j-i); size_t e=t.find('='); if(e==std::string::npos) Q.push_back({t,""}); else Q.push_back({t.substr(0,e),t.substr(e+1)}); i=j+1; } }
  std::vector<char> sk(B.S.size(),0); for(size_t i=0;i<B.S.size();i++) for(auto&q:Q) if((int)q.first.size()==B.S[i].second&&!memcmp(q.first.data(),B.S[i].first,B.S[i].second)) sk[i]=1;
  auto gut=[&](uint32_t k,uint32_t v){ if(!sk[k]) return false; for(auto&q:Q) if((int)q.first.size()==B.S[k].second&&!memcmp(q.first.data(),B.S[k].first,B.S[k].second)&&(q.second.empty()||((int)q.second.size()==B.S[v].second&&!memcmp(q.second.data(),B.S[v].first,B.S[v].second)))) return true; return false; };
  for(auto&g:B.G){ P q=g.first,qe=q+g.second; while(q<qe){ uint64_t t=vi(q); uint64_t l=vi(q); P w=q,we=q+l; q+=l; if(t!=0x1a) continue; int64_t id=0; std::vector<uint32_t> K,V; P F=0,Fe=0; while(w<we){ uint64_t u=vi(w); if((u&7)==0){ uint64_t v=vi(w); if(u==0x08) id=v; continue; } uint64_t m=vi(w); P a=w,ae=w+m; w+=m; if(u==0x12) while(a<ae) K.push_back(vi(a)); else if(u==0x1a) while(a<ae) V.push_back(vi(a)); else if(u==0x42){F=a;Fe=ae;} }
      bool ok=false; for(size_t i=0;i<K.size()&&!ok;i++) ok=gut(K[i],V[i]); if(!ok||!F) continue; std::vector<int64_t> r; int64_t x=0; while(F<Fe){ x+=zz(vi(F)); r.push_back(x); } bool d=false; for(size_t i=0;i<r.size()&&!d;i+=std::max<size_t>(1,r.size()/4)) d=std::binary_search(N,N+nn,r[i]); if(!d) continue;
      o+=std::to_string(id)+'\x1f'; for(size_t i=0;i<r.size();i++){ if(i) o+=','; o+=std::to_string(r[i]); } for(size_t i=0;i<K.size();i++){ o+='\x1f'; add(o,B.S[K[i]]); o+='='; add(o,B.S[V[i]]); } o+='\n'; } }
  if((long)o.size()>ct) return -5; memcpy(txt,o.data(),o.size()); return o.size(); }
'''
def lib():
    open(ARB + '/dec.cpp', 'w').write(DEC); subprocess.run(['g++', '-O3', '-shared', '-fPIC', '-o', ARB + '/dec.so', ARB + '/dec.cpp', '-lz'], check=True); L = ctypes.CDLL(ARB + '/dec.so'); V, G, C = ctypes.c_void_p, ctypes.c_long, ctypes.c_char_p
    L.knoten.restype = L.wege.restype = G; L.knoten.argtypes = [C, G, V, G, C, V, G, C, G]; L.wege.argtypes = [C, G, V, G, C, C, G]; return L
loc = threading.local(); SZ = 0
def get(a, b):
    for k in range(8):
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
def grenze(vor, lo, hi):   # Stelle, an der 'vor' endet (auf 64 MB genau)
    while hi - lo > 1 << 26:
        m = (lo + hi) // 2
        if art(m) in vor: lo = m
        else: hi = m
    return lo, hi
def lauf(a0, a1, je, name):
    CH = 16 << 20; N = (a1 - a0 + CH - 1) // CH; t0 = time.time(); print(name, a0, a1, N, 'Stücke', flush=True)
    def job(i):
        s = a0 + i * CH; e = min(SZ, s + CH); b = get(s, min(SZ, e + (3 << 20))); p = b.find(b'\x0a\x07OSMData') - 4; out = []
        while 0 <= p < e - s:
            q, ds = hdr(b, p)
            if q + ds > len(b): b += get(s + len(b), min(SZ, s + q + ds + (1 << 20)))
            r = je(b[q:q + ds], ds)
            if r: out.append(r)
            p = q + ds
            if p + 4 >= len(b): break
        return out
    with cf.ThreadPoolExecutor(32) as ex:
        off = {}; nx = 0
        for i in range(min(N, 64)): off[i] = ex.submit(job, i)
        while nx < N:   # der Reihe nach, höchstens 64 Stücke voraus (sonst läuft der Speicher voll)
            for o in off.pop(nx).result(): yield o
            nx += 1
            if nx + 63 < N: off[nx + 63] = ex.submit(job, nx + 63)
            if nx % 100 == 0: print(nx, N, round(time.time() - t0), 's', flush=True)
def knoten():
    L = lib(); K = np.array([round(v * 1e7) for b in BB.values() for v in b], np.int64); a0 = 0; a1 = grenze('n', 0, SZ)[1]
    def je(b, n):
        if not hasattr(loc, 'b'): loc.b = ctypes.create_string_buffer(1 << 20); loc.t = ctypes.create_string_buffer(1 << 22); loc.n = ctypes.c_long()
        r = L.knoten(b, n, K.ctypes.data, len(BB), loc.b, ctypes.byref(loc.n), 1 << 20, loc.t, 1 << 22)
        if r < 0: raise ValueError(r)
        return (loc.b.raw[:loc.n.value], loc.t.raw[:r]) if loc.n.value else None
    n = m = 0
    with open(ARB + '/kn.bin', 'wb') as F, open(ARB + '/kn.txt', 'wb') as T:
        for a, b in lauf(a0, a1, je, 'Knoten'): F.write(a); T.write(b); n += len(a) // 16; m += b.count(b'\n')
    print('fertig', n, 'Knoten,', m, 'mit Merkmalen')
def wege():
    L = lib(); N = np.fromfile(ARB + '/kn.bin', np.dtype([('i', '<i8'), ('x', '<i4'), ('y', '<i4')]))['i'].copy(); assert (np.diff(N) > 0).all(); a0 = grenze('n', 0, SZ)[0]; a1 = grenze('nw', a0, SZ)[1]; wk = WK.encode()
    def je(b, n):
        if not hasattr(loc, 't'): loc.t = ctypes.create_string_buffer(1 << 22)
        r = L.wege(b, n, N.ctypes.data, len(N), wk, loc.t, 1 << 22)
        if r < 0 and r != -3: raise ValueError(r)
        return loc.t.raw[:r] if r > 0 else None
    n = 0
    with open(ARB + '/wg.txt', 'wb') as T:
        for b in lauf(a0, a1, je, 'Wege'): T.write(b); n += b.count(b'\n')
    print('fertig', n, 'Wege')
def packen():
    A = np.fromfile(ARB + '/kn.bin', np.dtype([('i', '<i8'), ('x', '<i4'), ('y', '<i4')])); O = {w: gzip.open(ARB + '/' + w + '.jsonl.gz', 'wt', encoding='utf8') for w in BB}; Z = {w: [0, 0] for w in BB}
    def tg(l): return dict(s.split('=', 1) for s in l if '=' in s)
    def raus(art, i, g, k):
        for w, b in BB.items():
            if any(b[0] <= g[j] <= b[2] and b[1] <= g[j + 1] <= b[3] for j in range(0, len(g), 2)): O[w].write(json.dumps({'t': art, 'id': i, 'g': g, 'k': k}, ensure_ascii=False, separators=(',', ':')) + '\n'); Z[w][art == 'w'] += 1
    for l in open(ARB + '/kn.txt', encoding='utf8', errors='replace', newline='\n'): f = l.rstrip('\n').split('\x1f'); raus('n', int(f[0]), [int(f[1]) / 1e7, int(f[2]) / 1e7], tg(f[3:]))
    for l in open(ARB + '/wg.txt', encoding='utf8', errors='replace', newline='\n'):
        f = l.rstrip('\n').split('\x1f'); r = np.array([int(v) for v in f[1].split(',')], np.int64); j = np.searchsorted(A['i'], r); j = np.minimum(j, len(A) - 1); ok = A['i'][j] == r; j = j[ok]; g = []
        for q in j: g += [int(A['x'][q]) / 1e7, int(A['y'][q]) / 1e7]
        if len(g) >= 4: raus('w', int(f[0]), g, tg(f[2:]))
    for w in O: O[w].close()
    print(Z)
if __name__ == '__main__':
    if sys.argv[1] in ('knoten', 'wege'): SZ = int(requests.head(PLANET, timeout=60).headers['Content-Length'])
    {'knoten': knoten, 'wege': wege, 'packen': packen}[sys.argv[1]]()
