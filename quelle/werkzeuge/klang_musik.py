"""Menümusik ab 0.580.2: „The Pattern (loop)“ von Sondre Drakensson, Freesound 529291, CC0 (Heiko 31.12.2026 23:17: „K ist super … wenn es in der Schleife besser laufen könnte, weil der Schluss ist ein bisschen anders“).
97 Schläge je Minute, sechs Abschnitte zu 16 Schlägen (je 9,897 s). Im Original setzt 2,7 s vor Schluss das Schlagzeug aus und ein Rauschen steigt an, danach beginnt das Stück ohne die ausklingenden Flächen von vorn. Hier:
  1. Der Schluss von Abschnitt 6 kommt aus Abschnitt 4 oder 5 (gleiche Stelle im Takt, Schlagzeug läuft durch).
  2. Der Anfang kommt aus Abschnitt 2, dort klingen die Flächen schon.
  3. Vom Schluss in den Anfang wird über den Takt hinweg geblendet: erst spielt weiter, was auf das Ende wirklich folgt.
Alle Blenden liegen auf dem Schlagraster und gleichen den Pegel nach gemessener Ähnlichkeit aus. Ausgabe mit 0,5 s Überhang vorn und hinten, `KLA.A` = 0,4, `KLA.L` = 59,3814 (6 mal 16 Schläge).
  python3 klang_musik.py AUFNAHME.mp3 ZIEL.mp3      (Aufnahme: https://freesound.org/s/529291/)
"""
import sys, subprocess, numpy as np
SR=44100; P=60/97*16*SR; N=int(round(6*P))
def lade(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float).reshape(-1,2).T
def lautheit(p): return float([z for z in subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[1].split('\n') if ' I:' in z][0].split()[1])
def blende(x,y,von,bis):                              # x bis „von“, y ab „bis“ (Abtastwerte); Summe der Leistung bleibt gleich, auch wenn beide sich ähneln
    n=bis-von; r=float((x[:,von:bis]*y[:,von:bis]).sum()/np.sqrt((x[:,von:bis]**2).sum()*(y[:,von:bis]**2).sum())); w=np.sin(np.linspace(0,np.pi/2,n))**2; k=1/np.sqrt(w**2+(1-w)**2+2*max(0,r)*w*(1-w)); o=y.copy(); o[:,:von]=x[:,:von]; o[:,von:bis]=(x[:,von:bis]*(1-w)+y[:,von:bis]*w)*k; print('  Blende',round(von/SR,2),'bis',round(bis/SR,2),'s, Ähnlichkeit',round(r,2)); return o
def bau(quelle,ziel,schluss=5):
    a=lade(quelle); a=np.pad(a,((0,0),(0,max(0,N+SR-a.shape[1])))); s=lambda t:int(round(t*SR)); hol=lambda ab,n: a[:,int(round(ab)):int(round(ab))+n]
    st=lambda ph,n: hol((ph-1)*P,n)                   # ab Beginn von Abschnitt ph
    n1=int(round(P)); vorn=blende(st(2,n1),st(1,n1),s(4.95),s(7.42))                                  # Abschnitt 1 mit dem Anfang von 2
    ganz=np.concatenate([vorn,a[:,n1:N]],1); e=int(round(5*P)); hint=blende(st(6,N-e),st(schluss,N-e),s(6.0),s(7.1)); ganz[:,e:]=hint        # Schluss von 6 aus 4 oder 5
    m=s(1.237); weiter=st(schluss+1,m); ganz[:,:m]=blende(weiter,ganz[:,:m],s(.02),m)                    # über die Naht: erst die echte Fortsetzung
    v=s(.5); x=np.concatenate([ganz[:,-v:],ganz,ganz[:,:v]],1)
    def schreib(g): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-map_metadata','-1','-ar','32000','-b:a','128k',ziel],input=(x*g).T.astype(np.float32).tobytes(),check=True)
    schreib(.7); g=.7*10**((-17-lautheit(ziel))/20); g=min(g,.89/np.abs(x).max()); schreib(g); print('Länge',x.shape[1]/SR,'Schleife',N/SR,'LUFS',lautheit(ziel),'Spitze',round(float(np.abs(x).max()*g),2))
if __name__=='__main__': bau(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 5)
