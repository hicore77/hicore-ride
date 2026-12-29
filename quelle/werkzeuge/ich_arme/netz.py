"""Catmull-Clark als dünn besetzte Matrix, UV je Ecke linear mitgeteilt; Schnitt an einer Höhenlinie; Umschlagsaum"""
import numpy as np, scipy.sparse as sp
def cc(F,n):
    """F (m,4) Vierecke; Rückgabe S (n2 x n), F2, und Zuordnung je neuer Ecke für UV"""
    m=len(F); E=np.stack([F,np.roll(F,-1,axis=1)],2).reshape(-1,2); K=np.sort(E,axis=1); U,inv,cnt=np.unique(K,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); ne=len(U)
    A=sp.csr_matrix((np.full(4*m,.25),(np.repeat(np.arange(m),4),F.ravel())),(m,n)); B=sp.csr_matrix((np.full(2*ne,.5),(np.repeat(np.arange(ne),2),U.ravel())),(ne,n))
    fe=np.repeat(np.arange(m),4); EF=sp.csr_matrix((np.ones(4*m),(inv,fe)),(ne,m)); innen=cnt==2; Dg=lambda v:sp.diags(v)
    Ep=Dg(innen*.5)@B+Dg(innen*.25)@(EF@A)+Dg((~innen)*1.0)@B
    val=np.bincount(F.ravel(),minlength=n).astype(float); eb=np.zeros(n); rand=np.unique(U[~innen]); isr=np.zeros(n,bool); isr[rand]=True
    VF=sp.csr_matrix((np.ones(4*m),(F.ravel(),fe)),(n,m)); Vv=sp.csr_matrix((np.ones(2*ne),(U.ravel(),np.repeat(np.arange(ne),2))),(n,ne)); ve=np.asarray(Vv.sum(1)).ravel(); q=np.where(isr|(val==0),1,val)
    Vi=Dg((~isr)/q/q)@(VF@A)+Dg((~isr)*2/q/np.maximum(ve,1))@(Vv@B)+Dg((~isr)*(q-3)/q)@sp.eye(n); br=U[~innen]; nb=np.bincount(br.ravel(),minlength=n); N2=sp.csr_matrix((np.ones(2*len(br)),(br.ravel(),br[:,::-1].ravel())),(n,n)); Vb=Dg(isr*.75)+Dg(isr*.25/np.maximum(nb,1))@N2; leer=val==0
    Vp=Vi+Vb; Vp=Dg(~leer*1.0)@Vp+Dg(leer*1.0); S=sp.vstack([Vp,Ep,A]).tocsr(); e=inv.reshape(m,4); fi=n+ne+np.arange(m); F2=np.empty((m,4,4),int)
    for k in range(4): F2[:,k]=np.stack([F[:,k],n+e[:,k],fi,n+e[:,(k-1)%4]],1)
    return S,F2.reshape(-1,4)
def cc_uv(UV):   # (m,4,2) -> (4m,4,2)
    m=len(UV); c=UV.mean(1); e=(UV+np.roll(UV,-1,axis=1))/2; O=np.empty((m,4,4,2))
    for k in range(4): O[:,k]=np.stack([UV[:,k],e[:,k],c,e[:,(k-1)%4]],1)
    return O.reshape(-1,4,2)
def dreiecke(F): return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def pnorm(V,F):
    if F.shape[1]==4: F=dreiecke(F)
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
def verdichte(attrs,F):
    """unbenutzte Punkte entfernen"""
    ii,inv=np.unique(F,return_inverse=True); return [a[ii] for a in attrs],inv.reshape(F.shape)
def schnitt(F,f,attrs):
    """behält f<=0; attrs Liste (n,k) werden an der Schnittkante linear gemischt. Dreiecke."""
    f=f.copy(); f[np.abs(f)<1e-7]=-1e-7; n=len(f); inn=f<0; c=inn[F].sum(1); out=[F[c==3]]; neu={}; ea=[]; eb=[]; et=[]
    def kante(a,b):
        k=(min(a,b),max(a,b)); 
        if k not in neu: neu[k]=n+len(ea); t=f[k[0]]/(f[k[0]]-f[k[1]]); ea.append(k[0]); eb.append(k[1]); et.append(t)
        return neu[k]
    G=[];R=[]
    for q in F[(c==1)|(c==2)]:
        i=inn[q]; 
        if i.sum()==1: k=int(np.where(i)[0][0]); a,b,d=q[k],q[(k+1)%3],q[(k+2)%3]; p,r=kante(a,b),kante(a,d); G.append((a,p,r)); R.append((p,r))
        else: k=int(np.where(~i)[0][0]); a,b,d=q[k],q[(k+1)%3],q[(k+2)%3]; p,r=kante(a,b),kante(a,d); G+=[(p,b,d),(p,d,r)]; R.append((r,p))
    F2=np.concatenate(out+([np.array(G)] if G else [])).astype(int); ea,eb,et=np.array(ea,int),np.array(eb,int),np.array(et)[:,None]
    A2=[np.concatenate([a,a[ea]*(1-et)+a[eb]*et]) if len(ea) else a for a in attrs]; return F2,A2,np.array(R,int)
