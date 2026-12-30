from weg import *
import time; T0=time.time()
def st(*a): print(round(time.time()-T0,1),*a,flush=True)
import heapq, os
from scipy.ndimage import map_coordinates
class Gitter:   # Abstandsfeld im Voraus auf ein Gitter gerechnet
    def __init__(s,fe,lo,hi,h=.002):
        s.lo=np.array(lo);s.h=h; n=np.ceil((np.array(hi)-lo)/h).astype(int)+1; s.n=n; X=np.stack(np.meshgrid(*[s.lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1).reshape(-1,3); k=((fe.P>s.lo-.01)&(fe.P<np.array(hi)+.01)).all(1); f2=Fest.__new__(Fest); f2.P=fe.P[k]; f2.N=fe.N[k]; f2.T=cKDTree(f2.P); d,i=f2.T.query(X,workers=4,distance_upper_bound=.018); ok=i<len(f2.P); g=np.full(len(X),.018); v=X[ok]-f2.P[i[ok]]; sd=(v*f2.N[i[ok]]).sum(1); g[ok]=np.where(d[ok]<.003,sd,np.sign(sd)*d[ok]); s.g=g.reshape(n).astype(np.float32)
    def __call__(s,X): return map_coordinates(s.g,((X-s.lo)/s.h).T,order=1,mode='nearest',output=np.float64)
def gitter(t,w=0.):
    p=f'/tmp/arm/_git_{t}_{w:.3f}.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    p0=G[t]['griff' if t=='mtb' else 'hoods']['p']; lo=[.15,p0[1]-.20,p0[2]-.09]; hi=[.36,p0[1]+.09,p0[2]+.21]; L,B=teil(t,w); g=(Gitter(L,lo,hi),Gitter(B,lo,hi)); pickle.dump(g,open(p,'wb')); return g
def f_aus(F,Hm):
    M=hand(Hm,F); return np.array([Ro.from_matrix(M[e][0].T@M[k][0]).as_quat() for k,e in zip(NA,EL)])
def fq(fi,a,b,c,d):   # lokale Drehungen eines Fingers (Grund, Mittel, End)
    ax=AX[fi]; r=np.pi/180; return np.array([(Ro.from_rotvec(r*d*HN)*Ro.from_rotvec(r*a*ax)).as_quat(),Ro.from_rotvec(r*b*ax).as_quat(),Ro.from_rotvec(r*c*ax).as_quat()])
class Finger:
    def __init__(s,t,fi,G0,G1,w0=0.,w1=0.,jed=2):
        s.t=t;s.fi=fi;s.G0=G0;s.G1=G1;s.ix=IX[FG==fi][::jed]; s.V=VB[s.ix]; Wf=W[s.ix]; nm=[f'metacarpal{fi-1}.L']+[f'finger{fi}-{j}.L' for j in (1,2,3)]; s.nm=nm; J=[BI[n] for n in nm]; r=np.maximum(0,1-Wf[:,J].sum(1)); s.W=np.c_[r,Wf[:,J]]; s.g=gitter(t); s.q0=G0['f'][4+(fi-1)*3:7+(fi-1)*3]; s.q1=G1['f'][4+(fi-1)*3:7+(fi-1)*3]
        s.mc=fi-2
    def hand(s,u,dp=(0,0,0),kipp=0.):
        p=s.G0['p']+(s.G1['p']-s.G0['p'])*u+np.array(dp)+np.array([getattr(s,'aus',0.),getattr(s,'hoch',0.),0]); q=slerp(s.G0['q'],s.G1['q'],u); 
        R=Ro.from_quat(q).as_matrix()
        if getattr(s,'roll',0): ax=no(np.array([1,.025,-.155])); D=Ro.from_rotvec(-np.radians(s.roll)*ax).as_matrix(); c=np.array([.30,1.0188,.3905]); p=c+D@(p-c); R=D@R
        if kipp: R=Ro.from_rotvec([-np.radians(kipp),0,0]).as_matrix()@R
        return R,p,slerp(s.G0['f'][s.mc],s.G1['f'][s.mc],u)
    def pose(s,u,Q,dp=(0,0,0),kipp=0.):
        R,p,m=s.hand(u,dp,kipp); M=[(R,p-R@H0)]; Re,te=M[0]
        for n,q in zip(s.nm,[m,*Q]): Rk=Re@Ro.from_quat(q).as_matrix(); tk=Re@J0[n]+te-Rk@J0[n]; M.append((Rk,tk)); Re,te=Rk,tk
        return haut(s.V,s.W,M)
    def tief(s,u,Q,dp=(0,0,0),kipp=0.,rad=False):
        X=s.pose(u,Q,dp,kipp); a,b=-s.g[0](X),-s.g[1](X); return (np.maximum(a,b) if rad else max(a.max(),b.max()))*1000
def astern(F,A0,A1,rand=3.0,amin=-48):
    fi=F.fi; SS=np.linspace(0,1,6); a_=np.arange(amin,91,6.); b_=np.arange(0,109,6.); e_=np.array([0.,22,44]); d0,d1=A0[2]-.62*A0[1],A1[2]-.62*A1[1]; cf=lambda s,a,b,e:(a,b,float(np.clip(.62*b+d0+(d1-d0)*s+e,0,85)),A0[3]+(A1[3]-A0[3])*s)
    T=np.array([[[[F.tief(s,fq(fi,*cf(s,a,b,e))) for e in e_] for b in b_] for a in a_] for s in SS]); near=lambda v:(abs(a_-v[0]).argmin(),abs(b_-v[1]).argmin(),0); st=(0,)+near(A0); zi=(len(SS)-1,)+near(A1); SH=T.shape
    K=np.where(T<-rand,0,np.where(T<0,.5*(T+rand)/rand,np.where(T<1,.5+6*T,6.5+40*(T-1)))); D_={st:0}; V={}; Q=[(0,st)]
    while Q:
        c,u=heapq.heappop(Q)
        if u==zi: break
        if c>D_[u]+1e-9: continue
        for ds in (0,1):
            for da in (-1,0,1):
                for db in (-1,0,1):
                    for de in (-1,0,1):
                        v=(u[0]+ds,u[1]+da,u[2]+db,u[3]+de)
                        if v==u or not all(0<=x<n for x,n in zip(v,SH)): continue
                        k=c+(.35*ds+np.sqrt(da*da+db*db+1.5*de*de))*(.3+(K[u]+K[v])/2)+.05*v[3]
                        if k<D_.get(v,1e9): D_[v]=k; V[v]=u; heapq.heappush(Q,(k,v))
    W_=[zi]
    while W_[-1]!=st: W_.append(V[W_[-1]])
    X=np.array([(SS[u[0]],)+cf(SS[u[0]],a_[u[1]],b_[u[2]],e_[u[3]]) for u in W_[::-1]]); X[0,1:]=A0; X[-1,1:]=A1; return X
def glatt(F,X,n=8,laut=True,dp=True):
    """Weg auf n Stützstellen (gleiche Weglänge) verdichten und so verschieben, dass nichts eindringt"""
    fi=F.fi; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0)*[60,1,1,.6,1],axis=1))]; L/=L[-1]; tk=np.linspace(0,1,n); K0=np.stack([np.interp(tk,L,X[:,j]) for j in range(5)],1); lo=np.array([0,-50,0,0,-16]); hi=np.array([1,90,108,85,16]); sk=np.array([.1,10,10,10,4]); T=np.linspace(0,1,(n-1)*4+1)
    def weg(x):
        K=K0.copy(); K[1:-1]=np.clip(K0[1:-1]+x.reshape(-1,5)*sk,lo,hi); return K
    def pos(K,t): return np.array([np.interp(t,tk,K[:,j]) for j in range(5)])
    def f(x):
        K=weg(x); r=[]
        for t in T[1:-1]: q=pos(K,t); d=np.sort(F.tief(q[0],fq(fi,*q[1:]),rad=True))[-6:]; r.append(np.maximum(0,d+.4)*.8)
        r.append(np.diff(K/sk,axis=0).ravel()*.25); r.append(np.diff(K/sk,2,axis=0).ravel()*.35); r.append(np.maximum(0,-np.diff(K[:,0]))*50); r.append((K[:,3]-.62*K[:,2])*.012); return np.concatenate(r)
    o=least_squares(f,np.zeros((n-2)*5),max_nfev=8,diff_step=1e-2); K=weg(o.x); m=[round(float(F.tief(pos(K,t)[0],fq(fi,*pos(K,t)[1:]))),1) for t in T]
    if laut: print(' Finger',fi,'Stützen',K.round(2).tolist()); print('   Tiefe mm',m,'max',max(m))
    return K,max(m[1:-1])
def ein(a): t,n0,n1,fi=a; g0,g1=(pickle.load(open(f'/tmp/arm/fg_{n}.pkl','rb')) for n in (n0,n1)); F=Finger(t,fi,G[t][n0],G[t][n1]); A0,A1=np.array(g0['F'][fi][:4],float),np.array(g1['F'][fi][:4],float); X=astern(F,A0,A1); st(t,fi,'A*',[(round(float(x[0]),1),*(int(v) for v in x[1:]),round(float(F.tief(x[0],fq(fi,*x[1:]))),1)) for x in X]); return glatt(F,X)
if __name__=='__main__':
    from multiprocessing import Pool
    J=[('mtb','griff','griffr',2),('mtb','griff','griffr',3),('road','hoods','bereit',2),('road','hoods','bereit',3)]; gitter('mtb'); st('git mtb'); gitter('road'); st('git road')
    with Pool(4) as P: R=P.map(ein,J)
    pickle.dump(dict(zip([j[:1]+j[3:] for j in J],R)),open('/tmp/arm/weg.pkl','wb'))
