"""0.157.0 Straßenbahn Görlitz (Heiko 09.12.: ganzes Netz). Gleise aus Overture (rail tram, an Connectors geteilt), Linien 1 NeißePark–Weinhübel und
2 Am Wiesengrund–Biesnitz/Landeskrone (Linienführung/Farben wie OSM-Relationen 68240/3152807/68241/3152800, Endhalte laut OSM), Halte aus Overture infra stop_position.
Weg je Richtung: Dijkstra über Kanten mit Abbiegewinkel ≤60° und Aufschlag fürs linke Gleis (Rechtsverkehr). Ausgabe regionen/nord/tram.json. Aufruf: python3 tram_goerlitz.py (Overture-Cache /tmp/ov)."""
import pyarrow.parquet as pq, shapely, collections, math, json, heapq
KX,KZ=70265.6,111320
f=lambda lo,la:((lo-14.74)*KX,(50.85-la)*KZ)
t=pq.read_table('/tmp/ov/seg.parquet').to_pylist()
E=[]   # (u,v,P)
for r in t:
    if r['subtype']!='rail' or r['class'] not in ('tram','light_rail'): continue
    g=shapely.from_wkb(r['geometry']); P=[f(*c) for c in g.coords]
    if P[0][0]<12000: continue
    cum=[0]
    for i in range(len(P)-1): cum.append(cum[-1]+math.dist(P[i],P[i+1]))
    L=cum[-1]; cs=sorted(r['connectors'],key=lambda c:c['at'])
    def cut(a,b):
        sa,sb=a*L,b*L; Q=[]
        def at(s):
            for i in range(len(P)-1):
                if cum[i+1]>=s-1e-9: u=(s-cum[i])/max(1e-9,cum[i+1]-cum[i]); return (P[i][0]+(P[i+1][0]-P[i][0])*u,P[i][1]+(P[i+1][1]-P[i][1])*u)
            return P[-1]
        Q=[at(sa)]+[P[i] for i in range(len(P)) if sa<cum[i]<sb]+[at(sb)]
        return Q
    for c1,c2 in zip(cs,cs[1:]): E.append((c1['connector_id'],c2['connector_id'],cut(c1['at'],c2['at'])))
pos={}
for u,v,P in E: pos[u]=P[0]; pos[v]=P[-1]
adj=collections.defaultdict(list)
for i,(u,v,P) in enumerate(E): adj[u].append((v,i)); adj[v].append((u,i))
deg={n:len(a) for n,a in adj.items()}
# Komponenten
seen=set(); comps=[]
for n in adj:
    if n in seen: continue
    st=[n]; c=[]; seen.add(n)
    while st:
        x=st.pop(); c.append(x)
        for y,_ in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    comps.append(c)
E=[[u,v,[[round(a,2),round(b,2)] for a,b in P]] for u,v,P in E]
adj=collections.defaultdict(list)
for i,(u,v,P) in enumerate(E): adj[u].append(i); adj[v].append(i)
pos={}
for u,v,P in E: pos[u]=tuple(P[0]); pos[v]=tuple(P[-1])
# Segmentraster für "linkes Gleis"
G=collections.defaultdict(list)
for i,(u,v,P) in enumerate(E):
    for j in range(len(P)-1): G[(int(P[j][0]//20),int(P[j][1]//20))].append((i,P[j],P[j+1]))
def leftpen(i,fw):
    P=E[i][2] if fw else E[i][2][::-1]; n=0; m=0
    for j in range(0,len(P)-1,max(1,(len(P)-1)//6)):
        a,b=P[j],P[j+1]; dx,dz=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dz) or 1; dx/=l; dz/=l
        # rechts in x=Ost,z=Süd bei Fahrtrichtung (dx,dz): rechts = (-dz,dx)
        mx,mz=(a[0]+b[0])/2,(a[1]+b[1])/2; m+=1; hit=0
        for c in ((0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
            for k,p,q in G.get((int(mx//20)+c[0],int(mz//20)+c[1]),()):
                if k==i: continue
                ex,ez=q[0]-p[0],q[1]-p[1]; el=math.hypot(ex,ez) or 1
                if abs(ex*dx+ez*dz)/el<0.9: continue
                t=max(0,min(1,((mx-p[0])*ex+(mz-p[1])*ez)/el/el)); px,pz=p[0]+ex*t-mx,p[1]+ez*t-mz; d=math.hypot(px,pz)
                if 2<d<7:
                    side=px*(-dz)+pz*dx   # >0: anderes Gleis rechts → ich fahre links
                    if side>0: hit=1
        n+=hit
    return n/max(1,m)
def dirv(P,start):
    a,b=(P[0],P[min(2,len(P)-1)]) if start else (P[max(0,len(P)-3)],P[-1]); dx,dz=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dz) or 1; return dx/l,dz/l
def route(s,t):
    pq_=[(0,s,-1,None)]; best={}
    while pq_:
        c,n,ei,prev=heapq.heappop(pq_)
        if (n,ei) in best: continue
        best[(n,ei)]=(c,prev)
        if n==t: 
            out=[]; st=(n,ei)
            while st[1]!=-1: out.append(st); st=best[st][1]
            return out[::-1],c
        din=None
        if ei>=0:
            u,v,P=E[ei]; fw=(v==n); din=dirv(P if fw else P[::-1],False)
        for k in adj[n]:
            if k==ei: continue
            u,v,P=E[k]; fw=(u==n); Q=P if fw else P[::-1]; d0=dirv(Q,True)
            if din and din[0]*d0[0]+din[1]*d0[1]<0.5: continue
            L=sum(math.dist(Q[j],Q[j+1]) for j in range(len(Q)-1))
            nn=v if fw else u
            heapq.heappush(pq_,(c+L*(1+4*leftpen(k,fw)),nn,k,(n,ei)))
    return None,0
i=pq.read_table('/tmp/ov/infra.parquet').to_pylist(); ST=collections.defaultdict(list)
for r in i:
    if r['subtype']=='transit' and r['class']=='stop_position' and 'tram' in json.dumps(r['source_tags'] or {},default=str):
        g=shapely.from_wkb(r['geometry']); nm=((r['names'] or {}).get('primary') or '').replace('GörlitzL','Görlitz L').replace('Weinhübel-Mitte','Weinhübel Mitte'); ST[nm].append(f(g.x,g.y))
def near(p): return min(pos,key=lambda n:math.dist(pos[n],p))
LINES=[('1','#ff2e17','Görlitz NeißePark','Görlitz Weinhübel'),('2','#088742','Görlitz Am Wiesengrund','Görlitz Biesnitz/Landeskrone')]
out=[]
for ref,col,A,B in LINES:
    for a,b in ((A,B),(B,A)):
        best=None
        for pa in ST[a]:
            for pb in ST[b]:
                r,c=route(near(pa),near(pb))
                if r and (best is None or c<best[1]): best=(r,c)
        r=best[0]; P=[]
        for n,ei in r:
            u,v,Q=E[ei]; Q=Q if v==n else Q[::-1]; P+= Q if not P else Q[1:]
        L=sum(math.dist(P[j],P[j+1]) for j in range(len(P)-1))
        cum=[0]
        for j in range(len(P)-1): cum.append(cum[-1]+math.dist(P[j],P[j+1]))
        stops=[]
        for nm,pts in ST.items():
            for p in pts:
                j=min(range(len(P)),key=lambda j:math.dist(P[j],p))
                if math.dist(P[j],p)<6: stops.append((round(cum[j]),nm))
        stops=sorted(set(stops)); ded=[]
        for s in stops:
            if not any(d[1] == s[1] and abs(s[0] - d[0]) < 250 for d in ded): ded.append(s)
        if not ded or ded[0][1] != a: ded.insert(0, (0, a))
        if ded[-1][1] != b: ded.append((round(L), b))
        out.append({'ref':ref,'col':col,'von':a,'nach':b,'P':[[round(x,1),round(z,1)] for x,z in P],'S':ded})
        print(ref,a,'→',b,round(L),'m',len(ded),[s[1].replace('Görlitz ','') for s in ded])
import os
OD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','regionen','nord')
json.dump({'T':[[[round(x,1),round(z,1)] for x,z in P] for u,v,P in E],'L':out},open(os.path.join(OD,'tram.json'),'w'),ensure_ascii=False,separators=(',',':'))
