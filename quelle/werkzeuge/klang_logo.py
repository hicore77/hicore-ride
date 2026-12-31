#!/usr/bin/env python3
"""0.579.1 Startklang (Jingle) und Menümusik, vollständig selbst komponiert und gerechnet (Heiko 31.12.2026 22:03: „was keine Lizenz braucht … vielleicht sogar von dir selber entwickelt“).
Keine fremden Aufnahmen, keine Klangbibliothek: jeder Ton entsteht hier aus Sinus, Rauschen und Filtern. 0.579.0 klang Heiko „zu weihnachtshaft“ (Marimba, Klingel, gezupft), darum seit 0.579.1 Ambient ohne Glocken und Zupfen.
  pip install numpy scipy ; python3 klang_logo.py ZIELORDNER nabe,weite      (braucht ffmpeg, je Klang wenige Sekunden)
  Jingles: nabe nabepur nabeton aufbruch antritt fahrtwind filz      Musik (72 s im Kreis): weite nebel puls schotter
Danach die gewählten Dateien als quelle/klang/jingle.mp3 und quelle/klang/musik.mp3 ablegen (build_gpu.py kopiert sie nach data/).
Nahtlos: Die Musik wird im Kreis gerechnet (Wolken im Spektrum und Hall laufen von selbst rund) und mit VOR Sekunden Überhang davor und danach gespeichert.
Das Spiel schleift zwischen VOR und VOR+Länge (KLA.L in src.html = 72); die Pause, die MP3 am Dateianfang einfügt, verschiebt nur beide Punkte und bleibt unhörbar."""
import sys, os, wave, subprocess, tempfile
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
VOR=0.5
hz=lambda m: 440*2**((m-69)/12)
def bp(x,lo,hi,sr,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=sr,output='sos'),x)
def tp(x,f,sr,o=2): return sosfilt(butter(o,f,'low',fs=sr,output='sos'),x)

class Spur:                                          # Stereospur, wahlweise im Kreis (Ausklang läuft am Anfang weiter)
    def __init__(s,n,sr,kreis=False): s.n=n; s.sr=sr; s.k=kreis; s.a=np.zeros((2,n)); s.h=np.zeros((2,n))
    def _rein(s,z,i,x):
        if not s.k: x=x[:max(0,s.n-i)]; z[i:i+len(x)]+=x; return
        i%=s.n
        while len(x): m=min(len(x),s.n-i); z[i:i+m]+=x[:m]; x=x[m:]; i=0
    def leg(s,x,t,pan=0.,g=1.,hall=.25):
        i=int(round(t*s.sr)); w=(pan+1)*np.pi/4; xs=x if isinstance(x,list) else [x*np.cos(w)*1.414,x*np.sin(w)*1.414]
        for c in (0,1): s._rein(s.a[c],i,xs[c]*g); s._rein(s.h[c],i,xs[c]*g*hall)
def schreib(a,sr,ziel,kb,pegel,trieb=1.2):
    a=np.tanh(a/np.abs(a).max()*trieb); a=a/np.abs(a).max()*pegel; w=tempfile.mktemp('.wav'); f=wave.open(w,'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(sr); f.writeframes((a.T*32767).astype('<i2').tobytes()); f.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-c:a','libmp3lame','-b:a',f'{kb}k','-map_metadata','-1',ziel],check=True); os.remove(w)


def rg(s): return np.random.default_rng(s)
def laut(ziel,soll,kb):                                # auf gleiche Lautheit bringen (ohne neu zu verzerren), Spitze höchstens 0,89
    m=float([z for z in subprocess.run(['ffmpeg','-hide_banner','-i',ziel,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[1].split('\n') if ' I:' in z][0].split()[1]); return 10**((soll-m)/20)
# ---------- weiche Klänge ----------
def wolke(f,n,sr,cent,amp,r):                         # ein Ton als schmale Wolke im Spektrum (viele leicht verstimmte Stimmen), läuft von selbst nahtlos im Kreis
    X=np.zeros(n//2+1,complex); df=sr/n
    for k,a in enumerate(amp,1):
        fk=f*k
        if fk>sr*.42 or a<=0: continue
        s=max(fk*(2**(cent/1200)-1),df*1.5); lo=int(max(1,(fk-4*s)/df)); hi=int(min(len(X)-1,(fk+4*s)/df)); q=np.arange(lo,hi+1)*df
        g=np.exp(-.5*((q-fk)/s)**2); g/=np.sqrt((g**2).sum()); X[lo:hi+1]+=a*g*np.exp(2j*np.pi*r.random(len(g)))
        c=int(round(fk/df)); X[c]+=.75*a*np.exp(2j*np.pi*r.random())      # ruhiger Kern, damit der Ton nie ganz wegtaucht
    return np.fft.irfft(X,n)*n/np.sqrt(2)
def kreisfenster(n,sr,t0,d,an,aus):                   # Lautstärke eines Akkords im Kreis, weich herein und heraus
    t=(np.arange(n)/sr-t0)%(n/sr); return np.where(t<d+aus,np.sin(np.clip(t/an,0,1)*np.pi/2)**2*np.where(t>d,np.cos(np.clip((t-d)/aus,0,1)*np.pi/2)**2,1),0)
def welle(n,sr,mal,ph,lo=0.,hi=1.): return lo+(hi-lo)*(.5-.5*np.cos(2*np.pi*(mal*np.arange(n)/n+ph)))
def saal(n,sr,r,lang=6.5,vor=.045):                   # großer, dunkler Raum: Höhen klingen schneller ab
    m=min(n,int(lang*1.15*sr)); t=np.arange(m)/sr; h=np.zeros(m); w=r.standard_normal(m)
    for lo,hi,rt,g in ((90,450,lang,1.),(450,1500,lang*.75,.75),(1500,4200,lang*.42,.32),(4200,9000,lang*.22,.10)): h+=g*bp(w,lo,min(hi,sr*.44),sr,1)*10**(-3*t/rt)
    h*=np.minimum(1,t/.05); h=np.concatenate([np.zeros(int(vor*sr)),h])[:n]; return h/np.sqrt((h**2).sum())
def hauch(f,d,sr,r,luft=.05):                         # geblasener, ferner Ton: langsamer Einsatz, spätes Vibrato, etwas Luft
    t=np.arange(int(d*sr))/sr; v=np.cumsum(1+.0028*np.sin(2*np.pi*4.4*t+r.random()*6)*np.clip((t-.6)/1.2,0,1))/sr
    x=np.sin(2*np.pi*f*v)+.20*np.sin(4*np.pi*f*v)+.07*np.sin(6*np.pi*f*v); x+=luft*8*bp(r.standard_normal(len(t)),f*.9,f*1.15,sr,1)
    h=np.sin(np.clip(t/.7,0,1)*np.pi/2)**2*np.cos(np.clip((t-.9)/(d-.9),0,1)*np.pi/2)**1.6; return x*h
def dumpf(f,d,sr,hell,ab):                            # gedämpfter Synthesizer-Ton, Klang schließt sich beim Ausklingen
    t=np.arange(int(d*sr))/sr; x=np.zeros(len(t))
    for k in range(1,12):
        if f*k>sr*.42: break
        x+=np.sin(2*np.pi*f*k*t+.3*k)/k**1.25*np.exp(-t*ab*(1+max(0,f*k-hell)/hell*1.6))/(1+(f*k/hell)**3)
    return x*np.minimum(1,t/.012)*np.clip((d-t)/.08,0,1)
def filz(f,d,sr,r):                                   # Filzklavier: weicher Hammer, wenig Obertöne
    t=np.arange(int(d*sr))/sr; x=np.zeros(len(t))
    for k in range(1,14):
        g=f*k*np.sqrt(1+.0003*k*k)
        if g>4200: break
        for dv in (-.25,.22): x+=.5*np.exp(-((k-1)*f/620)**.85)*np.sin(2*np.pi*(g+dv*k**.5)*t+r.random()*.4)*(.7*np.exp(-t*(1.6+.5*k+f/420))+.3*np.exp(-t*(.5+.2*k)))
    kl=bp(r.standard_normal(len(t))*np.exp(-t*70),90,520,sr,1); return (x+.35*kl)*np.minimum(1,t/.007)*np.clip((d-t)/.3,0,1)
def tief(f,d,sr,an=.03,ab=.8): t=np.arange(int(d*sr))/sr; return (np.sin(2*np.pi*f*t)+.30*np.sin(4*np.pi*f*t)*np.exp(-t*1.2)+.10*np.sin(6*np.pi*f*t)*np.exp(-t*2))*np.minimum(1,t/an)*np.exp(-t*ab)*np.clip((d-t)/.3,0,1)
def stoss(d,sr,f0=48,f1=80,ab=9): t=np.arange(int(d*sr))/sr; return np.sin(2*np.pi*(f0*t+(f1-f0)*(1-np.exp(-t*28))/28))*np.exp(-t*ab)*np.minimum(1,t/.006)
def nachhall(a,sr,lang,hall,r):                       # für Jingles: Hallspur (2,n) dazu
    m,s=saal(a.shape[1],sr,rg(r),lang,.02),saal(a.shape[1],sr,rg(r+1),lang,.02)
    for c in (0,1): a[c]+=.8*fftconvolve(hall[c],m+(.6 if c else -.6)*s)[:a.shape[1]]
    return a

def schotter(n,sr,r):                                 # Reifen rollt über feinen Schotter: viele winzige Steinchen, darunter dunkles Rollen; dazu zweimal ganz leise der Freilauf
    S=Spur(n,sr,True); T=n/sr; tempo=lambda t: .5-.5*np.cos(2*np.pi*(t/T*2+.08))             # zwei lange Wellen je Durchlauf: kommt, rollt, verklingt
    korn=[]
    for i in range(160):                              # Vorrat an Steinchen, klein und rund
        d=float(r.uniform(.006,.022)); q=np.arange(int(d*sr))/sr; f=float(np.exp(r.uniform(np.log(420),np.log(2600)))); x=np.sin(2*np.pi*f*q*(1-.25*q/d)+r.random()*6)*np.exp(-q*r.uniform(190,420))+.7*bp(r.standard_normal(len(q))*np.exp(-q*320),f*.6,min(f*2.2,9000),sr,1); korn.append(x*np.minimum(1,q/.0009)/f**.25*4)
    t=0.
    while t<T:
        u=float(tempo(t)); dicht=35+190*u; t+=float(r.exponential(1/dicht)); a=float(r.lognormal(-1.1,.75))*(.12+.88*u)
        S.leg(korn[int(r.integers(160))],t,float(np.clip(r.normal(0,.38),-1,1)),min(a,1.6),.12)
    tt=np.arange(n)/sr; u=tempo(tt)
    for c in (0,1):
        X=np.fft.rfft(r.standard_normal(n)); F=np.fft.rfftfreq(n,1/sr); roll=np.fft.irfft(X*np.exp(-((np.log2(np.maximum(F,1)/170))/.9)**2),n); roll/=np.sqrt((roll**2).mean())
        Y=np.fft.rfft(r.standard_normal(n)); hol=np.fft.irfft(Y*np.exp(-(F/3.2)**2)*(F>.2),n); hol/=np.sqrt((hol**2).mean()); S.a[c]+=roll*.11*(.15+.85*u)*(1+.35*np.clip(hol,-2,2))
    for t0,d in ((33.2,3.4),(69.6,3.0)):              # Freilauf: Füße still, es tickt weich und wird langsamer
        t=0.; k=0
        while t<d:
            q=np.arange(int(.03*sr))/sr; x=sum(a*np.sin(2*np.pi*f*q+r.random()*6)*np.exp(-q*ab) for f,a,ab in ((1250,.8,330),(2100,1,420),(3100,.35,600))); S.leg(x*np.minimum(1,q/.0008),t0+t,.15,.42*np.sin(np.pi*t/d)**.8*(1 if k%2 else .8),.45); t+=.055+.045*(t/d)**1.5; k+=1
    return S
# ---------- Ambient, 72 s im Kreis, sechs Akkorde zu 12 s ----------
AMB={'weite':dict(ak=((38,45,50,52,57,64),(35,47,50,54,57,64),(43,50,54,57,59,66),(38,45,52,54,57,62),(40,47,50,54,57,62),(33,45,50,52,59,62)),dunkel=1.0,luft=.9),   # offen und warm: Dsus2, Hm11, Gmaj9, D6/9, Em9, Asus
     'nebel':dict(ak=((38,45,53,57,60,64),(34,46,50,53,57,60),(43,50,53,58,60,65),(38,45,50,52,57,60),(41,48,52,55,57,60),(36,43,50,52,55,62)),dunkel=.72,luft=1.3),    # dunkler, Moll: Dm9, Bmaj9, Gm9, Dm11, Fmaj9, Csus
     'schotter':dict(ak=((38,45,50,52,57,64),(35,47,50,54,57,64),(43,50,54,57,59,66),(38,45,52,54,57,62),(40,47,50,54,57,62),(33,45,50,52,59,62)),dunkel=.85,luft=.8),
     'puls':dict(ak=((38,45,50,52,57,64),(38,45,50,54,59,64),(43,50,54,57,62,64),(43,50,55,57,62,66),(35,47,50,54,57,64),(33,45,50,52,57,64)),dunkel=.9,luft=.5)}
RUF={'weite':((5.5,69),(14.5,66),(20.,64),(29.5,62),(41.,69),(46.5,64),(55.,66),(65.5,64)),'nebel':((7.,64),(18.5,62),(31.,65),(43.5,60),(54.,64),(66.,62)),'schotter':((5.5,69),(20.,64),(41.,69),(55.,66)),'puls':((9.,69),(27.,66),(45.,62),(62.,64))}
def ambient(art,ziel,kb=96):
    sr=32000; T=72.; n=int(T*sr); P=AMB[art]; r=rg({'weite':5,'nebel':6,'puls':7,'schotter':5}[art]); L=np.zeros((2,n)); H=np.zeros((2,n)); D=12.
    for i,ak in enumerate(P['ak']):
        w=kreisfenster(n,sr,i*D-2.5,D,5.2,6.)
        for j,m in enumerate(ak):
            f=hz(m); g=(.50,.72,.88,.95,.88,.62)[j]; v=welle(n,sr,3+(i+j)%4,r.random(),.55,1.)
            oe=wolke(f,n,sr,13,(0,0,.20,.15,.11,.08,.055,.04,.03,.02),r)*P['dunkel']*welle(n,sr,2+(i*2+j)%3,r.random(),.12,1.); mi=wolke(f,n,sr,9,(1,.42,.16),r)+oe; se=wolke(f,n,sr,11,(1,.42,.30,.12,.08,.05),r)*(.65 if f>140 else .2)
            for c in (0,1):
                x=(mi+(se if c else -se))*w*v*g; q=(.82,1.) if (j%2)==c else (1.,.82); L[c]+=x*q[0]; H[c]+=x*.55
        for j,m in enumerate(ak[3:]):                 # Schimmer: obere Töne noch einmal eine Oktave höher, reine weiche Wolken, einzeln an- und abschwellend
            v=welle(n,sr,5+(i+j)%4,r.random(),0,1.)**1.5*w*(.62,.50,.30)[j]*(P['dunkel']+.1); mi=wolke(2*hz(m),n,sr,7,(1,.10),r); se=.8*wolke(2*hz(m),n,sr,9,(1,.10),r)
            for c in (0,1): x=(mi+(se if c else -se))*v; L[c]+=x*.7; H[c]+=x*.8
        b=wolke(hz(ak[0] if ak[0]<41 else ak[0]-12),n,sr,3,(1,.22),r)*w*.46      # Grund, mittig
        for c in (0,1): L[c]+=b
    ref=np.sqrt((L**2).mean())
    S=Spur(n,sr,True)
    for k,(t,m) in enumerate(RUF[art]): S.leg(hauch(hz(m),5.5,sr,r),t,(-.4,.35,-.15,.45)[k%4],ref*(.34 if art!='nebel' else .28),1.5)
    if art=='puls':
        b=60/80; mu=(0,1,2,4,1,3,2,1)                 # Achtel, ruhig wandernd, schwillt an und ab
        for k in range(int(T/(b/2))):
            ak=P['ak'][int(k*b/2//D)%6]; m=ak[mu[k%8]]; m=m if m>=45 else m+12; an=.30+.70*(.5-.5*np.cos(2*np.pi*(k*b/2/36)))
            S.leg(dumpf(hz(m),.9,sr,520+420*an,5.5),k*b/2+float(r.normal(0,.004)),(-.45,.3,-.15,.45)[k%4],ref*.62*an*(1 if k%4==0 else .72)*r.uniform(.9,1.05),.8)
        for c in (0,1): e=sum(np.roll(S.a[c^(q%2)],int(q*.75*b*sr))*.42**q for q in (1,2,3)); S.a[c]=S.a[c]+e; S.h[c]=S.h[c]+.5*e
    G=schotter(n,sr,rg(31)) if art=='schotter' else None
    if G: gg=ref*.30/np.sqrt((G.a**2).mean())
    for c in (0,1):
        X=np.fft.rfft(r.standard_normal(n)); F=np.fft.rfftfreq(n,1/sr); X*=1/np.maximum(F,60)**.9*(1/(1+(F/900)**4))*(F>90); w=np.fft.irfft(X,n); w/=np.sqrt((w**2).mean())    # Luft: ferner Wind, kommt und geht
        L[c]+=w*ref*.085*P['luft']*welle(n,sr,4,.13+.2*c,.15,1.)*welle(n,sr,7,.4+.1*c,.5,1.)
        L[c]+=S.a[c]; H[c]+=S.h[c]
    hm,hs=saal(n,sr,r),saal(n,sr,r)
    for c in (0,1): L[c]=L[c]*.8+np.fft.irfft(np.fft.rfft(H[c])*np.fft.rfft(hm+(.6 if c else -.6)*hs,n),n)*.72
    if G: L+=np.stack([G.a[c]+np.fft.irfft(np.fft.rfft(G.h[c])*np.fft.rfft(saal(n,sr,rg(40+c),2.),n),n) for c in (0,1)])*gg
    F=np.fft.rfftfreq(n,1/sr); eq=(1/(1+(34/np.maximum(F,1e-3))**6))**.5*(1/(1+(F/(5200*P['dunkel']))**4))**.5*(1+.0*F); L=np.stack([np.fft.irfft(np.fft.rfft(x)*eq,n) for x in L])
    v=int(VOR*sr); schreib(np.concatenate([L[:,-v:],L,L[:,:v]],1),sr,ziel,kb,.60,.5); schreib(np.concatenate([L[:,-v:],L,L[:,:v]],1),sr,ziel,kb,min(.89,.60*laut(ziel,-16,kb)),.5); return n/sr

# ---------- Jingles ----------
def akkord(sr,d,ms,an,aus,hell,seed,auf=0.):          # weiche Wolkenfläche; auf>0: Klang öffnet sich über auf Sekunden
    r=rg(seed); n=int(d*sr); t=np.arange(n)/sr; h=np.sin(np.clip(t/an,0,1)*np.pi/2)**2*np.cos(np.clip((t-(d-aus))/aus,0,1)*np.pi/2)**2; o=np.zeros((2,n)); of=np.clip(t/auf,0,1)**1.6 if auf else 1
    for m in ms:
        f=hz(m); mi=wolke(f,n,sr,8,(1,.45,.2),r)+hell*of*wolke(f,n,sr,12,(0,0,.22,.2,.16,.13,.10,.08,.06,.05,.04,.03),r); se=(wolke(f,n,sr,10,(1,.45,.2),r)+hell*of*wolke(f,n,sr,12,(0,0,.22,.2,.16,.13,.10,.08),r))*(.65 if f>140 else .15); o[0]+=mi-se; o[1]+=mi+se
    return [x*h/np.sqrt(len(ms))/1.6 for x in o]
def nabe(sr,d,takt,r,zitter=.02):                     # Freilauf: Sperrklinken rasten ein, Nabenkörper und Laufrad klingen mit; takt(u)=Rasten je Sekunde
    n=int(d*sr); u=np.arange(n)/n; ph=np.cumsum(np.broadcast_to(takt(u),n))/sr; k=np.flatnonzero(np.diff(np.floor(ph))>0); imp=np.zeros(n)
    kl=(1.,.72,.88,.64)                               # vier Klinken, jede etwas anders
    for j,i in enumerate(k): i=int(np.clip(i+r.normal(0,zitter)*sr/max(20,float(np.broadcast_to(takt(u),n)[i])),0,n-1)); imp[i]+=kl[j%4]*r.uniform(.85,1.1)
    q=np.arange(int(.06*sr))/sr; ir=sum(a*np.sin(2*np.pi*f*q+p)*np.exp(-q*ab) for f,a,ab,p in ((410,.30,75,.2),(790,.34,110,1.),(1480,.42,190,.4),(2350,1.,260,0.),(3420,.75,330,.8),(4900,.40,430,1.7),(6700,.18,560,.5))); ir*=np.minimum(1,q/.00025)
    x=fftconvolve(imp,ir)[:n]; g=np.broadcast_to(takt(u),n); x*=(np.maximum(g,18)/18)**-.22; t=np.arange(n)/sr; return x*np.minimum(1,t/.12)*np.minimum(1,(d-t)/.004)*.9
def seit(x,sr,p0,p1): p=np.linspace(p0,p1,len(x)); return [x*np.sqrt((1-p)/2)*1.2,x*np.sqrt((1+p)/2)*1.2]     # zieht langsam von links nach rechts
def greif(S,sr,E,r,g=1.):                             # Klinken greifen, Kraft kommt an: trockener Klack und dumpfer Stoß
    q=np.arange(int(.09*sr))/sr; S.leg(sum(a*np.sin(2*np.pi*f*q)*np.exp(-q*ab) for f,a,ab in ((320,.9,60),(910,.8,95),(1900,.5,190)))*np.minimum(1,q/.0006),E,0,.55*g,.25); S.leg(stoss(.6,sr,46,95,9),E,0,.95*g,.10)
def neuer(art,ziel):
    sr=44100; T=dict(nabe=4.4,nabepur=3.4,nabeton=4.0,aufbruch=4.4,antritt=3.8,fahrtwind=4.4,filz=4.2)[art]; r=rg(11); S=Spur(int(T*sr),sr); lang=3.2
    if art=='nabe':                                   # satter Freilauf läuft aus, die Kette greift, drei runde Töne steigen auf
        E=1.55; x=nabe(sr,E-.03,lambda u:150*(1-u)**1.5+13,r); S.leg(seit(x,sr,-.6,.35),.02,0,1.9,.10)
        greif(S,sr,E,r); S.leg(tief(hz(38),2.6,sr,.02,1.0),E,0,.55,.05); S.leg(akkord(sr,2.7,(50,57,62,64,69),.5,2.0,1.2,3),E-.05,0,.30,.5)
        for m,q,p,g in ((57,0,-.25,.8),(62,.22,.05,.95),(69,.44,.25,.8)): S.leg(dumpf(hz(m),1.8,sr,1500,2.2),E+q,p,g,.5)
    if art=='nabepur':                                # nur die Nabe: Rad dreht frei, wird langsamer, letzte Rasten, Tritt
        E=2.05; x=nabe(sr,E-.05,lambda u:190*(1-u)**1.7+9,r); S.leg(seit(x,sr,-.7,.5),.02,0,1.7,.14); greif(S,sr,E,r,.9); S.leg(tief(hz(38),1.3,sr,.012,2.4),E,0,.5,.1); S.leg(akkord(sr,1.4,(50,57,62),.05,1.3,.8,3),E,0,.22,.5); lang=2.
    if art=='nabeton':                                # das Rattern wird schneller, bis es selbst zum Ton wird: D, A, D
        E=1.35; f=lambda u:np.where(u<.62,16+(hz(50)-16)*np.clip(u/.62,0,1)**2.2,np.where(u<.82,hz(50),hz(57))); x=nabe(sr,E,f,r,.004); S.leg(seit(x,sr,-.4,.2),.02,0,1.6,.12)
        y=nabe(sr,1.7,lambda u:hz(62)*np.ones_like(u),r,.002)*np.exp(-np.arange(int(1.7*sr))/sr*2.6); S.leg(tp(y,3800,sr),E+.02,.05,.85,.35)
        greif(S,sr,E+.02,r,.8); S.leg(tief(hz(38),2.6,sr,.02,1.0),E+.02,0,.6,.05); S.leg(akkord(sr,2.7,(50,57,62,64,69),.25,2.2,1.3,3),E,0,.42,.5); S.leg(dumpf(hz(62),1.8,sr,1500,2.0),E+.02,0,.7,.5)
    if art=='aufbruch':                               # weiter Klang öffnet sich, drei Hornrufe in Quinten
        S.leg(akkord(sr,4.3,(38,50,57,62),1.3,2.4,1.5,4,1.3),0,0,.34,.4)
        for m,t,p,d in ((50,.25,-.2,1.2),(57,.70,.1,1.2),(64,1.15,.0,2.6)):
            q=np.arange(int(d*sr))/sr; sw=np.clip(q/.16,0,1); x=sum(np.sin(2*np.pi*hz(m)*(1+dv)*k*q)/k**1.15*np.clip(sw*1.5-(k-1)*.09,0,1)*np.exp(-q*.35*k**.6) for k in range(1,11) for dv in (-.0016,.0014)); S.leg(tp(x,2300,sr)*np.minimum(1,q/.07)*np.cos(np.clip((q-d*.35)/(d*.65),0,1)*np.pi/2)**1.4,t,p,(.30,.36,.44)[(50,57,64).index(m)],.5)
        S.leg(stoss(1.2,sr,37,62,3.6),1.15,0,1.0,.15); S.leg(tief(hz(38),2.8,sr,.05,.9),1.15,0,.5,.05); lang=3.4
    if art=='antritt':                                # vier Tritte, jeder kräftiger, dann rollt es
        b=.30
        for k,(m,g) in enumerate(((38,.70),(38,.80),(38,.90),(38,1.))):
            S.leg(dumpf(hz(m),.42,sr,240+230*k,7),.05+k*b,0,1.25*g,.10); S.leg(dumpf(hz(m+12+(7 if k%2 else 0)),.40,sr,420+420*k,9),.05+k*b,(-.35,.35)[k%2],.85*g,.3); S.leg(stoss(.35,sr,50,105,14),.05+k*b,0,1.0*g,.05)
            q=np.arange(int(.09*sr))/sr; S.leg(bp(r.standard_normal(len(q))*np.exp(-q*55)*np.minimum(1,q/.003),2500,8500,sr),.05+k*b+b/2,(.3,-.3)[k%2],.22*g,.2)
        E=.05+4*b; S.leg(stoss(.8,sr,44,100,6),E,0,1.15,.12); S.leg(tief(hz(38),2.3,sr,.015,.9),E,0,.8,.05); S.leg(akkord(sr,2.5,(50,57,62,64,69),.06,2.2,1.5,5),E,0,.42,.5)
        for i,m in enumerate((62,64,69)): S.leg(dumpf(hz(m),1.6,sr,1500,2.6),E+i*.012,(-.3,0,.3)[i],.62,.5)
    if art=='fahrtwind':                              # ein Windstoß zieht vorbei, dahinter öffnet sich die Landschaft
        n=int(2.3*sr); t=np.arange(n)/sr; x=r.standard_normal(n); u=np.exp(-((t-.95)/.36)**2); o=np.zeros(n)
        for f in (260,420,680,1100,1800,2900): c0=np.log2(f/300); o+=bp(x,f*.75,f*1.35,sr,1)*np.exp(-.5*((c0-3.2*u)/.85)**2)/f**.12
        p=np.clip((t-.95)/.5,-1,1); h=np.exp(-((t-.95)/np.where(t<.95,.42,.55))**2); S.leg([o*h*np.sqrt((1-p*.85)/2),o*h*np.sqrt((1+p*.85)/2)],0,0,2.6,.25)
        S.leg(akkord(sr,3.6,(38,50,57,62,64,69),.9,2.3,1.3,7,.9),.62,0,.42,.5); S.leg(stoss(1.,sr,38,60,4),1.02,0,.75,.1)
        for m,t,p in ((57,1.10,-.25),(64,1.42,.25)): S.leg(hauch(hz(m),2.6,sr,r,.04),t,p,.55,.7)
        lang=3.4
    if art=='filz':                                   # drei leise Klaviertöne, dicht am Ohr
        for m,t,p,g in ((38,.05,-.1,.55),(57,.05,-.2,.62),(62,.45,-.05,.74),(64,.85,.1,.86),(69,1.30,.2,.95),(50,1.30,-.15,.55),(57,1.32,-.05,.40)): S.leg(filz(hz(m),3.,sr,r),t+float(abs(r.normal(0,.006))),p,.62*g,.38)
        S.leg(akkord(sr,3.3,(50,57,64),1.4,1.9,.3,8),.4,0,.07,.5); lang=2.8
    a=nachhall(S.a.copy(),sr,lang,S.h*.8,21); t=np.arange(S.n)/sr; a=np.stack([sosfilt(butter(2,32,'high',fs=sr,output='sos'),x) for x in a])
    a=a*np.clip((T-t)/.9,0,1)**1.5; schreib(a,sr,ziel,128,.60,.9); schreib(a,sr,ziel,128,min(.89,.60*laut(ziel,-15,128)),.9)
if __name__=='__main__':
    Z=sys.argv[1]; os.makedirs(Z,exist_ok=True)
    for a in sys.argv[2].split(','): (ambient if a in AMB else neuer)(a,f'{Z}/{a}.mp3'); print(a)
