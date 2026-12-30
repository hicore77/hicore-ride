"""Mountainbike-Hand (0.533.0): fg_griff (alle Finger über den Lenker um den Griff, Daumen darunter), fg_griffr (Zeige- und Mittelfinger auf dem Hebel in Ruhe), fg_griffb (gezogen),
   fg_dau0/fg_dau1 (Daumen am großen Schalthebel, gedrückt), fg_zug0/fg_zug1 (Zeigefinger am kleinen Hebel, gezogen). python3 mtb_griffe.py [Namen]; Hand liegt überall gleich, nur die genannten Finger werden neu gelöst"""
import sys; sys.path.insert(0,'/tmp/arm')
from griffe import *
FS={}
def fst(t): return FS.setdefault(t,fest(t))
def sp(n,g,t): pickle.dump(g,open(f'/tmp/arm/fg_{n}.pkl','wb'))
def nurF(t,n,g0,Z,start,ruhe,stufen_=((.012,.25,10),(.005,.6,12),(.0010,1,24)),dH=(0,0,0),wz=45,aus=None,Zm=None,nat=.10,laut=True,ab=None):
    """Finger Z.keys() neu lösen; Z Zielpunkt der Fingerkuppe; stufen_ (erlaubte Tiefe, Zielgewicht, Schritte)"""
    fs=fst(t); H=(g0['H'][0],g0['H'][1]+np.array(dH)); FN=list(Z); ix=np.where(W[:,[BI[f'finger{f}-{j}.L'] for f in FN for j in (1,2,3)]].sum(1)>.6)[0]; ko=np.unique(np.concatenate([ix]+[PAD[(f,j)] for f in FN for j in (2,3)])); pos={v:i for i,v in enumerate(ko)}; S=np.array([pos[v] for v in ix]); PD={f:np.array([pos[v] for v in PAD[(f,3)]]) for f in FN}; PM={f:np.array([pos[v] for v in PAD[(f,2)]]) for f in FN}
    fl=lambda f,v:np.array([*v[0],v[1],v[2]],float)/30 if f==1 else np.array(v[:4],float)/30
    L1=(np.array([-60,-60,-60,-25,-15]),np.array([85,60,60,60,80])); lo=np.concatenate([L1[0] if f==1 else [l[0] for l in LIM[f]] for f in FN])/30; hi=np.concatenate([L1[1] if f==1 else [l[1] for l in LIM[f]] for f in FN])/30; 
    if ab: lo[3::4]=-ab/30; hi[3::4]=ab/30
    off=np.r_[0,np.cumsum([5 if f==1 else 4 for f in FN])]
    x=np.clip(np.concatenate([fl(f,start[f]) for f in FN]),lo+1e-3,hi-1e-3); xr=np.concatenate([fl(f,ruhe[f]) for f in FN])
    def FF(x):
        F=dict(g0['F'])
        for i,f in enumerate(FN): q=x[off[i]:off[i+1]]*30; F[f]=((q[0],q[1],q[2]),q[3],q[4]) if f==1 else tuple(q)
        return F
    for dk,wg,it in stufen_:
        def f(x):
            X=haut(VB[ko],W[ko],knochen_nur(hand(H,FF(x)))); sd,_,_=fs(X); r=[np.maximum(0,-sd[S]-dk)*450]
            for i,q in enumerate(FN):
                s=np.sort(sd[PD[q]]); r.append([(s[:max(2,len(s)//3)].mean()+.0004)*350*wg]); r.append((X[PD[q]].mean(0)-np.array(Z[q]))*wz*wg)
                if Zm and q in Zm: r.append((X[PM[q]].mean(0)-np.array(Zm[q]))*wz*.6*wg)
                if q>1: r.append([(x[off[i]+2]-.62*x[off[i]+1])*.2])
            r.append((x-xr)*nat); return np.concatenate(r)
        o=least_squares(f,x,bounds=(lo,hi),max_nfev=it,diff_step=1e-3); x=o.x
    F=FF(x); M=hand(H,F); X=punkte(M,ix); sd,_,_=fs(X); Y=haut(VB[ko],W[ko],knochen_nur(M))
    if laut: print(t,n,'Kosten',round(o.cost,3),{q:(np.round(np.r_[F[q][0],F[q][1:]]) if q==1 else np.round(F[q])).astype(int).tolist() for q in FN},'tiefster mm',(sd.min()*1000).round(1),(sd<-.0015).sum(),{q:Y[PD[q]].mean(0).round(3).tolist() for q in FN})
    return dict(H=H,F=F,M=M,p=H[0]@H0+H[1],k=o.cost,dk=sd.min())
C=CO['mtb']; pkt=lambda P,x:P[np.abs(P[:,0]-x).argmin()]
RUH1=((22,1,3),-3,6)
def _ein(a): return nurF(*a[0],**a[1],laut=False)
def viele(t,n,g0,Z,St,ruhe,**k):
    """mehrere Startlagen gleichzeitig, beste nehmen (Einzelstart bleibt sonst leicht hinter Griff oder Hebel hängen)"""
    from multiprocessing import Pool
    fst(t)
    with Pool(4) as P: R=P.map(_ein,[((t,n,g0,Z,s if isinstance(s,dict) else {next(iter(Z)):s},ruhe),k) for s in St])
    b=min(R,key=lambda r:r['k']); ko=[(f,punkte(b['M'],PAD[(f,3)]).mean(0).round(3).tolist(),np.round(np.r_[b['F'][f][0],b['F'][f][1:]] if f==1 else b['F'][f]).astype(int).tolist()) for f in Z]; print(t,n,'Kosten',np.round(sorted(r['k'] for r in R),2),'tiefster mm',round(b['dk']*1000,1),ko,'Ziel',{f:np.round(z,3).tolist() for f,z in Z.items()}); return b
DS=[((a,b,c),e,f) for a,b,c,e,f in ((22,1,3,-3,6),(40,0,0,0,10),(10,25,0,10,10),(30,-25,10,0,20),(20,10,30,-10,0),(20,10,-30,-10,0),(45,20,-20,15,25),(0,-10,20,20,20))]
ZS=[(62,2,2,-6),(50,10,4,-10),(70,5,10,-4),(45,35,20,-8),(75,15,10,-12),(60,30,30,0),(55,8,40,-10),(40,30,30,-13)]
if __name__=='__main__':
    N=sys.argv[1:] or ['griff','griffr','griffb','dau','zug']
    g=pickle.load(open('/tmp/arm/fg_griff_alt.pkl','rb'))
    if 'griff' in N:
        a=viele('mtb','griff',g,{2:(.2820,1.003,.3935)},[(44,46,30,2),(46,50,34,0),(40,44,40,2)],{2:(46,47,31,1)}); a=viele('mtb','griff',a,{1:(.2475,.9950,.4010)},DS,{1:RUH1},Zm={1:(.266,.9985,.3790)}); sp('griff',a,'mtb')
    g=pickle.load(open('/tmp/arm/fg_griff.pkl','rb')); F0=g['F']
    for n,t in (('griffr','mtb'),('griffb','mtb_b')):
        if n in N:
            H=CO[t]['hebel']; z={2:pkt(H,.286)+[0,-.003,.0085],3:pkt(H,.305)+[0,-.003,.0085]}; st={2:(-14,22,14,4),3:(-10,24,16,0)}; a=nurF(t,n,g,z,st,st); sp(n,a,t)
    if 'dau' in N:
        for n,t in (('dau0','mtb'),('dau1','mtb_g')):
            P=CO[t]['gross']; z={1:pkt(P,.232 if n=='dau0' else .238)+[.002,.002,-.0085]}; a=viele(t,n,g,z,DS,{1:F0[1]},nat=.05); sp(n,a,t)
    if 'zug' in N:
        for n,t in (('zug0','mtb'),('zug1','mtb_k')):
            P=CO[t]['klein']; z={2:pkt(P,.246 if n=='zug0' else .249)+[.002,-.001,.0095]}; st=ZS if n=='zug0' else [{2:a['F'][2]},{2:tuple(np.array(a['F'][2][:4])+[6,8,6,0])},{2:tuple(np.array(a['F'][2][:4])+[-4,14,12,0])}]; a=viele(t,n,g,z,st,{2:(60,12,16,-6)},nat=.03,wz=160,dH=(-.012,0,.004),ab=24); sp(n,a,t)
