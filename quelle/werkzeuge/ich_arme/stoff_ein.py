"""Daten für die Stoffsimulation: Körper und Kleid in Stufen von Ruheform zu Bindehaltung (im Rahmen des Rumpfs)"""
from haltung import *; from netz import *
B=pickle.load(open('binde.pkl','rb')); T=(B['T'][0],B['T'][1]+np.array([0,-.035,-.065])); inv=lambda A:(A[0].T,-A[0].T@A[1]); Ti=inv(T); Z=[mal(Ti,x) for x in liste(B['M'],B['T'])]; Z[-1]=(np.eye(3),np.zeros(3))
D1=np.array([dq(np.eye(3),np.zeros(3)) for _ in Z]); D2=np.array([dq(R,t) for R,t in Z]); D2*=np.sign((D1*D2)[:,:1].clip(1e-9)); 
def stufe(t,V,W_):
    D=D1*(1-t)+D2*t; D/=np.linalg.norm(D[:,:4],axis=1)[:,None]; piv=W_.argmax(1); s=np.sign(D[piv,:4]@D[:,:4].T); s[s==0]=1; Q=(W_*s)@D; n=np.linalg.norm(Q[:,:4],axis=1)[:,None]; Q/=n; r,d=Q[:,:4],Q[:,4:]; w,v=r[:,:1],r[:,1:]; dw,dv=d[:,:1],d[:,1:]; X=V+2*np.cross(v,np.cross(v,V)+w*V); return X+2*(w*dv-dw*v+np.cross(v,dv))
q=(fv<13380).all(1); Fb=fv[q]; UVb=uv[fu[q]]
# Lage entlang des Arms: s = 0 Schulter .. 1 Ellbogen .. 2 Handgelenk
def armlage(V):
    d1=no(E0-S0); d2=no(H0-E0); a=(V-S0)@d1/LU; b=(V-E0)@d2/LF; return np.where((V-E0)@no(d1+d2)<0,np.minimum(a,1),1+np.maximum(b,0))
arm=W[:,2:NB].sum(1); hd=W[:,6:NB].sum(1)
yk=J0['clavicle.L'][1]; print('Hals',yk, J0['clavicle.L'], 'S0',S0)
reg=(VB[:,0]>-.004)&(VB[:,1]<yk+.10)&((VB[:,1]>yk-.42)|(arm>.25))   # Rumpf+Arm links, ohne Hand/Kopf
def bereich(m): return Fb[m[Fb].all(1)],UVb[m[Fb].all(1)]
def fein(F,U,k,n=13380):
    S=sp.eye(n).tocsr(); 
    for _ in range(k): s,F=cc(F,S.shape[0]); S=(s@S).tocsr(); U=cc_uv(U)
    return S,F,U
if __name__=='__main__':
    T_ST=16; Fk,Uk=bereich(reg|((VB[:,0]>-.05)&(VB[:,1]<yk+.12)&(VB[:,1]>yk-.55)&(VB[:,0]<.17))|(arm>.02)); K=[stufe(1,VB,W)]; ii,Fi=np.unique(Fk,return_inverse=True); Fi=Fi.reshape(Fk.shape); K=[k[ii] for k in K]
    out=dict(koerper=K,FK=Fi,kleid={})
    hals=VB[:,1]-(yk+.035)-(-.55)*(VB[:,2]-J0['clavicle.L'][2]+.02)    # Kragenlinie, hinten höher
    for n,lim,e_r,e_a in (('trikot',1.04,.0035,.0045),('jacke',2.10,.0080,.0100)):
        s=armlage(VB); mk=reg&(hd<.5)&((s<lim+.18)|(arm<.3)); Fg,Ug=bereich(mk); S,F2,U2=fein(Fg,Ug,1); V2=S@VB; W2=S@W; W2/=W2.sum(1,keepdims=True); ii,Fj=np.unique(F2,return_inverse=True); Fj=Fj.reshape(F2.shape); V2=V2[ii]; W2=W2[ii]; N2=pnorm(V2,Fj); s2=armlage(V2); a2=W2[:,2:NB].sum(1)
        e=e_r+(e_a-e_r)*np.clip(a2*1.5,0,1); 
        if n=='jacke': e=e*np.interp(s2,[0,1.7,1.93,2.1],[1,1,.45,.35]); e+=.004*np.exp(-((s2-1)/.25)**2)*a2
        G=V2+N2*e[:,None]; kk=B['I']['k']*(1.0 if n=='trikot' else 1.05)-1; RU=G+(no(E0-S0)*(kk*np.clip(s2,0,1)*LU)[:,None]+no(H0-E0)*(kk*np.clip(s2-1,0,1.2)*LF)[:,None])*np.clip(a2*1.2,0,1)[:,None]; EE=np.concatenate([Fj[:,[0,1]],Fj[:,[1,2]],Fj[:,[2,3]],Fj[:,[3,0]]]); KK=np.sort(EE,axis=1); u,c=np.unique(KK,axis=0,return_counts=True); rand=np.zeros(len(G),bool); rand[u[c==1].ravel()]=True
        pin=np.zeros(len(G)); pin[rand&((a2<.5)|(s2>1.6))]=1; pin[(G[:,0]<.006)]=1
        if n=='jacke': pin[(s2>1.96)&(a2>.5)]=1
        out['kleid'][n]=dict(K=[stufe(1,G,W2)],F=Fj,pin=pin,ii=ii,rest=RU); print(n,len(G),len(Fj),int(pin.sum()))
    pickle.dump(out,open('stoff_ein.pkl','wb')); pickle.dump(T,open('rumpf_T.pkl','wb'))
