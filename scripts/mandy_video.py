"""Mandy em vídeo no site (Fase M do CLAUDE.md). Aplicado pelo scripts/build_site.py.

Lê data/mandy_loops.json (gerado pelo scripts/mandy_loops.py). Sem loops, não muda nada no site.
Com loops, cada pose que tem vídeo passa a tocar o loop no lugar da imagem parada; pose sem vídeo continua
com a imagem (dá para ir trocando aos poucos). Três lugares: figura inteira (computador), rosto no painel
(celular) e busto do terminal.

Como funciona (leve de propósito):
- vídeo em "alfa empilhado" (cor em cima, transparência embaixo), juntado num canvas WebGL; AV1 quando o
  aparelho decodifica bem, senão H.264 (todos os navegadores, inclusive Safari/iPhone);
- a luz de recorte da Mandy (fria à esquerda, quente à direita) e o tratamento de cor são feitos no shader,
  no mesmo passo do desenho; o brilho azul e as sombras são camadas fixas de CSS. Nada de filtro CSS por
  quadro (drop-shadow em vídeo é caro);
- só toca com a Mandy ligada, aba visível e o lugar à vista (figura pausa com o terminal aberto e vice-versa);
  sem vídeo com "reduzir movimento", "economia de dados", sem WebGL ou se o navegador bloquear (ex.: modo
  de pouca energia do iPhone): fica a imagem parada de sempre;
- carrega sob demanda; no computador, depois do 1º loop, baixa as outras poses da figura em segundo plano.
"""
import json
import os

MARK = '/*nx-mv*/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, 'data', 'mandy_loops.json')

CSS = MARK + (
    '.mvc{position:absolute;left:0;top:0;pointer-events:none;opacity:0;transition:opacity .35s ease}.mvc.on{opacity:1}'
    '.mvv{position:absolute;left:0;top:0;width:2px;height:2px;opacity:0;pointer-events:none}'
    # figura inteira (computador)
    '#mandy .mvc{height:100%;width:auto;aspect-ratio:732/1100}'
    '#mandy.mv-on picture img{opacity:0;filter:none!important;transition:opacity 0s .45s}'
    '#mandy.mv-on .m-in{animation:none}#mandy.off .mvc{opacity:0}'
    # brilho azul fixo atrás dela (no lugar do drop-shadow desfocado por quadro)
    '#mandy.mv-on .m-in::before{content:"";position:absolute;z-index:-1;left:2%;top:1%;width:88%;height:98%;pointer-events:none;'
    'background:radial-gradient(closest-side,rgba(36,69,255,.22),rgba(36,69,255,.08) 60%,transparent);opacity:.75;transition:opacity .6s}'
    '#mandy.mv-on.lit .m-in::before,#mandy.mv-on.tok .m-in::before,#mandy.mv-on:hover .m-in::before{opacity:1}'
    '#mandy.off .m-in::before{opacity:0}'
    # rosto no painel (celular)
    '#plinth .face .mvc{width:100%;height:100%}#plinth .face.mv-on .fr{opacity:0;transition:opacity 0s .45s}#plinth .face.mv-on .fb{animation:none}'
    '#plinth.off .face .mvc{opacity:0}'
    # busto do terminal
    '#mtb .mvc{width:100%;height:100%;z-index:3}#mtb.mv-on img{opacity:0!important;transition:opacity 0s .45s!important}'
)

JS = MARK + r'''(()=>{const M=__M__,PD=__D__,N=["wave","present","count","point","arms_crossed","finger_up","invite","idle","thinking","listening","explaining","point_left","present_left","excited","thumbs_up","shrug","caution","thanks"],D=document,X=s=>D.querySelector(s);
try{if(matchMedia("(prefers-reduced-motion: reduce)").matches||navigator.connection&&navigator.connection.saveData)return}catch(e){}
const tv=D.createElement("video"),C1='video/mp4; codecs="av01.0.08M.08"',C2='video/mp4; codecs="avc1.640028"';let codec=tv.canPlayType(C1)?"av1":tv.canPlayType(C2)?"avc":"";if(!codec)return;
if(codec==="av1"&&tv.canPlayType(C2)&&navigator.mediaCapabilities)Promise.all([C1,C2].map(c=>navigator.mediaCapabilities.decodingInfo({type:"file",video:{contentType:c,width:732,height:2200,bitrate:8e5,framerate:30}}))).then(([a,b])=>{if(!a.supported||!a.powerEfficient&&b.powerEfficient)codec="avc"}).catch(()=>{});
const VS="attribute vec2 p;varying vec2 u;void main(){u=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}",
FS="#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\nvarying vec2 u;uniform sampler2D t;uniform vec2 px;uniform vec3 g;uniform vec4 rc;uniform vec4 rw;float A(vec2 q){return clamp((texture2D(t,vec2(q.x,.5+q.y*.5)).r-.016)/.968,0.,1.);}void main(){vec3 c=texture2D(t,vec2(u.x,u.y*.5)).rgb;float a0=texture2D(t,vec2(u.x,.5+u.y*.5)).r,a=clamp((a0-.016)/.968,0.,1.);float n=A(u+vec2(px.x,0.))+A(u-vec2(px.x,0.))+A(u+vec2(0.,px.y))+A(u-vec2(0.,px.y)),ae=clamp(((2.*a+n)/6.-.14)/.8,0.,1.);vec3 s=min(c/max(a0,.004),1.);s*=g.x;s=(s-.5)*g.y+.5;s=clamp(mix(vec3(dot(s,vec3(.2126,.7152,.0722))),s,g.z),0.,1.);float kc=rc.a*a*(1.-A(u-vec2(2.5*px.x,0.))),kw=rw.a*a*(1.-A(u+vec2(2.5*px.x,-1.5*px.y)));s=clamp(s+rc.rgb*kc*.45+rw.rgb*kw*.4,0.,1.);gl_FragColor=vec4(s*ae,ae);}";
const FORCE=/[?&]mvforce\b/.test(location.search);function GL(cv){const gl=cv.getContext("webgl",{alpha:!0,premultipliedAlpha:!0,antialias:!1,depth:!1,stencil:!1,powerPreference:"low-power"});if(!gl)return null;let rn=gl.getParameter(gl.RENDERER)||"";if(/^WebKit WebGL$/.test(rn)){const di=gl.getExtension("WEBGL_debug_renderer_info");di&&(rn=gl.getParameter(di.UNMASKED_RENDERER_WEBGL)||rn)}if(!FORCE&&/swiftshader|llvmpipe|softpipe|software|basic render/i.test(rn))return null;const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o},pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS))return null;gl.useProgram(pr);const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);const lp=gl.getAttribLocation(pr,"p");gl.enableVertexAttribArray(lp);gl.vertexAttribPointer(lp,2,gl.FLOAT,!1,0,0);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());[[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]].forEach(([k,v])=>gl.texParameteri(gl.TEXTURE_2D,k,v));gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1);const U=n=>gl.getUniformLocation(pr,n);return{gl,px:U("px"),g:U("g"),rc:U("rc"),rw:U("rw")}}
const rgb=(r,g,b,a)=>[r/255,g/255,b/255,a],LOOK={base:[.86,1.1,.9,...rgb(190,210,255,.35),...rgb(255,214,170,.25)],lit:[.98,1.1,.95,...rgb(200,220,255,.55),...rgb(255,214,170,.35)],tok:[.95,1.1,1,...rgb(200,220,255,.55),...rgb(255,214,170,.3)],hov:[1.04,1.1,1,...rgb(210,225,255,.6),...rgb(255,214,170,.4)],bust:[.97,1.08,1,...rgb(200,220,255,.45),...rgb(255,214,170,.3)],face:[1,1,1,0,0,0,0,0,0,0,0]};
let dead=!1;const dist=(a,b)=>a===b?0:PD[a<b?a+'>'+b:b+'>'+a]??.3,fade=d=>d<=.06?.42:d>=.3?.16:.42-(d-.06)/.24*.26;
function Place(host,kind,look,mark){mark=mark||host;const P={host,kind,L:[],f:0,cur:null,tok:0,act:!1,now:LOOK[look()].slice(),t:0};
P.mk=function(){if(P.L.length)return!0;for(let i=0;i<2;i++){const cv=D.createElement("canvas");cv.className="mvc";host.appendChild(cv);const g=GL(cv);if(!g)return cv.remove(),dead=!0,!1;const v=D.createElement("video");v.className="mvv";v.muted=v.defaultMuted=!0;v.playsInline=!0;v.setAttribute("playsinline","");v.setAttribute("muted","");v.setAttribute("aria-hidden","true");v.loop=!0;v.preload="auto";v.disablePictureInPicture=!0;host.appendChild(v);const l={cv,g,v,src:"",w:0,h:0,pend:0};cv.addEventListener("webglcontextlost",e=>{e.preventDefault();dead=!0;P.hide()});v.addEventListener("error",()=>{if(!l.src)return;l.src="";const n=P.cur;if(codec==="av1"){codec="avc";P.cur=null;n&&P.show(n)}else P.hide()});
const tick=()=>{draw(l);v.requestVideoFrameCallback(tick)};if(v.requestVideoFrameCallback)v.requestVideoFrameCallback(tick);else{let lt=-1;const f=()=>{if(!v.paused&&v.currentTime!==lt){lt=v.currentTime;draw(l)}requestAnimationFrame(f)};requestAnimationFrame(f)}P.L.push(l)}return!0};
function draw(l){if(dead||!l.src)return;const{gl}=l.g,n=performance.now(),T=LOOK[look()],k=P.t?1-Math.exp(-(n-P.t)/250):1;P.t=n;for(let i=0;i<11;i++)P.now[i]+=(T[i]-P.now[i])*k;const x=P.now;gl.viewport(0,0,l.cv.width,l.cv.height);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,l.v);gl.uniform2f(l.g.px,1/l.w,1/l.h);gl.uniform3f(l.g.g,x[0],x[1],x[2]);gl.uniform4f(l.g.rc,x[3],x[4],x[5],x[6]);gl.uniform4f(l.g.rw,x[7],x[8],x[9],x[10]);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
if(l.pend&&l.pend===P.tok){l.pend=0;const o=P.L[P.f],was=o!==l&&o.cv.classList.contains("on"),du=was?fade(dist(o.nm,l.nm)):.35;P.f=P.L.indexOf(l);l.cv.style.zIndex=5;o.cv.style.zIndex=4;l.cv.style.transitionDuration=du+"s";l.cv.classList.add("on");mark.classList.add("mv-on");if(o!==l)setTimeout(()=>{if(P.L[P.f]!==o){o.cv.style.transitionDuration="0s";o.cv.classList.remove("on");o.v.pause()}},du*1e3+60)}}
P.show=function(name){const e=M[name]&&M[name][kind];if(!e||dead)return P.hide();if(!P.mk())return;if(P.cur===name)return P.wake();const src=e[codec],fr=P.L[P.f];P.cur=name;if(fr.src===src&&fr.cv.classList.contains("on")){P.tok++;P.L.forEach(x=>x.pend=0);return P.wake()}const tok=++P.tok,l=P.L[fr.src?1-P.f:P.f];l.w=e.w;l.h=e.h;l.nm=name;fit(l);if(l.src!==src){l.src=src;l.v.src=src}else try{l.v.currentTime=0}catch(x){}l.pend=tok;if(P.act)play(l)};
P.fit=()=>P.L.forEach(l=>l.w&&fit(l));function fit(l){const r=host.getBoundingClientRect(),dp=Math.min(devicePixelRatio||1,2),hh=Math.min(l.h,Math.max(64,Math.ceil((r.height||l.h)*dp))),ww=Math.round(hh*l.w/l.h);if(l.cv.height!==hh){l.cv.height=hh;l.cv.width=ww}}
P.hide=function(){P.cur=null;P.tok++;mark.classList.remove("mv-on");P.L.forEach(l=>{l.cv.style.transitionDuration="";l.cv.classList.remove("on");l.pend=0;setTimeout(()=>{P.cur||l.v.pause()},450)})};
P.wake=function(){if(!P.act||!P.cur)return;const l=P.L.find(l=>l.pend===P.tok)||P.L[P.f];play(l)};
P.set=function(on){P.act=on;if(on)P.wake();else P.L.forEach(l=>l.v.pause())};
function play(l){if(!l.src)return;const p=l.v.play();p&&p.catch(e=>{if(e&&e.name==="NotAllowedError"){dead=!0;P.hide()}})}
return P}
const mandy=X("#mandy"),pic=X("#mandy picture"),plinth=X("#plinth"),mt=X("#mt"),mi=X("#mandy .m-in"),fb=X("#plinth .face .fb"),mtb=X("#mtb");
const full=mi&&Place(mi,"full",()=>mandy.classList.contains("tok")?"tok":mandy.classList.contains("lit")?"lit":pic&&pic.matches(":hover")?"hov":"base",mandy),
face=fb&&Place(fb,"face",()=>"face",fb.closest(".face")),bust=mtb&&Place(mtb,"bust",()=>"bust");
let pose=7,bpose=7;const desk=()=>innerWidth>860,on=()=>mandy&&!mandy.classList.contains("off"),open=()=>mt&&!mt.hidden;
function sync(){const vis=!D.hidden,o=on(),t=open();full&&full.set(vis&&o&&!t&&desk());face&&face.set(vis&&o&&!t&&!desk());bust&&bust.set(vis&&t)}
function main(){if(dead)return;const n=N[pose];desk()?(full&&full.show(n),face&&face.cur&&face.hide()):(face&&face.show(n),full&&full.cur&&full.hide())}
window.nxMV={pick(c,cur){const a=N[cur],w=c.map(i=>Math.exp(-dist(a,N[i])/.12));let r=Math.random()*w.reduce((x,y)=>x+y,0);for(let i=0;i<c.length;i++)if((r-=w[i])<=0)return c[i];return c[c.length-1]},pose(e,t){pose=e>=0&&e<=7?e:7;if(on()){main();sync()}},bust(e){bpose=e>=0&&e<=17?e:7;if(bust&&!dead){bust.show(N[bpose]);sync()}},place:(h,k,l)=>Place(h,k,()=>l),add(o){Object.assign(M,o)},get codec(){return codec},get dead(){return dead}};
let was=on();if(mandy)new MutationObserver(()=>{const o=on();if(o===was)return;was=o;if(o)main();sync()}).observe(mandy,{attributes:!0,attributeFilter:["class"]});
if(mt)new MutationObserver(()=>{if(open()&&bust){bust.fit();bust.cur||nxMV.bust(bpose)}sync()}).observe(mt,{attributes:!0,attributeFilter:["hidden"]});
D.addEventListener("visibilitychange",sync);let rz=0;addEventListener("resize",()=>{clearTimeout(rz);rz=setTimeout(()=>{[full,face,bust].forEach(x=>x&&x.fit());if(on())main();sync()},250)},{passive:!0});
if(on()){main();sync()}})();'''


def load():
    try:
        with open(MANIFEST) as f:
            m = json.load(f)
    except FileNotFoundError:
        return None
    loops = {}
    for name, e in (m.get('loops') or {}).items():
        loops[name] = {pl: {k: v[k] for k in ('w', 'h', 'av1', 'avc')} for pl, v in e.items()
                       if isinstance(v, dict) and all(k in v for k in ('w', 'h', 'av1', 'avc'))}
    return loops or None


def dists():
    """Distância de silhueta entre poses (scripts/mandy_loops.py grava no manifesto), arredondada."""
    try:
        with open(MANIFEST) as f:
            d = json.load(f).get('dist') or {}
    except FileNotFoundError:
        return {}
    return {k: round(v, 3) for k, v in d.items()}


def apply(html: str) -> str:
    loops = load()
    if not loops or MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'mandy_video: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    once('</style>', CSS + '</style>')
    # pose da figura/rosto: avisa o tocador a cada troca de pose
    once('Se.cur=e,n.style.backgroundPosition=', 'Se.cur=e,window.nxMV&&nxMV.pose(e,t),n.style.backgroundPosition=')
    # figura: depois de falar, volta para a pose parada (idle), para o loop de repouso aparecer.
    # Espera o texto e a voz terminarem (~70 ms por letra + 4 s); uma fala nova cancela a volta.
    once('const t=X("#say"),n=X("#plinth");clearInterval(Ae);let a=0;',
         'const t=X("#say"),n=X("#plinth");clearInterval(Ae);let a=0;clearTimeout(Se.it);'
         'Se.it=setTimeout(()=>{Oe.on&&Se.cur!==7&&f(7)},4e3+70*e.length);')
    # pose do busto no terminal
    once('function Le(e){e>=0&&e<=17||(e=7),clearTimeout(S)',
         'function Le(e){e>=0&&e<=17||(e=7),window.nxMV&&nxMV.bust(e),clearTimeout(S)')
    # fala sem pose definida: sorteio com peso pela semelhança com a pose atual (troca mais suave)
    once('const t=[1,2,3,6,0,5].filter(e=>e!==Se.cur);e=t[Math.random()*t.length|0]',
         'const t=[1,2,3,6,0,5].filter(e=>e!==Se.cur);e=window.nxMV?nxMV.pick(t,Se.cur):t[Math.random()*t.length|0]')
    js = JS.replace('__M__', json.dumps(loops, separators=(',', ':'))).replace('__D__', json.dumps(dists(), separators=(',', ':')))
    if html.count('</body>') != 1:
        raise SystemExit('mandy_video: </body> não encontrado/ambíguo')
    return html.replace('</body>', '<script>' + js + '</script></body>')
