"""0.538.0 Umgreifen ohne Durchdringen: misst und plant den Weg der Finger um den Bremshebel und der Hand zwischen den Griffen. python3 weg.py mess|plan <Repo>"""
import sys; sys.path.insert(0,'/tmp/arm'); ARG=list(sys.argv); sys.argv=ARG[:1]
from opt import *; import json
from scipy.spatial.transform import Slerp
REPO='/home/user/hicore-ride'
b=open(REPO+'/quelle/ich/ich.bin','rb').read(); n=int(np.frombuffer(b[4:8],'<u4')[0]); H=json.loads(b[8:8+n]); D=b[8+n:]; A=lambda T,a:np.frombuffer(D,T,a[1],a[0])
EL=['wrist.L']*4+sum([[f'metacarpal{f-1}.L' if f>1 else 'wrist.L',f'finger{f}-1.L',f'finger{f}-2.L'] for f in range(1,6)],[]); NA=AB[7:]
qn=lambda q:np.array(q,float)/np.linalg.norm(q,axis=-1,keepdims=True)
def slerp(a,b,t):
    a=np.asarray(a,float); b=np.asarray(b,float); d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); d=np.abs(d).clip(-1,1); th=np.arccos(d); s=np.sin(th); w0=np.where(s<1e-6,1-t,np.sin((1-t)*th)/np.maximum(s,1e-9)); w1=np.where(s<1e-6,t,np.sin(t*th)/np.maximum(s,1e-9)); return qn(a*w0+b*w1)
G={t:{k:dict(p=np.array(v['p']),q=qn(v['q']),f=qn(v['f'])) for k,v in g.items()} for t,g in H['griff'].items()}; P={k:qn(v if isinstance(v[0],list) else np.reshape(v,(-1,4))) for k,v in H['pose'].items()}
def knochen(p,q,f):
    M={}; R=Ro.from_quat(q).as_matrix(); M['wrist.L']=(R,np.array(p)-R@H0); F=Ro.from_quat(f).as_matrix()
    for i,(k,e) in enumerate(zip(NA,EL)): Re,te=M[e]; Rk=Re@F[i]; M[k]=(Rk,Re@J0[k]+te-Rk@J0[k])
    return knochen_nur(M)
def teil(t,w):   # Lenker und Hebel (Winkel w) als Abstandsfelder
    L=[];B=[]
    for d in H['rad'][t].values():
        V=A('<i2',d['p']).reshape(-1,4)[:,:3]*(1.8/32767); N=A('i1',d['nor']).reshape(-1,4)[:,:3]/127.; m=A('u1',d['met']).reshape(-1,4)[:,1]; F=A('<u2',d['idx']).reshape(-1,3).astype(int); h=(m[F]>110).all(1); g=(m[F]>50).all(1)&~h
        V2=V.copy(); N2=N.copy(); c,s=np.cos(w),np.sin(w)
        if t=='mtb': a=w; X0,Z0=.231,.4456; R=lambda q,o:np.stack([o[0]+(q[:,0]-o[0])*np.cos(a)+(q[:,2]-o[1])*np.sin(a),q[:,1],o[1]-(q[:,0]-o[0])*np.sin(a)+(q[:,2]-o[1])*np.cos(a)],1); O=(X0,Z0)
        else:
            y0,z0=HPV[t]; R=lambda q,o:np.stack([q[:,0],o[0]+(q[:,1]-o[0])*c-(q[:,2]-o[1])*s,o[1]+(q[:,1]-o[0])*s+(q[:,2]-o[1])*c],1); O=(y0,z0)
        hv=m>110; V2[hv]=R(V,O)[hv]; N2[hv]=R(N,(0,0))[hv]
        if h.any(): L.append(dict(V=V2,F=F[h],N=N2))
        if (~h).any(): B.append(dict(V=V2,F=F[~h],N=N2))
    return Fest(L),Fest(B)
HPV={'road':(.870,.697),'gravel':(.932,.642)}
IX=np.where(W[:,[BI['wrist.L']]+[BI[n] for n in NA if n in BI]].sum(1)>.7)[0]; WA=W[IX].argmax(1); FG=np.array([int(AB[w][6]) if AB[w].startswith('finger') else 0 for w in WA])

sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def griff(t,w0,bf,bk,ohne=False):   # Abbild von HND.griff in src.html
    g=G[t]; w=[sst(0,1,x) for x in w0]
    if 'griff' in g: L=[(g['griff'],1)]
    else: L=sorted([(g['hoods'],w[1]+w[3]),(g['tops'],w[0]),(g['drops'],w[2]),(g['bogen'],w[4])],key=lambda a:-a[1])
    s=0; p=q=f=None
    for G_,k in L:
        if k<.004: continue
        s+=k; T=k/s
        if T>=1: p,q,f=G_['p'].copy(),G_['q'].copy(),G_['f'].copy()
        else: p=p+(G_['p']-p)*T; q=slerp(q,G_['q'],T); f=slerp(f,G_['f'],T)
    if 'griff' not in g:
        u=L[0][1]/(s or 1); l=np.clip((1-u)*2,0,1); ut=np.clip(4*w[2]*(1-w[2]),0,1)
        if l>.01: p[1]+=.032*l*(1-.6*ut); p[0]+=.010*l+.040*ut; f=slerp(f,P['locker'],.55*l)
    B=g.get('bereit') or g.get('griffr')
    if bf>.002:
        a=sst(0,1,bf); h=1 if 'griff' in g else sst(.4,.95,w[1]+w[3]); u=a*h; z=np.sin(np.pi*a)*h
        if u>.001:
            p=p+(B['p']-p)*u; q=slerp(q,B['q'],u); 
            if 'griff' not in g: p[0]+=.007*z
            f=slerp(f,B['f'],u)
            if z>.01: f=f.copy(); f[7:13]=slerp(f[7:13],P['offen'][7:13],.8*z)
    if bk>.002: B=g.get('bremse') or g.get('griffb'); p=p+(B['p']-p)*bk; q=slerp(q,B['q'],bk); f=slerp(f,B['f'],bk)
    return p,q,f
_T={}
def fst(t,w=0.): 
    k=(t,round(w,3)); 
    if k not in _T: _T[k]=teil(t,w)
    return _T[k]
ZUG={'road':np.radians(11),'gravel':np.radians(11),'mtb':np.radians(12)}
def tiefe(t,p,q,f,w=0.):
    X=haut(VB[IX],W[IX],knochen(p,q,f)); L,B=fst(t,w); return -L(X)[0]*1000,-B(X)[0]*1000
def zeile(t,p,q,f,w=0.):
    l,b=tiefe(t,p,q,f,w); o=[f'Hebel {l.max():4.1f} (F{FG[l.argmax()]})']+[f'Lenker {b.max():4.1f} (F{FG[b.argmax()]})']; return ' '.join(o)
if __name__=='__main__':
    for t in ('road','gravel','mtb'):
        print('=====',t,'Finger an den Hebel')
        for i in range(0,11): print(f'{i/10:.1f}',zeile(t,*griff(t,[0,1,0,0,0],i/10,0)))
        for k in (.5,1): print('gezogen',k,zeile(t,*griff(t,[0,1,0,0,0],1,k),w=ZUG[t]*k))
