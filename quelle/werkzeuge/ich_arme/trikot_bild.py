"""Trikotbilder der Figur auf Ärmel (Winkel × Länge) und Rumpf (Winkel × Höhe) abwickeln; links und rechts getrennt. 512×512: x 0..256 links, 256..512 rechts; y 0..220 Ärmel, 220..512 Rumpf"""
import sys; sys.path.insert(0,'/tmp/arm')
from glb import *; import io; from PIL import Image; from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, median_filter as mf
Q='/home/user/hicore-ride/quelle/'; J,B,acc=lade(Q+'rider.glb'); p=J['meshes'][0]['primitives'][0]; V=acc(p['attributes']['POSITION']).astype(float); U=acc(p['attributes']['TEXCOORD_0']).astype(float); F=acc(p['indices']).reshape(-1,3).astype(int); JI=acc(p['attributes']['JOINTS_0']); WE=acc(p['attributes']['WEIGHTS_0']); sk=J['skins'][0]; IB=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); nm=[J['nodes'][j]['name'] for j in sk['joints']]; P={n:np.linalg.inv(M)[:3,3] for n,M in zip(nm,IB)}
no=lambda v:v/np.linalg.norm(v)
def gew(n): i=nm.index(n); return (WE*(JI==i)).sum(1)
def winkel(V,S,E,H):
    d1=no(E-S); d2=no(H-E); L1=np.linalg.norm(E-S); L2=np.linalg.norm(H-E); a=(V-S)@d1/L1; b=(V-E)@d2/L2; s=np.where((V-E)@no(d1+d2)<0,np.minimum(a,1),1+np.maximum(b,0)); C=np.where(s[:,None]<1,S+d1*(s*L1)[:,None],E+d2*((s-1)*L2)[:,None]); d=np.where(s[:,None]<1,d1,d2); r=V-C; r=r-d*(r*d).sum(1)[:,None]; up=np.array([0,1.,0]); y=up-d*(d@up)[:,None]; y/=np.linalg.norm(y,axis=1)[:,None]; x=np.cross(y,d); return np.arctan2((r*x).sum(1),(r*y).sum(1)),s
R2=lambda a:a
def raster(P,A,w,h):
    I=np.zeros((h,w,A.shape[2]),np.float32); Z=np.full((h,w),-1e9); 
    for t,a in zip(P,A):
        x0,y0=np.maximum(np.floor(t.min(0)-1).astype(int),0); x1,y1=np.ceil(t.max(0)+1).astype(int); x1=min(x1,w); y1=min(y1,h)
        if x1<=x0 or y1<=y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
        if abs(d)<1e-9: continue
        w1=((gx-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(gy-t[0,1]))/d; w2=((t[1,0]-t[0,0])*(gy-t[0,1])-(gx-t[0,0])*(t[1,1]-t[0,1]))/d; w0=1-w1-w2; e=-.01; q=(w0>e)&(w1>e)&(w2>e); v=w0[...,None]*a[0]+w1[...,None]*a[1]+w2[...,None]*a[2]; q&=v[...,-1]>Z[y0:y1,x0:x1]; I[y0:y1,x0:x1][q]=v[q]; Z[y0:y1,x0:x1][q]=v[...,-1][q]
    return I,Z>-1e8
AS0,AS1=-.12,.70; RY0,RY1=1.02,1.47   # Rumpf: Höhe Hüfte..Kragen (Figur)
RC=np.array([0,0,-.05])
def karte(side):
    s_=1 if side=='Left' else -1; K=[P[side+n] for n in ('Arm','ForeArm','Hand')]; mir=np.array([s_,1,1.]); Vm=V*mir; Km=[k*mir for k in K]; wa=gew(side+'Arm')+gew(side+'ForeArm')+gew(side+'Hand'); a,s=winkel(Vm,*Km); r=np.linalg.norm(Vm-Km[0],axis=1)
    m=(wa>.35)[F].all(1)&(s<1.15)[F].all(1); T=F[m]; A=a[T]; A=A[:,:1]+(A-A[:,:1]+np.pi)%(2*np.pi)-np.pi; X=[];At=[]
    for o in (-1,0,1): X.append(np.stack([((A+o*2*np.pi)/(2*np.pi)+.5)*256,(s[T]-AS0)/(AS1-AS0)*220],-1)); At.append(np.concatenate([U[T],np.zeros((len(T),3,1))],2))
    I1,M1=raster(np.concatenate(X),np.concatenate(At),256,220)
    wr=gew('Spine')+gew('Spine01')+gew('Spine02')+gew('Hips')+gew(side+'Shoulder')+gew('neck')*.8; ph=np.arctan2(Vm[:,0],Vm[:,2]-RC[2]); rad=np.hypot(Vm[:,0],Vm[:,2]-RC[2]); y=Vm[:,1]; m=(wr>.45)[F].all(1)&(wa<.4)[F].all(1)&(Vm[:,0]>-.03)[F].all(1)&(np.abs(ph)<3.3)[F].all(1)&(y>RY0-.04)[F].all(1)&(y<RY1+.03)[F].all(1); T=F[m]; q=ph[T]; q=q[:,:1]+(q-q[:,:1]+np.pi)%(2*np.pi)-np.pi
    I2,M2=raster(np.stack([q/np.pi*256,(RY1-y[T])/(RY1-RY0)*292],-1),np.concatenate([U[T],rad[T][...,None]],2),256,292)
    I=np.concatenate([I1,I2]); M=np.concatenate([M1,M2]); 
    for a,b in ((0,220),(220,512)): i=edt(~M[a:b],return_distances=False,return_indices=True); I[a:b]=I[a:b][i[0],i[1]]
    return I,M
KL,KR=karte('Left'),karte('Right'); UV=np.concatenate([KL[0],KR[0]],1)[...,:2]; print('gefüllt',KL[1].mean(),KR[1].mean())
def bild(src):
    from scipy.ndimage import map_coordinates as mc
    A=np.asarray(src.convert('RGB')).astype(np.float32); h,w=A.shape[:2]; B=np.stack([mc(A[...,k],[UV[...,1]*h-.5,UV[...,0]*w-.5],order=1,mode='nearest') for k in range(3)],-1); return ent(B).clip(0,255).astype(np.uint8)
def ent(B):
    m=np.stack([mf(B[...,k],5) for k in range(3)],-1); q=np.abs(B-m).max(-1)>38; q&=~(gf(q.astype(float),2.5)>.30); B[q]=m[q]; return B
if __name__=='__main__':
    import os; os.makedirs('/tmp/arm/tr',exist_ok=True); S={'std':Q+'rtex/base2.jpg',**{n:Q+f'jer/tex_{n}.jpg' for n in 'berg eyb lausche navy patch petz sand sprint'.split()}}; W=Image.new('RGB',(512*5,1024))
    for i,(n,f) in enumerate(S.items()): b=Image.fromarray(bild(Image.open(f))); b.save(f'/tmp/arm/tr/{n}.png'); W.paste(b,((i%5)*512,i//5*512))
    W.resize((1600,640)).save('/tmp/arm/tr.jpg')
