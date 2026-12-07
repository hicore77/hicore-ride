#!/usr/bin/env python3
"""0.82.0 Prüfung Lampen/Blinker je Fahrzeugmodell ohne GPU.
Eingabe: JSON-Dateien von tests/tlampen_snip.js (Netz + Lampenlage je Modell, über tests/sitzung.js).
Je Lampe: (a) Abstand zur Karosserie, (b) liegt nichts davor (vorderste Fläche an dieser Stelle), (c) Abstand zur Stirn-/Heckfläche dieser Höhe.
Aufruf: python3 lampen_pruef.py /tmp/sess/out/f*.json"""
import json,base64,sys,numpy as np
np.seterr(all='ignore')
def f32(s): return np.frombuffer(base64.b64decode(s),dtype=np.float32)
def ray(P,x,y):
    a,b,c=P[:,0],P[:,1],P[:,2]
    den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
    l1=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/den
    l2=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/den
    l3=1-l1-l2; ok=(l1>=0)&(l2>=0)&(l3>=0)&(np.abs(den)>1e-10)
    return (l1*a[:,2]+l2*b[:,2]+l3*c[:,2])[ok]
def dist(p,T):
    a,b,c=T[:,0],T[:,1],T[:,2]; best=1e9
    for x,y in ((a,b),(b,c),(c,a)):
        xy=y-x; t=np.clip(((p-x)*xy).sum(1)/((xy*xy).sum(1)+1e-12),0,1); best=min(best,np.linalg.norm(p-(x+t[:,None]*xy),axis=1).min())
    n=np.cross(b-a,c-a); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; dp=((p-a)*n).sum(1); q=p-dp[:,None]*n
    v0,v1,v2=b-a,c-a,q-a; d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1)
    den=d00*d11-d01*d01+1e-12; v=(d11*d20-d01*d21)/den; w=(d00*d21-d01*d20)/den; ins=(v>=0)&(w>=0)&(v+w<=1)
    if ins.any(): best=min(best,np.abs(dp[ins]).min())
    return best
fehler=0
for fn in sys.argv[1:]:
    d=json.load(open(fn)); P=np.concatenate([f32(m['P']).reshape(-1,3,3) for m in d['meshes'] if m['n']>12]); L=d['L']; moto=d.get('moto')
    head=L['head'][0][2] if L['head'] else None
    zs=[]; out=[]
    for k,front in (('head',1),('blL',None),('blR',None),('tail',-1)):
        for i,p in enumerate(L[k]):
            fr=front if front is not None else (1 if i==0 else -1)
            pp=np.array(p); z=ray(P,p[0],p[1]); dd=dist(pp,P)
            vis= (len(z)==0) or ((z.max()-p[2]<0.03) if fr>0 else (p[2]-z.min()<0.03))
            row=[]
            for ox in (0,0.1,-0.1,0.2,-0.2):
                r=ray(P,ox,p[1]);
                if len(r): row.append(r.max() if fr>0 else r.min())
            rz=(max(row) if fr>0 else min(row)) if row else None; back=abs(rz-p[2]) if rz is not None else 0
            ok=dd<0.03 and vis and (back<0.45 or moto or d['m']=='veh_traktor')
            if not ok and not (moto and k.startswith('bl') and dd<0.3): fehler+=1
            out.append('%s%s:%s' % (k, '' if k=='head' or k=='tail' else ('V' if fr>0 else 'H'), 'ok' if ok else 'FEHLER(d=%.2f sichtbar=%s stirn=%.2f)'%(dd,vis,back)))
    if L.get('tailTri'): out.append('tail:Textur')
    print('%-14s %s' % (d['m'], ' '.join(out)))
print('Fehler:',fehler)
