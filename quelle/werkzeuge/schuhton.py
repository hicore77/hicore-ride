# Baut die Schuhgeräusche des Fahrers (Modul SCHUH): quelle/sfx/schuh.mp3 = eine Datei mit Fächern, je Fach ein einzelner Schritt; Kies und Erde 0,62 s, Laub 0,44 s, harte Schläge 0,16 s
# Aufruf: python3 quelle/werkzeuge/schuhton.py ORDNER_MIT_bsb1117.mp3_… quelle/sfx   (braucht numpy, ffmpeg); schreibt die Reihenfolge der Fächer auf den Schirm (= SCHUH.Z im Spiel: [Beginn s, Fachlänge s, Zahl])
# Quellen, alle CC0, BigSoundBank (Joseph Sardin), Lizenzfeld je Seite geprüft 29.12.2026: Kies footsteps-on-gravels-1..4 (s0510, s1117, s3202, s3216), step-on-gravel (s0085); Laub feet-in-leaves-2 (s2889);
#   harter Schuh footsteps-shoe-on-concrete (s0514), step-shoe-on-stone-staircase (s0606); Holz walk-on-pontoon (s1845), steps-on-a-wooden-floor-1 (s1515)
#   Einrasten im Pedal: Federschloss seat-belt-in (s1506), click-seatbelt (s0656), dazu der harte Schuh
#   Schnee (ORDNER/schnee/*.flac), opengameart.org, CC0: 42-snow-and-gravel-footsteps (Corsica_S), 9-wet-snow-steps (qubodup)
import sys, subprocess, wave, os, glob, numpy as np
from numpy.fft import rfft, irfft, rfftfreq
SR=44100; FACH=.62; LAENGE={'laub':.44,'schnee':.52,'tau':.42,'ferse':.16,'platte':.16,'holz':.16,'klick':.16}
def ld(d,f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{d}/bsb{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def flt(x,hp,lp): F=rfftfreq(len(x)*2,1/SR); return irfft(rfft(x,len(x)*2)*((F/hp)**4/np.sqrt(1+(F/hp)**8))/np.sqrt(1+(F/lp)**4))[:len(x)]
def hoch(x,f,db): F=rfftfreq(len(x)*2,1/SR); g=10**(db/20); return irfft(rfft(x,len(x)*2)*np.sqrt((1+(g*F/f)**2)/(1+(F/f)**2)))[:len(x)]   # Höhen ab f um db anheben
def huell(x,ms): k=max(3,int(ms/1000*SR)); w=np.hanning(k); return np.sqrt(np.convolve(x**2,w/w.sum(),'same')+1e-12)
def rms(x): return np.sqrt((x**2).mean()+1e-12)
def tempo(x,r): p=np.arange(0,len(x)-2,r); return np.interp(p,np.arange(len(x)),x)
def rand(x,ein,aus): n=len(x); t=np.arange(n)/SR; return x*np.minimum(1,t/ein)*np.minimum(1,(n/SR-t)/aus)
def zahm(x,g): e=huell(x,3); q=e/(g*rms(x)); return x*np.where(q>1,q**-.6,1)     # einzelne harte Spitzen zähmen
def schritte(d,f,n,hp,lp,L,ruhe=.16):                                            # n saubere Einzelschritte: davor ruhig, dann Knirschen; laut genug, nicht der lauteste
    x=flt(ld(d,f),hp,lp); e=huell(x,25); top=np.percentile(e,97); o=[]; i=int(.3*SR); q=int(ruhe*SR); l=int(L*SR)
    while i<len(x)-l-q:
        if e[i]>top*.30 and e[i-q:i-int(.02*SR)].max()<top*.22:
            a=i-int(.022*SR); s=x[a:a+l]; v=rms(s[:int(.3*SR)])/top; en=s**2; en=np.cumsum(en)/en.sum(); o.append((abs(np.searchsorted(en,.5)/SR-.12)+abs(v-.55)*.3,s.copy())); i+=l
        else: i+=int(.004*SR)
    o.sort(key=lambda z:z[0]); return [s for _,s in o[:n]]
def schlaege(d,f,n,ms,hp=95,lp=9000,vor=.004):                                   # einzelne harte Schläge
    x=flt(ld(d,f),hp,lp); e=huell(x,8); top=e.max(); o=[]; L=int(ms/1000*SR); t=np.arange(L)
    while len(o)<n:
        i=int(np.argmax(e))
        if e[i]<.12*top: break
        a=max(0,i-int((vor+.004)*SR)); s=x[a:a+L].copy(); e[max(0,i-int(.10*SR)):i+int(.14*SR)]=0
        if len(s)==L: s*=np.minimum(1,t/(.0015*SR))*np.minimum(1,(L-t)/(.025*SR)); o.append(s/np.sqrt((s**2).sum()))
    return o
def lege(y,x,t,g=1): i=int(t*SR); x=x[:max(0,len(y)-i)]; y[i:i+len(x)]+=g*x
def leer(): return np.zeros(int(FACH*SR))
def hz(x): P=np.abs(rfft(x))**2; return (P*rfftfreq(len(x),1/SR)).sum()/P.sum()
def gleich(L,n,ziel): return sorted(L,key=lambda x:abs(np.log(hz(x)/ziel)))[:n]                 # derselbe Schuh: nur Schläge mit ähnlicher Klangfarbe
def faecher(d,hell=7):                                                           # hell = Höhen des harten Schuhs in dB: 6 dezent, 13 hart wie Plastik
    Z=np.random.default_rng(5); W={}
    k=schritte(d,'1117',6,170,11000,.42)+schritte(d,'3216',5,170,11000,.36)+schritte(d,'0085',3,170,11000,.34); f=schritte(d,'3202',9,170,11000,.36)+schritte(d,'0510',3,170,11000,.36)
    def kies(H,N,i):                                                             # erst knirscht es unter der Sohle, dann setzen sich noch ein paar Steinchen
        y=leer(); a=rand(zahm(H[i%len(H)],3.2),.004,.10); lege(y,a/rms(a[:int(.25*SR)]),.004); b=rand(N[(i*2+1)%len(N)][:int(.24*SR)],.03,.12); lege(y,b/rms(b),.33,.22); return rand(y,.002,.05)
    W['fein']=[kies(f,f,i) for i in range(5)]; W['grob']=[kies(k,k,i) for i in range(5)]
    er=[rand(flt(kies(f,f,i),70,620),.003,.12) for i in range(9)]; er.sort(key=lambda x:np.argmax(huell(x,20))); W['erde']=er[:4]
    lb=schritte(d,'2889',8,400,6500,.40,.10); W['laub']=[rand(lb[i],.02,.14) for i in range(min(4,len(lb)))]
    s=schlaege(d,'0514',12,95,230)+schlaege(d,'0606',10,85,230); hart=lambda q,h,r: tempo(hoch(q,1500,h),r); W['platte']=gleich([hart(q,hell,Z.uniform(1.10,1.22)) for q in s],6,1700)
    W['ferse']=gleich([hart(q,hell-4,Z.uniform(.92,1.02)) for q in s],5,1050)
    h=schlaege(d,'1845',4,120,90,4200)+schlaege(d,'1515',4,120,90,4200); W['holz']=[h[i] for i in (0,4,1,5)]
    def datei(m,hp,lp,n,v):                                                      # ein Schritt je Datei: ab dem ersten hörbaren Knirschen; die mittellauten nehmen
        o=[]
        for q in sorted(glob.glob(f'{d}/schnee/{m}')):
            x=flt(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',q,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float),hp,lp); e=huell(x,20); a=max(0,int(np.argmax(e>.22*e.max()))-int(.012*SR)); x=x[a:a+int(v*SR)]
            if len(x)>.22*SR: k=huell(x,20); o.append((abs(np.argmax(k)/SR-.11),rand(zahm(x,3.4),.006,.12)))
        o.sort(key=lambda z:z[0]); return [x for _,x in o[:n]]
    W['schnee']=datei('Corsica_S-Walking_on_snow*.flac',150,5200,5,.50); W['tau']=datei('snow_step_wet-*.flac',250,5200,4,.40)
    gu=schlaege(d,'1506',1,60,500,9000,.002)+schlaege(d,'0656',6,60,500,9000,.002); gu.sort(key=lambda x:abs(np.log(hz(x)/4200))); W['klick']=[]
    for i in range(4):                                                           # erst tippt die Platte ans Pedal, 20 bis 28 ms später schnappt die Feder zu; tiefer gestimmt, weil Pedal und Schuh schwerer sind als ein Gurtschloss
        y=leer(); r=[.60,.64,.57,.62][i]; k=flt(tempo(gu[i%len(gu)],r),350,5200); v=flt(tempo(gu[(i+1)%len(gu)],r*.9),350,3800); q=W['platte'][i]; lege(y,q,.002,.45); lege(y,v/np.sqrt((v**2).sum()),.002,.30); t=.020+.003*i; lege(y,k/np.sqrt((k**2).sum()),t,1); lege(y,W['ferse'][i],t,.55); W['klick'].append(rand(y,.001,.05))
    for n in W:
        for i,x in enumerate(W[n]): y=leer(); lege(y,x,0); W[n][i]=y/(np.sqrt((y**2).sum()) if n in('ferse','platte','holz','klick') else rms(y[:int(.3*SR)])*np.sqrt(.12*SR))
    return W
def sprite(W):
    y=[]; r={}; t=0; g=.9/np.percentile([abs(q).max() for n,l in W.items() if n!='klick' for q in l],70)
    for n,l in W.items():
        k=int(LAENGE.get(n,FACH)*SR); r[n]=[round(t/SR,4),round(k/SR,4),len(l)]; t+=k*len(l)
        for q in l: q=np.tanh(q[:k]*g/.95)*.95; q[-int(.01*SR):]*=np.linspace(1,0,int(.01*SR)); y.append(q)
    return np.concatenate([np.zeros(int(.1*SR))]+y+[np.zeros(int(.05*SR))]), {n:[round(v[0]+int(.1*SR)/SR,4),*v[1:]] for n,v in r.items()}
def schreibe(x,ziel,kb='56k',ar='22050'):
    w=wave.open(ziel+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i',ziel+'.wav','-ar',ar,'-ac','1','-b:a',kb,'-map_metadata','-1',ziel],check=True); os.remove(ziel+'.wav')
if __name__=='__main__':
    x,r=sprite(faecher(sys.argv[1])); schreibe(x,sys.argv[2]+'/schuh.mp3'); print('Faecher [Beginn, Laenge, Zahl]',r,round(len(x)/SR,2),'s',os.path.getsize(sys.argv[2]+'/schuh.mp3'),'Byte')
