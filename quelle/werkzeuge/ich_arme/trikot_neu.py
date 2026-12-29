"""Trikotbilder der Figur auf den neuen Schnitt übertragen: jeder Bildpunkt über die Lage am Körper (Arm: Länge und Winkel, Rumpf: Versatz), dazwischen weich gemischt; nächster Punkt der Figurenoberfläche liefert die Farbe"""
from trikot_bild import *
from scipy.spatial import cKDTree
import pickle
O=pickle.load(open('/tmp/arm/netze.pkl','rb'))['trikot']; import importlib; h=importlib.import_module('haltung'); S0,E0,H0,LU,NB=h.S0,h.E0,h.H0,h.LU,h.NB
X=O['uv']*512; A=np.concatenate([O['R'],O['W'][:,2:NB].sum(1)[:,None],O['s'][:,None]],1); F_=O['F'][(O['um'][O['F']]<.5).all(1)]
I,M=raster(X[F_],np.concatenate([A[F_],np.zeros((len(F_),3,1))],2),256,512); 
def fuell(I,M):
    I=I.copy()
    for a,b in ((0,220),(220,512)): i=edt(~M[a:b],return_distances=False,return_indices=True); I[a:b]=I[a:b][i[0],i[1]]
    return I
def dreh(a,b):   # kürzeste Drehung a->b
    from scipy.spatial.transform import Rotation as Ro
    a,b=no(a),no(b); v=np.cross(a,b); s=np.linalg.norm(v); return Ro.from_rotvec(v/s*np.arctan2(s,a@b)).as_matrix() if s>1e-9 else np.eye(3)
r=np.random.default_rng(3); area=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); ob=(V[F][:,:,1].min(1)>.98)&(V[F][:,:,1].max(1)<1.50); GW=[gew(n) for n in ('LeftHand','RightHand','LeftForeArm','RightForeArm','Head')]; ob&=(np.sum(GW,0)[F]<.6).all(1); Fo=F[ob]; ar=area[ob]; t=r.choice(len(Fo),700000,p=ar/ar.sum()); b=r.random((len(t),2)); q=b.sum(1)>1; b[q]=1-b[q]; w=np.c_[1-b.sum(1),b]; PQ=np.einsum('nk,nkj->nj',w,V[Fo[t]]); UQ=np.einsum('nk,nkj->nj',w,U[Fo[t]])
fN=np.cross(V[Fo][:,1]-V[Fo][:,0],V[Fo][:,2]-V[Fo][:,0]); fN/=np.maximum(np.linalg.norm(fN,axis=1),1e-12)[:,None]; Tn=cKDTree(PQ)
out=[]
for side,sg in (('Left',1),('Right',-1)):
    mir=np.array([sg,1,1.]); Sf,Ef=P[side+'Arm']*mir,P[side+'ForeArm']*mir; R0=dreh(E0-S0,Ef-Sf); d0=no(E0-S0); I2=fuell(I,M); p=I2[...,:3].reshape(-1,3); a=np.clip(I2[...,3].reshape(-1),0,1); a=a*a*(3-2*a); v=p-S0; l=v@d0; quer=v-l[:,None]*d0; lf=np.where(l>0,l*(.70/.82)*np.linalg.norm(Ef-Sf)/LU,l); arm_=Sf+(R0@(quer.T)).T+lf[:,None]*no(Ef-Sf); rum=p-np.array([0,S0[1],.042])+np.array([0,Sf[1],RC[2]]); pe=(arm_*a[:,None]+rum*(1-a[:,None]))*mir
    d,i=Tn.query(pe); print(side,'Abstand Mitte',d.mean().round(4),np.quantile(d,.99).round(4)); out.append(UQ[i].reshape(512,256,2))
UVn=np.concatenate(out,1)
def bild(src):
    from scipy.ndimage import map_coordinates as mc
    A=np.asarray(src.convert('RGB')).astype(np.float32); h_,w_=A.shape[:2]; B=np.stack([mc(A[...,k],[UVn[...,1]*h_-.5,UVn[...,0]*w_-.5],order=1,mode='nearest') for k in range(3)],-1); return ent(B).clip(0,255).astype(np.uint8)
S={'std':Q+'rtex/base2.jpg',**{n:Q+f'jer/tex_{n}.jpg' for n in 'berg eyb lausche navy patch petz sand sprint'.split()}}; W_=Image.new('RGB',(2560,1024))
for i,(n,f) in enumerate(S.items()): b=Image.fromarray(bild(Image.open(f))); b.save(f'/tmp/arm/tr/{n}.png'); W_.paste(b,((i%5)*512,i//5*512))
W_.resize((1600,640)).save('/tmp/arm/tr.jpg')
