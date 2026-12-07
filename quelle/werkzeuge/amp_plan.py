"""0.83.0: Lagepläne der Ampelanlagen aus dem Schnipsel tests/tamp83_plan_snip.js (Ausgabe von sitzung.js).
   python3 amp_plan.py plan.json ordner [id,id,...]   -> ordner/amp_<id>.png, je Anlage 90 m Umkreis, Norden oben
Grau = Straßen (Breite maßstäblich, Hauptstraßen dunkler), hellgrau dünn = Wege, blau Punkt = OSM-Kreuzungssignal, grün = OSM-Fußgängersignal,
roter Balken = Haltelinie im Spiel (Pfeil zeigt die Fahrtrichtung zur Ampel), Zahl = Phasengruppe (Achse)."""
import json, sys, os
from PIL import Image, ImageDraw
P = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
want = set(int(v) for v in sys.argv[3].split(',')) if len(sys.argv) > 3 else None
S = 4; W = H = 180 * S
for A in P:
  if want and A['id'] not in want: continue
  im = Image.new('RGB', (W, H), (236, 240, 228)); d = ImageDraw.Draw(im)
  f = lambda x, z: (W / 2 + x * S, H / 2 + z * S)
  for kind, w, ow, pts in sorted(A['ed'], key=lambda e: e[0][0] != 'w'):
    col = (200, 200, 196) if kind[0] == 'w' else (110, 110, 112) if kind[0] == 'r' else (150, 150, 150) if kind != 's27' else (185, 175, 160)
    d.line([f(*q) for q in pts], fill=col, width=max(2, int((1.5 if kind[0] == 'w' else w) * S)))
  for x, z, hx, hz, w, ow, ax in A['sl']:
    rx, rz = -hz, hx; lw = w if ow else w / 2; lc = 0 if ow else w / 4
    cx, cz = x + rx * lc, z + rz * lc
    d.line([f(cx - rx * lw / 2, cz - rz * lw / 2), f(cx + rx * lw / 2, cz + rz * lw / 2)], fill=(220, 30, 30), width=S)
    d.line([f(cx - hx * 7, cz - hz * 7), f(cx, cz)], fill=(220, 30, 30), width=2)
    d.text(f(cx - hx * 9, cz - hz * 9), str(ax), fill=(160, 0, 0))
  for k, x, z, oid in A['pts']:
    c = (30, 80, 230) if k == 'S' else (20, 160, 60); X, Y = f(x, z); d.ellipse([X - 6, Y - 6, X + 6, Y + 6], fill=c, outline=(0, 0, 0))
  d.text((6, 6), 'Anlage %d (%s) x=%d z=%d  Raster 10 m' % (A['id'], A['k'], A['x'], A['z']), fill=(0, 0, 0))
  for i in range(-90, 91, 10):
    d.line([f(i, 88), f(i, 90)], fill=(0, 0, 0))
  im.save('%s/amp_%d.png' % (out, A['id']))
print('ok')
