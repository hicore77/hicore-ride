"""Mountainbike-Lenker von außen: grobe Fassung von cockpit.mtb() als Text für MCK in src.html, Teile nach Farbe. python3 mck.py <src.html>  (ersetzt MCK.D)"""
import sys,base64,re; sys.path.insert(0,'/tmp/arm'); import numpy as np, cockpit as c
c.GROB=True; d=c.mtb(); ART=('gummi','schwarz','matt','stahl','akzent','bremse','gross','klein','schalt'); T={k:[[],[],[],0] for k in ART}
def dazu(k,V,N,F):
    if not len(F): return
    u,i=np.unique(F,return_inverse=True); q=T[k]; q[0].append(V[u]); q[1].append(N[u]); q[2].append(i.reshape(-1,3)+q[3]); q[3]+=len(u)
r=d['rub']; dazu('gummi',r['V'],r['N'],r['F']); h=d['hart']; C=h['C']; F=h['F']; f0=F[:,0]; heb=C[f0,5]; col=C[f0,0]; ro=C[f0,3]
g=np.full(len(F),1); g[(ro>.5)]=2; g[col>.25]=3; g[np.abs(heb-.1)<.01]=4; g[heb==1]=5; g[np.abs(heb-.25)<.01]=6; g[np.abs(heb-.35)<.01]=7; g[np.abs(heb-.05)<.01]=8
for i in range(1,9): dazu(ART[i],h['V'],h['N'],F[g==i])
K=[];P=[];N=[];I=[]; O=np.array([0,1.0,.42])
for k in ART:
    v,n,f,z=T[k]; v=np.concatenate(v); n=np.concatenate(n); f=np.concatenate(f); K+=[len(v),len(f)]; P.append(np.round((v-O)*80000).astype('<i2')); N.append(np.round(n*127).astype('i1')); I.append(f.astype('<u2'))
b=lambda x:b''.join(y.tobytes() for y in x); t=base64.b64encode(np.array(K,'<u2').tobytes()+b(P)+b(I)+b(N)).decode(); print('MCK Zeichen',len(t),dict(zip(ART,zip(K[::2],K[1::2]))),'Dreiecke je Seite',sum(K[1::2]))
if len(sys.argv)>1:
    s=open(sys.argv[1],encoding='utf-8').read(); s,n=re.subn(r"(const MCK=\{ D:')[^']*(')",lambda m:m.group(1)+t+m.group(2),s); assert n==1; open(sys.argv[1],'w',encoding='utf-8').write(s)
