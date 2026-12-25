# 0.286.0 Menükachel einer ERZTALER-Runde (440x224): Sentinel-Bild quelle/erz*/sat_near.jpg, Strecke orange, Start weiß; Norden links wie wthumb/erz.jpg
#   python3 erz_thumb.py erz40 [ziel.jpg]   (Standard: quelle/wthumb/<welt>.jpg)
import sys, os, json, base64, struct
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
W = sys.argv[1]; OUTF = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, 'wthumb', W + '.jpg')
net = json.load(open(os.path.join(D, W, 'net.json'))); meta = json.load(open(os.path.join(D, W, 'meta.json')))
P = []
for k, dr in net['loop']:
    e = net['edges'][k]; v = struct.unpack('<%dh' % (len(base64.b64decode(e[5])) // 2), base64.b64decode(e[5]))
    x, z = e[7], e[8]; Q = []
    for i in range(0, len(v), 3):
        x += v[i] if i else 0; z += v[i + 1] if i else 0; Q.append((x / 4, z / 4))
    P += Q[::-1] if dr else Q
x0, z0, c, w, h = meta['satN']
sat = Image.open(os.path.join(D, W, 'sat_near.jpg')).convert('RGB')
xs = [p[0] for p in P]; zs = [p[1] for p in P]
TW, TH, M = 440, 224, 0.04
# Ausschnitt: waagrecht = z (Norden links), senkrecht = -x (Westen unten)
spanz, spanx = max(zs) - min(zs), max(xs) - min(xs)
s = min(TW * (1 - 2 * M) / spanz, TH * (1 - 2 * M) / spanx)   # Pixel je Meter
cz, cx = (max(zs) + min(zs)) / 2, (max(xs) + min(xs)) / 2
def scr(x, z): return (TW / 2 + (z - cz) * s, TH / 2 - (x - cx) * s)
# Bildausschnitt aus dem Satellitenbild (Pixel = (x-x0)/c, (z-z0)/c), dann drehen
zA, zB = cz - TW / 2 / s, cz + TW / 2 / s; xA, xB = cx - TH / 2 / s, cx + TH / 2 / s
def cut(im, ox, oz, cc):
    cr = im.crop((round((xA - ox) / cc), round((zA - oz) / cc), round((xB - ox) / cc), round((zB - oz) / cc)))
    return cr.transpose(Image.Transpose.TRANSPOSE).resize((TW, TH), Image.LANCZOS)   # Bild-x = Welt-x, Bild-y = Welt-z -> waagrecht z, senkrecht x
fx0, fz0, fc = meta['satF'][:3]
far = cut(Image.open(os.path.join(D, W, 'sat_far.jpg')).convert('RGB'), fx0, fz0, fc)
img = cut(sat, x0, z0, c)
msk = cut(Image.new('L', sat.size, 255), x0, z0, c)   # außerhalb des Nahbilds das Fernbild
img = Image.composite(img, far, msk.point(lambda v: 255 if v > 250 else 0))
img = img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)   # Westen unten
g = ImageDraw.Draw(img)
L = [scr(x, z) for x, z in P[::3]] + [scr(*P[-1])]
g.line(L, fill=(255, 140, 20), width=3, joint='curve')
sx, sy = scr(*P[0]); g.ellipse((sx - 5, sy - 5, sx + 5, sy + 5), fill=(255, 255, 255), outline=(40, 40, 40))
img.save(OUTF, quality=85); print(OUTF, len(P), 'Punkte')
