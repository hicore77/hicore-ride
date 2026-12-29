"""Bindehaltung: ganzer linker Arm mit Schulter und halbem Rumpf, Hand am Bremsgriff (Rennrad)"""
from opt import *
import scipy.sparse as sp
exec(open('/tmp/arm/griffe.py').read().split("if __name__")[0].split("GR={")[0].replace('from opt import *',''))
_g=open('/tmp/arm/griffe.py').read(); exec("GR={"+_g.split("GR={",1)[1].split("\n}\n",1)[0]+"\n}\n")
AUGE={'road':np.array((0,1.385,-.055)),'gravel':np.array((0,1.447,-.095)),'mtb':np.array((0,1.520,-.115))}
SCH=np.array((.212,-.272,.050)); POL=(.62,-.62,-.40)
AB2=AB; IT=NB
def rumpf(S,vor=22,neig=14,hoch=4):
    """Rumpf mit vorgezogener Schulter; S = Schulterpunkt links"""
    c0=J0['clavicle.L']; Rl=Ro.from_euler('x',neig,degrees=True).as_matrix(); Rc=(Ro.from_euler('y',-vor,degrees=True)*Ro.from_euler('z',hoch,degrees=True)).as_matrix(); s1=c0+Rc@(S0-c0); t=S-Rl@s1; t[0]=0
    T=(Rl,t); C=mal(T,um(c0,Rc)); dx=S[0]-(C[0]@S0+C[1])[0]; C2=(C[0],C[1]+[dx*.5,0,0]); C3=(C[0],C[1]+[dx,0,0]); return T,C2,C3
def ganz(typ,g,S=None,pol=POL):
    S=AUGE[typ]+SCH if S is None else S; H=g['p']; D=np.linalg.norm(H-S); k=max(1,D/((LU+LF)*.972)); E=ik(S,H,LU*k,LF*k,pol); M,tw=armkette(S,E,H,g['H']); M.update(g['M']); T,C2,C3=rumpf(S); M['clavicle.L']=C2; M['shoulder01.L']=C3
    # Oberarm an der Schulter: halbe Eigendrehung, damit die Achsel nicht zuschnürt
    return M,T,dict(S=S,E=E,H=H,k=k,tw=tw)
def liste(M,T): return [M[n] for n in AB]+[T]
if __name__=='__main__':
    fs=fest('road'); g={n:loesung('road',{**GR[n],'n':n},fs) for n in ('hoods',)}; M,T,I=ganz('road',g['hoods']); X=haut(VB,W,liste(M,T)); print({k:np.round(v,3) for k,v in I.items()})
    X[VH],q=(lambda sd:(X[VH]+(sd[1]*np.clip(-.0002-sd[0],0,.012)[:,None]),0))(fs(X[VH])); pickle.dump(dict(X=X,M=M,T=T,I=I,g=g['hoods']),open('/tmp/arm/binde.pkl','wb'))
