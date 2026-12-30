"""Wie stark ist das Handgelenk geknickt? python3 winkel.py hoods bogen -> Beugung und Seitneigung in Grad (Heiko 30.12.2026: „nicht ganz so geknickt“)"""
import sys; sys.path.insert(0,'/tmp/arm')
exec(open('/tmp/arm/griffe.py').read().split("if __name__")[0])
def wink(g,t='road',pol=(.62,-.6,-.45),dS=(.235,-.275,.045)):
    S=np.array(AUGE[t])+dS; H=g['H'][0]@H0+g['H'][1]; D=np.linalg.norm(H-S); k=max(1,D/((LU+LF)*.975)); E=ik(S,H,LU*k,LF*k,pol); f=no(H-E); a=no(g['H'][0]@no(HA)); n=no(g['H'][0]@no(HN)); s=np.cross(a,n)
    # beugung (in Richtung Handrücken/Handfläche) und seitlich
    b=np.degrees(np.arctan2(f@n,f@a)); l=np.degrees(np.arctan2(f@s,f@a)); return dict(H=H.round(3),E=E.round(3),unterarm=f.round(2),hand=a.round(2),ruecken=n.round(2),beugung=round(b),seit=round(l),ges=round(np.degrees(np.arccos(np.clip(f@a,-1,1)))),k=round(k,3))
if __name__=='__main__':
    for n in sys.argv[1:]:
        g=pickle.load(open(f'/tmp/arm/fg_{n}.pkl','rb')); print(n,wink(g)); print('   Ellbogen enger',wink(g,pol=(.3,-.8,-.4)))
