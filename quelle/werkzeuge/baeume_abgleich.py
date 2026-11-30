# 0.43.0 (Heiko 30.11.2026: jeder Baum, Strauch, jede Hecke, jeder Zaun wie in echt): Bäume/Hecken/Gebüsch/Obstwiesen/Zäune der Kacheln
# mit dem aktuellen OSM-Stand (Overture 2026-11-18, Quelle OpenStreetMap, ODbL) abgleichen und nur Fehlendes ergänzen.
# Holen (direkt aus der Cloud, S3 offen):
#   python3 overture_holen.py release/2026-11-18.0/theme=base/type=land/ land.parquet geometry,bbox,subtype,class
#   python3 overture_holen.py release/2026-11-18.0/theme=base/type=infrastructure/ infra.parquet geometry,bbox,subtype,class
#   python3 overture_holen.py release/2026-11-18.0/theme=base/type=land_use/ landuse.parquet geometry,bbox,subtype,class
#   python3 baeume_abgleich.py land.parquet infra.parquet landuse.parquet      [ZAEHLEN=1: nur zählen, nichts schreiben]
# Regeln (gleiche Codes wie kacheln.py): Einzelbaum (natural=tree) fehlt, wenn kein Baum der Kachel <= 3 m -> Typ 0;
# Baumreihe alle 8,5 m, wo kein Baum <= 6 m -> Typ 4; Hecke alle 3,2 m, wo keine Hecke/kein Strauch <= 4 m -> Typ 6;
# Gebüsch (scrub/shrubbery) Raster 8,5 m, wo kein Strauch/Baum <= 6 m -> Typ 7; Obstwiese Raster 6,7 m, wo kein Baum <= 6 m -> Typ 5.
# Zäune/Mauern: Abschnitt fehlt, wenn kein Zaunstück <= 3 m; Leitplanke (guard_rail) neu als Zauntyp 4, Stadtmauer als Mauer (2).
# Idempotent: ein zweiter Lauf findet alles schon vor. Ergebnis-Zahlen in zg2/baum_abgleich.json.
import sys,os,json,math,struct,hashlib,random,collections,numpy as np,shapely,pyarrow.parquet as pq
from scipy.spatial import cKDTree
Q=__file__.rsplit('/',2)[0]+'/'; K=Q+'kacheln/'
KX=111320*math.cos(math.radians(50.85)); TS=2000
def xy(lo,la): return ((lo-14.74)*KX,(50.85-la)*111320)
def ll(x,z): return 14.74+x/KX,50.85-z/111320
inw=lambda x,z: -10400<x<10600 and -14500<z<8000
rnd=random.Random(43)
IDX=json.load(open(K+'index.json')); T={}
for key in IDX['t']:
    I,J=map(int,key.split(',')); b=open(K+'k_%d_%d.bin'%(I,J),'rb').read(); h=list(struct.unpack('<8I',b[4:36])); o=36
    bl=b[o:o+h[0]]; o+=h[0]; n=h[3]; tr=b[o:o+h[2]]; o+=h[2]; rk=b[o:o+h[4]]; o+=h[4]; fb=b[o:o+h[6]]
    t=[(x,z,ty) for (x,z),ty in zip(struct.iter_unpack('<hh',tr[:4*n]),tr[4*n:5*n])]
    F=[]; p=0
    for k in range(h[7]):
        ty,m=fb[p],fb[p+1]; p+=2; F.append((ty,[struct.unpack('<hh',fb[p+4*q:p+4*q+4]) for q in range(m)])); p+=4*m
    T[(I,J)]={'h':h,'b':bl,'t':t,'r':rk,'f':F,'neu_t':[],'neu_f':[]}
def pts(types):
    L=[(x/2,z/2) for v in T.values() for x,z,ty in v['t'] if (ty>=16 if 'dop' in types else False) or ty in types]
    L+=[(x/2,z/2) for v in T.values() for x,z,ty in v['neu_t'] if ty in types or ('dop' in types and ty>=16)]
    return np.array(L) if L else np.zeros((1,2))+1e9
key=lambda x,z:(math.floor(x/TS),math.floor(z/TS))
C=collections.Counter()
def addt(x,z,ty,what):
    k=key(x,z)
    if k not in T or not inw(x,z): C[what+'_ausserhalb']+=1; return False
    T[k]['neu_t'].append((int(round(x*2)),int(round(z*2)),ty)); C[what]+=1; return True
def lines(g):
    gs=list(g.geoms) if g.geom_type.startswith('Multi') else [g]
    for l in gs:
        if l.geom_type=='Polygon': l=l.exterior
        yield [xy(*c) for c in l.coords]
def along(P,step):
    for p,q in zip(P,P[1:]):
        d=math.dist(p,q); m=max(1,int(round(d/step)))
        for s_ in range(m): f=(s_+0.5)/m; yield p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f
def grid(g,step):
    b=g.bounds; x0,z1=xy(b[0],b[1]); x1,z0=xy(b[2],b[3])
    for x in np.arange(x0,x1,step):
        for z in np.arange(z0,z1,step):
            px=x+rnd.random()*step*0.9; pz=z+rnd.random()*step*0.9
            if shapely.contains_xy(g,*ll(px,pz)): yield px,pz
land=pq.read_table(sys.argv[1]); inf=pq.read_table(sys.argv[2]); lu=pq.read_table(sys.argv[3])
LG=[(shapely.from_wkb(g),s,c) for g,s,c in zip(land.column('geometry').to_pylist(),land.column('subtype').to_pylist(),land.column('class').to_pylist())]
IG=[(shapely.from_wkb(g),c) for g,c in zip(inf.column('geometry').to_pylist(),inf.column('class').to_pylist())]
S=collections.Counter()
# --- Einzelbäume
KT=cKDTree(pts({0,1,2,3,4,5,'dop'}))
for g,s,c in LG:
    if c=='tree' and g.geom_type=='Point':
        x,z=xy(g.x,g.y)
        if not inw(x,z): continue
        S['baum_osm']+=1
        if KT.query((x,z))[0]>3: addt(x,z,0,'baum')
# --- Baumreihen
KT=cKDTree(pts({0,1,2,3,4,5,'dop'}))
for g,s,c in LG:
    if c!='tree_row': continue
    for P in lines(g):
        for x,z in along(P,8.5):
            if not inw(x,z): continue
            S['baumreihe_m']+=8.5
            if KT.query((x,z))[0]>6: addt(x,z,4,'baumreihe')
# --- Hecken
KH=cKDTree(pts({6,7,8}))
for g,c in IG:
    if c!='hedge': continue
    for P in lines(g):
        for x,z in along(P,3.2):
            if not inw(x,z): continue
            S['hecke_m']+=3.2
            if KH.query((x,z))[0]>4: addt(x,z,6,'hecke')
# --- Gebüsch
KS=cKDTree(pts({6,7,8,0,1,2,3,4,5,'dop'})); new=[]
for g,s,c in LG:
    if s!='shrub' or g.geom_type not in ('Polygon','MultiPolygon'): continue
    for x,z in grid(g,8.5):
        if not inw(x,z): continue
        S['gebuesch_pkt']+=1
        if KS.query((x,z))[0]>6 and all(math.dist((x,z),q)>6 for q in new[-40:]): addt(x,z,7,'gebuesch') and new.append((x,z))
# --- Obstwiesen
KO=cKDTree(pts({0,1,2,3,4,5,'dop'})); new=[]
for g,c in zip(lu.column('geometry').to_pylist(),lu.column('class').to_pylist()):
    if c!='orchard': continue
    g=shapely.from_wkb(g)
    if g.geom_type not in ('Polygon','MultiPolygon'): continue
    for x,z in grid(g,6.7):
        if not inw(x,z): continue
        S['obst_pkt']+=1
        if KO.query((x,z))[0]>6 and all(math.dist((x,z),q)>5 for q in new[-40:]): addt(x,z,5,'obstbaum') and new.append((x,z))
# --- Zäune, Mauern, Leitplanken
FP=[]
for v in T.values():
    for ty,P in v['f']:
        P=[(a/2,b/2) for a,b in P]
        for p,q in zip(P,P[1:]):
            m=max(1,int(math.dist(p,q)/2))
            for s_ in range(m+1): FP.append((p[0]+(q[0]-p[0])*s_/m,p[1]+(q[1]-p[1])*s_/m))
KF=cKDTree(np.array(FP))
FT={'fence':1,'wall':2,'city_wall':2,'retaining_wall':3,'guard_rail':4}
for g,c in IG:
    if c not in FT: continue
    for P in lines(g):
        run=[]
        def flush():
            if len(run)>=2:
                for k0 in range(0,len(run)-1,12):
                    Sg=run[k0:k0+13]
                    if len(Sg)<2: continue
                    mx=sum(p[0] for p in Sg)/len(Sg); mz=sum(p[1] for p in Sg)/len(Sg); k=key(mx,mz)
                    if k not in T: continue
                    T[k]['neu_f'].append((FT[c],[(int(round(x*2)),int(round(z*2))) for x,z in Sg])); C['zaun_'+c+'_m']+=sum(math.dist(a,b) for a,b in zip(Sg,Sg[1:]))
            run.clear()
        dense=[]
        for p,q in zip(P,P[1:]):
            m=max(1,int(math.dist(p,q)/4))
            for s_ in range(m): dense.append((p[0]+(q[0]-p[0])*s_/m,p[1]+(q[1]-p[1])*s_/m))
        dense.append(P[-1])
        for x,z in dense:
            if not inw(x,z): flush(); continue
            S['zaun_'+c+'_m']+=4
            if KF.query((x,z))[0]>3: run.append((x,z))
            else: flush()
        flush()
C={k:(round(v) if isinstance(v,float) else v) for k,v in C.items()}; S={k:round(v) for k,v in S.items()}
print('in OSM',S); print('ergänzt',C)
if os.environ.get('ZAEHLEN'): sys.exit()
for (I,J),v in T.items():
    if not v['neu_t'] and not v['neu_f']: continue
    t=v['t']+v['neu_t']; F=v['f']+v['neu_f']; h=v['h']
    tr=b''.join(struct.pack('<hh',x,z) for x,z,_ in t)+bytes(ty for _,_,ty in t)
    fb=b''.join(struct.pack('<BB',ty,len(P))+b''.join(struct.pack('<hh',*p) for p in P) for ty,P in F)
    h2=[h[0],h[1],len(tr),len(t),h[4],h[5],len(fb),len(F)]
    data=b'KCH1'+struct.pack('<8I',*h2)+v['b']+tr+v['r']+fb
    open(K+'k_%d_%d.bin'%(I,J),'wb').write(data); IDX['t']['%d,%d'%(I,J)]=hashlib.md5(data).hexdigest()[:8]
json.dump(IDX,open(K+'index.json','w'),separators=(',',':'))
R=Q+'zg2/baum_abgleich.json'; old=json.load(open(R)) if os.path.exists(R) else {}
old.update({'stand':'Overture 2026-11-18 (OSM)','in_osm':S,'ergaenzt_letzter_lauf':C})
json.dump(old,open(R,'w'),ensure_ascii=False,indent=1)
