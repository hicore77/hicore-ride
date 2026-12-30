"""Bremsgriff mit Fingern unter dem Hebel. python3 vor_hoods.py wc -> fg_wc.pkl (= fg_hoods.pkl), g_road_wc.pkl zum Ansehen (z_hand.py). Der Daumen startet aus der alten Lösung fg_hoods_506.pkl (ergebnis/). wa, wb usw. sind verworfene Versuche"""
from vor import *
b=GR['hoods']; K1={2:(2,3),3:(2,3),4:(3,),5:(3,),1:(2,3)}; TD=((.1905,.878,.690),18)
F0={2:(48,60,34,0),3:(48,60,32,0),4:(48,50,30,-2),5:(48,40,26,-6)}
Z1={(2,2):((.244,.862,.704),40),(2,3):((.222,.848,.700),60),(2,4):((.194,.848,.695),60),(3,2):((.247,.838,.700),40),(3,3):((.220,.829,.696),60),(3,4):((.191,.832,.691),60),(4,2):((.252,.821,.687),20),(4,3):((.241,.803,.685),30),(4,4):((.231,.780,.686),30),(5,2):((.258,.812,.670),15),(5,3):((.249,.797,.672),20),(5,4):((.238,.780,.676),20)}
Z2={**Z1,(4,2):((.250,.819,.692),30),(4,3):((.232,.808,.693),40),(4,4):((.206,.806,.690),40)}
GD=gelenke(pickle.load(open('/tmp/arm/fg_hoods_506.pkl','rb'))['M']); DS=np.array([0,.004,.002])
for Z in (Z1,Z2): Z.update({(1,j):(tuple(GD[(1,j)]+DS),50) for j in (2,3,4)})
V={
 'wa':(dict(p=(.264,.898,.588),A=(-.03,-.14,1),N=(.88,.46,.10)),Z1,{}),
 'wb':(dict(p=(.262,.905,.590),A=(-.06,-.22,1),N=(.82,.56,.10)),Z1,{}),
 'wc':(dict(p=(.264,.900,.588),A=(-.04,-.18,1),N=(.86,.50,.10)),Z2,{4:(2,3)}),
}
def los(n,laut=True):
    a,Z,kt=V[n]; fs=fest('road'); G={**b,**a,'F':F0,'n':n,'D':b['D']}; x,Hm,F=vorform(G,Z); M=hand(Hm,F); P=gelenke(M); print(n,'Vorform',{k:np.round((P[k]-np.array(z))*1000).astype(int).tolist() for k,(z,w) in Z.items()}); sd,_,_=fs(punkte(M,VH)); print('  vor: tiefster',(sd.min()*1000).round(1),(sd<-.002).sum())
    pm={f:X.mean(0) for f in (2,3,4,5) for X in [haut(VB[PAD[(f,3)]],W[PAD[(f,3)]],knochen_nur(M))]}
    G2={**G,'start':x,'F':{f:F[f] for f in (2,3,4,5)},'D':F[1],'p':tuple(Hm[0]@H0+Hm[1]),'natur':.35,'frei':.010,'kontakt':{**K1,**kt},'ziel':{**{f:(tuple(pm[f]),q) for f,q in ((2,18),(3,18),(4,10),(5,8))},1:TD},'dreh':10}
    for it,dk in ((12,.004),(14,.002),(22,.001)): g=loesung('road',G2,fs,it=it,dick=dk,laut=dk<.002); G2['start']=g['x']
    print(n,wink(g)); return g,fs
if __name__=='__main__':
    n=sys.argv[1]; g,fs=los(n); pickle.dump(g,open(f'/tmp/arm/fg_{n}.pkl','wb'))
    X,R=arm_ganz('road',g); X[VH],q=glatt_raus(X[VH],fs); print('  gedrückt',q)
    for f in (2,3,4,5,1): print('  Kuppe',f,X[PAD[(f,3)]].mean(0).round(3))
    idx=np.where(W[:,:NB].sum(1)>.5)[0]; ok=np.zeros(13380,bool); ok[idx]=True; m=(fv<13380).all(1); q=ok[fv[m]].all(1); pickle.dump(dict(X=X,F=fv[m][q],FU=fu[m][q],uv=uv,typ='road'),open(f'/tmp/arm/g_road_{n}.pkl','wb'))
