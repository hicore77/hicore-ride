#!/usr/bin/env python3
# 0.478.0 Amtliche Laserscan-Höhen fürs Dreiländereck laden: Sachsen DGM1 (© GeoSN, dl-de/by-2-0), Tschechien DMR 5G (© ČÚZK, CC BY 4.0). Schreibt ein 5-m-Raster in UTM 33 (EPSG:25833), Zeile 0 = Norden.
# Aufruf: python3 zittau_dgm_holen.py ORDNER sn, danach python3 zittau_dgm_holen.py ORDNER cz DUMP.json … und python3 zittau_dgm_holen.py ORDNER flicken      ORDNER/sn.npy, ORDNER/cz.npy: float32, NaN = keine Daten, Ecke oben links E0/N1. Fortsetzbar (ORDNER/sn_fertig.json). Rund 7 GB Verkehr, bleibt nichts davon liegen.
# Schneller: dreiland_dgm5.npz aus /mnt/project-files/dreilaendereck/dgm/ nach ORDNER kopieren, dann python3 zittau_dgm_holen.py ORDNER auspacken (20 s)
# Hosts: geocloud.landesvermessung.sachsen.de, ags.cuzk.cz (in der Umgebung seit 29.12.2026 freigegeben). Freigabekennung der sächsischen Kacheln: https://www.geodaten.sachsen.de/batch-download-4719.html
import sys, os, io, json, zipfile, time, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
E0, E1, N0, N1, C = 448000, 506000, 5624000, 5682000, 5.0   # Rahmen (m)
W, H = int((E1 - E0) / C), int((N1 - N0) / C)
def holen(u, t=120):
    for k in range(4):
        r = subprocess.run(['curl', '-s', '-m', str(t), '-w', '%{stderr}%{http_code}', u], capture_output=True); c = r.stderr.decode()[-3:]
        if c == '200': return r.stdout
        if c in ('404', '403'): return None
        time.sleep(2 * 2 ** k)
    raise RuntimeError('Laden fehlgeschlagen ' + c + ' ' + u)
def mittel(a, n):
    h, w = a.shape; return a.reshape(h // n, n, w // n, n).mean((1, 3))
def sn(od):
    F = os.path.join(od, 'sn_fertig.json'); P = os.path.join(od, 'sn.npy'); done = json.load(open(F)) if os.path.exists(F) else {}
    M = np.lib.format.open_memmap(P, 'r+' if os.path.exists(P) else 'w+', np.float32, (H, W)); 
    if not done: M[:] = np.nan
    T = [(e, n) for e in range(E0 // 1000, E1 // 1000, 2) for n in range(N0 // 1000, N1 // 1000, 2) if '%d_%d' % (e, n) not in done]
    def eins(t):
        e, n = t; z = holen('https://geocloud.landesvermessung.sachsen.de/public.php/dav/files/JCcXyifaNdLDnxZ/dgm1_33%d_%d_2_sn_tiff.zip' % (e, n))
        if z is None or z[:2] != b'PK': return t, None
        q = zipfile.ZipFile(io.BytesIO(z)); f = [x for x in q.namelist() if x.endswith('.tif')][0]; a = np.array(Image.open(io.BytesIO(q.read(f)))).astype(np.float64); a[(a < -50) | (a > 2000)] = np.nan
        assert a.shape == (2000, 2000), a.shape
        return t, mittel(a, 5).astype(np.float32)
    k = 0; t0 = time.time()
    with ThreadPoolExecutor(6) as X:
        for t, a in X.map(eins, T):
            if a is not None: r = int((N1 - (t[1] + 2) * 1000) / C); c = int((t[0] * 1000 - E0) / C); M[r:r + 400, c:c + 400] = a
            done['%d_%d' % t] = int(a is not None); k += 1
            if k % 40 == 0: M.flush(); json.dump(done, open(F, 'w')); print(k, '/', len(T), 'da', sum(done.values()), round(time.time() - t0), 's', flush=True)
    M.flush(); json.dump(done, open(F, 'w')); print('fertig', sum(done.values()), 'Kacheln', round(time.time() - t0), 's')
def utm(x, z):   # Spielkoordinaten Dreiländereck → UTM 33 (GRS80), auf 1 cm genau
    KX = 111320 * np.cos(np.radians(50.85)); lon = 14.74 + np.asarray(x, float) / KX; lat = 50.85 - np.asarray(z, float) / 111320
    a, f = 6378137.0, 1 / 298.257222101; e2 = f * (2 - f); ep = e2 / (1 - e2); p = np.radians(lat); s = np.sin(p); c = np.cos(p); n = a / np.sqrt(1 - e2 * s * s); T = (s / c) ** 2; q = ep * c * c; A = np.radians(lon - 15) * c
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * np.sin(2 * p) + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * np.sin(4 * p) - (35 * e2 ** 3 / 3072) * np.sin(6 * p))
    return 500000 + 0.9996 * n * (A + (1 - T + q) * A ** 3 / 6 + (5 - 18 * T + T * T + 72 * q - 58 * ep) * A ** 5 / 120), 0.9996 * (m + n * s / c * (A * A / 2 + (5 - T + 9 * q + 4 * q * q) * A ** 4 / 24 + (61 - 58 * T + T * T + 600 * q - 330 * ep) * A ** 6 / 720))
def cz(od, *dumps):   # nur 2-km-Blöcke, in denen Sachsen fehlt und Straßen oder Wege liegen (DUMPs aus tests/tnetzdump_snip.js) oder die im Rahmen des Höhenmodells an solche grenzen
    S = np.load(os.path.join(od, 'sn.npy'), mmap_mode='r'); P = os.path.join(od, 'cz.npy'); F = os.path.join(od, 'cz_fertig.json'); done = json.load(open(F)) if os.path.exists(F) else {}
    M = np.lib.format.open_memmap(P, 'r+' if os.path.exists(P) else 'w+', np.float32, (H, W))
    if not done: M[:] = np.nan
    from netz_steigung import lade
    X = np.concatenate(lade(dumps)[1]); e, n = utm(X[:, 0], X[:, 1]); r = np.clip(((N1 - n) / C).astype(int), 0, H - 1); c = np.clip(((e - E0) / C).astype(int), 0, W - 1); leer = ~np.isfinite(np.asarray(S)[r, c]); Z = np.zeros((H // 400, W // 400), int); np.add.at(Z, (r[leer] // 400, c[leer] // 400), 1)
    T = [(int(i), int(j)) for i, j in np.argwhere(Z > 20) if '%d_%d' % (i, j) not in done]; T += [t for t in (tuple(map(int, b.split('_'))) for b in os.environ.get('BLOECKE', '').split(',') if b) if t not in T and '%d_%d' % t not in done];   # BLOECKE=20_11,… = Lücken ohne Wege nachladen
    print('Netzpunkte ohne Sachsen-Daten %.1f %%, Blöcke %d' % (100 * leer.mean(), len(T)), flush=True)
    def eins(t):
        e, n = E0 + t[1] * 2000, N1 - (t[0] + 1) * 2000; u = 'https://ags.cuzk.cz/arcgis2/rest/services/dmr5g/ImageServer/exportImage?bbox=%d,%d,%d,%d&bboxSR=25833&imageSR=25833&size=800,800&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation&f=image' % (e, n, e + 2000, n + 2000)
        for k in range(4):   # ab und zu abgeschnittene Bilder; unter 5 kB = Block ganz außerhalb Tschechiens
            try:
                z = holen(u, 120)
                if len(z) < 5000: return t, None
                a = np.array(Image.open(io.BytesIO(z))).astype(np.float64); break
            except (OSError, RuntimeError):
                if k == 3: return t, None
                time.sleep(3)
        a[(a < 50) | (a > 2000)] = np.nan; return t, mittel(a, 2).astype(np.float32)
    t0 = time.time(); k = 0
    with ThreadPoolExecutor(4) as X:
        for t, a in X.map(eins, T):
            if a is None: done['%d_%d' % t] = 0; continue
            M[t[0] * 400:t[0] * 400 + 400, t[1] * 400:t[1] * 400 + 400] = a; done['%d_%d' % t] = round(float(np.isfinite(a).mean()), 2); k += 1; M.flush(); json.dump(done, open(F, 'w')); print(k, t, done['%d_%d' % t], round(time.time() - t0), 's', flush=True)
def flicken(od):   # Sachsen füllt an zwei Stellen hinter der Grenze (bei Rumburk/Jiříkov) glatte Flächen auf, dort bis 27 m daneben (Wand quer über den Weg): große zusammenhängende Abweichungen von Tschechien samt 60 m Rand aus sn.npy nehmen. Nach cz, vor packen.
    from scipy import ndimage as nd
    S = np.load(os.path.join(od, 'sn.npy'), mmap_mode='r+'); Z = np.load(os.path.join(od, 'cz.npy'), mmap_mode='r'); u = np.asarray(S[::7, ::7]) - np.asarray(Z[::7, ::7]); off = float(np.nanmedian(u)); D = np.zeros((H, W), bool)
    for r in range(0, H, 400): d = np.abs(np.asarray(S[r:r + 400]) - np.asarray(Z[r:r + 400]) - off); D[r:r + 400] = np.isfinite(d) & (d > 1.5)
    J, m = nd.label(D); n = np.bincount(J.ravel()); g = [i for i in range(1, m + 1) if n[i] * C * C > 50000]
    for i, b in zip(g, [nd.find_objects(J)[i - 1] for i in g]):
        q = tuple(slice(max(0, k.start - 14), k.stop + 14) for k in b); w = nd.binary_dilation(J[q] == i, iterations=12) & np.isfinite(np.asarray(Z[q])); a = np.asarray(S[q]).copy(); a[w] = np.nan; S[q] = a; print('Flicken', int(n[i] * C * C), 'm², UTM', int(E0 + b[1].start * C), int(N1 - b[0].start * C))
    S.flush()
def packen(od):   # beide Länder zusammen (Tschechien an Sachsen angeglichen), int16 in dm: ORDNER/dreiland_dgm5.npz, rund 60 MB; liegt fertig in /mnt/project-files/dreilaendereck/dgm/
    S, Z = (np.load(os.path.join(od, n + '.npy'), mmap_mode='r') for n in ('sn', 'cz')); u = np.asarray(S[::7, ::7]) - np.asarray(Z[::7, ::7]); off = float(np.nanmedian(u)); o = np.empty((H, W), np.int16); q = np.zeros((H, W), bool)
    for r in range(0, H, 400): s = np.asarray(S[r:r + 400]); m = np.isfinite(s); a = np.where(m, s, np.asarray(Z[r:r + 400]) + off); q[r:r + 400] = m; o[r:r + 400] = np.where(np.isfinite(a), np.round(np.nan_to_num(a) * 10), -32768).astype(np.int16)
    d = o.copy(); d[:, 1:] = (o[:, 1:].astype(np.int32) - o[:, :-1]).astype(np.int16); np.savez_compressed(os.path.join(od, 'dreiland_dgm5.npz'), d=d, sn=np.packbits(q, axis=1))
def auspacken(od):   # dreiland_dgm5.npz → sn.npy (nur Sachsen) und cz.npy (alles, schon angeglichen); danach laufen zittau_dgm.py und runden_steigung.py ohne neues Laden
    x = np.load(os.path.join(od, 'dreiland_dgm5.npz')); o = np.cumsum(x['d'], axis=1, dtype=np.int16); a = np.where(o > -32768, o / 10, np.nan).astype(np.float32); np.save(os.path.join(od, 'cz.npy'), a); a[np.unpackbits(x['sn'], axis=1)[:, :W] == 0] = np.nan; np.save(os.path.join(od, 'sn.npy'), a)
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.makedirs(sys.argv[1], exist_ok=True); {'sn': sn, 'cz': cz, 'flicken': flicken, 'packen': packen, 'auspacken': auspacken}[sys.argv[2]](*[sys.argv[1]] + sys.argv[3:])
