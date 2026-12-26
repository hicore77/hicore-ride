#!/usr/bin/env python3
"""0.311.0 Eigene Zweigkarten für Buche, Linde, Birke und Ahorn (Sonneninsel).

Setzt aus den vorhandenen Zweigfotos (quelle/texjpg/laub_<art>.jpg + _a.jpg, Stiel in einer Bildecke) je Art
einen Ast zusammen: ein Haupttrieb unten Mitte, sieben Seitenzweige abwechselnd links/rechts. Die Blätter sind
damit etwa ein Viertel so groß wie im Foto und die Karte ist luftig genug für die Kronen aus ezGrow.
Ausgabe: quelle/eztree/zw_<art>.jpg (Farbe) und zw_<art>_a.jpg (Deckung), je 512 px.

Aufruf: python3 quelle/werkzeuge/zweige_bau.py
"""
import os
import random

import numpy as np
from PIL import Image, ImageDraw

QUELLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
S, K = 512, 2          # Kartengröße, Überabtastung
OBEN_LINKS = {'birke'}  # Stiel im Foto oben links, sonst unten links
# je Seitenzweig: Höhe am Haupttrieb (0 oben, 1 unten), Winkel in Grad (+ = links), Größe
ZWEIGE = {
    'buche': [(0.84, 66, 0.26), (0.76, -62, 0.27), (0.62, 54, 0.29), (0.55, -55, 0.29), (0.42, 34, 0.27), (0.40, -30, 0.27), (0.38, 0, 0.27)],
    'linde': [(0.84, 64, 0.25), (0.74, -62, 0.27), (0.60, 52, 0.29), (0.52, -54, 0.29), (0.41, 34, 0.26), (0.40, -28, 0.27), (0.38, 2, 0.26)],
    'birke': [(0.88, 70, 0.27), (0.80, -66, 0.28), (0.68, 60, 0.31), (0.61, -58, 0.31), (0.50, 44, 0.32), (0.45, -40, 0.32), (0.42, 2, 0.34)],
    'ahorn': [(0.82, 64, 0.27), (0.74, -60, 0.28), (0.58, 50, 0.30), (0.52, -52, 0.30), (0.40, 30, 0.27), (0.40, -30, 0.27), (0.38, 0, 0.26)],
}
# mittlere Blattfarbe: wie die bisherigen EZ-Tree-Karten, je Art leicht verschoben
FARBE = {'buche': (92, 124, 46), 'linde': (98, 132, 52), 'birke': (118, 146, 60), 'ahorn': (90, 126, 44)}


def foto(art):
    p = os.path.join(QUELLE, 'texjpg', 'laub_' + art)
    im = Image.open(p + '.jpg').convert('RGB')
    im.putalpha(Image.open(p + '_a.jpg').convert('L'))
    return im.transpose(Image.FLIP_TOP_BOTTOM) if art in OBEN_LINKS else im


def zweig(bild, groesse, winkel, spiegeln):
    """Zweig mit dem Stielansatz in der Bildmitte, bei Winkel 0 nach oben."""
    w = int(groesse * S * K)
    im = bild.resize((w, w), Image.LANCZOS)
    if spiegeln:
        im = im.transpose(Image.TRANSVERSE)   # Diagonale durch den Stielansatz
    m = w * 3 // 2
    c = Image.new('RGBA', (w * 3, w * 3))
    c.paste(im, (m, m - w))
    return c.rotate(45 + winkel, Image.BICUBIC, center=(m, m))


def karte(art, saat):
    zufall = random.Random(saat)
    bild = foto(art)
    c = Image.new('RGBA', (S * K, S * K))
    trieb = [(0.5, 1.0), (0.495, 0.8), (0.505, 0.6), (0.5, 0.37)]
    ImageDraw.Draw(c).line([(x * S * K, y * S * K) for x, y in trieb], fill=(92, 78, 54, 255), width=int(3.2 * K))
    for y, winkel, groesse in ZWEIGE[art]:
        z = zweig(bild, groesse, winkel, zufall.random() < 0.5)
        lage = Image.new('RGBA', c.size)
        lage.paste(z, (int(0.5 * S * K - z.width / 2), int(y * S * K - z.height / 2)))
        c = Image.alpha_composite(c, lage)
    return c.resize((S, S), Image.LANCZOS)


def farbe_angleichen(rgb, maske, ziel):
    mittel = rgb[maske].mean(axis=0)
    return np.clip(rgb * (np.array(ziel) / mittel), 0, 255)


def rand_fuellen(rgb, maske):
    """Blattfarbe über den Rand hinausziehen, damit kleine Mip-Stufen keine hellen Säume bekommen."""
    grund = np.tile(rgb[maske].mean(axis=0), (S, S, 1))
    aus, belegt = np.where(maske[..., None], rgb, 0.0), maske.astype(float)
    for _ in range(12):
        n = np.zeros_like(belegt)
        summe = np.zeros_like(aus)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            n += np.roll(belegt, (dy, dx), (0, 1))
            summe += np.roll(aus, (dy, dx), (0, 1))
        neu = (belegt == 0) & (n > 0)
        aus[neu] = summe[neu] / n[neu][:, None]
        belegt[neu] = 1
    return np.where(belegt[..., None] > 0, aus, grund)


def main():
    for i, art in enumerate(ZWEIGE):
        im = np.asarray(karte(art, 5 + i)).astype(float)
        maske = im[..., 3] > 115
        rgb = rand_fuellen(farbe_angleichen(im[..., :3], maske, FARBE[art]), maske)
        ziel = os.path.join(QUELLE, 'eztree', 'zw_' + art)
        Image.fromarray(rgb.astype(np.uint8)).save(ziel + '.jpg', quality=86)
        Image.fromarray(im[..., 3].astype(np.uint8)).save(ziel + '_a.jpg', quality=86)
        print(art, 'Deckung %.2f' % maske.mean(), [os.path.getsize(ziel + e) // 1024 for e in ('.jpg', '_a.jpg')], 'KB')


if __name__ == '__main__':
    main()
