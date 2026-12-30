from weg_ganz import *
def polier(a):
    t,fi,K0=a; n0,n1=('griff','griffr') if t=='mtb' else ('hoods','bereit'); F=Finger(t,fi,G[t][n0],G[t][n1],jed=1); S=SF[t]; X0=F.pose(0,F.q0); X1=F.pose(1,F.q1); t0,t1=(max(0,-F.g[1](X).min()*1000) for X in (X0,X1)); l0,l1=(max(0,-F.g[0](X).min()*1000) for X in (X0,X1)); fein=np.linspace(0,1,81)[1:-1]
    def td(x,v): F.roll=ROLL.get(t,0)*RF(x); F.aus=AUS.get(t,0)*RF(x); X=F.pose(S(x),fq(fi,*v)); return np.maximum(-F.g[0](X)*1000-max(l0*(1-x/.08),l1*(1-(1-x)/.08),0),-F.g[1](X)*1000-(t0+(t1-t0)*S(x)))
    sk=np.array([10,10,10,4.]); lo=np.array([-32,0,0,-16]); hi=np.array([90,105,85,16]); w=lambda x:np.vstack([K0[:1],np.clip(K0[1:-1]+(x.reshape(-1,4)-1)*sk,lo,hi),K0[-1:]]); pos=lambda K,x:np.array([np.interp(x,TK,K[:,j]) for j in range(4)])
    def f(x): K=w(x); return np.concatenate([np.maximum(0,np.sort(td(s,pos(K,s)))[-4:]+.4)*.9 for s in fein]+[np.diff(K/sk,axis=0).ravel()*.2,np.diff(K/sk,2,axis=0).ravel()*.35,(x-1)*.1])
    o=least_squares(f,np.ones(28),max_nfev=25,diff_step=1e-2); K=w(o.x); m=np.array([td(s,pos(K,s)).max() for s in fein]); st(t,fi,'über Ruhe max',m.max().round(2),'bei',fein[m.argmax()].round(3),K.round(1).tolist()); return K,m.max()
if __name__=='__main__':
    from multiprocessing import Pool
    A=E0['road'][3].copy(); A[-1]=E0['gravel'][3][-1]; A[-2]=(A[-3]+A[-1])/2; J=[(t,fi,E0[t][fi]) for t in ('road','mtb') for fi in (2,3)]+[('gravel',2,E0['gravel'][2]),('gravel',3,A)]
    with Pool(4) as P: R=P.map(polier,J,chunksize=1)
    pickle.dump({(j[0],j[1]):r for j,r in zip(J,R)},open('weg_fertig.pkl','wb'))
