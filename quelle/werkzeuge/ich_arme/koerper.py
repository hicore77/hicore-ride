from pack import *
m,a=lies(A+'base.pack'); t,ta=lies(A+'targets.pack')
P0=a['positions'].reshape(-1,3).astype(float)
def ziel(n):
    o,c,s=t['targets'][n]; i=np.cumsum(ta['idx'][o:o+c].astype(np.int64))
    q=lambda x:np.cumsum((ta[x+'lo'][o:o+c].astype(np.uint16)|(ta[x+'hi'][o:o+c].astype(np.uint16)<<8)).astype(np.int64)).astype(np.uint16).astype(np.int16).astype(float)*s
    return i,np.stack([q('x'),q('y'),q('z')],1)
def koerper(L):
    V=P0.copy()
    for n,w in L: i,d=ziel(n); V[i]+=d*w
    return V
fv=a['faceVerts'].reshape(-1,4).astype(int); fu=a['faceUVs'].reshape(-1,4).astype(int); uv=a['uvs'].reshape(-1,2)
def joint(V,n): return V[m['joints'][n]].mean(0)
BN=[b['name'] for b in m['bones']]
