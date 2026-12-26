# Laubbäume Sonneninsel (0.96.0)

Verfahren und Zweigfotos aus **EZ-Tree** von Daniel Greenheck, MIT-Lizenz (`LICENSE_ez-tree.txt`), npm `@dgreenheck/ez-tree` 1.1.0, https://github.com/dgreenheck/ez-tree.

- `ez_eiche`, `ez_esche`: `src/lib/assets/leaves/oak_color.png`, `ash_color.png` (1024 px), Farbe als JPG, Alpha als eigenes Graustufen-JPG.
- `ez_espe`: `aspen_color.png`, von Herbstgelb nach Grün verschoben (Farbton +50°, Sättigung ×0,8, Helligkeit ×0,72).
- Transparente Bereiche mit der mittleren Blattfarbe gefüllt (keine hellen Ränder in den Mipmaps).
- Code: `ezGrow` in `quelle/gpu/src.html` (Astgerüst wie EZ-Tree `tree.js`), Voreinstellungen `EZ_P` aus `src/lib/presets/*.json`.
- `ez_rinde`, `ez_rinde_n` (ab 0.113.0): `src/lib/assets/bark/oak_color_1k.jpg` bzw. `oak_normal_1k.jpg` aus dem EZ-Tree-Paket, Ursprung Poly Haven „bark_brown_02“ (CC0), auf 512 px verkleinert.

# Baumvarianten Sonneninsel (0.287.0)

Aus demselben EZ-Tree-Paket 1.1.0 (MIT), nur geladen wenn „Baumvarianten Sonneninsel“ neu ist:

- `bv_kiefer`, `bv_kiefer_a`: `src/lib/assets/leaves/pine_color.png`, Farbe + Alpha als JPG, transparente Bereiche mit mittlerer Nadelfarbe gefüllt, auf 512 px verkleinert.
- `bv_rinde_kiefer(_n)`, `bv_rinde_birke(_n)`: `src/lib/assets/bark/pine_*_1k.jpg`, `birch_*_1k.jpg` (Farbe + Normal-Map), auf 512 px verkleinert. Ursprung laut EZ-Tree-README texturecan.com (CC0).
- Neue Voreinstellungen in `EZ_P` aus `src/lib/presets/`: ash_small, aspen_small, pine_small/medium/large, bush_3 (Nadelbäume mit Kennung `ev`).
- Blüten, Kätzchen, Früchte, Samen und Zapfen sind eigene einfache Formen (`bvDeco` in `src.html`), keine Fremddaten.

# Hecken Sonneninsel (0.301.0)

- `hk_thuja`, `hk_liguster` (Farbe + Alpha, 512 px): eigene Zweigbilder, erzeugt mit Higgsfield (26.12.2026), über die Farbsättigung freigestellt, Randfarbe nach außen gezogen.
- `hk_thuja` danach mit `quelle/werkzeuge/hecken_zweig.py` fingerförmig zugeschnitten (runde Zweige sahen als Hecke wie Schuppen aus).

## Komprimierte Fassungen (0.311.0)
Alle Bilder dieses Ordners liegen zusätzlich als `quelle/ktx/z/f_ez_<name>.ktx2` vor (`werkzeuge/ktx/ktx_laub.mjs`). Ändert sich hier ein JPG, das Skript für diesen Namen neu laufen lassen, sonst zeigt die Sonneninsel das alte Bild.

## Eigene Zweigkarten (0.311.0, Schalter „Licht und Laub Sonneninsel“)
- `zw_buche`, `zw_linde`, `zw_birke`, `zw_ahorn` (+ `_a` Deckung), je 512 px: mit `werkzeuge/zweige_bau.py` aus den eigenen Zweigfotos `quelle/texjpg/laub_<art>.jpg` zu je einem Ast zusammengesetzt. Kein Material aus EZ-Tree.
