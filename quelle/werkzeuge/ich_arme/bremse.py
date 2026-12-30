"""Finger am Bremshebel (Hand liegt wie im Griff hoods): Zeige- und Mittelfinger vorn auf dem Hebel, Ring- und kleiner Finger bleiben am Griff. python3 bremse.py -> fg_bereit (Hebel in Ruhe), fg_bremse (gezogen)"""
from vor import *
from winkel import wink
g0=pickle.load(open('/tmp/arm/fg_hoods.pkl','rb')); alt=pickle.load(open('/tmp/arm/fg_hoods_506.pkl','rb')); FN=(2,3,4,5)
def loes(t,Z,start,ruhe,w45=.5,n='',dp=None):
    fs=fest(t); H=(g0['H'][0],g0['H'][1]+np.array(dp or (0,0,0))); ix=np.where(W[:,[BI[f'finger{f}-{j}.L'] for f in FN for j in (1,2,3)]].sum(1)>.6)[0]; ko=np.unique(np.concatenate([ix]+[PAD[(f,3)] for f in FN])); pos={v:i for i,v in enumerate(ko)}; S=np.array([pos[v] for v in ix]); PD={f:np.array([pos[v] for v in PAD[(f,3)]]) for f in FN}
    lo=np.concatenate([[l[0] for l in LIM[f]] for f in FN])/30; hi=np.concatenate([[l[1] for l in LIM[f]] for f in FN])/30; x=np.clip(np.concatenate([start[f][:4] for f in FN]).astype(float)/30,lo+1e-3,hi-1e-3); xr=np.concatenate([ruhe[f][:4] for f in FN])/30
    for dk,wz,it in ((.004,.4,12),(.002,.8,14),(.0008,1,30)):
        def f(x):
            F={**g0['F'],**{q:tuple(x[4*i:4*i+4]*30) for i,q in enumerate(FN)}}; X=haut(VB[ko],W[ko],knochen_nur(hand(H,F))); sd,_,_=fs(X); r=[np.maximum(0,-sd[S]-dk)*450]
            for q in (2,3): s=np.sort(sd[PD[q]]); r.append([(s[:max(2,len(s)//3)].mean()+.0004)*350*wz]); r.append((X[PD[q]].mean(0)-np.array(Z[q]))*45*wz)
            r.append((x[:8]-xr[:8])*.10); r.append((x[8:]-xr[8:])*w45); r.append([(x[4*i+2]-.62*x[4*i+1])*.2 for i in (0,1)]); return np.concatenate(r)
        o=least_squares(f,x,bounds=(lo,hi),max_nfev=it,diff_step=1e-3); x=o.x
    F={**g0['F'],**{q:tuple(x[4*i:4*i+4]*30) for i,q in enumerate(FN)}}; M=hand(H,F); sd,_,_=fs(punkte(M,ix)); print(t,n,'Kosten',round(o.cost,3),{q:np.round(F[q][:4]).astype(int).tolist() for q in FN},'tiefster mm',(sd.min()*1000).round(1),(sd<-.0015).sum()); return dict(H=H,F=F,M=M,p=H[0]@H0+H[1])
def bild(t,n,g):
    fs=fest(t); X,R=arm_ganz(t,g); X[VH],q=glatt_raus(X[VH],fs); print('  gedrückt',q,{f:X[PAD[(f,3)]].mean(0).round(3).tolist() for f in FN}); idx=np.where(W[:,:NB].sum(1)>.5)[0]; ok=np.zeros(13380,bool); ok[idx]=True; m=(fv<13380).all(1); q=ok[fv[m]].all(1); pickle.dump(dict(X=X,F=fv[m][q],FU=fu[m][q],uv=uv,typ=t),open(f'/tmp/arm/g_{t}_{n}.pkl','wb'))
DP=(-.003,.001,.014)   # 0.513.0 zum Hebel rutscht die Hand ein Stück vor, sonst reicht der Mittelfinger nur an die Seite des Hebels
if __name__=='__main__':
    if len(sys.argv)>1: DP=eval(sys.argv[1])
    st={2:(-8,30,14,4),3:(0,36,18,0),4:g0['F'][4],5:g0['F'][5]}; ru={2:(4,42,26,4),3:(12,44,27,0),4:g0['F'][4],5:g0['F'][5]}
    st[3]=(20,8,14,-9); ru[3]=(22,14,18,-6); ru[2]=(-10,48,30,6); st[2]=(-12,50,36,0)
    a=loes('road',{2:(.205,.872,.739),3:(.204,.851,.735)},st,ru,n='bereit',dp=DP); pickle.dump(a,open('/tmp/arm/fg_bereit.pkl','wb')); bild('road','bereit',a)
    z=loes('road_b',{2:(.203,.870,.735),3:(.202,.850,.727)},a['F'],a['F'],w45=.15,n='bremse',dp=DP); pickle.dump(z,open('/tmp/arm/fg_bremse.pkl','wb')); bild('road_b','bremse',z)
