from atlas import *
q=(fv<13380).all(1); Fb=fv[q]; UVb=uv[fu[q]]; hw=W[:,6:NB].sum(1); hm=(hw>.02)[Fb].any(1)&(W[:,2:NB].sum(1)>.4)[Fb].all(1)
# Handpunkte: Feld entlang der Finger (0 Grundgelenk .. 3 Spitze), Fingernummer
def finger_feld():
    fi=np.zeros(13380,int); ft=np.full(13380,-1.); 
    for f in range(1,6):
        w=W[:,[BI[f'finger{f}-{j}.L'] for j in (1,2,3)]]; sw=w.sum(1); P=[J0[f'finger{f}-{j}.L'] for j in (1,2,3)]+[T0[f'finger{f}-3.L']]; k=sw>.05; best=np.full(13380,1e9); t=np.zeros(13380)
        for j in range(3):
            d=P[j+1]-P[j]; L=np.linalg.norm(d); a_=((VB-P[j])@d)/L/L; ac=np.clip(a_,-.8 if j==0 else 0,1 if j<2 else 1.3); D=np.linalg.norm(VB-P[j]-ac[:,None]*d,axis=1); b_=D<best; best[b_]=D[b_]; t[b_]=(j+ac)[b_]
        s_=k&(sw>np.where(fi>0,W[np.arange(13380),0]*0+.0,0)); g=sw>=np.array([W[:,[BI[f'finger{f2}-{j}.L'] for j in (1,2,3)]].sum(1) for f2 in range(1,6)]).max(0)-1e-9; m_=k&g; fi[m_]=f; ft[m_]=t[m_]
    return fi,ft
FI,FT=finger_feld(); HP=(VB-H0)@HF/HSK      # Handkoordinaten: längs, Rücken, zum Daumen

if __name__=='__main__':
    R=640; res=int(round(R/(1-AW))); assert res==1024; hu=lambda U:hand_uv(U)
    src=np.asarray(Image.open('/tmp/mh/skin.png').convert('RGB')).astype(np.float32)/255; 
    def holen(U): x=U[...,0]*2048-.5; y=(1-U[...,1])*2048-.5; return np.stack([mc(src[...,k],[y,x],order=3,mode='nearest') for k in range(3)],-1).clip(0,1)
    # --- Hand
    FH=Fb[hm]; UH=UVb[hm]; T3=lambda A:np.concatenate([A[:,[0,1,2]],A[:,[0,2,3]]]); P=T3(hu(UH)); inh=(UH.reshape(len(UH),-1)[:,1::2].max(1)<.21); P=T3(hu(UH[inh])); at=np.concatenate([VB,NV,FT[:,None],FI[:,None].astype(float),HP],1); A_=np.concatenate([T3(UH[inh]),at[T3(FH[inh])]],2); I,M=raster(P,A_,1024,None); I=rand_fuellen(I,M); hand_teil=np.zeros((1024,1024),bool); hand_teil[1024-0-R-0:, :]=True
    yy,xx=np.mgrid[0:1024,0:1024]; HREG=(xx>=int(AW*1024))&(yy>=1024-(1024-int(AW*1024))) if False else (xx>=int(AW*1024))
    col=holen(I[...,:2]); pos=I[...,2:5]; nor=I[...,5:8]; ft=I[...,8]; fi=np.round(I[...,9]); hp=I[...,10:13]; ruecken=(nor@HN); 
    lum=col@[.3,.59,.11]; hoch=(lum-gf(lum,7))*1.0
    # --- Arm zylindrisch
    s_a=SV1-(yy+.5)/1024*(SV1-SV0) if False else (1-(1-(yy+.5)/1024))*(SV1-SV0)+SV0; u_a=(((xx+.5)/1024-.006)/(AW-.012)-.5)*2*np.pi
    am=(W[:,2:NB].sum(1)>.3)&(VB[:,0]>0)&(hw<.9); Fa=Fb[am[Fb].all(1)]; Ua=UVb[am[Fb].all(1)]; an,sl=arm_winkel(VB); Aa=an[Fa]; ref=Aa[:,:1]; Aa=ref+(Aa-ref+np.pi)%(2*np.pi)-np.pi; 
    Pl=[];Al=[]
    for sh in (-2*np.pi,0,2*np.pi): Pl.append(T3(arm_uv(Aa+sh,sl[Fa]))); Al.append(np.concatenate([T3(Ua),at[T3(Fa)]],2))
    Pl=np.concatenate(Pl);Al=np.concatenate(Al); k=(Pl[:,:,0].max(1)>-.01)&(Pl[:,:,0].min(1)<AW+.01); I2,M2=raster(Pl[k],Al[k],1024,None); I2=rand_fuellen(I2,M2); ca=holen(I2[...,:2]); ca=np.stack([gf(ca[...,k],1.2) for k in range(3)],-1)
    A=~HREG; col=np.where(A[...,None],ca,col); hoch=np.where(A,0,hoch)
    # Hautton: sonnengebräunt, Trikotrand oben heller; feine Flecken, Poren, Adern
    tan=np.where(A,np.clip((s_a-.62)/.05,0,1),1.0); ton=np.array([.86,.84,.83]); col=col*(1-tan[...,None]*(1-ton))*np.array([1.0,.975,.965])
    fl=rausch(1024,9,1)*.018+rausch(1024,30,2)*.022+rausch(1024,2.2,3)*.012; col*=(1+fl)[...,None]; rot=rausch(1024,22,4)*.015; col[...,0]*=1+rot; col[...,1]*=1-rot*.6
    r=np.random.default_rng(7); spr=np.zeros((1024,1024)); 
    for _ in range(420): x,y=r.integers(0,384),r.integers(300,1024); spr[y,x]=r.uniform(.3,1)
    spr=gf(spr,1.1); spr/=spr.max(); col*=(1-spr[...,None]*np.array([.16,.26,.32])*A[...,None])
    ader=np.zeros((1024,1024)); 
    def linie(pts,b,st):
        global ader
        pts=np.array(pts,float); t=np.linspace(0,len(pts)-1,900); X=np.stack([mc(pts[:,k],[t],order=3,mode='nearest') for k in range(2)],1); g=np.zeros((1024,1024)); xi=X.round().astype(int).clip(0,1023); g[xi[:,1],xi[:,0]]=1; g=gf(g,b); ader=np.maximum(ader,g/g.max()*st)
    def su(s,u): return ((u/(2*np.pi)+.5)*(AW-.012)*1024+6,(s-SV0)/(SV1-SV0)*1024)
    for w0 in ([(1.02,.9),(1.2,.7),(1.4,.95),(1.6,.55),(1.8,.65),(2.1,.45)],[(1.15,-.3),(1.35,-.05),(1.55,-.28),(1.75,.0),(2.12,-.1)],[(.7,1.5),(1.0,1.75),(1.3,1.5),(1.6,1.7),(1.9,1.4),(2.1,1.2)],[(1.4,.95),(1.55,1.25),(1.75,1.2),(1.95,1.4)],[(1.55,-.28),(1.7,-.6),(1.95,-.75),(2.12,-.7)]): linie([su(*p) for p in w0],2.6,1)
    # Handrücken: Adern über Feld (längs hp0, quer hp2)
    l,qv=hp[...,0],hp[...,2]; d=np.zeros((1024,1024))
    for a0,a1,a2,k in ((.012,.018,.010,1),(-.006,-.012,-.018,1.2),(-.022,-.030,-.036,.9),(.030,.024,.030,.7)):
        z=np.interp(l,[.0,.05,.10],[a0,a1,a2])+.0025*np.sin(l*95+a0*500); d=np.maximum(d,np.exp(-((qv-z)/.0016)**2)*k*np.clip((l-.012)/.02,0,1)*np.clip((.098-l)/.02,0,1))
    ader=np.where(A,ader,d*np.clip((ruecken-.35)/.3,0,1)*(ft<.05)); sehnen=np.zeros((1024,1024))
    for f in (2,3,4,5): kf=(K[f]-H0)@HF/HSK; kf=np.array(kf); z=np.interp(l,[.03,kf[0]],[kf[2]*.35,kf[2]]); sehnen=np.maximum(sehnen,np.exp(-((qv-z)/.0030)**2)*np.clip((l-.045)/.03,0,1)*np.clip((kf[0]+.004-l)/.012,0,1))
    sehnen=np.where(A,0,sehnen*np.clip((ruecken-.35)/.3,0,1)); col=col*(1-ader[...,None]*np.array([.065,.03,.012])); 
    poren=rausch(1024,.8,5)*.35+rausch(1024,1.6,6)*.3; h=gf(hoch,.7)*22+ader*1.0+sehnen*1.3+poren*.16
    n=relief(h,1.0); Image.fromarray((col.clip(0,1)*255).astype(np.uint8)).save('haut.png'); Image.fromarray(n).save('haut_n.png')
    np.savez_compressed('handfeld.npz',I=I[:,384:][-640:] if False else I,HREG=HREG,M=M)
