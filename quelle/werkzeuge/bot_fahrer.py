"""0.317.0 Bots mit der Figur des Fahrers: Kleidungsmaske und Fernstufen aus rider.glb.
rtex/bot.png (512²): R = Trikot (0 = keins, sonst Faltenhelligkeit 0,45..1), G = Helm (weiße Schale, Helligkeit), B = Socken/Schuhe (Helligkeit).
rtex/bot_lod.bin: Stufe 1 = kürzere Dreiecksliste auf denselben Eckpunkten (Texturen bleiben), Stufe 2 = eigene kleine Eckpunktliste (Verweis auf Eckpunkt im Original,
Farbe und Maske je Eckpunkt, keine Texturen). Aufbau: 'BL01', u32 n1, nV, n2, dann u16 idx1[n1], u16 src[nV], u16 idx2[n2] (je auf 4 Byte aufgefüllt), u8 farbe[nV*4], u8 maske[nV*4].
Braucht node und das npm-Paket meshoptimizer: MO=/pfad/node_modules/meshoptimizer python3 werkzeuge/bot_fahrer.py"""
import os, struct, subprocess, tempfile
import numpy as np
from PIL import Image, ImageFilter
import kleid_maske as K
D = K.D; N1 = int(os.environ.get('N1', 10000)); N2 = int(os.environ.get('N2', 2600))

NODE = r"""
const fs=require('fs'), [,,mo,dir,n1,n2]=process.argv; import('file://'+mo+'/meshopt_simplifier.js').then(async({MeshoptSimplifier:S})=>{ await S.ready;
 const rd=(f,T)=>{ const b=fs.readFileSync(dir+'/'+f); return new T(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)); }, P=rd('p.bin',Float32Array), A=rd('a.bin',Float32Array), I=rd('i.bin',Uint32Array);
 const nA=A.length/(P.length/3), W=Array(nA).fill(0.4);
 const a=S.simplify(I,P,3,+n1*3,0.02,[]); const b=S.simplifyWithAttributes(I,P,3,A,nA,W,null,+n2*3,0.2,['Permissive']);
 fs.writeFileSync(dir+'/o1.bin',Buffer.from(new Uint32Array(a[0]).buffer)); fs.writeFileSync(dir+'/o2.bin',Buffer.from(new Uint32Array(b[0]).buffer)); console.log('Stufe 1',a[0].length/3,'Fehler',a[1].toFixed(4),'| Stufe 2',b[0].length/3,b[1].toFixed(4)); });
"""

def masks(d, S=1024):
    P = d['POSITION']; uv = d['TEXCOORD_0']; J = d['JOINTS_0']; W = d['WEIGHTS_0']; names = d['joints']
    gw = lambda ns: sum(W[:, k]*np.isin(J[:, k], [names.index(n) for n in ns]) for k in range(4))
    head = gw(['Head', 'head_end', 'headfront', 'neck']); foot = gw(['LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase'])
    R, cov = K.raster_uv(uv, d['idx'], np.stack([head, foot, P[:, 1], np.abs(P[:, 0])], 1), S)
    base = np.asarray(Image.open(D+'rtex/base2.jpg').convert('RGB').resize((S, S), Image.BILINEAR), np.float32)/255
    kl = np.asarray(Image.open(D+'rtex/kleid.png').convert('RGB').resize((S, S), Image.BILINEAR), np.float32)/255
    mx, mn = base.max(-1), base.min(-1); lin = base**2.2; lum = lin @ np.array([.3, .59, .11], np.float32)
    clean = lambda m, a, b: np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MinFilter(a)).filter(ImageFilter.MaxFilter(b)), np.float32)/255
    # Trikot: Jackenbereich ohne Armhaut; Falten aus der Helligkeit des Orange, sonst glatt
    jer = np.clip(kl[..., 2]-kl[..., 0], 0, 1)*(R[..., 3] < 0.35)   # 0.363.1: hinter dem kurzen Ärmel kein Trikot (sonst farbiger Fleck am Handschuh)
    orange = np.clip(((base[..., 0]-base[..., 2])/np.maximum(mx, 1e-3)-0.7)/0.15, 0, 1)*(base[..., 0] > 0.4)
    ol = np.median(lum[(orange > 0.9) & (jer > 0.9)]); fold = np.clip(lum/ol, 0.45, 1.05)/1.05; fold = np.where(orange > 0.5, fold, 0.93)
    fold = np.asarray(Image.fromarray((fold*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)), np.float32)/255
    white = np.clip((mn-0.30)/0.12, 0, 1)*np.clip((0.22-(mx-mn)/np.maximum(mx, 1e-3))/0.06, 0, 1)
    hel = clean(white*(R[..., 0] > 0.5)*(R[..., 2] > 1.60), 3, 5); sho = clean(white*(R[..., 1] > 0.5)*(R[..., 2] < 0.42), 3, 5)
    f = lambda m: m*np.clip(mx, 0.3, 1)
    out = np.stack([jer*fold, f(hel), f(sho)], -1); out[~cov] = 0
    img = Image.fromarray((np.clip(out, 0, 1)*255).astype(np.uint8)); c = Image.fromarray((cov*255).astype(np.uint8))
    for _ in range(4):
        dil = np.asarray(img.filter(ImageFilter.MaxFilter(3))); a = np.asarray(img).copy(); k = np.asarray(c) > 0; a[~k] = dil[~k]; img = Image.fromarray(a); c = c.filter(ImageFilter.MaxFilter(3))
    return img, base, kl

def main():
    d = K.load(D+'rider.glb'); P, uv = d['POSITION'], d['TEXCOORD_0']; img, base, kl = masks(d)
    img.resize((512, 512), Image.BOX).save(D+'rtex/bot.png', optimize=True)
    # Farbe/Maske je Eckpunkt: Mittel über die Umgebung im Atlas
    S = 1024; blur = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).filter(ImageFilter.BoxBlur(2)), np.float32)/255
    u = np.clip((uv*S).astype(int), 0, S-1); B, M, L = blur(base), blur(np.asarray(img, np.float32)/255), blur(kl)
    col = B[u[:, 1], u[:, 0]]; mk = M[u[:, 1], u[:, 0]]; kk = L[u[:, 1], u[:, 0]]
    tmp = tempfile.mkdtemp(); w = lambda f, a, t: np.asarray(a, t).tofile(tmp+'/'+f)
    # gleiche Lage (Atlas-Naht) gleiche Eigenschaften, damit die Vereinfachung darüber hinweg darf
    _, inv = np.unique(np.round(P*2e4).astype(np.int64), axis=0, return_inverse=True); inv = inv.reshape(-1); n = inv.max()+1; cnt = np.bincount(inv, minlength=n)[:, None]
    avg = lambda a: (np.stack([np.bincount(inv, a[:, k], n) for k in range(a.shape[1])], 1)/cnt)[inv]
    region = np.concatenate([avg((mk > 0.3).astype(np.float32)), avg(kk[:, :2]), avg(col)*0.5], 1)
    w('p.bin', P, np.float32); w('a.bin', region, np.float32); w('i.bin', d['idx'].reshape(-1), np.uint32)
    open(tmp+'/s.cjs', 'w').write(NODE); print(subprocess.run(['node', tmp+'/s.cjs', os.environ['MO'], tmp, str(N1), str(N2)], capture_output=True, text=True, check=True).stdout.strip())
    i1 = np.fromfile(tmp+'/o1.bin', np.uint32); i2 = np.fromfile(tmp+'/o2.bin', np.uint32)
    # Stufe 2: Ecken gleicher Lage zusammenlegen
    first = np.full(n, -1, np.int64); g = inv[i2]; ug = np.unique(g); rep = np.zeros(n, np.int64); rep[inv[::-1]] = np.arange(len(P))[::-1]; first[ug] = np.arange(len(ug)); src = rep[ug]; idx2 = first[g].reshape(-1, 3)
    idx2 = idx2[(idx2[:, 0] != idx2[:, 1]) & (idx2[:, 1] != idx2[:, 2]) & (idx2[:, 0] != idx2[:, 2])].reshape(-1)
    c2 = avg(col)[src]; m2 = np.concatenate([avg(mk)[src], np.zeros((len(src), 1))], 1); c2 = np.concatenate([c2, avg(kk[:, :1])[src]], 1); m2[:, 3] = avg(kk[:, 1:2])[src][:, 0]   # Farbe.a = Armhaut, Maske.a = Beinhaut
    pad = lambda b: b+b'\0'*(-len(b) % 4); u8 = lambda a: pad((np.clip(a, 0, 1)*255+0.5).astype(np.uint8).tobytes()); u16 = lambda a: pad(np.asarray(a, np.uint16).tobytes())
    b = b'BL01'+struct.pack('<III', len(i1), len(src), len(idx2))+u16(i1)+u16(src)+u16(idx2)+u8(c2)+u8(m2); open(D+'rtex/bot_lod.bin', 'wb').write(b)
    print('bot_lod.bin', len(b), 'Bytes, Stufe 1', len(i1)//3, 'Stufe 2', len(idx2)//3, 'Dreiecke', len(src), 'Ecken | bot.png', os.path.getsize(D+'rtex/bot.png'))

if __name__ == '__main__': main()
