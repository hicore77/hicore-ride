# Rastplätze an den gewählten Runden: OSM-Ergänzungen (Namen, Tische, Rastplätze, fehlende Hütten) + eigene Bänke und Hütten an schönen Stellen, wo OSM weit nichts hat -> rast.json
import json,math,sys,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt as edt
Q='/home/user/hicore-ride/quelle/'; R=json.load(open(sys.argv[1])); S=json.load(open('/tmp/gr/se.json'))['se']; E={e[0]:e for e in json.load(open('/tmp/gr/out/dump.json'))['edges']}
Z=json.load(open(Q+'zg2/osm_obj.json')); N=json.load(open(Q+'regionen/nord/objekte.json')); d=json.load(open('/tmp/gr/huetten.json')); POI=json.load(open('/tmp/gr/poi.json'))
al=lambda k:[p for p in Z['p'].get(k,[])+N['p'].get(k,[])]; fl=[(sum(a[1][::2])/len(a[1][::2]),sum(a[1][1::2])/len(a[1][1::2])) for a in Z['a']+N['a'] if a[0]=='shelter']
nah=lambda p,L,r:any(abs(p[0]-q[0])<r and abs(p[1]-q[1])<r and math.hypot(p[0]-q[0],p[1]-q[1])<r for q in L)
out=dict(p=dict(bench=[],picnic=[],rastplatz=[],shelter=[]),n=[],weg=[])
SH=al('shelter'); rnd=lambda v:round(v*2)/2
for x,z,t,n in d['h']:
    q=min(SH,key=lambda a:math.hypot(a[0]-x,a[1]-z)); w=math.hypot(q[0]-x,q[1]-z)
    if t=='rock_shelter':
        if w<6: out['weg'].append([q[0],q[1]])
    elif w>=6 and t!='public_transport': out['p']['shelter'].append([rnd(x),rnd(z)]+([n] if n else []))
    elif w<6 and n and t!='public_transport' and not any(isinstance(v,str) and v for v in q[2:]): out['n'].append([q[0],q[1],n.split(';')[0].strip()])
PT=al('picnic')
for x,z in d['t']:
    if not nah((x,z),PT,6): out['p']['picnic'].append([rnd(x),rnd(z)])
H=SH+fl+out['p']['shelter']; RP=al('rastplatz')
for k,x,z,n in POI:
    if k=='rast' and not nah((x,z),RP,30): RP.append([x,z]); out['p']['rastplatz'].append([rnd(x),rnd(z)]+([n] if n else []))
osm={k:len(v) for k,v in out['p'].items()}
# eigene Stellen
L=np.load('/tmp/gr/land.npz'); X0,Z0,C=-33000,-48000,20; wald=L['wald']; off=L['feld']|L['wies']; dist,ii=edt(~L['wasser'],return_indices=True); dist=dist*C; ort=edt(~L['ort'])*C; h=L['h']; feucht=L['feucht']
def ix(x,z): return min(2759,max(0,int((z-Z0)//C))),min(2799,max(0,int((x-X0)//C)))
def hh(x,z): return float(h[min(h.shape[0]-1,max(0,int((z-Z0)//100))),min(h.shape[1]-1,max(0,int((x-X0)//100)))])
def sicht(x,z):   # Anteil Himmelsrichtungen mit über 1,5 km Sicht und die beste Richtung
    e=hh(x,z)+1.5; n=0; bx=bz=0
    for a in range(16):
        a=a*math.pi/8; mx=-9; far=0
        for r in(60,120,200,320,500,800,1200,1700,2500,3500,5000):
            u,v=x+math.cos(a)*r,z+math.sin(a)*r; j,i=ix(u,v); t=(hh(u,v)+(17 if wald[j,i] else 0)-e)/r
            if t>mx: far=r; mx=t
        if far>=1700: n+=1; bx+=math.cos(a); bz+=math.sin(a)
    return n/16,bx,bz
UN=(4,5,6,7,8,9,10,12,14,15); bench=[(p[0],p[1]) for p in al('bench')]; stop=bench+[(p[0],p[1]) for p in al('picnic')+out['p']['picnic']+RP]; hut=[(p[0],p[1]) for p in H]
class Gitter:
    def __init__(s,L,c=200): s.c=c; s.g={}; [s.add(p) for p in L]
    def add(s,p): s.g.setdefault((int(p[0]//s.c),int(p[1]//s.c)),[]).append(p)
    def near(s,x,z,r):
        a,b=int(x//s.c),int(z//s.c); n=int(r//s.c)+1; return any(math.hypot(p[0]-x,p[1]-z)<r for i in range(a-n,a+n+1) for j in range(b-n,b+n+1) for p in s.g.get((i,j),()))
GS=Gitter(stop); GH=Gitter(hut); nb=nh=nt=0; zahl=[]
KN=cKDTree([ (e[15][0],e[15][1]) for e in E.values()]+[(e[15][-2],e[15][-1]) for e in E.values()])
for o in sorted(R,key=lambda o:o['q']['km']):
    pts=[]
    for i,dd in o['L']:
        ch=S[i]['ch']; seq=ch if not dd else [[k,e] for (k,_),e in zip(ch[::-1],([f for _,f in ch[1:]]+[S[i]['b']])[::-1])]
        for k,f in seq:
            e=E[k]; q=list(zip(e[15][::2],e[15][1::2])); q=q if e[1]==f else q[::-1]; un=e[4]=='w' and (e[5] in UN or e[3] in(10,13))
            for (ax,az),(bx,bz) in zip(q,q[1:]):
                l=math.hypot(bx-ax,bz-az); 
                if l>0.01: pts.append((ax,az,(bx-ax)/l,(bz-az)/l,l,un,e[5] in UN))
    # Punkte alle 20 m
    P=[]; acc=0; s=0
    for x,z,ux,uz,l,un,g in pts:
        t=-acc%20
        while t<l: P.append((x+ux*t,z+uz*t,ux,uz,un,g,s+t)); t+=20
        acc+=l; s+=l
    lb=0; lh=0; eb=eh=0; cand=[]
    def wert(p):
        x,z,ux,uz,un,g,sm=p; j,i=ix(x,z); 
        if not un or ort[j,i]<120 or KN.query((x,z))[0]<14: return None
        sc=0; seite=0; art=''
        if dist[j,i]<150 and dist[j,i]>15:
            sc+=3-dist[j,i]/100; wj,wi=ii[0][j,i],ii[1][j,i]; dx=X0+(wi+.5)*C-x; dz=Z0+(wj+.5)*C-z; seite=1 if ux*dz-uz*dx>0 else -1; art='see'
        f,bx,bz=sicht(x,z)
        if f>=.3: 
            sc+=1+2*f
            if not seite: seite=1 if ux*bz-uz*bx>0 else -1; art='blick'
        a=[ix(x-uz*r*q,z+ux*r*q) for q in(1,-1) for r in(25,45)]; w=[wald[k] for k in a]; oo=[off[k] for k in a]
        if (w[0] and w[1] and oo[2] and oo[3]) or (w[2] and w[3] and oo[0] and oo[1]):
            sc+=1.4
            if not seite: seite=1 if oo[0] else -1; art='waldrand'
        elif all(w): sc+=.4; art=art or 'wald'
        return sc,seite or 1,art
    n=len(P); i=0
    while i<n:
        x,z=P[i][0],P[i][1]
        if GS.near(x,z,45) or GH.near(x,z,45): lb=i
        if GH.near(x,z,70): lh=i
        if i-lb>=75:   # 1,5 km ohne Bank: beste Stelle der nächsten 1,2 km
            W=[(w,k) for k in range(i,min(n,i+60),2) for w in[wert(P[k])] if w]; 
            if W:
                (sc,se,art),k=max(W,key=lambda t:t[0][0]); x,z,ux,uz=P[k][:4]
                if any(GS.near(P[q][0],P[q][1],45) or GH.near(P[q][0],P[q][1],45) for q in range(i,min(n,k+1),2)): i+=1; continue
                sx,sz=(uz*se,-ux*se)   # Bank auf der Seite gegenüber der Aussicht, Blick über den Weg
                huette=(k-lh)*20>7000 and sc>=.4
                bpos=[rnd(x+sx*3.2),rnd(z+sz*3.2)]
                if huette: out['p']['shelter'].append(bpos); GH.add(bpos); nh+=1; lh=k; out['p']['bench'].append([rnd(x+sx*3.2+ux*6),rnd(z+sz*3.2+uz*6)]); GS.add(out['p']['bench'][-1])
                else:
                    out['p']['bench'].append(bpos); GS.add(bpos); nb+=1
                    if nb%5==0: out['p']['picnic'].append([rnd(x+sx*3.6+ux*5),rnd(z+sz*3.6+uz*5)]); nt+=1
                zahl.append(art); lb=k; i=k; continue
            i+=30; continue
        i+=1
import collections
print('aus OSM',osm,'Namen',len(out['n']),'weg',len(out['weg'])); print('eigene Bänke',nb,'Hütten',nh,'Tische',nt,collections.Counter(zahl)); json.dump(out,open('/tmp/gr/rast.json','w'),ensure_ascii=False,separators=(',',':')); print(len(open('/tmp/gr/rast.json').read()),'Bytes')
