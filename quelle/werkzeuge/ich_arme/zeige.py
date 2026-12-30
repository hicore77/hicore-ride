"""Mountainbike: Hand vom gelösten Griff (fg_griff_alt.pkl, 0.484.0) übernehmen, nur den Zeigefinger neu lösen: von oben über den Bremshebel, Kuppe davor. zeige.py mtb griff | mtb_b griffb"""
import sys; sys.path.insert(0,'/tmp/arm')
from griffe import *
def zeige(t,n,start=(-12,22,14,4)):
    g=pickle.load(open('/tmp/arm/fg_griff_alt.pkl','rb')); fs=fest(t); Hm=g['H']; F={k:v for k,v in g['F'].items()}; H=CO[t]['hebel']; ix=np.where(W[:,[BI[f'finger2-{j}.L'] for j in (1,2,3)]].sum(1)>.6)[0]; ko=np.concatenate([ix,PAD[(2,3)],PAD[(2,2)]]); n3=len(PAD[(2,3)]); x=np.array(start,float)/30
    q=H[np.abs(H[:,0]-.284).argmin()]; Z=q+[0,-.004,.0085]
    lo=np.array([-25,5,3,-16])/30; hi=np.array([60,100,70,16])/30
    for w,dy in ((.3,.016),(.7,.006),(1,0),(1,0)):
        def f(x):
            F[2]=tuple(x*30); X=haut(VB[ko],W[ko],knochen_nur(hand(Hm,F))); sd,_,_=fs(X); a=len(ix); p3=np.sort(sd[a:a+n3]); return np.r_[np.maximum(0,-sd[:a]-.0008)*500,(p3[:max(2,n3//3)].mean()+.0004)*350*w,(X[a:a+n3].mean(0)-(Z+[0,dy,dy*.4]))*45*w,(x[2]-.62*x[1])*.12,x[3]*.15]
        o=least_squares(f,x,bounds=(lo,hi),max_nfev=25,diff_step=1e-3); x=o.x
    F[2]=tuple(x*30); M=hand(Hm,F); X=punkte(M,ix); print(t,n,'Finger',np.round(x*30),'Kosten',round(o.cost,3),'tiefster mm',(fs(X)[0].min()*1000).round(1)); return dict(H=Hm,F=F,M=M,p=g['p'])
if __name__=='__main__':
    t,n=sys.argv[1:3]; g=zeige(t,n); pickle.dump(g,open(f'/tmp/arm/fg_{n}.pkl','wb')); X,R=arm_ganz(t,g); X[VH],_=glatt_raus(X[VH],fest(t))
    idx=np.where(W[:,:NB].sum(1)>.5)[0]; ok=np.zeros(13380,bool); ok[idx]=True; m=(fv<13380).all(1); q=ok[fv[m]].all(1); pickle.dump(dict(X=X,F=fv[m][q],FU=fu[m][q],uv=uv,typ=t),open(f'/tmp/arm/g_{t}_{n}.pkl','wb'))
