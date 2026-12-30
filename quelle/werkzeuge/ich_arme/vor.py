"""Vorform für Griffe: legt die Gelenke der Finger ohne Berührung auf Sollpunkte (Rad-Koordinaten), damit jeder Finger gleich auf der richtigen Seite von Hebel und Rohr liegt; danach erst loesung() mit Berührung. Benutzt von vor_hoods.py, vor_bogen.py, bremse.py"""
import sys; sys.path.insert(0,'/tmp/arm')
exec(open('/tmp/arm/griffe.py').read().split("if __name__")[0])
from winkel import wink
def gelenke(M): 
    o={}
    for f in (2,3,4,5):
        for j in (1,2,3): R,t=M[f'finger{f}-{j}.L']; o[(f,j)]=R@J0[f'finger{f}-{j}.L']+t
        o[(f,4)]=R@T0[f'finger{f}-3.L']+t
    for j in (2,3): R,t=M[f'finger1-{j}.L']; o[(1,j)]=R@J0[f'finger1-{j}.L']+t
    R,t=M['finger1-3.L']; o[(1,4)]=R@T0['finger1-3.L']+t
    return o
def vorform(G,Z,fest_=(.35,.012)):
    """Startform ohne Berührung: Gelenke der Finger auf Sollpunkte Z[(f,j)] legen"""
    x0=einpack({**G,'F':G['F'],'D':G['D']}); lo=np.full(27,-np.inf); hi=np.full(27,np.inf)
    for i,f in enumerate((2,3,4,5)):
        for j in range(4): lo[6+4*i+j]=LIM[f][j][0]/30; hi[6+4*i+j]=LIM[f][j][1]/30
    x0[6:22]=np.clip(x0[6:22],lo[6:22]+1e-3,hi[6:22]-1e-3)
    def f(x):
        Hm,F=auspack(x,G); P=gelenke(hand(Hm,F)); r=[(P[k]-np.array(z))*w for k,(z,w) in Z.items()]; r.append((x[:3]-x0[:3])/fest_[1]*.05); r.append((x[3:6])*fest_[0]); r.append((x[6:]-x0[6:])*.03); return np.concatenate(r)
    q=least_squares(f,x0,bounds=(lo,hi),x_scale=np.r_[[.01]*3,[.1]*3,[.5]*21],max_nfev=80); Hm,F=auspack(q.x,G); return q.x,Hm,F
