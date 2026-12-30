# 0.541.0 Helme zur Auswahl (Modul HELM): Aero, Gravel, Mountainbike als Volumen aus Formeln -> Netz -> quelle/helm/helme.bin
# Koordinaten der Figur in Ruhelage (m): x links +, y hoch, z vorn. Schaedel rund 0,08 m um (0, 1.68, -0.02)
import numpy as np, struct, sys, fast_simplification as fs
from scipy.ndimage import gaussian_filter, map_coordinates
h=0.0014
X=np.arange(-0.112,0.1121,h); Y=np.arange(1.625,1.835,h); Z=np.arange(-0.185,0.2201,h)
x,y,z=np.meshgrid(X,Y,Z,indexing='ij'); SH=x.shape
smax=lambda a,b,k:(a+b+np.sqrt((a-b)**2+k*k))/2
smin=lambda a,b,k:(a+b-np.sqrt((a-b)**2+k*k))/2
def ip(p,v): p=np.array(sorted(p)); from scipy.interpolate import PchipInterpolator as PI; return PI(p[:,0],p[:,1])(np.clip(v,p[0,0],p[-1,0]))
def dist(r):
    g=np.gradient(r,h); return (r-1)/np.maximum(np.sqrt(g[0]**2+g[1]**2+g[2]**2),1.0)
def huelle(ax,yb,ayt,ayb,zc,azf,azb,p,form=None):
    u=np.abs(x)/ax; v=(y-yb)/np.where(y>yb,ayt,ayb); w=(z-zc)/np.where(z>zc,azf,azb)
    if form is not None: u,v,w=form(u,v,w)
    return dist((np.abs(u)**p+np.abs(v)**p+np.abs(w)**p)**(1/p))
# Lage auf der Schale: phi laengs (90 = vorn, 0 = oben, -90 = hinten), s quer (0 = Mitte), Grad
YC,ZC=1.675,-0.012
PH=np.degrees(np.arctan2(z-ZC,y-YC)); RQ=np.sqrt((y-YC)**2+(z-ZC)**2); SQ=np.degrees(np.arctan2(np.abs(x),RQ)); RR=np.sqrt(RQ**2+x**2)
def spalt(P,ex=2.0):   # Kapsel mit wechselnder Breite entlang P=[(phi,s,halbe Breite mm)...], auf beiden Seiten; Abstand in m
    K=np.pi/180; best=np.full(SH,1.0,np.float32); f=np.cos(SQ*K)
    for (p0,s0,w0),(p1,s1,w1) in zip(P[:-1],P[1:]):
        a=(PH-p0)*K*RR*f; b=(SQ-s0)*K*RR; da=(p1-p0)*K*0.112*np.cos((s0+s1)/2*K); db=(s1-s0)*K*0.112; L=da*da+db*db; t=np.clip((a*da+b*db)/L,0,1); best=np.minimum(best,(np.sqrt((a-t*da)**2+(b-t*db)**2) if ex==2 else (np.abs((a-t*da)*da+(b-t*db)*db)**ex/L**(ex/2)+np.abs((a-t*da)*db-(b-t*db)*da)**ex/L**(ex/2))**(1/ex))-(w0+(w1-w0)*t)*1e-3)
    return best
def lift(P): return P if len(P)>1 else [P[0],(P[0][0]+0.5,P[0][1],P[0][2])]
def netz(F,ziel):
    G=F<0; ij=[]; V={}
    ed=np.zeros(tuple(n-1 for n in SH),np.uint8); sx=np.zeros(ed.shape+(3,),np.float32)
    for ax in range(3):
        a=F; b=np.roll(F,-1,ax); c=(G!=np.roll(G,-1,ax)); t=np.where(c,a/np.where(c,a-b,1),0)
        o=[k for k in range(3) if k!=ax]
        for i in (0,1):
            for j in (0,1):
                sl=[slice(None,-1)]*3; sl[o[0]]=slice(i,SH[o[0]]-1+i); sl[o[1]]=slice(j,SH[o[1]]-1+j); sl=tuple(sl); cc=c[sl]; ed+=cc; q=np.zeros(3); q[o[0]]=i; q[o[1]]=j
                for k in range(3): sx[...,k]+=np.where(cc,(t[sl] if k==ax else q[k]),0)
    act=ed>0; idx=np.full(ed.shape,-1); idx[act]=np.arange(act.sum()); cell=np.argwhere(act); P=cell+sx[act]/ed[act][:,None]
    T=[]
    for ax in range(3):
        c=np.argwhere(G!=np.roll(G,-1,ax)); o=[(ax+1)%3,(ax+2)%3]; c=c[(c[:,ax]<SH[ax]-1)&(c[:,o[0]]>0)&(c[:,o[1]]>0)&(c[:,o[0]]<SH[o[0]]-1)&(c[:,o[1]]<SH[o[1]]-1)]
        g=lambda i,j:(lambda q:idx[q[:,0],q[:,1],q[:,2]])(c-np.eye(3,dtype=int)[o[0]]*i-np.eye(3,dtype=int)[o[1]]*j); a,b,d,e=g(1,1),g(0,1),g(0,0),g(1,0); fl=~G[c[:,0],c[:,1],c[:,2]]; Q=np.stack([a,b,d,e],1); Q[fl]=Q[fl][:,::-1]; T.append(Q[:,[0,1,2]]); T.append(Q[:,[0,2,3]])
    T=np.concatenate(T); gr=np.gradient(F); smp=lambda A,P:map_coordinates(A,P.T,order=1)
    nor=lambda P:(lambda n:n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9))(np.stack([smp(k,P) for k in gr],1))
    def proj(P,n):
        for _ in range(n): g=np.stack([smp(k,P) for k in gr],1); P=P-(smp(F,P)/np.maximum((g*g).sum(1),1e-9))[:,None]*g*.8
        return P
    P=proj(P,3); out=[]
    for zi in ziel:
        p,t=P,T
        for a in (3,4,4,5,5,6,7,7):
            if len(t)>zi: p,t=fs.simplify(np.asarray(p,np.float32),np.asarray(t,np.int32),target_count=zi,agg=a)
        p=proj(np.asarray(p,float),2); out.append((p,np.asarray(t),nor(p)))
    return out
def welt(P): return np.stack([X[0]+P[:,0]*h,Y[0]+P[:,1]*h,Z[0]+P[:,2]*h],1)
def fertig(solid,hue,zone,visor,ziel=(5200,1100)):
    F=gaussian_filter(solid.astype(np.float32),0.9); occ=gaussian_filter((F<0).astype(np.float32),5.5); R=[]
    for p,t,n in netz(F,ziel):
        s=lambda A,q=p:map_coordinates(A,q.T,order=1,mode='nearest'); ao=np.clip(1.62-1.55*s(occ,p+n*2.2),.18,1); d=np.clip(-s(hue)/0.020,0,1); zo=np.clip(.5+s(zone)/0.06,0,1); vi=np.clip(.5+s(visor)/0.05,0,1)
        # kaum sichtbares Inneres weglassen: nach innen gerichtete Flaechen tief in der Schale
        R.append((welt(p),n,np.stack([d,zo,vi,ao],1),t))
    return R
