"""Weg der Hand vom Griff weg (und rueckwaerts hin): drei Stuetzen je Griff"""
from weg_zeit import *
FERT=pickle.load(open('weg_fertig.pkl','rb')); pickle_ng='_gross_%s.pkl'
def gross(t):
    if t=='mtb': return gitter(t)
    p='/tmp/arm/'+pickle_ng%t
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    P=np.concatenate([fst(t)[0].P,fst(t)[1].P]); g=[Gitter(fe,[-.01,.66 if t=='road' else .72,.36 if t=='road' else .30],[.42,1.03 if t=='road' else 1.09,.84 if t=='road' else .80],h=.003) for fe in fst(t)]; pickle.dump(g,open(p,'wb')); return g
YK=np.array([0,1/3,2/3,1.])   # 0 = am Griff, 1 = frei
AXD=daumenachse()
def oeffne(g,v):   # Griff g mit Versatz v (27): dp mm*10, dreh Grad*10, Daumen 5, Finger 16 (Grad*10)
    p=g['p']+v[:3]*.01; q=(Ro.from_rotvec(np.radians(v[3:6]*10))*Ro.from_quat(g['q'])).as_quat(); f=g['f'].copy(); m=lambda a,r:(Ro.from_quat(a)*Ro.from_rotvec(np.radians(r))).as_quat()
    f[4]=m(f[4],v[6:9]*10); f[5]=m(f[5],AXD*v[9]*10); f[6]=m(f[6],AXD*v[10]*10)
    for i,fi in enumerate((2,3,4,5)):
        o=11+4*i; ax=AX[fi]; j=7+3*i; f[j]=(Ro.from_rotvec(np.radians(v[o+3]*10)*HN)*Ro.from_quat(f[j])*Ro.from_rotvec(np.radians(v[o]*10)*ax)).as_quat(); f[j+1]=m(f[j+1],ax*v[o+1]*10); f[j+2]=m(f[j+2],ax*v[o+2]*10)
    return p,q,f
def zwischen(V3,y): V=np.vstack([np.zeros(27),V3]); return np.array([np.interp(y,YK,V[:,k]) for k in range(27)])
def winkel_von(t,n):   # Beugewinkel (a,b,c) je Finger aus den Drehungen (nur zum Begrenzen)
    f=G[t][n]['f']; r=np.zeros(16)
    for i,fi in enumerate((2,3,4,5)):
        for k in (1,2): rv=Ro.from_quat(f[7+3*i+k]).as_rotvec(); r[4*i+k]=np.degrees(rv@AX[fi])
        r[4*i]=np.degrees(Ro.from_quat(f[7+3*i]).as_rotvec()@AX[fi])
    return r
START={}
def loese(a):
    t,n=a; g=G[t][n]; gL,gB=gross(t); J=IX[::3]; V,Wg=VB[J],W[J]; fg=FG[::3]; tief=lambda p,q,f:(lambda X:np.maximum(-gL(X),-gB(X))*1000)(haut(V,Wg,knochen(p,q,f)))
    nd=Ro.from_quat(g['q']).apply(HN); s=1 if nd[0]+nd[1]>0 else -1; nd=nd*s; W0=winkel_von(t,n); ruhe=np.maximum(0,tief(g['p'],g['q'],g['f']))
    if n in ('hoods','bereit'): nd=no(np.array([.22,1.,.0]))
    if n=='griff': nd=no(np.array([0,.8,-.6]))
    if n=='drops': nd=no(np.array([.75,.15,-.65]))
    x0=np.zeros((3,27))
    for k,(h,o) in enumerate(((.3,.6),(2.0,1.),(4.5,.9))):
        x0[k,:3]=nd*h; x0[k,11:27]=-W0*np.tile([.9,.8,.8,0],4)*o/10; x0[k,11:27:4]-=1.0*o; x0[k,6:9]=0
    if n in ('hoods','bereit'): x0[:,6:9]=np.array([[0,0,0]]*3); x0[0,:3]*=.5
    if START.get((t,n)) is not None: x0=START[(t,n)].copy()
    YS=np.linspace(0,1,17)[1:]; sk=np.array([1.]*3+[1.]*3+[1.]*21)
    def f(x):
        V3=x.reshape(3,27)-5; r=[]
        for y in YS: d=tief(*oeffne(g,zwischen(V3,y))); z=12*sst(.55,1,y)-0.0-1.5*(1-y); d=d-ruhe*max(0,1-y/.25); r.append(np.maximum(0,np.sort(d)[-8:]+z)*.35)
        A=np.vstack([np.zeros(27),V3]); r.append(np.diff(A,axis=0).ravel()*.10); r.append(np.maximum(0,np.linalg.norm(V3[:,:3],axis=1)-np.array([1.5,3.5,7]))*2); r.append(np.diff(A,2,axis=0).ravel()*.12); r.append((V3[:,3:6]).ravel()*.25); r.append((V3[:,6:11]).ravel()*.2); r.append(V3[:,14:27:4].ravel()*.4)
        w=W0+V3[:,11:27]*10; r.append(np.maximum(0,-25-w[:,0::4]).ravel()*.15); r.append(np.maximum(0,-w[:,1::4]).ravel()*.15); r.append(np.maximum(0,-w[:,2::4]).ravel()*.15); return np.concatenate(r)
    o=least_squares(f,(x0+5).ravel(),max_nfev=14,diff_step=2e-3); V3=o.x.reshape(3,27)-5; J=IX; V,Wg=VB[J],W[J]; m=[round(float(tief(*oeffne(g,zwischen(V3,y))).max()),1) for y in np.linspace(0,1,17)]
    st(t,n,'Kosten',round(o.cost,1),'Normale',nd.round(2),'Tiefe',m,'\n   dp mm',(V3[:,:3]*10).round(0).tolist(),'dreh',(V3[:,3:6]*10).round(0).tolist(),'MCP',(V3[:,11:27:4]*10).round(0).tolist(),'PIP',(V3[:,12:27:4]*10).round(0).tolist()); return V3
if __name__=='__main__':
    from multiprocessing import Pool
    for t in ('road','gravel'): gross(t)
    st('Gitter'); J=[tuple(x.split(':')) for x in ARG[1].split(',')]; ALT=pickle.load(open('loslassen.pkl','rb')) if os.path.exists('loslassen.pkl') else {}
    for x in ARG[2:]: a,b=x.split('='); START[tuple(a.split(':'))]=ALT[tuple(b.split(':'))]
    with Pool(4) as P: R=P.map(loese,J,chunksize=1)
    ALT.update(dict(zip(J,R))); pickle.dump(ALT,open('loslassen.pkl','wb')); st('fertig')
