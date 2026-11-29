"""0.30.0: Badegäste ohne Kleidung (FKK-Strand, oben ohne) aus MakeHuman-Daten (CC0).
Ablauf je Körper: Makro-Ziele (Geschlecht, Alter, Muskeln, Gewicht) -> Grundnetz vereinfachen ->
Gewichte übertragen -> UV (xatlas, Kopf mit mehr Fläche) -> Hautbild aus 3D-Lage malen ->
Pose (eigene Gelenkwinkel, lineares Skinning) -> GLB. Nur Erwachsene, normale Strandposen.
Aufruf: MH=<makehuman/data> python3 fkk_figuren.py <ausgabeordner> [vorschau]
Benötigt: numpy, pillow, fast-simplification, xatlas."""
import sys, os, json, struct, io, math
import numpy as np
from PIL import Image, ImageFilter
import fast_simplification, xatlas
import mh_basis as M

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/fkk'
PREV = len(sys.argv) > 2
TS = 512                       # Bildgröße je Textur (Atlasfeld im Spiel)
V0, GR = M.load_obj()
BN, WT = M.weights(len(V0))

# ---------------- Körper ----------------
# Haut (sRGB), Haar, Augen; alle Erwachsene
BODIES = {
  'w_jung':  dict(g=0, y=29, mu=0.5,  we=0.45, skin=(226,178,146), hair=(92,62,38),  hs='dutt',  eye=(70,95,120), tex='fkk_w', half=0),
  'w_alt':   dict(g=0, y=56, mu=0.45, we=0.62, skin=(214,166,136), hair=(150,140,132), hs='kurz_w', eye=(85,70,50), tex='fkk_w', half=1),
  'm_jung':  dict(g=1, y=33, mu=0.62, we=0.5,  skin=(214,160,124), hair=(58,40,26),  hs='kurz', eye=(80,62,42), tex='fkk_m', half=0, bart=0.25),
  'm_alt':   dict(g=1, y=58, mu=0.45, we=0.68, skin=(220,170,140), hair=(160,152,146), hs='glatze', eye=(80,100,120), tex='fkk_m', half=1, bart=0.4),
  'o_jung':  dict(g=0, y=34, mu=0.5,  we=0.5,  skin=(222,168,134), hair=(138,98,52), hs='dutt', eye=(60,90,70), tex='fkk_o', half=0, slip=(196,40,52)),
  'o_alt':   dict(g=0, y=48, mu=0.5,  we=0.58, skin=(210,158,124), hair=(64,44,32),  hs='kurz_w', eye=(70,55,40), tex='fkk_o', half=1, slip=(30,70,130)),
}

def tri(faces):
    f = np.array(faces); return np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f

def build_body(key, B):
    V = M.macro(V0, B['g'], B['y'], B['mu'], B['we'])
    S = M.skeleton(V)
    parts = ['body', 'helper-l-eye', 'helper-r-eye'] + (['helper-genital'] if B['g'] == 1 else [])
    F = np.concatenate([tri(GR[p]) for p in parts])
    used = np.unique(F); remap = -np.ones(len(V), int); remap[used] = np.arange(len(used))
    P = V[used]; F = remap[F]; orig = used
    eyeset = set(np.unique(np.concatenate([np.array(GR['helper-l-eye']).ravel(), np.array(GR['helper-r-eye']).ravel()])))
    # Vereinfachen: Augen getrennt lassen (klein), Körper auf ca. 4.400 Dreiecke
    ise = np.array([o in eyeset for o in orig])
    fe = ise[F].all(1)
    Pb, Fb = fast_simplification.simplify(P.astype(np.float32), F[~fe].astype(np.int32), target_reduction=1 - B.get('tris', 4300) / (~fe).sum(), agg=6)
    # Augen: eigene, kleine Netze (ohne Vereinfachung), Indizes anhängen
    eF = F[fe]; eu = np.unique(eF); er = -np.ones(len(P), int); er[eu] = np.arange(len(eu)) + len(Pb)
    Pn = np.concatenate([Pb, P[eu]]); Fn = np.concatenate([Fb, er[eF]])
    # nächster Originalpunkt (für Gewichte und Bemalung)
    nn = np.empty(len(Pn), int)
    for i in range(0, len(Pn), 512):
        d = ((Pn[i:i+512, None, :] - P[None, ~ise if i < len(Pb) else slice(None)]) ** 2).sum(-1) if False else ((Pn[i:i+512, None, :] - P[None]) ** 2).sum(-1)
        nn[i:i+512] = d.argmin(1)
    nn[len(Pb):] = eu
    isEye = np.zeros(len(Pn), bool); isEye[len(Pb):] = True
    W = np.zeros((len(Pn), len(BN)), np.float32)
    for i, o in enumerate(orig[nn]):
        for bi, w in WT.get(int(o), []): W[i, bi] += w
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
    return dict(P=Pn.astype(np.float64), F=Fn, W=W, S=S, eye=isEye, B=B, key=key, Vfull=V)

# ---------------- Normalen, Krümmung ----------------
def vnormals(P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)

def concavity(P, F, N):
    S = np.zeros_like(P); c = np.zeros(len(P))
    for a, b in ((0, 1), (1, 2), (2, 0), (1, 0), (2, 1), (0, 2)):
        np.add.at(S, F[:, a], P[F[:, b]]); np.add.at(c, F[:, a], 1)
    L = S / np.maximum(c, 1)[:, None] - P
    return (L * N).sum(1)

# ---------------- UV ----------------
def make_uv(Bd):
    P, F = Bd['P'], Bd['F']; S = Bd['S']
    hy = S['neck03']['head'][1]
    Q = P.copy(); k = np.where(P[:, 1] > hy, 2.6, 1.0)  # Kopf bekommt fast doppelte Bildfläche
    k = np.where(Bd['eye'], 2.5, k)
    Q *= k[:, None]
    at = xatlas.Atlas(); at.add_mesh(Q.astype(np.float32), F.astype(np.uint32))
    po = xatlas.PackOptions(); po.padding = 4; po.resolution = 512; po.bruteForce = True; po.bilinear = True
    co = xatlas.ChartOptions(); co.max_cost = 6.0; co.normal_deviation_weight = 1.0; co.roundness_weight = 0.02; co.straightness_weight = 4.0; co.max_iterations = 4
    at.generate(chart_options=co, pack_options=po)
    vm, ind, uv = at[0]
    return vm, ind, uv

# ---------------- Bemalung ----------------
def noise2(h, w, sc, seed):
    r = np.random.default_rng(seed); a = r.random((h // sc + 2, w // sc + 2))
    im = Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255.0

def paint(Bd, vm, ind, uv, R):
    """R = (Breite, Höhe) des Felds. Liefert RGB-Bild des Felds."""
    B = Bd['B']; S = Bd['S']; P = Bd['P'][vm]; N = vnormals(Bd['P'], Bd['F'])[vm]
    cav = concavity(Bd['P'], Bd['F'], vnormals(Bd['P'], Bd['F']))[vm]
    eye = Bd['eye'][vm]
    W_, H_ = R
    pos = np.zeros((H_, W_, 3)); nor = np.zeros((H_, W_, 3)); cv = np.zeros((H_, W_)); ey = np.zeros((H_, W_)); msk = np.zeros((H_, W_), bool)
    U = np.stack([uv[:, 0] * W_ - 0.5, (1 - uv[:, 1]) * H_ - 0.5], 1)
    for pas in (0, 1):   # erst exakt, dann nur leere Ränder mit kleiner Überlappung (sonst überschreibt ein Nachbarfeld echte Pixel)
      for t in ind:
        a, b, c = U[t]; x0 = int(max(0, math.floor(min(a[0], b[0], c[0]) - 1))); x1 = int(min(W_ - 1, math.ceil(max(a[0], b[0], c[0]) + 1)))
        y0 = int(max(0, math.floor(min(a[1], b[1], c[1]) - 1))); y1 = int(min(H_ - 1, math.ceil(max(a[1], b[1], c[1]) + 1)))
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-12: continue
        l1 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
        l2 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
        l3 = 1 - l1 - l2
        if pas == 0: m = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        else:  # Abstand zur Kante in Pixeln: höchstens 1,2 px außerhalb (auch winzige Dreiecke bekommen so ihre Pixel)
            la = np.linalg.norm(b - c); lb = np.linalg.norm(c - a); lc_ = np.linalg.norm(a - b); ad = abs(d)
            m = (l1 * ad / max(la, 1e-6) >= -1.2) & (l2 * ad / max(lb, 1e-6) >= -1.2) & (l3 * ad / max(lc_, 1e-6) >= -1.2)
        if pas: m &= ~msk[ys, xs]; L0 = np.clip(np.stack([l1, l2, l3], -1), 0, 1); L0 /= L0.sum(-1, keepdims=True)
        else: L0 = np.stack([l1, l2, l3], -1)
        if not m.any(): continue
        L = L0[m]; yy, xx = ys[m], xs[m]
        pos[yy, xx] = L @ P[t]; nor[yy, xx] = L @ N[t]; cv[yy, xx] = L @ cav[t]; ey[yy, xx] = L @ eye[t].astype(float); msk[yy, xx] = True
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    nz = nor[..., 2]; ny = nor[..., 1]
    sk = np.array(B['skin'], np.float32) / 255
    seed = hash(Bd['key']) & 0xffff
    col = np.ones((H_, W_, 3)) * sk
    n1 = noise2(H_, W_, 6, seed); n2 = noise2(H_, W_, 2, seed + 1)
    col *= (0.95 + 0.07 * n1 + 0.03 * n2)[..., None]
    # Durchblutung: Wangen, Nase, Knie, Ellbogen, Hände, Füße etwas röter
    def blob(c, r):
        d = np.sqrt(((pos - np.array(c)) ** 2).sum(-1)); return np.clip(1 - d / r, 0, 1)
    red = np.array([0.06, -0.03, -0.035])
    eyeL = S['eye.L']['head']; eyeR = S['eye.R']['head']
    ey_y = eyeL[1]; fz = eyeL[2]
    for c, r, s in [((eyeL[0] + 0.12, ey_y - 0.35, fz + 0.1), 0.35, 0.8), ((eyeR[0] - 0.12, ey_y - 0.35, fz + 0.1), 0.35, 0.8), ((0, ey_y - 0.3, fz + 0.45), 0.2, 0.6),
                    (S['lowerleg01.L']['head'] + [0, 0, 0.4], 0.45, 0.6), (S['lowerleg01.R']['head'] + [0, 0, 0.4], 0.45, 0.6),
                    (S['lowerarm01.L']['head'] - [0, 0, 0.3], 0.35, 0.5), (S['lowerarm01.R']['head'] - [0, 0, 0.3], 0.35, 0.5)]:
        col += (blob(c, r) * s)[..., None] * red
    # Hohlstellen dunkler (einfache Umgebungsverdeckung)
    ao = np.clip(cv * 9, -0.25, 0.4)
    col *= (1 - np.clip(ao, 0, 0.4) * 0.35)[..., None]
    # Lippen
    mo = S['oris05']['head']; mu = S['oris01']['head']
    lc = (np.array(mo) + np.array(mu)) / 2
    lip = np.clip(1 - np.sqrt(((x - lc[0]) / 0.24) ** 2 + ((y - lc[1]) / 0.12) ** 2), 0, 1) * (z > lc[2] - 0.25) * (nz > 0.2)
    lipc = sk * np.array([0.88, 0.68, 0.66])
    col = col * (1 - np.clip(lip * 2.2, 0, 1)[..., None]) + lipc * np.clip(lip * 2.2, 0, 1)[..., None]
    # Brustwarzen (Lage aus dem Skelett: Spitze der Brustknochen)
    for side in ('L', 'R'):
        nip = S['breast.' + side]['tail']
        d = np.sqrt(((pos - nip) ** 2).sum(-1)) * (nz > 0.1)
        d = np.where(nz > 0.1, d, 9)
        ra = 0.21 if B['g'] == 0 else 0.13
        ar = np.clip((ra - d) / 0.05, 0, 1); ni = np.clip((ra * 0.33 - d) / 0.03, 0, 1)
        arc = sk * np.array([0.78, 0.6, 0.56]); nic = sk * np.array([0.7, 0.5, 0.47])
        col = col * (1 - ar[..., None] * 0.85) + arc * ar[..., None] * 0.85
        col = col * (1 - ni[..., None]) + nic * ni[..., None]
    # Bauchnabel
    nav = np.array([0, S['spine04']['head'][1] + 0.15, 0])
    msk_f = nz > 0.5
    zn = np.where(msk_f & (abs(x) < 0.15) & (abs(y - nav[1]) < 0.25), z, -9)
    # Schambehaarung (keine weitere Anatomie)
    crotch = Bd['Vfull'][np.unique(np.array(GR['body']))]
    cm = (abs(crotch[:, 0]) < 0.05) & (crotch[:, 1] > -2) & (crotch[:, 1] < 1.5)
    cy = crotch[cm][:, 1].min()
    hc = np.array(B['hair'], np.float32) / 255 * 0.55 if B['y'] < 50 else np.array([0.32, 0.28, 0.25])
    yt = cy + (0.75 if B['g'] == 0 else 0.95)
    tw = 0.12 + 0.62 * np.clip((y - cy) / (yt - cy), 0, 1)
    pub = (y > cy - 0.25) & (y < yt) & (abs(x) < tw) & ((z > 0.15) | (y < cy + 0.25)) & (abs(x) < 0.75)
    pubf = Image.fromarray((pub * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    pa = np.asarray(pubf, np.float32) / 255 * (0.55 + 0.45 * n2) * 0.85 * (ey < 0.5)
    if B['g'] == 1:  # Haarflaum Brust/Bauch beim Mann, dezent
        ch = np.clip(1 - np.sqrt((x / 1.0) ** 2 + ((y - (S['spine01']['head'][1] - 0.6)) / 0.8) ** 2), 0, 1) * (nz > 0.3)
        tr = (abs(x) < 0.12) & (y > yt) & (y < nav[1] + 0.2) & (nz > 0.4)
        pa = np.maximum(pa, (ch * 0.25 + tr * 0.25) * n2 * (ey < 0.5))
    col = col * (1 - pa[..., None]) + hc * pa[..., None]
    # Bikini-Hose (oben ohne)
    if B.get('slip'):
        sl = np.array(B['slip'], np.float32) / 255
        ycut = cy - 0.05 + 1.05 * np.maximum(0, abs(x) - 0.3)
        back = z < S['root']['head'][2] + 0.2
        ytop = np.where(back, cy + 1.45, cy + 0.95)
        bik = (y > ycut) & (y < ytop) & (y > cy - 0.3) & (abs(x) < 1.6) & (y < cy + 1.6) & (ey < 0.5)
        bik &= (y > cy - 0.25)
        bf = np.asarray(Image.fromarray((bik * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
        col = col * (1 - bf[..., None]) + (sl * (0.85 + 0.15 * n1))[..., None].transpose(0, 1, 2) * bf[..., None] if False else col * (1 - bf[..., None]) + sl * (0.88 + 0.12 * n1)[..., None] * bf[..., None]
    # 0.31.0 Badekleidung für die bewegten Figuren (bade_anim.py): Bikini-Oberteil, Badehose
    if B.get('top'):
        tc = np.array(B['top'], np.float32) / 255
        nl = S['breast.L']['tail']; nr = S['breast.R']['tail']; ny_ = (nl[1] + nr[1]) / 2
        cup = np.zeros_like(x, bool)
        for nip in (nl, nr):
            dd = np.sqrt((x - nip[0]) ** 2 + ((y - nip[1]) * 1.15) ** 2); cup |= (dd < 0.62) & (z > nip[2] - 0.9)
        band = (abs(y - (ny_ - 0.42)) < 0.13) & (abs(x) < 1.75)
        strap = np.zeros_like(cup)
        for nip in (nl, nr):
            t_ = np.clip((y - nip[1]) / 1.6, 0, 1); cx_ = nip[0] * (1 - t_) + np.sign(nip[0]) * 0.55 * t_
            strap |= (y > nip[1]) & (y < nip[1] + 1.7) & (abs(x - cx_) < 0.07) & (z > 0)
        top = (cup | band | strap) & (ey < 0.5) & (y < S['neck03']['head'][1])
        tf = np.asarray(Image.fromarray((top * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
        col = col * (1 - tf[..., None]) + tc * (0.86 + 0.14 * n1)[..., None] * tf[..., None]
    if B.get('hose'):
        hc_ = np.array(B['hose'], np.float32) / 255
        ho = (y > cy - 1.0 + 0.25 * np.clip(abs(x) - 0.2, 0, 1)) & (y < cy + 1.75) & (abs(x) < 2.0) & (ey < 0.5)
        hf_ = np.asarray(Image.fromarray((ho * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
        col = col * (1 - hf_[..., None]) + hc_ * (0.84 + 0.16 * n1)[..., None] * hf_[..., None]
    # Haare
    hd = S['head']['head']; hcen = np.array([0, ey_y + 0.3, hd[2] - 0.1])
    rz = z - hcen[2]
    hairline = np.where(rz > 0.75, ey_y + 0.85, np.where(rz > 0.0, ey_y + 0.85 - (0.75 - rz) / 0.75 * 0.95, ey_y - 0.13 - np.clip(-rz / 0.9, 0, 1) * 0.95))
    ear = (abs(abs(x) - 0.72) < 0.22) & (abs(y - (ey_y - 0.25)) < 0.38) & (rz > -0.5)
    hs = B['hs']; hairc = np.array(B['hair'], np.float32) / 255
    hair = (y > hairline) & (y > S['neck03']['head'][1] - 0.1) & ~ear & (ey < 0.5)
    if hs == 'glatze':
        top = (y > ey_y + 0.85) & (rz > -0.55)
        hair &= ~top
    if hs == 'kurz':
        pass
    hf = np.asarray(Image.fromarray((hair * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    strands = noise2(H_, W_, 1, seed + 5) * 0.25 + 0.85
    col = col * (1 - hf[..., None]) + hairc * strands[..., None] * hf[..., None]
    # Augenbrauen
    for e in (eyeL, eyeR):
        bw = (abs(x - e[0] * 1.15) < 0.22) & (y > e[1] + 0.22 - 0.12 * np.clip(abs(x - e[0]) - 0.1, 0, 1)) & (y < e[1] + 0.31) & (z > e[2] - 0.05) & (ey < 0.5)
        bf = np.asarray(Image.fromarray((bw * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255 * 0.6
        col = col * (1 - bf[..., None]) + hairc * 0.6 * bf[..., None]
    # Bartschatten
    if B.get('bart'):
        jaw = (y < ey_y - 0.55) & (y > S['neck03']['head'][1] - 0.05) & (rz > 0.25) & (ey < 0.5) & (lip < 0.05)
        jf = np.asarray(Image.fromarray((jaw * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)), np.float32) / 255 * B['bart']
        col = col * (1 - jf[..., None] * 0.5) + hairc * 0.5 * jf[..., None] * 0.5
    # Augen (eigene Netze)
    for e in (eyeL, eyeR):
        r = pos - e; rl = np.maximum(np.linalg.norm(r, axis=-1), 1e-6); fw = r[..., 2] / rl
        me = ey > 0.5
        white = np.array([0.92, 0.9, 0.86]); irc = np.array(B['eye']) / 255
        sel = me & (abs(x - e[0]) < 0.3)
        c2 = np.where((fw > 0.93)[..., None], irc, white); c2 = np.where((fw > 0.985)[..., None], np.array([0.05, 0.04, 0.04]), c2)
        col = np.where(sel[..., None], c2, col)
    col = np.clip(col, 0, 1)
    # Ränder auffüllen (Mipmaps ohne dunkle Säume)
    img = (col * 255).astype(np.uint8); m = msk.copy()
    for _ in range(6):
        sh = [np.roll(img, s, a) for s in (-1, 1) for a in (0, 1)]; sm = [np.roll(m, s, a) for s in (-1, 1) for a in (0, 1)]
        add = ~m & np.any(sm, 0)
        acc = np.zeros(img.shape, np.float32); cnt = np.zeros(m.shape)
        for s_, k_ in zip(sh, sm): acc += s_ * k_[..., None]; cnt += k_
        img[add] = (acc[add] / cnt[add][:, None]).astype(np.uint8); m |= add
    img[~m] = (sk * 230).astype(np.uint8)
    return img

# ---------------- Pose ----------------
def rot(ax, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); x, y, z = np.array(ax, float) / np.linalg.norm(ax)
    return np.array([[c + x*x*(1-c), x*y*(1-c) - z*s, x*z*(1-c) + y*s], [y*x*(1-c) + z*s, c + y*y*(1-c), y*z*(1-c) - x*s], [z*x*(1-c) - y*s, z*y*(1-c) + x*s, c + z*z*(1-c)]])

def pose_mats(S, spec):
    """spec: {knochen: [(achse, grad), ...]} in Ruhelage-Weltachsen, um den Knochenkopf. '.S' = beide Seiten gespiegelt."""
    loc = {}
    for b, lst in spec.items():
        sides = [('.L', 1), ('.R', -1)] if b.endswith('.S') else [('', 1)]
        for suf, sg in sides:
            n = b[:-2] + suf if b.endswith('.S') else b
            Rm = np.eye(3)
            for ax, d in lst:
                ax = np.array(ax, float)
                if sg < 0: ax = np.array([ax[0], -ax[1], -ax[2]])  # Spiegelung an x=0
                Rm = rot(ax, d) @ Rm
            loc[n] = Rm
    G = {}
    def g(n):
        if n in G: return G[n]
        h = S[n]['head']; R = loc.get(n, np.eye(3))
        T = np.eye(4); T[:3, :3] = R; T[:3, 3] = h - R @ h
        p = S[n]['parent']; G[n] = (g(p) @ T) if p else T
        return G[n]
    for n in S: g(n)
    return G

def apply_pose(Bd, spec, P=None, W=None):
    S = Bd['S']; G = pose_mats(S, spec); P = Bd['P'] if P is None else P; W = Bd['W'] if W is None else W
    Ph = np.c_[P, np.ones(len(P))]; out = np.zeros((len(P), 3))
    for bi, n in enumerate(BN):
        w = W[:, bi]; nz = w > 0
        if not nz.any(): continue
        out[nz] += w[nz, None] * (Ph[nz] @ G[n].T)[:, :3]
    return out

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ARMDOWN = [(Z, -38)]
POSES = {
  'steht': {'upperarm01.S': [(Z, -46), (X, -4)], 'lowerarm01.S': [(X, -22)], 'upperleg01.L': [(Z, -4)], 'upperleg01.R': [(Z, -1), (X, -6)], 'lowerleg01.R': [(X, 10)], 'spine03': [(Z, 2)], 'neck02': [(Y, 6)]},
  'liegt': {'upperarm01.S': [(Z, -40)], 'lowerarm01.S': [(X, 25)], 'upperleg01.R': [(X, -28), (Z, -3)], 'lowerleg01.R': [(X, 55)], 'upperleg01.L': [(Z, -3)], 'foot.L': [(X, 30)], 'neck02': [(Y, 12), (X, -10)]},
  'bauch': {'upperarm01.S': [(Z, -40)], 'lowerarm01.S': [(X, -15)], 'upperleg01.L': [(Z, -3)], 'upperleg01.R': [(Z, -2)], 'lowerleg01.R': [(X, 35)], 'neck02': [(Y, 70)], 'head': [(Y, 10)], 'foot.S': [(X, -55)]},
  'sitzt': {'upperleg01.S': [(X, -122), (Z, -2)], 'lowerleg01.S': [(X, 75)], 'foot.S': [(X, -10)], 'upperarm01.S': [(Z, -42), (X, 38)], 'lowerarm01.S': [(X, 5)], 'spine05': [(X, -8)], 'neck02': [(X, 10)]},
}
# Lage im Raum nach der Pose: Liegen = um x kippen
LAY = {'steht': None, 'liegt': ('x', -90), 'bauch': ('x', 90), 'sitzt': ('x', 10)}

def posed(Bd, name):
    P = apply_pose(Bd, POSES[name])
    if 'bun' in Bd:
        bp, bf, bw = Bd['bun']; P = np.concatenate([P, apply_pose(Bd, POSES[name], bp, bw)])
    lay = LAY[name]
    if lay: P = P @ rot((1, 0, 0), lay[1]).T
    P = P / 10.0                                         # dm -> m
    P[:, 1] -= P[:, 1].min()
    cx, cz = (P[:, 0].min() + P[:, 0].max()) / 2, (P[:, 2].min() + P[:, 2].max()) / 2
    P[:, 0] -= cx; P[:, 2] -= cz
    if name in ('liegt', 'bauch'):
        # flacher Boden: nur leicht abflachen, damit nichts in der Luft hängt
        pass
    return P

# ---------------- GLB ----------------
def glb(path, meshes, texs):
    """meshes: Liste (P, N, UV, I, texname); texs: {texname: Bild}. Je Textur ein Material (Name 'za:…' = gemeinsames Atlasfeld im Spiel)."""
    bin_ = bytearray(); bv = []; acc = []
    def add(arr, target, comp, typ, mm=False):
        nonlocal bin_
        while len(bin_) % 4: bin_ += b'\0'
        off = len(bin_); b = arr.tobytes(); bin_ += b
        bv.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(b), **({'target': target} if target else {})})
        a = {'bufferView': len(bv) - 1, 'componentType': comp, 'count': len(arr), 'type': typ}
        if mm: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
        acc.append(a); return len(acc) - 1
    prims = []
    tl = list(texs)
    for P, N, UV, I, tk in meshes:
        pa = add(P.astype(np.float32), 34962, 5126, 'VEC3', True); na = add(N.astype(np.float32), 34962, 5126, 'VEC3')
        ua = add(UV.astype(np.float32), 34962, 5126, 'VEC2'); ia = add(I.astype(np.uint16 if len(P) < 65535 else np.uint32).ravel(), 34963, 5123 if len(P) < 65535 else 5125, 'SCALAR')
        prims.append({'attributes': {'POSITION': pa, 'NORMAL': na, 'TEXCOORD_0': ua}, 'indices': ia, 'material': tl.index(tk)})
    imgs = []
    for tk in tl:
        bio = io.BytesIO(); Image.fromarray(texs[tk]).save(bio, 'JPEG', quality=88); jb = bio.getvalue()
        while len(bin_) % 4: bin_ += b'\0'
        off = len(bin_); bin_ += jb; bv.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(jb)}); imgs.append(len(bv) - 1)
    while len(bin_) % 4: bin_ += b'\0'
    js = {'asset': {'version': '2.0', 'generator': 'hicore fkk_figuren.py (MakeHuman CC0)'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0}],
          'meshes': [{'primitives': prims}], 'accessors': acc, 'bufferViews': bv, 'buffers': [{'byteLength': len(bin_)}],
          'images': [{'bufferView': b, 'mimeType': 'image/jpeg', 'name': tk} for b, tk in zip(imgs, tl)], 'textures': [{'source': i, 'name': tk, 'sampler': 0} for i, tk in enumerate(tl)],
          'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
          'materials': [{'name': 'haut_' + tk[3:], 'pbrMetallicRoughness': {'baseColorTexture': {'index': i}, 'metallicFactor': 0, 'roughnessFactor': 0.75}} for i, tk in enumerate(tl)]}
    j = json.dumps(js, separators=(',', ':')).encode()
    while len(j) % 4: j += b' '
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(bin_)))
        f.write(struct.pack('<II', len(j), 0x4E4F534A)); f.write(j)
        f.write(struct.pack('<II', len(bin_), 0x004E4942)); f.write(bin_)

# ---------------- Vorschau (einfacher Software-Renderer) ----------------
def render(meshes, texs, path, W=360, H=480, yaw=0.5, pitch=0.25):
    allP = np.concatenate([m[0][np.unique(m[3])] for m in meshes if len(m[3])]); c = (allP.min(0) + allP.max(0)) / 2; sz = (allP.max(0) - allP.min(0)).max()
    Ry = rot((0, 1, 0), math.degrees(yaw)); Rx = rot((1, 0, 0), math.degrees(pitch)); Rm = Rx @ Ry
    fb = np.ones((H, W, 3)) * np.array([0.82, 0.86, 0.9]); zb = np.full((H, W), -1e9)
    Ldir = np.array([0.4, 0.8, 0.5]); Ldir /= np.linalg.norm(Ldir)
    for P, N, UV, I, tk in meshes:
        tex = np.asarray(texs[tk], np.float32) / 255; th, tw = tex.shape[:2]
        Q = (P - c) @ Rm.T; Nn = N @ Rm.T
        sx = W / 2 + Q[:, 0] / sz * H * 0.9; sy = H / 2 - Q[:, 1] / sz * H * 0.9; sz_ = Q[:, 2]
        for t in I:
            xa, ya = sx[t], sy[t]
            x0, x1 = int(max(0, xa.min())), int(min(W - 1, xa.max() + 1)); y0, y1 = int(max(0, ya.min())), int(min(H - 1, ya.max() + 1))
            if x1 < x0 or y1 < y0: continue
            d = (ya[1] - ya[2]) * (xa[0] - xa[2]) + (xa[2] - xa[1]) * (ya[0] - ya[2])
            if abs(d) < 1e-9: continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            l1 = ((ya[1] - ya[2]) * (xs - xa[2]) + (xa[2] - xa[1]) * (ys - ya[2])) / d; l2 = ((ya[2] - ya[0]) * (xs - xa[2]) + (xa[0] - xa[2]) * (ys - ya[2])) / d; l3 = 1 - l1 - l2
            m = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
            if not m.any(): continue
            L = np.stack([l1, l2, l3], -1)[m]; zz = L @ sz_[t]; yy = (ys[m] - 0.5).astype(int); xx = (xs[m] - 0.5).astype(int)
            ok = zz > zb[yy, xx]
            if not ok.any(): continue
            yy, xx, zz, L = yy[ok], xx[ok], zz[ok], L[ok]
            uv = L @ UV[t]; tu = np.clip((uv[:, 0] * tw).astype(int), 0, tw - 1); tv = np.clip((uv[:, 1] * th).astype(int), 0, th - 1)
            n = L @ Nn[t]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
            sh = 0.45 + 0.65 * np.clip(n @ Ldir, 0, 1) + 0.1 * np.clip(n[:, 1], 0, 1)
            fb[yy, xx] = tex[tv, tu] * sh[:, None]; zb[yy, xx] = zz
    Image.fromarray((np.clip(fb, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8)).save(path)

def add_bun(Bd):
    """Haarknoten hinten am Kopf: kleines Ellipsoid, Farbe aus einem Haarpixel des eigenen Felds."""
    S = Bd['S']; e = S['eye.L']['head']; hd = S['head']['head']
    c = np.array([0, e[1] + 0.55, hd[2] - 0.95]); r = np.array([0.42, 0.38, 0.36])
    nu, nv = 10, 7; pts = []
    for i in range(nv + 1):
        th = math.pi * i / nv
        for j in range(nu): ph = 2 * math.pi * j / nu; pts.append(c + r * [math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)])
    pts = np.array(pts); F = []
    for i in range(nv):
        for j in range(nu):
            a = i * nu + j; b = i * nu + (j + 1) % nu; F += [[a, a + nu, b], [b, a + nu, b + nu]]
    F = np.array(F); F = F[(F[:, 0] != F[:, 2])]
    W = np.zeros((len(pts), len(BN)), np.float32); W[:, BN.index('head')] = 1
    # Haarpixel: Punkt oben hinten am Kopf
    P = Bd['P'][Bd['vm']]; sc = P[:, 1] + (-(P[:, 2] - hd[2])) * 0.8 - np.abs(P[:, 0])
    vi = int(np.argmax(np.where(~Bd['eye'][Bd['vm']], sc, -9)))
    Bd['bun'] = (pts, F, W); Bd['bun_uv'] = Bd['uv'][vi]

# ---------------- Modelle ----------------
MODELS = {
  'zs_fkk_frau_liegt': [('w_jung', 'liegt', (0, 0, 0), 0)],
  'zs_fkk_frau_bauch': [('w_alt', 'bauch', (0, 0, 0), 0)],
  'zs_fkk_frau_sitzt': [('w_jung', 'sitzt', (0, 0, 0), 0)],
  'zs_fkk_frau_steht': [('w_alt', 'steht', (0, 0, 0), 0)],
  'zs_fkk_mann_liegt': [('m_alt', 'liegt', (0, 0, 0), 0)],
  'zs_fkk_mann_sitzt': [('m_jung', 'sitzt', (0, 0, 0), 0)],
  'zs_fkk_mann_steht': [('m_jung', 'steht', (0, 0, 0), 0)],
  'zs_fkk_paar':       [('w_jung', 'bauch', (-0.45, 0, 0), 0), ('m_jung', 'liegt', (0.45, 0, 0), 0)],
  'zs_oben_liegt':     [('o_jung', 'liegt', (0, 0, 0), 0)],
  'zs_oben_bauch':     [('o_alt', 'bauch', (0, 0, 0), 0)],
  'zs_oben_sitzt':     [('o_alt', 'sitzt', (0, 0, 0), 0)],
}

def main():
    os.makedirs(OUT, exist_ok=True)
    need = sorted({b for v in MODELS.values() for b, *_ in v})
    BD = {}; TEX = {}
    for k in need:
        B = BODIES[k]; Bd = build_body(k, B); vm, ind, uv = make_uv(Bd)
        img = paint(Bd, vm, ind, uv, (TS // 2, TS))
        Bd.update(vm=vm, ind=ind, uv=uv, img=img); BD[k] = Bd
        if B['hs'] == 'dutt': add_bun(Bd)
        T = TEX.setdefault(B['tex'], np.zeros((TS, TS, 3), np.uint8)); T[:, B['half'] * TS // 2:(B['half'] + 1) * TS // 2] = img
        print(k, 'Dreiecke', len(ind), 'Punkte', len(vm), flush=True)
    for k, T in TEX.items(): Image.fromarray(T).save(f'{OUT}/{k}.png')
    info = {}
    for mn, lst in MODELS.items():
        meshes = []; T = {'za:' + BD[b]['B']['tex']: TEX[BD[b]['B']['tex']] for b, *_ in lst}
        for i, (b, ps, off, yaw) in enumerate(lst):
            Bd = BD[b]; P = posed(Bd, ps); P = P @ rot((0, 1, 0), yaw).T + np.array(off)
            N = vnormals(P[:len(Bd['P'])], Bd['F'])
            half = Bd['B']['half']; tn = 'za:' + Bd['B']['tex']
            UV = Bd['uv'].copy(); UV[:, 0] = (UV[:, 0] + half) / 2; UV[:, 1] = 1 - UV[:, 1]
            nb = len(Bd['P']); meshes.append((P[:nb][Bd['vm']], N[Bd['vm']], UV, Bd['ind'].reshape(-1, 3), tn))
            if 'bun' in Bd:
                bp, bf, _ = Bd['bun']; Pb = P[nb:]; Nb = vnormals(Pb, bf); u = Bd['bun_uv'].copy(); u[0] = (u[0] + half) / 2; u[1] = 1 - u[1]
                meshes.append((Pb, Nb, np.tile(u, (len(Pb), 1)), bf, tn))
        allP = np.concatenate([m[0] for m in meshes]); mn_ = allP.min(0); mx = allP.max(0)
        for m in meshes: m[0][:, 1] -= mn_[1]
        sz = mx - mn_; info[mn] = dict(h=round(float(sz[1]), 3), len=round(float(max(sz[0], sz[2])), 3), tris=int(sum(len(m[3]) for m in meshes)))
        glb(f'{OUT}/{mn}.glb', meshes, T)
        if PREV:
            render(meshes, T, f'{OUT}/{mn}_a.png', yaw=0.6, pitch=0.35 if 'steht' not in mn else 0.1)
            render(meshes, T, f'{OUT}/{mn}_b.png', yaw=3.6, pitch=0.35 if 'steht' not in mn else 0.1)
        print(mn, info[mn], flush=True)
    json.dump(info, open(f'{OUT}/info.json', 'w'), indent=1)

if __name__ == '__main__':
    main()
