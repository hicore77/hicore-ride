"""Lenker aus der Nähe: linke Seite (x>0) je Rad, Rad-Koordinaten (m). Teile: tape, rubber, hart (Farbe/Rauheit/Metall je Punkt)"""
import numpy as np, math, pickle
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
    def __init__(s): s.V=[];s.N=[];s.U=[];s.F=[];s.C=[];s.E=[];s.n=0
    def dazu(s,V,F,U=None,C=(0.02,0.02,0.02,0.6,0.0),heb=0,N=None):   # heb=1: Bremshebel, dreht sich im Spiel (Spalte 6), 0.5: Schaltwippe daran (eigene Farbe); N = eigene Normalen
        s.E.append(np.zeros((len(V),3)) if N is None else np.asarray(N,float))
        C=np.asarray(C,float); C=np.r_[C,heb] if C.ndim==1 else np.c_[C,np.full(len(C),heb)]
        V=np.asarray(V,float); s.V.append(V); s.F.append(np.asarray(F,int)+s.n); s.U.append(np.zeros((len(V),2)) if U is None else np.asarray(U,float)); s.C.append(np.broadcast_to(C,(len(V),6)) if C.ndim==1 else C); s.n+=len(V)
    def fertig(s):
        V=np.concatenate(s.V);F=np.concatenate(s.F);U=np.concatenate(s.U);C=np.concatenate(s.C); E=np.concatenate(s.E); e=np.linalg.norm(E,axis=1)>.5; N=normalen(V,F); N[e]=E[e]; return dict(V=V,F=F,U=U,C=C,N=N)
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
# Bremshebel: Drehpunkt (Rennrad-Koordinaten y,z), in Ruhe um HOUT vom Unterlenker weg (seit 0.506.0 schon im Netz aus sti.py, darum 0), voll gezogen um HZUG zurück. Gleiche Zahlen in src.html (BRE)
HP=(.870,.697); HOUT=0.; HZUG=math.radians(11); MRUH=math.radians(8); MZUG=math.radians(12); SGROSS=math.radians(20); SKLEIN=math.radians(12)   # Schalthebel am Mountainbike: Weg des Daumenhebels und des Zughebels, gleiche Zahlen in src.html (SCHA)
def drehx(V,p,a):   # a>0: Spitze nach hinten zum Lenker
    V=np.array(V,float); y=V[:,1]-p[1]; z=V[:,2]-p[2]; c,s=math.cos(a),math.sin(a); V[:,1]=p[1]+y*c-z*s; V[:,2]=p[2]+y*s+z*c; return V
def drehy(V,p,a):   # Mountainbike: a>0: Hebel zum Griff
    V=np.array(V,float); x=V[:,0]-p[0]; z=V[:,2]-p[2]; c,s=math.cos(a),math.sin(a); V[:,0]=p[0]+x*c+z*s; V[:,2]=p[2]-x*s+z*c; return V
def schraube(T,p,ax,r,l,col,innen=True):
    ax=np.array(ax,float); ax/=np.linalg.norm(ax); q=np.cross(ax,[0,1,0] if abs(ax[1])<.9 else [1,0,0]); q/=np.linalg.norm(q); p=np.array(p,float)
    C=np.array([p,p+ax*l*.75,p+ax*l]); X=np.tile(q,(3,1)); Y=np.cross(ax,X); V,F,U=loft(C,X,Y,[r,r,r*.86],[r,r,r*.86],6 if GROB else 12,cap=(0,1 if GROB else 0)); T.dazu(V,F,U,col)
    if innen and not GROB: # Sechskant
        C=np.array([p+ax*l,p+ax*l*.35]); V,F,U=loft(C,X[:2],Y[:2],[r*.86,r*.5],[r*.86,r*.5],6); T.dazu(V,F[:, ::1],U,(0.004,0.004,0.004,.8,0)); 
# Schaltwippen am Rennlenker (GANG/SCHA in src.html): Drehpunkt WP und Achse WA (Rennrad-Koordinaten), WGR beide Wippen nach innen (leichter), WKL nur der Flügel (schwerer)
WP=(.2205,.850,.706); WA=np.array([.15,0,1])/math.sqrt(1.0225); WGR=math.radians(9); WKL=math.radians(12)
def drehw(V,p,a,w):   # um Achse a durch p, + = unten nach innen (linke Seite)
    V=np.array(V,float)-p; c,s=math.cos(-w),math.sin(-w); return V*c+np.cross(a,V)*s+(V@a)[:,None]*a*(1-c)+p
def ohne(d):   # Lenker ohne Bremshebel (nur zum Lösen des Unterlenkergriffs)
    h=d['hart']; k=h['C'][:,5]<.3; n=np.cumsum(k)-1; F=h['F'][k[h['F']].all(1)]; d['hart']=dict(V=h['V'][k],F=n[F],U=h['U'][k],C=h['C'][k],N=h['N'][k]); return d
def lenker(typ,zug=0.0,gross=0.0,klein=0.0):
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
    # Bremsschaltgriff (0.506.0, sti.py): Griffkörper, Frontblende, Hebelblatt, Schaltwippen, Achsstift
    S=pickle.load(open('/tmp/arm/sti.pkl','rb'))['fein']; X0=.2115
    def ab(P,mitte):   # Gravel: oben wie der Griffkörper geneigt, unten mit dem ausgestellten Unterlenker
        if not g: return P
        A_=gmap(P,True); return A_ if mitte else gmap(P)+(A_-gmap(P))*np.clip((P[:,1]-.76)/.11,0,1)[:,None]
    ST=dict(gummi=(rub,MATT((.0215,.0218,.0225),.80),0),blende=(hart,MATT((.0095,.0095,.0102),.34,.1),0),hebel=(hart,MATT((.035,.037,.040),.30,.75),1),leiste=(hart,MATT((.0150,.0152,.0160),.5),.55),fluegel=(hart,MATT((.0150,.0152,.0160),.42),.6),rippen=(hart,MATT((.0150,.0152,.0160),.5),.55),stift=(hart,MATT((.36,.36,.37),.3,.9),0),stift2=(hart,MATT((.36,.36,.37),.3,.9),0))
    for k,(T,col,h) in ST.items():
        V,N,F=S[k]; P=(V+[X0*1000,0,0])/1000; e=N*1e-4; oben=h==0; Q=ab(P,oben); a=np.cross(N,[.3,.9,.2]); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(N,a); n=np.cross(ab(P+a*1e-4,oben)-Q,ab(P+b*1e-4,oben)-Q); n/=np.linalg.norm(n,axis=1)[:,None]
        if k in ('leiste','rippen','fluegel') and (gross or klein):
            w=WGR*gross+(WKL*klein if k=='fluegel' else 0); p_=ab(np.array([WP]),False)[0]; a_=ab(np.array([WP])+WA*1e-3,False)[0]-p_; a_/=np.linalg.norm(a_); Q=drehw(Q,p_,a_,w); n=drehw(n,np.zeros(3),a_,w)
        if h: Q=drehx(Q,hp,hw); n=drehx(n,(0,0,0),hw)
        T.dazu(Q,F,None,col,h,n)
    HC=mh(np.c_[np.full(34,X0),np.interp(np.linspace(0,1,34),[0,.45,.75,1],[.864,.869,.880,.905]),np.linspace(.590,.712,34)]); HEB=drehx(mh([[X0,y,z] for y,z in ((.885,.716),(.86,.722),(.83,.716),(.80,.711),(.775,.709),(.755,.713))]),hp,hw)
    # Klemmschraube außen am Griffkörper unter dem Gummi angedeutet; Leitungen vom Band zum Rahmen
    b0=mp([[.050,.853,.522]])[0]; b1=mp([[.052,.835,.548]])[0]; zi=np.array([.020,.800,.452]) if not g else np.array([.021,.846,.448]); L_,_=kurve([b0+[.012,.004,-.004],b0,b1+[-.004,-.006,.006],(b1+zi)/2+[.006,-.018,.030],zi+[0,-.004,.012],zi],22); T_,X,Y=drehmin(L_,[1,0,0]); V,F,U=loft(L_,X,Y,.0025,.0025,10); hart.dazu(V,F,U,MATT((.010,.010,.011),.45))
    # Klemmplatte des Vorbaus mit Schrauben (Mitte bis x=0,022), Rest liegt unter dem Radcomputer
    c=mp([[0,.86,.52]])[0]; 
    return dict(tape=tape.fertig(),rub=rub.fertig(),hart=hart.fertig(),bar=B,hood=HC,hebel=HEB,mitte=c)
MBAR=np.array([[0,0,0],[0.045,0,0],[0.09,0.006,-0.002],[0.13,0.016,-0.008],[0.17,0.02,-0.014],[0.38,0.0258,-0.0472]])+[0,.995,.425]
GROB=False   # grobe Fassung für das Rad von außen (mck.py)
def nurrechts(T,a,b):   # Kennzeichen .05: Teile des Schaltgriffs, die links wegfallen (vorn nur ein Kettenblatt)
    for i in range(a,b): q=np.array(T.C[i]); q[:,5]=np.where(q[:,5]==0,.05,q[:,5]); T.C[i]=q
def mtb(zug=0.0,gross=0.0,klein=0.0):
    """Mountainbike-Lenker (0.533.0 neu: Geber mit Behälter und Deckel, Zwei-Finger-Hebel mit Haken, Schaltgriff mit Daumenhebel und kleinem Zughebel). zug Bremse, gross/klein Schalthebel 0..1.
       Kennzeichen (Spalte 6): 1 Bremshebel, .25 Daumenhebel, .35 Zughebel (nur rechts), .1 Akzentfarbe des Rads"""
    tape,rub,hart=Teil(),Teil(),Teil(); B,s=kurve(np.r_[[[-.045,.995,.425]],MBAR],900); k=B[:,0]>=0; B=B[k]; s=s[k]-s[k][0]; x=B[:,0]; at=lambda xx:np.array([np.interp(xx,x,B[:,j]) for j in range(3)])
    SCHW=MATT((.0105,.0105,.0112),.34,.35); SCH2=MATT((.0150,.0150,.0160),.55,.1); STAHL=MATT((.33,.33,.34),.30,.9); ALU=MATT((.030,.031,.034),.28,.7)
    def rohr(x0,x1,n): return np.stack([at(q) for q in np.linspace(x0,x1,n)])
    def lo(P,w,h,m=20,e=2.0,col=SCHW,n=None,quer=(0,1,0),cap=(1,1),heb=0,f=None,t=None):
        if GROB: m=max(6,round(m*.5/2)*2); n=n and max(5,round(n*.36)+1)
        C=np.array(P,float) if n is None else kurve(P,n)[0]; u=np.linspace(0,1,len(C)); w=np.interp(u,*w) if isinstance(w,tuple) else w; h=np.interp(u,*h) if isinstance(h,tuple) else h; T_,X,Y=rahmen(C,list(quer)); V,F,U=loft(C,X,Y,w,h,m,e,cap=cap); hart.dazu(f(V) if f else V,F,U,col,heb); return C
    lo(rohr(0,.252,14 if GROB else 26),(np.array([0,.036,.07,.3])/.252,[.0159,.0159,.0112,.0112]),(np.array([0,.036,.07,.3])/.252,[.0159,.0159,.0112,.0112]),20,2.0,MATT((.014,.014,.015),.38,.25),cap=(0,0))
    # Griff: Schraubmuster, Rippen, Klemmring innen
    NR=8 if GROB else 64; C=rohr(.246,.380,NR); T_,X,Y=rahmen(C,[0,1,0]); l=np.linspace(0,1,NR); r0=np.interp(l,[0,.03,.08,.45,.8,.93,1],[.0150,.0163,.0160,.0157,.0162,.0170,.0164]); V=[];U=[]; m=12 if GROB else 30; a=np.linspace(0,2*np.pi,m+1); LL=.134
    if GROB: r0+=.0004
    for i in range(NR):
        z=l[i]*LL; q=(z/.0052)%1; rip=(0 if GROB else .0009)*(np.abs(q-.5)<.30)*(l[i]>.07)*(l[i]<.92); wf=(0 if GROB else 1)*np.sin(a*6)*np.sin(z*2*np.pi/.016)*.00035; rr=r0[i]+rip+wf*(l[i]>.07)*(l[i]<.92); V.append(C[i]+np.cos(a)[:,None]*rr[:,None]*X[i]+np.sin(a)[:,None]*rr[:,None]*Y[i]); U.append(np.stack([a/(2*np.pi)*6,np.full(m+1,z*70)],1))
    V=np.concatenate(V);U=np.concatenate(U);F=np.array([q for i in range(NR-1) for j in range(m) for q in ([i*(m+1)+j,(i+1)*(m+1)+j,i*(m+1)+j+1],[i*(m+1)+j+1,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1])]); nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    if ((V[F].mean(1)-C[F[:,0]//(m+1)])*nn).sum()<0: F=F[:,::-1]
    rub.dazu(V,F,U,MATT((.017,.017,.018),.86)); GR=C
    lo(rohr(.236,.2475,7),(np.array([0,.12,.25,.75,.88,1]),[.0158,.0172,.0177,.0177,.0172,.0158]),(np.array([0,.12,.25,.75,.88,1]),[.0158,.0172,.0177,.0177,.0172,.0158]),26,2.0,MATT((.60,.17,.03),.32,.55),heb=.1); schraube(hart,at(.2415)+[0,.0135,.010],[0,.7,.6],.0032,.0045,MATT((.03,.03,.03),.3,.8))
    C,co=kugelende(rohr(.378,.381,2),.005); T_,X,Y=rahmen(C,[0,1,0]); rr=np.r_[.0172,.0174,.0174*co]; V,F,U=loft(C,X,Y,rr,rr,24); hart.dazu(V,F,U,MATT((.012,.012,.013),.45))
    # ---- Bremse: Schelle mit zwei Schrauben, Zylinder, Behälter mit Deckel, Drehpunkt, Griffweitenschraube
    c=at(.205); ring=(np.array([0,.12,.88,1]),[.0128,.0150,.0150,.0128]); lo([at(.1985),at(.2005),at(.2095),at(.2115)],ring,ring,24,2.0,SCHW)
    lo([c+[0,.0005,.012],c+[0,.002,.020],c+[0,.003,.027]],.0062,(np.array([0,.5,1]),[.0110,.0085,.0095]),16,3.2,SCHW,quer=(1,0,0))
    for dy in (.0125,-.0125): schraube(hart,c+[0,dy,.0155],[0,.15*np.sign(dy),1],.0027,.0042,MATT((.03,.03,.03),.3,.8))
    lo([c+[-.054,.002,.0275],c+[-.040,.003,.0290],c+[-.010,.003,.0305],c+[.014,.002,.0325],c+[.027,-.001,.0375],c+[.033,-.0015,.0400]],([0,.05,.25,.6,.85,1],[.0045,.0078,.0088,.0092,.0098,.0060]),([0,.05,.25,.6,.85,1],[.0045,.0075,.0082,.0086,.0088,.0055]),20,2.5,SCHW,n=26)
    lo([c+[-.045,.0095,.0290],c+[-.036,.0110,.0295],c+[-.012,.0115,.0305],c+[.006,.0105,.0318]],([0,.07,.93,1],[.0035,.0052,.0052,.0035]),([0,.07,.93,1],[.0060,.0098,.0098,.0060]),18,4.0,SCHW,n=14)
    lo([c+[-.041,.0168,.0295],c+[-.036,.0172,.0297],c+[-.012,.0177,.0306],c+[.0025,.0170,.0316]],([0,.08,.92,1],[.0008,.0014,.0014,.0008]),([0,.08,.92,1],[.0060,.0086,.0086,.0060]),18,4.5,MATT((.020,.020,.021),.62,.1),n=12)
    for dx in (-.0355,-.0035): schraube(hart,c+[dx,.0180,.0298+(dx+.0355)*.055],[0,1,.03],.0021,.0014,STAHL)
    hp=c+[.026,-.001,.040]; schraube(hart,hp+[0,.0075,0],[0,1,0],.0045,.0034,MATT((.05,.05,.052),.3,.8)); schraube(hart,hp-[0,.0085,0],[0,-1,0],.0045,.0030,MATT((.05,.05,.052),.3,.8))
    lo([c+[-.0555,.002,.0274],c+[-.0605,.002,.0268],c+[-.0660,.0015,.0262]],([0,.3,.31,1],[.0050,.0050,.0038,.0030]),([0,.3,.31,1],[.0050,.0050,.0038,.0030]),12,2.0,MATT((.04,.04,.042),.35,.7),n=8)
    # Hebel: breite Klinge für zwei Finger, vorn ein Haken nach außen, damit die Finger nicht abrutschen
    dr=lambda V:drehy(V,hp,MRUH+MZUG*zug); e=[c+[.026,-.001,.040],c+[.034,-.002,.050],c+[.055,-.004,.058],c+[.080,-.004,.056],c+[.100,-.003,.0515],c+[.114,-.002,.0535],c+[.121,-.001,.0575]]
    C=lo(e,([0,.10,.25,.5,.85,.96,1],[.0088,.0078,.0062,.0066,.0072,.0062,.0040]),([0,.10,.25,.5,.85,1],[.0056,.0050,.0040,.0036,.0034,.0028]),18,3.0,ALU,n=38,heb=1,f=dr); HEB=dr(C)
    schraube(hart,dr([c+[.040,-.003,.0475]])[0],[-.25,0,-1],.0026,.0060,MATT((.03,.03,.03),.35,.6))
    # ---- Schaltgriff unter dem Lenker: Gehäuse, Deckel, Daumenhebel (fahrerseitig), kleiner Zughebel (vorn)
    s0=len(hart.V); c2=at(.183); lo([at(.1775)+[0,0,0],at(.1790),at(.1870),at(.1885)],ring,ring,22,2.0,SCH2)
    lo([c2+[0,-.010,.002],c2+[0,-.016,.001]],.0070,.0100,14,3.2,SCH2,quer=(1,0,0))
    lo([c2+[-.026,-.0205,.002],c2+[-.018,-.0215,.0005],c2+[.004,-.0225,-.001],c2+[.020,-.0220,.000]],([0,.10,.5,.92,1],[.0045,.0068,.0078,.0074,.0045]),([0,.10,.5,.92,1],[.0075,.0135,.0165,.0145,.0085]),22,3.2,SCHW,n=18)
    lo([c2+[-.012,-.0142,-.0015],c2+[-.008,-.0136,-.0015],c2+[.008,-.0140,-.0015],c2+[.012,-.0150,-.0015]],([0,.15,.85,1],[.0010,.0016,.0016,.0010]),([0,.15,.85,1],[.0070,.0112,.0112,.0070]),18,2.6,MATT((.022,.022,.024),.45,.4),n=10)
    lo([c2+[-.026,-.0205,.004],c2+[-.032,-.0200,.0065],c2+[-.040,-.0185,.0100]],([0,.4,.41,1],[.0048,.0046,.0036,.0030]),([0,.4,.41,1],[.0048,.0046,.0036,.0030]),12,2.0,MATT((.03,.03,.032),.4,.5),n=9)
    q=c2+[.002,-.0290,-.003]; dg=lambda V:drehy(V,q,-SGROSS*gross); lo([q+[0,.0012,0],q+[0,-.0050,0]],.0080,.0080,18,2.0,SCH2,quer=(1,0,0)); schraube(hart,q-[0,.0050,0],[0,-1,0],.0040,.0016,STAHL)
    G=lo([q+[.004,-.002,-.007],q+[.014,-.002,-.0185],q+[.028,-.001,-.0270],q+[.043,.001,-.0310],q+[.056,.003,-.0320]],([0,.25,.5,.62,.9,1],[.0022,.0024,.0042,.0078,.0085,.0050]),([0,.25,.6,.9,1],[.0055,.0042,.0021,.0021,.0014]),16,3.0,SCH2,n=26,heb=.25,f=dg); GROSS=dg(G)
    for i in range(0 if GROB else 4): p=q+[.0385+i*.0045,.0003+i*.0006,-.0325-.0010*i]; lo([p+[0,-.0058,0],p+[0,.0058,0]],.0009,.0009,6,2.0,MATT((.030,.030,.032),.7),quer=(1,0,0),heb=.25,f=dg)
    q2=c2+[.004,-.0262,.004]; dk=lambda V:drehy(V,q2,SKLEIN*klein)
    K_=lo([q2+[.004,0,.004],q2+[.014,.000,.0145],q2+[.030,.001,.0205],q2+[.052,.004,.0215],q2+[.0655,.006,.0195]],([0,.3,.58,.9,1],[.0020,.0024,.0052,.0060,.0036]),([0,.3,.6,.9,1],[.0046,.0034,.0021,.0020,.0013]),14,3.0,SCH2,n=24,heb=.35,f=dk); KLEIN=dk(K_)
    nurrechts(hart,s0,len(hart.V))
    # Leitungen
    for a0,zi in ((c+[-.066,.0015,.0262],[.016,.905,.468]),(c2+[-.040,-.0185,.0100],[.024,.900,.462])):
        s0=len(hart.V)
        a0=np.array(a0);zi=np.array(zi); L_,_=kurve([a0,a0+[-.020,.0,.010],(a0+zi)/2+[-.004,.006,.052],zi+[.004,.010,.030],zi],20 if GROB else 30); T_,X,Y=drehmin(L_,[0,1,0]); V,F,U=loft(L_,X,Y,.0025,.0025,5 if GROB else 10); hart.dazu(V,F,U,MATT((.010,.010,.011),.45))
        if zi[0]>.02: nurrechts(hart,s0,len(hart.V))
    return dict(tape=None,rub=rub.fertig(),hart=hart.fertig(),bar=B,griff=GR,hebel=HEB,gross=GROSS,klein=KLEIN,mitte=np.array([0,.995,.425]))
ALLE={'road':lambda:lenker('road'),'gravel':lambda:lenker('gravel'),'mtb':mtb,'road_b':lambda:lenker('road',1.0),'mtb_b':lambda:mtb(1.0),'mtb_g':lambda:mtb(0,1.0),'mtb_k':lambda:mtb(0,0,1.0),'road_g':lambda:lenker('road',0,1.0),'road_k':lambda:lenker('road',0,0,1.0),'gravel_g':lambda:lenker('gravel',0,1.0),'gravel_k':lambda:lenker('gravel',0,0,1.0),'road_o':lambda:ohne(lenker('road'))}   # _b = Bremse gezogen (nur zum Lösen der Griffe)
if __name__=='__main__':
    import pickle; D={k:f() for k,f in ALLE.items()}; pickle.dump(D,open('/tmp/arm/cockpit.pkl','wb')); 
    for k,d in D.items(): print(k,{q:(len(v['V']),len(v['F'])) for q,v in d.items() if isinstance(v,dict)})
