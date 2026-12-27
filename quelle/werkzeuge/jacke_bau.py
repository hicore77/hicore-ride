# 0.189.0 Regenjacke Stoffsimulation, Schritt 1: Jackenmesh aus der Fahrerfigur (Ruhelage) bauen.
# Bereich = Maske kleid.png Kanal B (Jacke), vorn in der Mitte aufgetrennt (Reißverschluss), in Blender gleichmäßig neu vernetzt.
# Jeder Jackenpunkt wird an das nächste Körperdreieck gebunden (Dreieck + baryzentrisch), damit die getragene Form je Bild aus den Körperpunkten folgt.
# Aufruf: /tmp/bv/bin/python jacke_bau.py /tmp/jkcap /pfad/kleid.png /tmp/jk/mesh.npz
import sys, json, numpy as np
from PIL import Image
import bpy, bmesh

cap, maskf, outf = sys.argv[1], sys.argv[2], sys.argv[3]
d = json.load(open(cap + '/rest.json'))
P = np.array(d['rest'], np.float64).reshape(-1, 3); U = np.array(d['uv']).reshape(-1, 2); I = np.array(d['idx']).reshape(-1, 3)
im = np.array(Image.open(maskf).convert('RGB')); H, W, _ = im.shape
ux = np.clip((U[:, 0] % 1) * W, 0, W - 1).astype(int); uy = np.clip((U[:, 1] % 1) * H, 0, H - 1).astype(int)
Bm = im[uy, ux, 2] / 255.0
F = I[(Bm[I] > 0.5).all(1)]
# Punkte an UV-Nähten liegen doppelt (gleiche Lage) → zusammenführen, sonst zerfällt der Stoff in Inseln
key = np.round(P * 1e5).astype(np.int64); _, canon_idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
canon = canon_idx[inv.ravel()]; F = canon[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
print('nach Zusammenführen', len(np.unique(F)), 'Punkte')
print('Jackendreiecke', len(F))
# vorn in der Mitte auftrennen: Punkte, die vorn (z>0) an Dreiecken beider Seiten hängen, für die +x-Seite doppeln
C = P[F].mean(1)
front = (C[:, 2] > 0.0) & (np.abs(C[:, 0]) < 0.12) & (C[:, 1] > 0.93)
pos = list(map(tuple, P)); remap = {}
F2 = F.copy()
side = np.sign(C[:, 0])
vneg = set(F[front & (side < 0)].ravel());
for fi in np.where(front & (side > 0))[0]:
    for k in range(3):
        v = F[fi, k]
        if v in vneg:
            if v not in remap: remap[v] = len(pos); pos.append(tuple(P[v]))
            F2[fi, k] = remap[v]
print('Naht-Punkte gedoppelt', len(remap))
# Blender: Netz bauen, unbenutzte Punkte weg, reduzieren
used = np.unique(F2); m = -np.ones(len(pos), int); m[used] = np.arange(len(used))
V = np.array(pos)[used]; FF = m[F2]
me = bpy.data.meshes.new('jk'); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in FF]); me.update()
ob = bpy.data.objects.new('jk', me); bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob
# 0.351.0: gleichmäßiges Netz (isotrop, Kantenlänge LZ) statt Reduzieren: teilen, zusammenziehen, Kanten drehen, glätten, zurück auf die Haut. Vorher gab es Dreiecke mit 12 cm langen Kanten, der Stoff wirkte brettartig.
from mathutils.bvhtree import BVHTree
from mathutils import Vector
LZ = float(sys.argv[4]) if len(sys.argv) > 4 else 0.02
bm = bmesh.new(); bm.from_mesh(me); bd = [e for e in bm.edges if e.is_boundary]
r = bmesh.ops.holes_fill(bm, edges=bd, sides=12); bmesh.ops.triangulate(bm, faces=r['faces']); print('Löcher gefüllt', len(r['faces']))   # kleine Löcher der Maske (Logo o. ä.)
bvh = BVHTree.FromBMesh(bm)
def rand(n):   # Randlinien glätten (Saum, Bündchen, Kragen, Reißverschluss)
    for _ in range(n):
        neu = {}
        for v in bm.verts:
            if not v.is_boundary: continue
            nb = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(nb) == 2: neu[v] = v.co * 0.5 + (nb[0] + nb[1]) * 0.25
        for v, c in neu.items(): v.co = c
rand(8)
for it in range(9):
    lang = [e for e in bm.edges if e.calc_length() > LZ * 1.35]
    if lang: bmesh.ops.subdivide_edges(bm, edges=lang, cuts=1, use_grid_fill=False); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    kurz = sorted([e for e in bm.edges if e.calc_length() < LZ * 0.72], key=lambda e: e.calc_length()); weg = set(); wahl = []
    for e in kurz:
        a, b2 = e.verts
        if a in weg or b2 in weg or (a.is_boundary != b2.is_boundary) or (a.is_boundary and not e.is_boundary): continue
        weg.update(a2 for v in (a, b2) for a2 in [v] + [k.other_vert(v) for k in v.link_edges]); wahl.append(e)
    if wahl: bmesh.ops.collapse(bm, edges=wahl)
    bmesh.ops.dissolve_degenerate(bm, dist=LZ * 0.05, edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.beautify_fill(bm, faces=bm.faces[:], edges=[e for e in bm.edges if not e.is_boundary], method='AREA')
    for _ in range(3):
        neu = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in bm.verts if not v.is_boundary and v.link_edges}
        for v, c in neu.items(): v.co = v.co * 0.4 + c * 0.6
    rand(1)
    for v in bm.verts:
        q = bvh.find_nearest(v.co)
        if q[0] is not None: v.co = q[0]
rand(2); bm.verts.index_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
JV = np.array([v.co[:] for v in bm.verts]); JF = np.array([[v.index for v in f.verts] for f in bm.faces if len(f.verts) == 3])
kl = np.concatenate([np.linalg.norm(JV[JF[:, i]] - JV[JF[:, (i + 1) % 3]], axis=1) for i in range(3)]); print('Jacke Punkte', len(JV), 'Dreiecke', len(JF), 'Kanten 1/50/99/100 %', np.percentile(kl, [1, 50, 99, 100]).round(4))
# Bindung an das nächste Körperdreieck (nur Jackendreiecke des Körpers)
A, B, Cc = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
def closest(p):
    ab, ac, ap = B - A, Cc - A, p - A
    d00 = (ab * ab).sum(1); d01 = (ab * ac).sum(1); d11 = (ac * ac).sum(1); d20 = (ap * ab).sum(1); d21 = (ap * ac).sum(1)
    den = d00 * d11 - d01 * d01 + 1e-12; v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den
    v = np.clip(v, 0, 1); w = np.clip(w, 0, 1); s = v + w; over = s > 1; v[over] /= s[over]; w[over] /= s[over]
    q = A + ab * v[:, None] + ac * w[:, None]; dd = ((q - p) ** 2).sum(1); k = dd.argmin()
    return k, 1 - v[k] - w[k], v[k], w[k], dd[k] ** 0.5
bind = np.zeros((len(JV), 4)); tri = np.zeros(len(JV), int); dmax = 0
for i, p in enumerate(JV):
    k, a, b, c, dist = closest(p); tri[i] = k; bind[i] = (a, b, c, 0); dmax = max(dmax, dist)
print('größter Abstand Bindung', dmax)
np.savez(outf, V=JV, F=JF, bodyTri=F[tri], bary=bind[:, :3], rest=P, bodyF=I)
print('gespeichert', outf)
