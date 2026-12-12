"""Troca de idioma com a animação PORTAL (Fase P do CLAUDE.md), escolhida pelo dono no protótipo
(código NXLG1 {"a":"portal","spd":1}; fonte do protótipo: scripts/lang_proto.html).

Um globo sai do botão de idioma (#nxlang), abre no meio da tela com a Mandy dentro (o mesmo vídeo de repouso
do busto, desenhado pelo mesmo shader do scripts/mandy_video.py), gira, troca o idioma num clarão e volta para
o botão. ~3,1 s. O idioma só troca depois que o pacote do idioma chegou (se demorar, o globo espera no meio).
- Sem vídeo (sem WebGL, GPU por software, modo lite, codec ausente): a Mandy aparece como imagem parada.
- Movimento reduzido no sistema: fica a transição antiga (HUD do scripts/i18n_site.py).
- Clique na tela depois da troca encerra a animação na hora.
Aplicado logo depois do i18n_site pelo scripts/build_site.py. Idempotente.
"""
import glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = '/*nx-lportal*/'

CSS = MARK + r'''#nxlp{position:fixed;inset:0;z-index:9999;overflow:hidden;pointer-events:auto}html.nxlp #cur{z-index:10000}
#nxlp .dim{position:absolute;inset:0;background:rgba(2,4,14,.6);backdrop-filter:blur(3px);-webkit-backdrop-filter:blur(3px);opacity:0}
html.lite #nxlp .dim{backdrop-filter:none;-webkit-backdrop-filter:none;background:rgba(2,4,14,.72)}
#nxlp .po{position:absolute;left:0;top:0;transform-origin:50% 50%;opacity:0;will-change:transform,opacity}#nxlp .flip{position:absolute;inset:0}
#nxlp .disc{position:absolute;inset:0;border-radius:50%;overflow:hidden;background:radial-gradient(circle at 50% 36%,rgba(43,75,255,.6),rgba(4,7,20,.96) 70%);box-shadow:0 0 0 1px rgba(168,185,255,.65),0 0 46px rgba(43,75,255,.65),inset 0 0 34px rgba(109,139,255,.4)}
#nxlp .mv{position:absolute;left:50%;bottom:-8%;width:120%;aspect-ratio:1152/804;translate:-50% 0;background:center/100% 100% no-repeat}#nxlp .mv.live{background-image:none!important}
#nxlp .mv canvas{position:absolute;inset:0;width:100%;height:100%}#nxlp svg{position:absolute;overflow:visible}#nxlp .mer{inset:0;width:100%;height:100%}
#nxlp .mer *{fill:none;stroke:rgba(168,185,255,.42);stroke-width:.6}#nxlp .mer .m{transform-box:fill-box;transform-origin:center;animation:nxmer 1.6s ease-in-out infinite alternate}
@keyframes nxmer{from{transform:scaleX(1)}to{transform:scaleX(-1)}}#nxlp .orb{inset:-16%;width:132%;height:132%;animation:nxorb 11s linear infinite}
#nxlp .orb text{font:500 5px var(--f2);fill:#a8b9ff}@keyframes nxorb{to{transform:rotate(360deg)}}
#nxlp .nm{position:absolute;left:0;right:0;text-align:center;font:500 46px/1 var(--f1);letter-spacing:.26em;padding-left:.26em;color:#fff;text-shadow:0 0 18px rgba(109,139,255,.8);white-space:nowrap;opacity:0}
#nxlp .fl{position:absolute;inset:0;background:radial-gradient(circle at var(--x) var(--y),rgba(225,232,255,.95),rgba(80,110,255,.55) 38%,rgba(10,16,48,.5) 80%);opacity:0}
#nxlp .gp{position:absolute;border:1px solid #ffd8ac;box-shadow:0 0 18px rgba(255,216,172,.75),inset 0 0 10px rgba(255,216,172,.35);opacity:0}
@media (max-width:860px){#nxlp .nm{font-size:30px}}'''

# fica no mesmo escopo do nxSet (script principal): usa X (querySelector), NXI e i() (efeitos sonoros do site)
JS = MARK + r'''const NXP={a:null,v:null,e:null,cv:null,g:null,pre:0,img:"__IMG__",G:"ABCDEFGHIJKLMNOPQRSTUVWXYZÇÃÊÉÕ0123456789"};
function nxPP(){if(NXP.pre)return;NXP.pre=1;(new Image).src=NXP.img;const mv=window.nxMV,e=mv&&mv.M&&mv.M.idle&&mv.M.idle.bust;if(!e||!mv.codec||mv.dead||!mv.GL||document.documentElement.classList.contains("lite"))return;
const v=document.createElement("video");v.muted=v.defaultMuted=!0;v.loop=!0;v.playsInline=!0;v.setAttribute("playsinline","");v.setAttribute("muted","");v.setAttribute("aria-hidden","true");v.preload="auto";v.disablePictureInPicture=!0;
let c=mv.codec;v.addEventListener("error",()=>{if(c==="av1"&&e.avc){c="avc";v.src=e.avc}else{NXP.v=null;NXP.a&&NXP.a.mv.classList.remove("live")}});v.src=e[c];NXP.v=v;NXP.e=e}
function nxPD(){const P=NXP.a;if(!P)return;P.raf=requestAnimationFrame(nxPD);const v=NXP.v,g=NXP.g,e=NXP.e;if(!v||!g||v.readyState<2||v.currentTime===P.lt)return;P.lt=v.currentTime;
const gl=g.gl,L=window.nxMV.LOOK.bust;try{gl.viewport(0,0,NXP.cv.width,NXP.cv.height);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,v);gl.uniform2f(g.px,1/e.w,1/e.h);gl.uniform3f(g.g,L[0],L[1],L[2]);gl.uniform4f(g.rc,L[3],L[4],L[5],L[6]);gl.uniform4f(g.rw,L[7],L[8],L[9],L[10]);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}catch(x){NXP.g=!1;P.mv.classList.remove("live");return}P.mv.classList.add("live")}
function nxPortal(f,t){if(matchMedia("(prefers-reduced-motion: reduce)").matches)return null;nxPP();NXP.a&&NXP.a.end();
const W=innerWidth,H=innerHeight,mob=W<=860,D=Math.round(Math.min(420,W*.64,H*.5)),cx=W/2,cy=H*(mob?.42:.46),s0=36/D,nf=(NXI.L.find(x=>x[0]===f)||NXI.L[0])[1].toUpperCase(),nt=(NXI.L.find(x=>x[0]===t)||NXI.L[0])[1].toUpperCase(),
gr=()=>{const b=X("#nxlang"),r=b&&b.getBoundingClientRect();return r&&r.width?r:{left:W-64,top:12,width:44,height:36}},TR=(x,y,s)=>`translate(${x-D/2}px,${y-D/2}px) scale(${s})`,
R=document.createElement("div");R.id="nxlp";R.setAttribute("aria-hidden","true");
R.innerHTML=`<div class="dim"></div><div class="po" style="width:${D}px;height:${D}px"><div class="flip"><div class="disc"><div class="mv"></div></div><svg class="mer" viewBox="-50 -50 100 100"><circle r="49"/><ellipse class="m" rx="49" ry="49"/><ellipse class="m" rx="49" ry="49" style="animation-delay:-.53s"/><ellipse class="m" rx="49" ry="49" style="animation-delay:-1.06s"/><path d="M-49 0H49M-43 -24H43M-43 24H43"/></svg></div><svg class="orb" viewBox="-60 -60 120 120"><defs><path id="nxop" d="M0,-56 a56,56 0 1,1 -.01,0"/></defs><text><textPath href="#nxop" textLength="348" lengthAdjust="spacing">${(nf+" · "+nt+" · ").repeat(4)}</textPath></text></svg></div><div class="nm"></div><div class="fl"></div>`;
document.body.appendChild(R);document.documentElement.classList.add("nxlp");
const P=NXP.a={T:[],I:[],raf:0,lt:-1,mv:R.querySelector(".mv"),sw:0,go:null},at=(ms,fn)=>P.T.push(setTimeout(fn,ms)),
an=(el,kf,o)=>el.animate(kf,{delay:o.t||0,duration:o.d||300,easing:o.e||"cubic-bezier(.2,.7,.2,1)",fill:o.f?"forwards":"both"}),
snd=n=>{try{typeof i==="function"&&i(n)}catch(x){}},
pulse=r=>{const e=document.createElement("i");e.className="gp";Object.assign(e.style,{left:r.left+"px",top:r.top+"px",width:r.width+"px",height:r.height+"px"});R.appendChild(e);an(e,[{opacity:0,transform:"scale(1)"},{opacity:1,transform:"scale(1.06)",offset:.3},{opacity:0,transform:"scale(1.35)"}],{d:520})},
scr=(el,a,b,t,d)=>at(t,()=>{const s=performance.now(),iv=setInterval(()=>{const p=Math.min(1,(performance.now()-s)/d),n=Math.round(a.length+(b.length-a.length)*p);let o="";for(let k=0;k<n;k++)o+=p>=(k+1)/(n+1)?(b[k]||""):NXP.G[Math.random()*NXP.G.length|0];el.textContent=p>=1?b:o;p>=1&&clearInterval(iv)},45);P.I.push(iv)}),
dim=R.querySelector(".dim"),po=R.querySelector(".po"),nm=R.querySelector(".nm"),fl=R.querySelector(".fl"),g0=gr(),gx=g0.left+g0.width/2,gy=g0.top+g0.height/2,t0=performance.now();
P.end=()=>{P.T.forEach(clearTimeout);P.I.forEach(clearInterval);clearTimeout(P.to);cancelAnimationFrame(P.raf);R.remove();if(NXP.a===P){NXP.a=null;document.documentElement.classList.remove("nxlp");NXP.v&&NXP.v.pause()}};
P.abort=()=>{if(NXP.a!==P||P.sw)return;P.T.forEach(clearTimeout);P.T=[];clearTimeout(P.to);R.style.pointerEvents="none";R.animate([{opacity:1},{opacity:0}],{duration:250,fill:"forwards"});at(260,P.end)};
P.ready=go=>{if(NXP.a!==P||P.go)return;P.go=go;at(Math.max(0,1050-(performance.now()-t0)),B)};
P.to=setTimeout(P.abort,9e3);R.addEventListener("click",()=>{P.sw&&P.end()});
P.mv.style.backgroundImage=`url(${NXP.img})`;
if(NXP.v&&NXP.g!==!1){if(!NXP.g){const cv=document.createElement("canvas");NXP.g=window.nxMV.GL(cv)||!1;if(NXP.g){NXP.cv=cv;cv.addEventListener("webglcontextlost",e=>{e.preventDefault();NXP.g=!1;NXP.a&&NXP.a.mv.classList.remove("live")})}}
if(NXP.g){const dp=Math.min(devicePixelRatio||1,2),cw=Math.min(NXP.e.w,Math.round(D*1.2*dp));NXP.cv.width=cw;NXP.cv.height=Math.round(cw*NXP.e.h/NXP.e.w);P.mv.appendChild(NXP.cv);NXP.v.play().catch(()=>{});P.raf=requestAnimationFrame(nxPD)}}
pulse(g0);an(dim,[{opacity:0},{opacity:1}],{t:120,d:420});
an(po,[{transform:TR(gx,gy,s0),opacity:0},{transform:TR(gx,gy,s0),opacity:1,offset:.08},{transform:TR(cx,cy,1),opacity:1}],{t:150,d:650,e:"cubic-bezier(.3,.8,.2,1)"});
nm.textContent=nf;nm.style.top=cy+D*.66+(mob?14:22)+"px";an(nm,[{opacity:0,transform:"translateY(10px)"},{opacity:1,transform:"none"}],{t:650,d:350});
fl.style.setProperty("--x",cx+"px");fl.style.setProperty("--y",cy+"px");at(150,()=>snd("swoosh"));
function B(){if(NXP.a!==P)return;clearTimeout(P.to);
an(R.querySelector(".flip"),[{transform:"scaleX(1)"},{transform:"scaleX(0)"},{transform:"scaleX(1)"}],{d:440,e:"ease-in-out"});scr(nm,nf,nt,100,550);
an(fl,[{opacity:0},{opacity:.9,offset:.35},{opacity:0}],{t:120,d:420,e:"ease-out"});at(150,()=>snd("chime"));
at(230,()=>{P.sw=1;try{P.go()}catch(x){}});an(nm,[{opacity:1},{opacity:0}],{t:900,d:250,f:1});
at(1000,()=>{const r=gr(),ex=r.left+r.width/2,ey=r.top+r.height/2;an(po,[{transform:TR(cx,cy,1),opacity:1},{transform:TR(ex,ey,s0),opacity:1,offset:.9},{transform:TR(ex,ey,s0),opacity:0}],{d:560,e:"cubic-bezier(.6,0,.4,1)",f:1});snd("swoosh");at(500,()=>pulse(r))});
an(dim,[{opacity:1},{opacity:0}],{t:1100,d:420,f:1});at(2050,P.end)}
return P}
'''


def apply(html: str) -> str:
    if MARK in html:
        return html
    imgs = sorted(glob.glob(os.path.join(ROOT, 'assets', 'mt', 'b07.*.webp')))
    if not imgs:
        raise SystemExit('lang_portal: imagem da Mandy (assets/mt/b07.*.webp) não encontrada')
    img = os.path.relpath(imgs[0], ROOT)

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'lang_portal: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    once('</style>', CSS + '</style>')
    once('function nxSet(l,quiet){', JS.replace('__IMG__', img) + 'function nxSet(l,quiet){')
    # nxSet: o Portal no lugar do HUD (o HUD fica para movimento reduzido)
    once('const h=X("#nxlhud"),info=NXI.L.find(x=>x[0]===l)||NXI.L[0];',
         'const info=NXI.L.find(x=>x[0]===l)||NXI.L[0],PP=quiet?null:nxPortal(NXI.lang,l),h=PP?null:X("#nxlhud");')
    once('Oe.on&&m("Done! NEXORA is now in English.")},250)}};quiet?go():setTimeout(go,',
         'Oe.on&&m("Done! NEXORA is now in English.")},PP?120:250)}};quiet?go():PP?PP.ready(go):setTimeout(go,')
    once('}).catch(()=>{h&&h.classList.remove("on")})}', '}).catch(()=>{h&&h.classList.remove("on");PP&&PP.abort()})}')
    # o vídeo da Mandy começa a carregar quando o menu de idiomas abre
    once('b.addEventListener("click",e=>{e.stopPropagation();const o=mn.hidden;',
         'b.addEventListener("click",e=>{e.stopPropagation();nxPP();const o=mn.hidden;')
    # o Portal usa os loops, o shader e o visual do busto do scripts/mandy_video.py
    once('get dead(){return dead}};', 'get dead(){return dead},M,GL,LOOK};')
    return html
