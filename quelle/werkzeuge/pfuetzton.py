# Baut die Wassergeräusche auf der Straße (Modul PFZ/RTON, 0.499.0): quelle/sfx/r_wasser.mp3 (Reifen rollt durch flaches Wasser oder Schneematsch, Schleife) und platsch.mp3 (8 einzelne Spritzer, 0,1 s Vorlauf, Fächer je 0,7 s: Reifen taucht in eine Pfütze)
# Aufruf: python3 quelle/werkzeuge/pfuetzton.py ORDNER quelle/sfx   [NAME …]   (braucht numpy, ffmpeg; ORDNER/bsb0690.mp3 und ORDNER/fs207139.mp3)
# Quellen, beide CC0, echtes Wasser: BigSoundBank 0690 „Shoes in the water“ (Joseph Sardin), Freesound 207139 „PuddleSplash“
# Weg der Schleife: viele kurze Stücke aus Schritten ins Wasser unregelmäßig übereinander, Schritt-Takt nur halb eingeebnet, damit es lebendig spritzt. Die Naht macht das Spiel (AMB.seam)
import sys, subprocess, wave, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from schneeton import SR, T, ld, flt, huell, rms, eben, spitz, tempo, koerner, mitte
def stoss(x,thr,lo,hi):                                                         # einzelne Spritzer: Beginn am steilen Anstieg, Ende wenn es ausgeklungen ist
    e=huell(x,12); m=thr*np.percentile(e,99); an=e>m; d=np.flatnonzero(np.diff(np.r_[0,an.astype(int),0])); r=[]
    for a,b in zip(d[::2],d[1::2]):
        if r and a-r[-1][1]<.05*SR: r[-1][1]=b
        else: r.append([a,b])
    return [(a,b) for a,b in r if lo*SR<b-a<hi*SR]
def quelle(d):
    a=flt(ld(f'{d}/bsb0690.mp3'),320,8500); b=flt(ld(f'{d}/fs207139.mp3'),320,8500); return a,b
def wasser(d):
    Z=np.random.default_rng(31); a,b=quelle(d); A=[a[max(0,i-int(.03*SR)):j+int(.12*SR)] for i,j in stoss(a,.16,.10,.9)]; B=[b[max(0,i-int(.03*SR)):j+int(.12*SR)] for i,j in stoss(b,.16,.08,.9)]; print('Stücke',len(A),len(B))
    y=koerner(A,20,.26,Z,(.9,1.2)); y=y/rms(y); q=koerner(A,34,.11,Z,(1.05,1.45)); y+=.6*q/rms(q); q=koerner(B or A,7,.3,Z,(.85,1.1)); y+=.45*q/rms(q)
    y=spitz(eben(y,.5,220),3.2); return flt(mitte(y),330,6500)
FACH=.7
def platsch(d):                                                                 # jeder Spritzer beginnt voll und klingt nur noch ab: ein zweiter Schritt in der Aufnahme wird heruntergeregelt
    a,b=quelle(d); P=[(a,8.17,.36),(a,17.61,.44),(a,23.89,.40),(a,24.21,.34),(a,26.89,.42),(b,1.16,.50),(b,3.82,.50),(a,39.38,.36)]; n=int(FACH*SR); v=int(.1*SR); y=np.zeros(v+n*len(P))
    for i,(x,t,l) in enumerate(P):
        s=x[int((t-.03)*SR):int((t+l+.1)*SR)].copy(); e=huell(s,14); p=e[:int(.24*SR)].max(); g=max(0,np.flatnonzero(e>.35*p)[0]-int(.006*SR)); s=s[g:]; e=e[g:]; q=np.arange(len(s))/SR; ziel=p*10**(-np.maximum(0,q-.13)*62/20); s*=np.minimum(1,huell(np.minimum(1,ziel/e),20)); k=int(.004*SR); s[:k]*=np.linspace(0,1,k); k=int(.14*SR); s[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**2
        s/=np.sqrt((s[:int(.2*SR)]**2).mean()); s=s[:n-int(.03*SR)]; y[v+i*n:v+i*n+len(s)]=s
    return y
W={'r_wasser':(wasser,-24),'platsch':(platsch,-21)}
if __name__=='__main__':
    for n in sys.argv[3:] or W:
        f,db=W[n]; x=f(sys.argv[1]); x=x/rms(x)*10**(db/20); x=np.tanh(x/.8)*.8; z=f'{sys.argv[2]}/{n}'; w=wave.open(z+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
        subprocess.run(['ffmpeg','-v','error','-y','-i',z+'.wav','-ar','22050','-ac','1','-b:a','48k','-map_metadata','-1',z+'.mp3'],check=True); os.remove(z+'.wav'); print(n,'spitze',round(abs(x).max(),2),os.path.getsize(z+'.mp3'),'Byte')
