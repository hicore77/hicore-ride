import sys,time
from schalt_griffe import *
t,b,n=sys.argv[1:4]; a0=time.time(); g=basis(t,b); r0=pickle.load(open(f'fg_t_{b}_{n}0.pkl','rb')); A4=mal(LAGE[t][b],(np.eye(3),np.zeros(3))); HA_={'halt':{4:(A4[0]@np.array([.240,.812,.662])+A4[1],60)}} if b=='hoods' and n=='gr' else {}; YR={'gr':{2:(.55,.12),3:(.55,.45)},'kl':{2:(.60,.12)}}[n]
Z=lambda t:{f:P(t,*v) for f,v in YR.items()}; kurz=((.004,1,6),(.0010,1,14)); q=dict(wrot=.3,wmv=.8)
if t!='road' or HA_: r0=loes(t,n+'0',g,Z(t),r0['F'],x0=r0['x'][:6],st=((.012,.8,5),(.004,1,6),(.0010,1,14)),**q,**HA_)
r1=loes(t+'_g' if n=='gr' else t+'_k',n+'1',g,Z(t+('_g' if n=='gr' else '_k')),r0['F'],x0=r0['x'][:6],anker=r0['x'][:6],st=kurz,wrot=1.5,wmv=3,**HA_)
for k,r in ((0,r0),(1,r1)): pickle.dump(r,open(f'fg_{t}_{b}_{n}{k}.pkl','wb'))
print(t,b,n,round(time.time()-a0),'s')
