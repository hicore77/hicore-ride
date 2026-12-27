# je Kante: OSM-Weg (Merkmale) -> Radverbot, Name, tracktype
import json,pickle,math,re,struct,time,collections,numpy as np,shapely
from scipy.spatial import cKDTree
t0=time.time(); K=111320*math.cos(math.radians(50.85)); D=json.load(open('out/dump.json')); E=D['edges']
R=pickle.load(open('/tmp/ow/seg.pkl','rb'))['nord']; T={}
for l in open('/tmp/ow/tags.txt',encoding='utf8',errors='replace'):
    p=l.rstrip('\n').split('\x1f')
    if p[0].isdigit(): T[int(p[0])]=dict(kv.partition('=')[::2] for kv in p[1:])
def oid(r):
    for x in r['sources']:
        m=re.match(r'w(\d+)',x.get('record_id') or '')
        if m: return int(m.group(1))
ids=[oid(r) for r in R]; print(len(R),len(T),sum(i in T for i in ids),time.time()-t0)
g=shapely.from_wkb([r['geometry'] for r in R]); g=shapely.transform(g,lambda a:np.c_[(a[:,0]-14.74)*K,(50.85-a[:,1])*111320]); g=shapely.segmentize(g,5)
P,I=shapely.get_coordinates(g,return_index=True); tr=cKDTree(P); print('Baum',len(P),time.time()-t0)
CL={10:'track',11:'path',12:'footway',13:'cycleway',14:'bridleway'}; cls=[r['class'] for r in R]
def flag(t):
    b=t.get('bicycle'); 
    if b in('yes','designated','permissive','official','optional_sidepath'): return 'ok'
    if b in('no','dismount','use_sidepath','private'): return 'nein'
    v=t.get('vehicle')
    if v in('no','private','forestry','agricultural','agricultural;forestry','permit'): return 'nein'
    a=t.get('access')
    if a in('no','private','permit','military','customers'): return 'nein'
    if a in('agricultural','forestry','agricultural;forestry','delivery') : return 'nein'
    if t.get('highway') in('footway','steps','pedestrian'): return 'fuss'
    if t.get('highway')=='path' and t.get('foot')=='designated': return 'fuss'
    if t.get('highway')=='construction' or t.get('trail_visibility') in('bad','horrible','no'): return 'nein'
    return ''
FL=[flag(T.get(i,{})) for i in ids]
Q=[];QI=[]
for n,e in enumerate(E):
    xz=e[15]; pts=list(zip(xz[::2],xz[1::2])); 
    for (ax,az),(bx,bz) in zip(pts,pts[1:]):
        m=max(1,int(math.hypot(bx-ax,bz-az)/12))
        for t in range(m): Q.append((ax+(bx-ax)*(t+.5)/m,az+(bz-az)*(t+.5)/m)); QI.append(n)
dd,ii=tr.query(np.array(Q),k=8,workers=4); print('Suche',len(Q),time.time()-t0)
wt=[collections.Counter() for _ in E]
for n,a,b in zip(QI,dd,ii):
    e=E[n]; best=None
    for q,j in zip(a,b):
        if q>9: break
        j=I[j]; s=q; c=cls[j]
        if e[4]=='w' and c!=CL.get(e[3]): s+=4
        if e[4]!='w' and c in('path','footway','steps','track','cycleway'): s+=4
        if best is None or s<best[0]: best=(s,j)
    if best: wt[n][best[1]]+=1
out={}; c=collections.Counter()
for n,e in enumerate(E):
    if wt[n]:
        j=wt[n].most_common(1)[0][0]; t=T.get(ids[j],{}); f=[FL[i] for i,_ in wt[n].most_common(3)]; fl='nein' if any(FL[i]=='nein' and m>=0.3*sum(wt[n].values()) for i,m in wt[n].items()) else FL[j]
        out[e[0]]=[fl,t.get('name',''),t.get('highway',''),t.get('tracktype',''),t.get('surface',''),t.get('smoothness',''),t.get('mtb:scale','')]
    else: out[e[0]]=['?','','','','','','']
    c[(e[4],'neu' if e[9]<0 else 'alt',out[e[0]][0])]+=e[7]/1000
for k,v in c.most_common(): print(k,round(v))
json.dump(out,open('acc.json','w'),ensure_ascii=False); print(time.time()-t0)
