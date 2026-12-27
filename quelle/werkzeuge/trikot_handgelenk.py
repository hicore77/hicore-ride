"""0.363.1 Lila Fleck am Handschuh: In den Trikotbildern jer/tex_*.jpg blieben am Rand des Handgelenks (Ruheform |x| 0,40 bis 0,50) Bildpunkte in der
Platzhalterfarbe 255,0,255 aus gen_jerseys.py stehen (bei eyb und petz weiß). Ein Trikot endet mit dem kurzen Ärmel bei |x| 0,32, alles weiter außen kommt aus der Grundtextur.
Nach jedem neuen Trikotbild laufen lassen, danach die KTX-Datei neu: rm ktx/z/f_jer_<name>.ktx2 && node werkzeuge/ktx/ktx_glb.mjs 4
Aufruf: python3 werkzeuge/trikot_handgelenk.py [pruefen]   (ändert nur Bilder mit Abweichung; pruefen = nur melden). Braucht scipy."""
import sys, glob, os
import numpy as np
from PIL import Image, JpegImagePlugin
from scipy import ndimage
import kleid_maske as K
D = K.D; AB = 0.35

def main():
    d = K.load(D+'rider.glb'); R, cov = K.raster_uv(d['TEXCOORD_0'], d['idx'], np.abs(d['POSITION'][:, :1]), 1024)
    ix = ndimage.distance_transform_edt(~cov, return_distances=False, return_indices=True); x = R[ix[0], ix[1], 0]   # Ränder außerhalb der Figur gehören zum nächsten Stück
    B = np.asarray(Image.open(D+'rtex/base2.jpg').convert('RGB')).astype(np.int16)
    for f in sorted(glob.glob(D+'jer/tex_*.jpg')):
        I = Image.open(f); qt, ss = I.quantization, JpegImagePlugin.get_sampling(I); a = np.asarray(I.convert('RGB')).astype(np.int16); m = (x > AB) & (np.abs(a-B).max(2) > 24); n = int((m & cov).sum()); lila = int(((np.minimum(a[..., 0], a[..., 2])-a[..., 1] > 45) & cov).sum())
        if n >= 20 and 'pruefen' not in sys.argv:
            z = ndimage.binary_dilation(m, iterations=5) & (x > AB); o = a.copy(); o[z] = B[z]; Image.fromarray(o.astype(np.uint8)).save(f, qtables=qt, subsampling=ss, optimize=True)   # gleiche Tabellen: sonst unverändert
        print(os.path.basename(f), 'fremde Punkte hinter dem Ärmel', n, 'davon/insgesamt lila', lila, os.path.getsize(f))

if __name__ == '__main__': main()
