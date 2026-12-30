from opt import *
def gp(k2,A,N):
    '''Handgelenk so, dass das Zeigefinger-Grundgelenk bei k2 liegt'''
    R=fr(A,N)@HF.T; return tuple(np.array(k2,float)-R@(K[2]-H0))
# Griff: p Handgelenk, A Achse, N Handrücken, Finger (Grund,Mittel,End,Spreizung,(fest,fest,fest)), Daumen ((rx,ry,rz) im Handrahmen, Grund, End)
GR={
 # Bindehaltung der Netze und Stoffe (Bremsgriff bis 0.492.0), nur für haltung.py: nicht ändern, sonst müssen Stoffe und Netze neu gerechnet werden
 'binde':dict(p=(.2486,.924,.557),A=(-.04,.02,1),N=(.52,.85,.03),wolb=(0,0,4,8),frei=.008,F={2:(24,46,30,-8),3:(22,56,36,6),4:(38,62,45,2),5:(50,52,40,0)},D=((34,16,0),10,25),ziel={2:((.190,.880,.690),12),3:((.210,.862,.708),40),4:((.206,.856,.672),12),5:((.206,.848,.640),12),1:((.188,.882,.640),30)}),
 'hoods':dict(p=(.246,.893,.574),A=(.10,-.10,1),N=(.88,.46,.06),wolb=(0,0,4,8),weg=(.022,.022,-.006),frei=.008,dreh=8,natur=0.45,auf={2:(-6,14,8,-2),3:(-4,14,8,0),4:(0,16,10,0),5:(4,18,10,-4)},Dauf=((0,0,0),0,4),F={2:(14,46,30,2),3:(24,48,32,0),4:(30,46,32,-3),5:(36,42,28,-6)},D=((30, 24, -10), 24, 22),kontakt={2:(2,3),3:(2,3),4:(2,3),5:(3,),1:(2,3)},ziel={2:((.212,.873,.7395),20),3:((.210,.851,.7365),20),4:((.212,.830,.7300),14),5:((.226,.812,.7180),9),1:((0.1905, 0.872, 0.688),25)}),
 # Bremse gezogen: löst bremse.py aus der Handhaltung von hoods, nur die Finger gehen mit
 'bogen':dict(p=(0.214, 0.89, 0.462),A=(0.28, -0.1, 1),N=(0.66, 0.75, 0.0),wolb=(0,0,4,8),weg=(0.034, 0.006, -0.008),frei=.010,dreh=8,natur=0.9,auf={2:(24,34,20,2),3:(30,40,24,0),4:(34,44,26,0),5:(36,44,26,-4)},Dauf=((0,0,0),0,4),F={2:(30,46,28,4),3:(42,54,34,0),4:(48,56,34,0),5:(50,54,32,-6)},D=((26,18,0),12,16),kontakt={2:(3,),3:(2,3),4:(2,3),5:(3,),1:(3,)},ziel={2:((.223,.850,.606),10),3:((.211,.846,.592),12),4:((.203,.845,.572),12),5:((.197,.845,.552),8),1:((.190,.866,.568),20)}),
 'tops':dict(p=(.118,.912,.418),A=(-.08,-.10,1),N=(.05,1,.12),wolb=(0,0,3,6),weg=(.0,.030,-.004),frei=.010,dreh=5,auf={2:(-6,14,8,-2),3:(-4,14,8,0),4:(0,16,10,0),5:(4,18,10,-4)},Dauf=((0,0,0),0,4),F={2:(50,50,32,2),3:(52,52,34,0),4:(54,52,34,-2),5:(54,52,32,-6)},D=((30,14,0),15,20),kontakt={2:(2,3),3:(2,3),4:(2,3),5:(2,3),1:(3,)},ziel={2:((.072,.843,.524),12),3:((.096,.843,.522),14),4:((.120,.843,.522),14),5:((.144,.844,.522),10),1:((.074,.852,.505),30)}),
 'drops':dict(p=(.2545,.822,.567),A=(-.05,-.45,.9),N=(.93,.35,.1),wolb=(0,0,4,8),weg=(.032,.004,-.012),frei=.012,dreh=5,auf={2:(-6,14,8,-2),3:(-4,14,8,0),4:(0,16,10,0),5:(4,18,10,-4)},Dauf=((0,0,0),0,4),F={2:(44,58,40,2),3:(48,62,42,0),4:(52,66,44,0),5:(50,62,40,-6)},D=((16,14,0),16,20),kontakt={2:(2,3),3:(2,3),4:(2,3),5:(2,3),1:(3,)},ziel={2:((.198,.792,.676),14),3:((.200,.772,.664),14),4:((.201,.755,.643),14),5:((.203,.742,.622),10),1:((.199,.806,.655),24)}),
 'griff':dict(p=(.325,1.058,.291),A=(-.08,-.08,1),N=(.12,1,.1),wolb=(0,0,3,6),frei=.02,F={2:(6,46,34,4),3:(44,78,45,0),4:(46,80,45,-2),5:(48,78,45,-6)},D=((40,18,0),25,30),kontakt={2:(3,),3:(2,3),4:(2,3),5:(2,3),1:(3,)},ziel={2:((.287,1.005,.4700),60),3:((.306,1.001,.380),40),4:((.326,1.003,.377),40),5:((.346,1.005,.374),40),1:((.268,.999,.398),90)}),
 'griffb':dict(p=(.325,1.058,.291),A=(-.08,-.08,1),N=(.12,1,.1),wolb=(0,0,3,6),frei=.02,F={2:(6,46,34,4),3:(44,78,45,0),4:(46,80,45,-2),5:(48,78,45,-6)},D=((40,18,0),25,30),kontakt={2:(3,),3:(2,3),4:(2,3),5:(2,3),1:(3,)},ziel={2:((.287,1.005,.4580),60),3:((.306,1.001,.380),40),4:((.326,1.003,.377),40),5:((.346,1.005,.374),40),1:((.268,.999,.398),90)}),
}
def setze(t,n,G,fs,druck=-.0012,schieb=True):
    p=np.array(G['p'],float); FG={**G['F'],1:G['D'],'wolb':G.get('wolb',(0,0,0,0))}; idx=np.where(W[:,[BI['wrist.L']]+[BI[f'metacarpal{i}.L'] for i in range(1,5)]+[BI['finger1-1.L']]].sum(1)>.9)[0]; N=no(G['N'])
    if schieb:
        for _ in range(40):
            H=handziel(p,G['A'],G['N']); sd,_,_=fs(punkte(hand(H,FG),idx)); d=np.sort(sd)[:12].mean()
            if abs(d-druck)<.0002: break
            p=p-N*(d-druck)*.7
    H=handziel(p,G['A'],G['N']); FG=loese(H,FG,fs,frei=G.get('frei',())); print(t,n,'p',p.round(4),{f:tuple(np.round(FG[f][:3],0)) for f in (2,3,4,5)}); return dict(H=H,F=FG,M=hand(H,FG),p=p)
AUGE={'road_b':(0,1.385,-.055),'road_o':(0,1.385,-.055),'mtb_b':(0,1.520,-.115),'road':(0,1.385,-.055),'gravel':(0,1.447,-.095),'mtb':(0,1.520,-.115)}
def arm_ganz(t,g,dS=(.235,-.275,.045),pol=(.62,-.6,-.45)):
    S=np.array(AUGE[t])+dS; H=g['p']; lu,lf=LU,LF; D=np.linalg.norm(H-S); k=max(1,D/((lu+lf)*.975)); E=ik(S,H,lu*k,lf*k,pol); M,tw=armkette(S,E,H,g['H'][0] if False else g['H']); M.update(g['M']); S_=(M['upperarm01.L'][0],S-M['upperarm01.L'][0]@S0)
    for n in ('clavicle.L','shoulder01.L'): M[n]=(np.eye(3),S-S0)
    R=[M[n] for n in AB]+[(np.eye(3),S-S0)]; print('  Streckung',round(k,3),'Verdrehung',round(tw)); return haut(VB,W,R),R
def glatt_raus(X,fs,ziel=-.0002):
    sd,N,_=fs(X); q=(sd<ziel)&(sd>-.012); X=X.copy(); X[q]+=N[q]*(ziel-sd[q])[:,None]; return X,q.sum()
if __name__=='__main__':
    t=sys.argv[1]; n=sys.argv[2]; fs=fest(t); g=(stufen if 'weg' in GR[n] else loesung)(t,{**GR[n],'n':n},fs); X,R=arm_ganz(t,g); X[VH],q=glatt_raus(X[VH],fs); print('  gedrückt',q)
    idx=np.where(W[:,:NB].sum(1)>.5)[0]; ok=np.zeros(13380,bool); ok[idx]=True; q=ok[fv[(fv<13380).all(1)]].all(1); F=fv[(fv<13380).all(1)][q]; FU=fu[(fv<13380).all(1)][q]
    pickle.dump(dict(X=X,F=F,FU=FU,uv=uv,typ=t),open(f'/tmp/arm/g_{t}_{n}.pkl','wb'))
