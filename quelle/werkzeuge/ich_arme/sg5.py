import sys
from schalt_griffe import *
t,b,n=sys.argv[1:4]; a=pose(basis(t,b)); c=pose(pickle.load(open(f'fg_{t}_{b}_{n}0.pkl','rb')))
for k,dx in (((0,0),0),((.5,.3),.0),((.8,.4),.004),((.8,.8),.006)): print(t,b,n,k,dx,[(lambda q:(round(q[0],1),q[1] if q[0]<-5 else ''))(tiefe(t,weg(a,c,u,k,dx))) for u in np.linspace(.125,.875,7)],flush=True)
