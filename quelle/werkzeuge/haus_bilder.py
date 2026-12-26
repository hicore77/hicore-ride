#!/usr/bin/env python3
"""0.305.0 Bilder für die Villenfenster (Sonneninsel), mit Blender gerechnet (pip install bpy), keine Fremdbilder:
  hx_raum.png  1024x512  8 Zimmer (4x2 je 256x256): Blick durch die Hausöffnung, Zimmer 4,0 x 2,7 x 4,0 m, Kamera 4,0 m vor der Öffnung
               -> Bildpunkt eines Raumpunkts (x,y,Tiefe z) = (x,y)*4/(4+z). Der Shader (hxGlasCol in src.html) rechnet genau so zurück (Interior Mapping).
  hx_deko.png  1024x1024 RGBA: oben 4 Gardinen (je 256x512), Mitte 8 Fensterpflanzen (je 128x256), unten 4 Bilder für die Blumenkästen (Frühling, Sommer, Herbst, Winter, je 256x256)
Aufruf: PYTHONPATH=<bpy> python3 haus_bilder.py <Zielordner> [raum|deko]"""
import bpy, math, sys, os, random
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image
OUT=sys.argv[1]; WAS=sys.argv[2] if len(sys.argv)>2 else 'alles'; NUR=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None; TMP='/tmp/hxbl'; os.makedirs(OUT,exist_ok=True); os.makedirs(TMP,exist_ok=True)
def lin(h): return tuple((((h>>s)&255)/255)**2.2 for s in (16,8,0))+(1.0,)
MC={}
def neu(w,h,sm=48,trans=False):
    MC.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=sm; s.cycles.use_denoising=True; s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=trans
    s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGBA' if trans else 'RGB'; s.cycles.max_bounces=5; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; return s
def mat(c,r=0.7,m=0.0,em=0,trans=0,noise=0,ns=20):
    k=(c,r,m,em,trans,noise,ns)
    if k in MC and MC[k].name in bpy.data.materials: return MC[k]
    M=bpy.data.materials.new('m%d'%len(bpy.data.materials)); M.use_nodes=True; n=M.node_tree; b=n.nodes['Principled BSDF']; col=lin(c); b.inputs['Base Color'].default_value=col; b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if em: b.inputs['Emission Color'].default_value=col; b.inputs['Emission Strength'].default_value=em
    if trans: b.inputs['Transmission Weight'].default_value=0; b.inputs['Subsurface Weight'].default_value=trans; b.inputs['Subsurface Radius'].default_value=(.02,.02,.02)
    if noise:
        t=n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=ns; r2=n.nodes.new('ShaderNodeMix'); r2.data_type='RGBA'; r2.blend_type='MULTIPLY'; r2.inputs[0].default_value=noise
        n.links.new(t.outputs['Color'],r2.inputs[7]); r2.inputs[6].default_value=col; n.links.new(r2.outputs[2],b.inputs['Base Color'])
    MC[k]=M; return M
def mesh(V,F,M,smooth=False):
    me=bpy.data.meshes.new('g'); me.from_pydata(V,[],F); me.update(); o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o); me.materials.append(M)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def box(x0,x1,y0,y1,z0,z1,M):
    V=[(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; return mesh(V,F,M)
def cyl(x,y,z,r0,r1,h,M,n=20):
    V=[]; F=[]
    for i in range(n): a=2*math.pi*i/n; V+=[(x+math.cos(a)*r0,y+math.sin(a)*r0,z),(x+math.cos(a)*r1,y+math.sin(a)*r1,z+h)]
    for i in range(n): j=(i+1)%n; F.append((2*i,2*j,2*j+1,2*i+1))
    F.append([2*i for i in range(n)][::-1]); F.append([2*i+1 for i in range(n)]); return mesh(V,F,M,False)
def kugel(x,y,z,r,M,sz=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=r,location=(x,y,z)); o=bpy.context.object; o.scale=(1,1,sz); o.data.materials.append(M); bpy.ops.object.shade_smooth(); return o
def licht(x,y,z,sx,sy,e,c=(1,1,1),rot=(0,0,0)):
    L=bpy.data.lights.new('l','AREA'); L.shape='RECTANGLE'; L.size=sx; L.size_y=sy; L.energy=e; L.color=c; o=bpy.data.objects.new('l',L); o.location=(x,y,z); o.rotation_euler=rot; bpy.context.scene.collection.objects.link(o); return o
def cam(loc,rot,fovx,ortho=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=rot; bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; c.sensor_fit='HORIZONTAL'
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    else: c.angle_x=fovx
    return o
def rend(p): s=bpy.context.scene; s.render.filepath=p; bpy.ops.render.render(write_still=True); return Image.open(p)

# ---------- Zimmer: x −2…2, y 0 (Fenster) … 4 (Rückwand), z 0…2,7 ----------
def zimmer(k):
    R=random.Random(100+k); s=neu(512,346,40)
    W=[0xe9dfc9,0xdfe6e2,0xb8c4b0,0xe6d3cd,0xc9a86a,0xe4e2dc,0xd6e4ee,0xefe6d2][k]; W2=[0x9fb3a6,0xdfe6e2,0x5f7460,0xc99e94,0xc9a86a,0x7d8fa0,0xf2e6b8,0xefe6d2][k]; FB=[0x8a5f3c,0xb9b2a6,0x6f4a2e,0xa67c52,0x7a5234,0x8f6a48,0xb58a5c,0x9c7650][k]
    box(-2.1,2.1,-.02,4.1,-.1,0,mat(FB,.45,noise=.5,ns=6)); box(-2.1,2.1,0,4.1,2.7,2.8,mat(0xf7f4ec,.9)); box(-2.1,2.1,4.0,4.1,0,2.7,mat(W2,.9)); box(-2.1,-2,0,4.1,0,2.7,mat(W,.9)); box(2,2.1,0,4.1,0,2.7,mat(W,.9))
    we=mat(0xf6f3ea,.6); box(-2,2,3.96,4,0,.12,we); box(-2,-1.97,0,4,0,.12,we); box(1.97,2,0,4,0,.12,we)                 # Fußleisten
    for a in ((-2,2,3.88,4),(-2,-1.88,0,4),(1.88,2,0,4)): box(a[0],a[1],a[2],a[3],2.6,2.7,we)                           # Stuckkehle
    H=mat(0x6b4426,.4,noise=.4,ns=12); H2=mat(0xa9784a,.45,noise=.4,ns=10); GO=mat(0xb8934a,.3,.8)
    def bild(x,z,w,h,c,rahmen=GO,wand='b'):
        if wand=='b': box(x-w/2-.05,x+w/2+.05,3.95,3.99,z-h/2-.05,z+h/2+.05,rahmen); box(x-w/2,x+w/2,3.93,3.955,z-h/2,z+h/2,mat(0xf4efe2,.8)); box(x-w/2+.07,x+w/2-.07,3.92,3.935,z-h/2+.07,z+h/2-.07,mat(c,.8,noise=.9,ns=7))
        else: sg=-1 if wand=='l' else 1; box(sg*1.99,sg*1.95,x-w/2,x+w/2,z-h/2,z+h/2,rahmen); box(sg*1.95,sg*1.93,x-w/2+.06,x+w/2-.06,z-h/2+.06,z+h/2-.06,mat(c,.8,noise=.9,ns=7))
    def lampe(x,y,z,c=0xfff0cf,r=.24):
        cyl(x,y,z+.2,.01,.01,2.7-z-.2,mat(0x222222),6); cyl(x,y,z,r,r*.45,.24,mat(c,.7,em=1.6)); 
    def regal(x0,x1,y0,y1,z1,M,buch=True,wand='b'):
        n=int(z1/.34); 
        if wand=='b': box(x0-.03,x0,y0,y1,0,z1,M); box(x1,x1+.03,y0,y1,0,z1,M)
        else: box(x0,x1,y0-.03,y0,0,z1,M); box(x0,x1,y1,y1+.03,0,z1,M)
        for i in range(n+1): z=i*z1/n; box(x0,x1,y0,y1,z,z+.025,M)
        if not buch: return
        for i in range(n):
            z=i*z1/n+.025; a=(x0 if wand=='b' else y0)+.02; e=x1 if wand=='b' else y1
            while a<e-.06:
                w=R.uniform(.02,.055); h=R.uniform(.19,.29); c=R.choice([0x7d2f28,0x2f4a63,0x3f5d3d,0xc9b98a,0x8a6a3a,0xe8e2d2,0x54323f,0x22303a,0xb0522f,0x5f7f8a])
                if R.random()<.1: a+=R.uniform(.06,.2); continue
                if wand=='b': box(a,a+w*.93,y0+.03,y1-.02,z,z+h,mat(c,.7))
                else: box(x0+.03 if x0<0 else x0,x1 if x0<0 else x1-.03,a,a+w*.93,z,z+h,mat(c,.7))
                a+=w
    def stuhl(x,y,M,rot=1): box(x-.2,x+.2,y-.2,y+.2,.42,.46,M); [box(x+a-.02,x+a+.02,y+b-.02,y+b+.02,0,.45,M) for a in(-.18,.18) for b in(-.18,.18)]; box(x-.2,x+.2,y+.17*rot,y+.2*rot,.46,.95,M) if rot>0 else box(x-.2,x+.2,y-.2,y-.17,.46,.95,M)
    if k==0:   # Wohnzimmer
        S=mat(0x4d6b73,.9); box(-1.3,.7,3.1,3.9,.12,.45,S); box(-1.3,.7,3.7,3.95,.45,.88,S); box(-1.45,-1.25,3.1,3.9,.12,.62,S); box(.65,.85,3.1,3.9,.12,.62,S); [box(a,a+.42,3.5,3.68,.46,.8,mat(c,.9)) for a,c in((-1.15,0xd9a441),(.15,0xb5543a))]
        bild(-.75,1.72,.62,.8,0x6f8f7a); bild(.1,1.75,.55,.55,0xc98d4a); lampe(0,2.0,2.0); cyl(1.45,3.5,0,.14,.14,.03,GO); cyl(1.45,3.5,0,.012,.012,1.6,GO,8); cyl(1.45,3.5,1.5,.24,.15,.32,mat(0xffe2ad,.7,em=1.4)); regal(-1.98,-1.66,1.0,2.6,2.2,H,True,'l'); box(-.8,.6,1.4,2.4,0,.02,mat(0x9c4a3a,.95,noise=.5,ns=9)); box(-.5,.4,1.8,2.2,.35,.4,H)
    if k==1:   # Küche
        K=mat(0xf2f0ea,.35); A=mat(0x5b5148,.35); box(-2,2,3.4,3.98,.1,.86,K); box(-2,2,3.38,3.98,.86,.9,A); [box(-2+i*.5+.01,-1.5+i*.5-.01,3.62,3.98,1.45,2.2,K) for i in range(8) if i not in(3,4)]; box(-.45,.45,3.55,3.98,1.6,1.9,mat(0x9a9da0,.3,.8)); box(-2,2,3.97,3.99,.9,1.45,mat(0x8fb0ad,.25,noise=.4,ns=30))
        [box(-1.94+i*.5,-1.6+i*.5,3.37,3.39,.76,.78,GO) for i in range(8)]; box(-1.98,-1.35,2.3,2.95,0,2.0,mat(0xc9ccce,.25,.6)); T=H2; box(-.1,1.5,1.2,2.1,.72,.76,T); [box(a,a+.05,b,b+.05,0,.72,T) for a in(-.05,1.4) for b in(1.25,2.0)]; stuhl(.3,2.3,mat(0xe9e4d8,.6)); stuhl(1.1,2.3,mat(0xe9e4d8,.6)); lampe(.7,1.7,1.75,0xffe9c0,.2); kugel(.7,1.6,.82,.09,mat(0xc8d23a,.4)); kugel(.85,1.65,.81,.08,mat(0xc4392c,.4)); bild(2.6,1.7,.5,.7,0xd9b45a,H,'r')
    if k==2:   # Bibliothek
        regal(-1.95,1.95,3.65,3.98,2.45,H); regal(1.68,1.98,.8,3.5,2.45,H,True,'r'); S=mat(0x7a3b2a,.55); box(-1.3,-.5,2.5,3.2,.15,.45,S); box(-1.3,-.5,3.05,3.25,.45,1.05,S); box(-1.42,-1.28,2.5,3.2,.15,.65,S); box(-.52,-.38,2.5,3.2,.15,.65,S); lampe(0,2.0,2.05,0xffdf9f,.22); cyl(-1.65,3.0,0,.012,.012,1.5,GO,8); cyl(-1.65,3.0,1.4,.2,.12,.26,mat(0xffd68f,.7,em=1.6)); bild(2.2,1.7,.8,.6,0x5d7f95,GO,'l')
    if k==3:   # Schlafzimmer
        B=mat(0xf4f0ea,.9); box(-1.0,.9,2.0,3.9,.2,.5,H2); box(-.95,.85,1.95,3.85,.5,.66,B); box(-1.05,.95,3.86,3.97,.2,1.15,H2); [box(a,a+.75,3.3,3.75,.66,.84,mat(0xffffff,.9)) for a in(-.85,.02)]; box(-.97,.87,1.93,3.0,.62,.7,mat(0x7f93a8,.9)); box(1.35,1.98,1.6,3.2,0,2.25,mat(0xefeae0,.5)); box(1.34,1.35,2.38,2.42,0,2.25,mat(0x999080,.5)); bild(-.05,1.75,.9,.6,0x88a0a8); [ (box(a-.2,a+.2,3.5,3.9,0,.5,H2),cyl(a,3.7,.5,.05,.05,.2,GO),cyl(a,3.7,.68,.14,.09,.2,mat(0xffe2b5,.7,em=1.6))) for a in(-1.35,1.2)]; lampe(0,1.9,2.2,0xfff2d8,.28)
    if k==4:   # Esszimmer mit Streifentapete
        for i in range(14): box(-2+i*.29,-2+i*.29+.12,3.985,4,.1,2.6,mat(0xb98f4e,.9))
        T=H; cyl(0,2.3,.72,.95,.95,.05,T,36); cyl(0,2.3,0,.1,.08,.72,T); [stuhl(a,b,H,1 if b>2.3 else -1) for a,b in((-.55,3.2),(.55,3.2),(-.5,1.3),(.5,1.3))]; box(-1.6,-.2,3.6,3.95,0,.95,H); cyl(-1.3,3.75,.95,.09,.13,.3,mat(0x3f6e8c,.2)); cyl(-.55,3.75,.95,.1,.06,.36,mat(0xf0ede4,.2)); bild(-.9,1.85,.9,.65,0x8a6a4a); bild(1.1,1.8,.6,.85,0x4c6a55)
        for i in range(6): a=i*math.pi/3; cyl(.36*math.cos(a),2.3+.36*math.sin(a),1.82,.05,.03,.09,mat(0xffe6b8,.6,em=3)); box(min(0,.36*math.cos(a)),max(0,.36*math.cos(a))+.01,2.3+min(0,.36*math.sin(a)),2.31+max(0,.36*math.sin(a)),1.8,1.82,GO)
        cyl(0,2.3,1.8,.02,.02,.9,GO,8)
    if k==5:   # Arbeitszimmer
        box(-1.3,1.0,3.2,3.9,.7,.75,H2); [box(a,a+.05,3.25,3.85,0,.7,mat(0x2a2c2e)) for a in(-1.25,.9)]; box(-.6,.1,3.7,3.74,.95,1.4,mat(0x15171a,.2)); box(-.57,.07,3.69,3.7,.98,1.37,mat(0x5f8fb0,.4,em=.7)); box(-.3,-.2,3.7,3.8,.75,.95,mat(0x222222)); stuhl(-.2,2.8,mat(0x33383c,.6),-1); bild(-.2,2.0,1.3,.75,0x7fa3a8,mat(0x20262a)); regal(1.35,1.95,3.6,3.98,2.2,mat(0xe8e4da,.6)); regal(-1.98,-1.7,1.2,2.8,1.9,mat(0xe8e4da,.6),True,'l'); lampe(.2,2.0,2.1,0xf4f0e4,.3); kugel(.7,3.6,.9,.13,mat(0x3f7f9f,.4)); cyl(.7,3.6,.75,.08,.02,.05,H)
    if k==6:   # Kinderzimmer
        [box(-1.95,-1.0,2.2,3.95,z,z+.22,mat(0xf1ead9,.6)) or box(-1.93,-1.02,2.22,3.93,z+.2,z+.32,mat(c,.9)) for z,c in((.3,0x5aa0c8),(1.45,0xe58a4a))]; [box(a,a+.06,b,b+.06,0,2.1,mat(0xf1ead9,.6)) for a in(-1.97,-1.04) for b in(2.18,3.9)]
        regal(.1,1.9,3.6,3.98,1.35,mat(0xf4efe4,.6),False); [kugel(R.uniform(.2,1.8),3.75,z+.12,R.uniform(.07,.11),mat(R.choice([0xe0533d,0xf2c037,0x4a9a5c,0x4a7fc0,0xd98ab0]),.6)) for z in(.02,.36,.7,1.03,1.38) for _ in range(4)]; 
        for i in range(12): x=-1.0+i*.24; z=2.25-.22*math.sin(math.pi*i/11); mesh([(x,3.94,z),(x+.2,3.94,z),(x+.1,3.94,z-.22)],[(0,1,2)],mat([0xe0533d,0xf2c037,0x4a9a5c,0x4a7fc0][i%4],.9))
        lampe(0,2.0,2.0,0xffe08a,.26); bild(1.0,1.95,.6,.5,0xf0b040,mat(0xffffff)); box(-.6,1.2,1.2,2.4,0,.02,mat(0x88b8a0,.95))
    if k==7:   # Diele mit Treppe
        for i in range(13): y=.85+i*.24; box(.4,1.98,y,y+.24,0,.19*(i+1),mat(0xf0ece2,.6)); box(.36,1.98,y-.03,y+.24,.19*(i+1),.19*(i+1)+.03,H); cyl(.44,y+.12,.19*(i+1),.015,.015,.8,mat(0xf6f3ea,.6),8)
        mesh([(.41,.97,.99),(.47,.97,.99),(.47,3.85,3.27),(.41,3.85,3.27),(.41,.97,1.05),(.47,.97,1.05),(.47,3.85,3.33),(.41,3.85,3.33)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(0,3,7,4),(1,2,6,5)],H)
        box(-1.55,-.65,3.96,3.99,0,2.05,mat(0xe9e3d4,.6)); box(-1.45,-.75,3.94,3.965,.1,1.95,H2); box(-1.35,-.85,3.93,3.945,1.1,1.8,mat(0xbfd4d8,.2)); box(-1.98,-1.9,1.4,2.6,1.6,1.7,H); [box(-1.9,-1.72,1.5+i*.28,1.7+i*.28,.8,1.6,mat(c,.9)) for i,c in enumerate((0x35506b,0x8a3b2c,0xb7a27a))]; lampe(-.6,2.2,2.05,0xffe9c4,.25); bild(-.2,1.75,.42,.55,0x7a5f7f)
    licht(0,-.05,1.45,3.6,2.4,75,(.92,.97,1.0),(math.radians(-90),0,0)); licht(0,2.0,2.62,.6,.6,22,(1,.86,.66)); s.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.25
    cam((0,-4.0,1.35),(math.radians(90),0,0),2*math.atan(2.0/4.0)); return rend(f'{TMP}/raum{k}.png').convert('RGB').resize((256,256),Image.LANCZOS)

# ---------- Stoffe, Pflanzen, Blumenkasten: Blick aus +(-y), Bild x quer, z hoch ----------
def stoffmat(c,alpha,warm=0):
    M=bpy.data.materials.new('st'); M.use_nodes=True; n=M.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(c); b.inputs['Roughness'].default_value=.95
    tl=n.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=lin(c); mx=n.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.35; tr=n.nodes.new('ShaderNodeBsdfTransparent'); m2=n.nodes.new('ShaderNodeMixShader')
    n.links.new(b.outputs[0],mx.inputs[1]); n.links.new(tl.outputs[0],mx.inputs[2]); n.links.new(tr.outputs[0],m2.inputs[1]); n.links.new(mx.outputs[0],m2.inputs[2]); m2.inputs[0].default_value=alpha
    if alpha<1:   # dichter, wo der Stoff schräg steht (Falten)
        g=n.nodes.new('ShaderNodeLayerWeight'); g.inputs[0].default_value=.35; ma=n.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=1-alpha; ma.inputs[2].default_value=alpha; n.links.new(g.outputs['Facing'],ma.inputs[0]); n.links.new(ma.outputs[0],m2.inputs[0])
    n.links.new(m2.outputs[0],n.nodes['Material Output'].inputs[0]); return M
def tuch(fx,fz,ft,M,nu=160,nv=60):
    V=[]; F=[]
    for j in range(nv+1):
        for i in range(nu+1): u=i/nu; v=j/nv; V.append((fx(u,v),ft(u,v),fz(u,v)))
    for j in range(nv):
        for i in range(nu): a=j*(nu+1)+i; F.append((a,a+1,a+nu+2,a+nu+1))
    return mesh(V,F,M,True)
def falten(R,n):
    P=[(R.uniform(.7,1.3),R.uniform(0,6.28)) for _ in range(5)]
    return lambda u,v:(.5*math.sin(2*math.pi*n*u*P[0][0]+P[0][1]+.35*math.sin(3*v+P[1][1]))+.28*math.sin(2*math.pi*n*1.7*u+P[2][1]+.5*v)+.2*math.sin(2*math.pi*n*.6*u+P[3][1]))
def deko_licht(s,e=1.0):
    licht(-1.6,-2.2,2.6,1.6,1.6,90*e,(1,.98,.95),(math.radians(48),0,math.radians(-32))); licht(1.8,-2.0,.9,1.6,1.6,28*e,(.9,.95,1),(math.radians(80),0,math.radians(42))); b=s.world.node_tree.nodes['Background']; b.inputs[0].default_value=(.86,.92,1,1); b.inputs[1].default_value=.55*e
def gardine(k):   # Fensterfeld 1,0 x 2,0
    s=neu(256,512,64,True); R=random.Random(40+k); f=falten(R,9 if k==0 else 6); deko_licht(s,.8); s.render.film_transparent=True
    if k==0: tuch(lambda u,v:-.52+1.04*u,lambda u,v:.03+1.99*v,lambda u,v:.035*f(u,v)*(1.15-.4*v),stoffmat(0xf8f6f0,.62)); tuch(lambda u,v:-.52+1.04*u,lambda u,v:.03+.10*v,lambda u,v:.035*f(u,v)-.004,stoffmat(0xffffff,.85),160,4)
    if k==1:
        M=stoffmat(0xf0e6d0,1.0)
        for sg in(-1,1):
            f2=falten(R,3.2); br=lambda v:.13+.30*(max(0,(v-.42)/.58))**1.5 if v>.42 else .13+.10*((.42-v)/.42)**.8
            tuch(lambda u,v,sg=sg:sg*(.52-br(v)*u),lambda u,v:.0+2.02*v,lambda u,v,f2=f2:.05*f2(u,v)*(.4+br(v)*1.8),M,70,80); box(min(sg*.52,sg*.37),max(sg*.52,sg*.37),-.075,-.03,.80,.865,mat(0xc9a35a,.6))
        tuch(lambda u,v:-.52+1.04*u,lambda u,v:1.72+.05*abs(math.sin(4*math.pi*u))*(1-v)+.30*v,lambda u,v:-.06+.03*f(u,v),M,140,20)
    if k==2:
        M=stoffmat(0xfbf9f4,.8); tuch(lambda u,v:-.52+1.04*u,lambda u,v:.03+.04*abs(math.sin(9*math.pi*u))*(1-v)+.88*v,lambda u,v:.028*f(u,v),M,200,40); cy=box(-.52,.52,-.03,-.015,.905,.922,mat(0xb8934a,.3,.8)); tuch(lambda u,v:-.52+1.04*u,lambda u,v:1.66+.05*abs(math.sin(8*math.pi*u))*(1-v)+.36*v,lambda u,v:.028*f(u,v),M,200,20)
    if k==3:
        M=stoffmat(0xd9cdb4,1.0); tuch(lambda u,v:-.5+1.0*u,lambda u,v:1.22+.8*v,lambda u,v:-.02-.035*abs(math.sin(math.pi*v*4.0))**.7+.006*math.sin(6.28*u*2+v*9),M,60,120); box(-.5,.5,-.035,-.02,1.2,1.23,mat(0xc9bb9c,.7))
    cam((0,-6,1.0),(math.radians(90),0,0),0,ortho=1.0 if False else 1.0); c=bpy.context.scene.camera.data; c.sensor_fit='VERTICAL'; c.ortho_scale=2.0; return rend(f'{TMP}/gard{k}.png')
class Blatt:   # sammelt viele Blätter/Blüten in ein Netz je Farbe
    def __init__(s): s.d={}
    def leaf(s,p,dirv,up,L,W,M,bend=.3,n=4,prof=None,fold=.15):
        V,F=s.d.setdefault(M,([],[])); d=Vector(dirv).normalized(); side=d.cross(Vector(up)); side=side.normalized() if side.length>1e-4 else Vector((1,0,0)); nn=side.cross(d).normalized(); b0=len(V); q=Vector(p)
        for i in range(n+1):
            t=i/n; w=W*(prof(t) if prof else math.sin(math.pi*min(1,.12+t*.86))**.8); c=q+d*(L*t)-nn*(bend*L*t*t); V.append(tuple(c-side*w/2+nn*fold*w)); V.append(tuple(c)); V.append(tuple(c+side*w/2+nn*fold*w))
        for i in range(n): a=b0+i*3; F.append((a,a+1,a+4,a+3)); F.append((a+1,a+2,a+5,a+4))
    def halm(s,p,q,r,M,sag=0,n=6):
        V,F=s.d.setdefault(M,([],[])); p=Vector(p); q=Vector(q); b0=len(V)
        for i in range(n+1):
            t=i/n; c=p.lerp(q,t)+Vector((0,0,sag*math.sin(math.pi*t)))
            for a in range(5): V.append((c.x+math.cos(a*1.2566)*r,c.y+math.sin(a*1.2566)*r,c.z))
        for i in range(n):
            for a in range(5): b=(a+1)%5; F.append((b0+i*5+a,b0+i*5+b,b0+i*5+5+b,b0+i*5+5+a))
    def bluete(s,p,r,M,n=5,nrm=(0,-1,.4),mitte=None,R=random,w=1.0,cup=.2):
        N=Vector(nrm).normalized(); a=N.orthogonal().normalized(); b=N.cross(a); o=R.uniform(0,6.28)
        for i in range(n): t=o+i*2*math.pi/n; d=(a*math.cos(t)+b*math.sin(t)+N*cup); s.leaf(p,d,N,r,r*w*2.2/n*1.6,M,.15,2,lambda t:math.sin(math.pi*min(1,.15+t*.75)),.05)
        if mitte: s.leaf(Vector(p)+N*r*.12-a*r*.15,a,N,r*.3,r*.3,mitte,0,1)
    def fertig(s):
        for M,(V,F) in s.d.items(): mesh(V,F,M,True)
def topf(M,r=.09,h=.15): cyl(0,0,0,r*.78,r,h,M,28); cyl(0,0,h-.03,r*1.07,r*1.07,.035,M,28); cyl(0,0,h-.012,r*.95,r*.95,.01,mat(0x2c1f16,.95),24)
def sm(c,rough=.55): return mat(c,rough,trans=.12)
def pflanze(k):   # Feld 0,45 breit x 0,9 hoch
    s=neu(256,512,48,True); R=random.Random(70+k); B=Blatt(); deko_licht(s,1.0); g=[sm(c) for c in(0x3f6b2c,0x4f8034,0x335a28,0x5f8f3c)]
    if k==0:
        topf(mat(0xf2efe8,.25)); [B.leaf((0,0,.15),(math.cos(a),math.sin(a)*.6,.55),(0,0,1),.2,.07,g[i%2],.5) for i,a in enumerate((.2,1.4,2.9,4.0,5.3))]
        for sg,h in((1,.78),(-1,.66)):
            P=[Vector((sg*(.02+.12*t*t),-.01,.15+(h-.15)*(1-(1-t)**1.6))) for t in[i/10 for i in range(11)]]; [B.halm(P[i],P[i+1],.004,g[2],0,1) for i in range(10)]
            for i in range(6): p=P[10-i]+Vector((sg*.035*(1-i%2*1.6),-.03,-.01)); B.bluete(p,.045,sm(0xf3c6dc if sg>0 else 0xfaf4f6),5,(R.uniform(-.3,.3),-1,.1),sm(0xb52a72),R,1.25,.12)
    if k==1:
        topf(mat(0x8d9a96,.4)); 
        for i in range(17): a=R.uniform(0,6.28); r=R.uniform(0,.05); h=R.uniform(.38,.68); B.leaf((math.cos(a)*r,math.sin(a)*r,.14),(math.cos(a)*.16,math.sin(a)*.12,1),(math.cos(a+1.57),math.sin(a+1.57),.1),h,.05,sm(R.choice([0x3d5a34,0x567444,0x8c9a4e])),.03,5,lambda t:.75+.35*math.sin(math.pi*t) if t<.8 else (1-t)*4.8,.25)
    if k in(2,3):
        topf(mat([0xb4603c,0x3f5f78][k-2],.6)); n=150 if k==3 else 80
        for i in range(n): a=R.uniform(0,6.28); q=R.random()**.6; rr=.19*q; z=.17+R.uniform(0,.42 if k==3 else .22)*(1-.55*q); p=(math.cos(a)*rr,math.sin(a)*rr*.7,z); B.leaf(p,(math.cos(a),math.sin(a)*.8,R.uniform(-.1,.7)),(0,0,1),R.uniform(.06,.1),.055 if k==3 else .07,g[R.randrange(4)],.35)
        [B.halm((0,0,.14),(R.uniform(-.1,.1),R.uniform(-.06,.06),.45),.005,sm(0x5a4530),0,2) for _ in range(5)] if k==3 else None
        if k==2:
            for i in range(9): x=R.uniform(-.15,.15); z=R.uniform(.38,.56); B.halm((x*.3,0,.2),(x,-.05,z),.0035,g[1],0,2); [B.bluete((x+R.gauss(0,.022),-.06+R.gauss(0,.015),z+R.gauss(0,.018)),.024,sm(0xd0241f),5,(R.uniform(-.7,.7),-1,R.uniform(0,.9)),None,R) for _ in range(13)]
    if k==4:
        cyl(-.09,0,0,.055,.07,.1,mat(0xc77a4e,.6)); cyl(.09,0,0,.055,.065,.09,mat(0xe9e4d6,.4)); C=mat(0x4d7a45,.7); kugel(-.09,0,.2,.055,C,2.0); kugel(-.045,-.01,.24,.028,C,1.6)
        for i in range(60): a=R.uniform(0,6.28); z=R.uniform(.12,.30); r=.055*math.sqrt(max(0,1-((z-.2)/.11)**2)); B.halm((-.09+math.cos(a)*r,math.sin(a)*r,z),(-.09+math.cos(a)*(r+.015),math.sin(a)*(r+.015),z+.004),.0008,mat(0xe9e0c0),0,1)
        for j in range(3): [B.leaf((.09,0,.09+j*.01),(math.cos(a),math.sin(a),.5+j*.6),(0,0,1),.085-.015*j,.035,sm(0x86a88a),-.3,3,None,.2) for a in[i*.785+j*.4 for i in range(8)]]
    if k==5:
        topf(mat(0xe4d7bd,.5)); G=[sm(0x7ea84e),sm(0xc9d79a),sm(0x5f8f3c)]
        for i in range(70): a=R.uniform(0,6.28); B.leaf((0,0,.15),(math.cos(a),math.sin(a)*.6,R.uniform(.5,1.9)),(0,0,1),R.uniform(.22,.38),.016,G[R.randrange(3)],R.uniform(.7,1.5),7,lambda t:1-t*.85,.2)
    if k==6:
        G=mat(0x7fa8b8,.15); cyl(0,0,0,.05,.075,.12,G); cyl(0,0,.12,.075,.045,.1,G); 
        for i in range(12): a=R.uniform(0,6.28); x=math.cos(a)*R.uniform(.03,.15); y=math.sin(a)*.06; z=R.uniform(.4,.6); B.halm((0,0,.2),(x,y,z),.004,g[3],0,3); M=sm([0xe8b92c,0xd8482e,0xf0ece0][i%3]); [B.leaf((x,y,z),(math.cos(t)*.35,math.sin(t)*.35,1),(math.cos(t),math.sin(t),0),.075,.05,M,-.35,4,lambda t:math.sin(math.pi*min(1,.2+t*.72)),.25) for t in[j*1.047 for j in range(6)]]
        for i in range(12): a=R.uniform(0,6.28); B.leaf((0,0,.2),(math.cos(a)*.5,math.sin(a)*.4,1),(math.cos(a),math.sin(a),0),R.uniform(.18,.3),.035,g[R.randrange(4)],.35)
    if k==7:
        topf(mat(0x6f7f6a,.5),.1,.17)
        for i in range(13): a=R.uniform(0,6.28); h=R.uniform(.35,.72); x=math.cos(a)*R.uniform(.04,.13); y=math.sin(a)*.08; B.halm((0,0,.15),(x,y,h),.005,g[1],.02,4); B.leaf((x,y,h),(math.cos(a)*.7,-.6,-.35),(0,-.4,1),R.uniform(.13,.17),R.uniform(.12,.15),g[R.randrange(3)],.25,5,lambda t:math.sin(math.pi*min(1,.28+t*.72))**.6)
    B.fertig(); cam((0,-5,.45),(math.radians(90),0,0),0,ortho=1); c=bpy.context.scene.camera.data; c.sensor_fit='VERTICAL'; c.ortho_scale=.9; return rend(f'{TMP}/pfl{k}.png')
def kasten(k):   # Büschel 0,6 breit x 0,6 hoch, Erde bei z=0,16 (unten hängt über den Kastenrand)
    s=neu(512,512,48,True); R=random.Random(300+k); B=Blatt(); deko_licht(s,1.05); g=[sm(c) for c in(0x3f6b2c,0x4f8034,0x335a28,0x6a9a42)]
    def busch(n,W,H,L,Wd,z0=.16,h0=0,gg=g,hang=0):
        for i in range(n): a=R.uniform(0,6.28); q=R.random()**.55; x=math.cos(a)*W*q; y=math.sin(a)*.10*q; z=z0+h0+R.uniform(0,H)*(1-.6*q*q); B.leaf((x,y,z),(math.cos(a)*.8,math.sin(a)*.6-.5,R.uniform(-.1-hang,.6)),(0,0,1),R.uniform(L*.7,L*1.2),Wd*R.uniform(.8,1.2),R.choice(gg),.35)
    if k==0:   # Frühling: Stiefmütterchen/Primeln
        busch(210,.27,.10,.055,.035); F=[0xf2c417,0x6a3fa0,0xf6f2ea,0x8a4fb8,0xf0a01c]
        for i in range(52): x=R.uniform(-.26,.26); z=.22+R.uniform(0,.13)*(1-(x/.3)**2); c=R.choice(F); B.bluete((x,-.10+R.uniform(-.03,.03),z),R.uniform(.026,.034),sm(c),5,(R.uniform(-.5,.5),-1,R.uniform(.0,.5)),sm(0x3a1d50 if c!=0x6a3fa0 else 0xf2c417),R,1.35,.05)
    if k==1:   # Sommer: Geranien, vorn hängend
        busch(330,.27,.18,.07,.075,.14,0,g,.5); 
        for i in range(24): x=R.uniform(-.27,.27); z=(.30+R.uniform(0,.2)*(1-(x/.32)**2)) if i<16 else R.uniform(.08,.24); y=-.06-R.uniform(0,.05); B.halm((x*.6,0,.2),(x,y,z),.003,g[1],0,2); [B.bluete((x+R.gauss(0,.019),y+R.gauss(0,.012)-.01,z+R.gauss(0,.016)),.019,sm(R.choice([0xd2201c,0xe0342a,0xb81818])),5,(R.uniform(-.8,.8),-1,R.uniform(-.2,.9)),None,R) for _ in range(17)]
    if k==2:   # Herbst: Heidekraut, Chrysanthemen, Efeu
        for i in range(170): x=R.uniform(-.27,.27); h=R.uniform(.12,.24)*(1-.4*(x/.3)**2); y=R.uniform(-.08,.06); dx=x*.25+R.uniform(-.03,.03); p=Vector((x,y,.16)); q=Vector((x+dx,y-.03,.16+h)); B.halm(p,q,.0025,sm(0x55702f),0,2); M=sm(R.choice([0xd0569f,0xe07fbd,0xb04a98,0xf0c6de])); [B.leaf(p.lerp(q,R.uniform(.3,1.02)),(R.uniform(-1,1),-.8,R.uniform(-.2,.6)),(0,0,1),.022,.02,M,.2,2) for _ in range(26)]
        for i in range(9): x=R.uniform(-.24,.24); z=R.uniform(.2,.3); N=(R.uniform(-.4,.4),-1,.35); M=sm(R.choice([0xe9a51c,0xd9701c])); [B.bluete((x,-.13,z),.034-.007*j,M,13,N,None,R,.9,.15+.25*j) for j in range(4)]
        for i in range(60): x=R.uniform(-.28,.28); B.leaf((x,-.11,R.uniform(.02,.17)),(R.uniform(-.6,.6),-.4,-.8),(0,-1,.2),.05,.05,g[R.randrange(3)],.1,3,lambda t:(1-t)*1.1 if t>.25 else .5+t*1.5)
    if k==3:   # Winter: Tannenzweige mit roten Beeren
        G=[sm(0x2f5a36),sm(0x3d6f42),sm(0x4f8052)]
        for i in range(74): x=R.uniform(-.2,.2); d=Vector((x*2.6+R.uniform(-.6,.6),-.6,R.uniform(-.35,1.0))).normalized(); L=R.uniform(.15,.26); p=Vector((x,0,.17)); B.halm(p,p+d*L,.003,sm(0x5a4028),0,3); [B.leaf(p+d*L*t,(d+Vector((R.uniform(-1,1),R.uniform(-1,.3),R.uniform(-.8,.8)))*.9),(0,0,1),R.uniform(.02,.03),.005,G[R.randrange(3)],0,1,lambda t:1) for t in[j/70+.02 for j in range(68)]]
        for i in range(30): c=(R.uniform(-.22,.22),-.17,R.uniform(.12,.36)); kugel(c[0],c[1],c[2],.010,mat(0xb01818,.25))
    B.fertig(); cam((0,-5,.3),(math.radians(90),0,0),0,ortho=.6); return rend(f'{TMP}/kast{k}.png')
def randfarbe(im):   # Farbe über den Alpharand hinaus ziehen, sonst entstehen beim Verkleinern dunkle Säume
    a=np.asarray(im.convert('RGBA')).astype(np.float32); c=a[...,:3]*(a[...,3:]/255); w=a[...,3:]/255; A=a[...,3:].copy(); acc=c.copy(); ww=w.copy()
    for r in(1,2,4,8,16,32):
        for ax in(0,1): acc=acc+np.roll(acc,r,ax)*.5+np.roll(acc,-r,ax)*.5; ww=ww+np.roll(ww,r,ax)*.5+np.roll(ww,-r,ax)*.5
    f=acc/np.maximum(ww,1e-5); m=A/255; o=np.where(m>.02,a[...,:3],f); return Image.fromarray(np.concatenate([np.clip(o,0,255),A],-1).astype(np.uint8),'RGBA')
def teil(art,k,f):   # Zwischenbilder merken, damit Teile parallel gerechnet und am Ende zusammengesetzt werden (Aufruf mit Nummern: nur rechnen)
    p=f'{TMP}/fertig_{art}{k}.png'
    if NUR is not None or not os.path.exists(p): f(k).save(p)
    return Image.open(p)
def alle(art,n,f,off=0): return [(k,teil(art,k,f)) for k in range(n) if NUR is None or k+off in NUR]
if WAS in('alles','raum'):
    L=alle('raum',8,zimmer)
    if NUR is None:
        T=Image.new('RGB',(1024,512)); [T.paste(im,((k%4)*256,(k//4)*256)) for k,im in L]; T.save(OUT+'/hx_raum.png')
if WAS in('alles','deko'):
    A=alle('gard',4,gardine); B_=alle('pfl',8,pflanze,10); C_=alle('kast',4,kasten,20)
    if NUR is None:
        T=Image.new('RGBA',(1024,1024),(0,0,0,0))
        for k,im in A: T.paste(randfarbe(im.convert('RGBA')),(k*256,0))
        for k,im in B_: T.paste(randfarbe(im.convert('RGBA').resize((128,256),Image.LANCZOS)),(k*128,512))
        for k,im in C_: T.paste(randfarbe(im.convert('RGBA').resize((256,256),Image.LANCZOS)),(k*256,768))
        T.save(OUT+'/hx_deko.png')
