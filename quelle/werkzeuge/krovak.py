# Hilfsmodul für haus_quellen.py (0.44.0): WGS84 -> S-JTSK (EPSG:5514) für RÚIAN-Gebäude
import math
# WGS84 -> S-JTSK (EPSG:5514, Ost/Nord negativ). Helmert-Umkehr der EPSG-Parameter S-JTSK->WGS84 (Positionsvektor), Genauigkeit ca. 1 m
def _ecef(lat,lon,h,a,f):
    e2=2*f-f*f; p=math.radians(lat); l=math.radians(lon); N=a/math.sqrt(1-e2*math.sin(p)**2)
    return ((N+h)*math.cos(p)*math.cos(l),(N+h)*math.cos(p)*math.sin(l),(N*(1-e2)+h)*math.sin(p))
def _geod(x,y,z,a,f):
    e2=2*f-f*f; l=math.atan2(y,x); p0=math.hypot(x,y); lat=math.atan2(z,p0*(1-e2))
    for _ in range(6):
        N=a/math.sqrt(1-e2*math.sin(lat)**2); lat=math.atan2(z+e2*N*math.sin(lat),p0)
    return lat,l
AS=math.pi/180/3600
TX,TY,TZ,RX,RY,RZ,S=572.213,85.334,461.94,4.9732*AS,1.529*AS,5.2484*AS,3.5378e-6
def wgs2bessel(lat,lon):
    x,y,z=_ecef(lat,lon,0,6378137.0,1/298.257223563)
    x-=TX;y-=TY;z-=TZ; s=1/(1+S)
    # inverse Positionsvektor-Rotation (kleine Winkel): R^T
    X=s*(x+RZ*y-RY*z); Y=s*(-RZ*x+y+RX*z); Z=s*(RY*x-RX*y+z)
    return _geod(X,Y,Z,6377397.155,1/299.1528128)
a=6377397.155; f=1/299.1528128; e2=2*f-f*f; e=math.sqrt(e2)
pc=math.radians(49.5); l0=math.radians(24+50/60); ac=math.radians(30+17/60+17.30311/3600); pp=math.radians(78.5); k=0.9999
A=a*math.sqrt(1-e2)/(1-e2*math.sin(pc)**2); B=math.sqrt(1+e2*math.cos(pc)**4/(1-e2)); g0=math.asin(math.sin(pc)/B)
t0=math.tan(math.pi/4+g0/2)*((1+e*math.sin(pc))/(1-e*math.sin(pc)))**(e*B/2)/math.tan(math.pi/4+pc/2)**B
n=math.sin(pp); r0=k*A/math.tan(pp)
def fwd(lon,lat):
    p,l=wgs2bessel(lat,lon)
    U=2*(math.atan(t0*math.tan(p/2+math.pi/4)**B/((1+e*math.sin(p))/(1-e*math.sin(p)))**(e*B/2))-math.pi/4)
    V=B*(l0-l); T=math.asin(math.cos(ac)*math.sin(U)+math.sin(ac)*math.cos(U)*math.cos(V)); D=math.asin(math.cos(U)*math.sin(V)/math.cos(T))
    th=n*D; r=r0*math.tan(math.pi/4+pp/2)**n/math.tan(T/2+math.pi/4)**n
    return -r*math.sin(th), -r*math.cos(th)
if __name__=='__main__': print(fwd(14.618,50.911))
