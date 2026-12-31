"""Startklang ab 0.580.1: eine echte Fahrradnabe läuft aus (Heiko 31.12.2026 23:02: „die Nabe, die frei ausläuft … nur die Nabe“).
Aufnahme: Freesound 156996 „Freewheel clicks“ (donkpow), CC0. Die einzelnen Klicks werden ausgeschnitten und neu gereiht, immer langsamer; darunter dieselben Klicks tiefer als Körper, dazu ein kleiner Raum.
  python3 klang_nabe.py AUFNAHME.mp3 ZIEL.mp3 [kurz|lang]      (Aufnahme: https://freesound.org/s/156996/ ; kurz = im Spiel, lang = doppelt so lange)
"""
import sys, subprocess, numpy as np
from fractions import Fraction
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
SR=44100
rg=np.random.default_rng
filt=lambda x,f,art,o=2: sosfilt(butter(o,f,art,fs=SR,output='sos'),x)
def lade(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float).reshape(-1,2).T
def klicks(a):                                        # jeden Klick der Aufnahme einzeln, tiefes Rumpeln weg, gleich laut
    e=np.convolve(np.abs(filt(a.mean(0),2500,'high',4)),np.ones(int(.001*SR)),'same'); grenze=.10*np.percentile(e,99.9); o=[]; i=0
    while i<len(e)-int(.14*SR):
        if e[i]<=grenze: i+=1; continue
        j=max(0,i-int(.0012*SR)); x=np.stack([filt(y,350,'high') for y in a[:,j:j+int(.13*SR)]]); m=x.shape[1]; x*=np.clip((m-np.arange(m))/(.05*SR),0,1); s=np.abs(x).max(); i+=int(.11*SR)
        if s>0: o.append(x/s)
    return o
def tiefer(x,h): f=Fraction(2**(h/12)).limit_denominator(180); return np.stack([resample_poly(y,f.numerator,f.denominator) for y in x])[:,:int(.13*SR)]
def nabe(K,T,d,r0,r1,form,r):                         # d Sekunden, von r0 auf r1 Klicks je Sekunde
    n=int((d+.2)*SR); o=np.zeros((2,n)); t=0.; j=0; alt=-1; stark=(1.,.8,.92,.74)
    while t<d:
        q=int(r.integers(len(K))); q=q if q!=alt else (q+1)%len(K); alt=q; i=int(t*SR); rate=r1+(r0-r1)*(1-t/d)**form; g=stark[j%4]*(rate/r1)**-.3; j+=1; v1=r.uniform(.85,1.1); t+=1/rate*r.uniform(.97,1.03)
        for x,v in ((K[q],v1),(T[q],.8)): m=min(x.shape[1],n-i); o[:,i:i+m]+=x[:,:m]*g*v
    return np.stack([filt(y,10500,'low',1) for y in o])
def raum(n,r,lang=1.7):                               # kleiner, dunkler Raum: Höhen klingen schneller ab
    t=np.arange(int(lang*1.15*SR))/SR; w=r.standard_normal(len(t)); h=sum(g*filt(w,(lo,hi),'band',1)*10**(-3*t/z) for lo,hi,z,g in ((90,450,lang,1.),(450,1500,lang*.75,.75),(1500,4200,lang*.42,.32),(4200,9000,lang*.22,.10)))
    h=np.concatenate([np.zeros(int(.018*SR)),h*np.minimum(1,t/.05)])[:n]; return h/np.sqrt((h**2).sum())
def schreib(a,ziel): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-map_metadata','-1','-b:a','160k',ziel],input=a.T.astype(np.float32).tobytes(),check=True)
def lautheit(p): return float([z for z in subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[1].split('\n') if ' I:' in z][0].split()[1])
def bau(quelle,ziel,art='kurz'):
    K=klicks(lade(quelle)); T=[tiefer(x,13) for x in K]; r=rg(3); D,d,r0,r1,form=dict(kurz=(2.6,1.35,62,11,1.4),lang=(3.9,2.7,72,6,1.3))[art]
    n=int(D*SR); x=nabe(K,T,d,r0,r1,form,r); a=np.zeros((2,n)); i=int(.05*SR); a[:,i:i+x.shape[1]]=x; mitte,seite=raum(n,rg(21)),raum(n,rg(22))
    a=np.stack([a[c]+.09*fftconvolve(a[c],mitte+(.6 if c else -.6)*seite)[:n] for c in (0,1)]); t=np.arange(n)/SR; a=np.stack([filt(y,38,'high') for y in a])*np.clip((D-t)/1.1,0,1)**1.5
    a=np.tanh(1.6*a/np.abs(a).max())/np.tanh(1.6)*.6; schreib(a,ziel); schreib(a*min(.89/.6,10**((-18-lautheit(ziel))/20)),ziel); print(art,len(K),'Klicks',round(lautheit(ziel),1),'LUFS')
if __name__=='__main__': bau(*sys.argv[1:])
