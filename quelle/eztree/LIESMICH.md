# Laubbäume Sonneninsel (0.96.0)

Verfahren und Zweigfotos aus **EZ-Tree** von Daniel Greenheck, MIT-Lizenz (`LICENSE_ez-tree.txt`), npm `@dgreenheck/ez-tree` 1.1.0, https://github.com/dgreenheck/ez-tree.

- `ez_eiche`, `ez_esche`: `src/lib/assets/leaves/oak_color.png`, `ash_color.png` (1024 px), Farbe als JPG, Alpha als eigenes Graustufen-JPG.
- `ez_espe`: `aspen_color.png`, von Herbstgelb nach Grün verschoben (Farbton +50°, Sättigung ×0,8, Helligkeit ×0,72).
- Transparente Bereiche mit der mittleren Blattfarbe gefüllt (keine hellen Ränder in den Mipmaps).
- Code: `ezGrow` in `quelle/gpu/src.html` (Astgerüst wie EZ-Tree `tree.js`), Voreinstellungen `EZ_P` aus `src/lib/presets/*.json`.
- `ez_rinde`, `ez_rinde_n` (ab 0.113.0): `src/lib/assets/bark/oak_color_1k.jpg` bzw. `oak_normal_1k.jpg` aus dem EZ-Tree-Paket, Ursprung Poly Haven „bark_brown_02“ (CC0), auf 512 px verkleinert.
