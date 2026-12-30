"""Griff verschieben oder drehen, ohne ihn neu zu suchen (0.513.0): startet aus fg_ALT.pkl, verschiebt das Handgelenk um d (m, Rad-Koordinaten), dreht die Hand um rot (Grad um x, y, z: x- = Handgelenk tiefer, y+ = Hand zeigt mehr nach außen, z+ = Handrücken mehr nach oben) und löst dann mit dieser Lage als Anker gegen das Lenkernetz.
python3 fein.py ALT NEU frei dreh zw [dx,dy,dz [rx,ry,rz]] -> fg_NEU.pkl, g_road_NEU.pkl (Ansicht: blender -b -P z_hand.py -- road NEU). frei = Spiel des Handgelenks (.003), dreh = Halt der Drehung (40), zw = Halt der Fingerkuppen (6). Danach fg_NEU.pkl als fg_hoods.pkl ablegen und bremse.py"""
from vor import *
b=GR['hoods']; K1={2:(2,3),3:(2,3),4:(2,3),5:(3,),1:(2,3)}
def fein(alt,frei,dreh,zw,d=(0,0,0),rot=(0,0,0),natur=.35,it=40,D=None):
    g=pickle.load(open(f'/tmp/arm/fg_{alt}.pkl','rb')); fs=fest('road'); R=Ro.from_euler('xyz',rot,degrees=True).as_matrix()@g['H'][0]; p=g['H'][0]@H0+g['H'][1]+np.array(d); F=g['F']; pm={f:haut(VB[PAD[(f,3)]],W[PAD[(f,3)]],knochen_nur(g['M'])).mean(0) for f in (1,2,3,4,5)}
    G={**b,'n':alt,'p':tuple(p),'A':tuple(R@HA),'N':tuple(R@HN),'F':{f:F[f] for f in (2,3,4,5)},'D':D or F[1],'natur':natur,'frei':frei,'dreh':dreh,'kontakt':K1,'ballen':.3,'ziel':{f:(tuple(pm[f]),zw) for f in pm}}
    x=einpack(G)
    for i,dk in ((14,.003),(it,.001)): G['start']=x; r=loesung('road',G,fs,it=i,dick=dk,laut=dk<.002); x=r['x']
    return r,fs
if __name__=='__main__':
    a,n=sys.argv[1:3]; q=[float(v) for v in sys.argv[3:6]]; d=[float(v) for v in sys.argv[6].split(',')] if len(sys.argv)>6 else (0,0,0); rot=[float(v) for v in sys.argv[7].split(',')] if len(sys.argv)>7 else (0,0,0); g,fs=fein(a,*q,d,rot); print(n,wink(g,pol=(.36,-.8,-.4)),'Knöchel2',gelenke(g['M'])[(2,1)].round(3)); pickle.dump(g,open(f'/tmp/arm/fg_{n}.pkl','wb'))
    X,R=arm_ganz('road',g); X[VH],q=glatt_raus(X[VH],fs); print('  gedrückt',q)
    idx=np.where(W[:,:NB].sum(1)>.5)[0]; ok=np.zeros(13380,bool); ok[idx]=True; m=(fv<13380).all(1); q=ok[fv[m]].all(1); pickle.dump(dict(X=X,F=fv[m][q],FU=fu[m][q],uv=uv,typ='road'),open(f'/tmp/arm/g_road_{n}.pkl','wb'))
