"""0.346.0 Programmdatei beim Bau verkleinern, ohne ein einziges Zeichen Programm zu ändern.

js_klein(js): entfernt Kommentare und Einrückungen außerhalb von Texten, Vorlagentexten (Shader!) und regulären Ausdrücken.
ascii_js(js): schreibt Zeichen über 0xFF (Anführungszeichen „“, Pfeile, Bildzeichen) als \\uXXXX. Der Browser hält einen Quelltext
mit nur einem solchen Zeichen sonst komplett mit 2 Byte je Zeichen im Speicher.
Zeilenumbrüche bleiben, wo einer war (JavaScript setzt daran Semikolons). Quelltext und Kommentare in src.html bleiben unberührt.
Prüfung: python3 quelle/js_klein.py quelle/gpu/src.html  (braucht esbuild, Pfad in ESBUILD=…; vergleicht das übersetzte Programm vorher/nachher)
"""
import re
_WORT = {'return', 'typeof', 'case', 'in', 'of', 'delete', 'void', 'throw', 'new', 'else', 'do', 'instanceof', 'yield', 'await'}
_T = re.compile(r"""(?P<lk>//[^\n]*)|(?P<bk>/\*.*?\*/)|(?P<s>'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*")|(?P<bt>`)|(?P<ws>[ \t\r\n]+)|(?P<w>[\w$\u0080-\uffff]+)|(?P<p>.)""", re.S)
_RX = re.compile(r"/(?:[^/\\\[\n]|\\.|\[(?:[^\]\\\n]|\\.)*\])+/[a-z]*")
_VT = re.compile(r"(?:[^`\\$]|\\.|\$(?!\{))*", re.S)


def js_klein(js):
    out = []; i = 0; n = len(js); last = ''   # last = letztes Zeichen/Wort Programm (für „/“: teilen oder regulärer Ausdruck)
    kl = []; tief = 0; par = []               # kl: Klammertiefe, bei der ein ${…} endet; par: stand vor „(“ ein if/while/for?
    nach_if = False; luecke = ''
    def vorlage(i):
        """liest ab i (hinter ` oder }) bis zum Ende oder bis ${"""
        m = _VT.match(js, i); return m.group(0), m.end()
    def gib(t):
        nonlocal luecke
        if luecke:
            if out:
                a = out[-1][-1]; b = t[0]
                if luecke == '\n': out.append('\n')
                elif (a.isalnum() or a in '_$' or ord(a) > 127) and (b.isalnum() or b in '_$\\' or ord(b) > 127): out.append(' ')
                elif (a in '+-' and b in '+-') or (a == '/' and b in '/*') or (a.isalnum() and b == '.') or (a in '*/' and b == '/'): out.append(' ')
            luecke = ''
        out.append(t)
    while i < n:
        m = _T.match(js, i); k = m.lastgroup; t = m.group(0)
        if k == 'ws': luecke = '\n' if '\n' in t or luecke == '\n' else ' '; i = m.end(); continue
        if k == 'lk': luecke = luecke or ' '; i = m.end(); continue
        if k == 'bk': luecke = '\n' if '\n' in t or luecke == '\n' else ' '; i = m.end(); continue
        if k == 's' or k == 'w': gib(t); last = t if k == 'w' else '"'; i = m.end(); continue
        if k == 'bt':
            s, e = vorlage(i + 1); gib('`' + s)
            if js[e] == '`': out.append('`'); last = '"'; i = e + 1
            else: out.append('${'); kl.append(tief); tief += 1; last = '{'; i = e + 2
            continue
        if t == '/':
            rx = last == '' or last in _WORT or (last == ')' and nach_if) or (last not in (')', ']', '}', '"') and not re.match(r'[\w$\u0080-\uffff]', last))
            r = _RX.match(js, i) if rx else None
            if r: gib(r.group(0)); last = '"'; i = r.end(); continue
        if t in '([{':
            if t == '(': par.append(last in ('if', 'while', 'for'))
            tief += 1
        elif t in ')]}':
            tief -= 1
            if t == ')': nach_if = par.pop() if par else False
            if t == '}' and kl and kl[-1] == tief:
                kl.pop(); s, e = vorlage(i + 1); gib('}' + s)
                if js[e] == '`': out.append('`'); last = '"'; i = e + 1
                else: out.append('${'); kl.append(tief); tief += 1; last = '{'; i = e + 2
                continue
        gib(t); last = t; i = m.end()
    if tief or kl: raise ValueError('js_klein: Klammern gehen nicht auf')
    if luecke == '\n': out.append('\n')
    return ''.join(out)


def ascii_js(js):
    def u(m):
        c = ord(m.group(0))
        if c < 0x10000: return '\\u%04x' % c
        c -= 0x10000; return '\\u%04x\\u%04x' % (0xD800 + (c >> 10), 0xDC00 + (c & 0x3FF))
    return re.sub('[^\x00-\xff]', u, js)


def html_klein(t):
    """alle eingebetteten Skripte einer Seite (ohne src=) verkleinern"""
    return re.sub(r'(<script(?![^>]*\bsrc=)[^>]*>)(.*?)(</script>)', lambda m: m.group(1) + ascii_js(js_klein(m.group(2))) + m.group(3), t, flags=re.S)


if __name__ == '__main__':
    import sys, subprocess, os, tempfile, time
    esb = os.environ.get('ESBUILD', 'esbuild'); s = open(sys.argv[1], encoding='utf-8').read()
    for nr, js in enumerate(re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', s, re.S)):
        if len(js) < 200: continue
        t0 = time.time(); k = ascii_js(js_klein(js)); t1 = time.time(); r = []
        for q in (js, k):
            f = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); f.write(q); f.close()
            r.append(subprocess.run([esb, f.name, '--minify-whitespace', '--charset=ascii', '--log-level=error'], capture_output=True, text=True)); os.unlink(f.name)
        A, B = (ascii_js(q.stdout) for q in r)   # in regulären Ausdrücken lässt esbuild die Zeichen stehen
        print('Skript %d: %d -> %d Zeichen (%.1f s), Programm %s' % (nr, len(js), len(k), t1 - t0, 'GLEICH' if A and A == B else 'VERSCHIEDEN ' + r[1].stderr[:600]))
        if not A or A != B: sys.exit(1)
