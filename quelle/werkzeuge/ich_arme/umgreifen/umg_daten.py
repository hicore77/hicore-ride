"""schreibt die Tabelle UMG.D (Wege der Hand) nach /tmp/arm/umg.json"""
from loslassen import *
from weg_ganz import AXB,CB
F=pickle.load(open('weg_fertig.pkl','rb')); LO=pickle.load(open('loslassen.pkl','rb')); HU=pickle.load(open('hub.pkl','rb')); r=lambda a,k,n=None:[int(round(float(v)*k)) for v in np.ravel(a)]
D={'ax':[[round(float(v),4) for v in a] for a in (HN,AXD,AX[2],AX[3],AX[4],AX[5])]}
N=['tops','hoods','drops','bogen']
for t in ('road','gravel','mtb'):
    d=dict(w=[r(F[(t,2)][0],10),r(F[(t,3)][0],10)],los={n:r(LO[(t,n)],100) for (tt,n) in LO if tt==t})
    if t!='mtb':
        d['neu']={n:r(np.r_[G[t][n]['p'],G[t][n]['q'],G[t][n]['f'].ravel()],10000) for n in ('bereit','bremse')}
        d['hub']={}
        for i in range(4):
            for j in range(i+1,4):
                a,b=N[i],N[j]; v=HU.get((t,a,b)); v=HU[(t,b,a)] if v is None else v; d['hub'][f'{i}{j}']=r(v,1000)
        d['hubb']={i:r(HU[(t,N[i],'bereit')],1000) for i in (0,2,3)}
    if t!='mtb': d['sch']={k[2]:r(X,100) for k,X in pickle.load(open('schalt_weg.pkl','rb')).items() if k[0]==t}   # Finger an die Schaltwippe (schalt_weg.py)
    D[t]=d
s=json.dumps(D,separators=(',',':')); open('/tmp/arm/umg.json','w').write(s); print(len(s))
