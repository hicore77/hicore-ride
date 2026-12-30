"""Hände der Figur von außen (Modul HND in src.html): leichte Fassung der Ich-Hand.
Liest quelle/ich/ich.bin, vereinfacht Handschuh und Finger, rechnet sie in die Ruhelage am Handgelenk zurück und schreibt Netz + Griffe als Text.
Aufruf: python3 hand_aussen.py <Repo> [Dreiecke Handschuh] [Dreiecke Finger] [js]   (js = Text gleich in quelle/gpu/src.html ersetzen)"""
import sys,json,struct,base64,re; import numpy as np; from PIL import Image; from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation as Ro; import fast_simplification as fs
W=sys.argv[1]; nG=int(sys.argv[2]) if len(sys.argv)>2 else 1000; nF=int(sys.argv[3]) if len(sys.argv)>3 else 1000
b=open(W+'/quelle/ich/ich.bin','rb').read(); k=struct.unpack('<2I',b[:8]); H=json.loads(b[8:8+k[1]]); o0=8+k[1]; A=lambda T,a:np.frombuffer(b,T,a[1],o0+a[0]); S=1.8/32767; H0=np.array(H['H0'])
Bq=[Ro.from_quat(q).as_matrix() for q,p in H['bind']]; Bp=[np.array(p) for q,p in H['bind']]
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
GH=[None]
def netz(n,zonen,ziel,bild,grund,lo,rand,ka):
    D=H['netz'][n]; P=A('<i2',D['p']).reshape(-1,4)[:,:3]*S; ji=A('u1',D['ji']).reshape(-1,4).astype(int); jw=A('u1',D['jw']).reshape(-1,4)/255; uv=A('<u2',D['uv']).reshape(-1,2)/65535; ao=A('u1',D['dat']).reshape(-1,4)[:,0]/255
    I=A('<u2',D['idx']); T=[];o=0
    for z,c in enumerate(D['z']):
        if z in zonen: T.append(I[o:o+c].reshape(-1,3))
        o+=c
    F=np.concatenate(T).astype(int); g,inv=np.unique(F,return_inverse=True); F=inv.reshape(-1,3)
    # Ruhelage: Umkehrung der gewichteten Bindematrizen
    R=np.zeros((len(g),3)); w=jw[g]; j=np.minimum(ji[g],25)
    for i in range(len(g)):
        M=sum(w[i,q]*Bq[j[i,q]] for q in range(4)); t=sum(w[i,q]*Bp[j[i,q]] for q in range(4)); R[i]=np.linalg.solve(M,P[g[i]]-t)
    # gleiche Punkte (Nähte der Abwicklung) verschmelzen
    key=np.round(R/2e-5).astype(np.int64); _,i0,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); V=R[i0]; F=iv[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
    V2,F2=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_count=ziel,agg=4,preserve_border=rand); u=np.unique(F2); m=np.full(len(V2),-1); m[u]=np.arange(len(u)); V2=V2[u]; F2=m[F2]
    Vo=V2.copy()   # Lage für Gewichte und Farbe vor dem Verlängern
    if rand:   # Bündchen von 1,6 auf 2,8 cm hinter das Handgelenk verlängert, damit es den Arm der Figur umschließt (Weite kommt im Spiel aus HND.arm)
        ax=H0-np.array(H['E0']); ax/=np.linalg.norm(ax); x=(V2-H0)@ax; V2=(V2+np.where(x<0,.75*x,0)[:,None]*ax).astype(np.float32)
    if rand:   # am Bündchen feiner teilen, damit es sich um den Arm legen kann
        for _ in range(3):
            x=(V2-H0)@ax; e=np.sort(np.concatenate([F2[:,[0,1]],F2[:,[1,2]],F2[:,[2,0]]]),1); eu,ei=np.unique(e,axis=0,return_inverse=True); ei=ei.ravel().reshape(3,-1).T; lang=(np.linalg.norm(V2[eu[:,0]]-V2[eu[:,1]],axis=1)>.0085)&(x[eu].max(1)<.012); m=np.full(len(eu),-1); m[lang]=len(V2)+np.arange(lang.sum()); V2=np.concatenate([V2,V2[eu[lang]].mean(1)]).astype(np.float32); Vo=np.concatenate([Vo,Vo[eu[lang]].mean(1)]).astype(np.float32); T=[]
            for (p0,p1,p2),q in zip(F2,ei):
                h=[m[q[0]],m[q[1]],m[q[2]]]; P_=[p0,p1,p2]; z=sum(y>=0 for y in h)
                if z==0: T.append(P_)
                elif z==3: T+=[[p0,h[0],h[2]],[h[0],p1,h[1]],[h[2],h[1],p2],[h[0],h[1],h[2]]]
                else:
                    r=next(r for r in range(3) if h[r]>=0 and (z==1 or h[(r+1)%3]>=0)); A_,B_,C_=P_[r],P_[(r+1)%3],P_[(r+2)%3]; u=h[r]
                    if z==1: T+=[[A_,u,C_],[u,B_,C_]]
                    else: w_=h[(r+1)%3]; T+=[[u,B_,w_],[A_,u,w_],[A_,w_,C_]]
            F2=np.array(T)
    N=np.zeros_like(V2); fn=np.cross(V2[F2[:,1]]-V2[F2[:,0]],V2[F2[:,2]]-V2[F2[:,0]]); [np.add.at(N,F2[:,q],fn) for q in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
    d,q=cKDTree(R).query(Vo,k=6); gw=1/(d+3e-4); gw/=gw.sum(1,keepdims=True); W26=np.zeros((len(R),26)); [np.add.at(W26,(np.arange(len(R)),j[:,e]),w[:,e]) for e in range(4)]
    w2=(W26[q]*gw[:,:,None]).sum(1); w2[:,5]+=w2[:,:5].sum(1); w2[:,:5]=0; xx=(V2-H0)@((H0-np.array(H['E0']))/np.linalg.norm(H0-np.array(H['E0']))); t=np.clip((-.004-xx)/.014,0,1)*(1 if rand else 0); w2*=(1-t)[:,None]; w2[:,5]+=t; ix=np.argsort(-w2,axis=1)[:,:3]; ww=np.take_along_axis(w2,ix,1); ww/=ww.sum(1,keepdims=True)
    im=np.asarray(Image.open(W+'/quelle/ich/'+bild).convert('RGB').resize((512,512),Image.LANCZOS))/255.; c=lin(im)[(np.clip(uv[g][:,1],0,.999)*512).astype(int),(np.clip(uv[g][:,0],0,.999)*512).astype(int)]; c=(c[q]*gw[:,:,None]).sum(1); a=(ao[g][q]*gw).sum(1)
    med=np.median(c,0); e=np.sort(np.concatenate([F2[:,[0,1]],F2[:,[1,2]],F2[:,[2,0]]]),1); eu,ec=np.unique(e,axis=0,return_counts=True); print(n,len(V2),len(F2),'Randkanten',(ec==1).sum(),'Farbe',med.round(4),'max',(c/med).max(0).round(1),'AO',a.min().round(2),np.median(a).round(2)); med=med if not rand else np.median(c.mean(1)); c=c if not rand else np.clip(c.mean(1,keepdims=True),0,1.35*med)*np.array([[1,1.0,1.02]]); c=np.clip(grund*c/med*(1-ka+ka*a)[:,None],lo,1)
    if not rand:   # Haut unter dem Handschuhsaum 1,3 mm einziehen, sonst schaut sie an gebeugten Fingern durch
        d=cKDTree(GH[0]).query(V2)[0]; V2=V2-N*(.0013*np.clip((.006-d)/.004,0,1))[:,None]
    else: GH[0]=V2.copy()
    return V2-H0,N,ix,ww,c,F2
q16=lambda x:np.round(np.asarray(x)*32767).astype('<i2')
teile=[];off=0
def leg(a):
    global off; x=a.tobytes(); x+=b'\0'*(-len(x)%4); o=off; teile.append(x); off+=len(x); return [o,int(a.size)]
K={'n':{},'g':{},'p':{}}; PS=.25/32767
for nm,arg in (('G',('kurz',(0,),nG,'ich_hs_kurz.jpg',.80,.42,True,.35)),('S',('haut',(4,),nF,'ich_haut.jpg',.90,.5,False,.30))):
    V,N,ix,w,c,F=netz(*arg); assert np.abs(V).max()<.25,np.abs(V).max(); wq=np.floor(w*255+.5).astype(int); wq[:,0]+=255-wq.sum(1)
    K['n'][nm]=dict(n=len(V),p=leg(np.round(V/PS).astype('<i2')),nor=leg(np.round(N*127).astype('i1')),j=leg(ix.astype('u1')),w=leg(wq.clip(0,255).astype('u1')),c=leg(np.round(c*255).astype('u1')),i=leg(F[np.argsort(F.min(1),kind='stable')].astype('<u2').ravel()))
for t,g in H['griff'].items(): K['g'][t]={n:dict(p=v['p'],q=leg(q16([v['q']]+v['f']))) for n,v in g.items()}
for n in ('locker','offen'): K['p'][n]=leg(q16(H['pose'][n]))
K['J']=[[round(float(x),5) for x in np.array(j)-H0] for j in H['J'][7:]]; ax=H0-np.array(H['E0']); K['ax']=(ax/np.linalg.norm(ax)).round(5).tolist()
j=json.dumps(K,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); B=struct.pack('<I',len(j))+j+b''.join(teile); t=base64.b64encode(B).decode(); print('Kopf',len(j),'gesamt',len(B),'Text',len(t)); open('/tmp/arm/hnd/hand.b64','w').write(t)
if 'js' in sys.argv:
    f=W+'/quelle/gpu/src.html'; s=open(f,encoding='utf8').read(); s,n=re.subn(r"(const HND=\{ D:')[^']*'",lambda m:m[1]+t+"'",s); assert n==1; open(f,'w',encoding='utf8').write(s); print('src.html ersetzt')
