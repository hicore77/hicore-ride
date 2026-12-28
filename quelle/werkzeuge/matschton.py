# Baut quelle/sfx/matsch.mp3 (0.443.0, Matschton der Pfützen, Modul MPF): 15 Matschgeräusche und eine Schleife hintereinander in einer Datei.
# Aufruf: python3 quelle/werkzeuge/matschton.py ORDNER_MIT_mud_01.ogg… 563021.mp3 quelle/sfx/matsch.mp3   (braucht numpy, ffmpeg)
# Quellen, beide CC0: https://opengameart.org/node/87193 („25 CC0 mud sfx“), https://freesound.org/s/563021 (Hörprobe als MP3)
# Gibt die Tabelle für MPF.Z aus. MPF.Z0 = erster Wert über 0.03 in der fertigen Datei, wird am Ende ausgegeben.
import sys
QM, QS, ZIEL = sys.argv[1:4]
import numpy as np, subprocess, glob, wave
from numpy.fft import rfft, irfft, rfftfreq
SR=32000; R=np.random.default_rng(7)
def ld(f,ss=0,t=None):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).astype(float)
def flt(x,hp,lp,n=1.0):   # weiche Flanken, 12 dB je Oktave
    F=rfftfreq(len(x)*2,1/SR); H=1/np.sqrt(1+(F/lp)**4)*((F/hp)**2/np.sqrt(1+(F/hp)**4)); return irfft(rfft(x,len(x)*2)*H)[:len(x)]
def tempo(x,r): n=int(len(x)/r); return np.interp(np.arange(n)*r,np.arange(len(x)),x)
def rms(x): return np.sqrt((x**2).mean()+1e-12)
def trim(x): e=np.abs(x)>0.04*np.abs(x).max(); i=np.where(e)[0]; return x[max(0,i[0]-60):i[-1]+200]
def ein(x,a=0.004,b=0.03):
    x=x.copy(); n=int(a*SR); m=min(int(b*SR),len(x)//2); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m)**2; return x
mud=[trim(ld(f)) for f in sorted(glob.glob(QM+'/mud_*.ogg'))]
use=[3,4,5,6,8,10,12,13,14,15,17,19,20,24,25]; mud=[mud[i-1] for i in use]
auto=ld(QS,0.75,2.2)
def laut(x):   # gleich laut nach dem kräftigsten Stück von 80 ms
    k=int(.08*SR); c=np.cumsum(np.r_[0,x**2]); return x/np.sqrt((c[k:]-c[:-k]).max()/k+1e-9) if len(x)>k else x/rms(x)
def flach(x):
    k=int(.35*SR); e=np.sqrt(np.convolve(np.pad(x**2,(k,k),'reflect'),np.hanning(k)/np.hanning(k).sum(),'same')[k:-k]+1e-9); return x/e
G=.10; T=[]; O=[np.zeros(int(.10*SR))]; pos=.10
for x in mud:
    x=flt(x,120,5200); L=min(len(x),int(.62*SR)); x=ein(x[:L],.003,.09 if L==int(.62*SR) else .03)
    f=flt(x,160,2600); x=x/ (np.sqrt(max(np.convolve(f**2,np.ones(int(.08*SR))/int(.08*SR),'valid')) if len(f)>int(.08*SR) else (f**2).mean()))
    x*=.17; x=np.tanh(x/.9)*.9; T.append((round(pos,3),round(len(x)/SR,3))); O+=[x,np.zeros(int(G*SR))]; pos+=len(x)/SR+G
x=flach(auto); x=x/rms(x)*.17; k=int(.25*SR); u=np.linspace(0,1,k); lo=x[k:].copy(); lo[-k:]=lo[-k:]*np.sqrt(1-u)+x[:k]*np.sqrt(u)   # Ende läuft in den Anfang
p=int(.06*SR); y=np.concatenate([lo[-p:],lo,lo[:p]]); T.append((round(pos+.06,3),round(len(lo)/SR,3))); O+=[y,np.zeros(int(.05*SR))]
y=np.concatenate(O); print(len(y)/SR,'s spitze',abs(y).max()); print(T)
w=wave.open(ZIEL+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg','-v','error','-y','-i',ZIEL+'.wav','-ar','22050','-ac','1','-b:a','48k','-map_metadata','-1',ZIEL],check=True)
import os; os.remove(ZIEL+'.wav'); x=ld(ZIEL); print('Z0',round(float(np.argmax(np.abs(x)>.03))/SR,4))
