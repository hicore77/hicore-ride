"""Alle Netze der Ich-Arme in Bindehaltung: Haut, Handschuh kurz/lang, Armling, Trikot, Jacke. Ergebnis netze.pkl"""
from bilder import *
from scipy.spatial import cKDTree; from stoff_ein import reg,hd,yk
D=pickle.load(open('binde.pkl','rb')); SI=pickle.load(open('stoff_ein.pkl','rb')); Tb=pickle.load(open('rumpf_T.pkl','rb')); XB=D['X']; sA=armlage(VB); arm=W[:,2:NB].sum(1)
q=(fv<13380).all(1); Fb=fv[q]; UVb=uv[fu[q]]; AW_=AW
handF=(hw>.02)[Fb].any(1)&(arm>.4)[Fb].all(1)&(UVb[:,:,1].max(1)<.21)
def netz_(Fk,Uk,hk,k=1,X=XB):
    """Unterteilen; Rückgabe Punkte, Ruhelage, Gewichte, UV je Ecke"""
    ii,F=np.unique(Fk,return_inverse=True); F=F.reshape(Fk.shape); S,F2,U2=fein(F,Uk,k,len(ii)); h2=np.repeat(hk,4**k); W2=S@W[ii]; W2/=W2.sum(1,keepdims=True); A=dict(X=S@X[ii],R=S@VB[ii],W=W2,ft=S@FT[ii],fi=FI[ii],hp=S@HP[ii]); return F2,U2,h2,A,S,ii
an_,_=arm_winkel(VB)
def armuv(R,F):
    a,s=arm_winkel(R); A=a[F]; A=A[:,:1]+(A-A[:,:1]+np.pi)%(2*np.pi)-np.pi; m=A.mean(1); A-= (np.round(m/(2*np.pi))*2*np.pi)[:,None]; return arm_uv(A,s[F])
def ecken(F,U,A,hide=None):
    """UV-Nähte auftrennen: eindeutige (Punkt,UV) -> Dreiecksnetz mit Attributen"""
    K=np.concatenate([F.reshape(-1,1),np.round(U.reshape(-1,2)*8192)],1); u,ia,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); return inv.ravel().reshape(F.shape),{**{k:v[F.ravel()[ia]] for k,v in A.items()},'uv':U.reshape(-1,2)[ia],'pt':F.ravel()[ia]}
def tri(F,U): return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]),np.concatenate([U[:,[0,1,2]],U[:,[0,2,3]]])
def saum(F,U,A,f,breit=.004,dick=.0005,tief=.0012):
    """an f=0 abschneiden, Rand leicht verdicken und nach innen umschlagen. f in Metern (negativ = bleibt)"""
    # je Ecke eigene Punkte, damit UV mitgeschnitten wird
    Fe,B=ecken(F,U,A); f=f[B['pt']]; k=[k for k in B if k not in('pt','fi')]; F3,A3,R=schnitt(Fe,f,[B[i].reshape(len(f),-1) for i in k]+[f[:,None]]); C=dict(zip(k,A3[:-1])); C['ft']=C['ft'][:,0]; f3=A3[-1][:,0]; C['W']=C['W']/C['W'].sum(1,keepdims=True)
    n=len(f3); wulst=np.clip(1+f3/breit,0,1); wulst=wulst*wulst*(3-2*wulst); C['X']=C['X']+C['N']*(wulst*dick)[:,None]; 
    if len(R):
        r=np.unique(R); neu=np.full(n,-1); neu[r]=n+np.arange(len(r)); Z=[np.concatenate([v,v[r]]) for v in C.values()]; C=dict(zip(C.keys(),Z)); C['X'][n:]-=C['N'][n:]*(tief+dick); C['um']=np.r_[np.zeros(n),np.ones(len(r))]; a,b=R[:,0],R[:,1]; F3=np.concatenate([F3,np.stack([a,neu[a],b],1),np.stack([b,neu[a],neu[b]],1)])
    else: C['um']=np.zeros(n)
    return F3,C
def fertig(F,C,name,OUT,glatt=True):
    kk=[k for k in C if k!='pt']; i,F=np.unique(F,return_inverse=True); F=F.reshape(-1,3); C={k:C[k][i] for k in kk}; a=C['X'][F]; fl=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1); F=F[fl>1e-11]; OUT[name]=dict(F=F,**C); print(name,len(i),'Punkte',len(F),'Dreiecke')
def normalen(X,F): return pnorm(X,F)
def deckel(F,C):
    """Halsöffnung mit Stoff schließen, leicht gewölbt (im echten Leben liegt hier das Kinn im Weg): eigener Rand, ein Zwischenring, Mitte; um=2 = Grundfarbe des Trikots"""
    r=np.where((C['um']>.5)&(C['W'][:,2:NB].sum(1)<.5))[0]; E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); S_=np.sort(E,axis=1); u,ia,cn=np.unique(S_,axis=0,return_index=True,return_counts=True); E=E[ia[cn==1]]; E=E[np.isin(E,r).all(1)]
    v=np.unique(E); k=len(v); n=len(C['X']); c=C['X'][v].mean(0)*[0,1,1]; hoch=[0,.007,.012]; X0=C['X'][v]; w=X0-c; w[:,1]=0; w/=np.maximum(np.linalg.norm(w,axis=1),1e-6)[:,None]; W0=np.zeros(NB+1); W0[-1]=1; neu={q:[C[q]] for q in C}
    for t,h,nq in ((0,hoch[0],.55),(.45,hoch[1],.28)):
        for q in C: neu[q].append(C[q][v].copy())
        neu['X'][-1]=X0*(1-t)+c*t+[0,h,0]; neu['N'][-1]=w*nq+[0,1,0]; neu['um'][-1][:]=2; neu['W'][-1][:]=W0
    for q in C: neu[q].append(C[q][v[:1]].copy())
    neu['X'][-1][:]=c+[0,hoch[2],0]; neu['N'][-1][:]=[0,1,0]; neu['um'][-1][:]=2; neu['W'][-1][:]=W0
    C={q:np.concatenate(neu[q]) for q in C}; p=np.searchsorted(v,E); a,b=p[:,1],p[:,0]; m=n+2*k
    return np.concatenate([F,np.stack([n+a,n+b,n+k+b],1),np.stack([n+a,n+k+b,n+k+a],1),np.stack([n+k+a,n+k+b,np.full(len(E),m)],1)]),C
OUT={}
XR=XB.copy()
# --- Haut: vom halben Oberarm bis zu den Fingerkuppen
m=((sA>.50)&(arm>.5))[Fb].all(1); F,U,h,A,_,_=netz_(Fb[m],UVb[m],handF[m]); A.pop('fi'); A['N']=normalen(A['X'],F); U=np.where(h[:,None,None],hand_uv(U),armuv(A['R'],F)); F3,U3=tri(F,U); Fe,C=ecken(F3,U3,A); C['um']=np.zeros(len(C['X'])); C['s']=armlage(C['R']); fertig(Fe,C,'haut',OUT)
# --- Handschuhe
fs=None
def huelle(m,e,hs=True): 
    F,U,h,A,_,_=netz_(Fb[m],UVb[m],handF[m]); A['fi']=None; A.pop('fi'); A['N']=normalen(A['X'],F); A['X']=A['X']+A['N']*e(A)[:,None]; A['N']=normalen(A['X'],F); U=hs_uv(U,h,A['R'],F) if hs else np.where(h[:,None,None],hand_uv(U),armuv(A['R'],F)); return (*tri(F,U),A)
m=((sA>1.80)&(arm>.5))[Fb].all(1); LFm=LF
def hs_uv(U,h,R,F):
    V=np.empty_like(U); H=hand_uv(U); V[...,0]=(H[...,0]*1024-384)/640; V[...,1]=((1-H[...,1])*1024-384)/640; a,s=arm_winkel(R); A=a[F]; A=A[:,:1]+(A-A[:,:1]+np.pi)%(2*np.pi)-np.pi; A-=(np.round(A.mean(1)/(2*np.pi))*2*np.pi)[:,None]; C=np.stack([((A/(2*np.pi)+.5)*380+6)/640,((s[F]-1.70)/.36*140+6)/640],-1); return np.where(h[:,None,None],V,C)
innen=lambda A:np.clip(-(A['N']@(D['M']['wrist.L'][0]@HN)),0,1)
F3,U3,A=huelle(m,lambda A:.0012-.0003*innen(A)); s=armlage(A['R']); f=np.maximum((1.945-s)*LF,np.where(A['ft']>.3,(A['ft']-.86)*.045,-1)); dau=cKDTree(VB).query(A['R'])[1]; ist1=FI[dau]==1; f=np.where(ist1&(A['ft']>.3),np.maximum((1.945-s)*LF,(A['ft']-1.05)*.032),f)
F4,C=saum(F3,U3,A,f,.004,.0005,.0016); C['s']=armlage(C['R']); fertig(F4,C,'kurz',OUT)
F3,U3,A=huelle(m,lambda A:.0019-.0005*innen(A)+.0010*np.exp(-((armlage(A['R'])-1.86)/.06)**2)); s=armlage(A['R']); F4,C=saum(F3,U3,A,(1.86-s)*LF,.006,.0007,.0022); C['s']=armlage(C['R']); fertig(F4,C,'lang',OUT)
# --- Armling
m=((sA>.45)&(arm>.5)&(hw<.7))[Fb].all(1); F3,U3,A=huelle(m,lambda A:np.full(len(A['X']),.0010),False); s=armlage(A['R']); F4,C=saum(F3,U3,A,np.maximum((s-1.935)*LF,(.60-s)*LU),.006,.0004,.0014); C['s']=armlage(C['R']); fertig(F4,C,'armling',OUT)
# --- Trikot und Jacke: Stofflage aus der Simulation (Rumpfrahmen) -> Radrahmen
MZ=np.array([0,0,.042])
def tr_uv(R,F,a2,side=0):
    """wie trikot_bild.py: Ärmel oben (0..220), Rumpf unten (220..512); Breite 0..256"""
    a,s=arm_winkel(R); aF=a2[F].mean(1)>.5; A=a[F]; A=A[:,:1]+(A-A[:,:1]+np.pi)%(2*np.pi)-np.pi; A-=(np.round(A.mean(1)/(2*np.pi))*2*np.pi)[:,None]; sf=np.where(s>0,s*.70/.82,s); u1=(A/(2*np.pi)+.5)*256; v1=np.clip((sf[F]+.32)/1.02*220,1,218.5)
    ph=np.arctan2(R[:,0],R[:,2]-MZ[2]); ph=np.clip(ph,0,np.pi); y=1.409+(R[:,1]-.616); t=1.50-y+1.0*np.hypot(R[:,0],R[:,2]-MZ[2]); print('   t',t[a2<.6].min().round(3),t[a2<.6].max().round(3)); u2=ph[F]/np.pi*256; v2=np.clip(220+(t[F]-.06)/.64*292,221.5,510.5); return np.stack([np.where(aF[:,None],u1,u2)/512,np.where(aF[:,None],v1,v2)/512],-1),aF
def jk_uv(R,F,a2):
    U,aF=tr_uv(R,F,a2); a,s=arm_winkel(R); v1=np.clip((s[F]+.32)/2.40*220,1,218.5)/512; U[...,1]=np.where(aF[:,None],v1,U[...,1]); return U,aF
hals=lambda R:(R[:,1]-(yk+.052)+.55*(R[:,2]-J0['clavicle.L'][2]+.02))
for n in ('trikot','jacke'):
    g=SI['kleid'][n]; X=pickle.load(open(f'stoff_{n}.pkl','rb')).astype(float); lim=1.04 if n=='trikot' else 2.10
    mk=reg&(hd<.5)&((sA<lim+.18)|(arm<.3)); Fg,Ug=bereich(mk); S,F2,U2=fein(Fg,Ug,1); ii=g['ii']; R=(S@VB)[ii]; W2=(S@W)[ii]; W2/=W2.sum(1,keepdims=True); FF=g['F']; X=(Tb[0]@X.T).T+Tb[1]; mitte=np.abs(R[:,0])<.0035; X[mitte,0]=0
    a2=W2[:,2:NB].sum(1); N=normalen(X,FF); N[mitte,0]=0; N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; U,aF=(tr_uv if n=='trikot' else jk_uv)(R,FF,a2); s=armlage(R); fa=(s-(.80 if n=='trikot' else 1.985))*(LU if n=='trikot' else LF); f=np.where(a2>.5,fa,-1.0); f=np.maximum(f,hals(R)-(.012 if n=='jacke' else 0)); A=dict(X=X,R=R,W=W2,N=N,ft=np.zeros(len(X)),hp=np.zeros((len(X),3))); F3,U3=tri(FF,U); F4,C=saum(F3,U3,A,f,.010,.0006,.0032 if n=='trikot' else .005); C['s']=armlage(C['R']); F4,C=deckel(F4,C); fertig(F4,C,n,OUT)
pickle.dump(OUT,open('netze.pkl','wb')); print('Rumpfversatz',Tb)
