import bpy,pickle,numpy as np,time
from mathutils.bvhtree import BVHTree
from mathutils import Vector
O=pickle.load(open('/tmp/arm/netze.pkl','rb')); C=pickle.load(open('/tmp/arm/cockpit.pkl','rb'))['road']
def teil(k): d=O[k]; return d['X'],d['F']
def baum(ks):
    V=[];F=[];n=0
    for k in ks:
        for sp in (1,-1): X,f=teil(k); V.append(X*[sp,1,1]); F.append((f if sp>0 else f[:,::-1])+n); n+=len(X)
    for k in ('tape','rub','hart'):
        for sp in (1,-1): V.append(C[k]['V']*[sp,1,1]); F.append((C[k]['F'] if sp>0 else C[k]['F'][:,::-1])+n); n+=len(C[k]['V'])
    V=np.concatenate(V); F=np.concatenate(F); return BVHTree.FromPolygons(V.tolist(),F.tolist())
r=np.random.default_rng(1); u=(np.arange(40)+.5)/40; ph=np.arange(40)*2.39996; D=np.stack([np.sqrt(u)*np.cos(ph),np.sqrt(u)*np.sin(ph),np.sqrt(1-u)],1)
A={}
for k,occ in (('haut',('haut','trikot')),('kurz',('haut','kurz','trikot')),('lang',('lang','jacke')),('armling',('haut','trikot')),('trikot',('trikot','haut')),('jacke',('jacke','haut'))):
    t=time.time(); T=baum(occ); d=O[k]; ao=np.zeros(len(d['X']))
    for i,(x,n) in enumerate(zip(d['X'],d['N'])):
        a=np.array([0,1.,0]) if abs(n[1])<.9 else np.array([1.,0,0]); tx=np.cross(n,a); tx/=np.linalg.norm(tx); ty=np.cross(n,tx); s=0; o=Vector(x+n*.0012)
        for w in D:
            v=tx*w[0]+ty*w[1]+n*w[2]; h=T.ray_cast(o,Vector(v),.22); 
            if h[0] is None: s+=1
            else: s+=min(1,h[3]/.22)*.8
        ao[i]=s/len(D)
    A[k]=ao; print('AO',k,round(time.time()-t,1),ao.min().round(2),ao.mean().round(2))
pickle.dump(A,open('/tmp/arm/ao.pkl','wb'))
