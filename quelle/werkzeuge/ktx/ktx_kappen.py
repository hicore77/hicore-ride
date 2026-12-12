# 0.228.0 KTX2-Datei ohne die größten Mip-Stufen (gleiche Bilddaten, nichts neu kodiert).
# Das Spiel lädt bei Mittel/Hoch Wahrzeichen nur bis 512/1024 px (lmTexCap). Bisher kam trotzdem die volle Datei (Oybin 2048 px = 5 MB)
# und die großen Stufen wurden nach dem Umwandeln weggeworfen. Jetzt gibt es je Grenze eine eigene, kleinere Datei.
import struct

def stufen_weg(w, h, n, cap):
    """wie kzCap im Spiel: Stufen weglassen, solange die aktuelle größer als cap ist und die nächste noch >= cap"""
    i = 0
    while i < n - 1 and max(w >> i, h >> i) > cap and max(max(w >> (i + 1), 1), max(h >> (i + 1), 1)) >= cap:
        i += 1
    return i

def kappen(b, cap):
    """b = KTX2-Bytes; gibt (neue Bytes, weggelassene Stufen) oder (None, 0) zurück"""
    assert b[:12] == b'\xabKTX 20\xbb\r\n\x1a\n', 'kein KTX2'
    vk, ts, w, h, d, lay, fac, lv, sc = struct.unpack_from('<9I', b, 12)
    dfo, dfl, kvo, kvl = struct.unpack_from('<4I', b, 48)
    sgo, sgl = struct.unpack_from('<2Q', b, 64)
    if lv < 2 or d or fac != 1 or lay > 1 or sgl:   # nur einfache 2D-Texturen ohne globale Daten (UASTC+zstd)
        return None, 0
    L = [struct.unpack_from('<3Q', b, 80 + 24 * i) for i in range(lv)]
    k = stufen_weg(w, h, lv, cap)
    if not k:
        return None, 0
    nl = lv - k
    kopf = 80 + 24 * nl
    dfd = b[dfo:dfo + dfl]; kvd = b[kvo:kvo + kvl]
    o = kopf
    ndfo = o; o += len(dfd)
    nkvo = o if kvl else 0; o += len(kvd)
    # Stufendaten wie in der Vorlage: kleinste zuerst (Reihenfolge nach Versatz beibehalten), bei Superkompression ohne Ausrichtung
    al = 1 if sc else 4
    rest = sorted(range(k, lv), key=lambda i: L[i][0], reverse=False)
    pos = {}; daten = []
    for i in rest:
        o = (o + al - 1) // al * al
        pos[i] = o; s = b[L[i][0]:L[i][0] + L[i][1]]; daten.append((o, s)); o += len(s)
    out = bytearray(o)
    out[:12] = b[:12]
    struct.pack_into('<9I', out, 12, vk, ts, max(w >> k, 1), max(h >> k, 1), d, lay, fac, nl, sc)
    struct.pack_into('<4I', out, 48, ndfo, dfl, nkvo, kvl)
    struct.pack_into('<2Q', out, 64, 0, 0)
    for j, i in enumerate(range(k, lv)):
        struct.pack_into('<3Q', out, 80 + 24 * j, pos[i], L[i][1], L[i][2])
    out[ndfo:ndfo + dfl] = dfd
    if kvl: out[nkvo:nkvo + kvl] = kvd
    for p, s in daten: out[p:p + len(s)] = s
    return bytes(out), k

if __name__ == '__main__':
    import sys
    b = open(sys.argv[1], 'rb').read()
    o, k = kappen(b, int(sys.argv[2]))
    print('weg', k, 'Stufen', len(b), '->', len(o) if o else '-')
    if o and len(sys.argv) > 3: open(sys.argv[3], 'wb').write(o)
