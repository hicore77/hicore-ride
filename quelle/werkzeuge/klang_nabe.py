"""Startklang ab 0.580.1: eine echte Fahrradnabe läuft aus (Heiko 31.12.2026 23:02: „die Nabe, die frei ausläuft … nur die Nabe“).
Aufnahme: Freesound 156996 „Freewheel clicks“ (donkpow), CC0. Einzelne Klicks werden ausgeschnitten und neu gereiht, immer langsamer; darunter dieselben Klicks tiefer als Körper, dazu ein kleiner Raum.
0.580.2 (Heiko 23:17: „irgendwie so ein Doppelklang drinne“): Die Sperrklinken der aufgenommenen Nabe greifen oft 4 bis 12 ms nacheinander, und die tiefere Kopie kam später als ihr Klick. Jetzt nur noch saubere Einzelklicks (kurz, eine Spitze, untereinander ähnlich), Kopie auf dieselbe Spitze gelegt, kein Betonungsmuster.
0.580.3 (Heiko 23:26: „die 18 … könnte noch ein bisschen ausrollen, bevor der letzte Klick kommt“): `rollt` beginnt wie `lang` und wird ab 2 s wie ein echtes Rad bis zum Stillstand langsamer.
  python3 klang_nabe.py AUFNAHME.mp3 ZIEL.mp3 [rollt|lang|kurz|hell]      (Aufnahme: https://freesound.org/s/156996/ ; rollt = im Spiel, lang = 18, kurz = 16, hell = 17 ohne tiefe Kopie)
"""
import sys, subprocess, numpy as np
from fractions import Fraction
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
SR=44100; VOR=int(.006*SR)                            # so weit liegt die Spitze jedes Klicks hinter seinem Anfang
rg=np.random.default_rng
filt=lambda x,f,art,o=2: sosfilt(butter(o,f,art,fs=SR,output='sos'),x)
def lade(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float).reshape(-1,2).T
def huelle(x): return np.convolve(np.abs(x),np.ones(22)/22,'same')
def rein(e):                                          # 0 = eine einzige kurze Spitze: stärkste zweite Spitze mehr als 1,6 ms daneben, im Verhältnis zur ersten
    i=int(e.argmax()); q=int(.0016*SR); return max(e[:max(1,i-q)].max(),e[i+q:].max())/e[i]
def klicks(a,wieviel=9):
    m=a.mean(0); e=np.convolve(np.abs(filt(m,2500,'high',4)),np.ones(int(.001*SR)),'same'); grenze=.10*np.percentile(e,99.9); o=[]; i=0
    while i<len(e)-int(.14*SR):
        if e[i]<=grenze: i+=1; continue
        s=i+int(huelle(m[i-VOR:i+int(.02*SR)]).argmax())-VOR; i+=int(.11*SR); j=s-VOR; n=int(.055*SR)
        if j<0: continue
        x=np.stack([filt(y,350,'high') for y in a[:,j:j+n]]); x*=np.minimum(1,np.arange(n)/(.002*SR))*np.clip((n-np.arange(n))/(.03*SR),0,1); o.append((rein(huelle(x.mean(0))),x/np.abs(x).max()))
    o.sort(key=lambda z:z[0]); o=o[:3*wieviel]; S=np.array([np.log(np.abs(np.fft.rfft(x.mean(0),4096)).reshape(-1)[:2048].reshape(64,32).mean(1)+1e-6) for _,x in o]); d=((S-np.median(S,0))**2).sum(1)
    w=[o[k] for k in np.argsort(d)[:wieviel]]; print('Klicks ausgewählt',len(w),'Nebenspitze höchstens',round(max(z for z,_ in w),2)); return [x/np.sqrt((x**2).sum())*4 for _,x in w]
def tiefer(x,h):                                      # tiefere Kopie, Spitze auf derselben Stelle
    f=Fraction(2**(h/12)).limit_denominator(180); y=np.stack([resample_poly(z,f.numerator,f.denominator) for z in x]); i=int(huelle(y.mean(0)).argmax())-int(huelle(x.mean(0)).argmax()); return y[:,i:] if i>=0 else np.pad(y,((0,0),(-i,0)))
def nabe(K,T,d,r0,r1,form,tief,r):                    # d Sekunden, von r0 auf r1 Klicks je Sekunde
    n=int((d+.2)*SR); o=np.zeros((2,n)); t=0.; alt=-1; z=0
    while t<d:
        q=int(r.integers(len(K))); q=q if q!=alt else (q+1)%len(K); alt=q; i=int(t*SR); rate=r1+(r0-r1)*(1-t/d)**form; g=(rate/r1)**-.3*r.uniform(.93,1.07); t+=1/rate*r.uniform(.985,1.015); z+=1
        for x,v in ((K[q],1.),(T[q],tief)): m=min(x.shape[1],n-i); o[:,i:i+m]+=x[:,:m]*g*v
    return np.stack([filt(y,10500,'low',1) for y in o]),z
def rollt(K,T,tief,r,ab=2.,bis=4.3,p=1.6,letzte=.42):          # erst wie „lang“ (72 Klicks je Sekunde, fallend), ab 2 s läuft das Rad bis zum Stillstand aus; letzter Klick, bevor eine Pause länger als „letzte“ würde
    v0=lambda t:6+66*(1-t/2.7)**1.3; tempo=lambda t: v0(t) if t<ab else v0(ab)*max(0,1-(t-ab)/(bis-ab))**p; zeit=[0.]; dt=.0005; t=0.; w=0.
    while t-zeit[-1]<letzte:
        t+=dt; w+=tempo(t)*dt
        if w>=1: zeit.append(t); w-=1
    o=np.zeros((2,int((zeit[-1]+.3)*SR))); alt=-1; rang=np.argsort([rein(huelle(x.mean(0))) for x in K])      # langsame Klicks stehen einzeln, dort nur die vier saubersten
    for t in zeit:
        v=tempo(t); m=len(K) if v>18 else 4; j=int(r.integers(m)); j=j if j!=alt else (j+1)%m; alt=j; q=int(rang[j]); i=int((t+r.uniform(-.015,.015)/max(v,6))*SR) if t else 0; g=(max(v,6)/6)**-.3*min(1,v/10)**.3*r.uniform(.95,1.05)      # langsames Rad: Klinken fallen etwas leiser ein
        for x,f in ((K[q],1.),(T[q],tief)): m=min(x.shape[1],o.shape[1]-i); o[:,i:i+m]+=x[:,:m]*g*f
    print('Abstände der letzten Klicks in ms',np.round(np.diff(zeit)[-10:]*1000).astype(int).tolist(),'letzter bei',round(zeit[-1],2),'s'); return np.stack([filt(y,10500,'low',1) for y in o]),len(zeit),zeit[-1]
def raum(n,r,lang=1.7):                               # kleiner, dunkler Raum: Höhen klingen schneller ab
    t=np.arange(int(lang*1.15*SR))/SR; w=r.standard_normal(len(t)); h=sum(g*filt(w,(lo,hi),'band',1)*10**(-3*t/z) for lo,hi,z,g in ((90,450,lang,1.),(450,1500,lang*.75,.75),(1500,4200,lang*.42,.32),(4200,9000,lang*.22,.10)))
    h=np.concatenate([np.zeros(int(.018*SR)),h*np.minimum(1,t/.05)])[:n]; return h/np.sqrt((h**2).sum())
def schreib(a,ziel): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-map_metadata','-1','-b:a','160k',ziel],input=a.T.astype(np.float32).tobytes(),check=True)
def lautheit(p): return float([z for z in subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[1].split('\n') if ' I:' in z][0].split()[1])
def bau(quelle,ziel,art='rollt'):
    K=klicks(lade(quelle)); T=[tiefer(x,13) for x in K]; r=rg(3)
    if art=='rollt': x,z,D=rollt(K,T,.6,r); D+=1.45
    else: D,d,r0,r1,form,tief=dict(kurz=(2.6,1.35,62,11,1.4,.6),hell=(2.6,1.35,62,11,1.4,0.),lang=(3.9,2.7,72,6,1.3,.6))[art]; x,z=nabe(K,T,d,r0,r1,form,tief,r)
    n=int(D*SR); a=np.zeros((2,n)); i=int(.05*SR); a[:,i:i+x.shape[1]]=x; mitte,seite=raum(n,rg(21)),raum(n,rg(22))
    a=np.stack([a[c]+.09*fftconvolve(a[c],mitte+(.6 if c else -.6)*seite)[:n] for c in (0,1)]); t=np.arange(n)/SR; a=np.stack([filt(y,38,'high') for y in a])*np.clip((D-t)/1.1,0,1)**1.5
    a=np.tanh(1.6*a/np.abs(a).max())/np.tanh(1.6)*.6; schreib(a,ziel); schreib(a*min(.89/.6,10**((-18-lautheit(ziel))/20)),ziel); print(art,z,'Klicks gesetzt',round(lautheit(ziel),1),'LUFS')
if __name__=='__main__': bau(*sys.argv[1:])
