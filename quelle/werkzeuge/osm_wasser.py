"""0.71.0: Flüsse und Bäche aus OpenStreetMap für die Welt Zittau (Mandau, Landwasser, Neiße, alle Bäche).
Läuft in der Higgsfield-Sandbox (Overpass ist aus der Cloud gesperrt; overpass-api.de und kumi waren am 05.12.2026 überlastet, maps.mail.ru ging):
   python3 osm_wasser.py holen      -> w.json (Overpass: waterway, natural=water, Brücken)
   python3 osm_wasser.py packen     -> wasser.json (Weltkoordinaten wie im Spiel) und wasser.png (gzip als Graustufen-PNG zum Übertragen über image_paths)
In der Cloud:  python3 osm_wasser.py entpacken wasser.png   -> quelle/zg2/wasser.json. build_gpu.py hängt es als window.ZGWAS an data/zittau.js. Lizenz: ODbL.
Format: n = Namen, s = Linien. Jede Linie [flags, Namensindex, Breite*10, dx, dz, dx, dz, ...] (erster Punkt absolut, dann Differenzen, Einheit 0,25 m);
Flüsse zusätzlich als [Linie, [Breite*2 je Punkt]] (Breite aus den OSM-Flussflächen water=river, sonst Standard je Fluss).
t = Teiche/Seen/Becken aus natural=water ab 150 m² (Außenring [x,z,dx,dz,...] in Metern); das Spiel trägt sie in die Landbedeckung ein (Klasse Wasser).
Gräben (waterway=ditch/drain) laufen als schmale Bäche (0,8 m) mit.
flags: 1 Fluss (waterway=river), 2 Anfang an einem verrohrten Stück, 4 Ende an einem verrohrten Stück, 8 nur zeitweise Wasser.
Verrohrte Stücke (tunnel, covered) fehlen, Wege gleichen Namens sind zu langen Linien zusammengehängt (für ein durchgehendes Gefälle).
Reihenfolge der Punkte = OSM-Reihenfolge = Fließrichtung (OSM-Regel); das Spiel richtet Strömung und Gefälle danach aus (0.84.0).
0.84.0: python3 osm_wasser.py wehre (Sandbox) -> wehre.json; in der Cloud python3 osm_wasser.py wehre_ein wehre.json -> Schlüssel w in zg2/wasser.json:
w = [[Art, Höhe m (0 = unbekannt), [x,z,...], Name]], Art w Wehr, r Sohlrampe/-schwelle, f Wasserfall, d Damm (waterway=weir/waterfall/dam, Stand 07.12.2026)."""
import json,math,collections,gzip,struct,sys,os,urllib.request,urllib.parse
BB='50.775,14.59,50.985,14.895'
Q='''[out:json][timeout:170];
(
 way["waterway"~"^(river|stream|canal|ditch|drain|weir|dam)$"]({b});
 way["natural"="water"]({b});
 relation["natural"="water"]({b});
 way["waterway"="riverbank"]({b});
 way["bridge"]["highway"]({b});
 way["bridge"]["railway"]({b});
 way["man_made"="bridge"]({b});
);
out geom tags;'''.replace('{b}',BB)
SERVER=['https://maps.mail.ru/osm/tools/overpass/api/interpreter','https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']
lat0,lon0=50.85,14.74;K=111320*math.cos(lat0*math.pi/180)
def xy(p): return ((p['lon']-lon0)*K,-(p['lat']-lat0)*111320)
X0,X1,Z0,Z1=-10400,10640,-14500,8050   # Ausdehnung des Höhenmodells
DEF={'Mandau':9,'Mandava':9,'Landwasser':4.5,'Lausitzer Neiße / Nysa Łużycka':20,'Lužická Nisa':16}
def holen():
    for u in SERVER:
        try:
            r=urllib.request.Request(u,data=urllib.parse.urlencode({'data':Q}).encode(),headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) datenabgleich'})
            b=urllib.request.urlopen(r,timeout=170).read(); json.loads(b); open('w.json','wb').write(b); print(u,len(b)); return
        except Exception as e: print(u,'fehlgeschlagen',e)
def packen():
    from PIL import Image
    d=json.load(open('w.json'))['elements']
    inb=lambda p: X0<=p[0]<=X1 and Z0<=p[1]<=Z1
    polys=[]
    for e in d:
        t=e.get('tags',{})
        if t.get('natural')=='water' and t.get('water')=='river' or t.get('waterway')=='riverbank':
            if e['type']=='way': polys.append([xy(p) for p in e['geometry']])
            else:
                for m in e.get('members',[]):
                    if m.get('geometry'): polys.append([xy(p) for p in m['geometry']])
    segs=[];G=collections.defaultdict(list);C=30
    for P in polys:
        for i in range(len(P)-1):
            a,b=P[i],P[i+1]; k=len(segs); segs.append((a,b))
            for cx in range(int(min(a[0],b[0])//C)-1,int(max(a[0],b[0])//C)+2):
                for cz in range(int(min(a[1],b[1])//C)-1,int(max(a[1],b[1])//C)+2): G[(cx,cz)].append(k)
    def dseg(p,a,b):
        dx=b[0]-a[0];dz=b[1]-a[1];l=dx*dx+dz*dz or 1;t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/l));return math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dz*t)
    def bankd(p):
        best=1e9
        for k in G.get((int(p[0]//C),int(p[1]//C)),()): best=min(best,dseg(p,*segs[k]))
        return best
    ways=[]
    for e in d:
        t=e.get('tags',{})
        if e['type']!='way' or t.get('waterway') not in ('river','stream','ditch','drain','canal'): continue
        tun=bool(t.get('tunnel')) or t.get('covered')=='yes' or t.get('location')=='underground'
        g=e['geometry']; P=[xy(p) for p in g]; key=[(round(p['lat'],7),round(p['lon'],7)) for p in g]
        ways.append(dict(gr=t['waterway'] in ('ditch','drain'),riv=t['waterway']=='river',nm=t.get('name',''),tun=tun,P=P,a=key[0],b=key[-1],inter=t.get('intermittent')=='yes',used=False))
    tunEnds=set()
    for w in ways:
        if w['tun']: tunEnds.add(w['a']); tunEnds.add(w['b'])
    open_=[w for w in ways if not w['tun']]
    byA=collections.defaultdict(list);byB=collections.defaultdict(list)
    for w in open_: byA[w['a']].append(w); byB[w['b']].append(w)
    lines=[]
    for w in open_:
        if w['used']: continue
        cur=w; seen={id(w)}
        while True:   # stromauf bis zum Anfang der Kette
            prev=[q for q in byB[cur['a']] if not q['used'] and q['riv']==cur['riv'] and q['gr']==cur['gr'] and q['nm']==cur['nm'] and id(q) not in seen]
            if len(prev)!=1: break
            cur=prev[0]; seen.add(id(cur))
        ch=[cur]; cur['used']=True
        while True:
            nx=[q for q in byA[ch[-1]['b']] if not q['used'] and q['riv']==cur['riv'] and q['gr']==cur['gr'] and q['nm']==cur['nm']]
            if len(nx)<1: break
            ch.append(nx[0]); nx[0]['used']=True
        P=list(ch[0]['P'])
        for q in ch[1:]: P+=q['P'][1:]
        lines.append(dict(gr=ch[0]['gr'],riv=ch[0]['riv'],nm=ch[0]['nm'],P=P,ta=ch[0]['a'] in tunEnds,tb=ch[-1]['b'] in tunEnds,inter=all(q['inter'] for q in ch)))
    out=[];names=[];stat=collections.Counter()
    L=lambda P: sum(math.dist(P[i],P[i+1]) for i in range(len(P)-1))
    for ln in lines:
        def flush(run,first,last):
            if len(run)<2 or L(run)<(30 if ln['riv'] else 60): return
            fl=(1 if ln['riv'] else 0)|(2 if (ln['ta'] and first) else 0)|(4 if (ln['tb'] and last) else 0)|(8 if ln['inter'] else 0)
            if ln['nm'] not in names: names.append(ln['nm'])
            w0=DEF.get(ln['nm'],9 if ln['riv'] else 0.8 if ln['gr'] else (1.8 if ln['nm'] else 1.2)); ws=None
            if ln['riv']:
                ws=[]
                for p in run:
                    b=bankd(p); ws.append(min(40,max(4,2*b)) if b<25 else w0)
                for it in range(2):
                    s=ws[:]
                    for i in range(len(ws)):
                        a=sorted(s[max(0,i-2):i+3]); ws[i]=a[len(a)//2]
            out.append((fl,names.index(ln['nm']),w0,run,ws)); stat['riv' if ln['riv'] else 'graben' if ln['gr'] else ('named' if ln['nm'] else 'unnamed')]+=L(run)
        run=[]; first=True
        for p in ln['P']:
            if inb(p): run.append(p)
            else: flush(run,first,False); run=[]; first=False
        flush(run,first,True)
    print({k:round(v/1000,1) for k,v in stat.items()}, len(out),'Linien', sum(len(o[3]) for o in out),'Punkte', len(polys),'Flussflächen')
    S=[]
    for fl,ni,w0,run,ws in out:
        a=[fl,ni,round(w0*10)]; px=pz=0
        for p in run:
            x=round(p[0]*4); z=round(p[1]*4); a+=[x-px,z-pz]; px,pz=x,z
        S.append(a if ws is None else [a,[round(w*2) for w in ws]])
    # Teiche, Seen, Becken (natural=water außer Flussflächen/Brunnen), ab 150 m²: Außenringe, auf 1,2 m vereinfacht, [x,z,dx,dz,...] in ganzen Metern
    def area(P): return abs(sum(P[i][0]*P[i+1][1]-P[i+1][0]*P[i][1] for i in range(len(P)-1)))/2
    def dp(P,tol):
        if len(P)<3: return P
        a,b=P[0],P[-1]; k=max(range(1,len(P)-1),key=lambda i:dseg(P[i],a,b)); 
        return dp(P[:k+1],tol)[:-1]+dp(P[k:],tol) if dseg(P[k],a,b)>tol else [a,b]
    def rings(e):
        if e['type']=='way': return [[xy(p) for p in e['geometry']]]
        segs_=[[xy(p) for p in m['geometry']] for m in e.get('members',[]) if m.get('geometry') and m.get('role')!='inner']; out_=[]
        while segs_:   # Teilstücke eines Außenrings aneinanderhängen
            r=segs_.pop(0)
            while math.dist(r[0],r[-1])>0.5:
                for i,q in enumerate(segs_):
                    if math.dist(q[0],r[-1])<0.5: r+=q[1:]; segs_.pop(i); break
                    if math.dist(q[-1],r[-1])<0.5: r+=q[::-1][1:]; segs_.pop(i); break
                else: break
            out_.append(r)
        return out_
    T=[]; ta=0
    for e in d:
        t=e.get('tags',{})
        if t.get('natural')!='water' or t.get('water') in ('river','fountain','stream','canal'): continue
        for r in rings(e):
            if len(r)<4 or math.dist(r[0],r[-1])>0.5 or area(r)<150 or not all(inb(p) for p in r): continue
            h=len(r)//2; q=dp(r[:h+1],1.2)[:-1]+dp(r[h:],1.2); a=[]; px=pz=0
            for p in q[:-1]:
                x=round(p[0]); z=round(p[1]); a+=[x-px,z-pz]; px,pz=x,z
            T.append(a); ta+=area(r)
    print(len(T),'Teiche',round(ta/1e4,1),'ha',sum(len(a) for a in T)//2,'Punkte')
    js=json.dumps({'n':names,'s':S,'t':T,'q':'OpenStreetMap (ODbL), Stand 05.12.2026'},separators=(',',':'),ensure_ascii=False).encode()
    open('wasser.json','wb').write(js); z=gzip.compress(js,9)
    data=struct.pack('<I',len(z))+z; W=1024; H=-(-len(data)//W); data+=b'\0'*(W*H-len(data))
    Image.frombytes('L',(W,H),data).save('wasser.png',optimize=False,compress_level=1); print(len(js),len(z),os.path.getsize('wasser.png'))
def entpacken(png):
    from PIL import Image
    b=Image.open(png).tobytes(); n=struct.unpack('<I',b[:4])[0]; js=gzip.decompress(b[4:4+n])
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','zg2','wasser.json'),'wb').write(js); print(len(js),'Bytes')
QW='''[out:json][timeout:110];
( node["waterway"~"^(weir|waterfall|dam|rapids|lock_gate|sluice_gate|drop|step|cascade)$"]({b});
  way["waterway"~"^(weir|waterfall|dam|rapids|lock_gate|sluice_gate|drop|step|cascade)$"]({b}); );
out geom tags;'''.replace('{b}',BB)
def wehre():
    for u in SERVER:
        try:
            r=urllib.request.Request(u,data=urllib.parse.urlencode({'data':QW}).encode(),headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) datenabgleich'})
            d=json.loads(urllib.request.urlopen(r,timeout=110).read())['elements']; break
        except Exception as e: print(u,'fehlgeschlagen',e)
    o=[]
    for e in d:
        t=e.get('tags',{}); g=[xy(e)] if e['type']=='node' else [xy(p) for p in e['geometry']]
        o.append([t['waterway'],e['type'][0]+str(e['id']),t.get('name',''),t.get('height',''),'','',[[round(a,1),round(b,1)] for a,b in g]])
    json.dump(o,open('wehre.json','w'),ensure_ascii=False); print(len(o),'Wehre/Wasserfälle')
def wehre_ein(fn):
    W=json.load(open(fn)); seen=[]; out=[]
    for k,i,nm,h,_,_,g in W:
        if k not in ('weir','waterfall','dam'): continue
        c=g[len(g)//2]
        if any(abs(c[0]-a)<15 and abs(c[1]-b)<15 for a,b in seen): continue
        seen.append(c); kind={'weir':'w','waterfall':'f','dam':'d'}[k]
        if 'Sohl' in nm: kind='r'
        out.append([kind,float(h) if h else 0,[v for p in g for v in p],nm])
    fz=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','zg2','wasser.json'); d=json.load(open(fz)); d['w']=out
    json.dump(d,open(fz,'w'),separators=(',',':'),ensure_ascii=False); print(len(out),'eingetragen')
if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else ''
    if a=='holen': holen()
    elif a=='packen': packen()
    elif a=='entpacken': entpacken(sys.argv[2])
    elif a=='wehre': wehre()
    elif a=='wehre_ein': wehre_ein(sys.argv[2])
    else: print(__doc__)
