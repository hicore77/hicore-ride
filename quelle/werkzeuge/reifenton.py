# Baut die Rollgeräusche auf losem Boden (0.447.0, Modul RTON): quelle/sfx/r_fein.mp3, r_grob.mp3, r_erde.mp3, r_laub.mp3
# Aufruf: python3 quelle/werkzeuge/reifenton.py ORDNER_MIT_bsb1283.mp3_bsb1285.mp3_bsb2889.mp3 quelle/sfx   (braucht numpy, ffmpeg)
# Quellen, alle CC0, Joseph Sardin: https://bigsoundbank.com/bike-on-path-mtb-s1283.html, https://bigsoundbank.com/bike-on-gravel-mtb-2-s1285.html, https://bigsoundbank.com/feet-in-leaves-2-s2889.html
# Heiko hat die Proben F (fein) und H (grob) am 29.12.2026 ausgesucht; Erde und Laub = Proben J und K. Die Naht der Schleife macht das Spiel (AMB.seam, 250 ms), hier nur ein sauberes Stück
import sys, subprocess, wave, os, numpy as np
from numpy.fft import rfft, irfft, rfftfreq
AUF, ZIEL = sys.argv[1:3]; SR=44100; T=9.6
def ld(f,ss=0,t=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f'{AUF}/bsb{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def flt(x,hp,lp): F=rfftfreq(len(x)*2,1/SR); return irfft(rfft(x,len(x)*2)*((F/hp)**4/np.sqrt(1+(F/hp)**8))/np.sqrt(1+(F/lp)**4))[:len(x)]
def huell(x,ms): k=max(3,int(ms/1000*SR)); w=np.hanning(k); return np.sqrt(np.convolve(x**2,w/w.sum(),'same')+1e-10)
def rms(x): return np.sqrt((x**2).mean()+1e-12)
def eben(x,p=.6,ms=900): return x*(huell(x,ms)/rms(x))**-p                      # langsames Auf und Ab ausgleichen
def spitz(x,g=3.2):                                                             # nur harte Einzelschläge zähmen
    k=int(.0015*SR); e=np.sqrt(np.convolve(x**2,np.ones(k)/k,'same')+1e-12); q=e/(g*huell(x,300)); return x*np.where(q>1,q**-.65,1)
def tempo(x,r): p=np.arange(0,len(x)-2,r); return np.interp(p,np.arange(len(x)),x)
def stein(f,ss): x=ld(f,ss,T+2); x=spitz(spitz(eben(flt(x,170,15000)))); return x[int(SR):int((1+T)*SR)]
def erde(): x=ld('1283',7,T+2); x=spitz(spitz(eben(flt(x,75,900),.7),2.2),1.8); x=x*(huell(x,12)/huell(x,350))**-.45; return flt(x,75,750)[int(SR):int((1+T)*SR)]
def laub():                                                                     # vier Stellen übereinander, Schritt-Takt eingeebnet
    y=0
    for ss,te in ((3,.82),(17.3,.95),(31.1,.88),(45.7,1.02)):
        x=tempo(ld('2889',ss,(T+2)*1.1+1),te)[:int((T+2)*SR)]; x=spitz(eben(eben(x,.75,220),.5,120),2.2); y=y+x/rms(x)
    return flt(y,500,4800)[int(SR):int((1+T)*SR)]
for n,x in (('r_fein',stein('1283',9)),('r_grob',stein('1285',3)),('r_erde',erde()),('r_laub',laub())):
    x=x/rms(x)*10**(-24/20); x=np.tanh(x/.8)*.8; w=wave.open(f'{ZIEL}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{ZIEL}/{n}.wav','-ar','22050','-ac','1','-b:a','32k' if n=='r_erde' else '48k','-map_metadata','-1',f'{ZIEL}/{n}.mp3'],check=True); os.remove(f'{ZIEL}/{n}.wav'); print(n,'spitze',round(abs(x).max(),2),os.path.getsize(f'{ZIEL}/{n}.mp3'),'Byte')
