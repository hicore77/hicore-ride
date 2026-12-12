"""Prüfbild der Ring-Gebäude ohne GPU: rendert die Dreiecke aus dem RB-Block in gpu/src.html (über node) mit einem einfachen Z-Puffer.
Aufruf: python3 werkzeuge/ringbau_bild.py NAME ziel.png [azimut_grad] [hoehe_grad] [abstand]"""
import json,subprocess,sys,math
import numpy as np
from PIL import Image
name=sys.argv[1]; out=sys.argv[2]; az=float(sys.argv[3]) if len(sys.argv)>3 else 30; el=float(sys.argv[4]) if len(sys.argv)>4 else 12; dist=float(sys.argv[5]) if len(sys.argv)>5 else 0
js="globalThis.window=globalThis.window||{}; const s=require('fs').readFileSync('gpu/src.html','utf8'); const b=s.slice(s.indexOf('/*RB-BEGIN*/'), s.indexOf('/*RB-END*/')); const RB_GEO=new Function(b+'; return RB_GEO;')(); const O=RB_GEO(()=>0, process.argv[1]); console.log(JSON.stringify(O.map(F=>({n:F.name,w:F.w,g:F.g,s:F.s2,s3:F.s3}))));"
O=json.loads(subprocess.check_output(['node','-e',js,name]))
P=[];N=[];C=[]
for F in O:
    for k,gl in (('w',0),('g',1),('s',2)):
        B=F[k]; p=np.array(B['p'],float).reshape(-1,3)
        if not len(p): continue
        P.append(p); N.append(np.array(B['n'],float).reshape(-1,3))
        C.append(np.array(B['c'],float).reshape(-1,3) if k!='s' else np.tile([0.35,0.35,0.35],(len(p),1)))
P=np.concatenate(P);N=np.concatenate(N);C=np.concatenate(C)
ctr=(P.min(0)+P.max(0))/2; ctr[1]=P[:,1].min()+ (P[:,1].max()-P[:,1].min())*0.35
import os
if os.environ.get('TGT'): tx,tz=map(float,os.environ['TGT'].split(',')); ctr[0]=tx; ctr[2]=tz
R=dist or np.linalg.norm(P.max(0)-P.min(0))*1.15
a=math.radians(az); e=math.radians(el)
eye=ctr+R*np.array([math.cos(e)*math.sin(a), math.sin(e), math.cos(e)*math.cos(a)])
f=ctr-eye; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f)
Wd,Ht=1400,900; fov=math.radians(50); fl=(Ht/2)/math.tan(fov/2)
V=P-eye; x=V@r; y=V@u; z=V@f
sx=Wd/2+fl*x/np.maximum(z,0.1); sy=Ht/2-fl*y/np.maximum(z,0.1)
L=np.array([0.45,0.8,0.35]); L/=np.linalg.norm(L)
sh=0.42+0.58*np.clip(N@L,0,1)
lin2s=lambda c: np.clip(c,0,1)**(1/2.2)
col=lin2s(C*sh[:,None])
img=np.zeros((Ht,Wd,3)); img[:]=np.linspace([0.62,0.75,0.9],[0.85,0.9,0.95],Ht)[:,None,:]
gy=int(Ht/2); zb=np.full((Ht,Wd),1e9)
T=len(P)//3
for t in range(T):
    i=3*t; zs=z[i:i+3]
    if zs.min()<0.5: continue
    xs=sx[i:i+3]; ys=sy[i:i+3]
    x0=max(int(xs.min()),0); x1=min(int(xs.max())+1,Wd); y0=max(int(ys.min()),0); y1=min(int(ys.max())+1,Ht)
    if x0>=x1 or y0>=y1: continue
    X,Y=np.meshgrid(np.arange(x0,x1)+0.5,np.arange(y0,y1)+0.5)
    d=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
    if abs(d)<1e-9: continue
    w0=((ys[1]-ys[2])*(X-xs[2])+(xs[2]-xs[1])*(Y-ys[2]))/d; w1=((ys[2]-ys[0])*(X-xs[2])+(xs[0]-xs[2])*(Y-ys[2]))/d; w2=1-w0-w1
    m=(w0>=0)&(w1>=0)&(w2>=0)
    if not m.any(): continue
    zz=1/(w0/zs[0]+w1/zs[1]+w2/zs[2])
    sub=zb[y0:y1,x0:x1]; m&=zz<sub
    sub[m]=zz[m]; img[y0:y1,x0:x1][m]=col[i:i+3].mean(0)
Image.fromarray((img*255).astype(np.uint8)).save(out); print('tri',T)
