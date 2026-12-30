import sys; sys.argv.append('--alt')
from weg_zeit import *
def tips(fi): i=IX[FG==fi]; j=BI[f'finger{fi}-3.L']; return i[W[i][:,j]>.75]
IXA=IX[::1]; FGA=FG
def pose(x,F0):
    F={'wolb':F0['wolb'],1:([F0[1][0][k]+x[6+k]*10 for k in range(3)],F0[1][1]+x[9]*10,F0[1][2]+x[10]*10)}
    for fi in (2,3,4,5): F[fi]=[F0[fi][k]+x[11+(fi-2)*4+k]*10 for k in range(4)]
    return F
def bau(t,g,F0,x):
    F=pose(x,F0); f=f_aus(F,pickle.load(open('fg_bereit.pkl','rb'))['H']) if 0 else f_aus(F,HB); D=Ro.from_rotvec(np.radians(x[3:6]*5)); p=g['p']+x[:3]*.005; q=(D*Ro.from_quat(g['q'])).as_quat(); return p,q,f,F
HB=pickle.load(open('fg_bereit.pkl','rb'))['H']
def loes(t,n,w,vor=None,fest=False,nf=25):
    g=G[t][n]; F0=pickle.load(open(f'fg_{n}.pkl','rb'))['F']; gL,gB=gitter(t,w); ti=[tips(2),tips(3)]; V,Wg=VB[IX],W[IX]; pos={i:k for k,i in enumerate(IX)}; tk=[np.array([pos[i] for i in a]) for a in ti]
    X0=haut(V,Wg,knochen(g['p'],g['q'],g['f'])); T0=[X0[k] for k in tk]; x0=np.zeros(27); fr=np.arange(27) if not fest else np.arange(6,27)
    if fest: x0[:6]=vor[:6]; x0[6:11]=vor[6:11]; fr=np.arange(11,27)
    def res(v,det=False):
        x=x0.copy(); x[fr]=v-1; p,q,f,F=bau(t,g,F0,x); X=haut(V,Wg,knochen(p,q,f)); l=-gL(X)*1000; b=-gB(X)*1000
        if det: return x,p,q,f,F,{k:(l[FG==k].max().round(1),b[FG==k].max().round(1)) for k in range(6)},[l[k].max().round(2) for k in tk]
        r=[np.maximum(0,l-.3)*.8,np.maximum(0,b-1.0)*.25]; r+=[np.array([np.sort(l[k])[-6:].mean()-0.0])*1.2 for k in tk]; r+=[((X[k].mean(0)-T)*1000*np.array([.5,.12,.12])) for k,T in zip(tk,[a.mean(0) for a in T0])]
        r+=[x[:3]*.5,x[3:6]*.6,x[6:]*.45,np.array([max(0,-F[fi][k])*.2 for fi in (2,3,4,5) for k in (1,2)])]; return np.concatenate(r)
    o=least_squares(res,x0[fr]+1,max_nfev=nf,diff_step=1e-2); return res(o.x,True)
if __name__=='__main__':
    E={}
    for t in ('road','gravel'):
        st(t); a=loes(t,'bereit',0.); st(t,'bereit dp mm',(a[0][:3]*5).round(1),'dreh',(a[0][3:6]*5).round(1),'Daumen',(a[0][6:11]*10).round(0),'Finger',(a[0][11:]*10).round(0).tolist(),a[5],a[6])
        b=loes(t,'bremse',ZUG[t],a[0],True); st(t,'bremse Finger',(b[0][11:]*10).round(0).tolist(),b[5],b[6]); E[t]=(a,b)
    pickle.dump({t:[dict(p=y[1],q=y[2],f=y[3],F=y[4]) for y in e] for t,e in E.items()},open('neu_bereit.pkl','wb'))
