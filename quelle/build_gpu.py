import re, base64, os, json
D=os.path.dirname(os.path.abspath(__file__))+'/'
t=open(D+'gpu/src.html').read()
three=open(D+'gpu/three187gpu.js').read()
gltf=''
# 0.229.0 Meshopt-Entpacker (meshoptimizer 1.3.0, MIT) für gepackte Modelle
if os.path.exists(D+'meshopt/meshopt_decoder.js'): gltf=open(D+'meshopt/meshopt_decoder.js').read()
props={}
pd=D+'props/'
if os.path.isdir(pd):
    for f in sorted(os.listdir(pd)):
        if f.endswith('.glb'): props[f[:-4]]=base64.b64encode(open(pd+f,'rb').read()).decode()
# 0.11.0: 3D-Modelle als eigene Dateien neben index.html (gpu/props/*.glb), werden beim Start parallel geladen und vom Browser zwischengespeichert
import shutil
os.makedirs(D+'gpu/props',exist_ok=True)
import hashlib as _h, importlib.util as _ilu
# 0.228.0 schlanke GLB: Farbbilder, die als KTX2 vorliegen, nicht mehr eingebettet (werkzeuge/ktx/glb_schlank.py), JPG als props/kzj_*.jpg für den Rückfall
_gs=_ilu.spec_from_file_location('glb_schlank', D+'werkzeuge/ktx/glb_schlank.py'); _gsm=_ilu.module_from_spec(_gs); _gs.loader.exec_module(_gsm)
_kzl=json.load(open(D+'ktx/z/liste.json')) if os.path.exists(D+'ktx/z/liste.json') else {}
for _f in os.listdir(D+'gpu/props'):
    if _f.startswith('kzj_'): os.remove(D+'gpu/props/'+_f)
ph={}; _gsn=[0,0]; _mon=[0,0]
_mol=json.load(open(D+'props_mo/liste.json')) if os.path.exists(D+'props_mo/liste.json') else {}
for n in props:
    _b=open(pd+n+'.glb','rb').read(); _o=None
    # 0.229.0 Meshopt-Fassung (werkzeuge/meshopt/mo_bau.mjs, verlustfrei geprüft) nur, wenn sie zum aktuellen Original passt
    if n in _mol and _mol[n]==_h.md5(_b).hexdigest() and os.path.exists(D+'props_mo/'+n+'.glb') and not os.environ.get('OLD_MESHOPT'): _b=open(D+'props_mo/'+n+'.glb','rb').read(); _mon[0]+=1
    elif n in _mol and not os.environ.get('OLD_MESHOPT'): _mon[1]+=1
    if _kzl and not os.environ.get('OLD_GLBSCHLANK'):
        try: _o,_jj=_gsm.schlank(_b,_kzl,lambda k,d:'props/kzj_'+k+'.jpg?h='+_h.md5(d).hexdigest()[:8])
        except Exception as _e: print('schlank',n,_e); _o=None
        if _o:
            for _k,_d in _jj.items(): open(D+'gpu/props/kzj_'+_k+'.jpg','wb').write(_d)
            _gsn[0]+=1; _gsn[1]+=len(_b)-len(_o)
    open(D+'gpu/props/'+n+'.glb','wb').write(_o or _b); ph[n]=_h.md5(_o or _b).hexdigest()[:8]
print('GLB schlank', _gsn[0], 'Modelle,', round(_gsn[1]/1048576,1), 'MB weniger')
print('Meshopt', _mon[0], 'Modelle'+(', VERALTET (node werkzeuge/meshopt/mo_bau.mjs laufen lassen): '+str(_mon[1]) if _mon[1] else ''))
pj='window.PROP_GLB={};window.PROP_LIST='+json.dumps(sorted(props))+';window.PROP_HASH='+json.dumps(ph)+';'
rj=''
import hashlib as _hl
os.makedirs(D+'gpu/data/img',exist_ok=True)
# 0.13.0: Fahrer und Rahmen als Binärdateien statt Base64 (media.js von 6,4 auf ca. 1 MB). EMBED_GLB=1 baut den alten Weg.
def glbf(src,name):
    b=open(src,'rb').read(); open(D+'gpu/data/'+name,'wb').write(b); return 'data/'+name+'?h='+_hl.md5(b).hexdigest()[:8]
if os.environ.get('EMBED_GLB')=='1':
    if os.path.exists(D+'rider.glb'): rj='window.RIDER_GLB_B64="'+base64.b64encode(open(D+'rider.glb','rb').read()).decode()+'";'
    if os.path.exists(D+'bframe/frame.glb'): rj+='window.BIKE_FRAME_B64="'+base64.b64encode(open(D+'bframe/frame.glb','rb').read()).decode()+'";'
else:
    if os.path.exists(D+'rider.glb'): rj='window.RIDER_GLB_FILE='+json.dumps(glbf(D+'rider.glb','rider.glb'))+';'
    if os.path.exists(D+'bframe/frame.glb'): rj+='window.BIKE_FRAME_FILE='+json.dumps(glbf(D+'bframe/frame.glb','frame.glb'))+';'
for _f in os.listdir(D+'gpu/data/img'): os.remove(D+'gpu/data/img/'+_f)
def imgf(src,name):
    b=open(src,'rb').read(); open(D+'gpu/data/img/'+name,'wb').write(b); return 'data/img/'+name+'?h='+_hl.md5(b).hexdigest()[:8]
tj={}
td=D+'texjpg/'
if os.path.isdir(td):
    for f in sorted(os.listdir(td)):
        if f.endswith('.jpg'): tj[f[:-4]]=imgf(td+f,'tex_'+f)
jj={}
for k in ('eyb','petz','navy','sand','patch','sprint','berg','lausche','gelb','rosa','bogen','srg','magenta','koenig','waben','linie','verlauf','mond','molt','schach','celeste','streif'):   # werkzeuge/trikots.py
    if os.path.exists(D+'jer/tex_%s.jpg'%k): jj[k]={'tex':imgf(D+'jer/tex_%s.jpg'%k,'jer_tex_%s.jpg'%k),'thumb':imgf(D+'jer/thumb_%s.jpg'%k,'jer_thumb_%s.jpg'%k)}
rj=rj+'window.RIDER_SKIN='+json.dumps({'base':base64.b64encode(open(D+'rtex/base2.jpg','rb').read()).decode(),'normal':base64.b64encode(open(D+'rtex/normal2.jpg','rb').read()).decode()})+';'
rj=rj+'window.JERSEY_JPG='+json.dumps(jj)+';'
if os.path.exists(D+'jer/thumb_std.jpg'): rj+='window.JERSEY_STD='+json.dumps(imgf(D+'jer/thumb_std.jpg','jer_thumb_std.jpg'))+';'   # Bild des Standardtrikots für die Kacheln (seine Farben stehen in der Grundtextur)
if os.path.exists(D+'rtex/kleid.png'): rj=rj+'window.RIDER_KLEID='+json.dumps(imgf(D+'rtex/kleid.png','rider_kleid.png'))+';'   # 0.169.0 Fahrerkleidung
if os.path.exists(D+'rtex/bot.png') and os.path.exists(D+'rtex/bot_lod.bin'): rj=rj+'window.RIDER_BOT='+json.dumps(imgf(D+'rtex/bot.png','rider_bot.png'))+';window.RIDER_BOTLOD='+json.dumps(glbf(D+'rtex/bot_lod.bin','bot_lod.bin'))+';'   # 0.317.0 Bots wie der eigene Fahrer (werkzeuge/bot_fahrer.py)
if os.path.exists(D+'rtex/jacke.bin'): rj=rj+'window.JACKE_BIN='+json.dumps(glbf(D+'rtex/jacke.bin','jacke.bin'))+';'   # 0.188.0 Regenjacke Stoffsimulation (werkzeuge/jacke_sim.py)
for _k,_n in (('JACKE_AN','jacke_an.bin'),('JACKE_AUS','jacke_aus.bin'),('JACKE_AN_F','jacke_an_f.bin'),('JACKE_AUS_F','jacke_aus_f.bin')):   # 0.353.0 Regenjacke an/aus (werkzeuge/jacke_alles.sh)
    if os.path.exists(D+'rtex/'+_n): rj=rj+'window.'+_k+'='+json.dumps(glbf(D+'rtex/'+_n,_n))+';'
if os.path.exists(D+'rtex/taschen.json'): rj=rj+'window.TASCHEN='+open(D+'rtex/taschen.json').read()+';window.TASCHEN_BILD='+json.dumps(imgf(D+'rtex/taschen.jpg','rider_taschen.jpg'))+';'   # 0.359.0 Trikottaschen (werkzeuge/taschen_bau.py)
if os.path.exists(D+'helm/helme.bin'): rj=rj+'window.HELM_BIN='+json.dumps(glbf(D+'helm/helme.bin','helme.bin'))+';'   # Helme zur Auswahl (werkzeuge/helme/)
if os.path.exists(D+'ich/ich.bin'): rj=rj+'window.ICH_DATA='+json.dumps({'bin':glbf(D+'ich/ich.bin','ich.bin'),'img':{f[4:-4]:imgf(D+'ich/'+f,f) for f in sorted(os.listdir(D+'ich')) if f.endswith('.jpg')}})+';'   # 0.484.0 Arme der Ich-Perspektive (werkzeuge/ich_arme/)
rj=rj+'window.TEX_JPG='+json.dumps(tj)+';'
if os.path.exists(D+'texpfl/pflaster_h.jpg'): rj=rj+'window.PFL_H='+json.dumps(imgf(D+'texpfl/pflaster_h.jpg','pflaster_h.jpg'))+';'   # 0.345.0 Höhenbild Kopfsteinpflaster (werkzeuge/pflaster_hoehe.py), wird erst bei Bedarf geladen
# 0.192.0 Figuren (liegen nur in webgpu-spiel/figuren) mit Inhalts-Hash laden, damit der Service Worker sie dauerhaft zwischenspeichern darf
_fd=D+'../webgpu-spiel/figuren/'
if os.path.isdir(_fd): rj=rj+'window.FIG_H='+json.dumps({f[:-3]:_hl.md5(open(_fd+f,'rb').read()).hexdigest()[:8] for f in sorted(os.listdir(_fd)) if f.endswith('.js')},separators=(',',':'))+';'
# 0.231.0 Figuren zusätzlich als echte GLB-Datei mit Meshopt (quelle/figuren_mo, werkzeuge/meshopt: SRC=… OUT=… node mo_bau.mjs), statt Base64 im Skript:
# über die Leitung ca. 11,7 → 7,8 MB für alle 35, kein Base64-Entpacken im Spiel. Genommen nur, wenn liste.json zum md5 der Figur im .js passt. Alt: OLD_FIGGLB
_fm=D+'figuren_mo/'
if os.path.isdir(_fd) and os.path.isdir(_fm) and not os.environ.get('OLD_FIGGLB'):
    import re as _re
    _fl=json.load(open(_fm+'liste.json')); _fg={}; os.makedirs(D+'gpu/figuren',exist_ok=True); _alt=[]
    for f in sorted(os.listdir(_fd)):
        if not f.endswith('.js'): continue
        nm=f[:-3]; m=_re.search(r'="([A-Za-z0-9+/=]+)"',open(_fd+f).read())
        if not m or not os.path.exists(_fm+nm+'.glb') or _fl.get(nm)!=_hl.md5(base64.b64decode(m.group(1))).hexdigest(): _alt.append(nm); continue
        b=open(_fm+nm+'.glb','rb').read()
        if _kzl and not os.environ.get('OLD_GLBSCHLANK'):   # 0.311.0 Farbbild der Figur als KTX2, JPG nur für den Rückfall (wie bei den props oben)
            _o,_jj=_gsm.schlank(b,_kzl,lambda k,d:'props/kzj_'+k+'.jpg?h='+_hl.md5(d).hexdigest()[:8])
            if _o:
                b=_o
                for _k,_d in _jj.items(): open(D+'gpu/props/kzj_'+_k+'.jpg','wb').write(_d)
        open(D+'gpu/figuren/'+nm+'.glb','wb').write(b); _fg[nm]=_hl.md5(b).hexdigest()[:8]
    rj=rj+'window.FIG_G='+json.dumps(_fg,separators=(',',':'))+';'
    print('Figuren GLB+Meshopt', len(_fg), ('VERALTET (mo_bau.mjs mit SRC/OUT laufen lassen): '+','.join(_alt)) if _alt else '')
tp={}
if os.path.isdir(D+'texjpg_ph/'):
    for f in sorted(os.listdir(D+'texjpg_ph/')):
        if f.endswith('.jpg'): tp[f[:-4]]=imgf(D+'texjpg_ph/'+f,'ph_'+f)
rj=rj+'window.TEX_JPG_PH='+json.dumps(tp)+';'
# 0.127.0 Menükacheln je Welt aus der echten Welt (tests/twmap_snip.js)
_wt={}
if os.path.isdir(D+'wthumb/'):
    for f in sorted(os.listdir(D+'wthumb/')):
        if f.endswith('.jpg'): _wt[f[:-4]]=imgf(D+'wthumb/'+f,'wthumb_'+f)
rj=rj+'window.WTHUMB_FILES='+json.dumps(_wt)+';'
# 0.583.1 Kartenbild der gewählten Runde im Menü (tests/trundenkarte.js): Linien und Kartengrund je Welt, geladen erst auf „Deine Fahrt“
_rk={}
if os.path.isdir(D+'rundenkarte/'):
    for f in sorted(os.listdir(D+'rundenkarte/')):
        if f.endswith('.json'): _rk[f[:-5]]=[imgf(D+'rundenkarte/'+f,'rk_'+f), imgf(D+'rundenkarte/'+f[:-5]+'.webp','rk_'+f[:-5]+'.webp')]
rj=rj+'window.RKART_FILES='+json.dumps(_rk)+';'
# 0.96.0 Laubbäume Sonneninsel (EZ-Tree): Zweigfotos nur für die Sonneninsel, werden erst beim Start dort geladen
_ez={}
if os.path.isdir(D+'eztree/'):
    for f in sorted(os.listdir(D+'eztree/')):
        if f.endswith('.jpg'): _ez[f[:-4]]=imgf(D+'eztree/'+f,'ez_'+f)
rj=rj+'window.EZT_FILES='+json.dumps(_ez)+';'
# 0.306.0 Häuser Sonneninsel (Putz, Dach, Naturstein, Zimmer, Gardinen, Pflanzen): WebP als Rückfall, sonst komprimiert über KTX_Z (f_hx_*); erst beim Start der Sonneninsel geladen
_hx={}
if os.path.isdir(D+'haustex/'):
    for f in sorted(os.listdir(D+'haustex/')):
        if f.endswith('.webp'): _hx[f[:-5]]=imgf(D+'haustex/'+f,f)
rj=rj+'window.HX_FILES='+json.dumps(_hx)+';'
# 0.370.0 drei Fotokacheln für den Uferweg der Sonneninsel (Putz, Bretter, Reet), erst bei Annäherung geladen
_fd={}
if os.path.isdir(D+'fd/'):
    for f in sorted(os.listdir(D+'fd/')):
        if f.endswith('.jpg'): _fd[f[3:-4]]=imgf(D+'fd/'+f,f)
rj=rj+'window.FD_FILES='+json.dumps(_fd)+';'
# 0.382.0 Straßenmöbel: gemeinsame Bildtafel (Farbe, Relief, Rauheit/Metall; werkzeuge/smb_bilder.py), wird erst in Dreiländereck und Dolomiten geladen
if os.path.isdir(D+'smb/'): rj=rj+'window.SMB_FILES='+json.dumps({_k:imgf(D+'smb/smb_'+_k+'.jpg','smb_'+_k+'.jpg') for _k in ('farbe','norm','orm')})+';'
# 0.402.0 Kirchen und Einzelbauten: eigene Bildtafel (werkzeuge/kirchen_bilder.py)
if os.path.isdir(D+'krb/'): rj=rj+'window.KRB_FILES='+json.dumps({_k:imgf(D+'krb/krb_'+_k+'.jpg','krb_'+_k+'.jpg') for _k in ('farbe','norm')})+';'
# 0.404.0 Strohballen, Teichsteg, Tonnen, Raddampfer: eigene Bildtafel (werkzeuge/teich_dampfer_bilder.py), erst geladen, wenn die Welt etwas davon hat
if os.path.isdir(D+'btd/'): rj=rj+'window.BTD_FILES='+json.dumps({_k:imgf(D+'btd/btd_'+_k+'.jpg','btd_'+_k+'.jpg') for _k in ('farbe','norm')})+';'
# 0.37.0 Versuch Sonneninsel: KTX2-Texturen (quelle/ktx, erzeugt von werkzeuge/ktx/ktx_bau.mjs) und Basis-Transcoder (aus three r187, Apache-2.0)
_kt={}
for _m in ('etc1s','uastc'):
    _d=D+'ktx/'+_m+'/'
    if os.path.isdir(_d):
        _kt[_m]={f[:-5]:imgf(_d+f,'ktx_'+_m+'_'+f) for f in sorted(os.listdir(_d)) if f.endswith('.ktx2')}
rj=rj+'window.KTX_FILES='+json.dumps(_kt)+';'
# 0.39.0 Zittau-Texturen komprimiert: GLB-Farbtexturen und einige Bilddateien als KTX2 UASTC (quelle/ktx/z, erzeugt von werkzeuge/ktx/ktx_glb.mjs)
_kz={}
import importlib.util as _ilu; _ks=_ilu.spec_from_file_location('ktx_kappen', D+'werkzeuge/ktx/ktx_kappen.py'); _kkap=_ilu.module_from_spec(_ks); _ks.loader.exec_module(_kkap)
if os.path.exists(D+'ktx/z/liste.json'):
    for _k,_v in json.load(open(D+'ktx/z/liste.json')).items():
        if os.path.exists(D+'ktx/z/'+_k+'.ktx2'):
            _kz[_k]=dict(_v, u=imgf(D+'ktx/z/'+_k+'.ktx2','kz_'+_k+'.ktx2')); _kz[_k].pop('src',None)
            # 0.228.0 kleinere Fassungen ohne die größten Mip-Stufen (bitgleich, werkzeuge/ktx/ktx_kappen.py): Spiel lädt bei Textur-Grenze 512/1024 nur diese
            if (_k[0]=='g' or _k.startswith('f_ez_')) and max(_v.get('w',0),_v.get('h',0))>512:
                _kb=open(D+'ktx/z/'+_k+'.ktx2','rb').read(); _kc={}
                for _cap in (1024,512):
                    _o,_n=_kkap.kappen(_kb,_cap)
                    if _o:
                        _fn='kz_'+_k+'_c'+str(_cap)+'.ktx2'; open(D+'gpu/data/img/'+_fn,'wb').write(_o); _kc[str(_cap)]='data/img/'+_fn+'?h='+_hl.md5(_o).hexdigest()[:8]
                if _kc: _kz[_k]['c']=_kc
rj=rj+'window.KTX_Z='+json.dumps(_kz,separators=(',',':'))+';'
if os.path.exists(D+'basis/basis_transcoder.js'):
    rj=rj+'window.BASIS_JS='+json.dumps(imgf(D+'basis/basis_transcoder.js','basis_transcoder.js'))+';window.BASIS_WASM='+json.dumps(imgf(D+'basis/basis_transcoder.wasm','basis_transcoder.wasm'))+';'
# 0.14.0: Wege-Texturatlas (Poly Haven CC0, 3x3 Kacheln je 512 px mit Rand)
if os.path.exists(D+'texways/ways_atlas.jpg'): rj=rj+'window.WAYS_TEX='+json.dumps(imgf(D+'texways/ways_atlas.jpg','ways_atlas.jpg'))+';'
sx={}
if os.path.isdir(D+'sfx/'):
    for f in sorted(os.listdir(D+'sfx/')):
        if f.endswith('.mp3'): sx[f[:-4]]=imgf(D+'sfx/'+f,'sfx_'+f)
rj=rj+'window.SFX_B64='+json.dumps(sx)+';'
fj={}
if os.path.isdir(D+'facjpg/'):
    for f in sorted(os.listdir(D+'facjpg/')):
        if f.endswith('.jpg'): fj[f[:-4]]=base64.b64encode(open(D+'facjpg/'+f,'rb').read()).decode()
rj=rj+'window.FACADE_JPG='+json.dumps(fj)+';'
# 0.17.0: Gebäude, OSM-Bäume, Felsen und Zäune als 2-km-Kacheln (quelle/kacheln, erzeugt von werkzeuge/kacheln.py), nur Index und Wahrzeichen-Grundrisse in zittau.js
KCJS=''
if os.path.exists(D+'kacheln/index.json'):
    shutil.rmtree(D+'gpu/data/kacheln',ignore_errors=True); shutil.copytree(D+'kacheln',D+'gpu/data/kacheln')
    KCJS=('window.ZGTGB={x0:%d,z0:%d,c:%d,jpg:"%s"};'%(tuple(json.load(open(D+'zg2/tagebau.json'))[:3])+(base64.b64encode(open(D+'zg2/tagebau.jpg','rb').read()).decode(),)) if os.path.exists(D+'zg2/tagebau.jpg') else '')+'window.ZGKC='+open(D+'kacheln/index.json').read().strip()+';window.ZGLMB="'+open(D+'zg2/lmb.b64').read().strip()+'";window.ZGLCO=[-10400,-14500];'+('window.ZGDOPW='+open(D+'zg2/dopwald.json').read().strip()+';' if os.path.exists(D+'zg2/dopwald.json') else '')+('window.ZGDOPM={x0:%d,z0:%d,c:10,png:"%s"};'%(tuple(json.load(open(D+'zg2/dop_maske.json')))+(base64.b64encode(open(D+'zg2/dop_maske.png','rb').read()).decode(),)) if os.path.exists(D+'zg2/dop_maske.png') else '')
else:
    KCJS='window.ZGTREES="'+base64.b64encode(open(D+'zg2/trees.bin','rb').read()).decode()+'";window.ZGBLD="'+open(D+'zg2/bld.b64').read().strip()+'";'
def _nass(d,ziel):   # 0.460.0 Matschstellen (werkzeuge/matsch_orte.py), eigene Datei, damit ein neuer Weltbau sie nicht löscht; Zittau getrennt von ZGNET, sonst wird netpre.bin ungültig
    return ziel+'='+open(D+d+'/nass.json').read().strip()+';' if os.path.exists(D+d+'/nass.json') else ''
sj='window.ZGSTEPS="'+(base64.b64encode(open(D+'zg2/steps.bin','rb').read()).decode() if os.path.exists(D+'zg2/steps.bin') else '')+'";'+'window.ZGWAYS="'+(base64.b64encode(open(D+'zg2/ways.bin','rb').read()).decode() if os.path.exists(D+'zg2/ways.bin') else '')+'";'+'window.ZGSIDE="'+(base64.b64encode(open(D+('zg2/side2.bin' if os.path.exists(D+'zg2/side2.bin') else 'zg2/side.bin'),'rb').read()).decode() if os.path.exists(D+'zg2/side.bin') else '')+'";'+'window.ZGPARK="'+(base64.b64encode(open(D+'zg2/park.png','rb').read()).decode() if os.path.exists(D+'zg2/park.png') else '')+'";'+'window.ZGOW="'+(base64.b64encode(open(D+'zg2/ow.bin','rb').read()).decode() if os.path.exists(D+'zg2/ow.bin') else '')+'";'+'window.SPK=null;'+KCJS+'window.ZGLC="'+base64.b64encode(open(D+'zg2/lc10.png','rb').read()).decode()+'";window.ZGNET='+open(D+'zg2/zg_net.json').read()+';'+_nass('zg2','window.ZGNASS')+('window.ZGWAS='+open(D+'zg2/wasser.json').read()+';' if os.path.exists(D+'zg2/wasser.json') else '')+'window.ZGRES='+open(D+'zg2/zgres.json').read()+';window.ZGZT='+open(D+'zt/zt2.json').read()+';'+'window.ZSBD='+open(D+'zsb/zsb.json').read()+';'+'window.ZGDB='+(open(D+'zg2/zgdb.json').read() if os.path.exists(D+'zg2/zgdb.json') else 'null')+';'
# 0.11.0: Weltdaten und Medien als eigene Dateien (vom Browser einzeln zwischengespeichert, index.html bleibt klein)
import hashlib
os.makedirs(D+'gpu/data',exist_ok=True)
import sys; sys.path.insert(0,D); import js_klein as _jk   # 0.352.0 Kommentare raus, Zeichen über 0xFF als \uXXXX (sonst hält der Browser den ganzen Quelltext doppelt so groß)
def wfile(name, js):
    js=_jk.ascii_js(js)
    open(D+'gpu/data/'+name,'w').write(js); return name+'?h='+hashlib.md5(js.encode()).hexdigest()[:8]
# 0.400.0 Rastplätze, Tische, Bänke und Schutzhütten an den Gravelrunden (regionen/nord/rast.json, werkzeuge/gravelrunden/rast.py): p = neue Punkte (OSM-Ergänzungen und eigene), n = OSM-Namen für vorhandene Hütten, weg = Felsdächer, die OSM als Schutzhütte führt
def _rast(o,neu):
    r=json.load(open(D+'regionen/nord/rast.json')); nah=lambda a,b:abs(a[0]-b[0])<1 and abs(a[1]-b[1])<1; sh=o['p'].get('shelter',[])
    sh=[q for q in sh if not any(nah(q,w) for w in r['weg'])]
    for x,z,nm in r['n']:
        for q in sh:
            if nah(q,(x,z)) and len(q)<3: q.append(nm)
    o['p']['shelter']=sh
    if neu:
        for k,v in r['p'].items(): o['p'][k]=o['p'].get(k,[])+v
    return o
_mitrast=os.path.exists(D+'regionen/nord/rast.json')
sj+=('window.ZGOBJ='+(json.dumps(_rast(json.load(open(D+'zg2/osm_obj.json')),False),ensure_ascii=False,separators=(',',':')) if _mitrast else open(D+'zg2/osm_obj.json').read())+';') if os.path.exists(D+'zg2/osm_obj.json') else ''
sj+=('window.ZGSPORT='+open(D+'zg2/sport.json').read()+';') if os.path.exists(D+'zg2/sport.json') else ''   # 0.82.0 Laufbahnen (werkzeuge/osm_sport.py)
sj+=('window.ZGSCH='+open(D+'zg2/schilder.json').read()+';') if os.path.exists(D+'zg2/schilder.json') else ''   # 0.78.0 Schilder, Ortstafeln, Wegweiser-Ziele, Orte (werkzeuge/osm_schilder.py)   # 0.27.0 OSM-Objekte (werkzeuge/osm_objekte.py)
# 0.148.0 Region Nord (Löbau/Görlitz/Bautzen, werkzeuge/region_nord.py): Ortsverbindungen in zittau.js, Höhen/Landbedeckung als eigene Dateien (erst beim Weltstart Zittau geladen)
RGD=D+'regionen/nord/'
if os.path.exists(RGD+'net.json'):
    os.makedirs(D+'gpu/data/region',exist_ok=True); rf={}
    for f in ('dem.bin','lc.bin','side.bin','wasser.bin','bahn.bin','ways.bin'):   # 0.158.0 wasser.bin: Gewässer (werkzeuge/region_wasser.py); 0.159.0 bahn.bin: Eisenbahn (werkzeuge/region_bahn.py); 0.369.0 ways.bin: Feld-, Wald- und Fußwege (werkzeuge/osm_wege.py nord)
        if not os.path.exists(RGD+f): continue
        b=open(RGD+f,'rb').read(); open(D+'gpu/data/region/'+f,'wb').write(b); rf[f.split('.')[0]]='data/region/'+f+'?h='+hashlib.md5(b).hexdigest()[:8]
    if os.path.exists(RGD+'kc.json'):   # 0.149.0 Häuser der Region als 2-km-Pakete (werkzeuge/region_nord.py haeuser)
        import shutil; shutil.rmtree(D+'gpu/data/region/kc',ignore_errors=True); shutil.copytree(RGD+'kc',D+'gpu/data/region/kc'); rf['kc']=json.load(open(RGD+'kc.json'))
    sj+='window.RGNET='+open(RGD+'net.json').read()+';window.RGFILES='+json.dumps(rf)+';'
    if os.path.exists(RGD+'hf.json'): sj+='window.RGNET.hf='+open(RGD+'hf.json').read()+';'   # 0.395.0 Brücken und Unterführungen (werkzeuge/hoehenfrei.py)
    if os.path.exists(RGD+'orte.json'): sj+='window.RGORTE='+open(RGD+'orte.json').read()+';'
    if os.path.exists(RGD+'rad.json'): sj+='window.RGRAD='+open(RGD+'rad.json').read()+';'   # 0.161.0 Radwege, Radrouten, Radwegweiser (werkzeuge/region_rad.py), synchron wegen rgBuildWays/netpre   # 0.160.0 Ortsnamen der Region für die Karten (werkzeuge/region_orte.py)
    if os.path.exists(RGD+'land.json'): sj+='window.RGLAND='+open(RGD+'land.json').read()+';'   # 0.209.0 Länderraster DE/PL/CZ (werkzeuge/region_land.py)
    if os.path.exists(RGD+'spuren.json'): sj+='window.RGZT='+open(RGD+'spuren.json').read()+';'   # 0.210.0 Abbiegespuren der Region (turn:lanes, werkzeuge/region_spuren.py, OSM ODbL)
    if os.path.exists(RGD+'schilder.json'): sj+='window.RGSCH='+open(RGD+'schilder.json').read()+';'   # 0.209.0 Schilder, Ortstafeln, Wegweiser-Ziele, Orte, Ampelpunkte der Region (werkzeuge/osm_region_schilder.py, OSM ODbL)
    if os.path.exists(RGD+'objekte.json'): sj+='window.RGOBJ='+(json.dumps(_rast(json.load(open(RGD+'objekte.json')),True),ensure_ascii=False,separators=(',',':')) if _mitrast else open(RGD+'objekte.json').read())+';'   # 0.211.0 Parkplätze, Laternen, Haltestellen, Bänke, Tankstellen, Zäune, Hecken der Region (werkzeuge/region_objekte.py, OSM ODbL)
    if os.path.exists(RGD+'tram.json'): sj+='window.RGTRAM='+open(RGD+'tram.json').read()+';'   # 0.157.0 Straßenbahn Görlitz (werkzeuge/tram_goerlitz.py)
sj+=('window.BUSL='+open(D+'bus/bus.json').read()+';') if os.path.exists(D+'bus/bus.json') else ''   # 0.164.0 Buslinien (werkzeuge/osm_busse.py)
sj+=('window.BUSFP='+open(D+'bus/fahrplan.json').read()+';') if os.path.exists(D+'bus/fahrplan.json') else ''   # 0.201.0 Busfahrplan (werkzeuge/gtfs_busse.py, DELFI/gtfs.de CC BY 4.0)
sj+=('window.ZUGFP='+open(D+'bahn/fahrplan.json').read()+';') if os.path.exists(D+'bahn/fahrplan.json') else ''   # 0.206.0 Zug-/Straßenbahnfahrplan (werkzeuge/gtfs_zuege.py, DELFI/gtfs.de CC BY 4.0)
# 0.352.0: Zittau-Daten nicht mehr im Seitenkopf, sondern erst bei Wahl/Start des Dreiländerecks (dataLoadZg). Alle window.X=... der Datei landen in window.ZGDATA, das Spiel setzt sie ein (zgAktiv).
# 0.389.0 Waldart (Nadelanteil, 40-m-Raster, werkzeuge/wald_art.py): Bild je Gebiet, die ERZTALER-Runden teilen sich eines
def nadj(o,n): return '{f:'+json.dumps(imgf(D+o+'/nadel.png',n))+',p:'+open(D+o+'/nadel.json').read().strip()+'}'
sj+='window.ZGNAD='+nadj('zg2','nadel_zittau.png')+';'
zs=wfile('zittau.js', '(function(window){'+sj+'})(window.ZGDATA={});')
# 0.137.0 Ladeumbau Zittau Schritt 2: vorberechnetes Wegenetz (quelle/zg2/netpre.bin, gzip, erzeugt von tests/tnetpre_bau.js nach einem Bau). Fehlt oder veraltet: Spiel rechnet live.
NPJS=''
if os.path.exists(D+'zg2/netpre.bin'):
    _nb=open(D+'zg2/netpre.bin','rb').read(); open(D+'gpu/data/netpre.bin','wb').write(_nb); NPJS='<script>window.NETPRE_FILE="data/netpre.bin?h='+hashlib.md5(_nb).hexdigest()[:8]+'";</script>'
elif os.path.exists(D+'gpu/data/netpre.bin'): os.remove(D+'gpu/data/netpre.bin')
# 0.25.0: Dolomiten-Welt als eigene Datei, wird erst bei Wahl der Welt geladen (werkzeuge/dolo_bau.py erzeugt quelle/dolo/)
dlj=''
if os.path.exists(D+'dolo/net.json'):
    dm=json.load(open(D+'dolo/meta.json'))
    def dlobj():   # OSM-Objekte + Ergänzungen der Version Dörfer (werkzeuge/dolo_doerfer.py: Wegkreuze Venetien, Gartenzäune 'fg')
        o=json.loads(open(D+'dolo/osm_obj.json').read())
        if os.path.exists(D+'dolo/doerfer.json'):
            e=json.loads(open(D+'dolo/doerfer.json').read())
            for k,v in e.get('p',{}).items(): o['p'][k]=o['p'].get(k,[])+v
            o['fg']=e.get('fg',[]); o['src']=o.get('src','')+'; '+e.get('src','')
        return json.dumps(o,separators=(',',':'),ensure_ascii=False)
    dd='window.DLDATA={ZGNET:'+open(D+'dolo/net.json').read()+',ZGRES:'+open(D+'dolo/res.json').read()+',ZGSIDE:"'+base64.b64encode(open(D+'dolo/side.bin','rb').read()).decode()+'",ZGWAYS:"'+base64.b64encode(open(D+'dolo/ways.bin','rb').read()).decode()+'",ZGBLD:"'+open(D+'dolo/bld.b64').read().strip()+'",'+('ZGOBJ:'+dlobj()+',' if os.path.exists(D+'dolo/osm_obj.json') else '')+'ZGLC:"'+base64.b64encode(open(D+'dolo/lc.png','rb').read()).decode()+'",ZGLCO:['+str(dm['lc'][0])+','+str(dm['lc'][1])+'],meta:'+json.dumps(dm,ensure_ascii=False)+',satN:'+json.dumps(imgf(D+'dolo/sat_near.jpg','dolo_sat_near.jpg'))+',satF:'+json.dumps(imgf(D+'dolo/sat_far.jpg','dolo_sat_far.jpg'))+(',dem10:'+json.dumps(imgf(D+'dolo/dem10.png','dolo_dem10.png')) if os.path.exists(D+'dolo/dem10.png') else '')+(',det10:'+json.dumps(imgf(D+'dolo/det10.jpg','dolo_det10.jpg')) if os.path.exists(D+'dolo/det10.jpg') else '')+'};'
    dlj='<script>window.DL_FILE="data/'+wfile('dolomiten.js', dd)+'";</script>'
    # 0.193.0: vorberechnete Geländehülle der Dolomiten (quelle/dolo/huelle.bin, gzip, erzeugt von tests/thuelle_bau.js). Fehlt oder veraltet (Schlüssel passt nicht): Spiel rechnet live und merkt sie sich.
    if os.path.exists(D+'dolo/huelle.bin'):
        _hb=open(D+'dolo/huelle.bin','rb').read(); open(D+'gpu/data/huelle_dolo.bin','wb').write(_hb); dlj+='<script>window.HULL_FILE="data/huelle_dolo.bin?h='+hashlib.md5(_hb).hexdigest()[:8]+'";</script>'
    elif os.path.exists(D+'gpu/data/huelle_dolo.bin'): os.remove(D+'gpu/data/huelle_dolo.bin')
# 0.259.0: Runden-Welt Osterzgebirge (ERZTALER RTF 100 km, werkzeuge/erz_overture.py + erz_bau.py erzeugen quelle/erz/), eigene Datei, erst bei Wahl geladen
# 0.286.0: dazu die Runden 40/60/80 km (RUNDE=40 erz_bau.py -> quelle/erz40/ usw.), je Runde eigene Datei; gleiche Satellitenbilder teilen sich eine Datei
# 0.394.0: Straßenmöbel und andere Objekte aus OpenStreetMap je Runde (werkzeuge/osm_auszug.py + runden_objekte.py)
def _zgobj(w): return (',ZGOBJ:'+open(D+w+'/osm_obj.json').read()) if os.path.exists(D+w+'/osm_obj.json') else ''
_erzimg={}
_erznad=nadj('erz','nadel_erz.png')
for _rk in ('', '40', '60', '80', '150'):
    _ed=D+'erz'+_rk+'/'
    if not os.path.exists(_ed+'net.json'): continue
    def _eimg(f):
        b=open(_ed+f,'rb').read(); h=hashlib.md5(b).hexdigest()
        if h not in _erzimg: _erzimg[h]=imgf(_ed+f, 'erz'+_rk+'_'+f)
        return _erzimg[h]
    em=json.load(open(_ed+'meta.json'))
    ed='window.ERDATA'+_rk+'={ZGNET:'+open(_ed+'net.json').read()+',ZGRES:'+open(_ed+'res.json').read()+',ZGSIDE:"'+base64.b64encode(open(_ed+'side.bin','rb').read()).decode()+'",ZGWAYS:"'+base64.b64encode(open(_ed+'ways.bin','rb').read()).decode()+'",ZGBLD:"'+open(_ed+'bld.b64').read().strip()+'",ZGLC:"'+base64.b64encode(open(_ed+'lc.png','rb').read()).decode()+'",ZGLCO:['+str(em['lc'][0])+','+str(em['lc'][1])+'],meta:'+json.dumps(em,ensure_ascii=False)+',satN:'+json.dumps(_eimg('sat_near.jpg'))+',satF:'+json.dumps(_eimg('sat_far.jpg'))+',ZGNAD:'+_erznad+_zgobj('erz'+_rk)+'};'
    dlj+='<script>window.ER'+_rk+'_FILE="data/'+wfile('erzgebirge'+_rk+'.js', ed)+'";</script>'
# 0.268.0: Welt Sächsische Schweiz (Elbsandstein echt, werkzeuge/sax_overture.py + sax_bau.py erzeugen quelle/sax/), gleiches Format wie erz, erst bei Wahl geladen
if os.path.exists(D+'sax/net.json'):
    sm=json.load(open(D+'sax/meta.json'))
    sd='window.SXDATA={ZGNET:'+open(D+'sax/net.json').read()+',ZGRES:'+open(D+'sax/res.json').read()+',ZGSIDE:"'+base64.b64encode(open(D+'sax/side.bin','rb').read()).decode()+'",ZGWAYS:"'+base64.b64encode(open(D+'sax/ways.bin','rb').read()).decode()+'",ZGBLD:"'+open(D+'sax/bld.b64').read().strip()+'",ZGLC:"'+base64.b64encode(open(D+'sax/lc.png','rb').read()).decode()+'",ZGLCO:['+str(sm['lc'][0])+','+str(sm['lc'][1])+'],meta:'+json.dumps(sm,ensure_ascii=False)+',satN:'+json.dumps(imgf(D+'sax/sat_near.jpg','sax_sat_near.jpg'))+',satF:'+json.dumps(imgf(D+'sax/sat_far.jpg','sax_sat_far.jpg'))+',ZGNAD:'+nadj('sax','nadel_sax.png')+(',ZGWGL:{f:'+json.dumps(imgf(D+'sax/wege_glatt.png','wege_glatt_sax.png'))+',p:'+open(D+'sax/wege_glatt.json').read()+'}' if os.path.exists(D+'sax/wege_glatt.png') else '')+(',dem10:'+json.dumps(imgf(D+'sax/dem10.png','dem10_sax.png')) if os.path.exists(D+'sax/dem10.png') else '')+_zgobj('sax')+'};'+_nass('sax','window.SXDATA.ZGNET.nass')
    dlj+='<script>window.SX_FILE="data/'+wfile('saechsische.js', sd)+'";</script>'
# 0.443.0: Gravelparadies (erfundene Gravelwelt, werkzeuge/gravelwelt_bau.py erzeugt quelle/gwelt/), gleiches Format wie sax, erst bei Wahl geladen
if os.path.exists(D+'gwelt/net.json'):
    sm=json.load(open(D+'gwelt/meta.json'))
    sd='window.GWDATA={ZGNET:'+open(D+'gwelt/net.json').read()+',ZGRES:'+open(D+'gwelt/res.json').read()+',ZGSIDE:"'+base64.b64encode(open(D+'gwelt/side.bin','rb').read()).decode()+'",ZGWAYS:"'+base64.b64encode(open(D+'gwelt/ways.bin','rb').read()).decode()+'",ZGBLD:"'+open(D+'gwelt/bld.b64').read().strip()+'",ZGLC:"'+base64.b64encode(open(D+'gwelt/lc.png','rb').read()).decode()+'",ZGLCO:['+str(sm['lc'][0])+','+str(sm['lc'][1])+'],meta:'+json.dumps(sm,ensure_ascii=False)+',satN:'+json.dumps(imgf(D+'gwelt/sat_near.jpg','gwelt_sat_near.jpg'))+',satF:'+json.dumps(imgf(D+'gwelt/sat_far.jpg','gwelt_sat_far.jpg'))+',ZGNAD:'+nadj('gwelt','nadel_gwelt.png')+(',ZGWGL:{f:'+json.dumps(imgf(D+'gwelt/wege_glatt.png','wege_glatt_gwelt.png'))+',p:'+open(D+'gwelt/wege_glatt.json').read()+'}' if os.path.exists(D+'gwelt/wege_glatt.png') else '')+(',dem10:'+json.dumps(imgf(D+'gwelt/dem10.png','dem10_gwelt.png')) if os.path.exists(D+'gwelt/dem10.png') else '')+_zgobj('gwelt')+'};'
    dlj+='<script>window.GW_FILE="data/'+wfile('gravelwelt.js', sd)+'";</script>'
# Belag der großen Straßen (werkzeuge/osm_wege.py strassen), ca. 2 KB für alle Welten; die Kantenlänge schützt davor, dass die Liste nach einem neuen Netz auf falsche Straßen zeigt
if os.path.exists(D+'strassenbelag.json'):
    _sb=json.load(open(D+'strassenbelag.json'))
    for _n,_l in _sb.items():
        _e=json.load(open(D+{'zg':'zg2/zg_net','nord':'regionen/nord/net'}.get(_n,_n+'/net')+'.json'))['edges']
        for _k,_m,*_ in _l:
            if abs(_e[_k][4]-_m)>max(3,_m*0.02): sys.exit('strassenbelag.json passt nicht zu '+_n+' (Kante %d): werkzeuge/osm_wege.py strassen neu laufen lassen' % _k)
    dlj+='<script>window.STRBEL='+json.dumps(_sb,separators=(',',':'))+';</script>'
for _m,_k in (('%%JINGLE%%','jingle'),('%%MUSIK%%','musik')):   # 0.579.0 Startklang und Menümusik (quelle/klang, seit 0.580.2 aus werkzeuge/klang_nabe.py und klang_musik.py); nicht in sfx/, sonst lädt sie jede Fahrt mit
    assert t.count(_m)==1, _m; t=t.replace(_m,imgf(D+'klang/'+_k+'.mp3','klang_'+_k+'.mp3'))
t=t.replace('<script>/*SPK*/</script>',dlj+'<script>/*SPK*/</script>',1)
# 0.586.0 Vorladen im Menü (Modul VLD): Baupläne der Shader-Arten (rezepte/rezepte.bin) und Startdateien je Welt (rezepte/dateien.json, hier mit Inhalts-Hash versehen), beide erzeugt von tests/trezepte_bau.js
if os.path.exists(D+'rezepte/rezepte.bin'):
    _vh=lambda b: _hl.md5(b).hexdigest()[:8]; _vr=open(D+'rezepte/rezepte.bin','rb').read(); open(D+'gpu/data/rezepte.bin','wb').write(_vr)
    _vd=json.load(open(D+'rezepte/dateien.json'))
    for _n in ('','60','80','150'):   # ERZTALER-Runden: aufgezeichnet ist nur die 40er, die anderen unterscheiden sich in den Weltdaten und (150) im nahen Satellitenbild
        _vd['erz'+_n]=[_f.replace('erzgebirge40.js','erzgebirge'+_n+'.js').replace('erz_sat_near','erz150_sat_near' if _n=='150' else 'erz_sat_near') for _f in _vd.get('erz40',[])]
    _vl={_w:[_f+'?h='+_vh(open(D+'gpu/'+_f,'rb').read()) for _f in _l if os.path.exists(D+'gpu/'+_f)] for _w,_l in _vd.items()}
    _vj=json.dumps(_vl,separators=(',',':')).encode(); open(D+'gpu/data/vorladen.json','wb').write(_vj)
    NPJS+='<script>window.VLD_FILE={r:"data/rezepte.bin?h='+_vh(_vr)+'",d:"data/vorladen.json?h='+_vh(_vj)+'"};</script>'
    print('Vorladen', {_w:len(_l) for _w,_l in _vl.items()}, 'fehlend', sum(1 for _l in _vd.values() for _f in _l if not os.path.exists(D+'gpu/'+_f)))
# 0.596.0 Welt auf dem Gerät speichern (Modul WSPK): data/pakete.json = s je Datei [Inhalts-Hash, Bytes], k je Modell die Schlüssel seiner komprimierten Bilder (KTX_Z), w je Weltdatei alle Dateien, auf die sie verweist (samt Kacheln). Was eine Welt braucht, entscheidet das Spiel selbst (WSPK.teile)
def _pakete():
    import struct
    def fnv(b):
        h=0x811c9dc5
        for x in b: h=((h^x)*0x01000193)&0xffffffff
        return '%08x'%h
    s={}; k={}; w={}; lens={int(x[1:].split('_')[0]) for x in _kz if x[0]=='g'}
    for o in ('data','props','figuren'):
        for d,_x,fs in os.walk(D+'gpu/'+o):
            for f in fs:
                p=os.path.relpath(os.path.join(d,f),D+'gpu')
                if p=='data/pakete.json': continue   # vom vorigen Bau
                b=open(os.path.join(d,f),'rb').read(); s[p]=[_hl.md5(b).hexdigest()[:8],len(b)]
                if f.endswith('.glb'):
                    n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n]); l=[]
                    for im in j.get('images',[]):
                        e=im.get('extras') or {}
                        if e.get('hrkz'): l.append(e['hrkz'])
                        elif im.get('bufferView') is not None:
                            v=j['bufferViews'][im['bufferView']]; a=28+n+v.get('byteOffset',0)
                            if v['byteLength'] in lens: l.append('g%d_%s'%(v['byteLength'],fnv(b[a:a+v['byteLength']])))
                    l=[x for x in l if x in _kz]
                    if l: k[p]=l
    import re as _r
    for p in s:
        if p.startswith('data/') and p.endswith('.js') and p.count('/')==1 and p!='data/media.js':
            w[p]=sorted({m.decode() for m in _r.findall(rb'((?:data|props|figuren)/[A-Za-z0-9_./-]+)\?h=[0-9a-f]{8}',open(D+'gpu/'+p,'rb').read())})
            fehlt=[f for f in w[p] if f not in s]
            if fehlt: sys.exit('pakete.json: '+p+' verweist auf fehlende Dateien '+str(fehlt[:5]))
    w['data/'+zs.split('?')[0]]+=sorted(p for p in s if p.startswith(('data/kacheln/k_','data/region/kc/')))
    return {'s':s,'k':k,'w':w}
_pk=json.dumps(_pakete(),separators=(',',':')).encode(); open(D+'gpu/data/pakete.json','wb').write(_pk)
NPJS+='<script>window.WSPK_FILE="data/pakete.json?h='+_hl.md5(_pk).hexdigest()[:8]+'";</script>'
t=t.replace('<script>/*SPK*/</script>',NPJS+'<script>window.ZG_FILE="data/'+zs+'";if(window.OLD_ZGKOPF||window.ZG_SOFORT)document.write(\'<script src="\'+ZG_FILE+\'"><\\/script>\');</script>',1)
supa=open(D+'sbtest/package/dist/umd/supabase.js').read().replace('</script','<\\/script')
_a=t.index('<script>\n"use strict";')+8; _e=t.index('</script>',_a)
# 0.443.2 Zwei Funktionen gleichen Namens: der Browser meldet nichts und nimmt still die letzte (freiAuf, 0.395.0 gegen 0.412.0)
import re as _re, collections as _co
_dop=[_n for _n,_c in _co.Counter(_re.findall(r'^(?:async )?function\s*\*?\s*([\w$]+)\s*\(',t[_a:_e],_re.M)).items() if _c>1]
if _dop: sys.exit('Doppelte Funktion in src.html: '+', '.join(_dop)+' (eine davon umbenennen)')
# 0.592.0 Jede Aufrufstelle von GUR bekommt ihre Nummer (Rang der gemeinsamen Shaderwerte, Modul UORD): sonst hinge die Reihenfolge im Shader davon ab, was in der Sitzung zuerst gebaut wurde
_gk=[0]
def _gur(_m): _gk[0]+=1; return 'GURn(%d,'%_gk[0]
_t2=_re.sub(r'(?<![\w$.])(?<!function )GUR\(',_gur,t[_a:_e])
t=t[:_a]+_t2+t[_e:]; _e=t.index('</script>',_a); print('GUR-Stellen', _gk[0])
t=t[:_a]+_jk.ascii_js(t[_a:_e] if os.environ.get('KLAR') else _jk.js_klein(t[_a:_e]))+t[_e:]   # nur das Hauptskript; die Bausteine sind schon klein. KLAR=/pfad/index.html: unverkleinert dorthin (für Tests, die Messpunkte in den Quelltext setzen)
full=t.replace('<script>/*SUPA*/</script>','<script>'+_jk.ascii_js(supa)+'</script>',1).replace('<script>/*THREE*/</script>','<script>'+_jk.ascii_js(three)+'</script>',1).replace('<script>/*GLTF*/</script>','<script>'+_jk.ascii_js(gltf)+'</script>',1).replace('<script>/*PROPS*/</script>','<script>'+pj+'</script>',1).replace('<script>/*RIDER*/</script>','<script src="data/'+wfile('media.js',rj)+'"></script>',1)
# 0.237.0: Kennung des Spielstands (md5 der fertigen Seite) für gemerkte Quelltext-Schlüssel (BAUPRE, localStorage)
# 0.595.0 Größe der ganzen Spielseite in MB für den Reiter „Verbrauch“ (GitHub Pages erlaubt 1 GB)
_mb=round((sum(os.path.getsize(os.path.join(_w,_f)) for _o in ('gpu/data','gpu/props','../webgpu-spiel/figuren','rudern','handy') for _w,_x,_fs2 in os.walk(D+_o) for _f in _fs2)+len(full.encode()))/1e6)
full=full.replace('<head>','<head><script>window.SITE_MB='+str(_mb)+';window.BUILD_H="'+hashlib.md5(full.encode()).hexdigest()[:12]+'";</script>',1)
_ziel=os.environ.get('KLAR') or D+'gpu/index.html'; open(_ziel,'w').write(full)
print('size', os.path.getsize(_ziel))
# 0.23.0: Handy-Fernbedienung (Companion) unter gpu/handy/ (Seite, QR-Baustein fürs Spiel, Supabase-Baustein)
shutil.rmtree(D+'gpu/handy',ignore_errors=True); os.makedirs(D+'gpu/handy',exist_ok=True)
for f in ('index.html','qrcode.js','login.html','strava.html','manifest.webmanifest','sw.js','logo.svg','logo-32.png','logo-48.png','logo-192.png','logo-512.png','logo-maskable-512.png','logo-apple-180.png','entwurf.html','design.css','design.js'): shutil.copy(D+'handy/'+f, D+'gpu/handy/'+f)
shutil.copytree(D+'handy/schrift', D+'gpu/handy/schrift')   # 0.561.0 Schriften der fünf Designs
_hp=open(D+'gpu/handy/index.html',encoding='utf8').read()
for _f in ('design.css','design.js'):   # Prüfsumme an der Adresse: nach einem Update nie neue Seite mit altem Aussehen aus dem Zwischenspeicher
    assert _hp.count('="'+_f+'"')==1, _f; _hp=_hp.replace('="'+_f+'"','="'+_f+'?v='+hashlib.md5(open(D+'handy/'+_f,'rb').read()).hexdigest()[:8]+'"')
open(D+'gpu/handy/index.html','w',encoding='utf8').write(_hp)
shutil.copy(D+'sbtest/package/dist/umd/supabase.js', D+'gpu/handy/supabase.js')
# 0.176.0 Ruderwelt (eigene Seite gpu/rudern/, teilt nur das three-Bündel)
# 0.192.0 Service Worker liegt als Quelle direkt in gpu/sw.js (beim Veröffentlichen nach webgpu-spiel/ kopieren)
shutil.rmtree(D+'gpu/rudern',ignore_errors=True); shutil.copytree(D+'rudern',D+'gpu/rudern'); shutil.copy(D+'gpu/three187gpu.js',D+'gpu/rudern/three187gpu.js')
print('handy', sorted(os.listdir(D+'gpu/handy')))
