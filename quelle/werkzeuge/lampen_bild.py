#!/usr/bin/env python3
"""0.82.0 Prüfbild Lampen/Blinker je Fahrzeugmodell ohne GPU: Ansicht vorn/hinten mit 10-cm-Raster, Scheinwerfer gelb, Rücklicht rot, Blinker links orange, rechts gold.
Eingabe: JSON von tests/tlampen_snip.js. Aufruf: python3 lampen_bild.py bild.png /tmp/sess/out/k00.json [k01.json ...]"""
import json,base64,io,sys,math,numpy as np
from PIL import Image,ImageDraw

def f32(s): return np.frombuffer(base64.b64decode(s),dtype=np.float32)
def load(fn):
    d=json.load(open(fn)); tris=[];cols=[]
    imgs=[]
    for m in d['mats']:
        if m['img']:
            im=Image.open(io.BytesIO(base64.b64decode(m['img'].split(',')[1]))).convert('RGB'); imgs.append(np.asarray(im).astype(np.float32)/255)
        else: imgs.append(None)
    for me in d['meshes']:
        P=f32(me['P']).reshape(-1,3,3); n=len(P)
        mt=d['mats'][me['mat']]; base=np.array([(mt['c']>>16)&255,(mt['c']>>8)&255,mt['c']&255])/255.0
        C=np.tile(base,(n,1))
        if me['uv'] and imgs[me['mat']] is not None:
            uv=f32(me['uv']).reshape(-1,3,2).mean(1); im=imgs[me['mat']]; u=np.mod(uv[:,0],1); w=np.mod(uv[:,1],1)
            if mt['fy']: w=1-w
            X=np.clip((u*511).astype(int),0,511); Y=np.clip((w*511).astype(int),0,511); C=C*im[Y,X]
        if me['col'] is not None and mt['vc']:
            C=C*f32(me['col']).reshape(-1,3,3).mean(1)
        tris.append(P); cols.append(C)
    return d,np.concatenate(tris),np.concatenate(cols)
def ptri(p,T):
    # distance point p to triangles T (n,3,3)
    a,b,c=T[:,0],T[:,1],T[:,2]; ab=b-a; ac=c-a; ap=p-a
    d1=(ab*ap).sum(1); d2=(ac*ap).sum(1)
    # project onto plane then clamp via barycentric approx: sample-based fallback
    n=np.cross(ab,ac); nn=np.linalg.norm(n,axis=1)+1e-12; n=n/nn[:,None]
    dist_plane=(ap*n).sum(1); q=p-dist_plane[:,None]*n
    v0=ab; v1=ac; v2=q-a
    d00=(v0*v0).sum(1); d01=(v0*v1).sum(1); d11=(v1*v1).sum(1); d20=(v2*v0).sum(1); d21=(v2*v1).sum(1)
    den=d00*d11-d01*d01+1e-12; v=(d11*d20-d01*d21)/den; w=(d00*d21-d01*d20)/den; u=1-v-w
    inside=(u>=0)&(v>=0)&(w>=0)
    res=np.where(inside,np.abs(dist_plane),1e9)
    # edges
    def seg(x,y):
        xy=y-x; t=np.clip(((p-x)*xy).sum(1)/((xy*xy).sum(1)+1e-12),0,1); r=x+t[:,None]*xy; return np.linalg.norm(p-r,axis=1)
    return np.minimum(res,np.minimum(seg(a,b),np.minimum(seg(b,c),seg(c,a)))).min()

def zv(d,T,C,name,S=320,marks=()):
    front=-1 if d['rot'] else 1
    s=front if name=='vorn' else -front
    sx=lambda P:P[...,0]*s; sy=lambda P:-P[...,1]; dep=lambda P:P[...,2]*s
    xs=sx(T); ys=sy(T); x0,x1=xs.min()-0.15,xs.max()+0.15; y0,y1=ys.min()-0.1,ys.max()+0.1
    Wp=int((x1-x0)*S); Hp=int((y1-y0)*S); im=Image.new('RGB',(Wp,Hp),(225,230,235)); dr=ImageDraw.Draw(im)
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/= (np.linalg.norm(n,axis=1)[:,None]+1e-12)
    Ld=np.array([0.3,0.8,0.5*s]); Ld/=np.linalg.norm(Ld); sh=0.5+0.5*np.abs(n@Ld)
    for i in np.argsort(dep(T).mean(1)):
        dr.polygon([((xs[i,k]-x0)*S,(ys[i,k]-y0)*S) for k in range(3)],fill=tuple(int(min(255,v*255*sh[i]*1.15)) for v in C[i]))
    for gx in np.arange(math.ceil(x0*20)/20,x1,0.05):
        X=(gx-x0)*S; big=round(gx*20)%2==0
        dr.line([(X,0),(X,Hp)],fill=(0,120,255)) if big else dr.line([(X,Hp-8),(X,Hp)],fill=(0,0,0))
        if big: dr.text((X+1,Hp-12),'%.1f'%abs(gx),fill=(0,0,200))
    for gy in np.arange(math.ceil(y0*20)/20,y1,0.05):
        Y=(gy-y0)*S; big=round(gy*20)%2==0
        dr.line([(0,Y),(Wp,Y)],fill=(0,120,255)) if big else dr.line([(0,Y),(8,Y)],fill=(0,0,0))
        if big: dr.text((2,Y+1),'%.1f'%(-gy),fill=(0,0,200))
    for p,col in marks:
        P=np.array(p)
        if dep(P)<0: continue
        x=(sx(P)-x0)*S; y=(sy(P)-y0)*S; dr.ellipse([x-6,y-6,x+6,y+6],outline=(0,0,0),fill=col,width=2)
    dr.text((Wp//2-30,2),d['m']+' '+name,fill=(0,0,0))
    return im

def one(fn,S=170):
    d,T,C=load(fn); L=d['L']; mk=[(p,(255,255,90)) for p in L['head']]+[(p,(255,0,0)) for p in L['tail']]+[(p,(255,120,0)) for p in L['blL']]+[(p,(255,200,0)) for p in L['blR']]
    if L.get('tailTri'):
        Q=f32(L['tailTri']).reshape(-1,3); 
        for side in (-1,1):
            P=Q[(Q[:,0]*side)>0.15]
            if len(P): mk.append((list(P.mean(0)),(200,0,80)))
    d2=dict(d); d2['rot']=0
    ims=[zv(d2,T,C,v,S=S,marks=mk) for v in ('vorn','hinten')]
    W=sum(i.width for i in ims)+6; H=max(i.height for i in ims); cv=Image.new('RGB',(W,H),(255,255,255)); x=0
    for i in ims: cv.paste(i,(x,0)); x+=i.width+6
    return cv
ims=[one(f) for f in sys.argv[2:]]
W=max(i.width for i in ims); H=sum(i.height for i in ims); cv=Image.new('RGB',(W,H),(255,255,255)); y=0
for i in ims: cv.paste(i,(0,y)); y+=i.height
cv.save(sys.argv[1])
