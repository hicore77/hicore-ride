import sys; sys.path.insert(0,'/tmp/arm'); from zeig import *
O=pickle.load(open('/tmp/arm/netze.pkl','rb')); s=szene((1000,700),10); K=sys.argv[sys.argv.index('--')+1].split(','); FARB=dict(kurz=(.03,.03,.035),lang=(.02,.02,.025),armling=(.02,.02,.022),trikot=(.02,.16,.13),jacke=(.05,.06,.07))
import bpy
def bm(pfad,nm):
    m=bpy.data.materials.new('b'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(pfad); n.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.5
    if nm: u=n.nodes.new('ShaderNodeTexImage'); u.image=bpy.data.images.load(nm); u.image.colorspace_settings.name='Non-Color'; w=n.nodes.new('ShaderNodeNormalMap'); w.inputs[0].default_value=.8; n.links.new(u.outputs[0],w.inputs[1]); n.links.new(w.outputs[0],b.inputs['Normal'])
    return m
def bauen(X,F,uv,m):
    o=netz('g',X,F,mat=m); 
    if uv is not None:
        l=o.data.uv_layers.new(name='u'); l.data.foreach_set('uv',uv[F.ravel()].astype(np.float32).ravel())
    return o
TR=sys.argv[-1]
for sp in (1,-1):
    for k in K:
        d=O[k]; X=d['X']*[sp,1,1]; F=d['F'] if sp>0 else d['F'][:,::-1]; u=d['uv'].copy()
        if k=='haut': m=bm('/tmp/arm/haut.png','/tmp/arm/haut_n.png')
        elif k=='trikot': u=np.c_[u[:,0]+(.5 if sp<0 else 0),1-u[:,1]]; m=bm(f'/tmp/arm/tr/{TR}.png',None)
        else: m=mat(k,FARB[k],.75)
        bauen(X,F,u,m)
cockpit(pickle.load(open('/tmp/arm/cockpit.pkl','rb'))['road'])
V=[((.0,1.385,-.055),(.1,.9,.55),65),((.0,1.385,-.055),(.35,.85,.2),65),((.6,1.35,.9),(.2,.98,.35),42),((.48,1.15,.75),(.24,.92,.6),30)]
for i,(p,z,f) in enumerate(V): kamera(np.array(p),np.array(z),f); bild(f'/tmp/arm/nz{i}.jpg')
