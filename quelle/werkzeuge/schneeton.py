# Baut die Rollgeräusche auf Schnee (Modul RTON): quelle/sfx/r_schnee.mp3 (fester Schnee, knirscht gleichmäßig), r_tau.mp3 (angetauter Schnee, matschig) und r_weich.mp3 (0.488.0: Schnee auf Straße und Platten, weich, ohne Körner)
# Aufruf: python3 quelle/werkzeuge/schneeton.py ORDNER quelle/sfx   [NAME …]   (braucht numpy, ffmpeg; ORDNER/schnee/*.flac und ORDNER/mud/mud_*.ogg, für r_weich nur ORDNER/bsb2890.mp3 und bsb3363.mp3)
# Quellen, alle CC0, echter Schnee, opengameart.org/content/…: 42-snow-and-gravel-footsteps und 41-snow-shoe-steps (Corsica_S), 4-dry-snow-steps und 9-wet-snow-steps (qubodup, Berlin 2008/09), Matsch: 25-cc0-mud-sfx
# r_weich: BigSoundBank (Joseph Sardin, CC0) 2890 „Footstep in the snow #2“ (langes, weiches Rauschen beim Eindrücken) und etwas 3363 „Steps in the snow #3“ für die Tiefe
# Weg: viele kurze Stücke aus Schritten dicht und unregelmäßig übereinander, danach Schritt-Takt und Einzelschläge eingeebnet, damit es rollt und nicht holpert. Die Naht der Schleife macht das Spiel (AMB.seam)
import sys, subprocess, wave, os, glob, numpy as np
from numpy.fft import rfft, irfft, rfftfreq
SR=44100; T=9.6
def ld(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def flt(x,hp,lp): F=rfftfreq(len(x)*2,1/SR); return irfft(rfft(x,len(x)*2)*((F/hp)**4/np.sqrt(1+(F/hp)**8))/np.sqrt(1+(F/lp)**4))[:len(x)]
def huell(x,ms): k=max(3,int(ms/1000*SR)); w=np.hanning(k); return np.sqrt(np.convolve(x**2,w/w.sum(),'same')+1e-12)
def rms(x): return np.sqrt((x**2).mean()+1e-15)
def eben(x,p,ms): return x*(huell(x,ms)/rms(x))**-p
def spitz(x,g): e=huell(x,3); q=e/(g*huell(x,300)); return x*np.where(q>1,q**-.65,1)
def tempo(x,r): p=np.arange(0,len(x)-2,r); return np.interp(p,np.arange(len(x)),x)
def koerner(L,dichte,laenge,Z,te=(.85,1.15)):                                   # dichte = Stücke je Sekunde, laenge = s
    n=int((T+2)*SR); y=np.zeros(n+2*SR); k=int(laenge*SR); w=np.hanning(k)
    for t in np.sort(Z.uniform(0,T+2,int(dichte*(T+2)))):
        x=L[Z.integers(len(L))]; m=int(k*1.2)+4
        if len(x)<m: x=np.pad(x,(0,m-len(x)))
        e=huell(x,25); a=int(np.clip(np.argmax(e)+Z.normal(0,.10)*SR-k/2,0,len(x)-m)); s=tempo(x[a:a+m],Z.uniform(*te)); s=s[:k]; s=np.pad(s,(0,k-len(s)))*w; i=int(t*SR); y[i:i+k]+=s/rms(s)*np.exp(Z.normal(0,.22))
    return y[:n]
def teile(d,muster,hp,lp): return [flt(ld(f),hp,lp) for f in sorted(glob.glob(f'{d}/{muster}'))]
def mitte(x): return x[int(SR):int((1+T)*SR)]
def schnee(d):
    Z=np.random.default_rng(11); a=teile(d,'schnee/Corsica_S-Snow_Shoes-*.flac',150,4200); b=teile(d,'schnee/Corsica_S-Walking_on_snow*.flac',220,5200); c=teile(d,'schnee/snow_step_dry-*.flac',150,3000)
    y=koerner(a,26,.20,Z); y=y/rms(y); q=koerner(b,30,.14,Z,(.9,1.25)); y+=.85*q/rms(q); q=koerner(c,10,.24,Z); y+=.35*q/rms(q)
    y=spitz(eben(eben(y,.75,140),.45,60),2.0); return flt(mitte(y),150,4600)
def tau(d):
    Z=np.random.default_rng(12); w=teile(d,'schnee/snow_step_wet-*.flac',350,5200); a=teile(d,'schnee/Corsica_S-Snow_Shoes-*.flac',150,2600); m=teile(d,'mud/mud_*.ogg',220,3000); m=[x for x in m if len(x)>.12*SR]
    y=koerner(m,11,.26,Z,(.8,1.1)); y=y/rms(y); q=koerner(w,24,.18,Z,(.75,1.0)); y+=.75*q/rms(q); q=koerner(a,16,.20,Z,(.8,1)); y+=.55*q/rms(q)
    y=spitz(eben(y,.62,160),2.4); return flt(mitte(y),170,3600)
def schritte(x,lo,hi,thr):                                                      # einzelne Schritte aus einer langen Aufnahme, lo..hi s lang
    e=huell(x,60); an=e>thr*np.percentile(e,95); d=np.flatnonzero(np.diff(np.r_[0,an.astype(int),0])); v=int(.08*SR); return [x[max(0,a-v):b+v] for a,b in zip(d[::2],d[1::2]) if lo*SR<b-a<hi*SR]
def weich(d):
    Z=np.random.default_rng(21); a=schritte(flt(ld(f'{d}/bsb2890.mp3'),250,4200),.35,1.4,.28); b=schritte(flt(ld(f'{d}/bsb3363.mp3'),300,1800),.15,1.2,.2)
    y=koerner(a,30,.36,Z,(.65,.9)); y=y/rms(y); q=koerner(b,16,.30,Z); y+=.35*q/rms(q)
    y=spitz(eben(eben(y,.8,140),.5,45),1.7); return flt(mitte(y),220,2600)
W={'r_schnee':schnee,'r_tau':tau,'r_weich':weich}
if __name__=='__main__':
    for n in sys.argv[3:] or W:
        x=W[n](sys.argv[1]); x=x/rms(x)*10**(-24/20); x=np.tanh(x/.8)*.8; z=f'{sys.argv[2]}/{n}'; w=wave.open(z+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
        subprocess.run(['ffmpeg','-v','error','-y','-i',z+'.wav','-ar','22050','-ac','1','-b:a','48k','-map_metadata','-1',z+'.mp3'],check=True); os.remove(z+'.wav'); print(n,'spitze',round(abs(x).max(),2),os.path.getsize(z+'.mp3'),'Byte')
