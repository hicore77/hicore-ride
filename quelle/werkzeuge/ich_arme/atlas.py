"""Haut- und Handschuhbilder: neuer Atlas (Arm zylindrisch abgewickelt, Hand wie im Grundkörper), Relief aus Höhenkarte"""
from haltung import *; from netz import *; from PIL import Image; from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, distance_transform_edt as edt
AT=1024; AW=.375            # Arm: u 0..AW, Hand: Quadrat AW..1 × 0..(1-AW)
HU0=np.array([.5655,.0065]); HUS=.2000
def hand_uv(U): return AW+.004+(U-HU0)/HUS*(1-AW-.008)*np.array([1,1])+np.array([0,-AW])
def arm_rahmen():
    d1=no(E0-S0); d2=no(H0-E0); return d1,d2
from stoff_ein import armlage,bereich,fein
def arm_winkel(V):
    """Winkel um die Armachse, 0 = Naht an der Unterseite/Beuge innen"""
    d1,d2=arm_rahmen(); s=armlage(V); up=np.array([0,1.,0]); f=np.clip((s-.85)/.3,0,1)[:,None]; d=d1*(1-f)+d2*f; d/=np.linalg.norm(d,axis=1)[:,None]; C=np.where(s[:,None]<1,S0+d1*(s*LU)[:,None],E0+d2*((s-1)*LF)[:,None]); r=V-C; r-=d*(r*d).sum(1)[:,None]
    y=up-d*(d@up)[:,None]; y/=np.linalg.norm(y,axis=1)[:,None]; x=np.cross(y,d); return np.arctan2((r*x).sum(1),(r*y).sum(1)),s    # 0 = oben, ±pi = unten
SV0,SV1=-.10,2.16
def arm_uv(a,s): return np.stack([ (a/(2*np.pi)+.5)*(AW-.012)+.006, 1-(s-SV0)/(SV1-SV0)],-1)
def raster(P,A,res,FA):
    """Dreiecke P (m,3,2) in 0..1 (v nach oben), Attribute A (m,3,k) -> Bild (res,res,k), Maske"""
    I=np.zeros((res,res,A.shape[2]),np.float32); M=np.zeros((res,res),bool); X=P*res; X[:,:,1]=res-X[:,:,1]
    for t,a_ in zip(X,A):
        x0,y0=np.floor(t.min(0)-1).astype(int); x1,y1=np.ceil(t.max(0)+1).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,res),min(y1,res)
        if x1<=x0 or y1<=y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
        if abs(d)<1e-9: continue
        w1=((gx-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(gy-t[0,1]))/d; w2=((t[1,0]-t[0,0])*(gy-t[0,1])-(gx-t[0,0])*(t[1,1]-t[0,1]))/d; w0=1-w1-w2; e=-.02; q=(w0>e)&(w1>e)&(w2>e)
        I[y0:y1,x0:x1][q]=(w0[...,None]*a_[0]+w1[...,None]*a_[1]+w2[...,None]*a_[2])[q]; M[y0:y1,x0:x1]|=q
    return I,M
def rand_fuellen(I,M): i=edt(~M,return_distances=False,return_indices=True); return I[i[0],i[1]]
def relief(h,st): gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0); N=np.stack([-gx*st,gy*st,np.ones_like(h)],2); N/=np.linalg.norm(N,axis=2)[...,None]; return ((N*.5+.5)*255+.5).clip(0,255).astype(np.uint8)
def rausch(res,s,seed): r=np.random.default_rng(seed).normal(size=(res,res)); g=gf(r,s,mode='wrap'); return g/g.std()
