from helm import *
def rim(P): return ip(P,z)-y
def schlitze(hue,L,tief=.014,ex=2.0):
    v=np.full(SH,1.,np.float32)
    for P in L: v=np.minimum(v,spalt(P,ex))
    return -np.maximum(v,-(hue+tief)), v
def schirm(y0,z0,z1,br,neig,kr,rund,d=.0024):
    """Schirm: Platte ab z0 bis z1 (vorn gerundet), halbe Breite br, Neigung neig (dy/dz), Woelbung kr"""
    yy=y0+neig*(z-z0)-kr*x*x; ax_=np.abs(x); vorn=z1-rund*np.maximum(ax_-br*.45,0)**2/br; a=np.abs(y-yy)/np.sqrt(1+neig**2+(2*kr*x)**2)-d; b=np.maximum(ax_-(br-.10*(z-z0)*0),z-vorn); return smax(smax(a,b,.0025),z0-z,.002)
def aero():
    form=lambda u,v,w:(u*(1+.10*np.clip(-w,0,1.2)**2),v*(1+.10*np.clip(-w,0,1.3)**2),w)
    hue=huelle(.0925,1.700,.0985,.10,-.018,.137,.170,2.15,form)
    base=smax(hue,rim([(-.2,1.712),(-.16,1.704),(-.12,1.690),(-.08,1.678),(-.03,1.668),(.0,1.672),(.03,1.683),(.07,1.697),(.12,1.704)]),.004); base=smax(base,-(z+.166),.005)
    v,_=schlitze(hue,[[(80,0,3.2),(66,0,5.2),(46,0,5.0),(36,0,3.0)],[(74,14,3.0),(60,15,5.0),(36,17,5.6),(20,18,2.6)],[(62,31,2.6),(48,33,4.4),(26,37,4.6),(12,39,2.0)],[(-34,11,2.4),(-46,10,4.6),(-60,8,4.6)],[(-30,29,2.0),(-42,27,4.0),(-56,22,3.6)]],.015)
    s=smax(base,v,.0035)
    band=np.minimum.reduce([np.abs(SQ-ip([(-90,30),(-40,46),(0,54),(40,52),(70,44),(95,30)],PH))]); rille=np.maximum(band*np.pi/180*RR-.0011,-(hue+.0022)); s=smax(s,-rille,.0012)
    zone=(SQ-ip([(-90,30),(-40,46),(0,54),(40,52),(70,44),(95,30)],PH))*np.pi/180*RR
    return s,hue,zone,np.full(SH,-1.)
def gravel():
    hue=huelle(.0965,1.698,.104,.10,-.016,.134,.142,2.25,lambda u,v,w:(u*(1+.05*np.clip(-w,0,1.2)**2),v,w))
    base=smax(hue,rim([(-.2,1.706),(-.14,1.700),(-.11,1.686),(-.08,1.674),(-.03,1.666),(.0,1.671),(.03,1.682),(.07,1.697),(.12,1.703)]),.005)
    L=[[(76,0,2.6),(62,0,7.2),(42,0,5.0)],[(33,0,4.6),(20,0,7.6),(4,0,5.0)],[(-5,0,5.0),(-20,0,7.4),(-36,0,4.4)],[(-46,0,4.4),(-60,0,5.6),(-68,0,3.0)],
       [(68,16,3.0),(53,18,7.8),(32,20,5.2)],[(22,21,5.0),(6,22,8.2),(-10,22,5.4)],[(-19,21,5.2),(-34,19,7.0),(-46,17,3.8)],[(-55,15,3.8),(-68,12,4.4)],
       [(58,37,2.6),(43,40,7.2),(23,43,5.0)],[(13,44,4.8),(-3,44,7.8),(-18,43,5.0)],[(-27,41,4.8),(-42,36,6.2),(-54,30,3.0)],
       [(38,57,1.8),(22,62,4.8),(8,65,4.2)],[(-3,65,4.2),(-18,63,5.4),(-36,56,3.0)]]
    v,_=schlitze(hue,L,.015); s=smax(base,v,.004)
    vi=schirm(1.7265,.078,.151,.064,-.16,4.6,9.0,.0022); s2=smin(s,vi,.003); zone=(.5-(y-1.60)/.2)*0-1+0*x; zone=(1.708-.10*np.abs(z+.02)-y)*1.0
    return s2,hue,zone,smin(.0022-vi,hue+.0010,.002)
def mtb():
    form=lambda u,v,w:(u*(1+.05*np.clip(-w,0,1.2)**2),v,w)
    hue=huelle(.0985,1.694,.108,.10,-.020,.137,.150,2.5,form)
    base=smax(hue,rim([(-.2,1.668),(-.14,1.663),(-.11,1.655),(-.085,1.650),(-.06,1.655),(-.035,1.664),(.0,1.672),(.03,1.683),(.07,1.698),(.12,1.704)]),.005)
    grat=np.minimum(np.abs(SQ-ip([(-90,16),(-40,27),(0,30),(50,27),(90,22)],PH)),9.)*np.pi/180*RR; hue2=hue-.0042*np.exp(-(grat/.0045)**2)*np.clip((y-1.69)/.02,0,1)
    base=np.where(np.abs(hue-hue2)>1e-6,smax(hue2,rim([(-.2,1.668),(-.14,1.663),(-.11,1.655),(-.085,1.650),(-.06,1.655),(-.035,1.664),(.0,1.672),(.03,1.683),(.07,1.698),(.12,1.704)]),.005),base)
    L=[[(52,8,4.6),(36,9.5,8.6),(20,11,7.2)],[(9,11,7.0),(-8,11,9.4),(-24,10,7.4)],[(-35,9.5,7.0),(-48,8.5,7.8),(-60,7,5.0)],
       [(62,40,2.6),(48,43,7.0),(29,46,7.4)],[(18,47,6.6),(2,48,8.8),(-14,47,7.4)],[(-24,45,7.0),(-38,41,8.0),(-52,35,4.4)],
       [(34,63,2.0),(20,67,5.0),(8,69,4.2)],[(-4,69,4.6),(-20,66,6.4),(-38,59,4.6)],[(-49,54,4.2),(-62,47,5.6),(-74,40,3.6)],[(-64,15,2.6),(-75,14.5,5.0),(-84,14,3.0)]]
    v,_=schlitze(hue,L,.016,3.2); s=smax(base,v,.003)
    vi=schirm(1.7480,.040,.186,.078,-.03,4.6,6.0,.0024); ri=np.minimum(np.abs(np.abs(x)-.030),1)-.0045; ri=smax(smax(ri,np.abs(y-(1.7515-.03*(z-.04)-4.6*x*x))-.0040,.002),np.maximum(z-.168,.06-z),.002); loch=np.maximum(np.maximum(np.abs(np.abs(x)-.012)-.0055,np.abs(z-.148)-.012),0*x-1); vi=smax(smin(vi,ri,.002),-loch,.002)
    s2=smin(s,vi,.003); return s2,hue2,(1.694+.16*np.abs(z+.01)*0-y+.0*x-.25*np.clip(z,0,1)),smin(.0022-vi,hue+.0010,.002)
F_={'aero':aero,'gravel':gravel,'mtb':mtb}
def schau(n,f,px=230):
    s,hue,zone,vis=f; F=gaussian_filter(s.astype(np.float32),.9); C=np.array([0,1.725,.0]); O=[]
    for az,el in ((35,12),(90,5),(180,15),(0,8),(150,50),(20,75)):
        a,e=np.radians(az),np.radians(el); d=-np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); r=np.array([np.cos(a),0,-np.sin(a)]); u=np.cross(r,d)*-1; u=u if u[1]>0 or el>80 else -u
        g=(np.arange(px)-px/2)/px*.40; U,V_=np.meshgrid(g,-g); P=C+r*U[...,None]+u*V_[...,None]-d*.21; tt=np.zeros((px,px)); hit=np.zeros((px,px),bool)
        for _ in range(110):
            Q=P+d*tt[...,None]; q=[(Q[...,0]-X[0])/h,(Q[...,1]-Y[0])/h,(Q[...,2]-Z[0])/h]; v=map_coordinates(F,q,order=1,mode='constant',cval=.03); hit|=v<.0003; tt+=np.where(hit,0,np.clip(v*.7,.0008,.02))
        Q=P+d*tt[...,None]; q=[(Q[...,0]-X[0])/h,(Q[...,1]-Y[0])/h,(Q[...,2]-Z[0])/h]; gr=np.stack([map_coordinates(F,[q[j]+(j==k) for j in range(3)],order=1)-map_coordinates(F,[q[j]-(j==k) for j in range(3)],order=1) for k in range(3)],-1); gr/=np.maximum(np.linalg.norm(gr,axis=-1,keepdims=True),1e-9)
        Lt=np.array([.4,.75,.5]); sh=.35+.65*np.clip(gr@(Lt/np.linalg.norm(Lt)),0,1); dp=np.clip(-map_coordinates(hue,q,order=1)/.02,0,1); zo=np.clip(.5+map_coordinates(zone,q,order=1)/.002,0,1); vi=map_coordinates(vis,q,order=1)>0
        A_,B_,K_=np.array([.92,.92,.9]),np.array([.85,.35,.05]),np.array([.05,.05,.06]); col=A_*(1-zo[...,None])+B_*zo[...,None]; col=np.where(vi[...,None],K_*3,col); tf=np.clip((dp-.22)/.15,0,1)[...,None]; col=col*(1-tf)+K_*tf; im=np.where(hit[...,None],col*sh[...,None],.62); O.append((im*255).clip(0,255).astype(np.uint8))
    return np.concatenate(O,1)
if __name__=='__main__':
    from PIL import Image; from multiprocessing import Pool
    N=sys.argv[1].split(',') if len(sys.argv)>1 else list(F_)
    with Pool(3) as p: R=p.map(lauf:=None,[]) if 0 else p.starmap(schau,[(n,F_[n]()) for n in N]) if 0 else None
    import concurrent.futures as cf
    R=[schau(n,F_[n]()) for n in N]; Image.fromarray(np.concatenate(R,0)).save('/tmp/helm/form.png'); print('fertig')
