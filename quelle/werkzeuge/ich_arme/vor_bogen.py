"""Lenkerbogen mit wenig geknicktem Handgelenk. python3 vor_bogen.py yc -> fg_yc.pkl (= fg_bogen.pkl)"""
from vor_hoods import *
B9=GR['bogen']
ZB={(2,2):((.246,.872,.620),40),(2,3):((.238,.847,.625),50),(2,4):((.212,.835,.624),60),(3,2):((.247,.847,.612),40),(3,3):((.224,.833,.607),60),(3,4):((.196,.838,.604),60),(4,2):((.249,.838,.597),30),(4,3):((.225,.833,.590),50),(4,4):((.197,.839,.585),50),(5,2):((.250,.826,.584),20),(5,3):((.236,.826,.577),30),(5,4):((.215,.833,.570),30)}
def zb(dz=0,dy=0,dt=0): return {**{k:((z[0],z[1]+dy,z[2]+dz),w) for k,(z,w) in ZB.items()},**{(1,j):(tuple(GD[(1,j)]+np.array([.003,-.007,-.055+dt])),40) for j in (2,3,4)}}
F9={2:(40,50,40,0),3:(50,60,36,0),4:(56,60,32,-2),5:(60,50,26,-6)}
VV_={'ya':(dict(p=(.262,.905,.505),A=(-.03,-.36,1),N=(.84,.52,.16)),zb()),'yb':(dict(p=(.262,.912,.497),A=(-.03,-.30,1),N=(.74,.66,.16)),zb(-.008,.002)),'yc':(dict(p=(.258,.915,.492),A=(-.06,-.22,1),N=(.62,.78,.12)),zb(-.012,.004,-.006))}
def los9(n):
    a,Z=VV_[n]; fs=fest('road'); G={**B9,**a,'F':F9,'n':n,'D':GR['hoods']['D']}; x,Hm,F=vorform(G,Z); M=hand(Hm,F); P=gelenke(M); print(n,'Vorform',{k:np.round((P[k]-np.array(z))*1000).astype(int).tolist() for k,(z,w) in Z.items()},wink(dict(H=Hm))); sd,_,_=fs(punkte(M,VH)); print('  vor: tiefster',(sd.min()*1000).round(1),(sd<-.002).sum())
    pm={f:haut(VB[PAD[(f,3)]],W[PAD[(f,3)]],knochen_nur(M)).mean(0) for f in (1,2,3,4,5)}
    G2={**G,'start':x,'F':{f:F[f] for f in FN_},'D':F[1],'p':tuple(Hm[0]@H0+Hm[1]),'natur':.35,'frei':.010,'dreh':10,'kontakt':{2:(3,),3:(2,3),4:(2,3),5:(3,),1:(2,3)},'ziel':{f:(tuple(pm[f]),q) for f,q in ((2,14),(3,14),(4,12),(5,8),(1,10))}}
    for it,dk in ((12,.004),(14,.002),(22,.001)): g=loesung('road',G2,fs,it=it,dick=dk,laut=dk<.002); G2['start']=g['x']
    print(n,wink(g)); return g,fs
FN_=(2,3,4,5)
n=sys.argv[1]; g,fs=los9(n); pickle.dump(g,open(f'/tmp/arm/fg_{n}.pkl','wb')); X,R=arm_ganz('road',g); X[VH],q=glatt_raus(X[VH],fs); print('  gedrückt',q)
idx=np.where(W[:,:NB].sum(1)>.5)[0]; ok=np.zeros(13380,bool); ok[idx]=True; m=(fv<13380).all(1); q=ok[fv[m]].all(1); pickle.dump(dict(X=X,F=fv[m][q],FU=fu[m][q],uv=uv,typ='road'),open(f'/tmp/arm/g_road_{n}.pkl','wb'))
