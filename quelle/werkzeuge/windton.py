# Baut die Sturmtöne (Modul STW): quelle/sfx/r_pfeif.mp3 (heulendes Pfeifen) und r_sturm.mp3 (Brausen in Drähten und Hecken)
# Aufruf: python3 quelle/werkzeuge/windton.py ORDNER_MIT_howl.ogg_draht.mp3 quelle/sfx   (braucht numpy, ffmpeg)
# Quellen: howl.ogg = https://commons.wikimedia.org/wiki/File:Howling_wind.ogg (Tvabutzku1234, CC0), draht.mp3 = https://archive.org/details/aporee_30717_35328 (radio aporee, djake, Public Domain Mark)
# Die Naht der Schleife macht das Spiel (AMB.seam, 250 ms). Das langsame Auf und Ab der Aufnahme wird eingeebnet, Lautstärke und Tonhöhe geben die Böen im Spiel vor
import sys, subprocess, wave, os, numpy as np
from numpy.fft import rfft, irfft, rfftfreq
AUF, ZIEL = sys.argv[1:3]; SR=32000
def ld(f,ss,t): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(t),'-i',f'{AUF}/{f}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,stdin=subprocess.DEVNULL).stdout,np.float32).astype(float)
def flt(x,hp,lp): F=rfftfreq(len(x)*2,1/SR); return irfft(rfft(x,len(x)*2)*((F/hp)**4/np.sqrt(1+(F/hp)**8))/np.sqrt(1+(F/lp)**4))[:len(x)]
def huell(x,ms): k=max(3,int(ms/1000*SR)); w=np.hanning(k); return np.sqrt(np.convolve(np.pad(x**2,(k,k),'reflect'),w/w.sum(),'same')[k:-k]+1e-10)
def rms(x): return np.sqrt((x**2).mean()+1e-12)
def eben(x,p,ms): return x*(huell(x,ms)/rms(x))**-p
W={'r_pfeif':(lambda: eben(flt(ld('howl.ogg',94.5,28),330,5200),.55,900),24,'40k'), 'r_sturm':(lambda: eben(flt(ld('draht.mp3',198,18),70,7000),.7,1200),13,'40k')}
for n,(f,T,br) in W.items():
    x=f(); i=int(SR*1.5); x=x[i:i+int(T*SR)]; x=x/rms(x)*10**(-20/20); x=np.tanh(x/.8)*.8
    w=wave.open(f'{ZIEL}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{ZIEL}/{n}.wav','-ar','22050','-ac','1','-b:a',br,'-map_metadata','-1',f'{ZIEL}/{n}.mp3'],check=True,stdin=subprocess.DEVNULL); os.remove(f'{ZIEL}/{n}.wav'); print(n,'spitze',round(abs(x).max(),2),os.path.getsize(f'{ZIEL}/{n}.mp3'))
