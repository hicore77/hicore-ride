"""blender -b -P zeig.py -- AUS.png kam(x,y,z) ziel fov  datei.pkl:schluessel ..."""
import bpy,sys,pickle,numpy as np,math
from mathutils import Vector,Matrix
def szene(res=(900,700),samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=samples; s.cycles.use_denoising=False
    try: s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception: s.cycles.use_denoising=False
    s.render.resolution_x,s.render.resolution_y=res; s.view_settings.view_transform='Filmic' if False else 'Standard'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.70,.82,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
    l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.03; o=bpy.data.objects.new('s',l); o.rotation_euler=(math.radians(38),math.radians(22),0); s.collection.objects.link(o); return s
B2B=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))   # Rad (y oben) -> Blender (z oben)
def b(v): return (v[0],-v[2],v[1])
def netz(n,V,F,N=None,U=None,mat=None,C=None,quad=False):
    me=bpy.data.meshes.new(n); me.from_pydata([b(v) for v in V],[],[tuple(int(i) for i in f) for f in F]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if U is not None:
        l=me.uv_layers.new(name='UVMap'); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.asarray(U)[vi].astype(np.float32).ravel())
    if C is not None:
        for nm,k in (('col',C[:,:3]),('rm',np.c_[C[:,3:5],np.zeros(len(C))])):
            at=me.color_attributes.new(nm,'FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[k,np.ones(len(k))].astype(np.float32).ravel())
    o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def mat(n,col=(.8,.5,.4),rough=.5,metal=0,img=None,vc=False,sss=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    if vc:
        a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; t.links.new(a.outputs['Color'],p.inputs['Base Color']); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='rm'; s=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(a.outputs['Color'],s.inputs[0]); t.links.new(s.outputs[0],p.inputs['Roughness']); t.links.new(s.outputs[1],p.inputs['Metallic'])
    if img: i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(img); t.links.new(i.outputs[0],p.inputs['Base Color'])
    return m
def kamera(p,z,fov,roll=0):
    c=bpy.data.cameras.new('c'); c.angle=math.radians(fov); c.clip_start=.01; o=bpy.data.objects.new('c',c); o.location=b(p); d=Vector(b(z))-Vector(b(p)); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; return o
def bild(aus): bpy.context.scene.render.filepath=aus; bpy.context.scene.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
def cockpit(D,spiegeln=True):
    M=mat('vc',vc=True)
    for k in ('tape','rub','hart'):
        d=D[k]
        if d is None: continue
        netz(k,d['V'],d['F'],U=d['U'],C=d['C'],mat=M)
        if spiegeln: netz(k+'R',d['V']*[-1,1,1],d['F'][:,::-1],U=d['U'],C=d['C'],mat=M)
