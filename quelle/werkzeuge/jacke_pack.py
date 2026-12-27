# Regenjacke, Schritt 4 (0.353.0): Simulation → Spieldatei. jedes 2. Bild (15/s), int16 (0,2 mm), zeitlich zweite Differenz, Bytes getrennt, gzip → ca. ein Drittel der alten Größe.
# Aufbau (entpackt): 'JK02', u32 N, Dreiecke, Bilder, Bezugspunkt, fps; f32 t0, Schrittweite; u16 Dreiecke; f32 Bezugspunkt je Bild; f32 Ruhelage je Punkt; u8 niedrige Bytes, u8 hohe Bytes (je Bilder × N × 3)
# Aufruf: jacke_pack.py /tmp/jkcap an|aus /tmp/jk/an.npz ../rtex/jacke_an.bin
import sys, json, struct, gzip, os, numpy as np
cap, ID, simf, outf = sys.argv[1:5]; S = np.load(simf); X, F, V0, f0, FPS = S['X'][::2], S['F'], S['V0'], int(S['f0']), int(S['FPS']); NFr, N = X.shape[:2]; SC = 1 / 5000.0
R = json.load(open(cap + '/rest.json')); P = np.array(R['rest']).reshape(-1, 3); ref = int(np.argmin(np.linalg.norm(P - np.array([0, 1.30, -0.12]), axis=1))); si = np.array(R['si']).reshape(-1, 4)[ref]; sw = np.array(R['sw']).reshape(-1, 4)[ref]; sw = sw / sw.sum(); ph = np.append(P[ref], 1)
fr = json.load(open(cap + '/' + ID + '.json'))['fr']; rp = np.array([sum(sw[k] * (np.array(fr[f0 + 2 * i]['m'][si[k]]).reshape(4, 4).T @ ph)[:3] for k in range(4)) for i in range(NFr)])
q = np.clip(np.round(X / SC), -32767, 32767).astype(np.int32); r = q.copy(); r[1] = q[1] - q[0]; r[2:] = q[2:] - 2 * q[1:-1] + q[:-2]; r = r.astype('<i2'); zz = ((r.astype(np.int32) << 1) ^ (r.astype(np.int32) >> 31)).astype(np.uint32) & 0xffff
raw = struct.pack('<4s5I2f', b'JK02', N, len(F), NFr, ref, FPS // 2, f0 / FPS, SC) + F.astype('<u2').tobytes() + rp.astype('<f4').tobytes() + V0.astype('<f4').tobytes() + (zz & 255).astype('u1').tobytes() + (zz >> 8).astype('u1').tobytes()
open(outf, 'wb').write(gzip.compress(raw, 9, mtime=0)); print(outf, os.path.getsize(outf) // 1024, 'KB, Bilder', NFr, 't', f0 / FPS, 'bis', f0 / FPS + (NFr - 1) * 2 / FPS)
