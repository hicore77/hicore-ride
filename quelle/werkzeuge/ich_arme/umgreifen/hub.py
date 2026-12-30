from umgriff2 import *
PA=[('hoods','tops'),('hoods','drops'),('hoods','bogen'),('tops','bogen'),('tops','drops'),('bogen','drops'),('tops','bereit'),('drops','bereit'),('bogen','bereit')]
def suche(a):
    t,a,b=a; gL,gB=gross(t); J=IX[::3]; V,Wg=VB[J],W[J]; xs=np.linspace(.22,.78,23); S=[]
    for x in xs: p,q,f=quer(t,a,b,x); S.append((sst(.30,.70,x),haut(V,Wg,knochen(p,q,f))))
    r0=[max(tiefe(t,*quer(t,a,b,x))[i].max() for i in (0,1)) for x in (.22,.78)]
    def k(v,det=False):
        m=[]
        for u,X in S: Y=X+v*np.sin(np.pi*u); m.append(max((-gL(Y)).max(),(-gB(Y)).max())*1000)
        m=np.array(m); return m if det else np.maximum(0,m+np.where(np.abs(xs-.5)<.15,4,-2.2)).sum()*1.0
    best=None
    for dx in (0,.02,.04,.06,.08):
        for dy in (-.03,0,.02,.04,.06,.08):
            for dz in (-.06,-.03,0,.03):
                v=np.array([dx,dy,dz]); c=k(v)+np.linalg.norm(v)*100; best=(c,v) if best is None or c<best[0] else best
    c,v=best
    for s in (.01,.005):
        for _ in range(3):
            for d in np.eye(3):
                for z in (s,-s):
                    w=v+d*z; cc=k(w)+np.linalg.norm(w)*100
                    if cc<c: c,v=cc,w
    m=k(v,True); st(t,a,b,'Bogen mm',(v*1000).round(0).tolist(),'max',m.max().round(1),m.round(0).astype(int).tolist()); return v
if __name__=='__main__':
    from multiprocessing import Pool
    J=[(t,)+p for t in ('road','gravel') for p in PA]
    with Pool(4) as P: R=P.map(suche,J,chunksize=1)
    pickle.dump(dict(zip(J,R)),open('hub.pkl','wb'))
