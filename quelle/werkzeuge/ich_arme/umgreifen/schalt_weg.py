"""0.541.0 Weg der Finger vom Griff an die Schaltwippe und zurueck, ohne durch das Hebelblatt zu gehen: vier Stuetzen (u = .25 .5 .75 1) mit Versatz fuer Hand, Zeige-, Mittel- und Ringfinger (gleiche Darstellung wie loslassen.py). python3 schalt_weg.py -> schalt_weg.pkl"""
from loslassen import *
def felder(t):
    p=f'/tmp/arm/_schalt_{t}.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    L=[];B=[]
    for d in H['rad'][t].values():
        V=A('<i2',d['p']).reshape(-1,4)[:,:3]*(1.8/32767); N=A('i1',d['nor']).reshape(-1,4)[:,:3]/127.; m=A('u1',d['met']).reshape(-1,4)[:,1].astype(int); F=A('<u2',d['idx']).reshape(-1,3).astype(int); a=m[F].min(1)
        if (a>200).any(): L.append(dict(V=V,F=F[a>200],N=N))
        if (a<=50).any(): B.append(dict(V=V,F=F[a<=50],N=N))
    R=dict(road=([.10,.68,.48],[.34,.96,.80]),gravel=([.10,.74,.42],[.36,1.02,.76]))[t]; g=[Gitter(Fest(x),*R,h=.002) for x in (L,B)]; pickle.dump(g,open(p,'wb')); return g
KN=np.array([0,.25,.5,.75,1.]); IDX=np.r_[0:6,11:23]   # Hand 6, Finger 2..4 je 4
def voll(x): v=np.zeros(27); v[IDX]=x; return v
def misch(a,b,u): return dict(p=a['p']+(b['p']-a['p'])*u,q=slerp(a['q'],b['q'],u),f=slerp(a['f'],b['f'],u))
def halt(t,b,n,u,d,X):   # u am Hebel, d gedrueckt, X (4,18)
    g=G[t]; M=misch(g[b],g[n+'0'],u); 
    if d>0: M=misch(M,g[n+'1'],d)
    Y=np.vstack([np.zeros(18),X]); return oeffne(M,voll([np.interp(u,KN,Y[:,k]) for k in range(18)]))
def tips(fi): i=IX[FG==fi]; j=BI[f'finger{fi}-3.L']; return np.where(np.isin(IX,i[W[i][:,j]>.75]))[0]
def loese1(a):
    t,b,n=a; gL,gB=felder(t); V,Wg=VB[IX],W[IX]; hx=lambda P:haut(V,Wg,knochen(*P)); O=np.zeros((4,18)); tk=[tips(2)]+([tips(3)] if n[1]=='g' and b=='hoods' else [])   # im Unterlenker drueckt nur der Zeigefinger, der Mittelfinger weicht aus
    zust=[(u,0.) for u in np.linspace(0,1,17)[1:]]+[(1.,.5),(1.,1.)]; ZP={k:[hx(halt(t,b,n,1.,d,O))[i].mean(0) for i in tk] for k,d in enumerate((0,.5,1.))}
    def T(X): return np.maximum(-gL(X),-gB(X))*1000
    X0=T(hx(halt(t,b,n,0,0,O))); ruhe=np.maximum(0,X0)
    def f(x):
        X=x.reshape(4,18)-3; r=[]
        for i,(u,d) in enumerate(zust):
            Q=hx(halt(t,b,n,u,d,X)); r.append(np.maximum(0,np.sort(T(Q)-np.maximum(1.2,ruhe*max(0,1-u/.3)))[-10:])*.7)
            if u==1: r+=[(Q[i_].mean(0)-z)*1000*.5 for i_,z in zip(tk,ZP[int(d*2)])]
        Y=np.vstack([np.zeros(18),X]); r+=[np.diff(Y,axis=0).ravel()*.12,np.diff(Y,2,axis=0).ravel()*.15,(X[:,:3]).ravel()*.4,X[:,3:6].ravel()*.5,X[:,9::4].ravel()*.3,X.ravel()*.06]; return np.concatenate(r)
    m=lambda X:[(round(float(q[0]),1)) for q in [(T(hx(halt(t,b,n,u,d,X))).max(),) for u,d in [(0,0)]+zust]]
    st(t,b,n,'vorher',m(O)); o=least_squares(f,(O+3).ravel(),max_nfev=16,diff_step=2e-3); X=o.x.reshape(4,18)-3
    st(t,b,n,'nachher',m(X),'Kosten',round(o.cost,1),'Hand mm',(X[:,:3]*10).round(1).tolist(),'dreh',(X[:,3:6]*10).round(0).tolist(),'F2',(X[:,6:10]*10).round(0).tolist(),'F3',(X[:,10:14]*10).round(0).tolist()); return X
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(2) as P: P.map(felder,('road','gravel'))
    st('Gitter'); J=[tuple(q.split(':')) for q in ARG[1].split(',')] if len(ARG)>1 else [(t,b,n+k) for t in ('road','gravel') for b,n in (('hoods','s'),('drops','u')) for k in 'gk']
    with Pool(4) as P: R=P.map(loese1,J,chunksize=1)
    E=pickle.load(open('schalt_weg.pkl','rb')) if os.path.exists('schalt_weg.pkl') else {}; E.update(zip(J,R)); pickle.dump(E,open('schalt_weg.pkl','wb')); st('fertig')
