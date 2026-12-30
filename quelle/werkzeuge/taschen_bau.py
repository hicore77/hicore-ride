# Trikottaschen (0.359.0): Gitter der drei Rückentaschen auf der Fahrerfigur und Farbbild der Taschen je Trikot.
# Das Gitter liegt auf den Dreiecken der Figur (Dreieck + Anteile), damit es für jede verformte Figur (Radfahrerin) und jede Haltung passt; Beulen rechnet das Spiel (Modul TASCHE).
# Aufruf: /tmp/bv/bin/python taschen_bau.py /tmp/jkcap      (rest.json aus tests/tjkcap.js)  →  ../rtex/taschen.json, ../rtex/taschen.jpg
# Nötig nach Änderungen an rider.glb, an der Ruhelage (makeGLBRider: gluteFix, waistFix) oder an einem Trikotbild.
import sys, os, json, numpy as np
from numba import njit
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)) + '/../'; R = json.load(open(sys.argv[1] + '/rest.json'))
P = np.array(R['rest']).reshape(-1, 3); F = np.array(R['idx']).reshape(-1, 3); UV = np.array(R['uv']).reshape(-1, 2)
S, Y0, Y1 = 0.172, 1.021, 1.207        # halbe Breite über den Rücken gemessen, Boden (über dem Bund), Öffnung (gemalte Naht im Trikotbild)
NU, NV = 30, 14                         # Felder quer (10 je Tasche) und hoch
JER = ['std', 'eyb', 'petz', 'navy', 'sand', 'patch', 'sprint', 'berg', 'lausche', 'gelb', 'rosa', 'bogen', 'srg', 'magenta', 'koenig', 'waben', 'linie', 'verlauf', 'mond', 'molt', 'schach', 'celeste', 'streif']; TW, TH = 256, 136; G_ = 5   # Bild je Trikot, G_ × G_ Kacheln (im Spiel TASCHEN.g)

@njit(cache=True)
def strahl(P, F, T, y, a):   # aus der Körperachse (0, y, 0) waagerecht nach hinten, Winkel a: äußerster Treffer
    dx, dz = np.sin(a), -np.cos(a); best = -1.0; bf = -1; b1 = 0.0; b2 = 0.0
    for f in T:
        A, B, C = P[F[f, 0]], P[F[f, 1]], P[F[f, 2]]
        e1x, e1y, e1z = B[0] - A[0], B[1] - A[1], B[2] - A[2]; e2x, e2y, e2z = C[0] - A[0], C[1] - A[1], C[2] - A[2]
        px, py, pz = -dz * e2y, dz * e2x - dx * e2z, dx * e2y; det = e1x * px + e1y * py + e1z * pz
        if abs(det) < 1e-12: continue
        tx, ty, tz = -A[0], y - A[1], -A[2]; u = (tx * px + ty * py + tz * pz) / det
        if u < -1e-6 or u > 1 + 1e-6: continue
        qx, qy, qz = ty * e1z - tz * e1y, tz * e1x - tx * e1z, tx * e1y - ty * e1x; v = (dx * qx + dz * qz) / det
        if v < -1e-6 or u + v > 1 + 1e-6: continue
        t = (e2x * qx + e2y * qy + e2z * qz) / det
        if 0.02 < t < 0.205 and t > best: best = t; bf = f; b1 = u; b2 = v
    return best, bf, b1, b2
lo, hi = P[F][:, :, 1].min(1), P[F][:, :, 1].max(1)
def reihe(y, ss):   # Treffer in Bogenlängen ss (+ = links) auf Höhe y
    T = np.where((lo <= y) & (hi >= y))[0]; A = np.radians(np.arange(-100, 100.01, 0.5)); r = np.array([strahl(P, F, T, y, a)[0] for a in A]); ok = r > 0; r = np.interp(A, A[ok], r[ok])
    q = np.stack([np.sin(A) * r, -np.cos(A) * r], 1); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); l -= np.interp(0, A, l); return [strahl(P, F, T, y, a) for a in np.interp(ss, l, A)]
G = [reihe(y, np.linspace(S, -S, NU + 1)) for y in np.linspace(Y0, Y1, NV + 1)]
idx = [int(v) for z in G for (_, f, _, _) in z for v in F[f]]; ba = [round(float(v), 4) for z in G for (_, _, u, w) in z for v in (u, w)]; assert min(f for z in G for (_, f, _, _) in z) >= 0
json.dump(dict(nu=NU, nv=NV, y0=Y0, y1=Y1, s=S, jer=JER, g=G_, i=idx, b=ba), open(D + 'rtex/taschen.json', 'w'), separators=(',', ':'))
pix = [reihe(y, S - (np.arange(TW) + 0.5) / TW * 2 * S) for y in Y1 - (np.arange(TH) + 0.5) / TH * (Y1 - Y0)]
uv = np.array([[UV[F[f, 0]] * (1 - u - w) + UV[F[f, 1]] * u + UV[F[f, 2]] * w for (_, f, u, w) in z] for z in pix]) % 1.0
out = np.zeros((TH * G_, TW * G_, 3), np.uint8)
for k, n in enumerate(JER):
    I = np.array(Image.open(D + ('rtex/base2.jpg' if n == 'std' else 'jer/tex_%s.jpg' % n)).convert('RGB')).astype(np.float32); h, w = I.shape[:2]; X = uv[..., 0] * w - 0.5; Y = uv[..., 1] * h - 0.5; x0 = np.floor(X).astype(int); y0 = np.floor(Y).astype(int); fx = (X - x0)[..., None]; fy = (Y - y0)[..., None]
    g = lambda a, b: I[np.clip(b, 0, h - 1), np.clip(a, 0, w - 1)]; c = (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy
    out[(k // G_) * TH:(k // G_ + 1) * TH, (k % G_) * TW:(k % G_ + 1) * TW] = np.clip(c, 0, 255).astype(np.uint8)
Image.fromarray(out).save(D + 'rtex/taschen.jpg', quality=90); print('Gitter', NU, 'x', NV, 'Dreiecke der Figur', len(set(f for z in G for (_, f, _, _) in z)), 'Bild', os.path.getsize(D + 'rtex/taschen.jpg') // 1024, 'KB', 'Daten', os.path.getsize(D + 'rtex/taschen.json') // 1024, 'KB')
