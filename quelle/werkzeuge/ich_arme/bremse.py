"""Bremse gezogen: Hand bleibt wie am Bremsgriff liegen, nur die Finger gehen mit dem Hebel (start = gelöster Griff hoods). Aufruf: python3 bremse.py (nach loes_alle.py road hoods)"""
import sys; sys.path.insert(0,'/tmp/arm')
exec(open('/tmp/arm/griffe.py').read().split("if __name__")[0])
g0=pickle.load(open('/tmp/arm/fg_hoods.pkl','rb')); G={**GR['hoods'],'p':tuple(g0['p']),'frei':.003,'dreh':20,'natur':.5,'n':'bremse','start':g0['x'],'F':{f:g0['F'][f] for f in (2,3,4,5)},'D':g0['F'][1],'ziel':{2:((.1950,.8655,.7335),30),3:((.1940,.8445,.7255),30),4:((.2050,.822,.7200),20),5:((.222,.806,.712),12),1:((0.1905, 0.872, 0.688),25)}}
fs=fest('road_b'); g=loesung('road_b',G,fs,it=30); pickle.dump(g,open('/tmp/arm/fg_bremse.pkl','wb'))
X,R=arm_ganz('road_b',g); X[VH],q=glatt_raus(X[VH],fs); print('  gedrückt',q)
idx=np.where(W[:,:NB].sum(1)>.5)[0]; ok=np.zeros(13380,bool); ok[idx]=True; q=ok[fv[(fv<13380).all(1)]].all(1); F=fv[(fv<13380).all(1)][q]; FU=fu[(fv<13380).all(1)][q]
pickle.dump(dict(X=X,F=F,FU=FU,uv=uv,typ='road_b'),open('/tmp/arm/g_road_b_bremse.pkl','wb'))
