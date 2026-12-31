from weg_plan import *
NT=33; ROLL={'mtb':13.}; AUS={'road':.003,'gravel':.003}; RF=lambda x:sst(0,.45,x)*(1-sst(.6,1,x))
import os; TK=np.linspace(0,1,9)
SF={'road':lambda x:sst(.30,1,x),'gravel':lambda x:sst(.30,1,x),'mtb':lambda x:sst(0,1,x)}
NEU=pickle.load(open('/tmp/arm/neu_bereit.pkl','rb')) if os.path.exists('/tmp/arm/neu_bereit.pkl') and '--alt' not in ARG else {}
for _t,_e in NEU.items():
    for _n,_y in zip(('bereit','bremse'),_e): G[_t][_n]=dict(p=_y['p'],q=_y['q'],f=_y['f'])
def fgF(t,n): return NEU[t][('bereit','bremse').index(n)]['F'] if t in NEU and n in ('bereit','bremse') else pickle.load(open(f'/tmp/arm/fg_{n}.pkl','rb'))['F']
def zeitplan(t,n0,n1,fi,rand=2.5,amin=-30,amax=66,bmin=0,bmax=102,vm=1):
    g0,g1=dict(F=fgF(t,n0)),dict(F=fgF(t,n1)); F=Finger(t,fi,G[t][n0],G[t][n1]); A0,A1=np.array(g0['F'][fi][:4],float),np.array(g1['F'][fi][:4],float); S=SF[t]
    X0,X1=F.pose(0,F.q0),F.pose(1,F.q1); tol0,tol1=(max(0,-F.g[1](X).min()*1000) for X in (X0,X1)); tl0,tl1=(max(0,-F.g[0](X).min()*1000) for X in (X0,X1))
    tol=lambda x:tol0+(tol1-tol0)*S(x); tolL=lambda x:max(tl0*(1-x/.15),tl1*(1-(1-x)/.15),0)
    def td(x,v,rad=False): F.roll=ROLL.get(t,0)*RF(x); F.aus=AUS.get(t,0)*RF(x); X=F.pose(S(x),fq(fi,*v)); a=-F.g[0](X)*1000-tolL(x); b=-F.g[1](X)*1000-tol(x); return np.maximum(a,b) if rad else max(a.max(),b.max())
    d0,d1=A0[2]-.62*A0[1],A1[2]-.62*A1[1]; cf=lambda x,a,b,e:(a,b,float(np.clip(.62*b+d0+(d1-d0)*x+e,0,85)),A0[3]+(A1[3]-A0[3])*x)
    TT=np.linspace(0,1,NT); a_=np.arange(amin,amax+1,6.); b_=np.arange(bmin,bmax+1,6.); e_=np.array([0.,22]); C=np.zeros((NT,len(a_),len(b_),2))
    for i,x in enumerate(TT):
        T=np.array([[[td(x,cf(x,a,b,e)) for e in e_] for b in b_] for a in a_]); C[i]=np.where(T<-rand,0,np.where(T<0,.5*(T+rand)/rand,np.where(T<1,.5+6*T,6.5+40*(T-1))))+np.array([0,.15])
    near=lambda v:(abs(a_-v[0]).argmin(),abs(b_-v[1]).argmin(),0); D_=np.full(C.shape[1:],1e9); D_[near(A0)]=0; B=[]
    mv=[(da,db,de,.10*(da*da+db*db)+.3*abs(de)) for da in range(-vm,vm+1) for db in range(-vm,vm+1) for de in (-1,0,1)]
    for i in range(1,NT):
        N=np.full(D_.shape,1e9); K=np.zeros(D_.shape,int)
        for m,(da,db,de,k) in enumerate(mv):
            Z=np.full(D_.shape,1e9); s0=tuple(slice(max(0,-d),min(n,n-d)) for d,n in zip((da,db,de),D_.shape)); s1=tuple(slice(max(0,d),min(n,n+d)) for d,n in zip((da,db,de),D_.shape)); Z[s1]=D_[s0]+k; q=Z<N; N[q]=Z[q]; K[q]=m
        D_=N+C[i]; B.append(K)
    u=near(A1); W_=[u]
    for K in B[::-1]: m=mv[K[u]]; u=tuple(x-d for x,d in zip(u,m[:3])); W_.append(u)
    W_=W_[::-1]; Y=np.array([cf(x,a_[u[0]],b_[u[1]],e_[u[2]]) for x,u in zip(TT,W_)]); Y[0]=A0; Y[-1]=A1; st(t,fi,'Plan',[(*(int(v) for v in y[:3]),round(float(td(x,y)),1)) for x,y in zip(TT,Y)])
    # glaetten: Stuetzen TK, linear dazwischen
    sk=np.array([10,10,10,4.]); lo=np.array([amin-2,0,0,-16]); hi=np.array([90,105,85,16]); K0=np.stack([np.interp(TK,TT,Y[:,j]) for j in range(4)],1); fein=np.linspace(0,1,33)[1:-1]
    def w(x): x=x-1; K=K0.copy(); K[1:-1]=np.clip(K0[1:-1]+x.reshape(-1,4)*sk,lo,hi); return K
    pos=lambda K,x:np.array([np.interp(x,TK,K[:,j]) for j in range(4)])
    def f(x):
        K=w(x); r=[np.maximum(0,np.sort(td(s,pos(K,s),True))[-5:]+.5)*.9 for s in fein]; r+=[np.diff(K/sk,axis=0).ravel()*.22,np.diff(K/sk,2,axis=0).ravel()*.4,(K[:,2]-.62*K[:,1]-d0-(d1-d0)*TK)*.012,(K[:,3]-A0[3]-(A1[3]-A0[3])*TK)*.05]; return np.concatenate(r)
    o=least_squares(f,np.ones((len(TK)-2)*4),max_nfev=12,diff_step=2e-2); K=w(o.x); m=[round(float(td(s,pos(K,s))),1) for s in fein]; st(t,fi,'Stützen',K.round(1).tolist(),'\n    über Ruhe mm',m,'max',max(m),'Ruhe',np.round([tl0,tl1,tol0,tol1],1)); return K,max(m)
def lauf(a): return zeitplan(*a)
if __name__=='__main__':
    from multiprocessing import Pool
    J=[('mtb','griff','griffr',2),('mtb','griff','griffr',3)]+[(t,'hoods','bereit',i) for t in ('road','gravel') for i in (2,3)]; J=[j for j in J if j[0] in ARG[1]]; ZI=ARG[2]
    with Pool(4) as Pl: R=Pl.map(lauf,J,chunksize=1)
    pickle.dump({(j[0],j[3]):r for j,r in zip(J,R)},open(ZI,'wb')); st('fertig')
