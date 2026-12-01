"""0.55.0 Prüfbild der Kachel-Häuser ohne GPU (Straßenbild): rendert die mit tests/tsbild.js exportierten Dreiecke samt Hausatlas/Dachtexturen mit Z-Puffer.
Aufruf: python3 werkzeuge/strassenbild_bild.py export.json bild.png KAMERA [breite]   (KAMERA aus tsbild.js: d16 d30 tong d46 d52 d88 aw83 oder 'x,y,z,tx,ty,tz')"""
import json,sys,math,base64,io
import numpy as np
from PIL import Image
D=json.load(open(sys.argv[1])); out=sys.argv[2]; cam=sys.argv[3]; Wd=int(sys.argv[4]) if len(sys.argv)>4 else 1100; Ht=int(Wd*0.62)
c=D['cams'][cam] if cam in D['cams'] else [float(v) for v in cam.split(',')]
eye=np.array(c[:3]); tgt=np.array(c[3:])
f=tgt-eye; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f)
fov=math.radians(62); fl=(Ht/2)/math.tan(fov/2)
TX={k:np.asarray(Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).convert('RGB'),float)/255 for k,v in D['tex'].items()}
img=np.zeros((Ht,Wd,3)); img[:]=np.linspace([0.55,0.68,0.85],[0.86,0.9,0.94],Ht)[:,None,:]
zb=np.full((Ht,Wd),1e9)
# Boden
gy=eye[1]-1.7
L=np.array([0.45,0.8,0.35]); L/=np.linalg.norm(L)
lin2s=lambda x: np.clip(x,0,1)**(1/2.2)
for k,G in D['geo'].items():
    P=np.array(G['p'],float).reshape(-1,3); C=np.array(G['c'],float).reshape(-1,3); U=np.array(G['u'],float).reshape(-1,2)
    if not len(P): continue
    V=P-eye; x=V@r; y=V@u; z=V@f; sx=Wd/2+fl*x/np.maximum(z,0.1); sy=Ht/2-fl*y/np.maximum(z,0.1)
    tex=TX.get(k); th,tw=(tex.shape[:2] if tex is not None else (1,1)); rep=k in('roof','roofS')
    for t in range(len(P)//3):
        i=3*t; zs=z[i:i+3]
        if zs.min()<0.6 or zs.max()>900: continue
        xs=sx[i:i+3]; ys=sy[i:i+3]
        x0=max(int(xs.min()),0); x1=min(int(xs.max())+1,Wd); y0=max(int(ys.min()),0); y1=min(int(ys.max())+1,Ht)
        if x0>=x1 or y0>=y1: continue
        d=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1)+0.5,np.arange(y0,y1)+0.5)
        w0=((ys[1]-ys[2])*(X-xs[2])+(xs[2]-xs[1])*(Y-ys[2]))/d; w1=((ys[2]-ys[0])*(X-xs[2])+(xs[0]-xs[2])*(Y-ys[2]))/d; w2=1-w0-w1
        m=(w0>=0)&(w1>=0)&(w2>=0)
        if not m.any(): continue
        iz=w0/zs[0]+w1/zs[1]+w2/zs[2]; zz=1/iz
        sub=zb[y0:y1,x0:x1]; m&=zz<sub
        if not m.any(): continue
        sub[m]=zz[m]
        n=np.cross(P[i+1]-P[i],P[i+2]-P[i]); nl=np.linalg.norm(n)
        sh=0.5+0.5*abs(n@L)/nl if nl>0 else 0.7
        col=C[i:i+3].mean(0)*sh
        if tex is not None:
            uu=(w0*U[i,0]/zs[0]+w1*U[i+1,0]/zs[1]+w2*U[i+2,0]/zs[2])*zz; vv=(w0*U[i,1]/zs[0]+w1*U[i+1,1]/zs[1]+w2*U[i+2,1]/zs[2])*zz
            if rep: uu=uu%1; vv=vv%1
            px=np.clip((uu*tw).astype(int),0,tw-1); py=np.clip(((1-vv)*th).astype(int),0,th-1)
            img[y0:y1,x0:x1][m]=lin2s(tex[py[m],px[m]]**2.2*1.15*col)
        else: img[y0:y1,x0:x1][m]=lin2s(col*0.8)
Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).save(out); print('ok',out)
