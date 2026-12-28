#!/usr/bin/env python3
# 0.422.0 Feldgehölze in den Karten der Runden-Welten (Sächsische Schweiz, ERZTALER) nachtragen.
# lc.png ist aus OSM gemalt: erst Wald, dann Acker. Kleine Gehölze, die in OSM mitten in einer Ackerfläche liegen, waren dadurch übermalt und standen nur noch im groben 40-m-Waldraster (res.json).
# Das Spiel nimmt auf Ackerzellen dieses grobe Raster nicht mehr (gnForest), sonst stehen am Waldrand Bäume bis 40 m weit im Korn. Damit die echten Gehölze bleiben, werden sie hier
# in lc.png eingetragen: Ackerzellen im 40-m-Raster (und bis 20 m daneben), die im Satellitenbild deutlich dunkler sind als das Feld ringsum, als Gruppe ab 4 Zellen, deren Kern mindestens 20 m vom
# übrigen Wald entfernt ist (alles näher am Wald ist nur Überstand des groben Rasters oder Schatten).
# Aufruf: python3 wald_feld.py [nur-zaehlen]   (braucht numpy, scipy, Pillow). Nach sax_bau.py/erz_bau.py laufen lassen, danach build_gpu.py. Zweimal laufen lassen ändert nichts mehr.
import sys, os, json, base64
import numpy as np, scipy.ndimage as nd
from PIL import Image
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'

def gehoelze(lc, fo, L):
    acker, wald = lc == 3, lc == 1
    fern = ~nd.binary_dilation(wald, np.ones((3, 3)), iterations=2)          # mindestens 20 m vom Wald
    lab, n = nd.label(acker & fo & fern, np.ones((3, 3))); out = np.zeros(lc.shape, bool); H, W = lc.shape
    for k, s in enumerate(nd.find_objects(lab), 1):
        a = slice(max(0, s[0].start - 8), min(H, s[0].stop + 8)); b = slice(max(0, s[1].start - 8), min(W, s[1].stop + 8))
        kern = lab[a, b] == k; um = acker[a, b] & ~nd.binary_dilation(fo[a, b], np.ones((3, 3)))   # Feld ringsum
        if um.sum() < 20: continue
        dunkel = acker[a, b] & (L[a, b] < min(60, 0.68 * np.median(L[a, b][um]))) & nd.binary_dilation(fo[a, b] & acker[a, b], np.ones((3, 3)), iterations=2)
        g, m = nd.label(dunkel, np.ones((3, 3)))
        for q in np.unique(g[kern & dunkel]):
            if q and (g == q).sum() >= 4: out[a, b] |= g == q
    return out

if __name__ == '__main__':
    for w in ('sax', 'erz', 'erz40', 'erz60', 'erz80', 'erz150'):
        d = Q + w + '/'
        if not os.path.exists(d + 'lc.png'): continue
        x0, z0, c = json.load(open(d + 'meta.json'))['lc'][:3]; lc = np.asarray(Image.open(d + 'lc.png').convert('L')).copy(); H, W = lc.shape
        fx, fz, fc, fw, fh, fb = json.load(open(d + 'res.json'))['forest']; F = np.unpackbits(np.frombuffer(base64.b64decode(fb), np.uint8))[:fw * fh].reshape(fh, fw) > 0
        i = np.floor((x0 + (np.arange(W) + 0.5) * c - fx) / fc).astype(int); j = np.floor((z0 + (np.arange(H) + 0.5) * c - fz) / fc).astype(int); fo = F[np.ix_(j.clip(0, fh - 1), i.clip(0, fw - 1))] & ((j >= 0) & (j < fh))[:, None] & ((i >= 0) & (i < fw))[None]
        L = np.asarray(Image.open(d + 'sat_near.jpg').convert('RGB'))[:H, :W].astype(np.float32).mean(2)
        neu = gehoelze(lc, fo, L); roh = (lc == 3) & fo
        print('%-6s Acker %6d ha, im 40-m-Waldraster %4d ha, davon als Gehölz eingetragen %5.1f ha in %d Gruppen' % (w, (lc == 3).sum() * c * c / 1e4, roh.sum() * c * c / 1e4, neu.sum() * c * c / 1e4, nd.label(neu, np.ones((3, 3)))[1]))
        if len(sys.argv) < 2 and neu.any(): lc[neu] = 1; Image.fromarray(lc).save(d + 'lc.png', optimize=True)
