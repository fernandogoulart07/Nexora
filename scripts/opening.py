"""The opening of the site: four films of 6 s, one for each visit, drawn by chance (26/12/2026, the owner: "Quero a intro dois, tire o Beta e deixe só o nome Nexora e o start pequeno. Porém quero que faça mais
3 versões com essa ideia para gerar aleatoriedades e quero que aprimore o vídeo").

- data/site_open.json, written by out/nexora-opening/site_pack.py: the films (assets/open/, AV1 and H.264, lying down and standing up), where each letter of the name is in the last picture, and the part of
  the picture that must never be cut.
- opening.js: the touch, the film, the letters that fly to the name of the page. The entrance of before (intro_beta.py) stays for: reduced motion, data saver, no film in 3 s, an error, a link to one part of the site.
- nx_opb in the browser: what is left of the round (b) and the last film seen (l). ?open=lamp (search, eyes, puddle): that one, for tests.
- Key `abertura_site` (needs `intro_beta`). Off: the page is the one of before.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

HEAD = r"""<script>(function(){var L=null;try{L=localStorage}catch(e){}var H=self.nxOpH={d:/*OPEN*/,
up:function(){return innerWidth/innerHeight<.95},
can:function(){try{var c=navigator.connection||{};return !matchMedia("(prefers-reduced-motion: reduce)").matches&&!c.saveData&&!/2g/.test(c.effectiveType||"")&&!!document.createElement("video").canPlayType&&"animate" in document.documentElement}catch(e){return false}},
bag:function(){try{return JSON.parse(L.getItem("nx_opb"))||{}}catch(e){return {}}},
pick:function(){var q=/[?&]open=([a-z]+)/.exec(location.search),s=H.bag(),b=(s.b||[]).filter(function(x){return H.d.o[x]});if(q&&H.d.o[q[1]])return q[1];
if(!b.length){b=Object.keys(H.d.o);for(var i=b.length-1;i>0;i--){var j=Math.random()*(i+1)|0,t=b[i];b[i]=b[j];b[j]=t}if(b[0]===s.l)b.push(b.shift());try{L.setItem("nx_opb",JSON.stringify({b:b,l:s.l}))}catch(e){}}return b[0]},
took:function(n){var s=H.bag();try{L.setItem("nx_opb",JSON.stringify({b:(s.b||[]).filter(function(x){return x!==n}),l:n}))}catch(e){}},
film:function(n){var v=document.createElement("video"),u=H.up()?"t":"w",e=H.d.o[n][u],a='video/mp4; codecs="av01.0.08M.10"',h='video/mp4; codecs="avc1.640028"',M=navigator.mediaCapabilities,go=function(c){v.src=e[c]},w=u=="t"?[900,1800]:[1920,1080];
v.nxu=u;v.muted=v.defaultMuted=true;v.playsInline=true;v.preload="auto";v.disablePictureInPicture=true;v.setAttribute("muted","");v.setAttribute("playsinline","");v.setAttribute("tabindex","-1");
if(!v.canPlayType(a))go("avc");else if(!v.canPlayType(h)||!M)go("av1");else{var f=function(c){return M.decodingInfo({type:"file",video:{contentType:c,width:w[0],height:w[1],bitrate:2e6,framerate:30}})};Promise.all([f(a),f(h)]).then(function(r){go(!r[0].supported||!r[0].smooth||!r[0].powerEfficient&&r[1].powerEfficient?"avc":"av1")}).catch(function(){go("avc")})}
return v}};
if(!/^\/mandyfiles(\/|$)/i.test(location.pathname)&&!/^#(files|cabals|fm|roadmap|fomo|fila|queue)/.test(location.hash)&&H.can()){H.n=H.pick();document.documentElement.classList.add("nxop-bar","nxop-pre")}else H.off=1})()</script>"""

CSS = ('html.nxop-bar.intro-on:not(.fm-on):not(.nxmf-on),html.nxop-pre{scrollbar-color:transparent transparent}'      # the scroll bar of the page is not seen on the opening (hiding it would change the width of the page as the film ends)
       '#nxopv{position:absolute;inset:0;z-index:0;overflow:hidden;background:#000;pointer-events:none}#nxopv>div{position:absolute}#nxopv video{display:block;width:100%;height:100%;background:#000}'
       '#nxopv .ex{-webkit-mask-image:linear-gradient(90deg,transparent,#000 var(--nxop),#000 calc(100% - var(--nxop)),transparent);mask-image:linear-gradient(90deg,transparent,#000 var(--nxop),#000 calc(100% - var(--nxop)),transparent)}'
       '#nxopv .ey{-webkit-mask-image:linear-gradient(transparent,#000 var(--nxop),#000 calc(100% - var(--nxop)),transparent);mask-image:linear-gradient(transparent,#000 var(--nxop),#000 calc(100% - var(--nxop)),transparent)}'
       '#intro.nxop-run #itxt,#intro.nxop-run #ic{display:none!important}#ilogo{z-index:2}#ilogo.nxop-w .ch{transition:none!important;opacity:1!important;filter:none!important;transform:none!important}'
       # the name is a tube that dies: two tries and out
       '#ilogo.nxop-die{animation:nxopD .42s linear forwards}#ilogo.nxop-die .ch{transition:none!important;opacity:1!important;filter:none!important;transform:none!important}'
       '@keyframes nxopD{0%{opacity:1}9%{opacity:.12}17%{opacity:.85}26%{opacity:.08}40%{opacity:.5}52%{opacity:.05}62%{opacity:.22}100%{opacity:0}}'
       '#intro.nxop-hold,#intro.nxop-out,#intro.nxop-cut{display:flex!important}#intro.nxop-hold{opacity:1!important;transition:none!important}'
       '#intro.nxop-out{transition:opacity .85s cubic-bezier(.4,0,.3,1) .06s!important}#intro.nxop-cut{transition:opacity .42s ease!important}#intro.nxop-out #skip,#intro.nxop-cut #skip{display:none}'
       '#nxopl{position:fixed;inset:0;z-index:151;pointer-events:none;opacity:0}#nxopl.on{opacity:1}#nxopl span{position:absolute;display:block;line-height:1;width:1em;height:1em;transform-origin:0 .9em;will-change:transform;font-family:var(--f1)}'
       '#nxopl b,#nxopl i{position:absolute;left:0;top:0;font-style:normal;white-space:pre;will-change:opacity}#nxopl b{font-weight:500;color:#fdfeff;text-shadow:0 0 .05em #cfdcff,0 0 .16em rgba(96,132,255,.95),0 0 .5em rgba(70,104,255,.55)}'
       '#nxopl i{font-weight:300;color:#f4f6ff;opacity:0;text-shadow:0 0 .47em rgba(120,150,255,.45),0 0 .03em rgba(255,255,255,.5)}html.nxop-fly .logo h1{visibility:hidden}')


def _one(s, a, b, who):
    if s.count(a) != 1:
        raise SystemExit(f'opening: trecho não encontrado/ambíguo ({who}): {s.count(a)}')
    return s.replace(a, b)


def apply(s):
    f = ROOT / 'data/site_open.json'
    if not f.exists():
        return s
    d = json.loads(f.read_text())
    for n, o in d['o'].items():
        for u in ('w', 't'):
            for c in ('av1', 'avc'):
                assert (ROOT / o[u][c]).exists(), f'opening: falta {o[u][c]} (out/nexora-opening/site_pack.py)'
    js = (ROOT / 'scripts/opening.js').read_text()
    s = _one(s, 'function Y(){if(bt)return;', js + '\nfunction Y(ev){if(bt)return;if(nxOpGo(ev))return;', 'Y')
    return _one(s, '</head>', HEAD.replace('/*OPEN*/', json.dumps(d, separators=(',', ':'))) + '<style id="nx-open">' + CSS + '</style></head>', 'head')
