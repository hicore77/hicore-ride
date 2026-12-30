"""Trikots direkt auf die Fahrerfigur zeichnen: Farbe je Bildpunkt aus der Lage am Körper (Ruhelage von rider.glb), nicht mehr über ein flaches Vorder- und Rückenbild (gen_jerseys.py).
Damit laufen Ringe, Karos und Punkte ohne Naht um den Körper, und Bund, Kragen und Ärmelkante sind sauber. Keine Logos und keine Namen echter Mannschaften.
Aufruf:  python3 -m venv --system-site-packages /tmp/bv && /tmp/bv/bin/pip install numba
         /tmp/bv/bin/python werkzeuge/trikots.py [kennung …]      zeichnet jer/tex_<kennung>.jpg (ohne Angabe alle aus DES)
         /tmp/bv/bin/python werkzeuge/trikots.py bilder           Menübilder jer/thumb_*.jpg für alle Trikots (auch std)
         /tmp/bv/bin/python werkzeuge/trikots.py schau a.png [kennung …]   Übersicht zum Ansehen (vorn, schräg, Seite, hinten)
Danach: werkzeuge/taschen_bau.py (Taschenbild), rm ktx/z/f_jer_<kennung>.ktx2 && node werkzeuge/ktx/ktx_glb.mjs 4 (komprimierte Fassung), Eintrag in build_gpu.py (JER) und in der Auswahl #jersey in gpu/src.html."""
import sys, os, json, math
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kleid_maske as K
D = K.D; S, SS = 1024, 3
IN = '/usr/share/fonts/opentype/inter/'; F_BLK, F_BLI, F_BO = IN+'Inter-Black.otf', IN+'Inter-BlackItalic.otf', IN+'Inter-Bold.otf'; F_SER = '/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf'

@njit(cache=True)
def ras(uv, T, V, s, zb):   # Werte je Ecke auf ein Bild s x s rechnen; zb: V[:,0] ist die Tiefe, der vorderste Punkt gewinnt
    C = V.shape[1]; out = np.zeros((s, s, C), np.float32); cov = np.zeros((s, s), np.uint8); Z = np.full((s, s), -1e9, np.float32)
    for t in range(T.shape[0]):
        a, b, c = T[t]; x0 = uv[a, 0]; y0 = uv[a, 1]; x1 = uv[b, 0]; y1 = uv[b, 1]; x2 = uv[c, 0]; y2 = uv[c, 1]; den = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den) < 1e-9: continue
        for y in range(max(0, int(np.floor(min(y0, y1, y2)))), min(s-1, int(np.ceil(max(y0, y1, y2))))+1):
            for x in range(max(0, int(np.floor(min(x0, x1, x2)))), min(s-1, int(np.ceil(max(x0, x1, x2))))+1):
                gx = x+.5; gy = y+.5; l0 = ((y1-y2)*(gx-x2)+(x2-x1)*(gy-y2))/den; l1 = ((y2-y0)*(gx-x2)+(x0-x2)*(gy-y2))/den; l2 = 1-l0-l1
                if l0 < -1e-4 or l1 < -1e-4 or l2 < -1e-4: continue
                if zb:
                    z = l0*V[a, 0]+l1*V[b, 0]+l2*V[c, 0]
                    if z <= Z[y, x]: continue
                    Z[y, x] = z
                cov[y, x] = 1
                for k in range(C): out[y, x, k] = l0*V[a, k]+l1*V[b, k]+l2*V[c, k]
    return out, cov

class Figur:
    def __init__(f):
        d = K.load(D+'rider.glb'); f.P, f.UV, f.T, f.N = d['POSITION'].astype(float), d['TEXCOORD_0'].astype(float), d['idx'], d['NORMAL'].astype(float); W, J, n = d['WEIGHTS_0'], d['JOINTS_0'], d['joints']
        gw = lambda ns: sum(W[:, k]*np.isin(J[:, k], [n.index(q) for q in ns]) for k in range(4))
        arm = gw(['LeftArm', 'LeftForeArm', 'RightArm', 'RightForeArm']); weg = gw(['LeftHand', 'RightHand', 'headfront', 'head_end', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot'])
        s = S*SS; R, cov = ras(f.UV*s, f.T, np.concatenate([f.P, f.N, arm[:, None], weg[:, None]], 1).astype(float), s, False); f.cov = cov > 0
        x, y, z = R[..., 0], R[..., 1], R[..., 2]; ax = np.abs(x); th = np.degrees(np.arctan2(x, z+.03)); at = np.abs(th)
        # Ärmel: Länge t entlang des Arms, Winkel phi; Kante, Bund und Kragen an der gemalten Kante der Grundtextur gemessen (orange), 1 bis 2 mm größer
        dr = np.array([.62, -.78]); dr /= np.linalg.norm(dr); qx, qy, qz = ax-.20, y-1.345, z+.075; t = qx*dr[0]+qy*dr[1]; u = -qx*dr[1]+qy*dr[0]; phi = np.arctan2(qz, u); te = .1012+.003*np.cos(phi+math.pi/4)
        aermel = (ax > .163) & (R[..., 6] > .25); bund = 1.0095+.0065*np.cos(np.radians(th)); kr = np.interp(at, [0, 20, 40, 60, 80, 100, 120, 140, 180], [1.527, 1.529, 1.539, 1.550, 1.555, 1.561, 1.566, 1.569, 1.571])
        f.m = f.cov & (y > bund) & (y < kr) & ~((R[..., 6] > .4) & (ax > .18) & (t > te)) & (R[..., 7] < .3) & (ax < .4)
        f.base = np.asarray(Image.open(D+'rtex/base2.jpg').convert('RGB')).astype(np.float32)
        # Faltenschatten aus dem Orange der Grundtextur, sonst glatt
        r, g, b = f.base[..., 0], f.base[..., 1], f.base[..., 2]; o = (r > 120) & (r-g > 60) & (b < 95) & (g < 160); m1 = f.m.reshape(S, SS, S, SS).mean((1, 3)) > .5; w = (o & m1).astype(np.float32); med = np.median(g[o & m1])
        yy = y[1::SS, 1::SS]; w[(yy > 1.292) & (yy < 1.392) & ~(aermel[1::SS, 1::SS])] = 0   # dort liegen Streifen und Schrift der Grundtextur
        w = nd.minimum_filter(w, 3); sh = nd.gaussian_filter(w*(g/med), 1.2)/np.maximum(nd.gaussian_filter(w, 1.2), 1e-3); gr = nd.gaussian_filter(w, 1.2); sh = np.where(gr > .15, sh, 1.0); sh = 1+(sh-1)*np.clip(gr*1.5, 0, 1)
        f.orange = nd.binary_dilation((r > 70) & (r-g > 38) & (b < .42*r) & (g < .75*r), iterations=2)
        k = f.m; c = f.c = type('C', (), {})(); c.x, c.y, c.z, c.th, c.t, c.te, c.phi, c.s = x[k], y[k], z[k], th[k], t[k], te[k], phi[k], aermel[k]; c.nx, c.ny, c.nz = R[..., 3][k], R[..., 4][k], R[..., 5][k]; c.ax = ax[k]; c.kr = kr[k]-y[k]; c.bu = y[k]-bund[k]; c.n = len(c.x); c.vorn = c.nz > 0
        c.lo = np.clip(np.repeat(np.repeat(sh, SS, 0), SS, 1)[k], .62, 1.07)
        # Bogenlänge um den Rumpf (vorn Mitte = 0, + links): Radius je Höhe und Winkel
        q = k & (R[..., 6] < .45) & (ax < .175); YB = np.arange(1.0, 1.60, .01); TB = np.arange(-180, 181, 5.); rad = np.hypot(x, z+.03); iy = np.clip(((y[q]-1.0)/.01).round().astype(int), 0, len(YB)-1); it = ((th[q]+180)/5).round().astype(int)
        su = np.zeros((len(YB), len(TB))); n_ = su.copy(); np.add.at(su, (iy, it), rad[q]); np.add.at(n_, (iy, it), 1); n_[:, 0] += n_[:, -1]; su[:, 0] += su[:, -1]; n_[:, -1] = n_[:, 0]; su[:, -1] = su[:, 0]
        g_ = lambda a: nd.gaussian_filter(a, (1.2, 1.2), mode=('nearest', 'wrap')); RA = g_(su)/np.maximum(g_(n_), 1e-6); dl = np.hypot(RA, np.gradient(RA, np.radians(5), axis=1))*np.radians(5); L = np.cumsum(dl, 1)-dl/2; mi = len(TB)//2; L -= L[:, mi:mi+1]
        c.bo = nd.map_coordinates(L, [np.clip((c.y-1.0)/.01, 0, len(YB)-1), (c.th+180)/5], order=1, mode='nearest'); U = L[:, -1]-L[:, 0]; c.um = U[25]; c.bn = c.bo*c.um/np.interp(c.y, YB, U); c.v2 = np.abs(c.bn) < c.um/4   # bn: Bogenlänge auf den Brustumfang gestreckt, damit Muster hinten ohne Versatz aufgehen
    def fertig(f, col):   # col: Farbe 0..255 je Teilpunkt in f.m  ->  Bild S x S
        s = S*SS; J = np.zeros((s, s, 3), np.float32); J[f.m] = np.clip(col, 0, 255)*f.c.lo[:, None]; box = lambda a: a.reshape(S, SS, S, SS, -1).mean((1, 3))
        wj = box(f.m.astype(np.float32)); wo = box((f.cov & ~f.m).astype(np.float32)); B = f.base; gut = ~f.orange & (wj[..., 0] < .01); i = nd.distance_transform_edt(~gut, return_distances=False, return_indices=True); B2 = np.where((f.orange & (wj+wo > 0)[..., 0])[..., None], B[i[0], i[1]], B)
        o = (box(J)+wo*B2)/np.maximum(wj+wo, 1e-6); hat = (wj+wo)[..., 0] > 0; o = np.where(hat[..., None], o, B)
        dist, i = nd.distance_transform_edt(~hat, return_indices=True); nah = (~hat) & (dist < 9) & (wj[i[0], i[1], 0] > wo[i[0], i[1], 0]); jj = box(J)/np.maximum(wj, 1e-6); voll = wj[..., 0] > .3; i2 = nd.distance_transform_edt(~voll, return_distances=False, return_indices=True); o[nah] = jj[i2[0], i2[1]][nah]
        return np.clip(o, 0, 255).astype(np.uint8)
    def bild(f, tex, yaw, G=700, mitte=(0, 1.24), hoehe=.9, ss=2, bg=(22, 27, 34)):   # einfache Ansicht der Ruhelage
        s = G*ss; c, q = math.cos(yaw), math.sin(yaw); P, N = f.P, f.N; X, Z = P[:, 0]*c-P[:, 2]*q, P[:, 0]*q+P[:, 2]*c; NX, NZ = N[:, 0]*c-N[:, 2]*q, N[:, 0]*q+N[:, 2]*c
        o, cov = ras(np.stack([(X-mitte[0])/hoehe*s+s/2, s/2-(P[:, 1]-mitte[1])/hoehe*s], 1), f.T, np.stack([Z, f.UV[:, 0], f.UV[:, 1], NX, N[:, 1], NZ], 1), s, True); I = tex.astype(np.float32); h, w = I.shape[:2]
        A = np.clip(o[..., 1]*w-.5, 0, w-1.001); B = np.clip(o[..., 2]*h-.5, 0, h-1.001); a, b = A.astype(int), B.astype(int); u, v = (A-a)[..., None], (B-b)[..., None]; col = ((I[b, a]*(1-u)+I[b, a+1]*u)*(1-v)+(I[b+1, a]*(1-u)+I[b+1, a+1]*u)*v)/255
        n = o[..., 3:]; n = n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); li = .46+.12*n[..., 1]+.6*np.clip((n*(np.array([-.45, .55, .7])/1.0)).sum(-1), 0, 1); im = np.clip(col**2.2*li[..., None], 0, 1)**(1/2.2)*255; im[cov == 0] = bg; return np.clip(im.reshape(G, ss, G, ss, 3).mean((1, 3)), 0, 255).astype(np.uint8)

# ---------- Bausteine der Entwürfe (c = Lage je Teilpunkt in Metern) ----------
def h(s): return np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], np.float32)
def neu(c, f): o = np.zeros((c.n, 3), np.float32); o[:] = h(f); return o
def mal(o, m, f): o[m] = h(f) if isinstance(f, str) else f
def ring(c, a, b, s=None): return (c.y > a) & (c.y < b) & ~c.s
def kragen(c, d=0.0): return ~c.s & (c.ax < .11) & (c.kr < .041) & (c.kr > d)          # Stehkragen, 4 cm hoch, folgt der Oberkante
def bund_(c, b): return c.s & (c.t > c.te-b)          # Ärmelbündchen
def saum(c, b): return ~c.s & (c.bu < b)
def seite(c, b=.045): return ~c.s & (np.abs(np.abs(c.bn)-c.um/4) < b) & (c.y < 1.33)
def naht(c, o, k=.78):   # Ärmelansatz, Bündchen, Kragen, Saum: feine dunklere Nähte
    n = (np.abs(c.ax-.163) < .0011) & (c.y > 1.27); n |= c.s & (np.abs(c.t-c.te+.012) < .0008); n |= ~c.s & (np.abs(c.bu-.016) < .0008); n |= ~c.s & (c.y > 1.45) & (np.abs(c.kr-.041) < .0009) & (c.ax < .11); o[n] *= k
def reiss(c, o, f='2a2c30'): mal(o, (c.ax < .0021) & (c.z > .02) & ~c.s & (c.y < 1.53), f)
def text(c, o, s, xy, hoehe, f, font=F_BLI, hinten=False, eng=0):   # Schrift, Höhe in Metern (Großbuchstabe), Mitte xy, vorn oder hinten
    F = ImageFont.truetype(font, 220); b = ImageDraw.Draw(Image.new('L', (9, 9))).textbbox((0, 0), s, font=F); g = ImageDraw.Draw(Image.new('L', (9, 9))).textbbox((0, 0), 'H', font=F); W, H = b[2]-b[0]+20, b[3]-b[1]+20; I = Image.new('L', (W, H)); ImageDraw.Draw(I).text((10-b[0], 10-b[1]), s, font=F, fill=255); A = np.asarray(I).astype(np.float32)/255
    k = (g[3]-g[1])/hoehe; x = -c.x if hinten else c.x; u = (x-xy[0])*k+W/2; v = H/2-(c.y-xy[1])*k; w = nd.map_coordinates(A, [v, u], order=1, cval=0)*((~c.vorn if hinten else c.vorn) & ~c.s); o += (h(f)-o)*w[:, None]
def rausch(c, sk, seed, dim=26):   # weiches Rauschen im Raum
    G = np.random.default_rng(seed).random((dim, dim, dim)).astype(np.float32); return nd.map_coordinates(G, [c.x*sk, c.y*sk, c.z*sk], order=1, mode='grid-wrap')
def tief(f, k): return tuple(np.clip(h(f)*k, 0, 255))
def punkte(c, R, ab, seed=3, frei=()):   # rote Punkte gleichmäßig auf der Stoffhülle (Abstoßung), rundum rund und ohne Naht
    rng = np.random.default_rng(seed); Q = np.stack([c.x, c.y, c.z], 1); I = rng.choice(len(Q), 70000, replace=False); q = Q[I]; from scipy.spatial import cKDTree
    n = round(c.um/ab/1.04); a = c.um/n; dy = ab*.9; Z = []; bn, s_ = c.bn[I], c.s[I]   # am Rumpf ein gerades Gitter, versetzt je Reihe
    for j in range(12):
        yy = 1.035+j*dy
        if yy > 1.40: break
        for i in range(n):
            u = ((i+(j % 2)*.5+.25)*a+c.um/2) % c.um-c.um/2; e = np.hypot(bn-u, q[:, 1]-yy)+s_; k = int(np.argmin(e))
            if e[k] < .006: Z.append(k)
    d = cKDTree(q[Z]).query(q)[0]
    # Schultern und Ärmel, enge Packung: immer den nächsten freien Punkt am Rand der schon belegten Fläche, dadurch entsteht ein fast regelmäßiges Dreiecksgitter
    while True:
        k = np.where((d >= ab) & (d < ab*1.35))[0]
        if len(k) == 0:
            k = np.where(d >= ab)[0]
            if len(k) == 0: break
        T_ = cKDTree(q[Z]); dd, _ = T_.query(q[k], k=min(3, len(Z))); j = k[np.argmin(dd.reshape(len(k), -1).sum(1))]; Z.append(j); d = np.minimum(d, np.linalg.norm(q-q[j], axis=1))
    for v, x, y, b, h_ in frei: Z = [k for k in Z if not ((c.vorn[I[k]] == v) & (abs(q[k, 0]-x) < b+R) & (abs(q[k, 1]-y) < h_+R) & ~s_[k])]   # Platz für die Schrift
    return cKDTree(q[Z]).query(Q)[0] < R

# ---------- Entwürfe ----------
def d_gelb(c):
    o = neu(c, 'f7cf12'); k = 2*math.pi*round(c.um/.042)/c.um; w = np.sin(c.bn*k+c.y*90)*np.sin(c.bn*k-c.y*90) > 0; mal(o, ~c.s & (c.y < 1.17) & w, tief('f7cf12', .93)); mal(o, bund_(c, .012) | saum(c, .016), '1d1e22'); mal(o, kragen(c), '1d1e22'); naht(c, o); reiss(c, o)
    text(c, o, 'HICORE', (0, 1.335), .024, '1d1e22'); text(c, o, 'HICORE', (0, 1.36), .036, '1d1e22', hinten=True); return o
def d_rosa(c):
    o = neu(c, 'f29ab8'); p = ((np.abs(c.bn)+c.y*.6) % .046) < .023; mal(o, ~c.s & p, tief('f29ab8', .955)); mal(o, seite(c, .04), 'c9507f'); mal(o, bund_(c, .014), 'c9507f'); mal(o, kragen(c), 'c9507f'); naht(c, o); reiss(c, o, 'a23a66')
    text(c, o, 'HICORE', (0, 1.335), .024, '43203a'); text(c, o, 'HICORE', (0, 1.36), .036, '43203a', hinten=True); return o
BUNT = ['0f7f8c', '6a3fa0', 'e8503a', 'f5b52e', '8cc63f']
def d_bogen(c):
    o = neu(c, 'f6f6f3')
    for i, f in enumerate(BUNT): mal(o, ring(c, 1.312-.0165*i, 1.3275-.0165*i), f); mal(o, c.s & (c.t > c.te-.036+.0065*i) & (c.t < c.te-.0305+.0065*i), f)
    mal(o, kragen(c, .003), 'f6f6f3'); mal(o, kragen(c) & (c.kr < .006), '0f7f8c'); naht(c, o); reiss(c, o, 'b9bbbd'); text(c, o, 'HICORE', (.062, 1.375), .013, '2b2f36'); text(c, o, 'HICORE', (0, 1.385), .026, '2b2f36', hinten=True); return o
def d_magenta(c):
    o = neu(c, 'd81e78'); k = c.y-1.375+.30*c.ax > 0; mal(o, ~c.s & (k > 0) & (c.y > 1.33), 'f5f5f3'); g = c.y+.30*c.ax; mal(o, ~c.s & (np.abs(g-1.368) < .0055), '8f949b'); mal(o, c.s & (c.t < .038), 'f5f5f3'); mal(o, c.s & (np.abs(c.t-.043) < .005), '8f949b')
    mal(o, seite(c, .036), 'f5f5f3'); mal(o, kragen(c), 'd81e78'); mal(o, bund_(c, .008), 'f5f5f3'); naht(c, o); reiss(c, o, '7d1245'); text(c, o, 'HICORE', (0, 1.285), .032, 'ffffff', F_BLK); text(c, o, 'HICORE', (0, 1.29), .036, 'ffffff', F_BLK, hinten=True); return o
def d_molt(c):
    o = neu(c, 'c8642a'); mal(o, ring(c, 1.232, 1.302), '1c2338'); mal(o, kragen(c), '1c2338'); mal(o, bund_(c, .02), '1c2338'); mal(o, saum(c, .016), '1c2338'); naht(c, o); reiss(c, o, '5a2a10'); text(c, o, 'HICORE', (0, 1.267), .030, 'e98a45', F_BLK); text(c, o, 'HICORE', (0, 1.267), .032, 'e98a45', F_BLK, hinten=True); return o
def d_schach(c):
    o = neu(c, 'f4f4f1'); B = .0225; n = round(c.um/B/2)*2; i = np.floor(c.bn/c.um*n).astype(int); j = np.floor((c.y-1.232)/B).astype(int); b = ring(c, 1.232, 1.232+3*B); mal(o, b & ((i+j) % 2 == 0), '17181b'); mal(o, ring(c, 1.2275, 1.232) | ring(c, 1.232+3*B, 1.2365+3*B), '17181b')
    mal(o, kragen(c), '17181b'); mal(o, bund_(c, .016), '17181b'); naht(c, o); reiss(c, o, '9a9c9e'); text(c, o, 'HICORE', (0, 1.345), .022, '17181b', F_BLK); text(c, o, 'HICORE', (0, 1.36), .032, '17181b', F_BLK, hinten=True); return o
def d_mond(c):
    ro, ge, bl, ws, gr, sw = 'd8242b', 'f4c51d', '1f4fa8', 'f4f3ee', 'b9bdc2', '15161a'; o = neu(c, ws); v = c.v2; x = np.where(v, c.x, -c.x); ys = c.y
    def feld(m, a, b, y0, y1, f): mal(o, m & ~c.s & (x > a) & (x <= b) & (ys > y0) & (ys <= y1), f)
    for a, b, y0, y1, f in [(-.3, -.055, 1.33, 1.6, ro), (-.055, .3, 1.405, 1.6, ge), (-.055, .07, 1.25, 1.405, ws), (.07, .3, 1.25, 1.405, bl), (-.3, -.055, 1.20, 1.33, ws), (-.3, .02, 1.09, 1.20, ge), (.02, .3, 1.13, 1.25, ro), (-.055, .02, 1.20, 1.25, gr), (.02, .3, .9, 1.13, ws), (-.3, .02, .9, 1.09, bl)]: feld(v, a, b, y0, y1, f)
    for a, b, y0, y1, f in [(-.3, .04, 1.40, 1.6, bl), (.04, .3, 1.34, 1.6, ws), (-.3, -.04, 1.22, 1.40, ws), (-.04, .04, 1.22, 1.40, ro), (.04, .3, 1.22, 1.34, ge), (-.3, .0, 1.11, 1.22, ro), (.0, .3, 1.11, 1.22, gr), (-.3, -.07, .9, 1.11, ge), (-.07, .3, .9, 1.11, ws)]: feld(~v, a, b, y0, y1, f)
    L = .0036; li = np.zeros(c.n, bool)
    for a, y0, y1 in [(-.055, 1.20, 1.6), (.07, 1.25, 1.405), (.02, .9, 1.25)]: li |= v & (np.abs(x-a) < L) & (ys > y0) & (ys < y1)
    for b, a0, a1 in [(1.33, -.3, -.055), (1.405, -.055, .3), (1.20, -.3, .02), (1.25, -.055, .3), (1.13, .02, .3), (1.09, -.3, .02)]: li |= v & (np.abs(ys-b) < L) & (x > a0) & (x < a1)
    for a, y0, y1 in [(.04, 1.22, 1.6), (-.04, 1.22, 1.40), (.0, 1.11, 1.22), (-.07, .9, 1.11)]: li |= ~v & (np.abs(x-a) < L) & (ys > y0) & (ys < y1)
    for b, a0, a1 in [(1.40, -.3, .04), (1.34, .04, .3), (1.22, -.3, .3), (1.11, -.3, .3)]: li |= ~v & (np.abs(ys-b) < L) & (x > a0) & (x < a1)
    mal(o, li & ~c.s, sw); mal(o, ~c.s & (np.abs(np.abs(c.bn)-c.um/4) < .017) & (c.y < 1.33), sw)
    l = c.x > 0; mal(o, c.s & l, ge); mal(o, c.s & ~l, bl); mal(o, c.s & l & (c.t > .05), ws); mal(o, c.s & ~l & (c.t > .05), ro); mal(o, c.s & (np.abs(c.t-.05) < L), sw); mal(o, bund_(c, .01), sw); mal(o, kragen(c), sw); mal(o, (np.abs(c.ax-.163) < L*.8) & (c.y > 1.27), sw); naht(c, o); reiss(c, o)
    text(c, o, 'HICORE', (0, 1.445), .020, sw, F_BLK); text(c, o, 'HICORE', (-.065, 1.445), .017, 'ffffff', F_BLK, hinten=True); return o
def d_celeste(c):
    o = neu(c, '7fd0c0'); mal(o, ring(c, 1.248, 1.31), '16264a'); mal(o, ring(c, 1.2415, 1.245) | ring(c, 1.313, 1.3165), 'f4f6f4'); mal(o, kragen(c), '16264a'); mal(o, bund_(c, .016), '16264a'); mal(o, c.s & (np.abs(c.t-c.te+.0205) < .002), 'f4f6f4'); naht(c, o); reiss(c, o, '1f4a50'); text(c, o, 'HICORE', (0, 1.279), .026, 'f4f6f4', F_BLK); text(c, o, 'HICORE', (0, 1.279), .028, 'f4f6f4', F_BLK, hinten=True); return o
def d_srg(c):
    o = neu(c, 'f6f6f3')
    for i, f in enumerate(['17171a', 'd3202a', 'f2bf18']): mal(o, ring(c, 1.287-.027*i, 1.314-.027*i), f); mal(o, c.s & (c.t > c.te-.0285+.0095*i) & (c.t <= c.te-.019+.0095*i), f)
    mal(o, kragen(c) & (c.kr < .007), '17171a'); naht(c, o); reiss(c, o, 'a9abad'); text(c, o, 'HICORE', (0, 1.365), .020, '17171a'); text(c, o, 'HICORE', (0, 1.375), .030, '17171a', hinten=True); return o
def d_linie(c):
    o = neu(c, '1b1d22'); bl = '1aa0e0'; mal(o, (np.abs(c.x) < .0045) & ~c.vorn & ~c.s & (c.y < 1.365), bl); mal(o, c.s & (c.x < 0) & (np.abs(c.t-c.te+.03) < .0045), bl); mal(o, ~c.s & c.vorn & (np.abs(c.y-1.352) < .0032) & (c.x > .0), bl); mal(o, kragen(c), '121317'); naht(c, o, .55); reiss(c, o, '05060a')
    text(c, o, 'HICORE', (.065, 1.372), .014, 'f2f4f6'); text(c, o, 'HICORE', (0, 1.40), .024, 'f2f4f6', hinten=True); return o
def d_verlauf(c):
    n = rausch(c, 13, 5)*.6+rausch(c, 27, 6)*.28+rausch(c, 60, 7)*.12; w = np.clip((c.y-1.02)/.5+.42*(n-.5)*2+c.x*.7, 0, 1); st = np.array([0, .28, .52, .76, 1]); F = np.stack([h('1c2f86'), h('4b3bb8'), h('a53bc0'), h('ee4f9d'), h('ff8f8a')]); o = np.stack([np.interp(w, st, F[:, k]) for k in range(3)], 1).astype(np.float32)
    f2 = rausch(c, 90, 9); o *= (1+.10*(f2-.5))[:, None]; mal(o, kragen(c), '1c2050'); mal(o, bund_(c, .012), '1c2050'); naht(c, o); reiss(c, o, '1c2050'); text(c, o, 'HICORE', (0, 1.335), .026, 'ffffff'); text(c, o, 'HICORE', (0, 1.35), .036, 'ffffff', hinten=True); return o
def d_waben(c):
    # Sechsecke, die von unten nach oben kleiner werden: schwarz auf gelb
    A = .0225; q, r_ = c.bn, c.y; dy = A*math.sqrt(3)/2; n = max(1, round(c.um/A)); A2 = c.um/n; best = np.full(c.n, 9.); zy = np.zeros(c.n)
    for e in (0, 1):
        j = np.floor(r_/dy)+e; off = (j % 2)*.5; i = np.round(q/A2-off); dx = np.abs(q-(i+off)*A2); du = np.abs(r_-j*dy); dd = np.maximum(dx, dx*.5+du*math.sqrt(3)/2); k = dd < best; best[k] = dd[k]; zy[k] = (j*dy)[k]
    ye, sw = 'f6c414', '191a1d'; o = neu(c, ye); g = np.clip((1.36-zy)/.27, 0, 1)*A*.56; mal(o, ~c.s & (best < g), sw); mal(o, ~c.s & (c.y < 1.095), sw); mal(o, c.s, ye); mal(o, bund_(c, .03), sw); mal(o, kragen(c), sw); naht(c, o); reiss(c, o); text(c, o, 'HICORE', (0, 1.40), .022, sw); text(c, o, 'HICORE', (0, 1.405), .030, sw, hinten=True); return o
def d_koenig(c):
    o = neu(c, '1f49b6'); mal(o, ring(c, 1.244, 1.312), 'd4252f'); mal(o, ring(c, 1.2505, 1.3055), 'f6f6f4'); mal(o, kragen(c), 'f6f6f4'); mal(o, bund_(c, .018), 'f6f6f4'); mal(o, c.s & (np.abs(c.t-c.te+.0215) < .0035), 'd4252f'); naht(c, o); reiss(c, o, '122a6c'); text(c, o, 'HICORE', (0, 1.278), .028, '1f49b6', F_BLK); text(c, o, 'HICORE', (0, 1.278), .030, '1f49b6', F_BLK, hinten=True); return o
def d_streif(c):
    gn, ro, ws = '0f7a45', 'd3262e', 'f6f5f0'; o = neu(c, ws); mal(o, ring(c, 1.262, 1.288), ro); mal(o, ring(c, 1.225, 1.251), 'ef7f22'); mal(o, ring(c, .9, 1.214), gn); mal(o, c.s & (c.t > .02) & (c.t < .036), ro); mal(o, c.s & (c.t > .044) & (c.t < .06), 'ef7f22'); mal(o, c.s & (c.t > .068), gn); mal(o, kragen(c), gn); naht(c, o); reiss(c, o, '9aa29c')
    text(c, o, 'HICORE', (0, 1.345), .028, gn, F_BLK); text(c, o, 'HICORE', (0, 1.355), .036, gn, F_BLK, hinten=True); return o
# vorhandene Entwürfe aus gen_jerseys.py, gleiche Farben und Aufteilung, sauber um den Körper gezeichnet
def d_navy(c):
    o = neu(c, '1c2234'); mal(o, ring(c, 1.262, 1.293), 'e8e8e4'); mal(o, ring(c, 1.208, 1.234), 'ff406e'); mal(o, c.s & (c.x < 0) & (c.t > .045) & (c.t < .072), 'e8e8e4'); mal(o, kragen(c) & (c.kr < .007), 'ff406e'); naht(c, o, .6); reiss(c, o, '0f131f'); text(c, o, 'Hicore.', (.058, 1.378), .018, 'ebebe6', F_SER); text(c, o, 'Hicore.', (0, 1.115), .038, 'ebebe6', F_SER, hinten=True); return o
def d_berg(c):
    o = neu(c, 'fafaf8'); mal(o, punkte(c, .0165, .044, frei=[(True, .058, 1.38, .046, .006), (False, 0, 1.265, .078, .012)]), 'de1c1e'); mal(o, kragen(c), 'fafaf8'); mal(o, bund_(c, .012), 'fafaf8'); naht(c, o); reiss(c, o, 'c9cac8'); text(c, o, 'HICORE RIDE', (.058, 1.38), .011, '1e5ac8'); text(c, o, 'HICORE RIDE', (0, 1.265), .020, '1e5ac8', hinten=True); return o
def d_sprint(c):
    o = neu(c, '14583a'); mi = '9ee4be'; mal(o, kragen(c), mi); mal(o, bund_(c, .024), mi); mal(o, seite(c, .03), '0f4a30'); naht(c, o); reiss(c, o, '0e422c'); text(c, o, 'HICORE', (-.058, 1.378), .015, 'ffffff'); text(c, o, 'SPRINT', (.058, 1.378), .015, mi); text(c, o, 'SPRINT', (0, 1.31), .042, mi, hinten=True); text(c, o, 'HICORE RIDE', (0, 1.115), .018, 'ffffff', hinten=True); return o
def d_sand(c):
    o = neu(c, 'e2d6be'); mal(o, c.s & ((c.phi*.045 % .0085) < .0016), 'd2c6ac'); y0 = 1.225-.035*np.cos(np.clip(c.x/.16, -1, 1)*math.pi/2); mal(o, ~c.s & (np.abs(c.y-y0) < .0013), 'c9bd9f'); naht(c, o); reiss(c, o, 'b8ac90'); text(c, o, 'HCR', (0, 1.30), .055, 'faf7f0', F_BLK); text(c, o, 'HICORE RIDE', (.058, 1.385), .011, '8d8062'); text(c, o, 'HCR', (0, 1.32), .062, 'faf7f0', F_BLK, hinten=True); return o
def d_patch(c):
    ro, ws, gn, ge = 'ff481e', 'f8f8f4', '0e4a42', 'ece81e'; o = neu(c, ws); v = c.v2; x = np.where(v, c.x, -c.x); l = x < 0; y = c.y; t = ~c.s; a = c.um/round(c.um/.035/2)/2; pu = np.hypot(c.bn % a-a/2, c.y % .035-.0175) < .0115
    mal(o, t & v & l & (y > 1.30), ro); mal(o, t & v & l & (y > 1.12) & (y <= 1.245), gn); mal(o, t & v & ~l & (y > 1.12) & (y <= 1.375), ge); mal(o, t & v & (y <= 1.12) & pu, 'e61e14')
    mal(o, t & ~v & l, ge); mal(o, t & ~v & l & (y > 1.37), ro); mal(o, t & ~v & ~l & (y > 1.25), ws); mal(o, t & ~v & ~l & (y > 1.25) & pu, 'e61e14'); mal(o, t & ~v & ~l & (y <= 1.25), gn); mal(o, t & ~v & l & (y <= 1.12) & pu, 'e61e14')
    mal(o, c.s & (c.x < 0), gn); mal(o, c.s & (c.x > 0), ge); mal(o, kragen(c) & (c.x < 0), ro); mal(o, kragen(c) & (c.x >= 0), gn); naht(c, o); reiss(c, o, 'c8c8c8'); text(c, o, 'HICORE RIDE', (.062, 1.40), .010, '141414'); text(c, o, 'HICORE', (.062, 1.19), .016, ge, hinten=True); return o
DES = dict(gelb=d_gelb, rosa=d_rosa, bogen=d_bogen, srg=d_srg, magenta=d_magenta, koenig=d_koenig, waben=d_waben, linie=d_linie, verlauf=d_verlauf, mond=d_mond, molt=d_molt, schach=d_schach, celeste=d_celeste, streif=d_streif, navy=d_navy, sand=d_sand, patch=d_patch, sprint=d_sprint, berg=d_berg)

def main():
    A = sys.argv[1:]; f = Figur(); lade = lambda k: np.asarray(Image.open(D+('rtex/base2.jpg' if k == 'std' else 'jer/tex_%s.jpg' % k)).convert('RGB'))
    if A and A[0] == 'bilder':
        for k in ['std']+sorted(q[4:-4] for q in os.listdir(D+'jer') if q.startswith('tex_')):
            Image.fromarray(np.hstack([f.bild(lade(k), y, 200, (0, 1.29), .56)[:, 18:182] for y in (.35, math.pi-.35)])).save(D+'jer/thumb_%s.jpg' % k, quality=86, optimize=True)
        return
    if A and A[0] == 'std':   # Standardtrikot: unlesbare Schrift auf dem Rücken der Grundtextur durch HICORE ersetzen (einmalig, ändert rtex/base2.jpg)
        I = Image.open(D+'rtex/base2.jpg'); qt = I.quantization; from PIL import JpegImagePlugin as J; ss = J.get_sampling(I); c = f.c; B = np.repeat(np.repeat(f.base, SS, 0), SS, 1)[f.m]; w = ~c.vorn & ~c.s & (c.ax < .082) & (c.y > 1.290) & (c.y < 1.3685); r_ = w & (B[:, 2] < 40); o = B.copy(); o[w] = np.median(B[r_], 0); text(c, o, 'HICORE', (0, 1.336), .030, "f6efe6", hinten=True)
        d = np.zeros((S*SS, S*SS, 3), np.float32); d[f.m] = o-B; o = f.base+d.reshape(S, SS, S, SS, 3).mean((1, 3)); Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(D+'rtex/base2.jpg', qtables=qt, subsampling=ss, optimize=True); return
    schau = A.pop(0) == 'schau' if A and A[0] == 'schau' else False; ziel = A.pop(0) if schau else None; R = []
    for k in A or list(DES):
        if schau and k not in DES: t = lade(k)
        else: t = f.fertig(DES[k](f.c))
        if schau: R.append(np.hstack([f.bild(t, y, 330, (0, 1.28), .62) for y in (0, .8, math.pi/2, math.pi, math.pi+.8)]))
        else: Image.fromarray(t).save(D+'jer/tex_%s.jpg' % k, quality=91, subsampling=0, optimize=True); print(k, os.path.getsize(D+'jer/tex_%s.jpg' % k)//1024, 'KB')
    if schau: Image.fromarray(np.vstack(R)).save(ziel)
if __name__ == '__main__': main()
