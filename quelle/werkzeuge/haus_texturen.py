#!/usr/bin/env python3
"""0.304.0 Oberflächenbilder der Villen (Sonneninsel): Putz, Biberschwanz, Schiefer, Naturstein, Klinker.
Alles selbst gerechnet (numpy, keine Fremdbilder), nahtlos kachelnd, je 512x512 RGBA:
  R,G = Neigung der Oberfläche (Normalenkarte x,y; y nach oben), B = Helligkeit (0,5 = unverändert), A = Höhe/Fugen (0 = tief).
Aufruf: python3 haus_texturen.py [Zielordner]   -> hx_s0.png … hx_s4.png (danach werkzeuge/ktx/ktx_haus.mjs für die komprimierte Fassung) und quelle/haustex/hx_flaechen.webp
Kachelgrößen in m stehen in src.html (HXSZ) und müssen dazu passen."""
import numpy as np, sys, os
from PIL import Image
N=512
OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/haustex"
os.makedirs(OUT,exist_ok=True)
fx=np.fft.fftfreq(N)*N; FX,FY=np.meshgrid(fx,fx); FR=np.hypot(FX,FY)
def band(seed,lo,hi,ax=1.0,ay=1.0):
    """nahtloses Rauschen, Wellenzahlen lo..hi je Kachel, optional gestreckt; Mittel 0, Streuung 1"""
    w=np.random.default_rng(seed).standard_normal((N,N)); r=np.hypot(FX*ax,FY*ay)
    f=np.exp(-(r/hi)**2)*(1-np.exp(-(r/lo)**2)); a=np.real(np.fft.ifft2(np.fft.fft2(w)*f)); return (a-a.mean())/a.std()
def blur(a,s): return np.real(np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi*FR/N*s)**2)))
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def save(n,h_m,size,alb,hv,k=1.0):
    """h_m Höhe in m, size=(Breite,Höhe) der Kachel in m, k = Überhöhung"""
    dx=(np.roll(h_m,-1,1)-np.roll(h_m,1,1))/(2*size[0]/N)*k; dy=(np.roll(h_m,-1,0)-np.roll(h_m,1,0))/(2*size[1]/N)*k   # Zeile 0 = unten (v wächst nach oben)
    l=1/np.sqrt(dx*dx+dy*dy+1); im=np.stack([-dx*l*.5+.5,-dy*l*.5+.5,np.clip(alb,0,1),np.clip(hv,0,1)],-1)
    Image.fromarray((im*255+.5).astype(np.uint8),'RGBA').save(os.path.join(OUT,f'hx_s{n}.png')); print(n,'Neigung',round(float(np.hypot(dx,dy).mean()),3),'Helligkeit',round(float(alb.mean()),3),round(float(alb.std()),3))
yy,xx=np.mgrid[0:N,0:N].astype(float)

# 0 Putz (2,4 m): Kellenwurf/Kratzputz: Körner 1–4 cm, Kellenzüge, großflächige Unebenheit, Haarrisse, ausgebrochene Stellen
g1=band(1,30,75); g2=band(2,80,190); g3=band(3,14,34); un=band(4,1.2,5); zug=band(5,10,60,0.35,1.5)
korn=np.maximum(0,g1+0.35*g3)**1.25*0.9+np.abs(g2)*0.32          # aufgeworfene Körner, dazwischen glatte Haut
h=korn*0.0021+zug*0.0010+un*0.0046+g3*0.0010
riss=np.abs(blur(band(6,2,9),1.2)); rm=np.exp(-(riss/0.020)**2)*sst(0.75,1.5,band(7,1.2,4))
aus=sst(1.95,2.25,band(8,3,10)+0.25*band(9,14,40))                                   # einzelne abgeplatzte Stellen
h=h-rm*0.0035-aus*0.005
alb=0.53+0.006*un-0.105*np.exp(-np.maximum(0,korn)*2.2)+0.022*g3+0.020*g2+0.008*band(10,2,14)-0.15*rm-0.06*aus   # kaum großflächige Flecken: aus der Ferne sähe das gemalt aus
kn=sst(-0.6,1.6,korn)
save(0,h,(2.4,2.4),alb,0.25+0.75*kn-0.5*rm-0.3*aus,1.0)

# 1 Biberschwanz (1,44 x 1,28 m): 8 x 8 Ziegel in Doppeldeckung, Segmentschnitt, jeder Ziegel eigener Ton, leicht verkantet
def ziegel(seed,cols,rows,tw,th,arch,edge,step,wob,slate=False):
    r=np.random.default_rng(seed); W=cols*tw; Ht=rows*th; X=(xx+.5)/N*W; Y=(yy+.5)/N*Ht; h=np.zeros((N,N)); idx=np.zeros((N,N),int); gap=np.zeros((N,N)); low=np.zeros((N,N))
    X=X+blur(band(seed+50,3,20),1)*wob
    best=np.full((N,N),-1e9)
    for off in (1,0,-1):                                  # überlappende Reihen: die obere Reihe liegt auf der unteren
        ro=np.floor(Y/th)+off; sh=(np.mod(ro,2))*0.5
        if slate: sh=sh+0.16*np.sin(ro*2.4)
        cu=X/tw+sh; co=np.floor(cu); fxu=(cu-co-.5)*tw       # Lage quer im Ziegel
        rr=np.mod(ro,rows).astype(int); cc=np.mod(co,cols).astype(int); id_=rr*cols+cc
        jy=(r_j(seed,id_)-.5)*0.008
        yb=ro*th+arch*(1-np.sqrt(np.clip(1-(2*fxu/tw)**2,0,1)))*1.0+jy                # Unterkante (Segmentbogen)
        ins=Y>=yb
        pr=np.where(ins,ro,-1e9); up=pr>best                                         # obere Reihe (größeres ro) überdeckt die untere
        d=Y-yb; hh=0.001+step*np.clip(1-d/(th*2.0),0,1)                               # Ziegel fällt von der Unterkante nach oben ab
        e=np.minimum(tw/2-np.abs(fxu),1); gp=np.exp(-(e/edge)**2)
        t=r_j(seed+7,id_)-.5; hh=hh+t*0.05*fxu+gp*-0.004
        h=np.where(up,hh,h); idx=np.where(up,id_,idx); gap=np.where(up,gp,gap); low=np.where(up,np.exp(-(d/0.012)),low); best=np.where(up,pr,best)
    return h,idx,gap,low,(W,Ht)
def r_j(seed,idx): t=np.random.default_rng(seed+900).random(4096); return t[idx%4096]
h,idx,gap,low,sz=ziegel(11,8,8,0.18,0.16,0.052,0.0035,0.014,0.0012)
ton=(r_j(21,idx)-.5); dk=(r_j(22,idx)>0.86)*0.09
moos=sst(0.9,1.9,band(23,3,16)+0.5*band(24,20,70))
schat=np.roll(low,-3,0)                                                              # Schattenfuge direkt unter der Kante
kante=np.maximum(0,np.roll(h,-4,0)-h); kante=np.clip(kante/0.011,0,1)
alb=0.5+ton*0.20-dk+0.022*band(25,30,120)+0.02*band(26,3,14)-0.20*gap-0.30*kante-0.05*moos+0.05*low
save(1,blur(h,0.8)+0.0004*band(27,40,150),sz,blur(alb,0.6),np.clip(1-kante-0.6*gap,0,1)*(1-0.45*moos),0.85)

# 2 Schiefer (1,44 x 1,28 m): 7 x 8 Platten, unregelmäßig, jede Platte eigener Glanz/Ton, spaltrau
h,idx,gap,low,sz=ziegel(31,8,8,0.18,0.16,0.016,0.0026,0.0075,0.0035,True)
ton=(r_j(41,idx)-.5); spalt=band(42,12,60,0.5,1.4)
kante=np.clip(np.maximum(0,np.roll(h,-3,0)-h)/0.006,0,1)
alb=0.5+ton*0.26+0.028*spalt+0.02*band(43,2,9)-0.17*gap-0.27*kante+0.06*low
save(2,blur(h,0.7)+0.0008*spalt,sz,blur(alb,0.5),np.clip(1-kante-0.6*gap,0,1),1.0)

# 3 Naturstein (2,4 x 1,6 m): lagerhaftes Quadermauerwerk aus Sandstein, bossiert, Mörtelfugen
def mauer(seed,W,H,rowsH,wmin,wmax,fuge):
    r=np.random.default_rng(seed); X=(xx+.5)/N*W; Y=(yy+.5)/N*H; X=X+band(seed+1,3,18)*0.004; Y=Y+band(seed+2,3,18)*0.003
    rowsH=np.array(rowsH)/sum(rowsH)*H; y0=np.concatenate([[0],np.cumsum(rowsH)]); d=np.zeros((N,N)); idx=np.zeros((N,N),int); U=np.zeros((N,N)); V=np.zeros((N,N)); k=0
    Yp=np.mod(Y,H)
    for i in range(len(rowsH)):
        ws=[]
        while sum(ws)<W: ws.append(r.uniform(wmin,wmax))
        ws=np.array(ws)/sum(ws)*W; o=r.uniform(0,W); x0=np.concatenate([[0],np.cumsum(ws)]); Xp=np.mod(X-o,W)
        for j in range(len(ws)):
            m=(Yp>=y0[i])&(Yp<y0[i+1])&(Xp>=x0[j])&(Xp<x0[j+1]); a=np.minimum(Xp-x0[j],x0[j+1]-Xp); b=np.minimum(Yp-y0[i],y0[i+1]-Yp)
            q=np.minimum(a,b)-0.25*np.exp(-(np.hypot(a,b)/0.03)**2)*0.03
            d=np.where(m,q,d); idx=np.where(m,k,idx); k+=1
    return d,idx,sst(fuge*0.55,fuge*1.5,d)
d,idx,st=mauer(51,2.4,1.6,[0.30,0.26,0.24,0.29,0.24,0.27],0.30,0.72,0.011)
ton=(r_j(61,idx)-.5); boss=band(62,5,26)*0.6+band(63,24,90)*0.4
h=st*(0.012*sst(0,0.07,d)+0.0042*boss)+(1-st)*0.0008*band(64,40,140)
alb=0.5+st*(ton*0.22+0.03*boss+0.035*band(65,3,14))+(1-st)*0.03-0.13*np.exp(-((d-0.012)/0.008)**2)
save(3,h,(2.4,1.6),alb,0.15+0.85*st,0.8)

# 4 Klinker (1,0 x 0,924 m): Läuferverband 25 x 7,7 cm, 12 Lagen
W,H=1.0,0.924; X=(xx+.5)/N*W+band(71,8,30)*0.0007; Y=(yy+.5)/N*H+band(72,8,30)*0.0006; ro=np.floor(Y/0.077); cu=X/0.25+np.mod(ro,2)*0.5; co=np.floor(cu)
a=(0.5-np.abs(cu-co-.5))*0.25; b=(0.5-np.abs(Y/0.077-ro-.5))*0.077; d=np.minimum(a,b); idx=(np.mod(ro,12)*4+np.mod(co,4)).astype(int); st=sst(0.0035,0.0075,d)
ton=r_j(81,idx)-.5; h=st*0.005+0.0006*band(82,40,160); alb=np.where(st>0.5,0.5+ton*0.30-(r_j(83,idx)>0.85)*0.12+0.03*band(84,30,120),0.66+0.03*band(85,20,90))
save(4,h,(W,H),alb*st+(1-st)*0.68-0.05*np.exp(-((d-0.004)/0.003)**2),0.1+0.9*st,0.9)

# Rückfall ohne KTX2: alle fünf Flächen untereinander in ein WebP, links Farbe (Normale xy, Helligkeit), rechts Höhe als Grau -> quelle/haustex/hx_flaechen.webp
F=Image.new('RGB',(1024,2560))
for i in range(5):
    p=Image.open(os.path.join(OUT,f'hx_s{i}.png')); r,g,b,a=p.split(); F.paste(Image.merge('RGB',(r,g,b)),(0,512*i)); F.paste(Image.merge('RGB',(a,a,a)),(512,512*i))
Z=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','haustex'); os.makedirs(Z,exist_ok=True); F.save(os.path.join(Z,'hx_flaechen.webp'),quality=86,method=6)
