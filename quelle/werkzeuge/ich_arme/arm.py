"""Linker Arm: Ruheform, Haltung (Dualquaternionen), Griffe lösen"""
import sys; sys.path.insert(0,'/tmp/arm')
from koerper import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
import pickle
SK=0.106
V0=koerper([('macrodetails/caucasian-male-young',1),('macrodetails/universal-male-young-averagemuscle-averageweight',.35),('macrodetails/universal-male-young-averagemuscle-minweight',.40),('macrodetails/universal-male-young-maxmuscle-minweight',.25)])
V0=V0*SK
AB=['clavicle.L','shoulder01.L','upperarm01.L','upperarm02.L','lowerarm01.L','lowerarm02.L','wrist.L']+[f'metacarpal{i}.L' for i in range(1,5)]+[f'finger{i}-{j}.L' for i in range(1,6) for j in (1,2,3)]
NB=len(AB); BI={n:i for i,n in enumerate(AB)}; PA={b['name']:b['parent'] for b in m['bones']}
J0={n:joint(V0,n+'____head') for n in AB}; T0={n:joint(V0,n+'____tail') for n in AB}
# Gewichte je Punkt auf Armknochen, Rest = Rumpf (Index NB)
W=np.zeros((13380,NB+1)); o=a['wOff']
for v in range(13380):
    for k in range(o[v],o[v+1]):
        n=BN[a['wBone'][k]]; W[v,BI.get(n,NB)]+=a['wVal'][k]
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
VB=V0[:13380]
no=lambda v:np.asarray(v,float)/np.linalg.norm(v)
HSK=.95
_wh=W[:,BI['wrist.L']:NB].sum(1)[:,None]; VB=VB+(HSK-1)*(VB-J0['wrist.L'])*_wh
for _n in AB[6:]:
    for _d in (J0,T0): _d[_n]=J0['wrist.L']+(_d[_n]-J0['wrist.L'])*HSK if not (_n=='wrist.L' and _d is J0) else _d[_n]
def fr(x,y): x=no(x); y=np.asarray(y,float); y=no(y-x*(x@y)); return np.stack([x,y,np.cross(x,y)],1)
S0=J0['upperarm01.L']; E0=J0['lowerarm01.L']; H0=J0['wrist.L']
LU=np.linalg.norm(E0-S0); LF=np.linalg.norm(H0-E0)
# Handrahmen in Ruhe: Achse Handgelenk->Mittelfinger-Grundgelenk, Handrücken
K={i:J0[f'finger{i}-1.L'] for i in (2,3,4,5)}
HA=no((K[3]+K[4])/2-H0); HN=np.cross(K[5]-K[2],HA); HN=no(HN-HA*(HN@HA))
# Handrücken zeigt weg von den Fingerspitzen (leicht gebeugt)
if HN@(T0['finger3-3.L']-K[3])>0: HN=-HN
HF=fr(HA,HN)       # Spalten: Achse, Rücken, seitlich
def dq(R,t):
    q=Ro.from_matrix(R).as_quat(); q=np.r_[q[3],q[:3]]; w,x,y,z=q; tx,ty,tz=t; d=.5*np.array([-tx*x-ty*y-tz*z, tx*w+ty*z-tz*y, -tx*z+ty*w+tz*x, tx*y-ty*x+tz*w]); return np.r_[q,d]
def haut(V,W_,M):
    """V Punkte, W_ (n,b), M Liste (R,t) je Knochen: x' = R x + t"""
    D=np.array([dq(R,t) for R,t in M]); piv=W_.argmax(1); s=np.sign(D[piv,:4]@D[:,:4].T); s[s==0]=1; Q=(W_*s)@D; n=np.linalg.norm(Q[:,:4],axis=1)[:,None]; Q/=n; r,d=Q[:,:4],Q[:,4:]
    w,v=r[:,:1],r[:,1:]; dw,dv=d[:,:1],d[:,1:]; X=V+2*np.cross(v,np.cross(v,V)+w*V); return X+2*(w*dv-dw*v+np.cross(v,dv))
def um(p,R): return R,p-R@p      # Drehung R um Punkt p
def mal(A,B): return A[0]@B[0],A[0]@B[1]+A[1]
def anw(A,p): return A[0]@p+A[1]
FINGER={f:[f'finger{f}-{j}.L' for j in (1,2,3)] for f in range(1,6)}
def beugeachse(f):
    d=no(J0[f'finger{f}-2.L']-J0[f'finger{f}-1.L']); 
    if f==1: return None
    ax=no(np.cross(HN,d)); # Drehung um ax: d Richtung Handfläche?
    if Ro.from_rotvec(ax*.3).apply(d)@HN > d@HN: ax=-ax
    return ax
AX={f:beugeachse(f) for f in (2,3,4,5)}
def hand(Hm,G):
    """Hm = Welt-Transformation der Hand (aus Ruhe), G: je Finger dict Winkel(Grad). Rückgabe Transformationen je Knochen"""
    M={ 'wrist.L':Hm }
    for i in range(1,5): M[f'metacarpal{i}.L']=mal(Hm,um(J0[f'metacarpal{i}.L'],Ro.from_rotvec(np.radians(G.get('wolb',[0,0,0,0])[i-1])*AX[3]).as_matrix()))
    for f in (2,3,4,5):
        g=G[f]; P=M[f'metacarpal{f-1}.L']; ax=AX[f]; b1,b2,b3=FINGER[f]
        R1=(Ro.from_rotvec(np.radians(g[3] if len(g)>3 else 0)*HN)*Ro.from_rotvec(np.radians(g[0])*ax)).as_matrix(); A=mal(P,um(J0[b1],R1)); M[b1]=A
        A=mal(A,um(J0[b2],Ro.from_rotvec(np.radians(g[1])*ax).as_matrix())); M[b2]=A; A=mal(A,um(J0[b3],Ro.from_rotvec(np.radians(g[2])*ax).as_matrix())); M[b3]=A
    t=G[1]; b1,b2,b3=FINGER[1]; R1=Ro.from_rotvec(np.array(t[0])@HF.T*1.0 if False else HF@np.radians(np.array(t[0],float))).as_matrix(); A=mal(Hm,um(J0[b1],R1)); M[b1]=A
    d2=no(J0[b3]-J0[b2]); n=no(np.cross(T0[b3]-J0[b3],d2)) if np.linalg.norm(np.cross(T0[b3]-J0[b3],d2))>1e-5 else HA; dax=daumenachse()
    A=mal(A,um(J0[b2],Ro.from_rotvec(np.radians(t[1])*dax).as_matrix())); M[b2]=A; A=mal(A,um(J0[b3],Ro.from_rotvec(np.radians(t[2])*dax).as_matrix())); M[b3]=A
    return M
_da=None
def daumenachse():
    """Beugeachse des Daumens: senkrecht zu seinem Knick, Beugung Richtung kleiner Finger/Handfläche"""
    global _da
    if _da is None:
        d=no(T0['finger1-3.L']-J0['finger1-2.L']); ziel=no(K[4]-J0['finger1-2.L']); ax=no(np.cross(d,ziel)); _da=ax
    return _da
def handziel(p,achse,ruecken):
    """Handgelenk p, Achse zum Mittelfinger, Handrücken -> Transformation aus Ruhe"""
    R=fr(achse,ruecken)@HF.T; return R,np.asarray(p,float)-R@H0
class Fest:
    """vorzeichenbehafteter Abstand zu einem Netz (dichte Punkte + Normalen)"""
    def __init__(s,teile,d=.0011):
        P=[];N=[]
        for t in teile:
            V,F,Nn=t['V'],t['F'],t['N']; A=V[F]; e=max(1,1); L=np.linalg.norm(A-np.roll(A,1,axis=1),axis=2).max(1); 
            for k in range(1,12):
                q=(L>(k-1)*d)&(L<=k*d) if k<11 else L>(k-1)*d
                if not q.any(): continue
                for i in range(k+1):
                    for j in range(k+1-i): b=np.array([i,j,k-i-j])/k; P.append(np.einsum('nij,i->nj',A[q],b)); N.append(np.einsum('nij,i->nj',Nn[F[q]],b))
        s.P=np.concatenate(P); s.N=np.concatenate(N); s.N/=np.maximum(np.linalg.norm(s.N,axis=1),1e-9)[:,None]; s.T=cKDTree(s.P)
    def __call__(s,X,k=1):
        d,i=s.T.query(X); v=X-s.P[i]; sd=(v*s.N[i]).sum(1); g=d<.004; r=np.where(g,sd,np.sign(sd)*d); return r,s.N[i],s.P[i]
def knochen_nur(M): return [M[n] if n in M else (np.eye(3),np.zeros(3)) for n in AB]+[(np.eye(3),np.zeros(3))]
VH=np.where(W[:,BI['wrist.L']:NB].sum(1)>.999)[0]      # reine Handpunkte
def phal(f,j,g=.55): return np.where(W[:,BI[f'finger{f}-{j}.L']]>g)[0]
def punkte(M,idx): return haut(VB[idx],W[idx],knochen_nur(M))
def loese(Hm,G,fest,tief=-.0004,frei=(),maxw=((75,100,70),)*6,schritt=2.5,mind=(0,4,2)):
    """Finger nacheinander schließen, bis die Glieder anliegen"""
    G=dict(G)
    for f in (2,3,4,5):
        if f in frei: continue
        ab=G[f][3] if len(G[f])>3 else 0; w=[G[f][0],G[f][1],G[f][2]]; st=G[f][4] if len(G[f])>4 else (None,None,None)
        for j in (1,2,3):
            if st[j-1] is not None: w[j-1]=st[j-1]; continue
            idx=np.concatenate([phal(f,q) for q in range(j,4)]) if j==1 else phal(f,j); idx=phal(f,j); x=w[j-1]
            while x<maxw[f][j-1]:
                w2=list(w); w2[j-1]=x+schritt; G[f]=(*w2,ab); sd,_,_=fest(punkte(hand(Hm,G),idx)); 
                if sd.min()<tief: break
                x+=schritt
            w[j-1]=x
        G[f]=(*w,ab)
    return G
def armkette(S,E,H,Hm,n0=None):
    """Oberarm, Unterarm mit verteilter Verdrehung. n = Ebenennormale"""
    n_=no(np.cross(E0-S0,H0-E0)); n=no(np.cross(E-S,H-E)) if n0 is None else no(n0); M={}
    Ru=fr(E-S,n)@fr(E0-S0,n_).T; ku=np.linalg.norm(E-S)/LU; Rf=fr(H-E,n)@fr(H0-E0,n_).T
    rel=Rf.T@Hm[0]; q=Ro.from_matrix(rel).as_quat(); ax=no(H0-E0); tw=2*np.arctan2(q[:3]@ax,q[3]); tw=(tw+np.pi)%(2*np.pi)-np.pi
    M['upperarm01.L']=(Ru,S-Ru@S0); M['upperarm02.L']=(Ru,E-Ru@E0)
    for n1,k in (('lowerarm01.L',.25),('lowerarm02.L',.72)):
        R=Rf@Ro.from_rotvec(ax*tw*k).as_matrix(); M[n1]=(R,E-R@E0) if k<.5 else (R,H-R@H0)
    return M,np.degrees(tw)
def ik(S,H,lu,lf,pol):
    d=H-S; D=np.linalg.norm(d); D2=min(D,(lu+lf)*.999); u=d/D; x=(lu*lu+D2*D2-lf*lf)/(2*D2); h=np.sqrt(max(0,lu*lu-x*x)); p=np.asarray(pol,float); p=no(p-u*(p@u)); return S+u*x+p*h
F_=fv[(fv<13380).all(1)]
