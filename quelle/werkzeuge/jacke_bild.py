# 0.189.0 Prüfbilder der Jacken-Simulation mit Blender (Workbench): Körper + Jacke zu gewählten Bildern, mehrere Ansichten nebeneinander.
# Aufruf: /tmp/bv/bin/python jacke_bild.py /tmp/jkcap /tmp/jk/sim.npz /tmp/jk/bild.png 4.0,6.0,8.0,9.5,11.0
import sys, json, numpy as np, bpy, math
from PIL import Image
cap, simf, outp = sys.argv[1], sys.argv[2], sys.argv[3]; tts = [float(t) for t in sys.argv[4].split(',')]
views = sys.argv[5].split(',') if len(sys.argv) > 5 else ['seite', 'hinten']
S = np.load(simf); X, F, f0, ttA = S['X'], S['F'], int(S['f0']), S['tt']
R = json.load(open(cap + '/rest.json')); NB = R['n']; BF = np.array(R['idx']).reshape(-1, 3)
raw = np.memmap(cap + '/frames.bin', dtype=np.float32, mode='r')
g2b = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = False   # Cloud ohne GPU: Cycles auf der CPU
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.8, 0.88, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 0.9
sc.render.resolution_x = 420; sc.render.resolution_y = 520; sc.render.film_transparent = False
def mk(name, P, Fc, col):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in g2b(P)], [], [tuple(int(i) for i in f) for f in Fc]); me.update()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    mt = bpy.data.materials.new(name); mt.use_nodes = True; bs = mt.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value = col; bs.inputs['Roughness'].default_value = 0.8
    me.materials.append(mt); [setattr(p, 'use_smooth', True) for p in me.polygons]; return ob
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.5; sun.rotation_euler = (0.7, 0.3, 0.8); sc.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 40
VIEW = {'seite': (-1.9, 0.6, 1.35), 'hinten': (-0.9, -1.9, 1.6), 'vorn': (-0.8, 1.9, 1.4), 'links': (1.9, 0.3, 1.35)}
tiles = []
for tt in tts:
    k = int(np.argmin(np.abs(ttA - tt))); f = f0 + k
    P = np.asarray(raw[f * NB * 3:(f + 1) * NB * 3]).reshape(NB, 3)
    for o in list(bpy.data.objects):
        if o.name not in ('cam', 'sun'): bpy.data.objects.remove(o)
    mk('body', P, BF, (0.8, 0.62, 0.5, 1)); mk('jk', X[k], F, (0.08, 0.09, 0.11, 1))
    row = []
    for v in views:
        cam.location = VIEW[v]; tgt = np.array([0, 0.0, 1.15]); d = tgt - np.array(VIEW[v])
        cam.rotation_mode = 'XYZ'; cam.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi / 2)
        fn = '/tmp/jk/_t.png'; sc.render.filepath = fn; bpy.ops.render.render(write_still=True); row.append(Image.open(fn).convert('RGB'))
    tiles.append(row)
W, Hh = 420, 520; im = Image.new('RGB', (W * len(tts), Hh * len(views)), 'white')
for i, row in enumerate(tiles):
    for j, t in enumerate(row): im.paste(t, (i * W, j * Hh))
im.save(outp); print('Bild', outp)
