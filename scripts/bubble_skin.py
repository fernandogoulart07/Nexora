"""Pele de vidro do gráfico de bolhas, com o preset escolhido no Bubble Lab (07/12/2026).

Troca só a aparência do gráfico #g: bolhas de vidro (carteira com nome e SCORE dentro,
token com ícone), anéis-guia, rótulos e destaques. Não mexe em layout, câmera, zoom, SHOW MORE, limites, dados, pontuação, links
nem cliques. Mesmo molde de galaxy.py/perf.py: marcador próprio, apply() idempotente, cada
ponto de inserção é conferido (achado uma vez só) e o build para se não achar.

Aplicar: copiar para scripts/ e chamar no fim de scripts/build_site.py, logo antes de gravar:
    import bubble_skin
    s=bubble_skin.apply(s)
Reverter: apagar essas duas linhas e rodar o build de novo.
Ajustar: trocar os valores em PRESET (mesmo formato do JSON exportado pelo laboratório).
"""
import json

MARK = '/*nx-bskin*/'

# preset exportado do Bubble Lab (base C · Quiet Orbit, com Movimento "sutil")
PRESET = {
    "skin": "glass", "glass": 16, "depth": 38, "selGlow": 32, "bgDark": 96, "curve": 0,
    "lineInt": 58, "hlInt": 55, "motion": "subtle", "pulseSpeed": 1,
    "cWallet": "#3a52d0", "cToken": "#b9c2d3", "cLink": "#5b6a8c", "cHi": "#f2c75c", "cBg": "#020306",
    "rimHalo": 8, "spec": 34, "rim": 80, "sizeScale": 0.97, "strokeW": 0.8, "weightWidth": 15,
    "baseOpacity": 60, "maxPulses": 0, "pulseDelay": 1.5, "labels": "focus",
    "ringShow": True, "ringInner": "#6a7896", "ringOuter": "#56627e", "ringOpacity": 40,
    "ringWidth": 0.8, "ringGlow": 0,
}

# ajuste pedido pelo dono depois da escolha (07/12/2026): toda bolha de carteira mostra
# nome (endereço curto) e SCORE dentro dela, sempre visíveis, como no site atual
AJUSTES = {"walletText": True}

CSS = (MARK + '''
#g.gx .node .gx-hit{fill:transparent}
#g.gx .node .gx-rim{fill:none;stroke:var(--gx-rimc);stroke-width:var(--gx-rimw);stroke-opacity:var(--gx-rimo);vector-effect:non-scaling-stroke}
#g.gx .node.token .gx-rim{stroke:var(--gx-rimct)}
#g.gx .node .gx-spec{opacity:var(--gx-speco)}
#g.gx .node .gx-back{fill:none;stroke:var(--gx-backc);stroke-linecap:round;opacity:var(--gx-backo)}
#g.gx .node.token .gx-back{stroke:var(--gx-backct)}
#g.gx .node .gx-halo{display:none;opacity:var(--gx-haloo)}
#g.gx .node.gx-hb .gx-halo{display:inline}
#g.gx .node .gx-selhalo{display:none;opacity:var(--gx-selo)}
#g.gx .node.selw .gx-selhalo{display:inline}
#g.gx .node .gx-selring{display:none;fill:none;stroke:var(--gx-hi);stroke-width:1.7px;vector-effect:non-scaling-stroke}
#g.gx .node.selw .gx-selring{display:inline}
#g.gx .node .gx-ico{color:var(--gx-icw)}
#g.gx .node.token .gx-ico{color:var(--gx-ict)}
#g.gx .node.hl .gx-rim,#g.gx .node:hover .gx-rim{stroke-opacity:1;stroke:#eef2ff}
#g.gx .node.gx-trd .gx-body,#g.gx .node.gx-trd .gx-ico{opacity:.5}
#g.gx .node.gx-trd .gx-rim{stroke-dasharray:3 3;stroke-opacity:.6}
#g.gx .node.gx-trd .gx-spec{opacity:calc(var(--gx-speco) * .45)}
#g.gx.dim .node:not(.hl):not(.ctr)>.gx-in{opacity:var(--gx-dimo)}
#g.gx .node .nxd{display:none!important}
#g.gx .edge .base,#g.gx .edge.hl .base{stroke:var(--gx-link);stroke-opacity:var(--gx-edgeA);stroke-linecap:round}
#g.gx .edge .flow{display:none;animation:none}
#g.gx .edge.hl .flow,#g.gx .edge.se .flow{display:inline;stroke-dasharray:none;vector-effect:non-scaling-stroke}
#g.gx .edge.hl .flow{stroke:var(--gx-hlc);stroke-opacity:var(--gx-hlA);stroke-width:1.6px!important}
#g.gx .edge.se .flow{stroke:var(--gx-hi);stroke-opacity:var(--gx-seA);stroke-width:var(--gx-seW)!important}
#g.gx .edge.tr .base{stroke-dasharray:var(--gx-trdash)}
#g.gx.dim .edge:not(.hl):not(.se) .base{stroke-opacity:calc(var(--gx-edgeA) * var(--gx-dimeo))}
#g.gx .gx-rg{fill:none;vector-effect:non-scaling-stroke}
#g.gx .gx-rg.gl{stroke-linecap:round}
#g.gx .gx-lb{pointer-events:none}
#g.gx .gx-lb text{display:none;font:11px var(--f2);fill:#e8edff;text-anchor:middle;dominant-baseline:central;letter-spacing:.08em;paint-order:stroke;stroke:rgba(3,4,9,.86);stroke-width:3.2px;stroke-linejoin:round}
#g.gx .gx-lb text.on{display:inline}
#g.gx .gx-lb .gx-nxd{font-size:9px;fill:#a7b7ff;letter-spacing:.06em}
#g.gx .gx-pill{pointer-events:none}
#g.gx .gx-pill rect{fill:rgba(5,8,20,.86);stroke:var(--gx-hi);stroke-width:1px;vector-effect:non-scaling-stroke}
#g.gx .gx-pill line{stroke:var(--gx-hi);stroke-width:1px;vector-effect:non-scaling-stroke}
#g.gx .gx-pill text{font:12px var(--f2);fill:#fff;letter-spacing:.1em;text-anchor:middle;dominant-baseline:central}
#g.gx .elab rect{fill:rgba(6,9,20,.78);stroke:rgba(200,214,255,.22);stroke-width:.8}
#g.gx .elab.tr text{fill:#9aa5c2}
#g.gx .elab.sb rect{stroke:var(--gx-hi);stroke-width:1.2}
#g.gx .elab.sb text{fill:#fff}
''').replace('\n', '')

JS = (MARK + r'''var NXSK=__PRESET__,NXSS=NXSK.sizeScale||1,GXE=null,GXH=null,GXL={},GXT=0,GXR={rx:300,ry:195,trx:300,ty:195,a0:-2.45,ik:1,itk:1,io:0,ito:0,oo:0,oto:0,rev:-1e9};
var GXIW='<path d="M4.5 8.6h13.2a2.3 2.3 0 0 1 2.3 2.3v6.8a2.3 2.3 0 0 1-2.3 2.3H6.8a2.3 2.3 0 0 1-2.3-2.3z M4.5 8.6l10.6-3.5a1.4 1.4 0 0 1 1.9 1.3v2.2 M15.6 12.4H20v3.6h-4.4a1.8 1.8 0 0 1 0-3.6z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><circle cx="16.2" cy="14.2" r=".85" fill="currentColor"/>',
GXIT='<g fill="none" stroke="currentColor" stroke-width="1.45"><ellipse cx="12" cy="6.4" rx="6.6" ry="2.4"/><path d="M5.4 6.4v3c0 1.3 3 2.4 6.6 2.4s6.6-1.1 6.6-2.4v-3M5.4 9.6v3c0 1.3 3 2.4 6.6 2.4s6.6-1.1 6.6-2.4v-3M5.4 12.8v3c0 1.3 3 2.4 6.6 2.4s6.6-1.1 6.6-2.4v-3M5.4 16v1.6c0 1.3 3 2.4 6.6 2.4s6.6-1.1 6.6-2.4V16"/></g>';
function gxHex(h){h=h.replace("#","");return[0,2,4].map(i=>parseInt(h.slice(i,i+2),16))}
function gxMix(a,b,t){const A=gxHex(a),B=gxHex(b);return"#"+A.map((v,i)=>Math.max(0,Math.min(255,Math.round(v+(B[i]-v)*t))).toString(16).padStart(2,"0")).join("")}
function gxInit(){if(GXE)return GXE;const G=X("#g"),S=NXSK,g=S.glass/100,d=S.depth/100,cw=S.cWallet,ct=S.cToken,v=(k,x)=>G.style.setProperty(k,String(x)),f=x=>(+x).toFixed(3);
 G.classList.add("gx");
 v("--gx-link",S.cLink);v("--gx-edgeA",f(Math.max(0,Math.min(1,S.lineInt/100*1.6*S.baseOpacity/100))));v("--gx-hlc",gxMix(S.cLink,"#ffffff",.55));v("--gx-hlA",f(.35+.65*S.hlInt/100));v("--gx-hi",S.cHi);
 v("--gx-seA",f(S.hlInt/100*(.55+.45*S.selGlow/100)));v("--gx-seW",f(1.1+S.selGlow/100*1.1)+"px");
 v("--gx-rimc",gxMix(cw,"#ffffff",.5));v("--gx-rimct",gxMix(ct,"#ffffff",.45));v("--gx-rimw",f(.5+S.rim/100*1.5)+"px");v("--gx-rimo",f(.25+.7*S.rim/100));
 v("--gx-speco",f((.2+.8*S.spec/100)*(.55+.45*d)));v("--gx-backc",gxMix(cw,"#ffffff",.45));v("--gx-backct",gxMix(ct,"#ffffff",.5));v("--gx-backo",f(.06+.5*d));
 v("--gx-haloo",f(S.rimHalo/100*.85));v("--gx-selo",f(S.selGlow/100*.95));v("--gx-icw",gxMix(cw,"#b9c6ff",.45));v("--gx-ict",gxMix(ct,"#ffffff",.35));
 v("--gx-dimo",".42");v("--gx-dimeo",".45");v("--gx-trdash","4 5");
 const D=N("defs",{},G),rad=(id,at,st)=>{const r=N("radialGradient",Object.assign({id:id},at),D);st.forEach(s=>N("stop",{offset:s[0],"stop-color":s[1],"stop-opacity":s[2]==null?1:s[2]},r));return r};
 const fx=(50-12*d).toFixed(1)+"%",fy=(50-14*d).toFixed(1)+"%",co=.07+(1-g)*.6,cot=.06+(1-g)*.55;
 rad("gxgw",{cx:"50%",cy:"50%",r:"50%",fx:fx,fy:fy},[[0,gxMix(gxMix(cw,"#ffffff",.18*g),"#000000",(1-g)*.55),co],[.56,gxMix(cw,"#000000",.18),co+.08+.12*d*(1-g)],[.84,gxMix(cw,"#000000",.3+.2*d),.48+.32*d],[.95,gxMix(cw,"#ffffff",.3),.86],[1,gxMix(cw,"#ffffff",.55),.95]]);
 rad("gxgt",{cx:"50%",cy:"50%",r:"50%",fx:fx,fy:fy},[[0,gxMix(gxMix(ct,"#1a2240",.58),"#000000",(1-g)*.5),cot],[.56,gxMix(ct,"#26304c",.6),cot+.06+.1*d*(1-g)],[.84,gxMix(ct,"#000000",.45+.15*d),.42+.3*d],[.95,gxMix(ct,"#ffffff",.35),.9],[1,"#ffffff",.95]]);
 rad("gxhw",{},[[.66,cw,0],[.69,cw,.5],[1,cw,0]]);rad("gxht",{},[[.66,ct,0],[.69,ct,.32],[1,ct,0]]);rad("gxsel",{},[[.645,S.cHi,0],[.675,S.cHi,.6],[1,S.cHi,0]]);
 rad("gxspec",{},[[0,"#ffffff",.95],[.5,"#ffffff",.38],[1,"#ffffff",0]]);
 const sw=N("symbol",{id:"gxicw",viewBox:"0 0 24 24"},D);sw.innerHTML=GXIW;const st=N("symbol",{id:"gxict",viewBox:"0 0 24 24"},D);st.innerHTML=GXIT;
 const rg=document.createElementNS("http://www.w3.org/2000/svg","g");rg.setAttribute("class","gx-rings");G.insertBefore(rg,X("#edges"));
 const lb=document.createElementNS("http://www.w3.org/2000/svg","g");lb.setAttribute("class","gx-labels");G.insertBefore(lb,X("#elabs"));
 const pl=N("g",{class:"gx-pill",style:"display:none"},G);
 GXE={G:G,lab:lb,rings:{ig:N("ellipse",{class:"gx-rg gl"},rg),og:N("ellipse",{class:"gx-rg gl"},rg),i:N("ellipse",{class:"gx-rg"},rg),o:N("ellipse",{class:"gx-rg"},rg),arc:N("path",{class:"gx-rg"},rg),sw:N("path",{class:"gx-rg"},rg)},
  pill:{g:pl,line:N("line",{},pl),rect:N("rect",{height:22,rx:2},pl),text:N("text",{},pl)}};return GXE}
function nxSkinNode(k,d,r,a){gxInit();const tk=k==="t",inn=N("g",{class:"gx-in"},a);
 N("circle",{r:r*1.48,fill:"url(#"+(tk?"gxht":"gxhw")+")",class:"gx-halo","pointer-events":"none"},inn);N("circle",{r:r*1.5,fill:"url(#gxsel)",class:"gx-selhalo","pointer-events":"none"},inn);
 N("circle",{r:r,fill:"url(#"+(tk?"gxgt":"gxgw")+")",class:"gx-body"},inn);
 const rr=.84*r,C=2*Math.PI*rr;N("circle",{r:rr,class:"gx-back","stroke-width":(.075*r).toFixed(2),"stroke-dasharray":(C*.2).toFixed(1)+" "+C.toFixed(1),"stroke-dashoffset":(-C*.05).toFixed(1),"pointer-events":"none"},inn);
 const wt=!tk&&NXSK.walletText,is=r*(tk?.92:.98);wt||N("use",{href:"#"+(tk?"gxict":"gxicw"),x:-is/2,y:-is/2,width:is,height:is,class:"gx-ico","pointer-events":"none"},inn);
 N("ellipse",{cx:-.34*r,cy:-.42*r,rx:.38*r,ry:.21*r,transform:"rotate(-34 "+(-.34*r)+" "+(-.42*r)+")",fill:"url(#gxspec)",class:"gx-spec","pointer-events":"none"},inn);
 if(wt){const o=Math.max(ee.length>12?7:10,.29*r),l=5.4*o,h=1.25*o;N("text",{class:"addr",y:.14*-r,"font-size":o},inn).textContent=d.a;N("rect",{class:"scb",x:-l/2,y:.3*r-h/2+1,width:l,height:h},inn);N("text",{class:"sc",y:.3*r+1,"font-size":.9*o},inn).textContent="SCORE "+d.s.toFixed(1)}
 N("circle",{r:r,class:"gx-rim","pointer-events":"none"},inn);N("circle",{r:r+3.5,class:"gx-selring","pointer-events":"none"},inn);N("circle",{r:r+6,class:"gx-hit"},a);
 a.addEventListener("mouseenter",()=>{GXH=d.id});a.addEventListener("mouseleave",()=>{GXH===d.id&&(GXH=null)})}
function nxSkinLayout(e,t){if(!GXE)return;const det=!dt(e),sel=ut.sel,all=Object.values(je);
 all.forEach(o=>o.g.classList.remove("gx-trd","gx-hb"));
 if(det){const c=je[t],L=nxLim(e,t,c.d.e.length),xs=c.d.e.slice(0,L),l=xs.length;
  if(e==="wallet")xs.forEach(x=>{x.rc<1&&je[x.t]&&je[x.t].g.classList.add("gx-trd")});
  GXR.trx="wallet"===e?300:335;GXR.ty="wallet"===e?195:192;GXR.a0="wallet"===e?-2.45:-Math.PI/2;
  if(!l){GXR.ito=0;GXR.oto=0}else if(l<=12){GXR.itk=1;GXR.ito=1;GXR.oto=0}else{GXR.itk=.62;GXR.ito=1;GXR.oto===0&&(GXR.rev=performance.now());GXR.oto=1}
  Qe.forEach((q,i)=>{q.ring=nxRing(i,l)[1];const x=xs[i];q.g.classList.toggle("tr",!!(x&&x.rc<1&&e==="wallet"));
   if(e==="token"&&q.n.id===sel&&q.n.d.a){const tx=q.g.querySelector("text"),rc=q.g.querySelector("rect"),lab=NXSK.walletText?tx.textContent:q.n.d.a+" · "+tx.textContent,w=6.7*lab.length+14;tx.textContent=lab;rc.setAttribute("width",w);q.w=w;q.g.classList.add("sb")}})}
 else{GXR.ito=0;GXR.oto=0}
 Xe.forEach(x=>{if(!x.g)return;const on=x.top>0;x.g.classList.toggle("tr",x.e.rc<1);x.g.classList.toggle("se",det&&on&&!!sel&&sel!==t&&x.e.w===sel&&x.e.t===t);
  if(on){const ow=parseFloat(x.b.style.strokeWidth)||1;x.b.style.strokeWidth=(NXSK.strokeW*(1+(ow/1.5-1)*NXSK.weightWidth/100)).toFixed(2)}});
 const vis=all.filter(o=>o.to>0),big=vis.filter(o=>!(det&&o.id===t)).sort((a,b)=>b.ts*b.r-a.ts*a.r).slice(0,vis.length>24?0:5);
 big.forEach(o=>o.g.classList.add("gx-hb"));det&&je[t]&&je[t].g.classList.add("gx-hb")}
function gxLabEl(n){const g=N("g",{class:"gx-lb"},GXE.lab),t=N("text",{class:"gx-nid"},g);t.textContent=n.k==="w"?n.d.a:n.d.sym;const x=N("text",{class:"gx-nxd"},g);
 if(n.k==="w"){const es=n.d.e||[],sy=es.slice(0,2).map(e=>se[e.t]&&se[e.t].sym).filter(Boolean);x.textContent=(sy.join(" · ")||"—")+(es.length>2?"  +"+(es.length-2):"")}
 g.style.display="none";return GXL[n.id]={g:g,t:t,x:x,lo:""}}
function gxArc(k,a0,a1){let d="";for(let i=0;i<=14;i++){const a=a0+(a1-a0)*i/14;d+=(i?"L":"M")+(500+Math.cos(a)*GXR.rx*k).toFixed(1)+" "+(280+Math.sin(a)*GXR.ry*k).toFixed(1)}return d}
function nxSkinTick(T,draw,red){if(!GXE)return;const now=performance.now(),dm=Math.min(64,now-(GXT||now)),a=1-Math.exp(-dm/(red?16:110)),S=NXSK,R=GXR,E=GXE.rings;GXT=now;
 R.rx+=(R.trx-R.rx)*a;R.ry+=(R.ty-R.ry)*a;R.ik+=(R.itk-R.ik)*a;R.io+=(R.ito-R.io)*a;R.oo+=(R.oto-R.oo)*a;if(!draw)return;
 const on=S.ringShow,em=!red&&S.motion!=="off"?Math.exp(-(now-R.rev)/1100):0,base=S.ringOpacity/100,gl=S.ringGlow/100,
  set=(el,k,o,col,w)=>{if(!on||o<.01){el.style.display="none";return}el.style.display="";el.setAttribute("cx",500);el.setAttribute("cy",280);el.setAttribute("rx",(R.rx*k).toFixed(1));el.setAttribute("ry",(R.ry*k).toFixed(1));el.setAttribute("stroke",col);el.setAttribute("stroke-opacity",o.toFixed(3));el.setAttribute("stroke-width",w.toFixed(2)+"px")};
 set(E.i,R.ik,base*R.io,S.ringInner,S.ringWidth);set(E.o,1.13,base*R.oo*(.5+.5*em),S.ringOuter,S.ringWidth*(1+.6*em));
 set(E.ig,R.ik,gl*.22*R.io,S.ringInner,S.ringWidth*5);set(E.og,1.13,gl*.22*R.oo*(.5+.5*em),S.ringOuter,S.ringWidth*5);
 const dv=!dt(ut.view),sq=on&&dv?Qe.find(q=>q.n.id===ut.sel):null;
 if(sq&&sq.n.o>.05){E.arc.style.display="";E.arc.setAttribute("d",gxArc(sq.ring||1,sq.a-.2,sq.a+.2));E.arc.setAttribute("stroke",S.cHi);E.arc.setAttribute("stroke-opacity",(S.selGlow/100*.85*R.io).toFixed(2));E.arc.setAttribute("stroke-width",(S.ringWidth+.7).toFixed(2)+"px")}else E.arc.style.display="none";
 const u=(now-R.rev)/1400;if(on&&em>.02&&u<1&&R.oto>0){const an=R.a0+u*Math.PI*2;E.sw.style.display="";E.sw.setAttribute("d",gxArc(1.13,an-.45,an));E.sw.setAttribute("stroke",S.cHi);E.sw.setAttribute("stroke-opacity",((1-u)*.85*S.selGlow/100+.1).toFixed(2));E.sw.setAttribute("stroke-width",(S.ringWidth+1).toFixed(2)+"px")}else E.sw.style.display="none";
 const mode=S.labels,ctr=dv?ut.id:null,sel=ut.sel,zd=NXvb[2]<=560,top=new Set;
 if(mode==="main"){Qe.slice(0,5).forEach(q=>top.add(q.n.id));dv||Object.values(je).filter(o=>o.to>0).sort((a,b)=>b.d.s-a.d.s).slice(0,5).forEach(o=>top.add(o.id))}
 for(const n of Object.values(je)){const vis=n.o>=.05&&(n.to>0||n.o>.3);let v=GXL[n.id];
  if(!vis){v&&v.g.style.display!=="none"&&(v.g.style.display="none");continue}
  v||(v=gxLabEl(n));v.g.style.display==="none"&&(v.g.style.display="");
  const Rn=n.r*n.s*NXSS,sw=mode==="all"||zd||n.id===ctr||n.id===GXH||n.k==="w"&&n.id===sel||top.has(n.id);
  v.t.classList.toggle("on",sw&&!(n.k==="w"&&(NXSK.walletText||dv&&n.id===sel)));v.t.setAttribute("x",n.rx.toFixed(1));v.t.setAttribute("y",(n.ry+Rn+11).toFixed(1));
  if(n.k==="w"){v.x.classList.toggle("on",zd);v.x.setAttribute("x",n.rx.toFixed(1));v.x.setAttribute("y",(n.ry+Rn+24).toFixed(1))}
  const o=n.o.toFixed(2);o!==v.lo&&(v.g.style.opacity=o,v.lo=o)}
 const P=GXE.pill,sn=sel&&je[sel];
 if(!NXSK.walletText&&dv&&sn&&sn.o>.05&&sn.to>0&&sn.id===ut.id){const Rs=sn.r*sn.s*NXSS,tx=sn.d.a||"",w=tx.length*8.6+20,px=sn.rx+Rs*.62,py=sn.ry-Rs-30;P.g.style.display="";P.g.style.opacity=sn.o.toFixed(2);
  P.rect.setAttribute("x",px.toFixed(1));P.rect.setAttribute("y",(py-11).toFixed(1));P.rect.setAttribute("width",w.toFixed(1));P.text.setAttribute("x",(px+w/2).toFixed(1));P.text.setAttribute("y",py.toFixed(1));P.text.textContent=tx;
  P.line.setAttribute("x1",(sn.rx+Rs*.5).toFixed(1));P.line.setAttribute("y1",(sn.ry-Rs*.86).toFixed(1));P.line.setAttribute("x2",(px+10).toFixed(1));P.line.setAttribute("y2",(py+11).toFixed(1))}else P.g.style.display="none"}
''')


def _cut(html, start, end, new, limit=2500):
    """Troca o trecho que começa em `start` e termina em `end` (inclusive) por `new`."""
    if html.count(start) != 1 or html.count(end) != 1:
        raise SystemExit(f'bubble_skin: ponto de inserção não encontrado/ambíguo: {start[:60]} … {end[:40]}')
    i = html.index(start)
    j = html.index(end, i)
    if j - i > limit:
        raise SystemExit(f'bubble_skin: trecho maior que o esperado em {start[:60]}')
    return html[:i] + new + html[j + len(end):]


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'bubble_skin: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    js = JS.replace('__PRESET__', json.dumps(dict(PRESET, **AJUSTES), separators=(',', ':')))
    once('</style>', CSS + '</style>')
    once('function P(e,t,n=!0,a){', js + 'function P(e,t,n=!0,a){')
    # construtor das bolhas: só o miolo visual muda (o <g class="node ..."> e os dados ficam iguais)
    html = _cut(html, 'N("circle",{r:1.75*n,fill:"url(#gG)"', '.textContent="SCORE "+t.s.toFixed(1),', 'nxSkinNode("w",t,n,a),')
    html = _cut(html, 'N("circle",{r:1.8*n,fill:"url(#gG)"', '.textContent=t.sym,je[t.id]', 'nxSkinNode("t",t,n,a),je[t.id]')
    # depois do layout: marcações visuais (posição vendida, relação em destaque, anéis-guia, halos)
    once('ut.sel)})}let Ze=performance.now()', 'ut.sel)}),nxSkinLayout(e,t)}let Ze=performance.now()')
    # escala do preset (sizeScale) aplicada no desenho, nas pontas das linhas e nos rótulos ALLOC/WEIGHT
    once('scale(${e.s.toFixed(3)})', 'scale(${(e.s*NXSS).toFixed(3)})')
    once('d=n.r*n.s,u=s.r*s.s*1.02', 'd=n.r*n.s*NXSS,u=s.r*s.s*1.02*NXSS')
    once('l=t.r*t.s+12', 'l=t.r*t.s*NXSS+12')
    # a cada quadro: anéis-guia, rótulos de ID e etiqueta da seleção
    once('tt=o<.3&&!nt,requestAnimationFrame(e)})', 'nxSkinTick(t,i,j),tt=o<.3&&!nt,requestAnimationFrame(e)})')
    return html
