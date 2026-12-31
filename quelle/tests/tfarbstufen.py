#!/usr/bin/env python3
"""0.556.0 Bilder zweier Grafikstufen vergleichen (aus tfarbstufen_snip.js).
Aufruf: python3 tfarbstufen.py ORDNER_MITTEL ORDNER_ANDERE [ziel.jpg] [praefix]
Je Bild: mittlere Abweichung der Helligkeit, Buntheit und dE (CIE76 Lab) über Blöcke von 40 px (Zahl der Blätter und Kanten mittelt sich weg),
dazu die schlechtesten Blöcke. dE unter 2 ist mit dem Auge kaum zu sehen. Ziel: beide Bilder nebeneinander."""
import sys,os,glob
import numpy as np
from PIL import Image
def lab(a):
    a=a/255.0; a=np.where(a>0.04045,((a+0.055)/1.055)**2.4,a/12.92)
    M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]]); x=a@M.T/np.array([0.9505,1,1.089])
    f=np.where(x>0.008856,np.cbrt(x),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def bl(p,B=40):
    im=Image.open(p).convert('RGB').resize((1160,680),Image.BOX); w,h=im.size; a=np.asarray(im.crop((0,0,w,h)),float); g=np.where(a/255>0.04045,((a/255+0.055)/1.055)**2.4,a/255/12.92)
    m=g.reshape(h//B,B,w//B,B,3).mean((1,3)); s=np.where(m>0.0031308,1.055*m**(1/2.4)-0.055,12.92*m)*255; return lab(s),im
if __name__=='__main__':
    A,C=sys.argv[1:3]; Z=sys.argv[3] if len(sys.argv)>3 else None; P=sys.argv[4] if len(sys.argv)>4 else ''; rows=[]
    for f in sorted(glob.glob(A+'/img/'+P+'*.jpg')):
        n=os.path.basename(f); g=C+'/img/'+n
        if not os.path.exists(g): print(n,'fehlt'); continue
        a,ia=bl(f); c,ic=bl(g); d=np.sqrt(((a-c)**2).sum(-1)); ca=np.hypot(a[...,1],a[...,2]); cc=np.hypot(c[...,1],c[...,2])
        print(f'{n:22s} dE mittel {d.mean():5.2f}  p95 {np.percentile(d,95):5.2f}  max {d.max():5.2f}   Helligkeit {(c-a)[...,0].mean():+5.2f}  Buntheit {(cc-ca).mean():+5.2f}'); rows.append((ia,ic))
    if Z and rows:
        W=max(r[0].size[0] for r in rows); H=rows[0][0].size[1]; S=Image.new('RGB',(W*2+10,(H+10)*len(rows)),'white')
        for i,(x,y) in enumerate(rows): S.paste(x,(0,i*(H+10))); S.paste(y,(W+10,i*(H+10)))
        S.thumbnail((2000,2400)); S.save(Z,quality=88)
