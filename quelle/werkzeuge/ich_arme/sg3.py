import sys,time
from schalt_griffe import *
b,n=sys.argv[1:3]; t='road'; a0=time.time(); g=basis(t,b); Z={2:P(t,.55,.12),3:P(t,.55,.45)} if n=='gr' else {2:P(t,.60,.12)}
R=[loes(t,n+'0',g,Z,s,wrot=w,wmv=w*2) for s,w in (({2:(30,20,10,0),3:(40,20,10,0)},.15),({2:(10,20,14,8),3:(28,8,4,-5)},.4))]
r=min(R,key=lambda r:r['k']); pickle.dump(r,open(f'fg_t_{b}_{n}0.pkl','wb')); print(b,n,round(time.time()-a0),'s')
