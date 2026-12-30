#!/usr/bin/env python3
"""Arme einer Figur vom Körper lösen (Version 0.532.0, alltag_33 bis alltag_35).

Bei diesen drei Figuren sind Hände, Ärmel, Jacke und Hose im Netz zusammengewachsen: hebt die Figur den Arm, zieht sie Hose und Jacke mit hoch.
Weg: Dreiecke in Arm (A), Körper (B) und Schulter (S, bleibt mit beiden verbunden) teilen (Farbe, Blickrichtung der Haut, Abstand zum Arm; Grenze per Min-Cut entlang der Rinnen),
an der Grenze A|B aufschneiden, die Löcher auf beiden Seiten schließen, Gewichte je Seite bereinigen.

Aufruf: python3 arm_trennen.py alltag_33 [--aus ordner]     liest und schreibt webgpu-spiel/figuren/<name>.js (mit --aus nur dorthin, Original bleibt)
Danach: quelle/werkzeuge/meshopt/mo_bau.mjs für quelle/figuren_mo laufen lassen.
"""
import sys, json, base64, re, struct, io, os
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow, breadth_first_order

WURZEL=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')
# t0: ab welchem Anteil des Oberarms getrennt wird
CFG={'alltag_33':dict(t0=0.55),'alltag_34':dict(t0=0.5),'alltag_35':dict(t0=0.55,hell=1)}   # hell: dunkle, beim Verwachsen nie gesehene Stellen bekommen die Farbe der Umgebung
CT={5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}

def lade(name):
    s=open(os.path.join(WURZEL,'webgpu-spiel/figuren',name+'.js')).read(); b=base64.b64decode(re.search(r'"([A-Za-z0-9+/=]{1000,})"',s).group(1))
    l=struct.unpack('<I',b[12:16])[0]; return s,json.loads(b[20:20+l]),bytearray(b[28+l:])

def acc(j,bn,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=CT[a['componentType']]; n=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0) or n*np.dtype(t).itemsize
    r=np.frombuffer(bytes(bn),np.uint8); idx=(o+np.arange(a['count'])[:,None]*st+np.arange(n*np.dtype(t).itemsize)[None]); return np.frombuffer(r[idx].tobytes(),t).reshape(a['count'],n).copy()

def main():
    name=sys.argv[1]; aus=sys.argv[sys.argv.index('--aus')+1] if '--aus' in sys.argv else None; C=CFG[name]
    roh,j,bn=lade(name); pr=j['meshes'][0]['primitives'][0]; at=pr['attributes']; P0=acc(j,bn,at['POSITION']); N0=acc(j,bn,at['NORMAL']); U0=acc(j,bn,at['TEXCOORD_0']); J0=acc(j,bn,at['JOINTS_0']); W0=acc(j,bn,at['WEIGHTS_0']); I=acc(j,bn,pr['indices']).reshape(-1,3).astype(int)
    sk=j['skins'][0]; ibm=acc(j,bn,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); namen=[j['nodes'][k]['name'] for k in sk['joints']]; bp={n:np.linalg.inv(m)[:3,3] for n,m in zip(namen,ibm)}
    # Bindung: Ecken (Int16, normiert) liegen im Raum der Knochen-Ruhelage
    q=P0.astype(float)/32767; h=lambda n:bp[n]
    # Maßstab: in Meter umrechnen (Figur 1,7 m)
    Y=q[:,1].max()-q[:,1].min(); m=1.7/Y; P=q*m; B={n:p*m for n,p in bp.items()}
    print(name,'Ecken',len(P),'Dreiecke',len(I),'Hände',B['LeftHand'].round(3),B['RightHand'].round(3),'Bereich',P.min(0).round(2),P.max(0).round(2))
    N=N0.astype(float); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    # Bild
    im=j['images'][0]; v=j['bufferViews'][im['bufferView']]; bild=np.asarray(Image.open(io.BytesIO(bytes(bn[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]))).convert('RGB')).astype(float)
    tr=j['materials'][0]['pbrMetallicRoughness']['baseColorTexture'].get('extensions',{}).get('KHR_texture_transform',{}); uv=U0.astype(float)/(65535 if j['accessors'][at['TEXCOORD_0']].get('normalized') else 1)*np.array(tr.get('scale',[1,1]))+np.array(tr.get('offset',[0,0]))
    def farbe(u): x=np.clip((u[:,0]*bild.shape[1]).astype(int),0,bild.shape[1]-1); y=np.clip((u[:,1]*bild.shape[0]).astype(int),0,bild.shape[0]-1); return bild[y,x]
    F=np.mean([farbe(uv[I].mean(1)),farbe(uv[I[:,0]]*.6+uv[I[:,1]]*.2+uv[I[:,2]]*.2),farbe(uv[I[:,1]]*.6+uv[I[:,0]]*.2+uv[I[:,2]]*.2)],axis=0)
    # verschweißen
    key=np.round(P*2e4).astype(np.int64); _,weld=np.unique(key,axis=0,return_inverse=True); weld=weld.ravel(); nw=weld.max()+1; Pw=np.zeros((nw,3)); Pw[weld]=P
    T=weld[I]; ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]); I=I[ok]; T=T[ok]; F=F[ok]; nt=len(T)
    c=Pw[T].mean(1); fn=np.cross(Pw[T[:,1]]-Pw[T[:,0]],Pw[T[:,2]]-Pw[T[:,0]]); fl=np.linalg.norm(fn,axis=1); fn/=fl[:,None]+1e-12
    KL=np.zeros(nt,int)   # 0 Rest, 1 linker Arm, 2 rechter Arm, 3 Körper im Armbereich, 5 Schulter
    # Kanten
    E={};
    for t in range(nt):
        for k in range(3):
            a,b=T[t,k],T[t,(k+1)%3]; E.setdefault((min(a,b),max(a,b)),[]).append(t)
    for si,s in enumerate(['Left','Right']):
        la=1 if B[s+'Hand'][0]>0 else -1; a,b,w=B[s+'Arm'],B[s+'ForeArm'],B[s+'Hand']; d=(w-b)/np.linalg.norm(w-b); e=w+d*0.19; seg=[(a,b,.075,0),(b,w,.062,1),(w,e,.055,2)]
        bd=np.full(nt,9.); bq=np.zeros((nt,3)); bR=np.zeros(nt); bs=np.zeros(nt,int); bt=np.zeros(nt)
        for u,v2,R,k in seg:
            x=v2-u; t=np.clip(((c-u)@x)/(x@x),0,1); qq=u+t[:,None]*x; l=np.linalg.norm(c-qq,axis=1); z=l<bd; bd[z]=l[z]; bq[z]=qq[z]; bR[z]=R; bs[z]=k; bt[z]=t[z]
        rx=(c-bq)[:,0]*la; nx=fn[:,0]*la; nah=(bd<0.17)&((c[:,0]*la)>0.02); schulter=nah&(bs==0)&(bt<C['t0']); zone=nah&~schulter
        # Farbe der Haut aus dem Handrücken, Farbe der Hose aus der Mitte des Oberschenkels
        hand=zone&(bs==2)&(rx>0.008)&(bd<0.06)&(bt>0.1)&(bt<0.6); haut=np.median(F[hand],axis=0); ob=B[s+'UpLeg']; hose=(np.abs(c[:,1]-(ob[1]-0.2))<0.12)&(np.abs(fn[:,2])>0.7)&(c[:,0]*la>0.02); stoff=np.median(F[hose],axis=0); L=lambda f:np.concatenate([f.sum(1,keepdims=True)*0.12, (f/(f.sum(1,keepdims=True)+1)*300)],axis=1); fx=lambda f,r:np.linalg.norm(L(f)-L(r[None]),axis=1); hautnah=fx(F,haut)-fx(F,stoff)
        print(' ',s,'Haut',haut.round(),'Hose',stoff.round(),'Zone',zone.sum())
        # Einzelkosten: >0 spricht für Arm
        g=np.zeros(nt); inf=1e3
        aussen=(rx>0.012)&(bd<bR*1.7); innen=(nx<-0.35)&(bd<bR*1.45)&(rx>-bR*1.2); g[zone&aussen]=6; g[zone&innen]=5; g[zone&(bd<bR*0.55)]+=2; koerper=(rx<-0.012)&(nx>0.4)&(bd>0.02); g[zone&koerper]=-6; g[zone&(bd>bR*2.0)]=-inf
        hz=zone&(bs==2)&(bt>0.12)&(rx<0.008); k=np.clip(-hautnah/12,-1,1); g[hz]=g[hz]*0.35+k[hz]*7; g[zone&(rx>0.012)&(bd<bR*1.5)]=12
        # Min-Cut auf den Dreiecken der Zone
        ids=np.nonzero(zone)[0]; pos=-np.ones(nt,int); pos[ids]=np.arange(len(ids)); n=len(ids); r=[];cc=[];cp=[]
        S,Z=n,n+1; SC=1000
        for (p1,p2),ts in E.items():
            l=np.linalg.norm(Pw[p1]-Pw[p2])*100
            for x in range(len(ts)):
                for y in range(x+1,len(ts)):
                    A,D=ts[x],ts[y]
                    if pos[A]<0 and pos[D]<0: continue
                    rinne=np.dot(fn[A],c[D]-c[A])/(np.linalg.norm(c[D]-c[A])+1e-9); df=np.linalg.norm(F[A]-F[D])/60; w2=l*(0.25+1.6*np.exp(-6*max(0,rinne)))*(1/(1+df)); 
                    if pos[A]>=0 and pos[D]>=0: r+=[pos[A],pos[D]]; cc+=[pos[D],pos[A]]; cp+=[int(w2*SC)]*2
                    else:
                        o=D if pos[A]<0 else A; f=A if pos[A]<0 else D
                        if not schulter[f]: r.append(pos[o]); cc.append(Z); cp.append(int(w2*SC*3))   # Rand zum übrigen Körper
        fa=fl[ids]*1e4/2
        for q2,i in enumerate(ids):
            v2=g[i]*min(1.0,fa[q2]*0.8+0.1); 
            if abs(g[i])>=inf: v2=-1e4
            if v2>0: r.append(S);cc.append(q2);cp.append(int(v2*SC*0.5))
            elif v2<0: r.append(q2);cc.append(Z);cp.append(int(min(1e4,-v2)*SC*0.5))
        M=coo_matrix((np.array(cp,np.int64),(r,cc)),shape=(n+2,n+2)).tocsr().astype(np.int32); fl2=maximum_flow(M,S,Z); rest=M-fl2.flow; rest.data=np.maximum(rest.data,0); rest.eliminate_zeros(); er=breadth_first_order(rest,S,return_predecessors=False); arm=np.zeros(n+2,bool); arm[er]=True; lab=arm[:n]
        # kleine Inseln der anderen Seite zuschlagen
        nbt=[[] for _ in range(nt)]
        for ts in E.values():
            for x in ts:
                for y in ts:
                    if x!=y: nbt[x].append(y)
        KL[schulter]=5; KL[ids[lab]]=1+si; KL[ids[~lab]]=3
        for runde in range(4):
            seen=np.zeros(nt,bool); geaendert=0
            for i in ids:
                if seen[i]: continue
                st=[i]; seen[i]=True; G=[]; rand={}
                while st:
                    x=st.pop(); G.append(x)
                    for y in nbt[x]:
                        ky=KL[y] if KL[y] not in (0,) else 3
                        kx=KL[x]
                        if ky==kx and KL[y]!=0:
                            if not seen[y]: seen[y]=True; st.append(y)
                        else: rand[ky]=rand.get(ky,0)+1
                if len(G)<60 and rand and not (5 in rand and len(G)>25):
                    ziel=max(rand,key=rand.get)
                    if ziel==5: ziel=max((k for k in rand if k!=5),key=rand.get,default=None)
                    if ziel and ziel!=KL[i]:
                        for x in G: KL[x]=ziel
                        geaendert+=1
            if not geaendert: break
        print('  Arm',int((KL==1+si).sum()),'Körper',int((KL==3).sum()),'Schulter',int((KL==5).sum()))
    seite=np.where((KL==1)|(KL==2),KL,0); seite[KL==5]=9
    # aufschneiden: Dreiecke um jeden Punkt über nicht geschnittene Kanten gruppieren
    schnitt=set(k for k,ts in E.items() if len({seite[t] for t in ts if seite[t]!=9})>1 or False)
    rand=[k for k in schnitt]; print('Schnittkanten',len(rand))
    ecken=[[] for _ in range(nw)]
    for t in range(nt):
        for k in range(3): ecken[T[t,k]].append(t)
    neuT=T.copy(); npw=[*Pw]; her=list(range(nw)); sv=np.zeros(nw,int); rp={x for k in rand for x in k}
    for p in rp:
        L=ecken[p]; grp={}; offen=set(L); teile=[]
        while offen:
            st=[offen.pop()]; G=set(st)
            while st:
                x=st.pop()
                for k in range(3):
                    a,b=T[x,k],T[x,(k+1)%3]
                    if p not in (a,b): continue
                    e=(min(a,b),max(a,b))
                    if e in schnitt: 
                        for y in E[e]:
                            if y in offen and (seite[y]==seite[x]) : offen.discard(y); G.add(y); st.append(y)
                        continue
                    for y in E[e]:
                        if y in offen: offen.discard(y); G.add(y); st.append(y)
            teile.append(G)
        # Teile mit derselben Seite zusammenlassen (Schulter gehört zu beiden)
        def art(G): z={seite[t] for t in G if seite[t]!=9}; return z.pop() if len(z)==1 else (0 if not z else -1)
        A=[(art(G),G) for G in teile]; kl0=[G for a,G in A if a in (0,-1)]; 
        for a,G in A:
            if a in (0,-1): continue
            npw.append(Pw[p]); her.append(p); i=len(npw)-1
            for t in G: neuT[t][T[t]==p]=i
    npw=np.array(npw); her=np.array(her)
    # Löcher: Kanten mit nur einem Dreieck, die vorher zwei hatten
    K={}
    for t in range(nt):
        for k in range(3):
            a,b=neuT[t,k],neuT[t,(k+1)%3]; K.setdefault((min(a,b),max(a,b)),[]).append((t,a,b))
    nx={}; 
    for (a,b),L in K.items():
        if len(L)==1:
            t,x,y=L[0]; e=(min(her[x],her[y]),max(her[x],her[y]))
            if len(E[e])>1: nx.setdefault(y,[]).append((x,t))   # Lochrand läuft gegen die Dreiecksrichtung
    loops=[]; lseite=[]; benutzt=set()
    for s0 in list(nx):
        while any((s0,i) not in benutzt for i in range(len(nx.get(s0,[])))):
            i=next(i for i in range(len(nx[s0])) if (s0,i) not in benutzt); L=[s0]; benutzt.add((s0,i)); x=nx[s0][i][0]
            while x!=s0:
                if x in L: L=L[L.index(x):]; break
                L.append(x); o=[i for i in range(len(nx.get(x,[]))) if (x,i) not in benutzt]
                if not o: break
                benutzt.add((x,o[0])); x=nx[x][o[0]][0]
            if len(L)>2:
                # ein Schlitz hat nur einen Rand: Arm- und Körperseite trennen, jede wird für sich geschlossen
                sd=[]
                for i in range(len(L)):
                    a,b=L[i],L[(i+1)%len(L)]; sd.append(next((int(seite[t]) for x2,t in nx.get(a,[]) if x2==b),-1))
                if len(set(sd))<2: loops.append(L); lseite.append(sd[0]); continue
                k=next(i for i in range(len(L)) if sd[i]!=sd[i-1]); L=L[k:]+L[:k]; sd=sd[k:]+sd[:k]; i=0
                while i<len(L):
                    e=i
                    while e<len(L) and sd[e]==sd[i]: e+=1
                    Q=L[i:e]+[L[e%len(L)]]
                    if len(Q)>2 and Q[0]!=Q[-1]: loops.append(Q); lseite.append(sd[i])
                    i=e
    print('Löcher',sorted(map(len,loops),reverse=True)[:14])
    # Lochränder etwas glätten (Zacken), auf beiden Seiten gleich ist nicht nötig
    for L in loops:
        if len(L)<6: continue
        for r in range(3):
            p=npw[L]; q2=(np.roll(p,1,0)+np.roll(p,-1,0))/2; fest=np.array([x<nw and any(seite[t]==9 for t in ecken[x]) for x in L]); npw[L]=np.where(fest[:,None],p,p*0.5+q2*0.5)
    # Deckel: Dreiecke kleinster Fläche
    deckel=[]; dl=[]
    def fuell(L):
        n=len(L); p=npw[L]
        if n>170: # sehr lange Ränder teilen: kürzeste Brücke zwischen etwa gegenüberliegenden Punkten
            best=(9,0,0)
            for a in range(n):
                for b in range(a+n//4,min(n,a+3*n//4)):
                    d=np.linalg.norm(p[a]-p[b])
                    if d<best[0]: best=(d,a,b)
            _,a,b=best; fuell(L[a:b+1]); fuell(L[b:]+L[:a+1]); return
        D=np.zeros((n,n)); O=np.zeros((n,n),int)
        for l in range(2,n):
            for a in range(n-l):
                b=a+l; ks=np.arange(a+1,b); f=np.linalg.norm(np.cross(p[ks]-p[a],p[b]-p[a]),axis=1)*0.5+0.002*(np.linalg.norm(p[ks]-p[a],axis=1)+np.linalg.norm(p[ks]-p[b],axis=1)); w=D[a,ks]+D[ks,b]+f; i=int(np.argmin(w)); D[a,b]=w[i]; O[a,b]=ks[i]
        st=[(0,n-1)]
        while st:
            a,b=st.pop()
            if b-a<2: continue
            k=O[a,b]; deckel.append((L[a],L[k],L[b])); st+=[(a,k),(k,b)]
    for i,L in enumerate(loops): k=len(deckel); fuell(L); dl+=[i]*(len(deckel)-k)
    print('Deckel-Dreiecke',len(deckel))
    # Gewichte je neuem Punkt
    nb=len(namen); Wv=np.zeros((nw,nb)); 
    for k in range(4): np.add.at(Wv,(weld,J0[:,k]),W0[:,k]/255.)
    Wv/=Wv.sum(1,keepdims=True)+1e-9; WN=Wv[her].copy(); nn=len(npw); ps=np.zeros(nn,int); ps[:]=-1
    for t in range(nt):
        for x in neuT[t]:
            z={1:1,2:2,3:3,5:5,0:0}[KL[t]]
            if ps[x] in (-1,): ps[x]=z
            elif z in (1,2) and ps[x] not in (5,): ps[x]=z
            elif z==5: ps[x]=5
            elif z==3 and ps[x]==0: ps[x]=3
    armk=[[namen.index(s+x) for x in ('Arm','ForeArm','Hand')] for s in ('Left','Right')]; alleA=sorted(armk[0]+armk[1]); voll=np.ones(nn,bool)
    for i in range(nn):
        w=WN[i]
        if ps[i] in (1,2): k=np.ones(nb,bool); k[armk[ps[i]-1]]=False; w[k]=0
        elif ps[i]==3: w[alleA]=0
        else: continue
        s=w.sum(); 
        if s<0.15: voll[i]=False
        else: WN[i]=w/s
    adj=[set() for _ in range(nn)]
    for t in neuT:
        for k in range(3): adj[t[k]].update((t[(k+1)%3],t[(k+2)%3]))
    offen=[i for i in range(nn) if not voll[i]]; print('Punkte ohne eigenes Gewicht',len(offen))
    for r in range(200):
        fertig=[]
        for i in offen:
            L=[x for x in adj[i] if voll[x] and (ps[x]==ps[i] or (ps[i]==3 and ps[x]==0))]
            if L: fertig.append((i,WN[L].mean(0)))
        if not fertig: break
        for i,w in fertig: WN[i]=w; voll[i]=True
        offen=[i for i in offen if not voll[i]]
    # Gewichte auf der Körperseite und am Arm glätten (Übergänge)
    for r in range(4):
        W2=WN.copy()
        for i in range(nn):
            if ps[i] in (1,2,3) and adj[i]: W2[i]=WN[i]*0.5+0.5*WN[list(adj[i])].mean(0)
        WN=W2
        for i in range(nn):
            if ps[i] in (1,2): k=np.ones(nb,bool); k[armk[ps[i]-1]]=False; WN[i][k]=0
            elif ps[i]==3: WN[i][alleA]=0
            s=WN[i].sum(); WN[i]/=s if s>0 else 1
    # neue Ecken bauen
    dunkel={}; aus_P=[];aus_N=[];aus_U=[];aus_w=[];idx={}; tri=[]; uvE={}
    def ecke(p,vo,no=None,uv_=None):
        u=tuple(U0[vo]) if uv_ is None else tuple(uv_); nq=tuple(N0[vo]) if no is None else tuple(no); k=(p,u,nq)
        if k not in idx: idx[k]=len(aus_P); aus_P.append(np.clip(np.round(npw[p]/m*32767),-32767,32767) if p>=nw or p in rset else P0[vo]); aus_N.append(nq); aus_U.append(u); aus_w.append(p)
        return idx[k]
    rset={x for L in loops for x in L}
    for t in range(nt):
        tri.append([ecke(neuT[t,k],I[t,k]) for k in range(3)])
        for k in range(3): uvE.setdefault(neuT[t,k],[]).append(I[t,k])
    # Farbe der Deckel: Ecke, deren Farbe dem Mittel der Umgebung auf derselben Seite am nächsten kommt
    hellig=lambda f:f.sum(-1); vert=[]
    for L,s2 in zip(loops,lseite):
        mitte=npw[L].mean(0); rad=np.linalg.norm(npw[L]-mitte,axis=1).max()+0.05; z=np.nonzero((np.linalg.norm(c-mitte,axis=1)<rad)&((KL==s2) if s2 else np.isin(KL,(0,3))))[0]
        if len(z)<5: z=np.nonzero(np.linalg.norm(c-mitte,axis=1)<rad)[0]
        if C.get('hell'): z=z[hellig(F[z])>=np.percentile(hellig(F[z]),45)]
        med=np.median(F[z],axis=0); vert.append(I[z[np.argmin(np.linalg.norm(F[z]-med,axis=1))],0])
    if C.get('hell'):
        zn=np.isin(KL,(1,2,3)); 
        for t in np.nonzero(zn)[0]:
            ab=[np.linalg.norm(npw[L]-c[t],axis=1).min() for L in loops if len(L)>15]
            if not ab or min(ab)>0.06: continue
            i=[k for k,L in enumerate(loops) if len(L)>15][int(np.argmin(ab))]; f=farbe(uv[vert[i]][None])[0]
            if hellig(F[t])<0.72*hellig(f): dunkel[t]=vert[i]
    print('umgefärbt',len(dunkel)); tri=[]; aus_P.clear(); aus_N.clear(); aus_U.clear(); aus_w.clear(); idx.clear()
    for t in range(nt): tri.append([ecke(neuT[t,k],I[t,k],None,U0[dunkel[t]] if t in dunkel else None) for k in range(3)])
    dn={}
    for a,b,c2 in deckel:
        f=np.cross(npw[b]-npw[a],npw[c2]-npw[a]); 
        for x in (a,b,c2): dn[x]=dn.get(x,0)+f
    for (a,b,c2),li in zip(deckel,dl):
        best=None
        for ua in uvE[a]:
            for ub in uvE[b]:
                for uc in uvE[c2]:
                    d=max(abs(uv[ua]-uv[ub]).max(),abs(uv[ua]-uv[uc]).max(),abs(uv[ub]-uv[uc]).max())
                    if best is None or d<best[0]: best=(d,ua,ub,uc)
        d,ua,ub,uc=best; einf=d>0.04 or C.get('hell'); e=[]
        for x,o in ((a,ua),(b,ub),(c2,uc)):
            n1=dn[x]/(np.linalg.norm(dn[x])+1e-12)*0.8+N[o]*0.5; n1/=np.linalg.norm(n1)+1e-9; nq=np.round(n1*32767).astype(np.int16) if N0.dtype==np.int16 else np.round(n1*127).astype(N0.dtype); e.append(ecke(x,o,nq,U0[vert[li]] if einf else None))
        tri.append(e)
    tri=np.array(tri); aP=np.array(aus_P).astype(np.int16); aN=np.array(aus_N).astype(N0.dtype); aU=np.array(aus_U).astype(U0.dtype); w=WN[np.array(aus_w)]; o=np.argsort(-w,axis=1)[:,:4]; ww=np.take_along_axis(w,o,1); ww/=ww.sum(1,keepdims=True); wi=np.round(ww*255).astype(int); wi[:,0]+=255-wi.sum(1); aJ=np.where(wi>0,o,0).astype(np.uint8); aW=wi.astype(np.uint8)
    print('neu: Ecken',len(aP),'Dreiecke',len(tri)); assert len(aP)<65536
    # Bild und übrige Daten übernehmen, Netz neu schreiben
    neu={at['POSITION']:aP,at['NORMAL']:aN,at['TEXCOORD_0']:aU,at['JOINTS_0']:aJ,at['WEIGHTS_0']:aW,pr['indices']:tri.reshape(-1,1).astype(np.uint16)}
    bv=[];out=bytearray()
    def schreib(d,**k):
        while len(out)%4: out.append(0)
        bv.append(dict(buffer=0,byteOffset=len(out),byteLength=len(d),**k)); out.extend(d); return len(bv)-1
    for im in j['images']:
        if 'bufferView' in im: v=j['bufferViews'][im['bufferView']]; im['bufferView']=schreib(bytes(bn[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]))
    for i,a in enumerate(j['accessors']):
        if i in neu:
            d=neu[i]; sz=d.shape[1]*d.itemsize; st=(sz+3)//4*4
            if i==pr['indices']: a['bufferView']=schreib(d.tobytes(),target=34963)
            else:
                z=np.zeros((len(d),st),np.uint8); z[:,:sz]=np.frombuffer(d.tobytes(),np.uint8).reshape(len(d),sz); a['bufferView']=schreib(z.tobytes(),byteStride=st,target=34962)
            a['count']=len(d); a['byteOffset']=0
            if 'min' in a: a['min']=[int(x) for x in d.min(0)]; a['max']=[int(x) for x in d.max(0)]
        else: d=acc(j,bn,i); a['bufferView']=schreib(d.tobytes()); a['byteOffset']=0
    j['bufferViews']=bv; 
    while len(out)%4: out.append(0)
    j['buffers']=[{'byteLength':len(out)}]; js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*((4-len(js)%4)%4); g=struct.pack('<4sII',b'glTF',2,28+len(js)+len(out))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(out),b'BIN\0')+bytes(out)
    ziel=os.path.join(aus or os.path.join(WURZEL,'webgpu-spiel/figuren'),name+'.js'); alt=re.search(r'"([A-Za-z0-9+/=]{1000,})"',roh).group(1); open(ziel,'w').write(roh.replace(alt,base64.b64encode(g).decode())); print('geschrieben',ziel,len(g))
main()
