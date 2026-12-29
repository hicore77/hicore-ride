from opt import *
# Griff: p Handgelenk, A Achse, N Handrücken, Finger (Grund,Mittel,End,Spreizung,(fest,fest,fest)), Daumen ((rx,ry,rz) im Handrahmen, Grund, End)
GR={
 'hoods':dict(p=(.2486,.924,.557),A=(-.04,.02,1),N=(.52,.85,.03),wolb=(0,0,4,8),frei=.008,F={2:(24,46,30,-8),3:(22,56,36,6),4:(38,62,45,2),5:(50,52,40,0)},D=((34,16,0),10,25),ziel={2:((.190,.880,.690),12),3:((.210,.862,.708),40),4:((.206,.856,.672),12),5:((.206,.848,.640),12),1:((.188,.882,.640),30)}),
 'tops':dict(p=(.138,.912,.418),A=(-.05,-.10,1),N=(.05,1,.12),wolb=(0,0,3,6),frei=.015,vor={2:8,3:8,4:8,5:8},F={2:(52,50,30,2),3:(55,50,30,0),4:(56,52,30,-2),5:(56,52,30,-6)},D=((30,14,0),15,20),kontakt={2:(2,3),3:(2,3),4:(2,3),5:(2,3),1:(3,)},ziel={1:((.098,.850,.505),40)}),
 'drops':dict(p=(.2485,.816,.507),A=(-.05,-.45,.9),N=(.85,.5,.1),wolb=(0,0,4,8),frei=.02,F={2:(40,60,40,-2),3:(50,60,45,-2),4:(55,70,50,0),5:(50,70,50,-6)},D=((10,14,0),20,30),ziel={2:((.202,.764,.643),20),3:((.203,.754,.622),20),4:((.204,.747,.600),20),5:((.206,.742,.580),20),1:((.206,.786,.640),40)}),
 'griff':dict(p=(.325,1.058,.291),A=(-.08,-.08,1),N=(.12,1,.1),wolb=(0,0,3,6),frei=.02,F={2:(18,40,25,4),3:(44,78,45,0),4:(46,80,45,-2),5:(48,78,45,-6)},D=((40,18,0),25,30),kontakt={2:(3,),3:(2,3),4:(2,3),5:(2,3),1:(3,)},ziel={2:((.292,1.008,.484),90),3:((.306,1.001,.380),40),4:((.326,1.003,.377),40),5:((.346,1.005,.374),40),1:((.268,.999,.398),90)}),
}
def setze(t,n,G,fs,druck=-.0012,schieb=True):
    p=np.array(G['p'],float); FG={**G['F'],1:G['D'],'wolb':G.get('wolb',(0,0,0,0))}; idx=np.where(W[:,[BI['wrist.L']]+[BI[f'metacarpal{i}.L'] for i in range(1,5)]+[BI['finger1-1.L']]].sum(1)>.9)[0]; N=no(G['N'])
    if schieb:
        for _ in range(40):
            H=handziel(p,G['A'],G['N']); sd,_,_=fs(punkte(hand(H,FG),idx)); d=np.sort(sd)[:12].mean()
            if abs(d-druck)<.0002: break
            p=p-N*(d-druck)*.7
    H=handziel(p,G['A'],G['N']); FG=loese(H,FG,fs,frei=G.get('frei',())); print(t,n,'p',p.round(4),{f:tuple(np.round(FG[f][:3],0)) for f in (2,3,4,5)}); return dict(H=H,F=FG,M=hand(H,FG),p=p)
AUGE={'road':(0,1.385,-.055),'gravel':(0,1.447,-.095),'mtb':(0,1.520,-.115)}
def arm_ganz(t,g,dS=(.235,-.275,.045),pol=(.62,-.6,-.45)):
    S=np.array(AUGE[t])+dS; H=g['p']; lu,lf=LU,LF; D=np.linalg.norm(H-S); k=max(1,D/((lu+lf)*.975)); E=ik(S,H,lu*k,lf*k,pol); M,tw=armkette(S,E,H,g['H'][0] if False else g['H']); M.update(g['M']); S_=(M['upperarm01.L'][0],S-M['upperarm01.L'][0]@S0)
    for n in ('clavicle.L','shoulder01.L'): M[n]=(np.eye(3),S-S0)
    R=[M[n] for n in AB]+[(np.eye(3),S-S0)]; print('  Streckung',round(k,3),'Verdrehung',round(tw)); return haut(VB,W,R),R
def glatt_raus(X,fs,ziel=-.0002):
    sd,N,_=fs(X); q=(sd<ziel)&(sd>-.012); X=X.copy(); X[q]+=N[q]*(ziel-sd[q])[:,None]; return X,q.sum()
if __name__=='__main__':
    t=sys.argv[1]; n=sys.argv[2]; fs=fest(t); g=loesung(t,{**GR[n],'n':n},fs); X,R=arm_ganz(t,g); X[VH],q=glatt_raus(X[VH],fs); print('  gedrückt',q)
    idx=np.where(W[:,:NB].sum(1)>.5)[0]; ok=np.zeros(13380,bool); ok[idx]=True; q=ok[fv[(fv<13380).all(1)]].all(1); F=fv[(fv<13380).all(1)][q]; FU=fu[(fv<13380).all(1)][q]
    pickle.dump(dict(X=X,F=F,FU=FU,uv=uv,typ=t),open(f'/tmp/arm/g_{t}_{n}.pkl','wb'))
