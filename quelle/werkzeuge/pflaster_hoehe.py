#!/usr/bin/env python3
"""0.345.0 Höhenbild zum Kopfsteinpflaster-Foto (quelle/texjpg/pflaster.jpg) für das erhabene Pflaster (PFL/pflFx in quelle/gpu/src.html).
Aufruf: python3 pflaster_hoehe.py        (braucht numpy, Pillow, scipy, scikit-image)
Ergebnis: quelle/texpfl/pflaster_h.jpg, 512 x 512, nahtlos: R,G = Neigung (0,5 = eben), B = Höhe (1 = Steinkopf, 0 = Fuge).
Weg: Fugen erkennen (dunkler als die Umgebung, körnig, wärmerer Ton) -> Steine einzeln trennen (Wasserscheide) -> Wölbung aus dem Abstand zur Fuge,
je Stein etwas andere Höhe und Schräglage, dazu die feine Struktur aus dem Foto."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ni
from skimage.morphology import h_maxima
from skimage.segmentation import watershed

HIER = os.path.dirname(os.path.abspath(__file__))
QUELLE, ZIEL = os.path.join(HIER, '../texjpg/pflaster.jpg'), os.path.join(HIER, '../texpfl/pflaster_h.jpg')
S, PAD = 512, 96            # Bildgröße, gespiegelter Rand für nahtlose Übergänge
KACHEL, TIEFE = 1.25, 0.03  # Meter je Bild (ts in orBuilder), Höhenunterschied Steinkopf zu Fuge in Metern


def stufe(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def fugen(im):
    """Kennzahl je Bildpunkt: groß = Fuge."""
    g = lambda a, s: ni.gaussian_filter(a, s, mode='wrap')
    hell, warm = im @ np.array([.3, .59, .11], np.float32), im[..., 0] - im[..., 2]
    streu = np.sqrt(np.maximum(0, g(hell * hell, 2.0) - g(hell, 2.0) ** 2))
    return (g(hell, 22) - g(hell, 1.2)) * 3.0 + (g(streu, 1.5) - 0.03) * 7.0 + (g(warm, 1.5) - g(warm, 30)) * 1.5


def steine(J):
    """Nummer je Stein (0 = Fuge), auf dem um PAD erweiterten Bild."""
    maske = ni.gaussian_filter(np.pad(J, PAD, mode='wrap'), 1.6) < np.percentile(J, 58)
    maske = ni.binary_fill_holes(ni.binary_opening(maske, iterations=2))
    abstand = ni.gaussian_filter(ni.distance_transform_edt(maske), 2.5)
    kerne, _ = ni.label(h_maxima(np.round(abstand, 2), 2.0))
    nr = watershed(-abstand, kerne, mask=maske)
    groesse = ni.sum(np.ones_like(nr), nr, np.arange(1, nr.max() + 1))
    nr[np.isin(nr, np.where(groesse < 260)[0] + 1)] = 0
    return nr


def hoehe(im, nr):
    grenze = np.zeros(nr.shape, bool)
    for ax in (0, 1):
        d = np.roll(nr, -1, ax) != nr
        grenze |= d | np.roll(d, 1, ax)
    innen = (nr > 0) & ~grenze
    tief = ni.gaussian_filter(ni.distance_transform_edt(innen) - ni.distance_transform_edt(~innen), 1.6)
    hell = np.pad(im @ np.array([.3, .59, .11], np.float32), PAD, mode='wrap')
    fein = ni.gaussian_filter(hell, 0.9) - ni.gaussian_filter(hell, 7)
    nah = ni.distance_transform_edt(nr == 0, return_distances=False, return_indices=True)
    je = nr[nah[0], nah[1]]
    y, x = np.mgrid[0:nr.shape[0], 0:nr.shape[1]]
    ids = np.arange(nr.max() + 1)
    my, mx = np.nan_to_num(ni.mean(y, nr, ids)), np.nan_to_num(ni.mean(x, nr, ids))
    # Zufall aus der Lage im Bild: derselbe Stein am linken und rechten Rand bekommt dieselben Werte
    ky, kx = np.round((my - PAD) % S / 6), np.round((mx - PAD) % S / 6)
    zufall = lambda k: np.modf(np.abs(np.sin(ky * 12.9898 + kx * 78.233 + k * 37.719) * 43758.5453))[0] - 0.5
    schraeg = np.clip((x - mx[je]) / 30 * (zufall(2) * .34)[je] + (y - my[je]) / 30 * (zufall(3) * .34)[je], -.16, .16)
    anstieg, woelbung = stufe(-7.0, 6.5, tief), 1 - np.exp(-np.maximum(tief, 0) / 9.0)
    H = anstieg * (0.74 + 0.16 * woelbung + zufall(1)[je] * 0.156 + schraeg * 0.7) + fein * (0.55 * anstieg + 0.35) + (1 - anstieg) * 0.06
    H = ni.gaussian_filter(np.clip(H, 0, 1.05)[PAD:-PAD, PAD:-PAD], 0.6, mode='wrap')
    return np.clip((H - H.min()) / (np.percentile(H, 99.8) - H.min()), 0, 1)


def main():
    im = np.asarray(Image.open(QUELLE).convert('RGB').resize((S, S))).astype(np.float32) / 255
    nr = steine(fugen(im))
    H = hoehe(im, nr)
    k = TIEFE / (KACHEL / S)
    nx, ny = -(np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 * k, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 * k
    l = np.sqrt(nx * nx + ny * ny + 1)
    aus = np.stack([nx / l * .5 + .5, ny / l * .5 + .5, H], -1)
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    Image.fromarray(np.round(aus * 255).astype(np.uint8)).save(ZIEL, quality=90, subsampling=0)
    print('Steine (mit Rand)', nr.max(), '· Fugenanteil', round(float((H < .35).mean()), 2), '·', os.path.getsize(ZIEL), 'Byte')


if __name__ == '__main__':
    main()
