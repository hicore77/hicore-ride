from weg import *
from collections import defaultdict
W0=W
def teil2(t):
    T={'Hebel':[], 'Wippe':[], 'Lenker':[]}
    for d in H['rad'][t].values():
        V=A('<i2',d['p']).reshape(-1,4)[:,:3]*(1.8/32767); N=A('i1',d['nor']).reshape(-1,4)[:,:3]/127.; m=A('u1',d['met']).reshape(-1,4)[:,1].astype(int); F=A('<u2',d['idx']).reshape(-1,3).astype(int); a=m[F].min(1); z=m[F].max(1)
        if t=='mtb': M_={'Hebel':(a>110),'Wippe':(a>50)&(a<=110),'Lenker':a<=50}
        else: M_={'Hebel':a>200,'Wippe':(a>50)&(a<=200),'Lenker':a<=50}
        for k,q in M_.items():
            if q.any(): T[k].append(dict(V=V,F=F[q],N=N))
        print(t,sorted(set(m.tolist())))
    return {k:Fest(v) for k,v in T.items() if v}
for t in ('road','gravel','mtb'):
    X_=teil2(t); E=defaultdict(list)
    for z in open(f'/tmp/arm/sch_{t}.txt'):
        T,n,bk,v=json.loads(z); v=np.array(v); X=haut(VB[IX],W[IX],knochen(v[:3],qn(v[3:7]),qn(v[7:].reshape(-1,4)))); a=n.split(' '); E[' '.join(a[:-1])].append((float(a[-1]),{k:(-f(X)[0]*1000) for k,f in X_.items()}))
    for n,r in E.items(): print(t,n,{k:([round(max(0,x[1][k].max())) for x in r],'F%d'%FG[max(r,key=lambda x:x[1][k].max())[1][k].argmax()]) for k in X_},flush=True)
