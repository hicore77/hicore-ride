import sys; sys.path.insert(0,'/tmp/arm'); from zeig import *
t,n=sys.argv[-2:]; D=pickle.load(open('/tmp/arm/cockpit.pkl','rb'))[t.replace('_o','')]; g=pickle.load(open(f'/tmp/arm/g_{t}_{n}.pkl','rb')); s=szene((760,560),5); cockpit(D,False)
X,F,FU=g['X'],g['F'],g['FU']; ii,inv=np.unique(F,return_inverse=True); inv=inv.reshape(F.shape); o=netz('arm',X[ii],inv,mat=mat('haut',(.8,.5,.4),.48,img='/tmp/mh/skin.png')); l=o.data.uv_layers.new(name='UVMap'); uv=g['uv'][FU.ravel()].copy(); l.data.foreach_set('uv',uv.astype(np.float32).ravel())
sm=o.modifiers.new('s','SUBSURF'); sm.levels=sm.render_levels=1
A={'road_b':(0,1.385,-.055),'road_o':(0,1.385,-.055),'mtb_b':(0,1.520,-.115),'road':(0,1.385,-.055),'gravel':(0,1.447,-.095),'mtb':(0,1.520,-.115)}[t]; c=g['X'][ii].mean(0)*0+ (np.array(D['hood'][16]) if 'hood' in D else np.array(D['griff'][30])); 
if n=='drops': c=c+[0,-.11,-.02]
if n[:5]=='bogen': c=c+[0,0,-.04]
if n=='tops': c=np.array([.105,c[1]-.03,c[2]-.11])
for i,(p,z,f) in enumerate([(A,c+[0,0,-.06],24),(c+[.42,.16,-.10],c+[0,0,-.03],30),(c+[-.36,.22,-.16],c+[0,0,-.03],30),(c+[.16,.06,.45],c+[0,0,-.01],30)]): kamera(p,z,f); bild(f'/tmp/arm/h{i}_{t}_{n}.jpg')
