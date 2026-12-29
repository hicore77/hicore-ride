"""Handschuhe kurz/lang (640², Hand-UV), Armling-/Trikotgewebe, Falten, Jacke"""
from bilder import *
from scipy.spatial import cKDTree
Z=np.load('handfeld.npz'); I=Z['I']; M=Z['M']; R=640; I=I[-R:,-R:]; M=M[-R:,-R:]; pos=I[...,2:5]; nor=I[...,5:8]; nor=nor/np.linalg.norm(nor,axis=2)[...,None]; ft=I[...,8]; hp=I[...,10:13]; ru=nor@HN; vi=cKDTree(VB).query(pos.reshape(-1,3))[1].reshape(R,R); fi=FI[vi]; 
i=edt(~M,return_distances=False,return_indices=True)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); yy,xx=np.mgrid[0:R,0:R].astype(float)
mm=lambda f:np.hypot(np.gradient(gf(f,.8),axis=0),np.gradient(gf(f,.8),axis=1))+1e-6      # Änderung je Pixel
def linie(f,w,wo=1): return np.clip(1-np.abs(f)/mm(f)/w,0,1)*wo      # Nahtlinie f=0, Breite w Pixel
l,qv=hp[...,0],hp[...,2]; hand=ft<.02
N1,N2,N3=rausch(R,1.0,11),rausch(R,3,12),rausch(R,14,13)
kf={f:np.array((K[f]-H0)@HF/HSK) for f in (2,3,4,5)}
def stiche(f,abst=3.2,per=7.5,w=1.1):
    """Stiche neben einer Naht: gestrichelte Linie"""
    g=np.clip(1-np.abs(np.abs(f)/mm(f)-abst)/w,0,1); an=np.arctan2(np.gradient(gf(f,2),axis=0),np.gradient(gf(f,2),axis=1)); t=-np.sin(an)*xx+np.cos(an)*yy; return g*(np.sin(t*2*np.pi/per)>-.2)
def handschuh(lang):
    col=np.empty((R,R,3)); h=np.zeros((R,R)); rg=np.full((R,R),.82)
    handfl=ss(.12,-.12,ru)       # Innenhand/Fingerunterseite: Synthetikleder
    c_r=np.array([.050,.053,.060]) if not lang else np.array([.040,.043,.050]); c_i=np.array([.115,.115,.12]) if not lang else np.array([.075,.075,.08])
    # Rücken: Netzgewebe (kurz) bzw. glatte Softshell (lang)
    g=(np.sin(xx*2*np.pi/5.2)*np.sin(yy*2*np.pi/5.2)) if not lang else rausch(R,.9,5)*.25
    col[:]=c_r*(1+(.22 if not lang else .06)*g[...,None]); h+=g*(.55 if not lang else .12); 
    le=gf(np.abs(N2),.6)*.35+N1*.10; col=col*(1-handfl[...,None])+c_i*(1+.10*le[...,None]+.05*N3[...,None])*handfl[...,None]; h=h*(1-handfl)+(-le*.55)*handfl; rg=rg*(1-handfl)+.62*handfl
    # Polster innen
    for (a,b,ra,rb) in ((.030,-.022,.026,.013),(.028,.022,.024,.014),(.078,-.004,.010,.034)):
        d=np.hypot((l-a)/ra,(qv-b)/rb); k=ss(1.08,.86,d)*handfl*(ft<.15); h+=k*2.6; na=linie(d-1,1.3)*handfl*(ft<.15); h-=na*2.5; col*=(1-.45*na[...,None])
    # Seitennaht zwischen Rücken und Innenhand, Fingernähte, Knöchelfalten
    n1=linie(ru-0.0,1.5); h-=n1*2.2; col*=(1-.5*n1[...,None]); st=stiche(ru); h+=st*1.0; col+=st[...,None]*np.array([.07,.07,.075])
    # orangefarbene Paspel entlang des Zeigefinger-Mittelhandknochens und Logo-Streifen auf dem Rücken
    rk=ss(.25,.5,ru); z=np.interp(l,[.0,.05,.095],[-.020,-.0265,-.031]); p=linie(qv-z,1.9)*rk*(ft<.05)*ss(.028,.036,l); col=col*(1-p[...,None])+np.array([.86,.23,.03])*p[...,None]; h+=p*1.6
    z2=np.interp(l,[.0,.05,.095],[.013,.0165,.0205]); p=linie(qv-z2,1.9)*rk*(ft<.05)*ss(.028,.036,l); col=col*(1-p[...,None])+np.array([.86,.23,.03])*p[...,None]; h+=p*1.6
    # Knöchelpolster / Rippen
    for f in (2,3,4,5):
        a,b=kf[f][0],kf[f][2]; d=np.hypot((l-a+.006)/.0125,(qv-b)/.0068); k=ss(1.05,.75,d)*rk; 
        if lang: h+=k*(1.8+1.2*np.sin((l-a)*2*np.pi/.0042)); col+=k[...,None]*.018
        else: h+=k*1.2; col+=k[...,None]*.030
    if lang:
        for j in (1.,2.): k=np.exp(-((ft-j)/.16)**2)*ss(0,.4,ru); h+=k*1.5*np.sin((ft-j)*2*np.pi/.085); col*=1-.12*k[...,None]
        sp=((fi==1)|(fi==2))*ss(2.45,2.6,ft)*handfl; col=col*(1-sp[...,None])+np.array([.20,.20,.21])*sp[...,None]      # Touchfläche
    else:
        fr=((fi==1)*ss(.15,.35,ft)*ss(-.1,.3,ru)); col=col*(1-fr[...,None])+np.array([.23,.235,.245])*(1+.16*N1[...,None])*fr[...,None]; h+=fr*N1*.9; rg=rg*(1-fr)+.95*fr     # Frottee am Daumen
        sa=np.where(fi==1,ss(.93,.96,ft),np.where(fi>0,ss(.72,.75,ft),0)); col*=(1-.25*sa[...,None]); na=np.where(fi==1,linie(ft-.93,1.3),np.where(fi>0,linie(ft-.72,1.3),0)); h-=na*1.8; col*=(1-.4*na[...,None])
    # Falten der Handfläche und Beugefalten
    for f0 in (.0,): k=handfl*np.exp(-((ft-1.0)/.05)**2); h-=k*1.2
    # Bündchen/Klettriegel: freier Streifen oben im Bild (u=Winkel 0..1 über x 6..386, v=s 1.70..2.06 über y 6..146)
    col=col[i[0],i[1]]; h=h[i[0],i[1]]; rg=rg[i[0],i[1]]
    Y=slice(0,152); s=1.70+(yy-6)/140*.36; u=(xx-6)/380-.5; a=u*2*np.pi; g=np.sin(yy*2*np.pi/3.6)
    if lang: c=np.array([.046,.049,.056])*(1+.10*g[...,None]); hh=g*.7
    else: c=np.array([.050,.053,.060])*(1+.12*g[...,None]); hh=g*.6
    k=ss(1.985,1.995,s)*ss(2.06,2.05,s)*0; hh-=linie(s-1.968,1.3)*2; 
    kl=ss(-1.5,-1.44,a)*ss(.95,.89,a)*ss(1.938 if not lang else 1.90,1.944 if not lang else 1.906,s)*ss(2.05,2.04,s); c=c*(1-kl[...,None])+np.array([.075,.077,.083])*kl[...,None]; hh=hh*(1-kl)+kl*(2.2+N1*.25)
    ta=kl*ss(.60,.64,a); c=c*(1-ta[...,None])+np.array([.86,.23,.03])*ta[...,None]
    q=(yy<152)&(xx<394); col[q]=c[q]; h[q]=hh[q]; rg[q]=.85
    return col.clip(0,1),relief(gf(h,.45),.55),rg
srgb=lambda c:(np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055).clip(0,1)*255+.5).astype(np.uint8)
def falten(R_,seed,sx,sy,winkel=0):
    r=np.random.default_rng(seed).normal(size=(R_*2,R_*2)); from scipy.ndimage import rotate; g=gf(r,(sy,sx),mode='wrap'); g=rotate(g,winkel,reshape=False,mode='wrap')[R_//2:R_//2+R_,R_//2:R_//2+R_]; g/=g.std(); return 1-np.abs(g)      # Grate
if __name__=='__main__':
    for n,L in (('kurz',False),('lang',True)): c,nn,rg=handschuh(L); Image.fromarray(srgb(c)).save(f'hs_{n}.png'); Image.fromarray(nn).save(f'hs_{n}_n.png')
    # Gewebekachel 128²: Rechts-Links-Gestrick
    T=128; y,x=np.mgrid[0:T,0:T].astype(float); p=16; h=np.abs(np.sin(np.pi*(x/p+.5*np.sin(2*np.pi*y/p)*.35)))**.7*1.0+.35*np.cos(2*np.pi*(y/p+.25*np.cos(2*np.pi*x/p*2))); h+=rausch(T,1.0,3)*.08; Image.fromarray(relief(gf(h,.8,mode='wrap'),1.1)).save('gewebe_n.png')
    # Faltenrelief für Trikot (Ärmel 0..220, Rumpf 220..512; Breite 256 je Seite) und Jacke
    for n,st,w in (('trikot',1.0,1),('jacke',2.1,1.6)):
        H=np.zeros((512,256)); yy2,xx2=np.mgrid[0:220,0:256].astype(float); a=(xx2/256-.5)*2*np.pi; s=yy2/220*(1.19 if n=='trikot' else 2.40)-.32
        A1=falten(256,5,16*w,3.2*w,24)[:220]; A2=falten(256,6,20*w,3.6*w,-18)[:220]; 
        am=np.exp(-((s-.10)/.22)**2)*(.35+.65*ss(.6,2.2,np.abs(a)))+(.16 if n=='trikot' else .30)
        if n=='jacke': am+=1.0*np.exp(-((s-1.0)/.20)**2)*(.35+.65*np.abs(a)/np.pi)+.7*np.exp(-((s-1.80)/.12)**2)
        wm=ss(-.75,.75,a); H[:220]=(gf(A1*wm+A2*(1-wm),1.4))*am*2.6*st
        B1=falten(300,8,26*w,4.2*w,8)[:292,:256]; y3=np.linspace(0,1,292)[:,None]; H[220:]=gf(B1,1.6)*(.15+.75*ss(.45,1,y3)+.45*np.exp(-((np.linspace(0,1,256)[None]-.45)/.18)**2)*ss(.55,.1,y3))*2.4*st
        x0=np.arange(256)[None]; 
        if n=='jacke': pass
        H[220:]-=np.exp(-((x0-2.0)/1.3)**2)*3.0     # Reißverschluss vorn (u=0)
        H[220:]+=np.exp(-((x0-5.0)/1.6)**2)*1.6
        z=(np.arange(512)%4<2)[:,None]*np.exp(-((x0-.4)/.9)**2); H[220:]+=z[220:]*2.0
        Image.fromarray(np.concatenate([relief(H[:220],.8),relief(H[220:],.8)])).save(f'{n}_n.png')
    # Jacke: R Helligkeit, G Reflexstreifen
    yy2,xx2=np.mgrid[0:512,0:256].astype(float); G=np.full((512,256),.80)*(1+.03*rausch(512,1.2,9)[:,:256]+.05*rausch(512,20,10)[:,:256]); Rf=np.zeros((512,256)); s=yy2/220*2.40-.32; a=(xx2/256-.5)*2*np.pi; arm_=yy2<220
    for q,w in ((s-1.93,.012),(s-.02,.008)): G*=np.where(arm_,1-.45*np.clip(1-np.abs(q)/w,0,1),1)
    b=arm_*np.clip(1-np.abs(np.abs(a)-1.62)/.035,0,1); G*=1-.35*b
    Rf=np.where(arm_&(np.abs(s-.62)<.030)&(np.abs(a)<2.7),1,0).astype(float); Rf=np.maximum(Rf,np.where(~arm_&(np.abs(yy2-330)<4.5),1,0)); G=np.where(arm_&(s>1.93),G*.72,G)
    zz=np.where(~arm_,np.exp(-((xx2-1)/1.6)**2),0); G=G*(1-.75*zz); 
    Image.fromarray((np.stack([G,gf(Rf,.6),zz],2).clip(0,1)*255).astype(np.uint8)).save('jacke.png')
    W_=Image.new('RGB',(1920,1100)); [W_.paste(Image.open(p).convert('RGB').resize((640,640)),(k*640,0)) for k,p in enumerate(['hs_kurz.png','hs_kurz_n.png','hs_lang.png'])]; [W_.paste(Image.open(p).convert('RGB').resize(z),(x,642)) for p,z,x in (('hs_lang_n.png',(456,456),0),('trikot_n.png',(228,456),460),('jacke_n.png',(228,456),700),('jacke.png',(228,456),940),('gewebe_n.png',(256,256),1180))]; W_.save('sb.jpg')
