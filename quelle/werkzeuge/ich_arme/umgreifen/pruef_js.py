from weg import *
from collections import defaultdict
E=defaultdict(list)
for t in ('road','gravel','mtb'):
    for z in open(f'/tmp/arm/dump_{t}.txt'):
        T,n,bk,v=json.loads(z); v=np.array(v); l,b=tiefe(T,v[:3],qn(v[3:7]),qn(v[7:].reshape(-1,4)),ZUG[T]*bk if bk in (0,1) else ZUG[T]*bk); a=n.split(' '); k=(T,' '.join(a[:-1])); E[k].append((float(a[-1]),l.max(),FG[l.argmax()],b.max(),FG[b.argmax()]))
for k,r in E.items(): r=np.array(r); i,j=r[:,1].argmax(),r[:,3].argmax(); print(*k,'Hebel %.1f (F%d bei %.2f)'%(r[i,1],r[i,2],r[i,0]),'Lenker %.1f (F%d bei %.2f)'%(r[j,3],r[j,4],r[j,0]),np.maximum(r[:,1],r[:,3]).round(0).astype(int).tolist())
