"""MANDY FILES (22/12/2026, key 'mandy_files'): the case archive opened from the dev map, the radar list and its own address,
nexorapons.app/mandyfiles (/mandyfiles/001 = a case).
Data: scripts/radar/case_files.py -> data/nexora_mandy_files.json; here it becomes assets/mf.<hash>.json, downloaded only
when the page opens. Page: mandy_files.js / .css, put in the wallets_v3 block by research_snapshot.apply (before dev_wallet.js)."""
import glob
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

import features
import mandy_case_008
import paths

ROOT = Path(__file__).resolve().parents[1]
HEX40, HEX64 = re.compile(r'0x[0-9a-f]{40}'), re.compile(r'0x[0-9a-f]{64}')
KINDS = {'hub', 'clones', 'serial', 'spread', 'second', 'wheel', 'burn', 'suitcase', 'robot', 'twins', 'bread'}


def _check(c):
    """The dossier accuses a wallet in public: every row needs its address and its transactions."""
    assert c['kind'] in KINDS and c['rows'], c['id']
    assert c['day'] < '2026-12-24' or re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\dZ', c.get('up') or ''), f"mandy_files: falta 'up' (quando entrou no site, UTC) no caso {c['id']}"
    assert re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\dZ', c.get('shut') or '2026-01-01T00:00Z'), f"mandy_files: 'shut' do caso {c['id']} é a hora em que fechou, UTC"
    assert not (c.get('next') and c.get('filed')), f"mandy_files: caso {c['id']} aberto e arquivado"
    assert HEX40.fullmatch(c.get('wallet') or c.get('dev') or ''), c['id']
    for r in c['rows'] + (c.get('rest') or []):
        assert HEX40.fullmatch(r.get('t') or r.get('a') or '') and HEX64.fullmatch(r.get('tx') or r.get('htx') or ''), (c['id'], r)
        sold = r['ss'] is not None if c['kind'] in ('hub', 'second') else r['sold'] > 0
        assert not sold or HEX64.fullmatch(r.get('stx') or ''), (c['id'], r)
        assert c['kind'] != 'hub' or sold, ('hub row without a sale', r)
        assert c['kind'] != 'robot' or HEX64.fullmatch(r.get('htx') or ''), (c['id'], r)
        assert c['kind'] != 'suitcase' or not r.get('hop') or HEX64.fullmatch(r['hop'][2]), (c['id'], r)
    if c['kind'] == 'suitcase':                                  # the text says that every amount goes through the same contract
        assert all(a == n for a, n in (b['via'] for b in c['bags'])), c['id']
    if c['kind'] == 'burn':                                      # the page says CLEARED: it has to stay true
        assert c['devNow'] < .01 and not any(r['sold'] for r in c['rows']) and any(r['k'] == 'burn' for r in c['rows']), ('the dev sold or did not burn it all', c['id'])


# ---- the case in evidence (owner, 24/12/2026: "padronize isso e sempre deixe o caso mais relevante em evidência")
PIN = None                     # the owner wants one on top whatever happens: its id ('009'); None = the most relevant


def relevance(open_, film, moved, size, free):
    """The weight of a case: still open, has a film, new facts at the last reading, how many tokens or sales it is about, open to
    everybody. The page takes half a point off for each day without news (nxMfAds)."""
    return round(3 * open_ + 3 * film + 2 * moved + min(4, math.log10(max(1, size))) + .5 * free, 2)


def art(cid):
    f = {k: glob.glob(str(ROOT / f'assets/mfc/{cid}{k}.*.webp')) for k in ('', '-s')}
    assert all(len(v) == 1 for v in f.values()), f'mandy_files: falta a arte do caso {cid} (python3 scripts/mandy_case_art.py {cid})'
    return {'c': 'assets/mfc/' + Path(f[''][0]).name, 'e': 'assets/mfc/' + Path(f['-s'][0]).name}


def ads(d, src, x):
    """nxV3.mf.b: what each case needs to be announced on the home page and in the office, the most relevant first."""
    say = json.loads(subprocess.run(['node', str(ROOT / 'scripts/mandy_case_text.cjs'), str(src)], capture_output=True, text=True, check=True).stdout)
    out = []
    for c in d['cases']:
        last, size = c['log'][-1], c['n'] if c['kind'] == 'suitcase' else len(c['rows']) + len(c.get('rest') or [])
        out.append({'id': c['id'], **say[c['id']], **art(c['id']), 'o': int(bool(c.get('next'))), 'free': int(bool(c.get('free'))), 'day': c['day'], 'd': last['d'], **({'up': c['up']} if c.get('up') else {}),
                    'w': relevance(bool(c.get('next')), 0, last['d'] == d['day'], size, bool(c.get('free')))})
    if x:
        out.append({'id': x['id'], 'n': x['n'], 't': x['t'], 'h': x['h'], 'c': x['c'], 'e': x['e'], 'o': 1, 'free': 1, 'film': 1, 'day': x['day'], 'd': x['day'], 'w': relevance(1, 1, 0, x['size'], 1)})
    for b in out:
        b['w'] += 100 * (b['id'] == PIN)
    return sorted(out, key=lambda b: -b['w'])


# ---- the link of each case (24/12/2026; owner: "como vou compartilhar isso"): /mandyfiles/<id> is a page with its own card; the office has og-mandyfiles.jpg
SITE = 'https://nexorapons.app'


def share_texts():
    """Name and first line of every case, in English (the posts are in English)."""
    src = ROOT / 'data/nexora_mandy_files.json'
    d = json.loads(src.read_text())
    x = mandy_case_008.write(ROOT / 'data', True) if features.on('caso_008') else None
    return [{'id': b['id'], 'name': b['n'][0], 'line': b['h'][0], 'pic': b['c'], 'film': b.get('film', 0)} for b in sorted(ads(d, src, x), key=lambda b: b['id'])]


def card_key(i, name, line):
    return hashlib.sha1(json.dumps([i, name, line, (ROOT / 'scripts/mandy_share_cards.js').read_text(), (ROOT / 'scripts/mandy_share_cards.py').read_text()]).encode()).hexdigest()[:8]


def share(b):
    """wallet-rainbow/files.json: read by the deploy (the scripts and the data do not go to Vercel)."""
    out = []
    for x in sorted(b, key=lambda x: x['id']):
        i = x['id']
        f = glob.glob(str(ROOT / f'assets/mfc/og-{i}.*.jpg'))
        assert len(f) == 1, f'mandy_files: falta a imagem do link {i} (python3 scripts/mandy_share_cards.py {i})'
        if Path(f[0]).name != f"og-{i}.{card_key(i, x['n'][0], x['h'][0])}.jpg":
            print(f'mandy_files: a imagem do link do caso {i} é de um texto antigo (python3 scripts/mandy_share_cards.py {i})')
        out.append({'id': i, 'title': f"Mandy Files · Case {i}: {x['n'][0]}", 'text': x['h'][0], 'image': f'{SITE}/assets/mfc/{Path(f[0]).name}'})
    (ROOT / 'wallet-rainbow/files.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')


def lines():
    """Mandy's lines (mandy_files_lines.py) with the recording of each one when it exists (key 'mf' of the voice manifest)."""
    import mandy_bordoes
    import mandy_files_lines as ml
    from mandy_tts import vk
    mandy_bordoes.verify()
    man, out, miss = json.loads((ROOT / 'data/voice_lines.json').read_text()), {}, 0
    for lang in ml.LANGS:
        files, out[lang] = {k: v for g in ('files', 'dv', 'mf') for k, v in man.get(lang, {}).get(g, {}).items()}, {}
        for key, group in ml.groups().items():
            out[lang][key] = []
            for ln in group:
                f = files.get(vk(ln[lang]), '')
                f = f if f and (ROOT / f).exists() else ''
                miss += not f
                out[lang][key].append([ln[lang], f, ln['p']])
        mandy_bordoes.pack(out[lang], lang)                  # her catchphrases, first in their groups ('names' = at the evidence of a case)
    if miss:
        print(f'mandy_files: {miss} falas da Mandy sem gravação (rode scripts/mandy_tts.py en|pt quando houver cota da ElevenLabs)')
    return out


LOCK = '<li><button class="mi lock" data-nav data-menu="lock"><span class="bul"></span>...<span class="lk">LOCKED</span></button></li>'
ITEM = ('<li><button class="mi nxmfm" type="button" data-nav data-mf aria-haspopup="dialog" title="MANDY FILES"><span class="bul"></span>{n:02d}  MANDY FILES'
        '<span class="nw">NEW</span></button></li>')
MENU_END = '</ul></nav></header>'
# who comes by the address of the page never sees the logo of the site first (mandy_files.js, direct link)
GO = ('<script>/^\\/mandyfiles(\\/|$)/i.test(location.pathname)||/^#(files|cabals)/.test(location.hash)?document.documentElement.classList.add("nxmf-go"):0</script>'
      '<style>html.nxmf-go #intro{visibility:hidden}html.nxmf-go body::before{content:"";position:fixed;inset:0;z-index:9355;background:#050302}</style></head>')


def menu(html):
    """Menu item 03 MANDY FILES, in the first free place of the menu."""
    k = html.find(LOCK)
    i = k if k >= 0 else html.index(MENU_END)
    n = html[html.rfind('<nav', 0, i):i].count('<li>') + 1
    return html[:i] + ITEM.format(n=n) + html[i + (len(LOCK) if k >= 0 else 0):]


# the opening of the office (mandy_files_open.js): which one, and, when somebody comes straight to /mandyfiles, the picture of the door on the screen before the script of the page has even arrived
#   (#nxmi0; nxMiBegin takes it over). The film is asked for once that script is here: before, it took half of the line from it.
#   nx_mib in the browser: what is left of the round (b) and the last one shown (l). ?intro=one (two, four): that one, for tests
OPEN = r"""<script>(function(){var L=null;try{L=localStorage}catch(e){}var H=self.nxMiH={d:/*OPEN*/,
up:function(){return innerWidth/innerHeight<.95},
fit:function(s,W,H,L){var S=L.safe,k=Math.min(Math.max(W/L.w,H/L.h),W/S[2],H/S[3]),at=function(z,c,f){z*=k;c*=k;return z>=f-1?Math.min(0,Math.max(f-z,f/2-c)):(f-z)/2},x=at(L.w,S[0]+S[2]/2,W),y=at(L.h,S[1]+S[3]/2,H);s.style.width=L.w+"px";s.style.height=L.h+"px";s.style.transform="translate("+x+"px,"+y+"px) scale("+k+")";s.classList.toggle("ex",L.w*k<W-1);s.classList.toggle("ey",L.h*k<H-1);return{k:k,x:x,y:y}},
can:function(){try{var c=navigator.connection||{};return !matchMedia("(prefers-reduced-motion: reduce)").matches&&!c.saveData&&!/2g/.test(c.effectiveType||"")&&!!document.createElement("video").canPlayType&&"animate" in document.documentElement}catch(e){return false}},
bag:function(){try{return JSON.parse(L.getItem("nx_mib"))||{}}catch(e){return {}}},
pick:function(){var q=/[?&]intro=(one|two|four)\b/.exec(location.search),s=H.bag(),b=(s.b||[]).filter(function(x){return H.d.o[x]});if(q)return q[1];
if(!b.length){b=Object.keys(H.d.o);for(var i=b.length-1;i>0;i--){var j=Math.random()*(i+1)|0,t=b[i];b[i]=b[j];b[j]=t}if(b[0]===s.l)b.push(b.shift());try{L.setItem("nx_mib",JSON.stringify({b:b,l:s.l}))}catch(e){}}return b[0]},
took:function(n){var s=H.bag();try{L.setItem("nx_mib",JSON.stringify({b:(s.b||[]).filter(function(x){return x!==n}),l:n}))}catch(e){}},
film:function(n){var v=document.createElement("video"),e=H.d.o[n][H.up()?"t":"w"],a='video/mp4; codecs="av01.0.08M.10"',h='video/mp4; codecs="avc1.640028"',M=navigator.mediaCapabilities,go=function(c){v.src=e[c]},w=H.up()?[900,1800]:[1920,1080];
v.muted=v.defaultMuted=true;v.playsInline=true;v.preload="auto";v.disablePictureInPicture=true;v.setAttribute("muted","");v.setAttribute("playsinline","");v.setAttribute("tabindex","-1");v.setAttribute("aria-hidden","true");
if(!v.canPlayType(a))go("avc");else if(!v.canPlayType(h)||!M)go("av1");else{var f=function(c){return M.decodingInfo({type:"file",video:{contentType:c,width:w[0],height:w[1],bitrate:15e5,framerate:30}})};Promise.all([f(a),f(h)]).then(function(r){go(!r[0].supported||!r[0].smooth||!r[0].powerEfficient&&r[1].powerEfficient?"avc":"av1")}).catch(function(){go("avc")})}
return v}};
if(/^\/mandyfiles\/?$/i.test(location.pathname)&&!/^#(files|cabals)\/./.test(location.hash)&&H.can()){H.n=H.pick();
var u=H.up()?"t":"w",i=H.w=new Image(),z=H.z=document.createElement("div"),s=document.createElement("div"),l=document.querySelector('link[rel="preload"][as="script"]'),f=function(){H.v||!H.n||(H.v=H.film(H.n))};z.id="nxmi0";z.className="nxmi";s.className="nxmi-st";i.className="wt";i.alt="";i.onload=function(){H.wt=performance.now()};i.src=H.d.wait[u];s.appendChild(i);z.appendChild(s);H.fit(s,innerWidth,innerHeight,H.d.l[u]);document.documentElement.appendChild(z);
try{document.fonts.load("16px nxElite","PRESS START")}catch(e){}l?l.addEventListener("load",f):f()}})()</script>"""


def opening():
    """data/mandy_open.json (out/mandy-intro/site_pack.py): the films, the last picture in layers and the noises"""
    f = ROOT / 'data/mandy_open.json'
    if not (features.on('abertura_files') and f.exists()):
        return ''
    d = json.loads(f.read_text())
    for u in re.findall(r'"(assets/[^"]+)"', json.dumps(d)):
        assert (ROOT / u).exists(), f'mandy_files: falta {u} (out/mandy-intro/site_pack.py)'
    return OPEN.replace('/*OPEN*/', json.dumps(d, separators=(',', ':')))


def head(html):
    assert html.count('</head>') == 1, 'mandy_files: </head>'
    return html.replace('</head>', opening() + GO)


def fonts():
    """The two film fonts (Limelight, OFL; Special Elite, Apache 2.0), only downloaded when a text uses them."""
    css = ''
    for name, f in (('nxLime', 'lime'), ('nxElite', 'elite')):
        src = glob.glob(str(ROOT / f'assets/noir/{f}.*.woff2'))
        assert len(src) == 1, f'mandy_files: assets/noir/{f}.*.woff2'
        css += f"@font-face{{font-family:{name};font-display:swap;src:url(assets/noir/{Path(src[0]).name}) format('woff2')}}"
    # figures of the site font inside the typewriter one: its 1 is an l and its 0 an O (page of the case with a film)
    num = glob.glob(str(ROOT / 'assets/pm400.*.woff2'))
    assert len(num) == 1, 'mandy_files: assets/pm400.*.woff2'
    return css + f"@font-face{{font-family:nxNum;font-display:swap;src:url(assets/{Path(num[0]).name}) format('woff2');unicode-range:U+30-39}}"


def write(data_dir, enabled=True):
    src = Path(data_dir) / 'nexora_mandy_files.json'
    old = glob.glob(str(ROOT / 'assets/mf.*.json'))
    if not enabled or not src.exists():
        for f in old:
            Path(f).unlink()
        (ROOT / 'wallet-rainbow/files.json').write_text('[]\n')
        mandy_case_008.write(data_dir, False)
        return None
    d = json.loads(src.read_text())
    for c in d['cases']:
        _check(c)
    assert 0 < sum(bool(c.get('free')) for c in d['cases']) < len(d['cases']) / 2, 'mandy_files: alguns arquivos grátis, a maioria no premium (regra do dono, 23/12/2026)'
    d['L'], d['V'] = lines(), json.loads((ROOT / 'data/mandy_noir.json').read_text())      # V: the clips of Mandy the detective (mandy_noir.py)
    lp = json.loads((ROOT / 'data/mandy_lips.json').read_text())                           # her mouth, for every recording (out/mandy-site/lips.py): where it is in each clip, and the shapes
    for k, v in lp.pop('t').items():
        d['V']['c'].get(k, {}).update(v)
    heard = {Path(i[1]).name.split('.')[0] for g in d['L'].values() for v in g.values() for i in v if i[1]}
    miss = sorted(heard - set(lp['s']))
    if miss:
        print(f'mandy_files: {len(miss)} gravações sem a boca da Mandy (out/mandy-site/lips.py hear, write): {miss[:4]}')
    d['V']['l'] = lp
    d['M'] = d['V'].pop('m')                                      # M: her still pictures, by pose
    raw = paths.pack(json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode())
    out = ROOT / f'assets/mf.{hashlib.sha1(raw).hexdigest()[:8]}.json'
    for f in old:
        if Path(f) != out:
            Path(f).unlink()
    out.write_bytes(raw)
    print(f"mandy_files: {len(d['cases'])} casos fechados, {len(raw) / 1024:.0f} KB")
    x = mandy_case_008.write(data_dir, features.on('caso_008'))    # the case with a film, on top of the office and of the home page
    b = ads(d, src, x)
    share(b)
    print('mandy_files: em evidência: ' + ' > '.join(f"{i['id']} ({i['w']})" for i in b[:4]))
    return {'u': 'assets/' + out.name, 'n': len(d['cases']), 'b': b, **({'x': {'id': x['id'], 'u': x['u'], 'h': x['h']}} if x else {})}
