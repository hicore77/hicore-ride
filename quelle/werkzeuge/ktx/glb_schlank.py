# 0.228.0 GLB ohne eingebettete Farbbilder, die das Spiel ohnehin als KTX2 lädt (quelle/ktx/z/liste.json).
# Bisher kam jedes solche JPG beim ersten Start doppelt: im GLB (ungenutzt) und als KTX2. Jetzt steht das JPG als eigene Datei daneben
# (props/kzj_<schluessel>.jpg) und wird nur geladen, wenn KTX2 nicht geht (Rückfall, Schalter „Texturen komprimiert“ aus).
# Im Bild-Eintrag: extras.hrkz = KTX-Schlüssel (wie im Spiel aus Länge+FNV berechnet), extras.hrj = Adresse des JPG relativ zur Spielseite.
import json, struct

def fnv(b):
    h = 0x811c9dc5
    for x in b:
        h ^= x; h = (h * 0x01000193) & 0xffffffff
    return '%08x' % h

def schlank(b, liste, url_jpg):
    """b = GLB-Bytes, liste = KTX_Z-Liste {schluessel:{px?}}, url_jpg(schluessel, jpgbytes) -> Adresse. Gibt (neue Bytes oder None, {schluessel: jpgbytes})"""
    assert b[:4] == b'glTF'
    jl = struct.unpack_from('<I', b, 12)[0]
    J = json.loads(b[20:20 + jl])
    bo = 20 + jl
    bl, bt = struct.unpack_from('<II', b, bo)
    assert bt == 0x004E4942
    BIN = b[bo + 8:bo + 8 + bl]
    if J.get('extras'):   # eigene Daten auf Wurzelebene (zs_anim: Verweise auf bufferView-Nummern) -> unverändert lassen
        return None, {}
    # 0.229.0 auch mit EXT_meshopt_compression: Puffer 1.. sind dann leere Rückfall-Puffer, die Daten stehen in Puffer 0 (extensions.EXT_meshopt_compression)
    MO = 'EXT_meshopt_compression'
    if set(J.get('extensionsRequired') or []) - {'KHR_mesh_quantization', MO}:
        return None, {}
    B = J.get('buffers', [])
    if not B or any('uri' in x for x in B) or any(not ((x.get('extensions') or {}).get(MO) or {}).get('fallback') for x in B[1:]):
        return None, {}
    weg = {}; raus = {}
    for i, im in enumerate(J.get('images', [])):
        bv = im.get('bufferView')
        if bv is None: continue
        v = J['bufferViews'][bv]
        if v.get('buffer', 0) != 0 or v.get('extensions'): continue
        d = BIN[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        k = 'g%d_%s' % (len(d), fnv(d))
        e = liste.get(k)
        if not e or e.get('px'): continue   # Fahrzeuge brauchen das JPG für die Lackfarbe (pxImg)
        if sum(1 for x in J['images'] if x.get('bufferView') == bv) > 1: continue
        weg[bv] = k; raus[k] = d
        im.pop('bufferView', None); mt = im.pop('mimeType', None)
        im['uri'] = 'kzj_' + k + '.jpg'
        im.setdefault('extras', {}).update({'hrkz': k, 'hrj': url_jpg(k, d)})
    if not weg: return None, {}
    # bufferViews neu zusammensetzen (ohne die entfernten), Verweise umnummerieren
    alt = J['bufferViews']; neu = []; m = {}; nb = bytearray()
    for i, v in enumerate(alt):
        if i in weg: continue
        nv = json.loads(json.dumps(v)); mo = (nv.get('extensions') or {}).get(MO)
        if mo:   # gepackte Daten liegen in Puffer 0, der Eintrag selbst zeigt in den leeren Rückfall-Puffer (bleibt)
            assert mo.get('buffer', 0) == 0
            o = mo.get('byteOffset', 0); d = BIN[o:o + mo['byteLength']]
            while len(nb) % 4: nb.append(0)
            mo['byteOffset'] = len(nb); nb += d
        else:
            assert v.get('buffer', 0) == 0
            o = v.get('byteOffset', 0); d = BIN[o:o + v['byteLength']]
            while len(nb) % 4: nb.append(0)
            nv['byteOffset'] = len(nb); nb += d
        m[i] = len(neu); neu.append(nv)
    while len(nb) % 4: nb.append(0)
    J['bufferViews'] = neu
    for a in J.get('accessors', []):
        if 'bufferView' in a: a['bufferView'] = m[a['bufferView']]
        sp = a.get('sparse')
        if sp:
            sp['indices']['bufferView'] = m[sp['indices']['bufferView']]; sp['values']['bufferView'] = m[sp['values']['bufferView']]
    for im in J.get('images', []):
        if 'bufferView' in im: im['bufferView'] = m[im['bufferView']]
    J['buffers'][0]['byteLength'] = len(nb)
    js = json.dumps(J, separators=(',', ':')).encode()
    while len(js) % 4: js += b' '
    out = bytearray(b'glTF') + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(nb))
    out += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(nb), 0x004E4942) + nb
    return bytes(out), raus
