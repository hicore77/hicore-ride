# Schleifennetz Gravel ganze Welt -> Superkanten mit Landschaft -> se.json
import json,math,time,collections,numpy as np,networkx as nx
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt as edt
t0=time.time(); D=json.load(open('out/dump.json')); N=D['nodes']; E={e[0]:e for e in D['edges']}; A=json.load(open('acc.json')); print(time.time()-t0)
UN=(4,5,6,7,8,9,10,12,14,15)
def steil(e):
    xz=e[15]; y=e[16]; 
    if any(v is None for v in y): return 0
    P=np.array(xz).reshape(-1,2); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; L=s[-1]
    if L<15: return 0
    w=min(30,L); q=np.arange(0,L-w+.01,10); return float(np.max(np.abs(np.interp(q+w,s,y)-np.interp(q,s,y)))/w)
def typ(e):
    if e[4]=='r': return 'R'
    if e[4]=='w': return 'G' if e[5] in UN else 'P'
    return 'G' if e[5] in UN else 'P' if e[3]==27 else 'S'
def ok(k):
    e=E[k]; a=A[str(k)][0]
    if e[1]==e[2] or e[10] or e[11]: return False
    if e[4]!='r' and a=='nein': return False
    if e[4]=='w' and (a=='fuss' or (e[3]==12 and a!='ok') or (e[3]==14 and a!='ok') or e[3]==15): return False
    if e[4]=='w' and e[5] in (10,11): return False
    if e[4]=='w' and (e[6]&15)==5 and e[5] in (8,9): return False
    m=A[str(k)]
    if m[5] in('horrible','very_horrible','impassable') or m[6][:1] in('2','3','4','5','6'): return False
    return True
K=[k for k in E if ok(k)]; ST={k:steil(E[k]) for k in K if E[k][4]=='w'}; K=[k for k in K if ST.get(k,0)<=(0.22 if E[k][17] else 0.16)]; print('erlaubt',round(sum(E[k][7] for k in K)/1000),time.time()-t0)
G=nx.MultiGraph(); G.add_edges_from((E[k][1],E[k][2],k) for k in K); big=max(nx.connected_components(G),key=len); G=G.subgraph(big).copy()
while True:
    H=nx.Graph(G); br=[(a,b) for a,b in nx.bridges(H) if G.number_of_edges(a,b)==1]
    if not br: break
    G.remove_edges_from(br); big=max(nx.connected_components(G),key=len); G=G.subgraph(big).copy()
K=[k for *_,k in G.edges(keys=True)]; print('Schleifennetz',{t:round(sum(E[k][7] for k in K if typ(E[k])==t)/1000) for t in 'GPSR'},time.time()-t0)
seen=set(); SE=[]
for n in G:
    if G.degree(n)==2: continue
    for _,m,k in G.edges(n,keys=True):
        if k in seen: continue
        ch=[(k,n)]; seen.add(k); cur=m; last=k
        while G.degree(cur)==2:
            nk=[(q,w) for _,w,q in G.edges(cur,keys=True) if q!=last]
            if not nk: break
            q,w=nk[0]; ch.append((q,cur)); seen.add(q); last=q; cur=w
        SE.append((n,cur,ch))
print(len(SE),time.time()-t0)
Z=np.load('land.npz'); X0,Z0,C=-33000,-48000,20; wald=Z['wald'];h=Z['h']; off=Z['feld']|Z['wies']; dw=edt(~Z['wasser'])*C; ort=Z['ort']
def ix(x,z): return np.clip(((z-Z0)/C).astype(int),0,2759),np.clip(((x-X0)/C).astype(int),0,2799)
out=[];AP=[];AI=[]
for a,b,ch in SE:
    ru=0
    P=[];Y=[];T=[];S=collections.Counter();own=[];b1=pf=0
    for k,frm in ch:
        e=E[k]; q=list(zip(e[15][::2],e[15][1::2])); y=[v if v is not None else 0 for v in e[16]]
        if e[1]!=frm: q=q[::-1]; y=y[::-1]
        P+=q if not P else q[1:]; Y+=y if not Y else y[1:]; t=typ(e); S[t]+=e[7]; b1+=e[7]*(t=='R' and e[3]<=1); pf+=e[7]*(e[4]=='w' and e[3]==11)
        ru+=e[7]*(e[4]=='w' and ((e[6]&15)>=4 or e[5] in(7,8,9) or (e[3]==11 and not e[17])))
        if T and T[-1][0]==t: T[-1][1]+=e[7]
        else: T.append([t,e[7]])
        if e[8]: own.append(1 if (e[8]>0)==(e[1]==frm) else -1)
    Q=np.array(P,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; L=s[-1]; nn=max(1,int(L/40)); w=(np.arange(nn)+.5)*L/nn; AP.append(np.c_[np.interp(w,s,Q[:,0]),np.interp(w,s,Q[:,1])]); AI+=[(len(out),L/nn)]*nn
    r=int(max(1,L//10)); w=np.linspace(0,L,r+1)
    out.append(dict(a=a,b=b,L=round(L),g=round(S['G']),p=round(S['P']),st=round(S['S']),r=round(S['R']),b172=round(b1),pf=round(pf),ru=round(ru),T=[[t,round(l)] for t,l in T],ow=0 if not own else 1 if min(own)>0 else -1 if max(own)<0 else 9,P=[P[0],P[1] if len(P)>1 else P[0],P[-2],P[-1]],d0=[],s=[round(float(v),1) for v in w],Y=[round(float(v),1) for v in np.interp(w,s,Y)],ch=ch))
    f=lambda l:(float(np.interp(l,s,Q[:,0])),float(np.interp(l,s,Q[:,1]))); m=min(16,L); p0,p1=Q[0],f(m); q0,q1=Q[-1],f(L-m); out[-1]['dir']=[round(math.atan2(p1[1]-p0[1],p1[0]-p0[0]),3),round(math.atan2(q1[1]-q0[1],q1[0]-q0[0]),3)]; del out[-1]['P'],out[-1]['d0']
AP=np.vstack(AP); x,z=AP[:,0],AP[:,1]; print('Punkte',len(AP),time.time()-t0)
wd=np.zeros(len(AP)); of=np.zeros(len(AP))
for r in(14,35):
    for a in np.arange(0,2*np.pi,np.pi/4): j,i=ix(x+np.cos(a)*r,z+np.sin(a)*r); wd+=wald[j,i]/16; of+=off[j,i]/16
j,i=ix(x,z); nw=dw[j,i]; og=ort[j,i]
def hh(X,Zz): return h[np.clip(((Zz-Z0)/100).astype(int),0,h.shape[0]-1),np.clip(((X-X0)/100).astype(int),0,h.shape[1]-1)]
eye=hh(x,z)+2.5; frei=np.zeros(len(AP))
for a in np.arange(0,2*np.pi,np.pi/12):
    mx=np.full(len(x),-9.); far=np.zeros(len(x))
    for r in(40,80,140,220,320,450,650,900,1200,1600,2200,3000,4000,5500,7500):
        X=x+np.cos(a)*r;Zz=z+np.sin(a)*r; jj,ii=ix(X,Zz); t=(hh(X,Zz)+np.where(wald[jj,ii],17,np.where(ort[jj,ii],8,0))-eye)/r; vis=t>mx; far=np.where(vis,r,far); mx=np.maximum(mx,t)
    frei+=(far>=2000)/24
print('Aussicht',time.time()-t0)
for o in out: o.update(wa=0,of=0,se=0,bl=0,og=0)
for q,(n,l) in enumerate(AI):
    o=out[n]; o['wa']+=l*(wd[q]>=.6); o['of']+=l*(of[q]>=.45); o['se']+=l*(nw[q]<=90); o['bl']+=l*(frei[q] if frei[q]>=.25 else 0); o['og']+=l*bool(og[q])
for o in out:
    for q in('wa','of','se','bl','og'): o[q]=round(o[q])
print({q:round(sum(o[q] for o in out)/1000) for q in('L','g','p','st','r','wa','of','se','bl','og','pf','ru')})
json.dump(dict(se=out,nodes={str(n):[round(v) for v in N[n]] for o in out for n in(o['a'],o['b'])}),open('se.json','w')); print(time.time()-t0)
