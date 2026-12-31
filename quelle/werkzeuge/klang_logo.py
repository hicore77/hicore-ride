#!/usr/bin/env python3
"""0.577.0 Jingle und Menümusik, vollständig selbst komponiert und gerechnet (Heiko 31.12.2026 22:03: „was keine Lizenz braucht … vielleicht sogar von dir selber entwickelt“).
Keine fremden Aufnahmen, keine Klangbibliothek: jeder Ton entsteht hier aus Sinus, Rauschen und Filtern.
  pip install numpy scipy ; python3 klang_logo.py ZIELORDNER   ->  jingle_klingel.mp3, jingle_gitarre.mp3, jingle_weite.mp3, musik.mp3 (braucht ffmpeg)
Danach die gewählten Dateien als quelle/klang/jingle.mp3 und quelle/klang/musik.mp3 ablegen (build_gpu.py kopiert sie nach data/).
Motiv (Jingle und Musik gleich): D A D Fis, steigend. Tonart D-Dur, die Musik schließt direkt an den Jingle an.
Nahtlos: Die Musik wird im Kreis gerechnet (jeder Ausklang läuft am Anfang weiter) und mit VOR Sekunden Überhang davor und danach gespeichert.
Das Spiel schleift zwischen VOR und VOR+Länge; die Pause, die MP3 am Dateianfang einfügt, verschiebt nur beide Punkte und bleibt unhörbar."""
import sys, os, wave, subprocess, tempfile
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
VOR=0.5; rng=np.random.default_rng(27)
hz=lambda m: 440*2**((m-69)/12)
def bp(x,lo,hi,sr,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=sr,output='sos'),x)
def tp(x,f,sr,o=2): return sosfilt(butter(o,f,'low',fs=sr,output='sos'),x)

# ---------- Instrumente: (Frequenz, Dauer, Abtastrate) -> Mono ----------
def marimba(f,d,sr):
    t=np.arange(int(d*sr))/sr; x=np.sin(2*np.pi*f*t)*np.exp(-t*3.2)+.34*np.sin(2*np.pi*3.98*f*t)*np.exp(-t*11)+.10*np.sin(2*np.pi*9.7*f*t)*np.exp(-t*34)*(9.7*f<sr*.45)+.30*np.sin(4*np.pi*f*t)*np.exp(-t*5)
    return (x+.3*bp(rng.standard_normal(len(t))*np.exp(-t*260),700,5200,sr))*np.minimum(1,t/.002)
def gitarre(f,d,sr,hell=.5):                         # gezupfte Saite: Teiltöne mit eigener Abklingzeit, Zupfstelle bei 1/5 der Saite, leichte Steifigkeit
    t=np.arange(int(d*sr))/sr; x=np.zeros(len(t))
    for k in range(1,22):
        g=f*k*np.sqrt(1+.00012*k*k)
        if g>sr*.45: break
        x+=np.sin(np.pi*k/5)/k**(1.25-.35*hell)*np.sin(2*np.pi*g*t+rng.random()*.5)*np.exp(-t*(1.5+.42*k+f/500))
    return (x+.12*bp(rng.standard_normal(len(t))*np.exp(-t*190),900,6000,sr))*np.minimum(1,t/.0015)
def epiano(f,d,sr,v=.6):                             # weiches E-Piano: Frequenzmodulation, Anschlag heller als Ausklang
    t=np.arange(int(d*sr))/sr; m=np.sin(2*np.pi*f*t)*(1.1*v*np.exp(-t*2.6)+.12); z=np.sin(2*np.pi*f*14*t)*.10*v*np.exp(-t*16)*(f*15<sr*.45)
    x=np.sin(2*np.pi*f*t+m+z)*np.exp(-t*.95)*np.minimum(1,t/.004); aus=np.clip((d-t)/.35,0,1); return x*aus
def bass(f,d,sr):
    t=np.arange(int(d*sr))/sr; x=np.sin(2*np.pi*f*t)+.38*np.sin(4*np.pi*f*t)*np.exp(-t*1.4)+.14*np.sin(6*np.pi*f*t)*np.exp(-t*3); return x*np.exp(-t*.55)*np.minimum(1,t/.018)*np.clip((d-t)/.18,0,1)
def klingel(f,d,sr):                                 # Fahrradklingel: unharmonische Schwingungen der Schale, je zwei dicht nebeneinander (Schwebung)
    t=np.arange(int(d*sr))/sr; x=np.zeros(len(t))
    for r,a,ab in ((1,1,2.6),(2.74,.55,4.2),(5.18,.25,7.5),(8.2,.10,13)):
        if f*r<sr*.45:
            for dv in (-1.6,1.7): x+=a*.5*np.sin(2*np.pi*(f*r+dv)*t)*np.exp(-t*ab)
    return x*np.minimum(1,t/.0008)
def flaeche(ms,d,an,aus,sr,hell=1900):               # weicher Akkord, links und rechts leicht verschieden verstimmt
    t=np.arange(int(d*sr))/sr; h=np.sin(np.clip(t/an,0,1)*np.pi/2)*np.sin(np.clip((d-t)/aus,0,1)*np.pi/2); o=[]
    for s in (-1,1):
        x=np.zeros(len(t))
        for m in ms:
            for c in (-6,0,7):
                g=hz(m+(c+s*2.5)/100); p=rng.random(); x+=sum(np.sin(2*np.pi*(k*g*t+p*k))/k**1.6 for k in range(1,7))
        o.append(tp(x,hell,sr)*h/len(ms)/3)
    return o
def hallfahne(sr,d,ab): t=np.arange(int(d*sr))/sr; h=bp(rng.standard_normal(len(t))*np.exp(-t*ab)*np.minimum(1,t/.014),260,min(6500,sr*.42),sr,1); return h/np.sqrt((h**2).sum())
class Spur:                                          # Stereospur, wahlweise im Kreis (Ausklang läuft am Anfang weiter)
    def __init__(s,n,sr,kreis=False): s.n=n; s.sr=sr; s.k=kreis; s.a=np.zeros((2,n)); s.h=np.zeros((2,n))
    def _rein(s,z,i,x):
        if not s.k: x=x[:max(0,s.n-i)]; z[i:i+len(x)]+=x; return
        i%=s.n
        while len(x): m=min(len(x),s.n-i); z[i:i+m]+=x[:m]; x=x[m:]; i=0
    def leg(s,x,t,pan=0.,g=1.,hall=.25):
        i=int(round(t*s.sr)); w=(pan+1)*np.pi/4; xs=x if isinstance(x,list) else [x*np.cos(w)*1.414,x*np.sin(w)*1.414]
        for c in (0,1): s._rein(s.a[c],i,xs[c]*g); s._rein(s.h[c],i,xs[c]*g*hall)
    def misch(s,hd=1.8,ab=3.6):
        for c in (0,1):
            f=hallfahne(s.sr,hd,ab); s.a[c]+=np.fft.irfft(np.fft.rfft(s.h[c])*np.fft.rfft(f,s.n),s.n) if s.k else fftconvolve(s.h[c],f)[:s.n]
        return s.a
def schreib(a,sr,ziel,kb,pegel,trieb=1.2):
    a=np.tanh(a/np.abs(a).max()*trieb); a=a/np.abs(a).max()*pegel; w=tempfile.mktemp('.wav'); f=wave.open(w,'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(sr); f.writeframes((a.T*32767).astype('<i2').tobytes()); f.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-c:a','libmp3lame','-b:a',f'{kb}k','-map_metadata','-1',ziel],check=True); os.remove(w)

# ---------- Jingle, drei Fassungen, je rund 3,5 s ----------
def jingle(art,ziel):
    sr=44100; T=3.7; S=Spur(int(T*sr),sr); M=(62,69,74,78); Z=(.05,.23,.41,.59); E=.80
    if art=='klingel':
        for m,t,p,g in zip(M,Z,(-.35,-.1,.12,.32),(.62,.66,.70,.80)): S.leg(marimba(hz(m),2.2,sr),t,p,g)
        for m,p in ((62,-.3),(69,0),(81,.3)): S.leg(marimba(hz(m),2.4,sr),E,p,.42)
        S.leg(flaeche((50,57,62,66,69),2.9,.7,1.9,sr),.1,0,.9); S.leg(bass(hz(38),2.4,sr),E,0,.42,.05); S.leg(klingel(1760,2,sr),E,.18,.20,.4); S.leg(klingel(1760,2,sr),E+.16,.18,.13,.4)
    if art=='gitarre':
        for m,t,p,g in zip(M,Z,(-.3,-.1,.1,.3),(.8,.85,.9,1.)): S.leg(gitarre(hz(m),2.4,sr,.7),t,p,g)
        for i,m in enumerate((38,50,57,62,66,69,74)): S.leg(gitarre(hz(m),3,sr,.6),E+i*.017,-.4+i*.13,.62)
        S.leg(flaeche((50,57,62,66),2.9,.8,1.9,sr,1500),.1,0,.6); S.leg(bass(hz(38),2.4,sr),E,0,.35,.05)
    if art=='weite':
        S.leg(flaeche((38,50,57,62,66,69,74),3.5,1.0,2.2,sr,2600),0,0,1.8,.5); S.leg(bass(hz(26),2.8,sr),E,0,.8,.15)
        for m,t,p in zip(M,(.05,.27,.49,.71),(-.3,-.1,.1,.3)): S.leg(epiano(hz(m),2.6,sr,.9),t,p,.55,.6); S.leg(epiano(hz(m+12),2.2,sr,.5),t,-p,.16,.8)
        S.leg(epiano(hz(81),2.6,sr,.6),1.02,.2,.28,.8)
    a=S.misch(); t=np.arange(S.n)/sr; schreib(a*np.clip((T-t)/1.0,0,1)**1.4,sr,ziel,128,.80,1.25)

# ---------- Menümusik: 24 Takte, 84 Schläge je Minute, 68,6 s im Kreis ----------
B4=(('D9',38,(57,61,64,66)),('D9',38,(57,61,64,69)),('G7',43,(59,62,66,69)),('G7',43,(57,59,62,66)),('Hm',35,(57,62,64,66)),('Hm',35,(57,61,62,66)),('G9',43,(59,62,66,69)),('As',33,(59,62,64,67)),
    ('D9',38,(57,62,64,66)),('AC',37,(57,61,64,69)),('Hm',35,(57,62,64,66)),('Fm',42,(57,61,64,66)),('G7',43,(59,62,66,69)),('DF',42,(57,62,64,69)),('Em',40,(55,59,62,66)),('As',33,(57,59,62,64)),
    ('G7',43,(59,62,66,69)),('A6',45,(57,61,64,66)),('Fm',42,(57,61,64,69)),('Hm',35,(57,62,64,66)),('G7',43,(57,59,62,66)),('Em',40,(55,59,62,66)),('As',33,(57,62,64,67)),('As',33,(59,62,64,67)))
MEL={0:((0,74),(1.5,81),(2.5,78)),2:((2,78),(3,76)),4:((.5,74),(2,73)),6:((1,74),),8:((0,74),(1.5,81),(2.5,78),(3.5,81)),10:((1,78),(2.5,76)),12:((.5,74),(2,78)),14:((1.5,71),(3,74)),16:((0,78),(2,76)),18:((.5,73),(2.5,76)),20:((1,74),(3,71)),22:((1,74),(2.5,76))}   # Takt: (Schlag, Ton)
def musik(ziel):
    sr=32000; b=60/84; n=int(round(len(B4)*4*b*sr)); S=Spur(n,sr,True); eng=lambda s=.006: float(rng.normal(0,s))
    for i,(_,bs,ak) in enumerate(B4):
        t0=i*4*b; S.leg(flaeche([m for m in ak]+[bs+12 if bs<40 else bs],4*b+1.6,1.5,1.6,sr,1150),t0-.6,0,.62,.35)
        S.leg(bass(hz(bs if bs>=35 else bs+12),2.35*b,sr),t0+eng(),0,.50,.04); S.leg(bass(hz((bs if bs>=35 else bs+12)+(12 if i%4==3 else 0)),1.3*b,sr),t0+2.5*b+eng(),0,.33,.04)
        for s,g,l in ((0,1,2.6),(2.5,.62,1.7)):       # E-Piano: Akkord auf 1, leiser Nachschlag auf 3und
            for j,m in enumerate(ak): S.leg(epiano(hz(m),l*b,sr,.45*g),t0+s*b+j*.011+abs(eng(.008)),-.25+.16*j,.21*g*rng.uniform(.9,1.05),.3)
        mu=((0,0),(1,2),(1.5,1),(2,3),(3,2),(3.5,1)) if i%2==0 else ((.5,1),(1,3),(2,2),(2.5,0),(3.5,2))   # Gitarre: gebrochener Akkord, eine Oktave höher, gedämpft
        for s,j in mu: S.leg(gitarre(hz(ak[j]+12),1.6,sr,.15),t0+s*b+eng(),.42,.15*rng.uniform(.75,1.05),.4)
        for s,m in MEL.get(i,()): S.leg(marimba(hz(m),2.4,sr),t0+s*b+eng(),-.34,.13*rng.uniform(.9,1.05),.6)
        for s in range(8):                            # Besen: leises Rauschen, unbetont etwas kürzer
            t=np.arange(int(.12*sr))/sr; S.leg(bp(rng.standard_normal(len(t))*np.exp(-t*(34 if s%2 else 48))*np.minimum(1,t/.006),4200,11000,sr),t0+s*b/2+eng(.004),.22,(.020 if s in (2,6) else .010)*rng.uniform(.8,1.1),.2)
        t=np.arange(int(.22*sr))/sr
        for s in (0,2): S.leg(np.sin(2*np.pi*(52*t+22*(1-np.exp(-t*40))/40))*np.exp(-t*17)*np.minimum(1,t/.004),t0+s*b,0,.26 if s==0 else .16,.02)
    a=S.misch(2.2,3.0); F=np.fft.rfftfreq(n,1/sr); eq=1/(1+(28/np.maximum(F,1e-3))**4)*(1/(1+(F/9500)**4))**.5; a=np.stack([np.fft.irfft(np.fft.rfft(x)*eq,n) for x in a]); v=int(VOR*sr)
    schreib(np.concatenate([a[:,-v:],a,a[:,:v]],1),sr,ziel,96,.70,1.05); print('Musik: Länge',n/sr,'s, Schleife von',VOR,'bis',VOR+n/sr)
if __name__=='__main__':
    Z=sys.argv[1]; os.makedirs(Z,exist_ok=True)
    for a in ('klingel','gitarre','weite'): jingle(a,f'{Z}/jingle_{a}.mp3')
    musik(f'{Z}/musik.mp3')
