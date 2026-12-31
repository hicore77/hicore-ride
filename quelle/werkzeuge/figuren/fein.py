#!/usr/bin/env python3
"""0.547.0 Menschen feiner: je Figur scharfes Bild (1024 statt 512) und ein Wert je Punkt für Rauheit, Haut, Verdeckung und Haar (_FEIN), dazu Augenlage und Lidstelle im Bild im Material (extras.fein).
Heiko 30.12.2026: „die Person noch ein bisschen realistischer“.

Aufruf:  python3 fein.py MAP.json [name …]      schreibt webgpu-spiel/figuren/<name>.js neu (Quelle der Figuren)
MAP.json = {"00": "<Pfad zur Original-GLB>", …}: die aufbereiteten Originale liegen im Higgsfield-3D-Verlauf (09.12. und 26.12.2026, Rigging-Einträge, model_url), Zuordnung über die Tripo-Nummer im Materialnamen.
         Figuren ohne Original (laeufer, polizist, spaziergaengerin, wanderer_m/w) behalten ihr Bild und bekommen nur die Werte.
Danach:  Figuren entpacken und packen (docs/TESTS.md, „Figuren neu packen“), node werkzeuge/ktx/ktx_glb.mjs, python3 build_gpu.py
Augen:   Lage von Hand aus der Vorderansicht des Kopfes abgelesen (Tabelle AUG, 480 px, Ausschnitt siehe kopfbild). Prüfbild: PRUEF=/tmp/x.png"""
import sys,os,io,re,json,struct,base64,ctypes,subprocess,tempfile
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
HERE=os.path.dirname(os.path.abspath(__file__)); FIG=os.path.join(HERE,'..','..','..','webgpu-spiel','figuren','')
PX=1024
AUG={'00':(150,335,231),'01':(145,303,270),'02':(162,340,248),'03':(185,340,235),'04':(155,328,287),'05':(155,342,225),'06':(150,325,245),'07':(160,340,236),'08':(170,335,240),'09':(235,395,219),'10':(150,323,222),'11':(172,335,211),
 '12':(167,318,245),'13':(165,323,242),'14':(153,323,223),'15':(165,335,216),'16':(187,350,211),'17':(172,345,240),'18':(176,340,251),'19':(158,332,232),'20':(150,325,259),'21':(150,330,261),'22':(152,328,320),'23':(210,393,249),
 '24':(153,326,206),'25':(155,328,229),'26':(188,350,234),'27':(188,342,207),'28':(222,395,246),'29':(170,328,259),'30':(215,368,210),'31':(148,332,232),'32':(155,330,216),'33':(147,328,232),'34':(158,330,272),'35':(160,335,233),
 'laeufer':(182,314,190),'polizist':(180,322,232),'spaziergaengerin':(180,306,167),'wanderer_m':(158,318,234),'wanderer_w':(162,306,186)}
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def glb(b): l=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+l]),bytes(b[28+l:])
def js(name): s=open(FIG+name+'.js').read(); return s,base64.b64decode(re.search(r'"([A-Za-z0-9+/=]{1000,})"',s).group(1))
def acc(j,bn,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=CT[a['componentType']]; n=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); w=n*np.dtype(t).itemsize; st=v.get('byteStride',0) or w
    return np.frombuffer(np.frombuffer(bn,np.uint8)[o+np.arange(a['count'])[:,None]*st+np.arange(w)[None]].tobytes(),t).reshape(a['count'],n).copy()
def bild(j,b,i): v=j['bufferViews'][j['images'][i]['bufferView']]; return Image.open(io.BytesIO(b[v.get('byteOffset',0):][:v['byteLength']])).convert('RGB')
def netz(j,b):
    pr=j['meshes'][0]['primitives'][0]; A=pr['attributes']; g=lambda k:acc(j,b,A[k]).astype(float); UV=g('TEXCOORD_0'); W=g('WEIGHTS_0')
    if j['accessors'][A['TEXCOORD_0']]['componentType']==5123: UV/=65535
    return dict(P=g('POSITION'),N=g('NORMAL'),UV=UV,J=acc(j,b,A['JOINTS_0']),W=W/W.sum(1,keepdims=True),I=acc(j,b,pr['indices']).reshape(-1,3).astype(int),names=[j['nodes'][k]['name'] for k in j['skins'][0]['joints']])
def raster(P,UV,I,T,box,px):   # Blick auf +z, orthografisch
    x0,x1,y0,y1=box; w=px; h=int(px*(y1-y0)/(x1-x0)); Z=np.full((h,w),-1e9); K=np.zeros((h,w,2)); C=np.full((h,w,3),200,np.uint8); th,tw=T.shape[:2]; X=(P[:,0]-x0)/(x1-x0)*w; Y=(y1-P[:,1])/(y1-y0)*h
    for a,b,c in I:
        xa,xb,xc=X[a],X[b],X[c]; ya,yb,yc=Y[a],Y[b],Y[c]; d=(xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
        if d>=0: continue
        u0,u1=max(0,int(min(xa,xb,xc))),min(w-1,int(max(xa,xb,xc))+1); v0,v1=max(0,int(min(ya,yb,yc))),min(h-1,int(max(ya,yb,yc))+1)
        if u1<u0 or v1<v0: continue
        gx,gy=np.meshgrid(np.arange(u0,u1+1)+.5,np.arange(v0,v1+1)+.5); wb=((gx-xa)*(yc-ya)-(xc-xa)*(gy-ya))/d; wc=((xb-xa)*(gy-ya)-(gx-xa)*(yb-ya))/d; wa=1-wb-wc
        z=wa*P[a,2]+wb*P[b,2]+wc*P[c,2]; q=Z[v0:v1+1,u0:u1+1]; m=(wa>=-1e-6)&(wb>=-1e-6)&(wc>=-1e-6)&(z>q)
        if not m.any(): continue
        uv=wa[...,None]*UV[a]+wb[...,None]*UV[b]+wc[...,None]*UV[c]; q[m]=z[m]; K[v0:v1+1,u0:u1+1][m]=uv[m]; C[v0:v1+1,u0:u1+1][m]=T[np.clip((uv[...,1]%1)*th,0,th-1).astype(int),np.clip((uv[...,0]%1)*tw,0,tw-1).astype(int)][m]
    return C,Z,K
def kopfbild(m,T):   # Vorderansicht des Kopfes, darin gelten die Zahlen in AUG
    P=m['P']; k=(m['W']*(m['J']==m['names'].index('Head'))).sum(1)>0.6; H=P[k]; y0,y1=np.percentile(H[:,1],1),H[:,1].max(); hh=y1-y0; F=H[H[:,2]>np.percentile(H[:,2],70)]; xm=(np.percentile(F[:,0],2)+np.percentile(F[:,0],98))/2
    b=(xm-hh*0.42,xm+hh*0.42,y0-0.02*hh,y0+0.82*hh); return (*raster(P,m['UV'],m['I'][k[m['I']].any(1)],T,b,480),b)
lin=lambda c:(np.asarray(c,float)/255)**2.2
def tx(img,uv): h,w=img.shape[:2]; x=(uv[:,0]%1)*w-.5; y=(uv[:,1]%1)*h-.5; return np.stack([map_coordinates(img[...,k].astype(float),[y,x],order=1,mode='nearest') for k in range(img.shape[2])],1)
_so=None
def ao(Q,N,I,R=0.22,nr=96):
    global _so
    if _so is None: f=os.path.join(tempfile.mkdtemp(),'ao.so'); subprocess.check_call(['gcc','-O3','-march=native','-shared','-fPIC',HERE+'/fein_ao.c','-o',f,'-lm']); _so=ctypes.CDLL(f)
    k=np.arange(nr)+.5; ph=np.arccos(1-2*k/nr); th=np.pi*(1+5**.5)*k; D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1).astype(np.float32); o=np.zeros(len(Q),np.float32); fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    q=np.ascontiguousarray(Q,np.float32); n=np.ascontiguousarray(N,np.float32); i=np.ascontiguousarray(I,np.int32); _so.ao(len(q),fp(q),fp(n),len(i),i.ctypes.data_as(ctypes.POINTER(ctypes.c_int)),nr,fp(D),ctypes.c_float(R),fp(o)); return o.astype(float)
def werte(m,C,R,au,hoehe=1.7):
    P,N,I,uv=m['P'],m['N']/np.maximum(np.linalg.norm(m['N'],axis=1)[:,None],1e-9),m['I'],m['UV']; nv=len(P); Q=(P-P.min(0))*(hoehe/np.ptp(P[:,1]))
    # Farbe/Rauheit je Punkt: drei Stellen je Ecke innerhalb der Dreiecke (die Punkte selbst liegen oft genau auf Bildkanten)
    W=np.zeros(nv); vc=np.zeros((nv,3)); vr=np.zeros(nv)
    for k,(a,b,c) in enumerate(((0,1,2),(1,2,0),(2,0,1))):
        g=uv[I[:,a]]*.6+uv[I[:,b]]*.2+uv[I[:,c]]*.2; np.add.at(W,I[:,k],1); np.add.at(vc,I[:,k],lin(np.clip(tx(C,g),0,255))); np.add.at(vr,I[:,k],tx(R,g)[:,1]/255 if R is not None else 0.8)
    W=np.maximum(W,1); vc/=W[:,None]; vr/=W; B=lambda *L:sum((m['W']*(m['J']==m['names'].index(q))).sum(1) for q in L if q in m['names'])
    kopf=B('Head','head_end','headfront')+B('neck'); hand=B('LeftHand','RightHand'); fuss=B('LeftFoot','RightFoot','LeftToeBase','RightToeBase')
    F,Z,K,(x0,x1,y0,y1)=kopfbild(m,C); k=(au[1]-au[0])/170; e=[]; hf=[]; lu=[]
    for ax in au[:2]:
        ay=au[2]; e.append([x0+(ax+.5)/480*(x1-x0),y1-(ay+.5)/480*(x1-x0),np.median(Z[ay-3:ay+4,ax-3:ax+4])]); f=lambda y:np.median(lin(F[y-4:y+5,ax-10:ax+11].reshape(-1,3)),0); hf.append(f(int(ay+34*k))); 
        # Lidfarbe: Bildstelle zwischen Auge und Braue, die etwas dunklerer Wangenhaut am nächsten kommt (das Spiel liest sie aus dem Bild), sonst unter dem Auge
        w=lambda a,b:(int(ay+a*k),int(ay+b*k)); best=None
        for a,b,z in ((-34,-13,1.0),(22,40,1.6)):
            y0_,y1_=w(a,b); G=lin(F[y0_:y1_,ax-14:ax+15]); G=(G+np.roll(G,1,0)+np.roll(G,-1,0)+np.roll(G,1,1)+np.roll(G,-1,1))/5; g=np.linalg.norm(G-hf[-1]*0.86,axis=2)[1:-1,1:-1]*z; i=np.unravel_index(np.argmin(g),g.shape)
            if best is None or g[i]<best[0]: best=(g[i],K[y0_+1+i[0],ax-13+i[1]]%1)
        lu+=[round(float(t),4) for t in best[1]]
    e=np.array(e); haut=np.mean(hf,0)
    ch=lambda c:c/(c.sum(-1)[...,None]+1e-4)
    d=np.linalg.norm(ch(vc)-ch(haut),axis=1); L=vc@[.3,.6,.1]/(haut@[.3,.6,.1]); cl=lambda x:np.clip(x,0,1)
    f1=cl((0.13-d)/0.05)*cl((L-0.12)/0.15)*cl((2.6-L)/0.6)*cl((np.maximum(kopf,hand)-0.3)/0.3); f2=cl((0.075-d)/0.03)*cl((L-0.3)/0.2)*cl((2.0-L)/0.5)*(1-fuss)*0.9; sk=np.maximum(f1,f2)
    _,inv=np.unique(np.round(P/8).astype(int),axis=0,return_inverse=True); inv=inv.ravel(); E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); u,v=inv[E[:,0]],inv[E[:,1]]
    def glatt(a): c=np.bincount(inv,a)/np.bincount(inv); s=c.copy(); w=np.ones(len(c)); np.add.at(s,u,c[v]); np.add.at(w,u,1); np.add.at(s,v,c[u]); np.add.at(w,v,1); return (s/w)[inv]
    sk=cl((glatt(sk)-0.25)/0.5); r=glatt(vr); ko=cl((kopf-0.4)/0.3); haar=ko*(1-sk)*cl((P[:,1]-(e[:,1].mean()-0.9*abs(e[1,0]-e[0,0])*2))/(0.3*abs(e[1,0]-e[0,0]))+0.5)
    ro=sk*np.clip(0.42+(r-0.42)*0.4,0.40,0.56)+(1-sk)*np.where(fuss>0.5,np.clip(r,0.42,0.9),np.where(kopf>0.5,np.clip(r,0.5,0.9),np.clip(r*0.6+0.4,0.68,0.97)))
    return np.stack([ro,sk,glatt(ao(Q,N,I)),haar],1), dict(a=[round(float(x)/32767,5) for x in e.ravel()], ab=round(float(abs(e[1,0]-e[0,0]))/32767,5), lu=lu), F
def neu(name,orig=None):
    s,b0=js(name); j,b=glb(b0); m=netz(j,b); n=name.replace('alltag_','')
    if orig: oj,ob=glb(open(orig,'rb').read()); O={im['name'].split('_')[0]:bild(oj,ob,i) for i,im in enumerate(oj['images'])}; C=O['Color']; R=np.asarray(O['ORM']); C2=C if C.size[0]==PX else C.resize((PX,PX),Image.LANCZOS)
    else: C=bild(j,b,0); R=None; C2=None
    V,x,F=werte(m,np.asarray(C),R,AUG[n]); im=None
    if C2: q=io.BytesIO(); C2.save(q,'JPEG',quality=90,subsampling=0,optimize=True); im=q.getvalue()
    # Datei neu zusammensetzen: alle Blöcke wie gehabt, Bild ersetzt, _FEIN angehängt (vorhandenes _FEIN überschrieben)
    A=j['meshes'][0]['primitives'][0]['attributes']; alt=A.pop('_FEIN',None); 
    if alt is not None: assert alt==len(j['accessors'])-1 and j['accessors'][alt]['bufferView']==len(j['bufferViews'])-1; j['accessors'].pop(); j['bufferViews'].pop()
    o=bytearray(); iv=j['images'][0]['bufferView']
    for i,v in enumerate(j['bufferViews']):
        d=b[v.get('byteOffset',0):][:v['byteLength']]
        if i==iv and im: d=im; j['images'][0]['mimeType']='image/jpeg'
        while len(o)%4: o.append(0)
        v['byteOffset']=len(o); v['byteLength']=len(d); o+=d
    while len(o)%4: o.append(0)
    d=np.clip(np.round(V*255),0,255).astype(np.uint8).tobytes(); j['bufferViews'].append(dict(buffer=0,byteOffset=len(o),byteLength=len(d),byteStride=4,target=34962)); o+=d
    j['accessors'].append(dict(bufferView=len(j['bufferViews'])-1,byteOffset=0,componentType=5121,normalized=True,type='VEC4',count=len(V))); A['_FEIN']=len(j['accessors'])-1; j['buffers'][0]['byteLength']=len(o)
    j['materials'][0].setdefault('extras',{})['fein']=x; t=json.dumps(j,separators=(',',':')).encode(); t+=b' '*(-len(t)%4); g=struct.pack('<III',0x46546C67,2,28+len(t)+len(o))+struct.pack('<II',len(t),0x4E4F534A)+t+struct.pack('<II',len(o),0x004E4942)+bytes(o)
    i0,i1=re.search(r'"([A-Za-z0-9+/=]{1000,})"',s).span(1); open(FIG+name+'.js','w').write(s[:i0]+base64.b64encode(g).decode()+s[i1:]); return name,len(b0),len(g),V,x,F
if __name__=='__main__':
    from multiprocessing import Pool
    M=json.load(open(sys.argv[1])); L=sys.argv[2:] or ['alltag_'+k if k.isdigit() else k for k in AUG]; ao(np.zeros((1,3)),np.ones((1,3)),np.zeros((1,3),int))
    with Pool(4) as p:
        for n,a,b,V,x,F in p.starmap(neu,[(n,M.get(n.replace('alltag_',''))) for n in L],chunksize=1): print(n,a//1024,'->',b//1024,'KB','Rauheit',np.percentile(V[:,0],[5,50,95]).round(2),'Haut',round(V[:,1].mean(),2),'Verdeckung',np.percentile(V[:,2],[2,20,50]).round(2),'Haar',round(V[:,3].mean(),2),x['a'],x['lu'])
