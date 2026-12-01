# 0.45.2 Tankstellen aus Overture (Quelle OSM, ODbL): Orte basic_category=gas_station + Dächer (building=roof) bis 45 m daneben.
# Aufruf: python3 tankstellen.py places.parquet bld.parquet  (Dateien mit overture_holen.py, Release 2026-11-18.0)
# Ausgabe: JS-Zeile const ZG_FUEL=[[cx,cz,len,wid,ang,farbe,dach],...] (dach 0 = kein Dach in OSM, Größe geschätzt)
import sys, math, json, pyarrow.parquet as pq
from shapely import wkb
from shapely.geometry import Polygon
KX=111320*math.cos(math.radians(50.85))
def xy(lo,la): return ((lo-14.74)*KX,(50.85-la)*111320)
NOT=('palivov','brennstoff','šusta','2ktransport','as 24','směnárna')
def farbe(n,b):
    s=((n or '')+' '+(b or '')).lower()
    if 'aral' in s: return 'b'
    if 'bp' in s.split() or s.startswith('bp'): return 'g'
    if any(k in s for k in ('esso','orlen','eurooil','euroil','robin')): return 'r'
    if any(k in s for k in ('mol','slovnaft','benzina','papoil')): return 'g'
    return 'w'
P=pq.read_table(sys.argv[1]).to_pylist(); B=pq.read_table(sys.argv[2]).to_pylist()
gs=[]
for r in P:
    if r.get('basic_category')!='gas_station': continue
    n=(r.get('names') or {}).get('primary') or ''; br=r.get('brand') or {}; bn=(br.get('names') or {}).get('primary') if br else None
    if any(k in n.lower() for k in NOT): continue
    b=r['bbox']; x,z=xy((b['xmin']+b['xmax'])/2,(b['ymin']+b['ymax'])/2); gs.append([x,z,n,bn])
roofs=[]
for r in B:
    if r['class']!='roof': continue
    g=wkb.loads(r['geometry']); Q=Polygon([xy(*p) for p in g.exterior.coords]) if g.geom_type=='Polygon' else None
    if Q is not None: roofs.append(Q)
out=[]; used=set()
# gleiche Station mehrfach in den Orten -> zusammenfassen (25 m)
st=[]
for g in gs:
    for s in st:
        if math.hypot(g[0]-s[0],g[1]-s[1])<25:
            if s[3] is None and g[3]: s[2],s[3]=g[2],g[3]
            break
    else: st.append(list(g))
for x,z,n,bn in st:
    best=None
    for i,Q in enumerate(roofs):
        if i in used: continue
        d=Q.centroid.distance(Polygon([(x-.1,z-.1),(x+.1,z-.1),(x+.1,z+.1)]).centroid)
        if d<45 and (best is None or d<best[0]): best=(d,i)
    if best:
        used.add(best[1]); R=roofs[best[1]].minimum_rotated_rectangle; c=list(R.exterior.coords)[:4]
        e1=(c[1][0]-c[0][0],c[1][1]-c[0][1]); e2=(c[2][0]-c[1][0],c[2][1]-c[1][1]); l1,l2=math.hypot(*e1),math.hypot(*e2)
        if l2>l1: e1,e2,l1,l2=e2,e1,l2,l1
        a=math.atan2(e1[1],e1[0]); C=R.centroid
        out.append([round(C.x,1),round(C.y,1),round(l1,1),round(l2,1),round(a,3),farbe(n,bn),1])
    else:
        out.append([round(x,1),round(z,1),14,9,0,farbe(n,bn),0])
    print(n,bn,out[-1],file=sys.stderr)
print('const ZG_FUEL='+json.dumps(out,separators=(',',':'))+';')
