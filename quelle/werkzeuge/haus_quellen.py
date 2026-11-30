# 0.44.0 (Heiko 30.11.: Häuser sollen aussehen wie am echten Ort; Zittau Altbau/Gründerzeit, Umgebinde in den Dörfern):
# Haustyp, Höhe und Dachform jedes Gebäudes in den Weltkacheln aus echten Quellen statt Zufall.
#
# Quellen (alle offen, kommerziell nutzbar, Quellenangabe im Spiel und in docs/DATENQUELLEN.md):
#   - 3D-Gebäudemodell LoD2 Sachsen (GeoSN, dl-de/by-2-0): Traufhöhe, Firsthöhe, Dachform je Gebäudeteil
#   - Zensus 2022, 100-m-Gitter (Statistische Ämter, dl-de/by-2-0): Gebäude nach Baujahr und Gebäudetyp je Zelle
#   - Kulturdenkmale Sachsen über Wikidata (CC0): Umgebindehaus, Mietshaus, Villa, Fachwerk … mit Baujahr, einzeln verortet
#   - RÚIAN Tschechien (ČÚZK, CC BY 4.0): Geschosse, Nutzung, Baujahr, Bauweise (Holz) je Gebäude
#   - Denkmale Tschechien über Wikidata (CC0)
# Rohdaten: zg2/haus_quellen.tar.xz (in der Higgsfield-Sandbox geholt, Skripte in werkzeuge/haus_quellen_sandbox/).
#
# Aufruf:  python3 haus_quellen.py ROHDATEN_ORDNER      (entpacktes haus_quellen.tar.xz)
#          ZAEHLEN=1 python3 haus_quellen.py …           nur Statistik, nichts schreiben
# Idempotent. Nach jedem Lauf von kacheln.py oder osm_gebaeude.py erneut ausführen.
#
# Kodierung im Gebäudeblock der Kacheln (int16 je Gebäude, siehe bldDecode im Spiel):
#   k: Bit 0-3 Klasse (wie bisher 0-7), Bit 4-8 Haustyp (HCODE), Bit 9-11 Dach (DACH), Bit 12-14 Baujahrklasse (ALTER)
#   h: Dach=0: Höhe in dm wie bisher.  Dach>0: Bit 0-9 Firsthöhe in dm, Bit 10-15 Traufhöhe in halben Metern (als uint16)
import sys,os,json,math,struct,hashlib,collections,re
from shapely.geometry import Polygon,Point
from shapely.strtree import STRtree
Q=__file__.rsplit('/',2)[0]+'/'; K=Q+'kacheln/'
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
KX=111320*math.cos(math.radians(50.85))
def ll(x,z): return 14.74+x/KX, 50.85-z/111320

HCODE=['','UMG','FACH','GZ','VILLA','BLOCK','PLATTE','ALTHAUS','SIED','DDR58','DDR65','NEU','SCHEUNE','HALLE','FAKTOR','GASTHOF','MFH','GARAGE','SCHUPPEN','STALL']
HC={n:i for i,n in enumerate(HCODE)}
DACH={'':0,'flach':1,'sattel':2,'walm':3,'kwalm':4,'pult':5,'zelt':6,'misch':7}
LOD2_DACH={1000:'flach',2100:'pult',3100:'sattel',3200:'walm',3300:'kwalm',3500:'zelt',4000:'zelt',3400:'misch',3600:'misch',3700:'misch',5000:'misch',9999:'misch'}
ALTER=['','<1919','1919-48','1949-78','1979-90','1991-2010','2011+']

# ---------- Hilfen ----------
def laea(lon,lat):
    a=6378137.0; f=1/298.257222101; e2=2*f-f*f; e=math.sqrt(e2)
    def q(p): s=math.sin(p); return (1-e2)*(s/(1-e2*s*s)-1/(2*e)*math.log((1-e*s)/(1+e*s)))
    lat0=math.radians(52); lon0=math.radians(10); qp=q(math.pi/2); q0=q(lat0); Rq=a*math.sqrt(qp/2); b0=math.asin(q0/qp)
    D=a*math.cos(lat0)/math.sqrt(1-e2*math.sin(lat0)**2)/(Rq*math.cos(b0))
    l=math.radians(lon); p=math.radians(lat); bb=math.asin(q(p)/qp); B=Rq*math.sqrt(2/(1+math.sin(b0)*math.sin(bb)+math.cos(b0)*math.cos(bb)*math.cos(l-lon0)))
    return 4321000+B*D*math.cos(bb)*math.sin(l-lon0), 3210000+B/D*(math.cos(b0)*math.sin(bb)-math.sin(b0)*math.cos(bb)*math.cos(l-lon0))
def h32(*a):
    s=1469598103
    for v in a:
        s=((s^(int(v*10)&0xffffffff))*16777619)&0xffffffff
    return s/4294967296
def alter_jahr(y):
    if not y: return 0
    return 1 if y<1919 else 2 if y<1949 else 3 if y<1979 else 4 if y<1991 else 5 if y<2011 else 6

def tiles_read():
    IDX=json.load(open(K+'index.json')); T={}
    for key in IDX['t']:
        I,J=map(int,key.split(',')); b=open(K+'k_%d_%d.bin'%(I,J),'rb').read(); h=list(struct.unpack('<8I',b[4:36]))
        a=list(struct.unpack('<%dh'%(h[0]//2),b[36:36+h[0]])); T[(I,J)]=(b,h,a)
    return IDX,T
def blk_iter(a):
    p=0
    while p<len(a):
        n=a[p]; yield p,n; p+=5+2*(n-1)
def blk_poly(a,p,n):
    x,z=a[p+3],a[p+4]; P=[(x,z)]; qx,qz=x*4,z*4; q=p+5
    for _ in range(n-1): qx+=a[q]; qz+=a[q+1]; q+=2; P.append((qx/4,qz/4))
    return P

def main(RD):
    ZA=os.environ.get('ZAEHLEN')
    src=open(Q+'gpu/src.html',encoding='utf-8').read()
    kern=list(map(float,re.search(r'const ZG_KERN=\[([^\]]*)\]',src).group(1).split(',')))
    KERN=Polygon(list(zip(kern[0::2],kern[1::2]))).buffer(0)
    IDX,T=tiles_read()
    B=[]   # (key, p, klasse, hd, poly, cx, cz, A, asp)
    for key,(b,h,a) in T.items():
        for p,n in blk_iter(a):
            if n<3: continue
            P=blk_poly(a,p,n); g=Polygon(P).buffer(0)
            if g.is_empty: continue
            if g.geom_type!='Polygon': g=max(g.geoms,key=lambda q:q.area)
            # Seitenverhältnis über das gedrehte Hüllrechteck
            mr=g.minimum_rotated_rectangle; c=list(mr.exterior.coords); s1=math.dist(c[0],c[1]); s2=math.dist(c[1],c[2])
            B.append(dict(key=key,p=p,k=a[p+1]&15,hd=a[p+2],g=g,cx=g.centroid.x,cz=g.centroid.y,A=g.area,asp=max(s1,s2)/max(1,min(s1,s2)),hd_alt=a[p+2] if not (a[p+1]>>9)&7 else 0))
    G=[b['g'] for b in B]; ST=STRtree(G)
    def inside(x,z,near=0):
        pt=Point(x,z); c=[i for i in ST.query(pt) if G[i].contains(pt)]
        if c: return min(c,key=lambda i:G[i].area)
        if near:
            i=int(ST.nearest(pt))
            if G[i].distance(pt)<near: return i
        return -1
    st=collections.Counter()
    # ---------- LoD2 Sachsen ----------
    for u in json.load(open(RD+'lod2_game.json')):
        x,z,A,mh,rt,eave,ridge,ratio,nr,func,nm=u
        i=inside(x,z,2.5)
        if i<0: st['lod2 ohne Gebäude']+=1; continue
        L=B[i].setdefault('lod',[]); L.append(u)
    # ---------- Denkmale (Wikidata) ----------
    DM=json.load(open(RD+'denkmale_sn.json'))
    try:
        for x in json.load(open(RD+'wd_cz.json'))['results']['bindings']:
            m=re.match(r'Point\(([-\d.]+) ([-\d.]+)\)',x['coord']['value']); inc=x.get('inc',{}).get('value','')
            DM.append([x['item']['value'].rsplit('/',1)[1],x['itemLabel']['value'],float(m.group(1)),float(m.group(2)),[x.get('instLabel',{}).get('value','')],int(inc[:4]) if inc[:4].isdigit() else None,'cz'])
    except FileNotFoundError: pass
    seen=set()
    for q,n,lon,lat,ts,y,_ in DM:
        if q in seen: continue
        seen.add(q); x=(lon-14.74)*KX; z=(50.85-lat)*111320
        i=inside(x,z,8)
        if i<0: continue
        d=B[i].setdefault('dm',{'t':set(),'y':None,'n':n}); d['t'].update(ts)
        if y and (not d['y'] or y<d['y']): d['y']=y
        st['denkmal zugeordnet']+=1
    # ---------- RÚIAN Tschechien ----------
    from krovak import fwd as krovak
    RU=json.load(open(RD+'ruian.json'))
    # Spielpolygone in S-JTSK: nur Gebäude südlich/westlich der Grenze grob vorfiltern (lon<14.9) und per Punkt-im-Polygon in S-JTSK prüfen
    RG=[];RI=[]
    for i,b in enumerate(B):
        RG.append(Polygon([krovak(*ll(px,pz)) for px,pz in b['g'].exterior.coords])); RI.append(i)
    RS=STRtree(RG)
    for r in RU:
        if r[2]<4: continue
        pt=Point(r[0],r[1]); c=[RI[j] for j in RS.query(pt) if RG[j].contains(pt)]
        if not c: continue
        b=B[c[0]]
        if 'ru' not in b or b['ru'][2]<r[2]: b['ru']=r; st['ruian zugeordnet']+=1
    # ---------- Zensus ----------
    Z=json.load(open(RD+'zensus_zittau.json')); ZC={(c[0],c[1]):c[2:] for c in Z['c']}
    hb=Z['h_baujahr']; ht=Z['h_typ']; nb=len(hb)
    # ---------- Entscheidung je Gebäude ----------
    diag=collections.Counter(); out=collections.Counter(); quelle=collections.Counter(); dachc=collections.Counter()
    for b in B:
        k=b['k']; A=b['A']; asp=b['asp']; cx,cz=b['cx'],b['cz']; city=KERN.contains(Point(cx,cz))
        lon,lat=ll(cx,cz); ex,ey=laea(lon,lat); zc=ZC.get((int(ex//100)*100+50,int(ey//100)*100+50))
        # Höhe/Dach aus LoD2
        eave=ridge=0; dach=''
        if 'lod' in b:
            L=sorted(b['lod'],key=lambda u:-u[2]); m=L[0]
            ridge=max(u[6] for u in L); eave=m[5]; dach=LOD2_DACH.get(m[4],'misch')
            if dach=='misch':   # Mischform: aus Geometrie (Dachfläche/Grundfläche, Höhenunterschied) schätzen
                dach='flach' if ridge-eave<0.6 else 'sattel'
            if dach=='flach': eave=ridge
            quelle['LoD2']+=1
        ru=b.get('ru'); dm=b.get('dm')
        if not eave and ru and ru[3]>0:   # Geschosse aus RÚIAN
            eave=ru[3]*2.9+0.4; quelle['RÚIAN Geschosse']+=1
        fl=eave/2.9 if eave else 0
        # Baujahr
        age=0
        if dm and dm['y']: age=alter_jahr(dm['y']); quelle['Baujahr Denkmal']+=1
        elif ru and ru[6] and ru[6]>1800: age=alter_jahr(ru[6]); quelle['Baujahr RÚIAN']+=1
        elif zc and sum(zc[1:nb])>0:
            w=zc[1:nb]; r=h32(cx,cz,7)*sum(w); s=0
            for j,v in enumerate(w):
                s+=v
                if r<s: age=[1,2,3,4,5,5,6,6][j] if j<8 else 0; break
            quelle['Baujahr Zensus-Zelle']+=1
        typ=''
        T_=dm['t'] if dm else set(); nm=(dm['n'] if dm else '').lower()
        if k==4: typ=''
        elif k==3: typ='SCHEUNE'
        elif k==5: typ='HALLE'
        elif k==1: typ='GARAGE' if A<45 and (dach in ('flach','pult','') ) else 'SCHUPPEN'
        if dm and k!=4:
            if 'Umgebindehaus' in T_ or 'umgebinde' in nm: typ='UMG'
            elif 'Faktorenhaus' in T_: typ='FAKTOR'
            elif 'Villa' in T_ or 'villa' in nm or 'Fabrikantenvilla' in T_: typ='VILLA'
            elif 'Mietshaus' in T_ or 'Wohn- und Geschäftshaus' in T_ or 'Geschäftshaus' in T_: typ='GZ'
            elif 'Fachwerkgebäude' in T_: typ='FACH'
            elif 'Scheune' in T_ or 'Wirtschaftsgebäude' in T_ or 'Viehstall' in T_: typ='SCHEUNE'
            elif 'Gasthof' in T_ or 'Kretscham' in T_ or 'Gasthaus' in T_: typ='GASTHOF'
            elif k in (0,2) and not typ: typ='GZ' if fl>=2.6 or city else 'ALTHAUS'
            if typ: quelle['Typ aus Denkmalliste']+=1
        if ru and not typ and k in (0,2):
            use,kon,yr=ru[4],ru[5],ru[6]
            if use==6: typ='PLATTE' if (kon in (4,41) or (fl>=4.5 and dach=='flach')) else ('GZ' if age==1 else 'BLOCK')
            elif use in (7,3,8,2):
                if kon in (6,61,64,65,66) and (age in (0,1) or yr<=1919): typ='UMG'
                elif age==1: typ='UMG' if (not city and fl<2.6 and h32(cx,cz,11)<0.25) else ('GZ' if fl>=2.6 else 'ALTHAUS')
                elif use==8 and fl<1.6: typ='ALTHAUS' if age<=2 else 'NEU'
            if typ: quelle['Typ aus RÚIAN']+=1
        if not typ and k in (0,2):
            # Schätzung aus Höhe (LoD2/RÚIAN), Baujahr (Zelle) und Lage
            if fl>=4.4 and dach=='flach' and A>220: typ='PLATTE' if age in (0,3,4) else 'BLOCK'
            elif fl>=2.6 or (k==2 and A>220):
                typ='GZ' if age==1 or (age==0 and city) else ('PLATTE' if dach=='flach' and age in (3,4) and fl>=4 else 'BLOCK')
            elif age==1:
                typ='UMG' if (not city and 65<A<320 and asp>1.25 and h32(cx,cz,11)<0.2) else 'ALTHAUS'
            elif age==2: typ='SIED'
            elif age==3: typ='DDR58'
            elif age==4: typ='DDR65'
            elif age>=5: typ='NEU'
            elif city: typ='ALTHAUS'
            elif fl and not zc: typ='SCHUPPEN' if A<70 else 'ALTHAUS'   # Zelle ohne Wohngebäude: Nebengebäude/Gartenhaus
            if typ: quelle['Typ geschätzt (Höhe/Zelle)']+=1
        if typ=='UMG' and k==2 and A>500: typ='GZ'
        out[typ or '-']+=1; dachc[dach or '-']+=1
        if city: diag['Stadt '+(typ or '-')]+=1
        if not typ and k in (0,2): diag['ohne Typ: '+('CZ' if b.get('ru') else 'LoD2' if 'lod' in b else 'Zelle' if zc else 'nichts')]+=1; diag['ohne Typ x>6000' if cx>6000 else 'ohne Typ x<=6000']+=1
        b['code']=(k&15)|(HC.get(typ,0)<<4)|(DACH[dach]<<9)|(age<<12)
        if dach or eave:
            if not dach: dach='misch'; b['code']|=DACH['misch']<<9
            if not ridge: ridge=eave+(0 if dach=='flach' else 3.5)
            rd=max(1,min(1023,int(round(ridge*10)))); ev=max(1,min(63,int(round(min(eave,ridge)*2))))
            hv=rd|(ev<<10); b['h']=hv-65536 if hv>32767 else hv
        else: b['h']=b['hd_alt']
    print('Gebäude',len(B)); print('Quellen',dict(quelle)); print('Typen',out.most_common()); print('Dach',dachc.most_common()); print(dict(st)); print(sorted(diag.items()))
    if ZA: return
    by=collections.defaultdict(list)
    for b in B: by[b['key']].append(b)
    for key,L in by.items():
        bb,h,a=T[key]; a=a[:]
        for b in L: a[b['p']+1]=b['code']; a[b['p']+2]=b['h']
        nb_=struct.pack('<%dh'%len(a),*a); data=b'KCH1'+struct.pack('<8I',*h)+nb_+bb[36+h[0]:]
        open(K+'k_%d_%d.bin'%key,'wb').write(data); IDX['t']['%d,%d'%key]=hashlib.md5(data).hexdigest()[:8]
    json.dump(IDX,open(K+'index.json','w'),separators=(',',':'))
    print('geschrieben',len(by),'Kacheln')

if __name__=='__main__': main(sys.argv[1].rstrip('/')+'/')
