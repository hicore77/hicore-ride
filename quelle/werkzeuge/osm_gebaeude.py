# 0.40.0 (Heiko 30.11.: am Olbersdorfer See fehlen Haus am See, HYVA, Wohnhäuser): fehlende OSM-Gebäude in die Weltkacheln nachtragen.
# Ursache: Im alten Kerngebiet (OB in kacheln.py, 14.615–14.8175 / 50.7945–50.9665) stammen die Gebäude aus einer alten Gebäudeliste (zg2/bld.b64);
# Overture-Gebäude wurden dort bewusst nicht ergänzt. Rund um den See fehlten so ca. 18 % der OSM-Gebäude.
# Ablauf: OSM-Gebäude (Overpass, über die Higgsfield-Sandbox) im Kurzformat [[id,{tags},[ring,...]],...] mit Weltkoordinaten (x,z wie im Spiel)
#   python3 osm_gebaeude.py osm_kurz.json        -> ergänzt quelle/kacheln/k_*.bin (Gebäudeblock) + index.json, schreibt zg2/osm_gebaeude.json (Liste der Ergänzungen)
# Gilt nur innerhalb OB (außen kommen die Gebäude schon aus Overture). Nach jedem neuen Lauf von kacheln.py erneut ausführen.
# Bereits vorhandene Gebäude bleiben unverändert: ein OSM-Gebäude kommt nur dazu, wenn es sich höchstens zu 30 % mit vorhandenen überdeckt und sein Mittelpunkt in keinem liegt.
import sys,os,json,math,struct,hashlib,collections
from shapely.geometry import Polygon
from shapely.strtree import STRtree
Q=__file__.rsplit('/',2)[0]+'/'; K=Q+'kacheln/'; TS=2000
KX=111320*math.cos(math.radians(50.85))
def ll(x,z): return 14.74+x/KX, 50.85-z/111320
OB=(14.615,14.8175,50.7945,50.9665)
def dec(a):
    out=[];p=0
    while p<len(a):
        n,k,hd,x,z=a[p:p+5]; P=[(x,z)]; qx,qz=x*4,z*4; p+=5
        for _ in range(n-1): qx+=a[p]; qz+=a[p+1]; p+=2; P.append((qx/4,qz/4))
        out.append(P)
    return out
def enc(k,hd,P):
    X=int(round(P[0][0])); Z=int(round(P[0][1])); arr=[len(P),k,hd,X,Z]; qx=X*4; qz=Z*4
    for (x,z) in P[1:]:
        nx_=int(round(x*4)); nz_=int(round(z*4)); arr+=[nx_-qx,nz_-qz]; qx,qz=nx_,nz_
    return arr
def area(P): return abs(sum(x1*z2-x2*z1 for (x1,z1),(x2,z2) in zip(P,P[1:]+P[:1])))/2
SKIP={'no','ruins','construction','proposed','demolished','abandoned','collapsed','destroyed','disused','razed','planned','tent','container'}
def kind(t,A):
    b=t.get('building','yes'); a=t.get('amenity','')
    if b in ('church','chapel','cathedral') or (t.get('amenity')=='place_of_worship' and A>80): return 4
    if b in ('barn','farm_auxiliary','greenhouse','stable','cowshed','sty','farm'): return 3
    if b in ('industrial','warehouse','manufacture','hangar','factory') and A>200: return 5
    if A<30 or b in ('garage','garages','shed','allotment_house','carport','roof','hut','kiosk','toilets','bunker','transformer_tower','service'): return 1
    if b in ('apartments','industrial','warehouse','commercial','retail','office','school','hotel','college','university','dormitory','public','hospital','civic','kindergarten','transportation','train_station','sports_hall','government') or a in ('retirement_home','school','hospital','townhall') or t.get('tourism')=='hotel' or A>600: return 2
    return 0
def height(t):
    try:
        if t.get('height'): return float(t['height'].split()[0].replace(',','.').rstrip('m'))
    except: pass
    try:
        if t.get('building:levels'): return float(t['building:levels'].replace(',','.'))*3+(1.5 if t.get('roof:shape','')=='flat' else 0)
    except: pass
    return 0
if __name__=='__main__':
    O=json.load(open(sys.argv[1])); IDX=json.load(open(K+'index.json'))
    tiles={}; ex=[]
    for key in IDX['t']:
        I,J=map(int,key.split(',')); b=open(K+'k_%d_%d.bin'%(I,J),'rb').read(); h=list(struct.unpack('<8I',b[4:36]))
        tiles[(I,J)]=[b,h]
        a=list(struct.unpack('<%dh'%(h[0]//2),b[36:36+h[0]]))
        for P in dec(a):
            if len(P)>=3:
                g=Polygon(P).buffer(0)
                if not g.is_empty: ex.append(g)
    T=STRtree(ex); print('vorhandene Gebäude',len(ex))
    add=collections.defaultdict(list); st=collections.Counter(); log=[]
    for oid,t,R in O:
        b=t.get('building')
        if not b or b in SKIP or t.get('building:part') or not R or len(R[0])<4: st['skip']+=1; continue
        if t.get('location')=='underground' or t.get('layer','0').lstrip('-').isdigit() and int(t.get('layer','0'))<0: st['unter']+=1; continue
        P=[tuple(p) for p in R[0]]
        if P[0]==P[-1]: P=P[:-1]
        cx=sum(p[0] for p in P)/len(P); cz=sum(p[1] for p in P)/len(P); lo,la=ll(cx,cz)
        if not (OB[0]<lo<OB[1] and OB[2]<la<OB[3]): st['außen']+=1; continue
        g=Polygon(P).buffer(0)
        if g.is_empty or g.area<6: st['klein']+=1; continue
        hit=[ex[i] for i in T.query(g)]
        c=g.representative_point()
        if any(q.contains(c) for q in hit) or sum(q.intersection(g).area for q in hit)>0.3*g.area or any(q.intersection(g).area>0.3*q.area for q in hit): st['vorhanden']+=1; continue
        g=g.simplify(0.25)
        if g.geom_type!='Polygon': st['form']+=1; continue
        P=list(g.exterior.coords)[:-1]
        if len(P)<3 or len(P)>200: st['form']+=1; continue
        A=area(P); k=kind(t,A); hd=min(800,int(round(height(t)*10)))
        add[(math.floor(cx/TS),math.floor(cz/TS))].append(enc(k,hd,P)); st['neu']+=1
        log.append([oid,k,round(A),round(cx,1),round(cz,1),t.get('name',''),b]+([t['src']] if t.get('src') else []))
    print(dict(st))
    for (I,J),L in add.items():
        if (I,J) not in tiles: print('Kachel fehlt',I,J,len(L)); continue
        b,h=tiles[(I,J)]; extra=[v for arr in L for v in arr]; nb=b[36:36+h[0]]+struct.pack('<%dh'%len(extra),*extra)
        h2=h[:]; h2[0]=len(nb); h2[1]=h[1]+len(L)
        data=b'KCH1'+struct.pack('<8I',*h2)+nb+b[36+h[0]:]
        open(K+'k_%d_%d.bin'%(I,J),'wb').write(data); IDX['t']['%d,%d'%(I,J)]=hashlib.md5(data).hexdigest()[:8]
    json.dump(IDX,open(K+'index.json','w'),separators=(',',':'))
    json.dump(log,open(Q+'zg2/osm_gebaeude.json','w'),ensure_ascii=False,separators=(',',':'))
    print('ergänzt',len(log),'in',len(add),'Kacheln')
