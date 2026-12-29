#!/usr/bin/env python3
"""0.455.0 Festgetretene Erde als Kachel 5 im Wegeatlas (texways/ways_atlas.jpg), selbst gerechnet, ohne Steine.
Vorher lag dort forest_ground_04 (Poly Haven), ein steiniger Weg: Erd- und Waldwege sahen dadurch aus wie Schotter.
Aufruf: python erdtextur.py [ausgabe.png]  (nur Kachel ansehen)   |   python erdtextur.py --atlas  (in den Atlas setzen, danach ktx/z/f_ways_atlas.ktx2 neu bauen)
Kachel 448 px = 2,7 m, nahtlos, dazu 32 px Rand ringsum (umlaufend), wie die übrigen Kacheln."""
import sys, os, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
N=448; K=2; M=N*K; R=np.random.default_rng(20261229)
def g(a,s): return gaussian_filter(a,s*K,mode='wrap')
def rausch(s):                                   # nahtloses weiches Rauschen, Streuung 1
    a=g(R.standard_normal((M,M)),s); return (a-a.mean())/a.std()
def zell(n,streu=1.0):                           # Zellen: Abstand zum nächsten und zweitnächsten Punkt (px), Nummer
    P=R.random((n,2))*M; Q=np.concatenate([P+np.array([dx*M,dy*M]) for dx in(-1,0,1) for dy in(-1,0,1)]); t=cKDTree(Q)
    y,x=np.mgrid[0:M,0:M].astype(np.float32); wx,wy=rausch(3)*2.2*K*streu,rausch(3)*2.2*K*streu
    d,i=t.query(np.stack([(x+wx).ravel(),(y+wy).ravel()],1),k=2,workers=-1); return d[:,0].reshape(M,M),d[:,1].reshape(M,M),(i[:,0]%n).reshape(M,M)
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# fest = festgetretene glatte Stellen, sonst krümelig
fest=st(-0.55,0.75,rausch(26)*0.75+rausch(9)*0.45)
hoehe=rausch(34)*0.25+rausch(12)*0.30+rausch(4)*0.20+rausch(1.6)*0.14
kruemel=np.zeros((M,M))
for n,h in((2600,1.5),(9000,1.25),(30000,0.9)):  # Krümel 5 bis 2 cm, 1 cm, 6 mm
    d1,d2,i=zell(n); r=R.random(n)[i]; rad=np.sqrt(M*M/n)*0.5; kruemel+=h*np.clip(1-(d1/(rad*(0.45+0.6*r)))**2,0,1)*(r>0.35)
hoehe+=kruemel*(0.22+0.78*(1-fest))*(0.75+0.35*rausch(7).clip(-1,1))
hoehe+=R.standard_normal((M,M))*0.08+rausch(0.55)*0.16
# feine Trockenrisse nur auf den glatten Stellen, immer wieder unterbrochen
d1,d2,i=zell(150,3.2); riss=np.clip(1-(d2-d1)/(1.5*K),0,1)*st(0.55,0.95,fest)*st(-0.2,0.6,rausch(14)); hoehe-=riss*0.75
# Licht: weich von oben links, Vertiefungen dunkler
gy,gx=np.gradient(hoehe); licht=np.clip(1+(-gx-gy)*0.40,0.45,1.65); ao=np.clip(1+(hoehe-g(hoehe,3.2))*0.26,0.5,1.4)
ton=1+rausch(40)*0.03+rausch(15)*0.045+rausch(5)*0.045+(fest-0.5)*0.12
v=licht*ao*ton*(1-0.35*riss)
farbe=np.stack([v*0.158,v*0.108,v*0.0655],-1)   # linear, Lehmbraun
m=rausch(20)[...,None]; farbe*=1+m*np.array([0.018,0.0,-0.025])
# kurze Nadeln, Halme, Würzelchen (umlaufend gezeichnet), heller oder dunkler als der Boden
def striche(n,l0,l1,b,f):
    im=Image.new('L',(3*M,3*M),0); d=ImageDraw.Draw(im)
    for _ in range(n):
        x,y=R.random(2)*M+M; w=R.random()*np.pi; l=(l0+(l1-l0)*R.random())*K; k=(R.random()-0.5)*0.5; a=int(110+145*R.random())
        p=[(x+np.cos(w+k*t)*l*t,y+np.sin(w+k*t)*l*t) for t in np.linspace(-0.5,0.5,6)]
        for dx in(-M,0,M):
            for dy in(-M,0,M):
                if -M<x+dx-M<2*M and -M<y+dy-M<2*M: d.line([(q[0]+dx,q[1]+dy) for q in p],fill=a,width=b)
    a=np.asarray(im,np.float32)[M:2*M,M:2*M]/255; s=np.roll(a,(K,K),(0,1)); return gaussian_filter(a,0.6,mode='wrap')[...,None],gaussian_filter(s,0.9,mode='wrap')[...,None],np.array(f)
for n,l0,l1,b,f in((520,3,7,2,(0.27,0.175,0.092)),(260,3,8,2,(0.062,0.042,0.028)),(26,14,34,3,(0.20,0.145,0.10))):
    a,s,f=striche(n,l0,l1,b,f); farbe=farbe*(1-0.35*s*(1-a)); farbe=farbe*(1-0.62*a)+f*0.62*a
# verkleinern, mittlere Helligkeit wie die alte Kachel (daraus rechnen auch Sand und Plattenfugen)
f=farbe.reshape(N,K,N,K,3).mean((1,3)); W=np.array([0.3,0.59,0.11]); lin=lambda s:np.where(s<=0.04045,s/12.92,((s+0.055)/1.055)**2.4); srgb=lambda l:np.where(l<=0.0031308,l*12.92,1.055*np.clip(l,0,1)**(1/2.4)-0.055)
D=os.path.dirname(os.path.abspath(__file__))+'/../texways/ways_atlas.jpg'; A=Image.open(D).convert('RGB'); alt=lin(np.asarray(A,np.float64)[512+32:1024-32,1024+32:1536-32]/255)
ziel=0.1133   # Helligkeit der alten Kachel
print('bisher hell %.4f farbe %s | neu %.4f'%((alt@W).mean(),alt.mean((0,1)).round(4),(f@W).mean())); m=(f@W).mean(); f=f*((f@W/m)[...,None])**0.45; f*=ziel/(f@W).mean(); print('neu farbe',f.mean((0,1)).round(4),'Streuung alt/neu %.3f %.3f'%((alt@W).std()/(alt@W).mean(),(f@W).std()/(f@W).mean()))
b=(srgb(f)*255+0.5).clip(0,255).astype(np.uint8); T=np.pad(b,((32,32),(32,32),(0,0)),mode='wrap')
if '--atlas' in sys.argv: a=np.asarray(A).copy(); a[512:1024,1024:1536]=T; Image.fromarray(a).save(D,quality=90,subsampling=0); print('Atlas geschrieben',os.path.getsize(D))
else: o=np.tile(b,(2,2,1)); Image.fromarray(o).save(sys.argv[1] if len(sys.argv)>1 else '/tmp/erde/kachel.png')
