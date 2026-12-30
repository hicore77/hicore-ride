from loslassen import *
LO=pickle.load(open('loslassen.pkl','rb'))
def frei_bei(t,n,y): return oeffne(G[t][n],zwischen(LO[(t,n)],y))
def mix(A,B,u): return A[0]+(B[0]-A[0])*u,slerp(A[1],B[1],u),slerp(A[2],B[2],u)
def quer(t,a,b,x,hub=0.):   # x 0..1 vom Griff a zum Griff b
    ya=sst(0,.42,x) if 0 else np.clip(x/.42,0,1); yb=np.clip((1-x)/.42,0,1); u=sst(.30,.70,x); p,q,f=mix(frei_bei(t,a,ya),frei_bei(t,b,yb),u); return p+np.array([0,hub*np.sin(np.pi*u),0]),q,f
if __name__=='__main__':
    for t in ('road','gravel'):
        for a,b in (('hoods','tops'),('hoods','drops'),('hoods','bogen'),('tops','bogen'),('tops','drops'),('bogen','drops'),('tops','bereit'),('drops','bereit')):
            r=[]
            for x in np.linspace(0,1,41): l,bb=tiefe(t,*quer(t,a,b,x)); r.append(max(l.max(),bb.max()))
            r=np.array(r); print(t,a,b,'max',r.max().round(1),'innen',r[6:35].max().round(1),np.round(r[::2]).astype(int).tolist())
