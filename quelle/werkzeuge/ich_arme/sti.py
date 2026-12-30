"""Bremsschaltgriff für Rennrad und Gravelbike (0.506.0) nach Heikos Bildern: Griffkörper mit Horn, Frontblende, Hebelblatt, zwei Schaltwippen, Achsstift.
Form als Abstandsfeld (mm: x seitlich ab Griffmitte, + = außen; y hoch; z vorn, Rennrad-Koordinaten), daraus ein feines Netz (Ich-Perspektive) und ein grobes (Rad von außen, STI in src.html). Normalen kommen aus dem Feld, deshalb sieht auch das grobe Netz glatt aus.
Aufruf: python3 sti.py  -> sti.pkl (fein, grob) ; python3 sti.py js -> Zeile für src.html"""
import numpy as np, math, pickle, sys
from skimage.measure import marching_cubes
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
import fast_simplification as fs_
AGG=6; X0=211.5; ACHSE=(870.,697.)   # Drehachse des Hebels (y,z)
BAR=np.array([[0,0.86,0.52],[0.1,0.86,0.52],[0.165,0.8605,0.522],[0.198,0.8615,0.536],[0.209,0.863,0.562],[0.211,0.866,0.595],[0.212,0.864,0.622],[0.213,0.852,0.646],[0.214,0.83,0.662],[0.215,0.803,0.665],[0.216,0.778,0.655],[0.217,0.757,0.632],[0.219,0.744,0.6],[0.221,0.738,0.565],[0.223,0.736,0.53]])*1000
def kurve(P,n,zu=False):
    P=np.array(P,float); Q=np.r_[P,P[:1]] if zu else P; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1)**.5)]; c=CubicSpline(d,Q,bc_type='periodic' if zu else 'natural'); C=c(np.linspace(0,d[-1],4000)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; u=np.linspace(0,s[-1],n+1 if zu else n); C=np.stack([np.interp(u,s,C[:,k]) for k in range(C.shape[1])],1); return C[:-1] if zu else C
def innen(P,Y,Z):
    """Punkt in Vieleck P (z,y)"""
    o=np.zeros(Y.shape,bool); a=P; b=np.roll(P,-1,0)
    for (z0,y0),(z1,y1) in zip(a,b):
        q=(y0>Y)!=(y1>Y); 
        if y1!=y0: o^=q&(Z<(z1-z0)*(Y-y0)/(y1-y0)+z0)
    return o
def flach(P,y,z):
    """2D-Abstand zum geschlossenen Umriss, innen negativ, auf dem Raster y×z"""
    Y,Z=np.meshgrid(y,z,indexing='ij'); d=cKDTree(P).query(np.c_[Z.ravel(),Y.ravel()])[0].reshape(Y.shape); return np.where(innen(P,Y,Z),-d,d)
smin=lambda a,b,k:(lambda h:np.minimum(a,b)-h*h*k*.25)(np.maximum(k-np.abs(a-b),0)/k); smax=lambda a,b,k:-smin(-a,-b,k)
# Seitenriss Griffkörper (z,y): Oberseite, Horn, Nase, Unterseite
UMRISS=[(584,879.5),(598,882.3),(614,885.6),(631,888.4),(647,890.3),(657,893),(664,899.5),(668,908),(671.5,917),(677.5,924.5),(686,928.5),(696,929),(706,926.5),(715,920.5),(722,911.5),(728,900.5),(732,891.5),(731.5,886.5),(727,881.5),(720,875),(713,868),(705,861.5),(695,856),(685,850),(675,843),(660,838),(640,842),(620,846),(600,848),(588,852)]
TASCHE=[(729,884),(727,889),(719,889),(709,884),(703.5,874),(701,860),(702,845),(735,845),(737,880)]     # Aussparung, in der der Hebelkopf sitzt
BLENDE=[(745,912),(714,913),(706.5,909),(702.5,900),(697,886),(689.5,874),(684.5,862),(683,840),(745,840)]  # vorderes Kunststoffteil (Fuge)
def feld(h,barR=17.3,rillen=True,rand=15.75):
    x=np.arange(-23,23.01,h); y=np.arange(812,936,h); z=np.arange(576,740,h); U=np.array(UMRISS,float); o=U[:,1]>870; U[o,1]-=(15.9-rand)*np.clip((634-U[o,0])/40,0,1)   # hinten bis auf das Rohr bzw. Band auslaufen
    d2=flach(kurve(U,1400,True),y,z); Xg=x[:,None,None]; Y=y[None,:,None]; Z=z[None,None,:]
    w=np.interp(z,[580,610,632,650,664,680,700,718,732],[18.6,18.4,16.9,16.0,16.4,17.4,17.6,16.6,14.6])[None,None,:]-np.clip((Y-905)/24,0,1)**2*2.2
    # Front leicht gewölbt: seitlich liegt der Umriss weiter hinten
    d2=np.stack([np.stack([np.interp(z+.0135*xx*xx*np.clip((z-672)/30,0,1),z,q) for q in d2]) for xx in x])
    r=np.interp(z,[580,640,665,690,715,732],[15,14.5,13,11.5,9,7])[None,None,:]-np.clip((885-Y)/20,0,1)*np.clip((Z-690)/20,0,1)*4.5; r=np.clip(r,2.5,15)
    a=d2+r; b=np.abs(Xg)-w+r; k=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
    B=kurve(BAR,3000); B=B[(B[:,2]>560)&(B[:,1]>790)&(B[:,0]>200)]; G=np.stack(np.meshgrid(x+X0,y,z,indexing='ij'),-1).reshape(-1,3); db=cKDTree(B).query(G,distance_upper_bound=60)[0].reshape(k.shape); db=np.where(np.isfinite(db),db,60)
    # Hinterkante: schräg vom Oberlenker nach vorn unten, leicht geschwungen
    p,q=np.array([583.,888.]),np.array([688.,818.]); t=(q-p)/np.linalg.norm(q-p); s=(Z-p[0])*t[0]+(Y-p[1])*t[1]; e=-((Z-p[0])*(-t[1])+(Y-p[1])*t[0])+3.2*np.sin(np.clip(s/124,0,1)*np.pi); duenn=np.clip(1+e/16,0,1)**1.5; f=smin(k+duenn*(1.6+15.75-rand),db-barR+duenn*(barR-rand),9); f=smax(f,e,1.0)
    if rillen:   # vier Rillen um den Hornansatz
        for i in range(4):
            y0=901.5-4.3*i; c=(Y-(y0-.24*(Z-664)))/1.03; ende=1-np.clip((Z-(688+3.2*i))/6,0,1); hin=np.clip((Z-(644))/6,0,1); f=f+.8*np.exp(-(c/.60)**2)*ende*hin*np.clip((Z-640)/4,0,1)
    dt=flach(kurve(TASCHE,500,True),y,z)[None]; T=smax(dt,np.abs(Xg)-11.6,3); g=smax(f,-T,1.2)
    bl=flach(kurve(BLENDE,600,True) if False else dicht(BLENDE,6),y,z)[None]
    return (x,y,z),f,g,bl
def dicht(P,r):
    """Vieleck mit gerundeten Ecken, dicht abgetastet"""
    P=np.array(P,float); n=len(P); o=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; u=(a-b)/np.linalg.norm(a-b); v=(c-b)/np.linalg.norm(c-b); l=min(r,.45*np.linalg.norm(a-b),.45*np.linalg.norm(c-b)); t=np.linspace(0,1,12)[:,None]; o.append((1-t)**2*(b+u*l)+2*t*(1-t)*b+t**2*(b+v*l))
    o=np.concatenate(o); o=np.r_[o,o[:1]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; u=np.linspace(0,s[-1],900)[:-1]; return np.stack([np.interp(u,s,o[:,k]) for k in range(2)],1)
from scipy.ndimage import map_coordinates
def netz(ach,F,ziel,h,weg=None):
    V,T,_,_=marching_cubes(F.astype(np.float32),0,spacing=(h,)*3); o=np.array([a[0] for a in ach]); V=V+o
    if weg is not None: q=weg(V); T=T[~q[T].all(1)]; i,T=np.unique(T,return_inverse=True); T=T.reshape(-1,3); V=V[i]
    if ziel and len(T)>ziel: V,T=fs_.simplify(V.astype(np.float32),T.astype(np.uint32),target_count=ziel,agg=AGG); V=V.astype(float); T=T.astype(int)
    g=np.gradient(F,h); c=((V-o)/h).T; N=np.stack([map_coordinates(gi,c,order=1,mode='nearest') for gi in g],1); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); 
    if (n*N[T].mean(1)).sum()<0: T=T[:,::-1]
    return V,N,T
# ---- Hebelblatt: y, z der Vorderkante, Tiefe, halbe Breite, seitlicher Versatz ----
HEBEL=np.array([[886,725,13,7.6,0],[882.5,728,15.5,9.2,0],[876,730.2,16.5,10.0,0],[866,730.6,16,10.2,0],[855,728,14.4,9.9,.2],[842,724,12,9.3,.6],[825,719.6,10,8.8,1.3],[803,715.6,8.8,8.4,2.6],[782,713.2,8.2,8.2,4.0],[768,713.4,7.8,7.9,5.0],[759,715,7.2,7.1,5.7],[753.5,717,6,5.4,6.1],[751,718.3,4,2.8,6.3]],float)
def hebel(n,m):
    H=kurve(np.c_[HEBEL[:,0],HEBEL[:,1]],n) if False else None; s=np.r_[0,np.cumsum(np.hypot(np.diff(HEBEL[:,0]),np.diff(HEBEL[:,1])))]; u=stufen(n); u=u*s[-1]; c=CubicSpline(s,HEBEL); H=c(u); C=np.c_[H[:,4],H[:,0],H[:,1]-H[:,2]/2]; f=np.c_[H[:,0],H[:,1]]; t=np.gradient(f,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; vor=np.c_[np.zeros(n),-t[:,1]*-1*0+ -t[:,1],t[:,0]]; 
    vor=np.c_[np.zeros(n),t[:,1],-t[:,0]]; vor*=np.sign(vor[:,2])[:,None]     # Richtung nach vorn, senkrecht zum Blatt
    a=np.linspace(0,2*np.pi,m+1)[:-1]+np.pi/m*0; V=[]
    for i in range(n):
        w,h=H[i,3],H[i,2]/2; co,si=np.cos(a),np.sin(a); x=np.sign(co)*np.abs(co)**(2/2.6)*w; e=np.where(si>0,2/2.15,2/4.5); d=np.sign(si)*np.abs(si)**e*h; d=np.where(si<0,d*(1-.30*(1-(x/w)**2)),d); 
        F=np.array([H[i,4],H[i,0],H[i,1]])-vor[i]*h; V.append(F+np.c_[x,np.zeros((m,2))]+d[:,None]*vor[i])
    V=np.concatenate(V); T=[]
    for i in range(n-1):
        for j in range(m): p=i*m+j; q=i*m+(j+1)%m; T+=[[p,p+m,q],[q,p+m,q+m]]
    for i,sg in ((0,1),(n-1,-1)):
        k=len(V); V=np.r_[V,[V[i*m:i*m+m].mean(0)]]; T+=[[k,i*m+(j if sg>0 else (j+1)%m),i*m+((j+1)%m if sg>0 else j)] for j in range(m)]
    T=np.array(T); return richtig(V,T)
def stufen(n):
    u=np.linspace(0,1,n); return u-.055*np.sin(2*np.pi*u)*.9*0+(-.035*np.sin(4*np.pi*u))
def normale(V,T):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,T[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def richtig(V,T):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); v=(V[T[:,0]]*n).sum()   # Volumen
    if v<0: T=T[:,::-1]
    return V,normale(V,T),T
# ---- Schaltwippen (z,y), außen hinter dem Blatt; x = Lage der Fläche ----
LEISTE=[(712.5,843),(716.8,836),(714,812),(708.5,787),(705,777),(700.5,778),(699,797),(702.5,819),(707.5,836)]
FLUEGEL=[(705.5,832),(695.5,823),(690.5,815.5),(690,806),(692,793),(696,779),(700.5,766),(704.5,761),(708,765),(706.5,778),(704,800),(706,820)]
def fx(z,y,basis,neig): return basis+(708-z)*neig+np.interp(y,[755,800,845],[4.6,2.2,0.])
def platte(P,n,basis,neig,dicke,fase,wolb=0.):
    C=kurve(P,n,True); m=C.mean(0); ringe=[]; 
    def ring(k,dx): Q=m+(C-m)*k; return np.c_[fx(Q[:,0],Q[:,1],basis,neig)+dx,Q[:,1],Q[:,0]]
    R=[ring(.93,-dicke),ring(1,-dicke+fase*.6),ring(1,-fase),ring(.985-fase*.03,-fase*.25),ring(.90-fase*.03,0)]; V=np.concatenate(R+[[np.r_[fx(m[0],m[1],basis,neig)-dicke,m[1],m[0]]],[np.r_[fx(m[0],m[1],basis,neig)+wolb,m[1],m[0]]]]); T=[]
    for i in range(len(R)-1):
        for j in range(n): p=i*n+j; q=i*n+(j+1)%n; T+=[[p,p+n,q],[q,p+n,q+n]]
    k=len(R)*n; T+=[[k,j,(j+1)%n] for j in range(n)]; T+=[[k+1,(len(R)-1)*n+(j+1)%n,(len(R)-1)*n+j] for j in range(n)]; return richtig(V,np.array(T))
def rippen(n,m):
    """geriffelte Fläche auf der Leiste: Längsreihen n, Querreihen m, schräge Rippen"""
    C=kurve(LEISTE,400,True); ys=np.linspace(780.5,839,n); V=[]
    for y in ys:
        q=C[np.abs(C[:,1]-y)<.8]; a,b=q[:,0].min()+1.1,q[:,0].max()-1.1; a,b=min(a,b-.5),max(b,a+.5)
        for v in np.linspace(0,1,m): z=a+(b-a)*v; V.append([fx(z,y,8.6,.32)+.25+.55*np.cos(2*np.pi*(y+.55*(z-706))/3.0)*(0 if v in(0,1) else 1)*min(1,(y-780.5)/2,(839-y)/2),y,z])
    V=np.array(V); T=[]
    for i in range(n-1):
        for j in range(m-1): p=i*m+j; T+=[[p,p+1,p+m],[p+1,p+m+1,p+m]]
    T=np.array(T); N=normale(V,T); 
    if N[:,0].mean()<0: T=T[:,::-1]; N=-N
    return V,N,T
def stift(n,x,s,nn):
    """Achsstift: flache Scheibe mit Vertiefung"""
    a=np.linspace(0,2*np.pi,n+1)[:-1]; R=[(3.3,-1.2),(3.3,.35),(2.9,.6),(1.5,.6),(1.3,-.2)]; V=np.concatenate([np.c_[np.full(n,x+s*d),ACHSE[0]+np.cos(a)*r,ACHSE[1]+np.sin(a)*r] for r,d in R]+[[[x-s*.2,ACHSE[0],ACHSE[1]]]]); T=[]
    for i in range(len(R)-1):
        for j in range(n): p=i*n+j; q=i*n+(j+1)%n; T+=[[p,p+n,q],[q,p+n,q+n]]
    T+=[[len(R)*n,(len(R)-1)*n+j,(len(R)-1)*n+(j+1)%n] for j in range(n)]; T=np.array(T); m=np.array([x,*ACHSE]); a_=np.array([s,0,0.]); v=np.cross(a_,nn); c=a_@nn; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); V=(V-m)@(np.eye(3)+K+K@K/(1+c)).T+m; N=normale(V,T); 
    if (N[2*n:3*n,0].mean())*s<0: T=T[:,::-1]; N=-N
    return V,N,T
def bau(fein):
    h=.7 if fein else .9; ach,f,g,bl=feld(h,17.3 if fein else 16.6,fein,15.75 if fein else 13.9); fu=.32 if fein else 0.
    B=kurve(BAR,1500); baum=cKDTree(B); weg=lambda V:baum.query(V+[X0,0,0])[0]<(13.2 if fein else 11.5)
    gummi=smax(g,-bl+fu*0,.5) if False else np.maximum(g,-(bl-fu)); blende=np.maximum(g+(.25 if fein else .0),bl+fu)
    D={}; D['gummi']=netz(ach,gummi,4600 if fein else 520,h,weg); D['blende']=netz(ach,blende,1900 if fein else 260,h,weg)
    D['hebel']=hebel(40,24) if fein else hebel(13,10)
    D['leiste']=platte(LEISTE,40 if fein else 9,8.6,.32,3.2,.9 if fein else .8); D['fluegel']=platte(FLUEGEL,44 if fein else 11,6.9,.34,2.0,.7 if fein else .6)
    if fein: D['rippen']=rippen(100,5)
    
    for k,sg in (('stift',1),('stift2',-1)): x_,nn=seite(g,ach,sg,h); D[k]=stift(20 if fein else 7,x_,sg,nn)
    return D
f0=lambda g,i,j:g[:,i,j]
def seite(g,ach,s,h):
    x,y,z=ach; i=np.argmin(np.abs(y-ACHSE[0])); j=np.argmin(np.abs(z-ACHSE[1])); q=np.where(f0(g,i,j)<0)[0]; k=q.max() if s>0 else q.min(); n=np.array([s*1.,(g[k,i+2,j]-g[k,i-2,j])/(4*h),(g[k,i,j+2]-g[k,i,j-2])/(4*h)]); return x[k]+s*g[k,i,j]*-1,n/np.linalg.norm(n)
TEILE=[('gummi',('gummi',)),('blende',('blende',)),('hebel',('hebel',)),('taste',('leiste','fluegel')),('stift',('stift','stift2'))]
def js(D):
    '''grobes Netz als Text für STI in src.html: je Teil Punkte (1/200 mm ab Griffmitte, 840, 660), Normalen, Dreiecke'''
    import base64; K=[]; P=[]; N=[]; T=[]
    for n,q in TEILE:
        v=0;t=0
        for k in q: a,b_,c=D[k]; P.append(np.round((a-[0,840,660])*200).astype('<i2')); N.append(np.round(b_*127).astype('i1')); T.append((c+v).astype('<u2')); v+=len(a); t+=len(c)
        K+=[v,t]
    b=lambda x:b''.join(y.tobytes() for y in x); roh=np.array(K,'<u2').tobytes()+b(P)+b(T)+b(N); return base64.b64encode(roh).decode(),K
if __name__=='__main__':
    if sys.argv[1:]==['js']: t,k=js(pickle.load(open('/tmp/arm/sti.pkl','rb'))['grob']); open('/tmp/arm/sti.b64','w').write(t); print(len(t),k); sys.exit()
    D={'fein':bau(True),'grob':bau(False)}; pickle.dump(D,open('/tmp/arm/sti.pkl','wb'))
    for k,d in D.items(): print(k,{n:(len(v[0]),len(v[2])) for n,v in d.items()},'Summe',sum(len(v[0]) for v in d.values()),sum(len(v[2]) for v in d.values()))
