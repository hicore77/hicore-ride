"""Packt Netze, Knochen, Griffe und Lenker in ich.bin (Kopf JSON) und Bilder"""
from haltung import *; from stoff_ein import armlage; import json,os
from scipy.spatial.transform import Rotation as Ro
O=pickle.load(open('netze.pkl','rb')); AO=pickle.load(open('ao.pkl','rb')); D=pickle.load(open('binde.pkl','rb')); CP=pickle.load(open('cockpit.pkl','rb')); Tb=pickle.load(open('rumpf_T.pkl','rb')); AUS='/tmp/arm/aus/'; os.makedirs(AUS,exist_ok=True)
teile=[];off=0; H=dict(netz={},rad={})
def leg(a):
    global off; b=a.tobytes(); b+=b'\0'*(-len(b)%4); o=off; teile.append(b); off+=len(b); return [o,int(a.size)]
sr=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
PS=1.8/32767
def pos(X): assert np.abs(X).max()<1.8,np.abs(X).max(); return np.round(X/PS).astype('<i2')
def ordne(F):   # Reihenfolge für den Punktspeicher der Grafikkarte: einfach nach kleinstem Punkt
    return F[np.argsort(F.min(1),kind='stable')]
for k,d in O.items():
    X=d['X']; n=len(X); W=d['W']; ix=np.argsort(-W,axis=1)[:,:4]; w=np.take_along_axis(W,ix,1); w/=w.sum(1,keepdims=True); wq=np.floor(w*255+.5).astype(int); wq[:,0]+=255-wq.sum(1)
    uv=d['uv'].copy(); 
    if k in('haut','armling'): uv[:,1]=1-uv[:,1]
    s=d['s']; um=d['um']; a2=W[:,2:NB].sum(1); ao=AO[k]; 
    F=d['F']; zone=np.zeros(len(F),int)
    if k=='haut':
        ist=(d['ft'][F].mean(1)); sF=s[F].mean(1); fq=d['ft']; F_=sF>.74; F=F[F_]; sF=sF[F_]; ist=ist[F_]; hwv=d['W'][:,6:NB].sum(1)[F].mean(1); from scipy.spatial import cKDTree
        from bilder import FI
        dau=(FI[cKDTree(VB).query(d['R'])[1]]==1)[F].mean(1)>.5; zone=np.where(sF<1.88,1,np.where(sF<1.965,2,np.where(ist<np.where(dau,.88,.68),3,4)))
    if k=='armling': sF=s[F].mean(1); zone=np.where(sF<.60,0,1); 
    o=np.argsort(zone,kind='stable'); F=F[o]; zone=zone[o]; Z=[int((zone==z).sum()*3) for z in range(5)]
    F=np.concatenate([ordne(F[zone==z]) for z in range(5) if (zone==z).any()]); i,F=np.unique(F,return_inverse=True); F=F.reshape(-1,3); n=len(i)
    Nn=d['N'][i]; Nn=Nn/np.maximum(np.linalg.norm(Nn,axis=1),1e-9)[:,None]
    H['netz'][k]=dict(n=n,p=leg(np.c_[pos(X[i]),np.zeros(n,'<i2')].astype('<i2')),nor=leg(np.c_[np.round(Nn*127),np.zeros(n)].astype('i1')),uv=leg(np.round(uv[i].clip(0,1)*65535).astype('<u2')),dat=leg(np.round(np.c_[ao[i].clip(0,1),(s[i]/2.4).clip(0,1),(um[i]/2).clip(0,1),a2[i].clip(0,1)]*255).astype('u1')),ji=leg(ix[i].astype('u1')),jw=leg(wq[i].clip(0,255).astype('u1')),idx=leg(F.astype('<u2').ravel()),z=Z)
for t in ('road','gravel','mtb'):
    R={}
    for k in ('tape','rub','hart'):
        d=CP[t][k]
        if d is None: continue
        n=len(d['V']); U=d['U']; u0=U.min(0); us=np.maximum(U.max(0)-u0,1e-6); R[k]=dict(n=n,p=leg(np.c_[pos(d['V']),np.zeros(n)].astype('<i2')),nor=leg(np.c_[np.round(d['N']*127),np.zeros(n)].astype('i1')),uv=leg(np.round((U-u0)/us*65535).astype('<u2')),u0=u0.tolist(),us=us.tolist(),col=leg(np.round(np.c_[sr(d['C'][:,:3].clip(0,1)),d['C'][:,3]]*255).astype('u1')),met=leg(np.round(np.c_[d['C'][:,4],d['C'][:,5],np.zeros((n,2))].clip(0,1)*255).astype('u1')),idx=leg(ordne(d['F']).astype('<u2').ravel()))
    H['rad'][t]=R
q4=lambda R:[round(float(x),5) for x in Ro.from_matrix(R).as_quat()]; v3=lambda v:[round(float(x),5) for x in v]
M=D['M']; H['kn']=[n[:-2] for n in AB]; H['J']=[v3(J0[n]) for n in AB]; H['bind']=[[q4(M[n][0]),v3(M[n][1])] for n in AB]+[[q4(Tb[0]),v3(Tb[1])]]
H['S0'],H['E0'],H['H0']=v3(S0),v3(E0),v3(H0); H['n0']=v3(no(np.cross(E0-S0,H0-E0))); H['HF']=q4(HF if np.linalg.det(HF)>0 else HF*[1,1,-1]); print('det HF',np.linalg.det(HF)); H['LU'],H['LF']=round(LU,5),round(LF,5); H['SCH']=v3(SCH); H['AUGE']={k:v3(v) for k,v in AUGE.items()}; H['POL']=POL; H['bI']=dict(S=v3(D['I']['S']),E=v3(D['I']['E']),H=v3(D['I']['H']),k=float(D['I']['k']))
H['Rumpf0']=v3(Tb[1]-D['T'][1])
EL=['wrist.L']*4+sum([[f'metacarpal{f-1}.L' if f>1 else 'wrist.L',f'finger{f}-1.L',f'finger{f}-2.L'] for f in range(1,6)],[])
def lok(M_): return [q4(M_[e][0].T@M_[n][0]) for n,e in zip(AB[7:],EL)]
def griff(Hm,M_): return dict(q=q4(Hm[0]),p=v3(Hm[0]@H0+Hm[1]),f=lok(M_))
G={n:pickle.load(open(f'fg_{n}.pkl','rb')) for n in ('hoods','bereit','bremse','bogen','tops','drops','griff','griffb')};
def kabsch(A,B): a,b=A.mean(0),B.mean(0); U,S,Vt=np.linalg.svd((A-a).T@(B-b)); d=np.sign(np.linalg.det(Vt.T@U.T)); R=Vt.T@np.diag([1,1,d])@U.T; return R,b-R@a
r,g=CP['road'],CP['gravel']; TH=kabsch(r['hood'],g['hood']); print('hoods',np.degrees(Ro.from_matrix(TH[0]).magnitude()),np.abs((TH[0]@r['hood'].T).T+TH[1]-g['hood']).max())
bar=r['bar']; def_=lambda p:np.argsort(np.linalg.norm(bar-p,axis=1))[:90]
def naeh(p): i=def_(np.array(p)); T=kabsch(r['bar'][i],g['bar'][i]); print('  Rest',np.abs((T[0]@r['bar'][i].T).T+T[1]-g['bar'][i]).max().round(4),np.degrees(Ro.from_matrix(T[0]).magnitude()).round(1)); return T
TD=naeh((.21,.77,.60)); TT=naeh((.12,.90,.50)); TB=naeh((.208,.863,.560))
mv=lambda T,g_:dict(H=mal(T,g_['H']),M={n:mal(T,m) for n,m in g_['M'].items()})
Q={'road':{n:griff(G[n]['H'],G[n]['M']) for n in ('tops','hoods','bereit','bremse','bogen','drops')},'mtb':{n:griff(G[n]['H'],G[n]['M']) for n in ('griff','griffb')}}; Q['gravel']={n:(lambda x:griff(x['H'],x['M']))(mv(T,G[n])) for n,T in (('tops',TT),('hoods',TH),('bereit',TH),('bremse',TH),('bogen',TB),('drops',TD))}; H['griff']=Q
I_=(np.eye(3),np.zeros(3)); frei={
 'offen':{2:(4,8,6,7),3:(2,7,5,1),4:(4,9,6,-4),5:(6,12,8,-10),1:((-8,-6,0),4,6),'wolb':(0,0,2,4)},
 'daumen':{2:(74,96,60,0),3:(78,98,62,0),4:(80,98,62,0),5:(82,96,60,0),1:((-22,-14,0),-6,-4),'wolb':(0,0,4,9)},
 'flasche':{2:(38,48,30,4),3:(42,50,32,0),4:(44,52,32,-3),5:(46,50,30,-8),1:((38,10,0),16,18),'wolb':(0,0,5,10)},
 'locker':{2:(16,26,16,2),3:(22,32,20,0),4:(26,36,22,-2),5:(30,38,22,-5),1:((14,8,0),12,14),'wolb':(0,0,3,6)},
 'faust':{2:(66,82,48,0),3:(70,86,50,0),4:(72,88,50,0),5:(74,86,48,0),1:((44,20,0),24,34),'wolb':(0,0,4,9)}}
def grund(f):
    """Hauptfarbe je Seite (links, rechts) am Rumpf eines Trikotbilds, linear"""
    from PIL import Image
    I=np.asarray(Image.open(f).convert('RGB').resize((512,512))); o=[]
    for h in (I[220:400,:256],I[220:400,256:]):
        p=h.reshape(-1,3); q=(p//32)@[64,8,1]; b,c=np.unique(q,return_counts=True); z=(p[q==b[c.argmax()]] if c.max()>.3*len(q) else p).mean(0)/255*(1 if c.max()>.3*len(q) else .85); o.append([round(float(x),4) for x in np.where(z<=.04045,z/12.92,((z+.055)/1.055)**2.4)])
    return o
import glob; H['tr']={os.path.basename(f)[:-4]:grund(f) for f in sorted(glob.glob('tr/*.png'))}; print(H['tr'])
H['pose']={k:lok(hand(I_,g)) for k,g in frei.items()}
j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(AUS+'ich.bin','wb').write(np.array([0x48434931,len(j)],'<u4').tobytes()+j+b''.join(teile)); print('ich.bin',os.path.getsize(AUS+'ich.bin'),'Kopf',len(j)); print({k:(v['n'],v['z']) for k,v in H['netz'].items()})
# Bilder
from PIL import Image
def jpg(q,n,g=88,**k): Image.open(q).convert('RGB').save(AUS+n,quality=g,subsampling=k.get('ss',2),optimize=True)
jpg('haut.png','ich_haut.jpg'); jpg('haut_n.png','ich_haut_n.jpg',86,ss=0); jpg('gewebe_n.png','ich_gewebe_n.jpg',92,ss=0)
for n in ('kurz','lang'): jpg(f'hs_{n}.png',f'ich_hs_{n}.jpg',90,ss=0); jpg(f'hs_{n}_n.png',f'ich_hs_{n}_n.jpg',86,ss=0)
for n in ('trikot','jacke'): jpg(f'{n}_n.png',f'ich_{n}_n.jpg',90,ss=0)
jpg('jacke.png','ich_jacke.jpg',92,ss=0)
for f in sorted(os.listdir('tr')): jpg('tr/'+f,'ich_tr_'+f[:-4]+'.jpg',88)
print(sum(os.path.getsize(AUS+f) for f in os.listdir(AUS))//1024,'KB',{f:os.path.getsize(AUS+f)//1024 for f in sorted(os.listdir(AUS))})
