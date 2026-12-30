"""baut quelle/helm/helme.bin: Netze der drei Helme (nah 4600, mittel 1000 Dreiecke) und die Liste der Dreiecke des eingebauten Helms. python3 ausgabe.py <Repo>"""
from formen import *
import json,os
from concurrent.futures import ProcessPoolExecutor
NAH,MIT=4600,1000
def eins(n):
    s,hue,zone,vis=F_[n](); return fertig(s,hue,zone,vis,(NAH,MIT))
if __name__=='__main__':
    ziel=sys.argv[1]+'/quelle/helm/helme.bin'; D=b''; J={'sk':.25,'c':[0,1.7,0],'form':{}}
    def rein(a):
        global D
        D+=b'\0'*(-len(D)%4); o=len(D); D+=np.ascontiguousarray(a).tobytes(); return o
    with ProcessPoolExecutor(3) as P: R=list(P.map(eins,F_))
    for n,r in zip(F_,R):
        L=[]
        for p,nor,a,t in r:
            v=np.zeros((len(p),4),'<i2'); v[:,:3]=np.round((p-np.array(J['c']))/J['sk']*32767).clip(-32767,32767); q=np.zeros((len(p),4),'i1'); q[:,:3]=np.round(nor*127); L.append(dict(n=len(p),m=int(t.size),p=rein(v),nor=rein(q),a=rein(np.round(a*255).astype('u1')),i=rein(t.astype('<u2')))); print(n,len(p),len(t),'x',np.abs(p[:,0]).max().round(4),'y',p[:,1].min().round(3),p[:,1].max().round(3),'z',p[:,2].min().round(3),p[:,2].max().round(3))
        J['form'][n]=L
    w=np.packbits(np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'weg.npy'))); J['weg']=dict(o=rein(w),n=31225); D+=b'\0'*(-len(D)%4); h=json.dumps(J,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); open(ziel,'wb').write(b'HLM1'+struct.pack('<I',len(h))+h+D); print('Byte',8+len(h)+len(D))
