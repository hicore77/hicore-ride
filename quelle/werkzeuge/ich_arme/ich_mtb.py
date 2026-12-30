"""Mountainbike in ich.bin erneuern, ohne Stoffe, Netze und Bilder neu zu rechnen: Lenker aus cockpit.pkl (mtb) und die Griffe aus mtb_griffe.py. python3 ich_mtb.py <ich.bin>"""
import sys; sys.path.insert(0,'/tmp/arm')
from griffe import *; import json
P=sys.argv[1]; b=open(P,'rb').read(); n=int(np.frombuffer(b[4:8],'<u4')[0]); H=json.loads(b[8:8+n]); D=b[8+n:]; T=[]; off=0
TY=dict(p='<i2',nor='i1',uv='<u2',dat='u1',ji='u1',jw='u1',idx='<u2',col='u1',met='u1')
def leg(a):
    global off; q=a.tobytes(); q+=b'\0'*(-len(q)%4); o=off; T.append(q); off+=len(q); return [o,int(a.size)]
def alt(d):
    for k in TY:
        if k in d: d[k]=leg(np.frombuffer(D,TY[k],d[k][1],d[k][0]))
for d in H['netz'].values(): alt(d)
sr=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055); pos=lambda X:np.round(X/(1.8/32767)).astype('<i2'); ordne=lambda F:F[np.argsort(F.min(1),kind='stable')]
for t in ('road','gravel'):
    for d in H['rad'][t].values(): alt(d)
R={}
for k in ('rub','hart'):
    d=CO['mtb'][k]; n=len(d['V']); U=d['U']; u0=U.min(0); us=np.maximum(U.max(0)-u0,1e-6); R[k]=dict(n=n,p=leg(np.c_[pos(d['V']),np.zeros(n)].astype('<i2')),nor=leg(np.c_[np.round(d['N']*127),np.zeros(n)].astype('i1')),uv=leg(np.round((U-u0)/us*65535).astype('<u2')),u0=u0.tolist(),us=us.tolist(),col=leg(np.round(np.c_[sr(d['C'][:,:3].clip(0,1)),d['C'][:,3]]*255).astype('u1')),met=leg(np.round(np.c_[d['C'][:,4],d['C'][:,5],np.zeros((n,2))].clip(0,1)*255).astype('u1')),idx=leg(ordne(d['F']).astype('<u2').ravel()))
H['rad']['mtb']=R
q4=lambda R:[round(float(x),5) for x in Ro.from_matrix(R).as_quat()]; EL=['wrist.L']*4+sum([[f'metacarpal{f-1}.L' if f>1 else 'wrist.L',f'finger{f}-1.L',f'finger{f}-2.L'] for f in range(1,6)],[])
H['griff']['mtb']={n:(lambda g:dict(q=q4(g['H'][0]),p=[round(float(x),5) for x in g['H'][0]@H0+g['H'][1]],f=[q4(g['M'][e][0].T@g['M'][k][0]) for k,e in zip(AB[7:],EL)]))(pickle.load(open(f'/tmp/arm/fg_{n}.pkl','rb'))) for n in ('griff','griffr','griffb','dau0','dau1','zug0','zug1')}
j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(P,'wb').write(np.array([0x48434931,len(j)],'<u4').tobytes()+j+b''.join(T)); print('ich.bin',len(b),'->',8+len(j)+off)
