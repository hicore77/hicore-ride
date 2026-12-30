"""Schalten am Rennlenker (Rennrad, Gravelbike; Modul SCHA in src.html): Finger an der Schaltwippe, aus Griff hoods (Bremsgriff) und drops (Unterlenker).
   gr0/gr1 = Zeige- und Mittelfinger an der großen Wippe (leichter), kl0/kl1 = Zeigefinger an der kleinen (schwerer), je Ruhe/gedrückt; w = Zwischenhaltung auf dem Weg dorthin (Finger offen, neben Hebel und Rohr).
   python3 schalt_griffe.py [road|gravel] [hoods|drops] -> fg_<Rad>_<Griff>_<Name>.pkl"""
import sys; sys.path.insert(0,'/tmp/arm')
from mtb_griffe import *
def kabsch(A,B): a,b=A.mean(0),B.mean(0); U,S,Vt=np.linalg.svd((A-a).T@(B-b)); d=np.sign(np.linalg.det(Vt.T@U.T)); R=Vt.T@np.diag([1,1,d])@U.T; return R,b-R@a
_r,_g=CO['road'],CO['gravel']; _i=np.argsort(np.linalg.norm(_r['bar']-np.array((.21,.77,.60)),axis=1))[:90]
LAGE={'road':{'hoods':(np.eye(3),np.zeros(3)),'drops':(np.eye(3),np.zeros(3))},'gravel':{'hoods':kabsch(_r['hood'],_g['hood']),'drops':kabsch(_r['bar'][_i],_g['bar'][_i])}}
def basis(t,b):
    g=pickle.load(open(f'/tmp/arm/fg_{b}.pkl','rb')); T=LAGE[t][b]; H=mal(T,g['H']); return dict(H=H,F=g['F'],M={n:mal(T,m) for n,m in g['M'].items()},p=H[0]@H0+H[1])
def wippe(t,name):
    """Punkte der Wippe: name .55 Leiste, .60 Flügel"""
    h=CO[t]['hart']; k=np.abs(h['C'][:,5]-name)<.01; return h['V'][k],h['N'][k]
def ziel(t,name,yr):
    """Punkt auf der Außenseite der Wippe, yr = Anteil von oben (0) nach unten (1)"""
    V,N=wippe(t,name); y=V[:,1].max()+(V[:,1].min()-V[:,1].max())*yr; q=(np.abs(V[:,1]-y)<.006)&(N[:,0]>.6); return V[q].mean(0),N[q].mean(0)
HV=VH[::3]
LO={**{f:np.array([l[0] for l in LIM[f]])/30 for f in LIM},1:np.array([-60,-60,-60,-25,-15])/30}; HI={**{f:np.array([l[1] for l in LIM[f]])/30 for f in LIM},1:np.array([85,60,60,60,80])/30}
fl=lambda f,v:np.array([*v[0],v[1],v[2]],float)/30 if f==1 else np.array(v[:4],float)/30
def dreh(H,x):   # Hand um x[:3] (cm) verschoben und um x[3:6] (×10 Grad) um die Handmitte gedreht
    p0=H[0]@((H0+K[3])/2)+H[1]; R=Ro.from_rotvec(np.radians(x[3:6]*10)).as_matrix(); return R@H[0],R@(H[1]-p0)+p0+x[:3]*.01
def loes(t,n,g0,Z,start,x0=None,frei=2.5,wrot=.3,wmv=.6,st=((1,1,12),(.012,.8,6),(.005,.8,8),(.0010,1,22)),wz=60,nat=.05,ander=(1,4,5),ab=.8,laut=True,anker=None,halt=None):
    """Hand (weich gehalten) und Finger Z.keys() lösen; Z = Zielpunkte der Kuppen; die anderen Finger weichen nur aus. x0 = Lage der Hand zum Start, anker = Lage, zu der sie zurückwill"""
    fs=fst(t); FN=list(Z)+[f for f in ander if f not in Z]; ko=np.unique(np.concatenate([HV]+[PAD[(f,3)] for f in [*Z,*(halt or {})]])); pos={v:i for i,v in enumerate(ko)}; S=np.array([pos[v] for v in HV]); PD={f:np.array([pos[v] for v in PAD[(f,3)]]) for f in [*Z,*(halt or {})]}; of=6+np.r_[0,np.cumsum([5 if f==1 else 4 for f in FN])]; nz=of[len(Z)]
    lo=np.concatenate([[-frei]*3,[-3]*3]+[LO[f] for f in FN]); hi=np.concatenate([[frei]*3,[3]*3]+[HI[f] for f in FN]); hx=np.zeros(6) if anker is None else np.array(anker)
    xr=np.concatenate([fl(f,g0['F'][f]) for f in FN]); x=np.concatenate([hx if x0 is None else x0]+[fl(f,start.get(f,g0['F'][f])) for f in FN]); x=np.clip(x,lo+1e-3,hi-1e-3)
    def FF(x): return {**g0['F'],**{f:((q[0],q[1],q[2]),q[3],q[4]) if f==1 else tuple(q) for i,f in enumerate(FN) for q in [x[of[i]:of[i+1]]*30]}}
    for dk,wg,it in st:
        def f(x):
            X=haut(VB[ko],W[ko],knochen_nur(hand(dreh(g0['H'],x),FF(x)))); sd,_,_=fs(X); r=[np.maximum(0,-sd[S]-dk)*450]
            for q in Z:
                if dk<1: s=np.sort(sd[PD[q]]); r.append([(s[:max(2,len(s)//3)].mean()+.0004)*350*wg])
                r.append((X[PD[q]].mean(0)-np.array(Z[q]))*wz*wg)
            for q,(z,w) in (halt or {}).items(): r.append((X[PD[q]].mean(0)-np.array(z))*w)
            r.append((x[:3]-hx[:3])*wmv); r.append((x[3:6]-hx[3:])*wrot); d=x[6:]-xr; r.append(d[:nz-6]*nat); r.append(d[nz-6:]*.6*ab)
            for i,q in enumerate(Z): r.append([(x[of[i]+2]-.62*x[of[i]+1])*.2])
            return np.concatenate(r)
        o=least_squares(f,x,bounds=(lo,hi),max_nfev=it,diff_step=1e-3); x=o.x
    F=FF(x); H=dreh(g0['H'],x); M=hand(H,F); sd,_,_=fs(punkte(M,VH)); w_=W[VH].argmax(1); ti={AB[b][:-2]:float((sd[w_==b].min()*1000).round(1)) for b in np.unique(w_) if sd[w_==b].min()<-.002}
    if laut: print(t,n,'Kosten',round(o.cost,2),'Lage cm/Grad',np.r_[x[:3],x[3:6]*10].round(1).tolist(),{f:np.round(x[of[i]:of[i+1]]*30).astype(int).tolist() for i,f in enumerate(FN)},'tief mm',(sd.min()*1000).round(1),ti,'Kuppen',{f:((punkte(M,PAD[(f,3)]).mean(0)-np.array(Z[f]))*1000).round(1).tolist() for f in Z},flush=True)
    return dict(H=H,F=F,M=M,p=H[0]@H0+H[1],k=o.cost,x=x,dk=sd.min(),n=n)
P=lambda t,nm,y,d=.0005:(lambda q:q[0]+q[1]*d)(ziel(t,nm,y))
from scipy.spatial.transform import Slerp
EL=['wrist.L']*4+sum([[f'metacarpal{f-1}.L' if f>1 else 'wrist.L',f'finger{f}-1.L',f'finger{f}-2.L'] for f in range(1,6)],[])
def pose(g): return dict(p=g['H'][0]@H0+g['H'][1],q=Ro.from_matrix(g['H'][0]).as_quat(),f=[Ro.from_matrix(g['M'][e][0].T@g['M'][n][0]).as_quat() for n,e in zip(AB[7:],EL)])
def sl(a,b,t): return Slerp([0,1],Ro.from_quat([a,b if np.dot(a,b)>=0 else -np.array(b)]))(t).as_quat()
def misch(a,b,t): return dict(p=a['p']*(1-t)+b['p']*t,q=sl(a['q'],b['q'],t),f=[sl(x,y,t) for x,y in zip(a['f'],b['f'])])
def aus(P):   # wie im Spiel: Handlage und Drehung je Glied -> Knochen
    R=Ro.from_quat(P['q']).as_matrix(); M={'wrist.L':(R,P['p']-R@H0)}
    for n,e,q in zip(AB[7:],EL,P['f']): Rm=M[e][0]@Ro.from_quat(q).as_matrix(); j=M[e][0]@J0[n]+M[e][1]; M[n]=(Rm,j-Rm@J0[n])
    return M
def tiefe(t,P):
    sd,_,_=fst(t)(punkte(aus(P),VH)); w_=W[VH].argmax(1); return sd.min()*1000,{AB[b][:-2]:float((sd[w_==b].min()*1000).round(1)) for b in np.unique(w_) if sd[w_==b].min()<-.0045}
OFFEN=pose(dict(H=(np.eye(3),np.zeros(3)),M=hand((np.eye(3),np.zeros(3)),{2:(4,8,6,7),3:(2,7,5,1),4:(4,9,6,-4),5:(6,12,8,-10),1:((-8,-6,0),4,6),'wolb':(0,0,2,4)})))['f']
def weg(a,c,u,k=(.0,.0),dx=0.):
    """Zwischenbild wie HND.griff: Mischung, dazu Zeige- und Mittelfinger unterwegs um k zur offenen Hand, Hand um dx (m) nach außen"""
    P=misch(a,c,u); z=np.sin(np.pi*u); P['p']=P['p']+[dx*z,0,0]
    for i in range(7,13): P['f'][i]=sl(P['f'][i],OFFEN[i],k[0 if i<10 else 1]*z)
    return P
