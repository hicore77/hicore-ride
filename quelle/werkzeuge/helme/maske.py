import numpy as np, base64
f=np.load('fig.npz'); P,I=f['P'],f['I']; k=np.load('kopf.npz'); H,C=k['H'],k['C']
T=P[I]; c=np.array([0,1.68,-.02])
R=np.array([[-.16,1.727],[-.135,1.727],[-.11,1.713],[-.08,1.693],[-.045,1.67],[-.03,1.667],[-.01,1.675],[.02,1.685],[.06,1.697],[.115,1.70]])
rim=lambda z:np.interp(z,R[:,0],R[:,1])
D=C-c; r=np.linalg.norm(D,axis=1); el=np.degrees(np.arcsin(D[:,1]/r)); az=np.degrees(np.arctan2(D[:,0],D[:,2]))
E=np.arange(-20,91,10); A=np.arange(-180,181,20); S=np.zeros((len(E),len(A)))
ok=C[:,1]>1.63
for i,e in enumerate(E):
    for j,a in enumerate(A):
        w=np.maximum(np.cos(np.radians(e)),.15); q=ok&(abs(el-e)<8)&(abs((az-a+180)%360-180)*w<10); S[i,j]=np.percentile(r[q],4) if q.sum()>4 else np.nan
S=(S+S[:,::-1])/2; print((S*1000).round())
from scipy.interpolate import RegularGridInterpolator as RG
from scipy.ndimage import gaussian_filter
S0=np.where(np.isnan(S),np.nanmean(S),S); np.save('schaedel.npy',S0); g=RG((E,A),S0,bounds_error=False,fill_value=None); sk=g(np.stack([el,az],1))
weg=(H&(C[:,1]>1.6)&(abs(C[:,0])<.11))|((C[:,1]>rim(C[:,2])+.004)&(r>sk+.005)&(C[:,1]>1.66)&(abs(C[:,0])<.11))
print('weg',weg.sum(),'H',H.sum()); np.save('weg.npy',weg)
open('weg.b64','w').write(base64.b64encode(np.packbits(weg).tobytes()).decode())
