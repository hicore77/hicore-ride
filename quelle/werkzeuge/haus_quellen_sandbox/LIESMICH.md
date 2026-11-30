# Rohdaten für haus_quellen.py holen (0.44.0)

Aus der Cloud sind GeoSN, Destatis, Wikidata und ČÚZK gesperrt, deshalb in der Higgsfield-Sandbox (`sandbox_exec`, kostet keine Credits).
Ergebnis liegt gepackt in `quelle/zg2/haus_quellen.tar.xz` (1,1 MB): `lod2_game.json`, `zensus_zittau.json`, `denkmale_sn.json`, `wd_cz.json`, `ruian.json`.
Transfer zurück: tar.xz in Graustufen-PNG-Stücke zu 470.000 Bytes, über `image_paths` holen (landen byte-gleich in `tool-results/`), md5 prüfen.

1. LoD2 Sachsen (CityGML, 2-km-Kacheln, UTM33, geraden km): `lod2batch.sh` lädt
   `https://geocloud.landesvermessung.sachsen.de/public.php/dav/files/AyJqXpJAZJXomCb/lod2_33{E}_{N}_2_sn_citygml.zip`
   für E 470–494, N 5624–5648 (102 Kacheln vorhanden), `lod2parse.py` zieht je Gebäudeteil Mitte, Grundfläche, measuredHeight, roofType,
   Traufe (tiefster Dachpunkt minus Boden), First, Dachflächenverhältnis heraus. `merge.py` rechnet in Spielkoordinaten um → `lod2_game.json`.
   (Shape-Variante hat keine Dachform, deshalb CityGML.) Die Kachelliste steht im Quelltext von geodaten.sachsen.de/batch-download-4719.html.
2. Zensus 2022: `https://www.destatis.de/static/DE/zensus/gitterdaten/Gebaeude_nach_Baujahr_in_Mikrozensus_Klassen.zip` und
   `Gebaeude_mit_Wohnraum_nach_Gebaeudetyp_Groesse.zip`, 100-m-CSV auf LAEA x 4642000–4667000, y 3083000–3109000 filtern → `zensus_zittau.json`.
3. Wikidata (Abfrage höchstens 1/min): Box lon 14.59–14.90, lat 50.77–50.99, Objekte mit P1708 (LfDS-Objekt-ID, Sachsen) bzw. P762 (Tschechien),
   dazu P31 (Art) und P571 (Baujahr) → `denkmale_sn.json` / `wd_cz.json`.
4. RÚIAN: Gemeindeliste aus `https://vdp.cuzk.gov.cz/vymenny_format/soucasna/YYYYMMDD_ST_UZSZ.xml.zip` (Definitionspunkte S-JTSK in der Box
   X −726000…−692000, Y −974000…−944000), je Gemeinde `YYYYMMDD_OB_{kod}_UKSH.xml.zip`, `ruian.py` → `ruian.json`
   [x, y (S-JTSK), Fläche, Geschosse, Nutzung, Bauweise, Baujahr, Wohnungen, Objekttyp]. Codelisten: services.cuzk.cz/sestavy/cis/CE_DRUH_KONSTRUKCE.zip, CE_ZPUSOB_VYUZITI_OBJEKTU.zip.
