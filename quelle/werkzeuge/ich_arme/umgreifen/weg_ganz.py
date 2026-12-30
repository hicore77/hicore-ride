from weg_zeit import *
R=pickle.load(open('wz_mtb.pkl','rb')); R.update(pickle.load(open('wz_rg.pkl','rb')))
E0={t:{fi:R[(t,fi)][0] for fi in (2,3)} for t in ('road','gravel','mtb')}
AXB=no(np.array([1,.025,-.155])); CB=np.array([.30,1.0188,.3905])
def weg_griff(t,x,K=None):  # Haltung auf dem Weg (x = 0..1, w = Bremsgriff)
    G0,G1=(G[t]['griff'],G[t]['griffr']) if t=='mtb' else (G[t]['hoods'],G[t]['bereit']); u=SF[t](x); p=G0['p']+(G1['p']-G0['p'])*u; q=slerp(G0['q'],G1['q'],u); f=slerp(G0['f'],G1['f'],u); K=K or E0[t]
    if t=='mtb': D=Ro.from_rotvec(-np.radians(ROLL['mtb']*RF(x))*AXB); p=CB+D.apply(p-CB); q=(D*Ro.from_quat(q)).as_quat()
    else: p=p+np.array([AUS[t]*RF(x),0,0])
    for fi in (2,3): v=[np.interp(x,TK,K[fi][:,j]) for j in range(4)]; f[4+(fi-1)*3:7+(fi-1)*3]=fq(fi,*v)
    return p,q,f
def genau(t,p,q,f,w=0.):
    l,b=tiefe(t,p,q,f,w); return ' '.join(f'F{k}:{l[FG==k].max():5.1f}/{b[FG==k].max():4.1f}' for k in range(6))
if __name__=='__main__':
    for t in ('road','gravel','mtb'):
        print(t,'je Finger Hebel/Rest mm')
        for x in np.linspace(0,1,17): print(f'{x:.2f}',genau(t,*weg_griff(t,x)))
        B=G[t].get('bremse') or G[t]['griffb']; g1=weg_griff(t,1.)
        for k in (.5,1): print('zug',k,genau(t,g1[0]+(B['p']-g1[0])*k,slerp(g1[1],B['q'],k),slerp(g1[2],B['f'],k),ZUG[t]*k))
