import bpy,sys,pickle,numpy as np,time
from mathutils import Matrix
D=pickle.load(open('/tmp/arm/stoff_ein.pkl','rb')); n=sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; b=lambda V:np.c_[V[:,0],-V[:,2],V[:,1]].astype(np.float32)
s.frame_start=1; s.frame_end=45
def mach(nm,V,F):
    me=bpy.data.meshes.new(nm); me.from_pydata(b(V).tolist(),[],F.tolist()); o=bpy.data.objects.new(nm,me); s.collection.objects.link(o); return o
kb=mach('k',D['koerper'][-1],D['FK']); c=kb.modifiers.new('c','COLLISION'); kb.collision.thickness_outer=.0015; kb.collision.thickness_inner=.02; kb.collision.cloth_friction=8
g=D['kleid'][n]; o=mach('g',g['K'][-1],g['F']); o.shape_key_add(name='B'); rk=o.shape_key_add(name='ruhe'); rk.data.foreach_set('co',b(g['rest']).ravel()); vg=o.vertex_groups.new(name='pin'); [vg.add([int(i)],1.0,'REPLACE') for i in np.where(g['pin']>0)[0]]
m=o.modifiers.new('cl','CLOTH'); st=m.settings; st.quality=6; st.vertex_group_mass='pin'; st.rest_shape_key=rk; jk=n=='jacke'
st.mass=.18 if not jk else .22; st.tension_stiffness=22 if not jk else 30; st.compression_stiffness=12 if not jk else 22; st.shear_stiffness=6 if not jk else 9; st.bending_stiffness=1.2 if not jk else 1.6; st.tension_damping=8; st.compression_damping=8; st.shear_damping=6; st.bending_damping=.6; st.air_damping=3; st.shrink_min=.0 if not jk else -.015; st.effector_weights.gravity=.5
m.collision_settings.collision_quality=3; m.collision_settings.distance_min=.0016; m.collision_settings.use_self_collision=True; m.collision_settings.self_distance_min=.0022; m.point_cache.frame_start=1; m.point_cache.frame_end=s.frame_end
t=time.time(); 
for f in range(1,s.frame_end+1): s.frame_set(f)
dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).data; V=np.empty(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',V); V=V.reshape(-1,3); X=np.c_[V[:,0],V[:,2],-V[:,1]]; pickle.dump(X,open(f'/tmp/arm/stoff_{n}.pkl','wb')); print('SIM',n,round(time.time()-t,1),'s',np.abs(X-g['K'][-1]).max(),np.linalg.norm(X-g['K'][-1],axis=1).mean())
