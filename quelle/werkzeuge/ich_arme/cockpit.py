"""Lenker aus der Nähe: linke Seite (x>0) je Rad, Rad-Koordinaten (m). Teile: tape, rubber, hart (Farbe/Rauheit/Metall je Punkt)"""
import numpy as np, math
from scipy.interpolate import CubicSpline
def kurve(P,n,ends=None):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**0.5)]; c=CubicSpline(d,P,bc_type='natural'); t=np.linspace(0,d[-1],2000); Q=c(t); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    u=np.linspace(0,s[-1],n) if np.isscalar(n) else np.array(n)*s[-1]; return np.stack([np.interp(u,s,Q[:,k]) for k in range(3)],1), u
def rahmen(C,quer):
    """Tangente T, Querachse X (nahe an quer), Hochachse Y"""
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; q=np.broadcast_to(np.array(quer,float),C.shape); X=q-(q*T).sum(1)[:,None]*T; X/=np.linalg.norm(X,axis=1)[:,None]; Y=np.cross(T,X); return T,X,Y
def drehmin(C,x0):
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; X=[]; x=np.array(x0,float)
    for t in T: x=x-t*(x@t); x=x/np.linalg.norm(x); X.append(x)
    X=np.array(X); return T,X,np.cross(T,X)
class Teil:
    def __init__(s): s.V=[];s.N=[];s.U=[];s.F=[];s.C=[];s.n=0
    def dazu(s,V,F,U=None,C=(0.02,0.02,0.02,0.6,0.0),heb=0):   # heb=1: Bremshebel, dreht sich im Spiel (Spalte 6)
        C=np.asarray(C,float); C=np.r_[C,heb] if C.ndim==1 else np.c_[C,np.full(len(C),heb)]
        V=np.asarray(V,float); s.V.append(V); s.F.append(np.asarray(F,int)+s.n); s.U.append(np.zeros((len(V),2)) if U is None else np.asarray(U,float)); s.C.append(np.broadcast_to(C,(len(V),6)) if C.ndim==1 else C); s.n+=len(V)
    def fertig(s):
        V=np.concatenate(s.V);F=np.concatenate(s.F);U=np.concatenate(s.U);C=np.concatenate(s.C); return dict(V=V,F=F,U=U,C=C,N=normalen(V,F))
def normalen(V,F,eps=1e-6):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); K=np.round(V/2e-5).astype(np.int64); _,inv=np.unique(K,axis=0,return_inverse=True); inv=inv.ravel(); A=np.zeros((inv.max()+1,3))
    for k in range(3): np.add.at(A,inv[F[:,k]],n)
    N=A[inv]; return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
def loft(C,X,Y,w,h,m=20,exp=2.0,off=0.0,uvs=None,us=1.0,vs=1.0,cap=(0,0),phase=0):
    """Querschnitte Superellipse (halbe Breite w entlang X, halbe Höhe h entlang Y); UV u rundum, v Länge in m*vs"""
    n=len(C); w=np.broadcast_to(w,n); h=np.broadcast_to(h,n); e=np.broadcast_to(exp,n); a=np.linspace(0,2*np.pi,m+1)+phase
    V=[];U=[]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    for i in range(n):
        c,s_=np.cos(a),np.sin(a); q=2/e[i]; x=np.sign(c)*np.abs(c)**q*w[i]; y=np.sign(s_)*np.abs(s_)**q*h[i]; V.append(C[i]+x[:,None]*X[i]+(y+off)[:,None]*Y[i]); U.append(np.stack([np.linspace(0,us,m+1),np.full(m+1,L[i]*vs)],1))
    V=np.concatenate(V);U=np.concatenate(U);F=[]
    for i in range(n-1):
        for j in range(m): p=i*(m+1)+j; q=p+m+1; F+=[[p,p+1,q],[p+1,q+1,q]]
    V=list(V);U=list(U)
    for e_,i in ((cap[0],0),(cap[1],n-1)):
        if e_:
            k=len(V); V.append(C[i]); U.append(U[i*(m+1)]+0); b=i*(m+1)
            for j in range(m): F.append([k,b+j+1,b+j] if i==0 else [k,b+j,b+j+1])
    F=np.array(F); V=np.array(V)
    # Richtung prüfen
    T=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); mid=V[F].mean(1); D=np.linalg.norm(mid[:,None]-C[None],axis=2).argmin(1); 
    if ((mid-C[D])*T).sum()<0: F=F[:,::-1]
    return V,F,np.array(U)
def kugelende(C,r,n=5,seite=1):
    """Kappe: verlängert die Mittellinie am Ende halbkugelig"""
    t=C[-1]-C[-2]; t/=np.linalg.norm(t); a=np.linspace(0,np.pi/2,n+1)[1:]; return np.concatenate([C,C[-1]+np.sin(a)[:,None]*r*t*seite]), np.cos(a)
MATT=lambda c,r,m=0.0:(c[0],c[1],c[2],r,m)
SW=(0.012,0.012,0.013); 
G_c0=np.array([0,.86,.52]); G_c=np.array([0,.922,.465]); FL=math.tan(math.radians(15)); HO=math.tan(math.radians(13))
def gmap(P,hood=False):
    q=np.array(P,float)-G_c0; x=np.abs(q[:,0])*1.05; x=x+np.maximum(0,-0.004-q[:,1])*FL
    if hood: x=x-np.maximum(0,q[:,1]-.006)*HO
    return np.stack([x,q[:,1],q[:,2]],1)+G_c
BAR=[[0,0.86,0.52],[0.1,0.86,0.52],[0.165,0.8605,0.522],[0.198,0.8615,0.536],[0.209,0.863,0.562],[0.211,0.866,0.595],[0.212,0.864,0.622],[0.213,0.852,0.646],[0.214,0.83,0.662],[0.215,0.803,0.665],[0.216,0.778,0.655],[0.217,0.757,0.632],[0.219,0.744,0.6],[0.221,0.738,0.565],[0.223,0.736,0.53]]
TAPE_R=0.0150
# Bremshebel 0.495.0: Drehpunkt (Rennrad-Koordinaten y,z), in Ruhe um HOUT vom Unterlenker weg (vorher lag er fast am Band an), voll gezogen um HZUG zurück. Gleiche Zahlen in src.html (BRE)
HP=(.900,.684); HOUT=math.radians(13); HZUG=math.radians(10); MRUH=math.radians(8); MZUG=math.radians(12)
def drehx(V,p,a):   # a>0: Spitze nach hinten zum Lenker
    V=np.array(V,float); y=V[:,1]-p[1]; z=V[:,2]-p[2]; c,s=math.cos(a),math.sin(a); V[:,1]=p[1]+y*c-z*s; V[:,2]=p[2]+y*s+z*c; return V
def drehy(V,p,a):   # Mountainbike: a>0: Hebel zum Griff
    V=np.array(V,float); x=V[:,0]-p[0]; z=V[:,2]-p[2]; c,s=math.cos(a),math.sin(a); V[:,0]=p[0]+x*c+z*s; V[:,2]=p[2]-x*s+z*c; return V
def schraube(T,p,ax,r,l,col,innen=True):
    ax=np.array(ax,float); ax/=np.linalg.norm(ax); q=np.cross(ax,[0,1,0] if abs(ax[1])<.9 else [1,0,0]); q/=np.linalg.norm(q); p=np.array(p,float)
    C=np.array([p,p+ax*l*.75,p+ax*l]); X=np.tile(q,(3,1)); Y=np.cross(ax,X); V,F,U=loft(C,X,Y,[r,r,r*.86],[r,r,r*.86],12); T.dazu(V,F,U,col)
    if innen: # Sechskant
        C=np.array([p+ax*l,p+ax*l*.35]); V,F,U=loft(C,X[:2],Y[:2],[r*.86,r*.5],[r*.86,r*.5],6); T.dazu(V,F[:, ::1],U,(0.004,0.004,0.004,.8,0)); 
def ohne(d):   # Lenker ohne Bremshebel (nur zum Lösen des Unterlenkergriffs)
    h=d['hart']; k=h['C'][:,5]<.5; n=np.cumsum(k)-1; F=h['F'][k[h['F']].all(1)]; d['hart']=dict(V=h['V'][k],F=n[F],U=h['U'][k],C=h['C'][k],N=h['N'][k]); return d
def lenker(typ,zug=0.0):
    g=typ=='gravel'; mp=(lambda P:gmap(P)) if g else (lambda P:np.array(P,float)); mh=(lambda P:gmap(P,True)) if g else (lambda P:np.array(P,float))
    tape,rub,hart=Teil(),Teil(),Teil(); R=TAPE_R+(0.0006 if g else 0); hp=mh([[.2115,*HP]])[0]; hw=HZUG*zug-HOUT
    B,s=kurve(mp(BAR),700); L=s[-1]; x=B[:,0]
    i0=np.argmax(x>0.058); 
    # blankes Rohr in der Mitte (31,8 mm, verjüngt)
    k=np.linspace(0,i0+14,16).astype(int); C=B[k]; r=np.interp(C[:,0],[0,.030,.052,.07],[.0159,.0159,.0122,.0122]); T_,X,Y=rahmen(C,[0,1,0]); V,F,U=loft(C,X,Y,r,r,22); hart.dazu(V,F,U,MATT((.014,.014,.015),.42,.2))
    # Lenkerband: Wicklung als echte, flache Stufen (Schraubenlinie)
    ks=np.arange(i0,700); n=int((s[-1]-s[i0])/0.0034); C=np.stack([np.interp(np.linspace(s[i0],L,n),s,B[:,j]) for j in range(3)],1); T_,X,Y=drehmin(C,[0,1,0]); m=20; a=np.linspace(0,2*np.pi,m+1); l=np.linspace(0,L-s[i0],n); pitch=.0265; V=[];U=[]
    for i in range(n):
        ph=(l[i]/pitch-a/(2*np.pi))%1.0; st=np.where(ph<.12,ph/.12,1-(ph-.12)/.88); rr=R-.0008+.0013*st; e=min(1,l[i]/.004); rr=rr*(0.90+.1*e); V.append(C[i]+np.cos(a)[:,None]*rr[:,None]*X[i]+np.sin(a)[:,None]*rr[:,None]*Y[i]); U.append(np.stack([a/(2*np.pi),l[i]/pitch-a/(2*np.pi)],1))
    V=np.concatenate(V);U=np.concatenate(U); F=np.array([q for i in range(n-1) for j in range(m) for q in ([i*(m+1)+j,(i+1)*(m+1)+j,i*(m+1)+j+1],[i*(m+1)+j+1,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1])]); nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); q=(F[:,0]//(m+1)); 
    if ((V[F].mean(1)-C[q])*nn).sum()<0: F=F[:,::-1]
    tape.dazu(V,F,U,MATT((.016,.016,.017),.88))
    # Abschlussband am Vorbau und Lenkerendstopfen
    k=np.linspace(s[i0]-.004,s[i0]+.010,6); C=np.stack([np.interp(k,s,B[:,j]) for j in range(3)],1); T_,X,Y=rahmen(C,[0,1,0]); rr=np.array([.0128,.0147,R+.0006,R+.0007,R+.0006,R-.0003]); V,F,U=loft(C,X,Y,rr,rr,22); hart.dazu(V,F,U,MATT((.02,.02,.022),.38))
    C,co=kugelende(B[[-8,-1]],.006); rr=np.r_[R+.0002,R+.0008,(R+.0008)*co]; T_,X,Y=rahmen(C,[0,1,0]); V,F,U=loft(C,X,Y,rr,rr,20); hart.dazu(V,F,U,MATT((.01,.01,.011),.35))
    # Griffkörper (Hood)
    X0=.2115; H=np.array([[.8640,.5795,.0166,.0166,2.0],[.8652,.5835,.0186,.0186,2.0],[.8675,.5960,.0184,.0194,2.1],[.8720,.6150,.0170,.0200,2.25],[.8785,.6350,.0163,.0202,2.35],[.8890,.6550,.0168,.0205,2.35],[.9055,.6700,.0174,.0195,2.3],[.9230,.6775,.0172,.0172,2.25],[.9390,.6805,.0160,.0150,2.2],[.9500,.6812,.0125,.0108,2.1],[.9550,.6808,.0060,.0050,2.0]])
    C,_=kurve(mh(np.c_[np.full(len(H),X0),H[:,0],H[:,1]]),34); u=np.linspace(0,1,34); ch=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H[:,:2],axis=0),axis=1))]; ch/=ch[-1]; I=lambda k:CubicSpline(ch,H[:,k])(u); T_,X,Y=rahmen(C,[1,0,0]); V,F,U=loft(C,X,Y,I(2),I(3),28,I(4),us=8,vs=70,cap=(0,1)); rub.dazu(V,F,U,MATT((.013,.013,.0135),.72)); HC=C
    # Kappe vorn über dem Hebellager (glänzend) und Hebel
    K=np.array([[.9360,.6905,.0095,.0045],[.9210,.6940,.0125,.0075],[.9030,.6965,.0132,.0092],[.8880,.6975,.0120,.0090],[.8760,.6965,.0100,.0072]]); C,_=kurve(mh(np.c_[np.full(5,X0),K[:,0],K[:,1]]),14); u=np.linspace(0,1,14); I=lambda k:np.interp(u,np.linspace(0,1,5),K[:,k]); T_,X,Y=rahmen(C,[1,0,0]); V,F,U=loft(C,X,Y,I(2),I(3),20,2.6,cap=(1,1)); hart.dazu(V,F,U,MATT((.010,.010,.011),.22,.1))
    lp=[[.8890,.6965,0,.0098,.0056],[.8700,.6990,.0004,.0095,.0052],[.8450,.6990,.0010,.0088,.0044],[.8120,.6950,.0020,.0082,.0039],[.7830,.6850,.0034,.0082,.0036],[.7570,.6690,.0052,.0086,.0033],[.7390,.6510,.0070,.0082,.0030],[.7330,.6430,.0078,.0060,.0024]]
    Q=np.array([(mh if a[0]>.80 else mp)([[X0+a[2],a[0],a[1]]])[0] for a in lp]); 
    if g: # Übergang oben/unten weich
        A_=mh([[X0+a[2],a[0],a[1]] for a in lp]); B_=mp([[X0+a[2],a[0],a[1]] for a in lp]); f=np.clip((np.array([a[0] for a in lp])-.76)/.11,0,1)[:,None]; Q=B_+(A_-B_)*f
    C,_=kurve(Q,30); u=np.linspace(0,1,30); I=lambda k:np.interp(u,np.linspace(0,1,8),[a[k] for a in lp]); T_,X,Y=rahmen(C,[1,0,0]); w,h=I(3),I(4); V,F,U=loft(C,X,Y,w,h,18,2.5,cap=(1,1)); V=V.copy(); 
    # Hebel vorn gewölbt: Mitte nach vorn, Kanten nach hinten
    for i in range(30):
        b=slice(i*19,i*19+19); d=V[b]-C[i]; xx=d@X[i]; V[b]+=(-(xx/w[i])**2*.0022)[:,None]*(-Y[i])*(-1 if Y[i][2]<0 else 1)*-1
    hart.dazu(drehx(V,hp,hw),F,U,MATT((.035,.037,.040),.30,.75) if not g else MATT((.013,.013,.014),.28,.25),1); HEB=drehx(C,hp,hw)
    # Schalttaste hinter dem Hebel (innen)
    C2=C[4:19]+np.array([-.0022,0,-.0105]); w2=np.interp(np.linspace(0,1,15),[0,.3,.75,1],[.0050,.0068,.0082,.0040]); V,F,U=loft(C2,X[4:19],Y[4:19],w2,.0016,14,3,cap=(1,1)); hart.dazu(drehx(V,hp,hw),F,U,MATT((.012,.012,.013),.4,.1),1)
    # Klemmschraube außen am Griffkörper unter dem Gummi angedeutet; Leitungen vom Band zum Rahmen
    b0=mp([[.050,.853,.522]])[0]; b1=mp([[.052,.835,.548]])[0]; zi=np.array([.020,.800,.452]) if not g else np.array([.021,.846,.448]); L_,_=kurve([b0+[.012,.004,-.004],b0,b1+[-.004,-.006,.006],(b1+zi)/2+[.006,-.018,.030],zi+[0,-.004,.012],zi],22); T_,X,Y=drehmin(L_,[1,0,0]); V,F,U=loft(L_,X,Y,.0025,.0025,10); hart.dazu(V,F,U,MATT((.010,.010,.011),.45))
    # Klemmplatte des Vorbaus mit Schrauben (Mitte bis x=0,022), Rest liegt unter dem Radcomputer
    c=mp([[0,.86,.52]])[0]; 
    return dict(tape=tape.fertig(),rub=rub.fertig(),hart=hart.fertig(),bar=B,hood=HC,hebel=HEB,mitte=c)
MBAR=np.array([[0,0,0],[0.045,0,0],[0.09,0.006,-0.002],[0.13,0.016,-0.008],[0.17,0.02,-0.014],[0.38,0.0258,-0.0472]])+[0,.995,.425]
def mtb(zug=0.0):
    tape,rub,hart=Teil(),Teil(),Teil(); B,s=kurve(np.r_[[[-.045,.995,.425]],MBAR],900); k=B[:,0]>=0; B=B[k]; s=s[k]-s[k][0]; x=B[:,0]; at=lambda xx:np.array([np.interp(xx,x,B[:,j]) for j in range(3)])
    def rohr(x0,x1,n): return np.stack([at(q) for q in np.linspace(x0,x1,n)])
    C=rohr(0,.252,26); r=np.interp(C[:,0],[0,.036,.07,.3],[.0159,.0159,.0112,.0112]); T_,X,Y=rahmen(C,[0,1,0]); V,F,U=loft(C,X,Y,r,r,20); hart.dazu(V,F,U,MATT((.014,.014,.015),.38,.25))
    # Griff: Schraubmuster, Rippen, Klemmring innen
    C=rohr(.246,.380,64); T_,X,Y=rahmen(C,[0,1,0]); l=np.linspace(0,1,64); r0=np.interp(l,[0,.03,.08,.45,.8,.93,1],[.0150,.0163,.0160,.0157,.0162,.0170,.0164]); V=[];U=[]; m=30; a=np.linspace(0,2*np.pi,m+1); LL=.134
    for i in range(64):
        z=l[i]*LL; q=(z/.0052)%1; rip=.0009*(np.abs(q-.5)<.30)*(l[i]>.07)*(l[i]<.92); wf=np.sin(a*6)*np.sin(z*2*np.pi/.016)*.00035; rr=r0[i]+rip+wf*(l[i]>.07)*(l[i]<.92); V.append(C[i]+np.cos(a)[:,None]*rr[:,None]*X[i]+np.sin(a)[:,None]*rr[:,None]*Y[i]); U.append(np.stack([a/(2*np.pi)*6,np.full(m+1,z*70)],1))
    V=np.concatenate(V);U=np.concatenate(U);F=np.array([q for i in range(63) for j in range(m) for q in ([i*(m+1)+j,(i+1)*(m+1)+j,i*(m+1)+j+1],[i*(m+1)+j+1,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1])]); nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); 
    if ((V[F].mean(1)-C[F[:,0]//(m+1)])*nn).sum()<0: F=F[:,::-1]
    rub.dazu(V,F,U,MATT((.017,.017,.018),.86)); GR=C
    C=rohr(.236,.2475,5); T_,X,Y=rahmen(C,[0,1,0]); rr=np.array([.0162,.0174,.0176,.0174,.0160]); V,F,U=loft(C,X,Y,rr,rr,26,cap=(1,1)); hart.dazu(V,F,U,MATT((.60,.17,.03),.32,.55)); schraube(hart,at(.2415)+[0,.0135,.010],[0,.7,.6],.0032,.0045,MATT((.03,.03,.03),.3,.8))
    C,co=kugelende(rohr(.378,.381,2),.005); T_,X,Y=rahmen(C,[0,1,0]); rr=np.r_[.0172,.0174,.0174*co]; V,F,U=loft(C,X,Y,rr,rr,24); hart.dazu(V,F,U,MATT((.012,.012,.013),.45))
    # Bremshebel: Schelle, Geberzylinder, Hebel
    c=at(.205); C=np.stack([at(.198),at(.202),at(.210),at(.214)]); T_,X,Y=rahmen(C,[0,1,0]); V,F,U=loft(C,X,Y,[.0135,.0148,.0148,.0135],[.0135,.0148,.0148,.0135],22,cap=(1,1)); hart.dazu(V,F,U,MATT((.013,.013,.014),.35,.4))
    e=np.array([c+[-.045,.002,.028],c+[-.030,.004,.030],c+[-.005,.004,.031],c+[.018,.003,.032],c+[.034,.001,.034],c+[.040,.000,.0345]]); C,_=kurve(e,22); T_,X,Y=rahmen(C,[0,1,0]); w=np.interp(np.linspace(0,1,22),[0,.1,.4,.75,.95,1],[.004,.0085,.0100,.0105,.0080,.004]); V,F,U=loft(C,X,Y,w,w*.92,20,2.5,cap=(1,1)); hart.dazu(V,F,U,MATT((.012,.012,.013),.30,.35))
    C=np.array([c+[0,.004,.012],c+[0,.005,.020],c+[0,.005,.028]]); T_,X,Y=rahmen(C,[1,0,0]); V,F,U=loft(C,X,Y,[.0075,.0065,.008],[.0085,.0075,.009],14,3); hart.dazu(V,F,U,MATT((.012,.012,.013),.35,.35))
    e=np.array([c+[.026,-.001,.040],c+[.034,-.002,.050],c+[.055,-.004,.058],c+[.080,-.004,.056],c+[.100,-.003,.0515],c+[.114,-.002,.0535],c+[.121,-.001,.0575]]); C,_=kurve(e,34); T_,X,Y=rahmen(C,[0,1,0]); u=np.linspace(0,1,34); w=np.interp(u,[0,.15,.5,.85,1],[.0085,.0072,.0062,.0064,.0045]); h=np.interp(u,[0,.15,.5,.85,1],[.0055,.0045,.0038,.0036,.003]); V,F,U=loft(C,X,Y,w,h,16,2.6,cap=(1,1)); hp=c+[.026,-.001,.040]; print('MTB Drehpunkt',hp.round(4)); hart.dazu(drehy(V,hp,MRUH+MZUG*zug),F,U,MATT((.030,.031,.034),.28,.7),1); HEB=drehy(C,hp,MRUH+MZUG*zug)
    # Schalthebel / Sattelstützenhebel unter dem Lenker
    c2=at(.180); C,_=kurve([c2+[-.020,-.016,-.004],c2+[0,-.020,-.004],c2+[.018,-.021,-.004]],10); T_,X,Y=rahmen(C,[0,1,0]); u=np.linspace(0,1,10); w=np.interp(u,[0,.15,.85,1],[.006,.0105,.0110,.006]); V,F,U=loft(C,X,Y,w,w*1.35,18,2.8,cap=(1,1)); hart.dazu(V,F,U,MATT((.013,.013,.014),.4,.2))
    e=np.array([c2+[.008,-.026,-.008],c2+[.020,-.027,-.022],c2+[.034,-.025,-.032],c2+[.046,-.022,-.036]]); C,_=kurve(e,14); T_,X,Y=rahmen(C,[0,1,0]); u=np.linspace(0,1,14); V,F,U=loft(C,X,Y,.0022,np.interp(u,[0,.3,.8,1],[.004,.0055,.0085,.005]),12,3,cap=(1,1)); hart.dazu(V,F,U,MATT((.013,.013,.014),.45,.1))
    # Leitungen
    for a0,zi in ((c+[-.044,.002,.028],[.016,.905,.468]),(c2+[-.020,-.016,-.004],[.024,.900,.462])):
        a0=np.array(a0);zi=np.array(zi); L_,_=kurve([a0,a0+[-.020,.0,.010],(a0+zi)/2+[-.004,.006,.052],zi+[.004,.010,.030],zi],26); T_,X,Y=drehmin(L_,[0,1,0]); V,F,U=loft(L_,X,Y,.0025,.0025,10); hart.dazu(V,F,U,MATT((.010,.010,.011),.45))
    return dict(tape=None,rub=rub.fertig(),hart=hart.fertig(),bar=B,griff=GR,hebel=HEB,mitte=np.array([0,.995,.425]))
ALLE={'road':lambda:lenker('road'),'gravel':lambda:lenker('gravel'),'mtb':mtb,'road_b':lambda:lenker('road',1.0),'mtb_b':lambda:mtb(1.0),'road_o':lambda:ohne(lenker('road'))}   # _b = Bremse gezogen (nur zum Lösen der Griffe)
if __name__=='__main__':
    import pickle; D={k:f() for k,f in ALLE.items()}; pickle.dump(D,open('/tmp/arm/cockpit.pkl','wb')); 
    for k,d in D.items(): print(k,{q:(len(v['V']),len(v['F'])) for q,v in d.items() if isinstance(v,dict)})
