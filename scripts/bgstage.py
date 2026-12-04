"""Fundo do site escolhido pelo dono no editor de fundos (04/12/2026).

O editor fica fora do site, como artifact no chat ("Fundos NEXORA"); o código dele está em scripts/bg_studio.html.
O dono copia um código NXBG1:... e cola no chat; ele é decodificado para data/site_bg.json, e este módulo
troca o cenário antigo (o salão com colunas) pela cena escolhida, desenhada no tamanho real da tela.

- Só age se existir data/site_bg.json. Sem o arquivo, o site volta ao cenário antigo.
- Cenas já levadas ao site: PALCO. As outras cenas do editor precisam ser portadas aqui quando forem escolhidas
  (o desenho de cada uma está em scripts/bg_studio.html, objeto S).
- Camadas: #P1 (céu, chão, grade, horizonte; mexe com o mouse/rolagem como o cenário antigo; #P2 e #P3 ficam
  vazios só para o código de paralaxe do site continuar achando os três elementos) e #nxstg (holofote, anéis,
  luz e sombra presos aos pés da Mandy, medidos na tela; tamanho proporcional à altura da Mandy; redesenha quando ela
  muda de tamanho: ligar/desligar a Mandy encolhe a figura com scale, então escuta o fim da transição e o #plinth).
- Leve: 2 animações só de transform/opacity (anel que pulsa e poeira no holofote), paradas no modo lite e com
  "reduzir movimento". A poeira de tela cheia (#dust, o maior gasto de CPU) sai; #grade sai; a vinheta e o
  granulado seguem os valores do editor; a poça de luz e a sombra do polimento (polish.py) dão lugar às da cena.
Aplicado pelo scripts/build_site.py por último (depois do limits). Idempotente.
"""
import json, os

MARK = '/*nx-bgstage*/'
HERE = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(HERE, '..', 'data', 'site_bg.json')

SCENE_BUILD = ('y.innerHTML="",[["P1",h],["P2",m],["P3",g]].forEach(([e,t])=>{const n=new Image;n.id=e,n.alt="",'
               'n.decoding="async",n.src=URL.createObjectURL(new Blob([w(t)],{type:"image/svg+xml"})),y.appendChild(n)})')
DUST = '<canvas id="dust" aria-hidden="true"></canvas>'

JS = r'''(()=>{const CFG=__CFG__;const sc=document.getElementById("scene");if(!sc||CFG.s!=="palco")return;
const de=document.documentElement;de.classList.add("nxbg");const C=CFG.c,G=CFG.g,P=CFG.p;
const f1=v=>Math.round(v*10)/10,f2=v=>Math.round(v*100)/100,cl=(v,a,b)=>Math.max(a,Math.min(b,v));
const h2r=h=>{const n=parseInt(String(h).slice(1),16)||0;return[n>>16&255,n>>8&255,n&255]},r2h=a=>"#"+a.map(v=>Math.round(cl(v,0,255)).toString(16).padStart(2,"0")).join("");
const mix=(a,b,t)=>{const A=h2r(a),B=h2r(b);return r2h(A.map((v,i)=>v+(B[i]-v)*t))};
const RNG=seed=>{let s=(seed>>>0)||1;return()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296}};
const ST=s=>s.map(([o,c,a])=>`<stop offset="${o}" stop-color="${c}"${a==null?"":` stop-opacity="${f2(cl(a,0,1))}"`}/>`).join("");
let RID=0;const ctx=()=>{const p="nxb"+(++RID)+"_";let n=0;const d=[];return{d,
 rad(s){const i=p+(n++);d.push(`<radialGradient id="${i}">${ST(s)}</radialGradient>`);return`url(#${i})`},
 lin(s){const i=p+(n++);d.push(`<linearGradient id="${i}" x1="0" y1="0" x2="0" y2="1">${ST(s)}</linearGradient>`);return`url(#${i})`},
 mask(x,y,w,h,inner){const i=p+(n++);d.push(`<mask id="${i}" maskUnits="userSpaceOnUse" x="${x}" y="${y}" width="${w}" height="${h}">${inner}</mask>`);return`url(#${i})`}}};
const mk=(id,c)=>{const e=document.createElement("div");e.id=id;e.className=c;sc.appendChild(e);return e};
sc.textContent="";const L1=mk("P1","nxbg");mk("P2","nxbg");mk("P3","nxbg");const LS=mk("nxstg","");
const MX=258,FY=671,spd=Math.max(.05,G.spd||0);
function anchor(W,H){if(matchMedia("(max-width:860px)").matches)return null;const mm=document.getElementById("mandy");if(!mm)return null;
 const R=mm.getBoundingClientRect(),im=mm.querySelector(".m-in img,.m-in video,.m-in canvas");let r=im&&im.getBoundingClientRect();
 if(!r||r.width<40||r.height<120)r={left:R.left,top:R.top,width:R.height*.6645,height:R.height};
 if(r.height<120||r.top>H)return null;return{k:r.height/353,mx:r.left+r.width*.477,fy:r.top+r.height*.986}}
function render(){const W=innerWidth,H=innerHeight,M=60,a=anchor(W,H),k=a?a.k:Math.min(W/1440,H/900),fy=a?a.fy:H*.8,hz=Math.round(fy-111*k),vx=W/2,rnd=RNG(CFG.seed),lum=G.lum;
 const X=ctx(),TW=W+2*M,TH=H+2*M,hs=(hz+M)/TH;
 let s=`<rect x="${-M}" y="${-M}" width="${TW}" height="${TH}" fill="${X.lin([[0,mix(C.bg,"#000000",.5)],[f2(cl(hs*.888,0,1)),mix(C.bg,C.a,.1)],[f2(cl(hs,0,1)),mix(C.bg,C.a,.16)],[1,mix(C.bg,"#000000",.4)]])}"/>`;
 const ns=Math.round(140*G.star*W*H/1296000);let st="";for(let i=0;i<ns;i++){const z=rnd();st+=`<circle cx="${(rnd()*W)|0}" cy="${(rnd()*hz)|0}" r="${f2(.35+z*z*1.3)}" opacity="${f2(.15+z*.75)}"/>`}if(st)s+=`<g fill="${C.h}">${st}</g>`;
 const sx=W/1440,sy=hz/560;
 if(P.back==="colunas"){const cg=X.lin([[0,mix(C.a,C.h,.5),0],[.5,mix(C.a,C.h,.5),.32*lum],[1,C.a,.12*lum]]);let c="";for(let i=0;i<9;i++){const x=(60+i*165+rnd()*60)*sx,top=(60+rnd()*200)*sy;c+=`<rect x="${x|0}" y="${top|0}" width="${((10+rnd()*16)*k)|0}" height="${(hz-top)|0}"/>`}s+=`<g fill="${cg}">${c}</g>`}
 if(P.back==="telas"){for(let i=0;i<7;i++){const w=(90+rnd()*160)*k,h=w*.58,x=rnd()*(W-w),y=(110+rnd()*300)*sy;let ln="";for(let q=1;q<5;q++)ln+=`M${f1(x+10)} ${f1(y+h*q/5)}H${f1(x+10+(w-20)*(.4+rnd()*.6))}`;s+=`<g opacity="${f2((.25+rnd()*.3)*lum)}"><rect x="${x|0}" y="${y|0}" width="${w|0}" height="${h|0}" fill="${mix(C.bg,C.a,.25)}" stroke="${C.h}" stroke-width="1"/><path d="${ln}" stroke="${C.h}" stroke-width="1.5" opacity=".6"/></g>`}}
 s+=`<rect x="${-M}" y="${hz}" width="${TW}" height="${H+M-hz}" fill="${X.lin([[0,mix(C.bg,C.a,.2)],[.35,C.bg],[1,mix(C.bg,"#000000",.45)]])}"/><rect x="${-M}" y="${hz-1}" width="${TW}" height="2" fill="${C.h}" opacity="${f2(.25*lum)}"/>`;
 if(P.grid>0){let g="";const B=H+M;for(let i=1;i<=14;i++){const t=i/14;g+=`M${-M} ${f1(hz+(B-hz)*t*t)}H${W+M}`}const n=Math.ceil(12*Math.max(1,1440/W*.8));for(let i=-n;i<=n;i++)g+=`M${f1(vx)} ${hz}L${f1(vx+i*190*sx)} ${B}`;
  const m=X.mask(-M,hz,TW,B-hz,`<rect x="${-M}" y="${hz}" width="${TW}" height="${B-hz}" fill="${X.lin([[0,"#ffffff",0],[1,"#ffffff",1]])}"/>`);s+=`<path d="${g}" stroke="${C.h}" stroke-width="1" fill="none" opacity="${f2(P.grid*.5*lum)}" mask="${m}"/>`}
 if(G.fog>0){const fc=mix(C.h,C.a,.45);s+=`<rect x="${-M}" y="${(hz-220*k)|0}" width="${TW}" height="${(440*k)|0}" fill="${X.lin([[0,fc,0],[.5,fc,.34*G.fog],[1,fc,0]])}"/>`}
 L1.innerHTML=`<svg viewBox="${-M} ${-M} ${TW} ${TH}" preserveAspectRatio="none" aria-hidden="true"><defs>${X.d.join("")}</defs>${s}</svg>`;
 if(!a){LS.innerHTML="";return}
 const Y=ctx(),yt=f1(FY-a.fy/k),bw=150*P.beam;let m=`<polygon points="${MX-22},${yt} ${MX+22},${yt} ${(MX+bw)|0},${FY} ${(MX-bw)|0},${FY}" fill="${Y.lin([[0,C.w,.3*lum],[.7,C.h,.1*lum],[1,C.h,.04*lum]])}"/><ellipse cx="${MX}" cy="${FY}" rx="${(bw*1.15)|0}" ry="${(bw*.17)|0}" fill="${Y.rad([[0,C.w,.55*lum],[1,C.w,0]])}"/>`;
 for(let i=0;i<P.rings;i++){const rx=105+i*72;m+=`<ellipse cx="${MX}" cy="${FY}" rx="${rx}" ry="${(rx*.16)|0}" fill="none" stroke="${C.h}" stroke-width="${i?1:1.6}" opacity="${f2((.6-i*.12)*lum)}"${i===2?' stroke-dasharray="4 8"':""}/>`}
 if(G.ml>0)m+=`<ellipse cx="${MX}" cy="${FY-180}" rx="220" ry="300" fill="${Y.rad([[0,mix(C.a,C.h,.5),.45*G.ml*lum],[.6,C.a,.12*G.ml*lum],[1,C.a,0]])}"/><ellipse cx="${MX}" cy="${FY}" rx="175" ry="26" fill="${Y.rad([[0,C.h,.6*G.ml*lum],[.55,C.a,.22*G.ml*lum],[1,C.a,0]])}"/>`;
 m+=`<ellipse cx="${MX}" cy="${FY+2}" rx="80" ry="8" fill="${Y.rad([[0,"#000000",.7],[1,"#000000",0]])}"/>`;
 let dd="";for(let i=0;i<34;i++){const t=rnd(),y=yt+40+t*(FY-80-yt),hw=22+(bw-22)*((y-yt)/(FY-yt));dd+=`<circle cx="${(MX+(rnd()*2-1)*hw)|0}" cy="${y|0}" r="${f2(.6+rnd()*1.2)}"/>`}
 const box=`style="left:${f1(a.mx-MX*k)}px;top:${f1(a.fy-FY*k)}px;width:${f1(1440*k)}px;height:${f1(900*k)}px`,vb=`viewBox="0 0 1440 900" aria-hidden="true"`;
 let h=`<svg ${vb} ${box}"><defs>${Y.d.join("")}</defs>${m}</svg>`;
 if(P.rings>0)h+=`<svg class="an nxp" ${vb} ${box};animation-duration:${f2(4.5/spd)}s"><ellipse cx="${MX}" cy="${FY}" rx="110" ry="18" fill="none" stroke="${C.w}" stroke-width="1.5"/></svg>`;
 h+=`<svg class="an nxr" ${vb} ${box};animation-duration:${f2(12/spd)}s"><g fill="${C.w}" opacity="${f2(.7*lum)}">${dd}</g></svg>`;
 LS.innerHTML=h;if(!(G.spd>0))LS.classList.add("nxst")}
let tm=0;const later=d=>{clearTimeout(tm);tm=setTimeout(render,d)};
render();addEventListener("resize",()=>later(150));addEventListener("load",()=>later(50));[700,2500,6500].forEach(t=>setTimeout(render,t));
document.querySelectorAll("#mandy img").forEach(i=>i.complete||i.addEventListener("load",()=>later(50),{once:!0}));
const mm=document.getElementById("mandy"),pl=document.getElementById("plinth");if(mm){mm.addEventListener("transitionend",e=>{e.target===mm&&/scale|translate|transform/.test(e.propertyName)&&later(20)});window.ResizeObserver&&new ResizeObserver(()=>later(60)).observe(mm)}pl&&window.ResizeObserver&&new ResizeObserver(()=>later(650)).observe(pl);})();'''

def css(c):
    g = c['g']
    bg = c['c']['bg']
    return (MARK +
        '#scene .nxbg{position:absolute;left:-60px;top:-60px;width:calc(100% + 120px);height:calc(100% + 120px);will-change:transform}'
        '#scene .nxbg>svg{display:block;width:100%;height:100%}'
        '#nxstg{position:absolute;inset:0;overflow:hidden}#nxstg svg{position:absolute;overflow:visible}'
        '#nxstg .an{will-change:transform,opacity;animation-iteration-count:infinite;animation-timing-function:linear}'
        '#nxstg .nxp{animation-name:nxpulse;animation-timing-function:ease-out;transform-origin:17.92% 74.56%}'
        '#nxstg .nxr{animation-name:nxrise}'
        '@keyframes nxpulse{0%{transform:scale(.7);opacity:0}25%{opacity:.9}100%{transform:scale(2.1);opacity:0}}'
        '@keyframes nxrise{0%{transform:translateY(3.33%);opacity:0}20%{opacity:1}80%{opacity:1}100%{transform:translateY(-17.78%);opacity:0}}'
        '.lite #nxstg .an,#nxstg.nxst .an{animation-play-state:paused}'
        '@media (prefers-reduced-motion:reduce){#nxstg .an{animation-play-state:paused}}'
        'html.nxbg #grade{display:none!important}'
        f'html.nxbg #vig{{background:radial-gradient(ellipse 75% 75% at 50% 45%,transparent 50%,{bg} 100%)!important;opacity:{round(.9*g["vig"],3)}}}'
        f'html.nxbg #grain{{opacity:{round(g["grain"]*.07,4)}!important}}'
        'html.nxbg #mandy .m-p::before,html.nxbg #mandy .m-p::after{display:none!important}')

def apply(html: str) -> str:
    if MARK in html or not os.path.exists(CFG_PATH):
        return html
    cfg = json.load(open(CFG_PATH))
    if cfg.get('s') != 'palco':
        raise SystemExit('bgstage: a cena "%s" ainda não foi levada ao site (só PALCO). Portar de scripts/bg_studio.html.' % cfg.get('s'))
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'bgstage: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)
    once(SCENE_BUILD, 'y.innerHTML=""')          # o salão antigo não é mais montado (economiza 3 imagens SVG com desfoque)
    once(DUST, '')                                 # sem o canvas, o laço da poeira nem começa
    i = html.rfind('</style>')                    # dentro do último bloco de estilo (outros módulos contam as tags)
    html = html[:i] + css(cfg) + html[i:]
    js = JS.replace('__CFG__', json.dumps(cfg, separators=(',', ':')))
    i = html.rfind('</body>')
    html = html[:i] + '<script>' + MARK + js + '</script>' + html[i:]
    return html
