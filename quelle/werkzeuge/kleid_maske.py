"""0.169.0 Fahrerkleidung: Maske im UV-Raum der Fahrerfigur (rider.glb) erzeugen.
R = Haut an Ober-/Unterarm (Armlinge), G = Haut an Ober-/Unterschenkel (Beinlinge), B = Trikot/Schulter/Arm oberhalb des Bundes (Jacke).
Region aus den Skin-Gewichten je Ecke (baryzentrisch gerastert), Haut aus der Hautfarbe der Grundtextur rtex/base2.jpg.
Aufruf: python3 werkzeuge/kleid_maske.py [ausgabe.png]   (Standard rtex/kleid.png)"""
import sys, os, json, struct
import numpy as np
from PIL import Image, ImageFilter
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'

def load(p):
    b = open(p, 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+l])
    bl = struct.unpack('<I', b[20+l:24+l])[0]; B = b[28+l:28+l+bl]
    CT = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    def acc(i):
        a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]; o = bv.get('byteOffset', 0)+a.get('byteOffset', 0)
        dt = CT[a['componentType']]; n = NC[a['type']]; st = bv.get('byteStride'); isz = np.dtype(dt).itemsize*n
        if st and st != isz: arr = np.frombuffer(B, np.uint8, a['count']*st, o).reshape(a['count'], st)[:, :isz].copy().view(dt).reshape(a['count'], n)
        else: arr = np.frombuffer(B, dt, a['count']*n, o).reshape(a['count'], n)
        if a.get('normalized'): arr = arr.astype(np.float32)/np.iinfo(dt).max
        return arr.astype(np.float32) if dt == np.float32 or a.get('normalized') else arr
    p = j['meshes'][0]['primitives'][0]; at = p['attributes']
    d = {k: acc(v) for k, v in at.items()}; d['idx'] = acc(p['indices']).reshape(-1, 3).astype(np.int64)
    d['joints'] = [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    return d

def raster_uv(uv, T, vals, S):
    """vals: (N,C) je Ecke -> (S,S,C) baryzentrisch interpoliert, dazu Belegung"""
    C = vals.shape[1]; out = np.zeros((S, S, C), np.float32); cov = np.zeros((S, S), bool)
    px = uv[:, 0]*S; py = uv[:, 1]*S
    for t in T:
        x0, x1, x2 = px[t]; y0, y1, y2 = py[t]
        xa = int(max(0, np.floor(min(x0, x1, x2)))); xb = int(min(S-1, np.ceil(max(x0, x1, x2))))
        ya = int(max(0, np.floor(min(y0, y1, y2)))); yb = int(min(S-1, np.ceil(max(y0, y1, y2))))
        den = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if xb < xa or yb < ya or abs(den) < 1e-12: continue
        gx, gy = np.meshgrid(np.arange(xa, xb+1)+0.5, np.arange(ya, yb+1)+0.5)
        a = ((y1-y2)*(gx-x2)+(x2-x1)*(gy-y2))/den; b = ((y2-y0)*(gx-x2)+(x0-x2)*(gy-y2))/den; c = 1-a-b
        e = -0.02  # Pixel an den Kanten mitnehmen
        m = (a >= e) & (b >= e) & (c >= e)
        if not m.any(): continue
        v = a[..., None]*vals[t[0]]+b[..., None]*vals[t[1]]+c[..., None]*vals[t[2]]
        o = out[ya:yb+1, xa:xb+1]; o[m] = v[m]; cov[ya:yb+1, xa:xb+1] |= m
    return out, cov

def build(S=1024):
    d = load(D+'rider.glb'); P = d['POSITION']; uv = d['TEXCOORD_0']; T = d['idx']; J = d['JOINTS_0']; W = d['WEIGHTS_0']; names = d['joints']
    def gw(ns):
        ids = [names.index(n) for n in ns]; return sum(W[:, k]*np.isin(J[:, k], ids) for k in range(4))
    arm = gw(['LeftArm', 'LeftForeArm', 'RightArm', 'RightForeArm'])
    leg = gw(['LeftUpLeg', 'LeftLeg', 'RightUpLeg', 'RightLeg'])
    neck = gw(['neck', 'Head', 'head_end', 'headfront'])
    y = P[:, 1]
    up = gw(['Spine02', 'Spine01', 'Spine', 'LeftShoulder', 'RightShoulder', 'Hips']) + arm + neck*np.clip((1.575-y)/0.02, 0, 1)   # Kragen
    hand = gw(['LeftHand', 'RightHand']); x = np.abs(P[:, 0])
    jac = np.clip(1-hand*1.5, 0, 1)*np.clip((1.575-y)/0.02, 0, 1)
    ax = np.clip((x-0.19)/0.02, 0, 1)                       # Armhaut erst außerhalb der Schulter (keine Flecken auf dem Trikot)
    vals = np.stack([np.clip(arm*1.2, 0, 1)*ax, np.clip(leg*1.2, 0, 1), jac, np.clip(neck*1.2, 0, 1), y], 1)
    R, cov = raster_uv(uv, T, vals, S)
    base = np.asarray(Image.open(D+'rtex/base2.jpg').convert('RGB').resize((S, S), Image.BILINEAR), np.float32)/255
    r, g, b = base[..., 0], base[..., 1], base[..., 2]; mx = base.max(-1); mn = base.min(-1); sat = (mx-mn)/np.maximum(mx, 1e-3)
    hue = np.where(mx == r, ((g-b)/np.maximum(mx-mn, 1e-3)) % 6, 0)*60
    skin = ((mx == r) & (hue > 3) & (hue < 40) & (sat > 0.14) & (sat < 0.66) & (mx > 0.28)).astype(np.float32)
    # Löcher (Falten, Schatten) schließen, Ausreißer entfernen
    sk = Image.fromarray((skin*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    sk = sk.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    skin = np.asarray(sk, np.float32)/255
    armW = R[..., 0]*skin; legW = R[..., 1]*skin
    hem = np.clip((R[..., 4]-0.945)/0.006, 0, 1)            # Jackenbund je Pixel aus der Höhe (scharf, knapp über der Hose)
    jr = Image.fromarray((np.clip(R[..., 2]*1.6, 0, 1)*hem*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    jr = np.asarray(jr, np.float32)/255*cov
    skT = skin*np.clip(np.maximum(R[..., 0], R[..., 3])*1.5, 0, 1)   # Haut nur an Arm/Hals, Rumpf ist immer Trikot
    jac = np.maximum(jr*(1-skT), armW)               # Jacke: Trikot + Armhaut
    out = np.stack([armW, legW, jac], -1)
    out[~cov] = 0
    # Rand (Atlas-Fugen) nach außen auffüllen, damit Mip-Stufen nicht ausfransen
    img = Image.fromarray((np.clip(out, 0, 1)*255).astype(np.uint8))
    covI = Image.fromarray((cov*255).astype(np.uint8))
    for _ in range(4):
        dil = img.filter(ImageFilter.MaxFilter(3)); a = np.asarray(img).copy(); dd = np.asarray(dil); c = np.asarray(covI) > 0
        a[~c] = dd[~c]; img = Image.fromarray(a); covI = covI.filter(ImageFilter.MaxFilter(3))
    return img

if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else D+'rtex/kleid.png'
    im = build(); im.save(o, optimize=True); print(o, os.path.getsize(o), 'Bytes')
