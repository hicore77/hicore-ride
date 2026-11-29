"""0.31.0: Bewegte Badegäste (Olbersdorfer See) aus MakeHuman-Daten (CC0).
Vier Körper (Frau/Mann mit Badekleidung, Frau/Mann unbekleidet für den FKK-Strand), je ca. 2.400 Dreiecke,
gemeinsame Textur 1024x512 (vier Felder 256x512). Statt fertiger Netze je Bild werden nur die Knochenmatrizen
je Bild gespeichert (Gehen, Brustschwimmen, Aufsetzen, Aufstehen, Bauchlage); das Spiel rechnet die Bilder beim
Laden einmal aus (lineares Skinning, 4 Gewichte je Punkt) und zeichnet alle Figuren als ein BatchedMesh.
Aufruf: MH=<makehuman/data> python3 bade_anim.py <props-ordner> [vorschauordner]
Benötigt: numpy, pillow, fast-simplification, xatlas (wie fkk_figuren.py)."""
import sys, os, json, math, struct, io
import numpy as np
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/anim'
PREV = sys.argv[2] if len(sys.argv) > 2 else None
_a = sys.argv; sys.argv = [_a[0], OUT]
import fkk_figuren as F
sys.argv = _a
M = F.M; BN = F.BN; rot = F.rot
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
SW, SH = 256, 512                      # Feld je Körper
BODIES = {   # Reihenfolge = Feld in der Textur
  'bw': dict(g=0, y=31, mu=0.5, we=0.47, skin=(228, 180, 148), hair=(74, 50, 32), hs='dutt', eye=(70, 95, 120), top=(28, 108, 168), slip=(28, 108, 168), tris=2400),
  'bm': dict(g=1, y=37, mu=0.6, we=0.53, skin=(212, 158, 122), hair=(58, 40, 26), hs='kurz', eye=(80, 62, 42), hose=(24, 38, 86), bart=0.2, tris=2400),
  'nw': dict(g=0, y=43, mu=0.48, we=0.56, skin=(220, 170, 138), hair=(122, 86, 52), hs='kurz_w', eye=(70, 55, 40), tris=2400),
  'nm': dict(g=1, y=52, mu=0.5, we=0.62, skin=(218, 168, 136), hair=(132, 122, 114), hs='kurz', eye=(80, 100, 120), bart=0.35, tris=2400),
}
KEYS = list(BODIES)

def mir(lst): return [((a[0], -a[1], -a[2]), d) for a, d in lst]
def both(name, lst, spec): spec[name + '.L'] = list(lst); spec[name + '.R'] = mir(lst)

# ---------------- Posen ----------------
def walk_spec(ph):
    s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
    sp = {}
    sp['upperleg01.L'] = [(X, -24 * s), (Z, -1.5)]; sp['upperleg01.R'] = mir([(X, 24 * s), (Z, -1.5)])
    sp['lowerleg01.L'] = [(X, 6 + 58 * max(0, c) ** 1.4)]; sp['lowerleg01.R'] = [(X, 6 + 58 * max(0, -c) ** 1.4)]
    sp['foot.L'] = [(X, -10 * max(0, c) + 14 * max(0, -s) * max(0, -c))]; sp['foot.R'] = [(X, -10 * max(0, -c) + 14 * max(0, s) * max(0, c))]
    sp['upperarm01.L'] = [(Z, -40), (X, 20 * s)]; sp['upperarm01.R'] = mir([(Z, -40)]) + [(X, -20 * s)]
    sp['lowerarm01.L'] = [(Y, 30 - 10 * max(0, -s))]; sp['lowerarm01.R'] = mir([(Y, 30 - 10 * max(0, s))])   # Ruhelage hat gebeugte Ellbogen: etwas strecken
    sp['spine03'] = [(Y, 4 * s)]; sp['spine05'] = [(X, 3)]; sp['neck02'] = [(X, 4), (Y, -3 * s)]
    return sp

def stand_spec():
    sp = {}; both('upperarm01', [(Z, -40), (X, -3)], sp); both('lowerarm01', [(Y, 6)], sp); both('upperleg01', [(Z, -1.5)], sp); sp['neck02'] = [(X, 4)]
    return sp

def lerpk(keys, ph):
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if a[0] <= ph <= b[0]:
            t = (ph - a[0]) / max(b[0] - a[0], 1e-9); t = t * t * (3 - 2 * t)
            return [x + (y - x) * t for x, y in zip(a[1:], b[1:])]
    return list(keys[-1][1:])

ARMK = [(0, 128, 6, 20), (0.15, 128, 6, 20), (0.42, 70, 18, 0), (0.6, 45, 35, -60), (0.72, 75, 30, -45), (0.9, 128, 6, 20), (1, 128, 6, 20)]   # Ruhelage der Arme ist eine A-Pose (ca. 48 Grad nach unten)
LEGK = [(0, 0, 5, 5, 40), (0.4, 0, 5, 5, 40), (0.62, -50, 25, 110, -25), (0.78, -20, 35, 30, -30), (0.92, 0, 5, 5, 40), (1, 0, 5, 5, 40)]
def swim_spec(ph):
    za, xa, el = lerpk(ARMK, ph); hp, ab, kn, ft = lerpk(LEGK, ph)
    sp = {}; both('upperarm01', [(Z, za), (X, xa)], sp); both('lowerarm01', [(Y, el)], sp)
    both('upperleg01', [(X, hp), (Z, ab)], sp); both('lowerleg01', [(X, kn)], sp); both('foot', [(X, ft)], sp)
    sp['neck01'] = [(X, -18)]; sp['neck02'] = [(X, -38)]; sp['head'] = [(X, -8)]
    return sp, 72 - 12 * math.sin(math.pi * min(1, max(0, (ph - 0.35) / 0.4)))

def swim_bob(ph): return 0.05 * math.sin(math.pi * min(1, max(0, (ph - 0.4) / 0.35)))

# ---------------- Matrizen ----------------
def local_rots(spec):
    loc = {}
    for b0, lst0 in spec.items():
        for b, lst in ([(b0[:-2] + '.L', lst0), (b0[:-2] + '.R', mir(lst0))] if b0.endswith('.S') else [(b0, lst0)]):
            Rm = np.eye(3)
            for ax, d in lst: Rm = rot(np.array(ax, float), d) @ Rm
            loc[b] = Rm
    return loc

def slerpR(A, B, t):
    def q(Rm):
        w = math.sqrt(max(0, 1 + Rm[0, 0] + Rm[1, 1] + Rm[2, 2])) / 2
        if w > 1e-4: return np.array([w, (Rm[2, 1] - Rm[1, 2]) / (4 * w), (Rm[0, 2] - Rm[2, 0]) / (4 * w), (Rm[1, 0] - Rm[0, 1]) / (4 * w)])
        i = int(np.argmax(np.diag(Rm))); j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(0, 1 + Rm[i, i] - Rm[j, j] - Rm[k, k])) * 2; v = np.zeros(4); v[1 + i] = s / 4
        v[0] = (Rm[k, j] - Rm[j, k]) / s; v[1 + j] = (Rm[j, i] + Rm[i, j]) / s; v[1 + k] = (Rm[k, i] + Rm[i, k]) / s; return v
    qa, qb = q(A), q(B)
    if np.dot(qa, qb) < 0: qb = -qb
    d = min(1, np.dot(qa, qb)); th = math.acos(d)
    qq = qa * (1 - t) + qb * t if th < 1e-4 else (qa * math.sin((1 - t) * th) + qb * math.sin(t * th)) / math.sin(th)
    w, x, y, z = qq / np.linalg.norm(qq)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])

def mix(locA, locB, t):
    return {b: slerpR(locA.get(b, np.eye(3)), locB.get(b, np.eye(3)), t) for b in set(locA) | set(locB)}

def globals_(S, loc):
    G = {}
    def g(n):
        if n in G: return G[n]
        h = S[n]['head']; R = loc.get(n, np.eye(3)); T = np.eye(4); T[:3, :3] = R; T[:3, 3] = h - R @ h
        p = S[n]['parent']; G[n] = (g(p) @ T) if p else T; return G[n]
    for n in S: g(n)
    return G

# Bildfolgen: Name -> Liste (lokale Drehungen, Kippwinkel um x, Verankerung)
def clips():
    LIE = local_rots(F.POSES['liegt']); SIT = local_rots(F.POSES['sitzt']); STD = local_rots(stand_spec()); BAU = local_rots(F.POSES['bauch'])
    C = {}
    C['gehen'] = [(local_rots(walk_spec(i / 12)), 0, 'boden') for i in range(12)]
    C['schwimmen'] = []
    for i in range(8):
        sp, lay = swim_spec(i / 8); C['schwimmen'].append((local_rots(sp), lay, ('wasser', swim_bob(i / 8))))
    C['aufsetzen'] = [(mix(LIE, SIT, t), -90 + 100 * t, 'boden') for t in np.linspace(0, 1, 5) ** 0.9]
    C['aufstehen'] = [(mix(SIT, STD, t), 10 - 10 * t, 'boden') for t in np.linspace(0, 1, 5)]
    C['bauch'] = [(BAU, 90, 'boden')]
    C['stehen'] = [(STD, 0, 'boden')]
    return C
CLIPINFO = {'gehen': dict(dur=1.08, loop=1), 'schwimmen': dict(dur=1.7, loop=1), 'aufsetzen': dict(dur=1.6, loop=0), 'aufstehen': dict(dur=1.3, loop=0), 'bauch': dict(dur=1, loop=0), 'stehen': dict(dur=1, loop=0)}

# ---------------- Körper ----------------
def body(key):
    B = dict(BODIES[key]); Bd = F.build_body(key, B); vm, ind, uv = F.make_uv(Bd)
    img = F.paint(Bd, vm, ind, uv, (SW, SH)); Bd.update(vm=vm, ind=ind, uv=uv, img=img)
    if B['hs'] == 'dutt': F.add_bun(Bd)
    # Netz in Textur-Form (UV-Nähte getrennt) + Haarknoten
    P = Bd['P'][vm]; N = F.vnormals(Bd['P'], Bd['F'])[vm]; W = Bd['W'][vm]; UV = uv.copy(); I = ind.reshape(-1, 3)
    if 'bun' in Bd:
        bp, bf, bw = Bd['bun']; o = len(P); bn = F.vnormals(bp, bf)
        P = np.concatenate([P, bp]); N = np.concatenate([N, bn]); W = np.concatenate([W, bw]); UV = np.concatenate([UV, np.tile(Bd['bun_uv'], (len(bp), 1))]); I = np.concatenate([I, bf + o])
    return dict(Bd=Bd, P=P, N=N, W=W, UV=UV, I=I, img=img, S=Bd['S'])

def main():
    os.makedirs(OUT, exist_ok=True)
    if PREV: os.makedirs(PREV, exist_ok=True)
    C = clips()
    moving = {'root'}
    for fr in C.values():
        for loc, _, _ in fr:
            for b, R in loc.items():
                if np.abs(R - np.eye(3)).max() > 1e-6: moving.add(b)
    bodies = {k: body(k) for k in KEYS}
    S0 = bodies[KEYS[0]]['S']
    def anc(n, S):
        while n not in moving: n = S[n]['parent']
        return n
    ML = sorted(moving, key=lambda n: BN.index(n) if n in BN else -1)
    print('bewegte Knochen', len(ML), ML, flush=True)
    tex = np.zeros((SH, SW * 4, 3), np.uint8)
    meshes = []; mats = []; info = {}
    for bi, k in enumerate(KEYS):
        b = bodies[k]; S = b['S']; W = b['W']
        Wc = np.zeros((len(W), len(ML)), np.float32)
        for j, n in enumerate(BN):
            if W[:, j].any(): Wc[:, ML.index(anc(n, S))] += W[:, j]
        top = np.argsort(-Wc, 1)[:, :4]; tw = np.take_along_axis(Wc, top, 1); tw /= np.maximum(tw.sum(1, keepdims=True), 1e-6)
        b['J'] = top.astype(np.uint8); b['Wt'] = tw.astype(np.float32)
        tex[:, bi * SW:(bi + 1) * SW] = b['img']
        UV = b['UV'].copy(); UV[:, 0] = (UV[:, 0] + bi) / 4; UV[:, 1] = 1 - UV[:, 1]; b['UVg'] = UV
        fm = {}
        for cn, fr in C.items():
            L = []
            for loc, lay, anch in fr:
                G = globals_(S, loc); Gm = np.stack([G[n] for n in ML])
                RL = np.eye(4); RL[:3, :3] = rot(X, lay) * 0.1
                Mm = RL @ Gm                                           # (nb,4,4)
                Ph = np.c_[b['P'], np.ones(len(b['P']))]
                Pp = np.zeros((len(Ph), 3))
                for q in range(4):
                    Mq = Mm[b['J'][:, q]]; Pp += b['Wt'][:, q:q + 1] * np.einsum('nij,nj->ni', Mq[:, :3, :], Ph)
                r = (Mm[ML.index('root')] @ np.r_[S['root']['head'], 1])[:3]
                if anch == 'boden': t = np.array([-r[0], -Pp[:, 1].min(), -r[2]])
                else:
                    nk = (Mm[ML.index(anc('neck03', S))] @ np.r_[S['neck03']['head'], 1])[:3]
                    t = np.array([-nk[0], -nk[1] + 0.02 + anch[1], -nk[2] - 0.15])
                Mm[:, :3, 3] += t; Pp += t
                L.append(Mm[:, :3, :].astype(np.float32))
                if PREV is not None and cn in ('gehen', 'schwimmen', 'aufsetzen', 'aufstehen', 'bauch'):
                    b.setdefault('prev', {}).setdefault(cn, []).append(Pp.copy())
            fm[cn] = np.stack(L)                                        # (nf,nb,3,4)
        b['fm'] = fm
        info[k] = dict(verts=len(b['P']), tris=len(b['I']))
        print(k, info[k], flush=True)
    # GLB: 4 Netze (Ruhelage in dm, Gewichte), gemeinsame Textur, Matrizen als Pufferansicht
    bin_ = bytearray(); bv = []; acc = []
    def add(arr, target=None, comp=5126, typ='VEC3', mm=False, cnt=None):
        nonlocal bin_
        while len(bin_) % 4: bin_ += b'\0'
        off = len(bin_); bb = arr.tobytes(); bin_ += bb
        bv.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(bb), **({'target': target} if target else {})})
        if typ is None: return len(bv) - 1
        a = {'bufferView': len(bv) - 1, 'componentType': comp, 'count': cnt or len(arr), 'type': typ}
        if mm: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
        acc.append(a); return len(acc) - 1
    prims = []; frames = {}
    for bi, k in enumerate(KEYS):
        b = bodies[k]
        pa = add(b['P'].astype(np.float32), 34962, 5126, 'VEC3', True); na = add(b['N'].astype(np.float32), 34962, 5126, 'VEC3'); ua = add(b['UVg'].astype(np.float32), 34962, 5126, 'VEC2')
        ja = add(b['J'], 34962, 5121, 'VEC4'); wa = add(b['Wt'], 34962, 5126, 'VEC4'); ia = add(b['I'].astype(np.uint16).ravel(), 34963, 5123, 'SCALAR')
        prims.append({'attributes': {'POSITION': pa, 'NORMAL': na, 'TEXCOORD_0': ua, 'JOINTS_0': ja, 'WEIGHTS_0': wa}, 'indices': ia, 'material': bi})
        fr = {}
        for cn in CLIPINFO:
            arr = b['fm'][cn]; fr[cn] = {'bv': add(arr.ravel(), None, typ=None), 'n': int(arr.shape[0])}
        frames[k] = fr
    bio = io.BytesIO(); Image.fromarray(tex).save(bio, 'JPEG', quality=88); jb = bio.getvalue()
    while len(bin_) % 4: bin_ += b'\0'
    off = len(bin_); bin_ += jb; bv.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(jb)}); img_bv = len(bv) - 1
    while len(bin_) % 4: bin_ += b'\0'
    js = {'asset': {'version': '2.0', 'generator': 'hicore bade_anim.py (MakeHuman CC0)'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(KEYS)))}],
          'nodes': [{'mesh': i, 'name': k} for i, k in enumerate(KEYS)], 'meshes': [{'name': k, 'primitives': [p]} for k, p in zip(KEYS, prims)],
          'accessors': acc, 'bufferViews': bv, 'buffers': [{'byteLength': len(bin_)}],
          'images': [{'bufferView': img_bv, 'mimeType': 'image/jpeg', 'name': 'zs_anim'}], 'textures': [{'source': 0, 'name': 'zs_anim', 'sampler': 0}],
          'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
          'materials': [{'name': 'anim_' + k, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': 0.75}} for k in KEYS],
          'extras': {'bones': ML, 'clips': CLIPINFO, 'frames': frames, 'bodies': KEYS}}
    j = json.dumps(js, separators=(',', ':')).encode()
    while len(j) % 4: j += b' '
    with open(f'{OUT}/zs_anim.glb', 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(bin_)))
        f.write(struct.pack('<II', len(j), 0x4E4F534A)); f.write(j)
        f.write(struct.pack('<II', len(bin_), 0x004E4942)); f.write(bin_)
    print('zs_anim.glb', os.path.getsize(f'{OUT}/zs_anim.glb'), 'Bytes', flush=True)
    if PREV:
        Image.fromarray(tex).save(f'{PREV}/anim_tex.png')
        T = {'t': tex}
        for k in KEYS:
            b = bodies[k]
            for cn, L in b.get('prev', {}).items():
                ims = []
                sel = L if len(L) <= 6 else L[::2]
                for Pp in sel:
                    pth = f'{PREV}/_f.png'; F.render([(Pp, b['N'], b['UVg'], b['I'], 't')], T, pth, W=200, H=260, yaw=1.2 if cn != 'schwimmen' else 0.9, pitch=0.15 if cn not in ('aufsetzen', 'bauch') else 0.45)
                    ims.append(Image.open(pth).copy())
                sheet = Image.new('RGB', (200 * len(ims), 260)); [sheet.paste(im, (i * 200, 0)) for i, im in enumerate(ims)]; sheet.save(f'{PREV}/{k}_{cn}.png')

if __name__ == '__main__':
    main()
