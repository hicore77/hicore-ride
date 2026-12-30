"""Schalten am Rennlenker in ich.bin eintragen, ohne Stoffe, Netze und Bilder neu zu rechnen: Fingerhaltungen aus schalt_griffe.py (Rennrad und Gravelbike) und die Kennzeichen der beiden Schaltwippen (0,55 große, 0,60 kleine). python3 ich_schalt.py <ich.bin>"""
import sys; sys.path.insert(0,'/tmp/arm')
from griffe import *; import json
P=sys.argv[1]; b=open(P,'rb').read(); n=int(np.frombuffer(b[4:8],'<u4')[0]); H=json.loads(b[8:8+n]); D=bytearray(b[8+n:])
for t in ('road','gravel'):
    R=H['rad'][t]['hart']; C=CO[t]['hart']['C']; assert len(C)==R['n'],(len(C),R['n']); o,k=R['met']; m=np.frombuffer(bytes(D[o:o+k]),'u1').reshape(-1,4).copy(); neu=np.round(C[:,5]*255).astype('u1'); w=(neu==140)|(neu==153); assert ((m[:,1]==128)==w).all() or ((m[:,1]==neu).all()); m[w,1]=neu[w]; D[o:o+k]=m.tobytes(); print(t,'Wippen',int((neu==140).sum()),int((neu==153).sum()))
q4=lambda R:[round(float(x),5) for x in Ro.from_matrix(R).as_quat()]; EL=['wrist.L']*4+sum([[f'metacarpal{f-1}.L' if f>1 else 'wrist.L',f'finger{f}-1.L',f'finger{f}-2.L'] for f in range(1,6)],[])
GN={'gr':'g','kl':'k'}
for t in ('road','gravel'):
    for b_,v in (('hoods','s'),('drops','u')):
        for a in GN:
            for i in (0,1):
                g=pickle.load(open(f'/tmp/arm/fg_{t}_{b_}_{a}{i}.pkl','rb')); H['griff'][t][f'{v}{GN[a]}{i}']=dict(q=q4(g['H'][0]),p=[round(float(x),5) for x in g['H'][0]@H0+g['H'][1]],f=[q4(g['M'][e][0].T@g['M'][k][0]) for k,e in zip(AB[7:],EL)])
j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(P,'wb').write(np.array([0x48434931,len(j)],'<u4').tobytes()+j+bytes(D)); print('ich.bin',len(b),'->',8+len(j)+len(D))
