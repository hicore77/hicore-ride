# Übersicht: je Runde eine kleine Karte (Wald/Feld/Wasser/Ort hell, Linie nach Belag) -> bogen_<n>.jpg
import json,sys,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
R=json.load(open(sys.argv[1])); S=json.load(open('se.json'))['se']; E={e[0]:e for e in json.load(open('out/dump.json'))['edges']}; L=np.load('land.npz'); X0,Z0,C=-33000,-48000,20
O=[(x[2],x[3],x[1],x[0]) for x in json.load(open('/home/user/hicore-ride/quelle/regionen/nord/orte.json'))]
B=np.full(L['wald'].shape+(3,),(244,240,228),np.uint8); B[L['wies']]=(226,236,205); B[L['wald']]=(190,214,176); B[L['ort']]=(226,214,208); B[L['wasser']]=(140,186,224); B=Image.fromarray(B)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13); FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16); FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13); UN=(4,5,6,7,8,9,10,12,14,15)
W,H=480,440
def bild(o):
    seg=[]
    for i,d in o['L']:
        for k,f in S[i]['ch']: e=E[k]; seg.append((np.array(e[15]).reshape(-1,2),'#c0392b' if e[4]=='r' else '#e08a1e' if e[4]=='s' and e[3]!=27 else '#7a4a12' if e[5] in UN else '#8d6bb8'))
    A=np.concatenate([s[0] for s in seg]); a,b=A.min(0),A.max(0); m=(a+b)/2; sc=min((W-50)/(b[0]-a[0]+1),(H-70)/(b[1]-a[1]+1)); w=W/sc; h=H/sc; x0,z0=m[0]-w/2,m[1]-h/2-8/sc
    im=B.transform((W,H),Image.EXTENT,((x0-X0)/C,(z0-Z0)/C,(x0+w-X0)/C,(z0+h-Z0)/C),Image.BILINEAR,fillcolor=(244,240,228)); d=ImageDraw.Draw(im); p=lambda x,z:((x-x0)*sc,(z-z0)*sc)
    for q,c in seg: d.line([p(*t) for t in q],fill=c,width=3)
    bel=[]
    for x,z,n,k in sorted(O,key=lambda t:t[3]):
        if k>3: continue
        u,v=p(x,z); w1=d.textlength(n,font=F)
        if 0<u<W-w1 and 24<v<H-12 and all(abs(u-a)>w1/2+b/2+4 or abs(v-c)>15 for a,b,c in bel): bel.append((u,w1,v)); d.text((u-w1/2,v-7),n,font=F,fill='#333')
    st=ST.get(o['g']); 
    if st: u,v=p(*st); d.ellipse([u-6,v-6,u+6,v+6],fill='#12a04a',outline='white')
    d.rectangle([0,0,W,22],fill='white'); tx='%s · %s km · %d %%'%(NA.get(o['g'],o['g']),('%.1f'%o['q']['km']).replace('.',','),round(o['q']['g']*100)); fo=FB if d.textlength(tx,font=FB)<W-10 else FS; d.text((6,2),tx,font=fo,fill='black'); return im
try: J=json.load(open('start.json')); ST=J
except Exception: ST={}
try: NA={k:v[0] for k,v in json.load(open('namenwahl.json')).items()}
except Exception: NA={}
n=int(sys.argv[2]) if len(sys.argv)>2 else 15
for s in range(0,len(R),n):
    im=Image.new('RGB',(5*W+8,((min(n,len(R)-s)+4)//5)*(H+2)-2),'white')
    for j,o in enumerate(R[s:s+n]): im.paste(bild(o),((j%5)*(W+2),(j//5)*(H+2)))
    im.save('%s_%d.jpg'%(sys.argv[3] if len(sys.argv)>3 else 'bogen',s//n),quality=88)
