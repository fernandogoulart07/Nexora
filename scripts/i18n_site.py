"""Idiomas do site (Fase N do CLAUDE.md): seletor no topo, tradução sem recarregar e voz por idioma.

- Textos: scripts/i18n/<idioma>.py (SAY = falas da Mandy, UI = tela, RE = moldes de frases com dados).
  O build grava assets/i18n/<idioma>.<hash>.json; o navegador só baixa o arquivo do idioma escolhido.
- Tela: troca os textos (e placeholder/title/aria-label) no lugar, guardando o original para voltar ao inglês.
  Um MutationObserver traduz o que o site desenhar depois; ele só fica ligado fora do inglês.
- Mandy: a frase é traduzida antes de aparecer e antes da voz. A voz vem de data/voice_lines.json
  (gravações feitas por scripts/mandy_tts.py). Frase sem gravação fica só em texto (decisão do dono:
  sem voz ao vivo, para não ter custo contínuo).
- Troca de idioma: transição estilo HUD (~1 s) e a Mandy confirma no idioma novo.
Aplicado por último pelo scripts/build_site.py. Idempotente.
"""
import glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = '/*nx-i18n*/'
LANGS = [('en', 'English', 'EN'), ('pt', 'Português', 'PT')]

CSS = MARK + r'''#nxlang{position:relative}#nxlang .tx{min-width:2.2em;text-align:left}#nxlang svg{width:16px;height:16px}
#nxlm{position:absolute;top:calc(100% + 6px);right:0;min-width:170px;padding:6px;border:1px solid rgba(200,210,240,.55);background:rgba(3,5,12,.92);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);display:grid;gap:2px;z-index:61;box-shadow:0 18px 40px -12px rgba(0,0,0,.7)}
#nxlm[hidden]{display:none}#nxlm button{display:flex;justify-content:space-between;align-items:center;gap:12px;min-height:40px;padding:0 12px;border:0;background:transparent;color:var(--ink);font:500 14px/1 var(--f1);letter-spacing:.08em;text-align:left;cursor:pointer}
#nxlm button:hover,#nxlm button:focus-visible{background:rgba(70,100,255,.18);outline:none}#nxlm button[aria-checked=true]::after{content:"●";color:#6d8bff;font-size:10px}
#nxlhud{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;background:rgba(2,4,14,.78);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);opacity:0;pointer-events:none;transition:opacity .18s}
#nxlhud.on{opacity:1;pointer-events:auto}#nxlhud .b{display:grid;gap:14px;justify-items:center;font:500 13px/1 var(--f1);letter-spacing:.42em;color:#c9d3ff;text-transform:uppercase}
#nxlhud .n{font-size:26px;letter-spacing:.3em;color:#fff}#nxlhud .bar{width:min(320px,70vw);height:3px;background:rgba(120,140,255,.18);overflow:hidden}
#nxlhud .bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#3d5bff,#9db0ff);box-shadow:0 0 12px #5b7cff}
#nxlhud.on .bar i{animation:nxlb .8s cubic-bezier(.3,.7,.3,1) forwards}#nxlhud.on .n{animation:nxlg .5s steps(2) 2}
@keyframes nxlb{to{width:100%}}@keyframes nxlg{0%{transform:translate(0);clip-path:inset(0)}25%{transform:translate(-3px,1px);clip-path:inset(20% 0 40% 0)}50%{transform:translate(3px,-1px);clip-path:inset(60% 0 5% 0)}75%{transform:translate(-1px,0);clip-path:inset(0 0 70% 0)}100%{transform:translate(0);clip-path:inset(0)}}
@media (prefers-reduced-motion:reduce){#nxlhud.on .n{animation:none}#nxlhud.on .bar i{animation-duration:.2s}}
@media (max-width:860px){#nxlm{right:auto;left:0}}'''

BTN = ('<button class="tbtn" id="nxlang" title="Language" aria-haspopup="menu" aria-expanded="false">'
       '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="8.5"/>'
       '<path d="M3.5 12h17M12 3.5c2.6 2.4 3.8 5.2 3.8 8.5s-1.2 6.1-3.8 8.5c-2.6-2.4-3.8-5.2-3.8-8.5s1.2-6.1 3.8-8.5z"/></svg>'
       '<span class="tx" id="nxll">EN</span></button>')

JS = MARK + r'''var NXI={lang:"en",d:null,re:[],m:{},v:__V__,u:__U__,L:__L__,O:new WeakMap,W:new WeakMap,A:new WeakMap,mo:null,k:null};
function nxT1(s){const d=NXI.d;if(!d)return null;const v=d[s];if(v!=null)return v;for(const[r,t]of NXI.re)if(r.test(s)){let o=nxW(s.replace(r,t));const m=o.match(/^(.*?: )(.+?)\.$/);if(m&&m[2].length<s.length){const y=nxT1(m[2]);if(y)o=m[1]+y.replace(/\.$/,"")+"."}return o}return null}function nxW(s){const w=NXI.w;return w?s.replace(/(^|[^$\w])([A-Z]{3,})(?![\w])/g,(m,a,b)=>a+(w[b]||b)):s}
function nxT(s){if(NXI.lang==="en"||!NXI.d||typeof s!=="string")return s;const k=s.replace(/\s+/g," ").trim();if(!k||!/[A-Za-z]{2}/.test(k))return s;let v=nxT1(k);if(v!=null)return v;
const p=k.replace(/([.!?])\s+(?=[A-Z$])/g,"$1\u0001").split("\u0001");if(p.length<2)return s;let ch=0;v=p.map(x=>{const y=nxT1(x);return y!=null?(ch=1,y):x}).join(" ");return ch?v:s}
function nxTw(o){const m=/^(\s*)([\s\S]*?)(\s*)$/.exec(o);if(!m[2])return o;const t=nxT(m[2]);return t===m[2]?o:m[1]+t+m[3]}
function nxTN(n){const p=n.parentNode;if(!p||p.nodeName==="SCRIPT"||p.nodeName==="STYLE"||p.closest&&p.closest("[data-noi18n]"))return;if(NXI.W.get(n)!==n.data)NXI.O.set(n,n.data);const o=NXI.O.get(n);if(o==null)return;const v=NXI.lang==="en"?o:nxTw(o);NXI.W.set(n,v);if(n.data!==v)n.data=v}
const NXAT=["placeholder","title","aria-label"];
function nxTA(el,a){const cur=el.getAttribute(a);if(cur==null||el.closest&&el.closest("[data-noi18n]"))return;let st=NXI.A.get(el);st||(st={},NXI.A.set(el,st));const s=st[a];if(!s||s.w!==cur)st[a]={o:cur,w:cur};const o=st[a].o;let v=o;if(NXI.lang!=="en"&&NXI.d){const d=NXI.d["@"+a+":"+o];v=d!=null?d:nxT(o)}st[a].w=v;cur!==v&&el.setAttribute(a,v)}
function nxWalk(root){if(root.nodeType===3)return nxTN(root);if(root.nodeType!==1)return;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode())nxTN(n);
const els=root.querySelectorAll("[placeholder],[title],[aria-label]");NXAT.forEach(a=>root.hasAttribute&&root.hasAttribute(a)&&nxTA(root,a));els.forEach(el=>NXAT.forEach(a=>el.hasAttribute(a)&&nxTA(el,a)))}
function nxObs(on){if(!on){NXI.mo&&NXI.mo.disconnect();return}NXI.mo||(NXI.mo=new MutationObserver(rs=>{for(const r of rs){if(r.type==="characterData"){NXI.W.get(r.target)!==r.target.data&&nxTN(r.target)}else if(r.type==="attributes"){nxTA(r.target,r.attributeName)}else r.addedNodes.forEach(nxWalk)}}));
NXI.mo.observe(document.body,{subtree:!0,childList:!0,characterData:!0,attributes:!0,attributeFilter:NXAT})}
function nxVoH(k){const m=NXI.v[NXI.lang];return!!(m&&m[k])}function nxVoU(k){const m=NXI.v[NXI.lang];return m&&m[k]||"assets/vo/"+k+".mp3"}
function nxLoad(l){if(l==="en")return Promise.resolve();if(NXI.m[l])return Promise.resolve(NXI.m[l]);return fetch(NXI.u[l]).then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>(NXI.m[l]={d:j.d,w:j.w||null,re:j.re.map(([a,b])=>[new RegExp(a),b])}))}
function nxSet(l,quiet){if(!NXI.u[l]&&l!=="en")l="en";const h=X("#nxlhud"),info=NXI.L.find(x=>x[0]===l)||NXI.L[0];if(!quiet&&h){h.querySelector(".n").textContent=info[1];h.classList.remove("on");h.offsetWidth;h.classList.add("on")}const t0=performance.now();
nxLoad(l).then(()=>{const go=()=>{const pk=NXI.m[l];NXI.lang=l;NXI.d=pk?pk.d:null;NXI.re=pk?pk.re:[];NXI.w=pk?pk.w:null;document.documentElement.lang=l==="pt"?"pt-BR":"en";try{localStorage.setItem("nx_lang",l)}catch(e){}
nxObs(!1);nxWalk(document.body);l!=="en"&&nxObs(!0);const b=X("#nxll");b&&(b.textContent=info[2]);document.querySelectorAll("#nxlm button").forEach(x=>x.setAttribute("aria-checked",x.dataset.l===l?"true":"false"));
if(!quiet){setTimeout(()=>{h&&h.classList.remove("on");Oe.on&&m("Done! NEXORA is now in English.")},250)}};quiet?go():setTimeout(go,Math.max(0,620-(performance.now()-t0)))}).catch(()=>{h&&h.classList.remove("on")})}
(function(){const b=X("#nxlang");if(!b)return;const mn=document.createElement("div");mn.id="nxlm";mn.hidden=!0;mn.setAttribute("role","menu");mn.innerHTML=NXI.L.map(x=>`<button type="button" role="menuitemradio" data-l="${x[0]}" aria-checked="${x[0]==="en"}">${x[1]}<span></span></button>`).join("");b.after(mn);
const hd=document.createElement("div");hd.id="nxlhud";hd.setAttribute("aria-hidden","true");hd.innerHTML='<div class="b"><span>Loading language</span><span class="n"></span><span class="bar"><i></i></span></div>';document.body.appendChild(hd);
const close=()=>{mn.hidden=!0;b.setAttribute("aria-expanded","false")};b.addEventListener("click",e=>{e.stopPropagation();const o=mn.hidden;mn.hidden=!o;b.setAttribute("aria-expanded",o?"true":"false");o&&(mn.querySelector('[aria-checked="true"]')||mn.firstChild).focus()});
mn.addEventListener("click",e=>{const x=e.target.closest("button");if(!x)return;e.stopPropagation();close();x.dataset.l!==NXI.lang&&nxSet(x.dataset.l)});document.addEventListener("click",close);mn.addEventListener("keydown",e=>{if(e.key==="Escape"){close();b.focus()}});
let l="en";try{l=localStorage.getItem("nx_lang")||(/^pt/i.test(navigator.language||"")?"pt":"en")}catch(e){}l!=="en"&&nxSet(l,!0)})();
'''


def load_lang(code):
    sys.path.insert(0, os.path.join(ROOT, 'scripts', 'i18n'))
    mod = __import__(code)
    d = {}
    for k, v in list(mod.SAY.items()) + list(mod.UI.items()):
        d[' '.join(k.split()) if not k.startswith('@') else k] = v
    if code == 'pt':                       # frases da rádio (NEXORA FM e a Mandy na página a cada troca de estação)
        sys.path.insert(0, os.path.join(ROOT, 'scripts'))
        import radio_fm_lines
        for en, pt in radio_fm_lines.pairs():
            d.setdefault(' '.join(en.split()), pt)
    rx = [[p, re.sub(r'\\(\d)', r'$\1', r)] for p, r in mod.RE]
    return {'d': d, 're': rx, 'w': getattr(mod, 'WORDS', {})}


def write_pack(code, pack):
    out = os.path.join(ROOT, 'assets', 'i18n')
    os.makedirs(out, exist_ok=True)
    raw = json.dumps(pack, ensure_ascii=False, separators=(',', ':')).encode()
    name = f'{code}.{hashlib.sha1(raw).hexdigest()[:8]}.json'
    for old in glob.glob(os.path.join(out, f'{code}.*.json')):
        if os.path.basename(old) != name:
            os.remove(old)
    with open(os.path.join(out, name), 'wb') as f:
        f.write(raw)
    return f'assets/i18n/{name}'


def apply(html: str) -> str:
    if MARK in html:
        return html
    urls = {}
    for code, _, _ in LANGS:
        if code != 'en':
            urls[code] = write_pack(code, load_lang(code))
    vman = os.path.join(ROOT, 'data', 'voice_lines.json')
    voices = {}
    if os.path.exists(vman):
        for code, e in json.load(open(vman)).items():
            fm = {k: p for k, p in e.get('fm', {}).items()}   # falas da rádio também tocam na página
            voices[code] = {k: p for k, p in {**fm, **e['files']}.items() if os.path.exists(os.path.join(ROOT, p))}

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'i18n_site: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    once('</style>', CSS + '</style>')
    once('<button class="tbtn" id="mus"', BTN + ' <button class="tbtn" id="mus"')
    # Mandy: traduz a frase antes de mostrar (o pose já foi escolhido pelo texto em inglês)
    once('function(e){if(Ht.open)return void Ht.say(e,Se.cur);', 'function(e){Ht.en=e;e=nxT(e);if(Ht.open)return void Ht.say(e,Se.cur);')
    # voz: frase traduzida, gravação do idioma; sem gravação = voz gerada (/api/tts), ou só texto sem chave
    once('const s=Ht.sayAs||e;', 'const s=nxT(Ht.sayAs||e);')
    once('if(!VO.h.has(k))return void nxTTS(s,id,left);', 'if(!nxVoH(k))return void nxTTS(s,id,left);')
    once('new Audio("assets/vo/"+k+".mp3")', 'new Audio(nxVoU(k))')
    once('fetch("assets/vo/"+k+".mp3")', 'fetch(nxVoU(k))')
    js = (JS.replace('__V__', json.dumps(voices, separators=(',', ':')))
            .replace('__U__', json.dumps(urls, separators=(',', ':')))
            .replace('__L__', json.dumps([list(x) for x in LANGS if x[0] == 'en' or x[0] in urls], ensure_ascii=False)))
    once('function P(e,t,n=!0,a){', js + 'function P(e,t,n=!0,a){')
    return html
