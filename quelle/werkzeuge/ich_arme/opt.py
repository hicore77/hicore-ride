from arm import *
from scipy.optimize import least_squares
CO=pickle.load(open('/tmp/arm/cockpit.pkl','rb'))
def fest(t): d=CO[t]; return Fest([d[k] for k in ('tape','rub','hart') if d[k] is not None])
Fq=fv[(fv<13380).all(1)]; Ft=np.concatenate([Fq[:,[0,1,2]],Fq[:,[0,2,3]]]); nn=np.cross(VB[Ft[:,1]]-VB[Ft[:,0]],VB[Ft[:,2]]-VB[Ft[:,0]]); NV=np.zeros_like(VB)
for k in range(3): np.add.at(NV,Ft[:,k],nn)
NV/=np.maximum(np.linalg.norm(NV,axis=1),1e-12)[:,None]
def pad(f,j):
    i=phal(f,j,.8); d=no((T0 if j==3 else J0)[f'finger{f}-{min(j+1,3)}.L']-J0[f'finger{f}-{j}.L']) if j<3 else no(T0[f'finger{f}-3.L']-J0[f'finger{f}-3.L']); s=no(np.cross(AX[f],d)) if f>1 else no(np.cross(daumenachse(),d)); return i[NV[i]@s>.75]
PAD={(f,j):pad(f,j) for f in range(1,6) for j in (1,2,3)}
HS=VH[::2]     # Stichprobe
PALM=np.where((W[:,[BI['wrist.L']]+[BI[f'metacarpal{i}.L'] for i in range(1,5)]].sum(1)>.8)&(NV@HN<-.75)&((VB-H0)@HA>.03))[0]
def auspack(x,x0):
    p=x[:3]; r=x[3:6]; F={}
    for i,f in enumerate((2,3,4,5)): q=x[6+4*i:10+4*i]*30; F[f]=(q[0],q[1],q[2],q[3])
    q=x[22:27]*30; F[1]=((q[0],q[1],q[2]),q[3],q[4]); F['wolb']=x0['wolb']; R0,_=handziel(p,x0['A'],x0['N']); R=Ro.from_rotvec(r).as_matrix()@R0; return (R,p-R@H0),F
def einpack(G):
    x=np.zeros(27); x[:3]=G['p']
    for i,f in enumerate((2,3,4,5)): x[6+4*i:10+4*i]=np.array(G['F'][f][:4])/30
    x[22:27]=np.array([*G['D'][0],G['D'][1],G['D'][2]])/30; return x
LIM={2:((-15,80),(0,105),(0,75),(-14,16)),3:((-15,85),(0,105),(0,75),(-9,9)),4:((-15,88),(0,105),(0,75),(-10,9)),5:((-15,90),(0,105),(0,75),(-16,10))}
def loesung(t,G,fs,it=60,laut=True,dick=.0010):
    """Handhaltung optimieren: nichts dringt ein, Ballen und Fingerkuppen liegen an. dick = Handschuh/Fleisch, das nachgibt"""
    if G.get('vor'):
        F1={**G['F'],1:G['D'],'wolb':G['wolb']}
        for f in G['vor']: F1[f]=(G['vor'][f],6,4,G['F'][f][3])
        F1=loese(handziel(np.array(G['p'],float),G['A'],G['N']),F1,fs,tief=-.0012,frei=[f for f in (2,3,4,5) if f not in G['vor']]); G={**G,'F':{f:F1[f] for f in (2,3,4,5)}}; print('  vor',{f:tuple(np.round(F1[f],0)) for f in (2,3,4,5)})
    x0=einpack(G); Z=G.get('ziel',{}); KT=G.get('kontakt',{2:(3,),3:(3,),4:(2,3),5:(2,3),1:(3,)}); idx=np.unique(np.concatenate([HS]+[PAD[k] for k in PAD]+[PALM])); pos={v:i for i,v in enumerate(idx)}; Lk=lambda a:np.array([pos[v] for v in a]); S1=Lk(HS); PL=Lk(PALM); PD={k:Lk(v) for k,v in PAD.items()}; VV=VB[idx]; WW=W[idx]
    lo=np.full(27,-np.inf);hi=np.full(27,np.inf)
    for i,f in enumerate((2,3,4,5)):
        for j in range(4): lo[6+4*i+j]=LIM[f][j][0]/30; hi[6+4*i+j]=LIM[f][j][1]/30
    lo[22:27]=np.array([-45,-45,-50,-20,-10])/30; hi[22:27]=np.array([75,50,50,60,80])/30; x0=np.clip(x0,lo+1e-3,hi-1e-3); pp=G.get('frei',.02); xs=np.clip(G['start'],lo+1e-3,hi-1e-3) if G.get('start') is not None else x0
    def f(x):
        Hm,F=auspack(x,G); X=haut(VV,WW,knochen_nur(hand(Hm,F))); sd,_,_=fs(X); r=[np.maximum(0,-sd[S1]-dick)*400]
        s=np.sort(sd[PL]); r.append(np.array([(s[:max(3,len(s)//5)].mean()+dick*.5)*400*G.get('ballen',1)]))
        for ff,js in KT.items():
            for j in js: s=np.sort(sd[PD[(ff,j)]]); r.append(np.array([(s[:max(2,len(s)//3)].mean()+dick*.4)*300]))
        for ff,(z,w) in Z.items(): r.append((X[PD[(ff,3)]].mean(0)-np.array(z))*w)
        d=x-x0; r.append(d[:3]/pp*.5); r.append(d[3:6]*G.get('dreh',6)); r.append(d[6:]*G.get('natur',.28))
        for i in range(4): q=x[6+4*i:10+4*i]; r.append(np.array([(q[2]-.62*q[1])*.45]))
        for i in range(3): r.append(np.array([(x[6+4*i]-x[10+4*i])*.10,(x[7+4*i]-x[11+4*i])*.12]))
        return np.concatenate(r)
    q=least_squares(f,xs,bounds=(lo,hi),max_nfev=it,x_scale=np.r_[[.01]*3,[.1]*3,[.5]*21],diff_step=1e-4); Hm,F=auspack(q.x,G); M=hand(Hm,F); X=punkte(M,VH); sd,_,_=fs(X)
    if laut: print(t,G.get('n'),'Kosten',round(q.cost,3),q.nfev,'p',q.x[:3].round(3),'rot',np.degrees(q.x[3:6]).round(),{f:tuple(np.round(F[f][:4]).astype(int)) for f in (2,3,4,5)},'D',tuple(np.round(F[1][0]).astype(int)),round(F[1][1]),round(F[1][2]),'tiefster',(sd.min()*1000).round(1),'mm, >1.5mm:',int((sd<-.0015).sum())); w_=W[VH].argmax(1); print('   ',{AB[b][:-2]:float((sd[w_==b].min()*1000).round(1)) for b in np.unique(w_) if sd[w_==b].min()<-.0015})
    return dict(H=Hm,F=F,M=M,p=Hm[0]@H0+Hm[1],x=q.x,kosten=q.cost)

def stufen(t,G,fs,laut=True):
    """Hand von außen heranführen: erst mit Abstand und offenen Fingern, dann schrittweise bis zum Griff (jede Stufe startet aus der vorigen, so bleibt jeder Finger auf seiner Seite)"""
    p0=np.array(G['p'],float); x=None; w0=G.get('weg',(.025,.020,0))
    for k,(o,w,it) in enumerate(G.get('st',((1,.15,5),(.6,.4,6),(.3,.7,7),(0,1,22)))):
        g={**G,'p':tuple(p0+np.array(w0)*o),'ziel':{f:(z,q*w) for f,(z,q) in G['ziel'].items()},'ballen':G.get('ballen',1)*w,'start':x,'vor':None}
        if x is None: g['start']=einpack({**g,'F':G.get('auf',G['F']),'D':G.get('Dauf',G['D'])})
        else: x=x.copy(); x[:3]+=np.array(g['p'])-pv; g['start']=x
        pv=np.array(g['p']); r=loesung(t,g,fs,it=it,laut=laut and w==1); x=r['x']
    return r
