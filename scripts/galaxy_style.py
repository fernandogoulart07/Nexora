"""Novo visual das bolhas da página inicial (carteiras e tokens), no estilo do mapa do terminal da Mandy (Fase D7).

Pedido do dono (10/12/2026): "atualizar a página inicial, onde tem o mapa de bolha das wallets e o mapa de bolha dos
tokens, para ficar com esse design mais moderno". O gráfico continua o mesmo (SVG, zoom, minimapa, anéis, SHOW MORE,
links com as tabelas e com a Mandy); muda só a aparência:
- palco escuro (espaço) com brilho azul no meio e poeira de estrelas fixa, sem a grade;
- esferas de vidro: azul = elite (score ≥ 90, como no terminal e no "ELITE WALLETS (≥90)"), prata = demais; tokens
  escuros com aro dourado; sem a textura em losangos e sem o reflexo branco;
- visão geral (pedido do dono, 10/12/2026: "todas as bolhas devem ter o nome, comece com um zoom maior; ao afastar
  some, dando pra ver só passando o mouse"): começa com zoom (~2× no computador, ~3× no celular) e TODA bolha tem nome
  (carteira: endereço + "#1 · 96.0"; token: símbolo) com tamanho fixo na tela. O nome vai dentro da esfera quando cabe;
  senão embaixo, em cima, dos lados ou nas diagonais, onde não cobrir outro nome nem outra bolha (nxLbPlace, refeito
  quando o zoom muda; mede a largura de todos os nomes antes de mover qualquer um, e o 1º arranjo espera o 1º quadro,
  para não obrigar o navegador a refazer o layout da página a cada nome). Ao afastar, os nomes somem e aparecem só passando o mouse (rótulo flutuante #nxhov) ou ao
  destacar na tabela. Enquanto o zoom é o automático, a roda e o dedo na vertical rolam a página; depois de arrastar ou
  dar zoom, movem o mapa. Telas de toque sem as setas na tela;
- palco escuro quase opaco (a luz quente do cenário não atravessa) e centro das vistas um pouco menor;
- ligações: dourada = segura hoje (≥ US$ 20) com pontos correndo até o centro, tracejada azul = só negociou; espessura
  limitada (antes chegava a uma faixa larga);
- dois anéis-guia tracejados girando em volta do centro nas vistas de carteira e de token;
- arcos em volta da carteira escolhida (substituem o contorno duplo e os cantos); os arcos e os anéis-guia só giram
  com o mouse sobre o gráfico: animação contínua faria o SVG inteiro ser redesenhado a cada quadro (+80 ms de CPU a
  cada 5 s com a página parada);
- rótulos das ligações (ALLOC / TRADED) sem caixa; dica do mouse no estilo do terminal;
- legenda nova (azul = elite, dourada = segura, tracejada = negociou).
Também tira 100 elementos SVG (textura e reflexo de cada carteira). "Reduzir movimento" para os giros.
Aplicado pelo scripts/build_site.py depois do perf (precisa do nxEdge) e do polish. Idempotente.
"""
MARK = '/*nx-gstyle*/'

DEFS_OLD = ('<radialGradient id="gW" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#cfd8ff"/><stop offset=".18" stop-color="#6f86ff"/>'
            '<stop offset=".55" stop-color="#1c2fb8"/><stop offset="1" stop-color="#050a2c"/></radialGradient><radialGradient id="gWs" cx="35%" cy="30%" r="75%">'
            '<stop offset="0" stop-color="#d7dbe6"/><stop offset=".25" stop-color="#7d8496"/><stop offset=".65" stop-color="#262a38"/><stop offset="1" stop-color="#07080e"/>'
            '</radialGradient><radialGradient id="gG"><stop offset=".45" stop-color="#3d5cff" stop-opacity=".55"/><stop offset="1" stop-color="#2445ff" stop-opacity="0"/>'
            '</radialGradient><radialGradient id="gT"><stop offset="0" stop-color="#14205e"/><stop offset=".8" stop-color="#050818"/><stop offset="1" stop-color="#1b2a8a"/>'
            '</radialGradient>')
# as mesmas cores das esferas do mapa do terminal (nxTMspr): luz em cima à esquerda, corpo e borda escura
DEFS_NEW = ('<radialGradient id="gW" cx="50%" cy="50%" r="50%" fx="32%" fy="30%"><stop offset="0" stop-color="#eef2ff"/><stop offset=".45" stop-color="#4f6dff"/>'
            '<stop offset="1" stop-color="#0f1868"/></radialGradient><radialGradient id="gWs" cx="50%" cy="50%" r="50%" fx="32%" fy="30%"><stop offset="0" stop-color="#ffffff"/>'
            '<stop offset=".45" stop-color="#9aa3bd"/><stop offset="1" stop-color="#1a1f33"/></radialGradient>'
            '<radialGradient id="gG"><stop offset="0" stop-color="#4f6dff" stop-opacity=".42"/><stop offset=".4" stop-color="#4f6dff" stop-opacity=".14"/>'
            '<stop offset="1" stop-color="#4f6dff" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="gGt"><stop offset="0" stop-color="#ffce96" stop-opacity=".42"/><stop offset=".4" stop-color="#ffce96" stop-opacity=".12"/>'
            '<stop offset="1" stop-color="#ffce96" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="gT" cx="50%" cy="50%" r="50%" fx="32%" fy="30%"><stop offset="0" stop-color="#fff0de" stop-opacity=".95"/><stop offset=".45" stop-color="#2b3160"/>'
            '<stop offset="1" stop-color="#0a0d22"/></radialGradient>')

CSS = (MARK +
       # palco: espaço escuro com brilho azul no centro e estrelas fixas (sem a grade)
       '.gwrap .fig{background:radial-gradient(ellipse 56% 60% at 50% 48%,rgba(46,70,200,.26),rgba(46,70,200,.07) 55%,rgba(46,70,200,0) 75%),rgba(4,6,17,.88)}'
       '.gwrap .fig::before{content:"";position:absolute;inset:0;pointer-events:none;opacity:.75;background-image:'
       'radial-gradient(1px 1px at 7% 18%,rgba(220,230,255,.7),transparent 70%),radial-gradient(1px 1px at 19% 71%,rgba(220,230,255,.5),transparent 70%),'
       'radial-gradient(1.2px 1.2px at 31% 12%,rgba(220,230,255,.6),transparent 70%),radial-gradient(1px 1px at 44% 88%,rgba(220,230,255,.45),transparent 70%),'
       'radial-gradient(1px 1px at 58% 9%,rgba(220,230,255,.55),transparent 70%),radial-gradient(1.3px 1.3px at 72% 79%,rgba(255,226,190,.55),transparent 70%),'
       'radial-gradient(1px 1px at 83% 26%,rgba(220,230,255,.6),transparent 70%),radial-gradient(1px 1px at 93% 62%,rgba(220,230,255,.5),transparent 70%),'
       'radial-gradient(1px 1px at 12% 44%,rgba(220,230,255,.35),transparent 70%),radial-gradient(1px 1px at 66% 47%,rgba(220,230,255,.3),transparent 70%),'
       'radial-gradient(1px 1px at 38% 33%,rgba(220,230,255,.3),transparent 70%),radial-gradient(1px 1px at 87% 91%,rgba(220,230,255,.4),transparent 70%)}'
       # esferas
       '#g .node .body{stroke:rgba(214,224,255,.22);stroke-width:.8;transform-box:fill-box;transform-origin:center;transition:stroke .25s,transform .25s}'
       '#g .node.hl .body,#g .node:hover .body{stroke:rgba(255,255,255,.85);stroke-width:1.3;transform:scale(1.08)}'
       '#g .node.token .ring1{stroke:rgba(255,214,166,.85);stroke-width:1.3}#g .node.token.hl .ring1,#g .node.token:hover .ring1{stroke:#ffe2bf}'
       '#g .node.token .spin circle{stroke:rgba(143,163,255,.55);stroke-width:1.3}#g .node.token.ctr .spin circle{stroke:rgba(255,216,172,.9);stroke-width:1.5}'
       '#g .node.token .spin+circle{stroke:rgba(143,163,255,.16)}'
       # rótulos
       '#g .node text{paint-order:stroke;stroke:rgba(3,5,16,.7);stroke-width:.16em;stroke-linejoin:round}'
       '#g .node .addr{font-weight:500;letter-spacing:.03em}#g .node .sc{font-family:var(--f2);font-weight:400;fill:#c9d4ff;letter-spacing:.06em}'
       '#g .node .sym{font-weight:500;letter-spacing:.04em}'
       '#g .node.wallet text{transition:opacity .25s}'
       '#g .node.token .sym{transition:opacity .25s}'
       '#g[data-v=wallets] .node.wallet>text,#g[data-v=tokens] .node.token>text{display:none}'
       # nome de cada bolha na visão geral: tamanho fixo na tela (escala = unidades por pixel / escala da bolha);
       # aparece com zoom (classe nxlbl) ou passando o mouse / destacando na tabela
       '#g .nxlb{pointer-events:none;visibility:hidden;opacity:0;transition:opacity .22s,visibility 0s linear .22s;'
       'transform:translate(var(--ex,0px),var(--ey,0px)) scale(calc(var(--k,1)*var(--i,1)))}'
       '#g[data-v=wallets].nxlbl .node.wallet .nxlb,#g[data-v=tokens].nxlbl .node.token .nxlb{visibility:visible;opacity:1;transition-delay:0s}'
       '#nxhov{pointer-events:none;visibility:hidden;opacity:0;transition:opacity .15s,visibility 0s linear .15s;'
       'transform:translate(var(--hx,0px),var(--hy,0px)) scale(var(--k,1))}#nxhov.on{visibility:visible;opacity:1;transition-delay:0s}'
       '#nxhov text{paint-order:stroke;stroke:rgba(3,5,16,.88);stroke-width:3px;stroke-linejoin:round}#nxhov .n1{fill:#fff}#nxhov.t .n1{fill:#ffe8cc}'
       '#g .nxlb text,#nxhov text{paint-order:stroke;stroke:rgba(3,5,16,.82);stroke-width:3px;stroke-linejoin:round}'
       '#g .nxlb .n1,#nxhov .n1{font:500 var(--lf,11px) var(--f1);fill:#eef2ff;letter-spacing:.05em}'
       '#g .nxlb .n2,#nxhov .n2{font:var(--lf2,8.5px) var(--f2);fill:rgba(170,186,230,.95);letter-spacing:.08em}'
       '#g .nxlb.in text{stroke:rgba(3,5,16,.9);stroke-width:3.4px}#g .nxlb.in .n2{fill:#dfe6ff}#g .node.token .nxlb .n1{fill:#f6e9da}#g .node:hover .nxlb .n1,#g .node.hl .nxlb .n1{fill:#fff}'
       '#elabs{pointer-events:none}.elab.ov .l1{font:500 16px var(--f1);fill:#eef2ff;letter-spacing:.05em}.elab.ov .l2{font:11px var(--f2);fill:rgba(170,186,230,.95);letter-spacing:.1em}'
       '.elab.ov.al .l2{fill:#ffd8ac}'
       '#g[data-v=wallet]:not(.nxdet) .node:not(.ctr):not(:hover) text,#g[data-v=token]:not(.nxdet) .node:not(.ctr):not(:hover) text{opacity:0}'
       '#g .node.wallet text{transition:opacity .25s}#g[data-v=wallet] .node.token .sym{transition:opacity .25s}'
       # carteira escolhida: arcos girando (no lugar do contorno duplo e dos cantos)
       '#g .node .sel path{display:none}'
       '#g .node .sel .a1{stroke:rgba(200,214,255,.85);stroke-width:1.4;stroke-dasharray:25 25 17.5 32.5;stroke-linecap:round;'
       'transform-box:fill-box;transform-origin:center}#g .node.selw .sel .a1{animation:nxgs 7.8s linear infinite paused}'
       # o giro só roda com o mouse sobre o gráfico (animação contínua faz o SVG inteiro ser redesenhado a cada quadro)
       # (só em aparelho com mouse: no celular o toque deixa o :hover preso e o giro não parava mais)
       '@media (hover:hover){.gwrap .fig:hover #g .node.selw .sel .a1,.gwrap .fig:hover #nxrg ellipse{animation-play-state:running}}'
       '#g .node .sel .a2{stroke:rgba(143,163,255,.28);stroke-width:.8}'
       '#g .node.token.ctr .glow{opacity:.55}'
       '@keyframes nxgs{to{transform:rotate(360deg)}}'
       # anéis-guia em volta do centro (vistas de carteira e de token)
       '#nxrg ellipse{fill:none;stroke:rgba(143,163,255,.16);stroke-width:1;stroke-dasharray:2 7;vector-effect:non-scaling-stroke;'
       'opacity:0;transition:opacity .6s}'
       '#nxrg ellipse.b{stroke:rgba(143,163,255,.1)}#g[data-v=wallet] #nxrg ellipse,#g[data-v=token] #nxrg ellipse{opacity:1;animation:nxgr 2.4s linear infinite paused}'
       '@keyframes nxgr{to{stroke-dashoffset:-18}}'
       # ligações: dourada = segura hoje, tracejada = só negociou
       '#g .edge .base{stroke:rgba(143,163,255,.75);stroke-dasharray:3 5}#g .edge.h .base{stroke:rgba(255,214,166,.95);stroke-dasharray:none}'
       '#g .edge.hl .base{stroke:#c9d4ff}#g .edge.h.hl .base{stroke:#ffe2bf}'
       '#g .edge .flow{display:none}#g .edge.h .flow{display:inline;stroke:#ffe8cc;stroke-dasharray:1.5 30;animation-duration:2.2s}'
       # rótulos das ligações sem caixa
       '.elab rect{fill:none;stroke:none}.elab text{font:12px var(--f2);fill:rgba(170,186,230,.92);letter-spacing:.1em;'
       'paint-order:stroke;stroke:rgba(3,5,16,.85);stroke-width:3px;stroke-linejoin:round}.elab.al text{fill:#ffd8ac}'
       # dica do mouse no estilo do terminal
       '#tip{background:rgba(6,9,24,.94);border:1px solid rgba(143,163,255,.35);border-radius:2px;box-shadow:0 10px 30px rgba(0,0,0,.55);'
       'font:10.5px/1.6 var(--f2);letter-spacing:.06em;padding:10px 13px;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}'
       '#tip h5{font:500 15px/1.2 var(--f1);margin-bottom:6px}#tip div{color:rgba(201,212,255,.82)}#tip em{color:rgba(255,216,172,.9);font-size:9.5px;margin-top:7px}'
       '@media (prefers-reduced-motion:reduce){#g .node.selw .sel .a1,#g #nxrg ellipse{animation:none}#g .nxlb,#nxhov{transition:none}}'
       # telas de toque: sem as setas (o mapa já abre com zoom e o quadro é pequeno; arrastar com o dedo move)
       '@media (pointer:coarse){#nxnav .pad{display:none}}'
       '.lite #g .node text{paint-order:normal;stroke:none}')

# ícones novos da legenda (mesmo tamanho dos antigos: 22×14)
ICONS = (',elite:\'<svg viewBox="0 0 22 14"><circle cx="7" cy="7" r="4.6" fill="#4f6dff"/><circle cx="16" cy="7" r="3.4" fill="#9aa3bd"/></svg>\''
         ',hold:\'<svg viewBox="0 0 22 14"><path d="M1 7h20" stroke="#ffd6a6" stroke-width="2"/></svg>\''
         ',trd:\'<svg viewBox="0 0 22 14"><path d="M1 7h20" stroke="#8fa3ff" stroke-width="1.4" stroke-dasharray="3 3"/></svg>\''
         ',arc:\'<svg viewBox="0 0 22 14"><circle cx="11" cy="7" r="3.2" fill="#4f6dff"/><path d="M5.2 4.2A6.4 6.4 0 0 1 13.9 1.3" fill="none" stroke="#e4eaff" stroke-width="1.2"/>'
         '<path d="M16.8 9.8A6.4 6.4 0 0 1 9.4 13.2" fill="none" stroke="#e4eaff" stroke-width="1.2"/></svg>\'')

JS = (MARK + r'''var NXfw=0,NXlu=0,NXlp=0,NXlt=0;var NXlf=0;function nxLbGo(){NXlf?nxLbPlace():(NXlf=1,requestAnimationFrame(()=>setTimeout(nxLbPlace,0)))}function nxLbF(){return NXfw&&NXfw<520?9.5:11}function nxIV(v){if(v!=="wallets"&&v!=="tokens")return[0,0,1000,560];const g=X("#g"),w0=g&&(g.clientWidth||g.getBoundingClientRect().width);w0&&(NXfw=w0);const fw=NXfw||707,f=nxLbF(),p=(v==="wallets"?.13:.122)*f*(fw<520?.9:1),z=Math.min(5,Math.max(1.3,p*1e3/fw)),w=1e3/z,h=.56*w;return[500-w/2,280-h/2,w,h]}function nxLbZ(g){if(!NXfw)NXfw=g.clientWidth||g.getBoundingClientRect().width||707;const U=NXvb[2]/NXfw;if(U!==NXlu){NXlu=U;g.style.setProperty("--k",U.toFixed(4))}const on=1/U>=.1*nxLbF();if(on!==g.classList.contains("nxlbl")){g.classList.toggle("nxlbl",on);const hl=g.querySelector(".node.hl");nxHov(hl&&!on?hl.dataset.id:null)}if(!(Math.abs(NXlp*U-1)<=.05)){clearTimeout(NXlt);NXlt=setTimeout(nxLbPlace,90)}}function nxLbPlace(){const g=X("#g"),v=ut.view;if(!g||v!=="wallets"&&v!=="tokens")return;const P=(NXfw||707)/NXvb[2],f=nxLbF(),f2=+(.78*f).toFixed(2),on=P>=.1*f,gp=3,L=v==="wallets"?ee:te.slice(0,100),C=[],B=[];NXlp=P;g.style.setProperty("--lf",f+"px");g.style.setProperty("--lf2",f2+"px");L.forEach((d,j)=>{const n=je[d.id],p=_e[d.id];if(!n||!p)return;if(!n.lb){const o=N("g",{class:"nxlb","aria-hidden":"true"},n.g),a=N("text",{class:"n1"},o);a.textContent=n.k==="w"?d.a:d.sym;let b=null;n.k==="w"&&(b=N("text",{class:"n2"},o),b.textContent="#"+(j+1)+" · "+d.s.toFixed(1));n.lb={o:o,a:a,b:b,s:"",w1:0,w2:0}}n.lb.o.style.setProperty("--i",(1/n.ts).toFixed(4));C.push([p[0]*P,p[1]*P,n.r*n.ts*P,n])});C.forEach(c=>{const lb=c[3].lb;if(!lb.w1){try{lb.w1=lb.a.getComputedTextLength()/f;lb.w2=lb.b?lb.b.getComputedTextLength()/f2:0}catch(x){}lb.w1||(lb.w1=.56*lb.a.textContent.length,lb.w2=lb.b?.68*lb.b.textContent.length:0)}});C.forEach((c,i)=>{const n=c[3],lb=n.lb;const l2=lb.b?1:0,w=Math.max(lb.w1*f,lb.w2*f2)+4,h=1.15*f+(l2?1.3*f2:0),r=c[2];let s="t";if(on){const d=.71*r,K=[["b",c[0]-w/2,c[1]+r+gp],["t",c[0]-w/2,c[1]-r-gp-h],["r",c[0]+r+gp,c[1]-h/2],["l",c[0]-r-gp-w,c[1]-h/2],["br",c[0]+d+gp,c[1]+d],["bl",c[0]-d-gp-w,c[1]+d],["tr",c[0]+d+gp,c[1]-d-h],["tl",c[0]-d-gp-w,c[1]-d-h]];1.84*r>=w&&1.5*r>=h&&K.unshift(["c",c[0]-w/2,c[1]-h/2]);let best=1e9,bb=null;for(const[k,x,y]of K){const q=[x,y,x+w,y+h];let sc=v==="tokens"&&(q[0]<NXvb[0]*P||q[2]>(NXvb[0]+NXvb[2])*P)?1:0;for(const z of B)q[0]<z[2]&&q[2]>z[0]&&q[1]<z[3]&&q[3]>z[1]&&sc++;for(let m=0;m<C.length;m++){if(m===i||k==="c")continue;const e=C[m],rr=e[2]*(e[3].k==="t"?.9:1)+2,nx=Math.min(Math.max(e[0],q[0]),q[2]),ny=Math.min(Math.max(e[1],q[1]),q[3]);(nx-e[0])**2+(ny-e[1])**2<rr*rr&&sc++}if(sc<best){best=sc;s=k;bb=q}if(!sc)break}B.push(bb)}if(lb.s!==s+f){lb.s=s+f;const R=n.r,D=.71*R,X1=s[1]||s,ty=s==="b"?gp:s==="t"?-gp-h:s==="br"||s==="bl"?0:s==="tr"||s==="tl"?-h:-h/2,tx=X1==="r"?gp:X1==="l"?-gp:0,an=X1==="r"?"start":X1==="l"?"end":"middle";lb.o.classList.toggle("in",s==="c");lb.o.style.setProperty("--ex",(s==="r"?R:s==="l"?-R:s==="br"||s==="tr"?D:s==="bl"||s==="tl"?-D:0).toFixed(2)+"px");lb.o.style.setProperty("--ey",(s==="b"?R:s==="t"?-R:s==="br"||s==="bl"?D:s==="tr"||s==="tl"?-D:0).toFixed(2)+"px");[[lb.a,ty+.9*f],[lb.b,ty+1.12*f+.98*f2]].forEach(([t,y])=>{t&&(t.setAttribute("x",tx),t.setAttribute("y",y.toFixed(1)),t.setAttribute("text-anchor",an),t.style.textAnchor=an)})}})}function nxHov(id){const g=X("#g");if(!g)return;let h=document.getElementById("nxhov");if(!h){h=N("g",{id:"nxhov","aria-hidden":"true"},g);N("text",{class:"n1","text-anchor":"middle"},h);N("text",{class:"n2","text-anchor":"middle"},h)}const n=id&&je[id],v=ut.view;if(!n||!n.lb||v!=="wallets"&&v!=="tokens"||g.classList.contains("nxlbl"))return void h.classList.remove("on");g.appendChild(h);const f=nxLbF(),f2=.78*f,T=h.children,two=!!n.lb.b,hh=1.15*f+(two?1.3*f2:0),ty=-3-hh;T[0].textContent=n.lb.a.textContent;T[1].textContent=two?n.lb.b.textContent:"";T[0].setAttribute("y",(ty+.9*f).toFixed(1));T[1].setAttribute("y",(ty+1.12*f+.98*f2).toFixed(1));h.style.setProperty("--hx",n.x.toFixed(1)+"px");h.style.setProperty("--hy",(n.y-n.r*n.ts*1.08).toFixed(1)+"px");h.classList.toggle("t",n.k==="t");h.classList.add("on")}(function nxLbRO(){const g=X("#g");if(!g)return void setTimeout(nxLbRO,400);typeof ResizeObserver!=="undefined"&&new ResizeObserver(E=>{const w=E[0].contentRect.width;w&&Math.abs(w-NXfw)>.5&&(NXfw=w,nxLbZ(g))}).observe(g);document.fonts&&document.fonts.ready.then(()=>{Object.values(je).forEach(n=>{n.lb&&(n.lb.w1=0,n.lb.s="")});NXlp=0;nxLbPlace()})})();function nxGR(v){const g=document.getElementById("nxrg");if(!g)return;const R="wallet"===v?[300,195]:[335,192],E=g.children;E[0].setAttribute("rx",R[0]);E[0].setAttribute("ry",R[1]);E[1].setAttribute("rx",(R[0]*.62).toFixed(1));E[1].setAttribute("ry",(R[1]*.62).toFixed(1))}''')


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'galaxy_style: ponto de inserção não encontrado/ambíguo: {old[:80]}')
        html = html.replace(old, new)

    once('</style>', CSS + '</style>')
    once(DEFS_OLD, DEFS_NEW)
    # anéis-guia atrás das ligações
    once('<g id="edges"></g>', '<g id="nxrg" aria-hidden="true"><ellipse cx="500" cy="280" rx="300" ry="195"/>'
                               '<ellipse class="b" cx="500" cy="280" rx="186" ry="121"/></g><g id="edges"></g>')
    # carteiras: classe das 12 primeiras, azul só para elite (≥ 90), sem textura e sem reflexo, arcos na escolhida, rótulo sem caixa
    once('ee.forEach(t=>{const n=fe(t),a=N("g",{class:"node wallet","data-id":t.id,tabindex:-1},e);',
         'ee.forEach((t,nxk)=>{const n=fe(t),a=N("g",{class:"node wallet"+(nxk<12?" nxtop":""),"data-id":t.id,tabindex:-1},e);')
    once('N("circle",{r:n,fill:t.s>=85?"url(#gW)":"url(#gWs)",class:"body"},a),N("circle",{r:n,fill:"url(#facet)","pointer-events":"none"},a),'
         'N("ellipse",{cx:.3*-n,cy:.42*-n,rx:.36*n,ry:.16*n,fill:"#fff",opacity:.18,"pointer-events":"none"},a);',
         'N("circle",{r:n,fill:t.s>=90?"url(#gW)":"url(#gWs)",class:"body"},a);')
    once('N("circle",{r:n+5,fill:"none",stroke:"#fff","stroke-width":1.6},s),N("circle",{r:n+10,fill:"none",stroke:"#8fa3ff","stroke-width":1.2},s);',
         'N("circle",{r:n+6,fill:"none",class:"a1",pathLength:100},s),N("circle",{r:n+11,fill:"none",class:"a2"},s);')
    once('N("rect",{class:"scb",x:-l/2,y:.3*n-r/2+1,width:l,height:r},a),N("text",{class:"sc",y:.3*n+1,"font-size":.9*o},a).textContent="SCORE "+t.s.toFixed(1)',
         'N("text",{class:"sc",y:.3*n+1,"font-size":.9*o},a).textContent="#"+(nxk+1)+" · "+t.s.toFixed(1)')
    # tokens: brilho quente
    once('N("circle",{r:1.8*n,fill:"url(#gG)",opacity:(t.c**2*.9).toFixed(2),class:"glow"},a)',
         'N("circle",{r:1.8*n,fill:"url(#gGt)",opacity:(t.c**2*.9).toFixed(2),class:"glow"},a)')
    # ligações: classe "h" = segura hoje (o mesmo corte do mapa do terminal) e espessura limitada
    once('function nxEdge(x){if(x.g)return x;const n=N("g",{class:"edge"},x.P)',
         'function nxEdge(x){if(x.g)return x;const n=N("g",{class:"edge"+(x.e.rc>.5?" h":"")},x.P)')
    once('n.b.style.strokeWidth=a?("wallet"===e?1.5+.24*n.e.al:1.2+.36*n.e.tw).toFixed(2):1',
         'n.b.style.strokeWidth=a?("wallet"===e?1.2+Math.min(3.4,.06*n.e.al):1.2+Math.min(3.4,.09*n.e.tw)).toFixed(2):1')
    # rótulos das ligações: dourado quando é fatia (ALLOC x%)
    once('const o=N("g",{class:"elab"},X("#elabs")),u=6.7*e.lab.length+14;N("rect",{x:0,y:-10,width:u,height:20},o),N("text",{x:7,y:0},o).textContent=e.lab,',
         'const nxl=e.n.k==="t"?e.n.d.sym:e.n.d.a,o=N("g",{class:"elab ov"+(/TRADED| 0\\.0%/.test(e.lab)?"":" al")},X("#elabs")),u=Math.max(8.4*nxl.length,6.6*e.lab.length)+14;'
         'N("text",{x:7,y:-3,class:"l1"},o).textContent=nxl,N("text",{x:7,y:12,class:"l2"},o).textContent=e.lab,')
    # vista atual no #g (para os anéis-guia e os rótulos) + posição dos anéis
    once('function R(){const e=ut.view,t=ut.id,n=500,a=280;',
         'function R(){const e=ut.view,t=ut.id,n=500,a=280;X("#g").setAttribute("data-v",e),nxGR(e);')
    once('function H(){', JS + 'function H(){')
    # visão geral: rótulos por fora nas principais (4 carteiras, 6 tokens), como no mapa do terminal
    # o 1º arranjo dos nomes espera o 1º quadro: medir texto antes dele obrigava o navegador a montar a página inteira,
    # inclusive as seções com content-visibility:auto fora da tela (−450 ms de layout no celular simulado, 19/12/2026)
    once('Xe.forEach(e=>{e.top=0})}else{const i=je[t];', 'Xe.forEach(e=>{e.top=0}),nxLbGo()}else{const i=je[t];')
    # visão geral começa com zoom (os nomes aparecem); ao afastar, os nomes só aparecem passando o mouse.
    # Enquanto o zoom é o automático (NXusr=0), a roda e o dedo na vertical continuam rolando a página.
    once('let NXanim=0,NXhint=-1e9', 'let NXusr=0,NXanim=0,NXhint=-1e9')
    once('g.style.touchAction=z?"none":"pan-y";', 'g.style.touchAction=z&&NXusr?"none":"pan-y";')
    once('NXvb[2]<=560&&nxDet();nxNav(z);if(z&&!NXwas)nxGHint("move");NXwas=z}',
         'NXvb[2]<=560&&nxDet();nxNav(z);if(z&&!NXwas&&NXusr)nxGHint("move");NXwas=z;nxLbZ(g)}')
    once('function nxGo(v,ms){cancelAnimationFrame(NXanim);', 'function nxGo(v,ms){NXusr=1;cancelAnimationFrame(NXanim);')
    once('function nxZoom(f,cx,cy,an){if(!X("#g"))return;', 'function nxZoom(f,cx,cy,an){if(!X("#g"))return;NXusr=1;')
    once('if(m>4){NXmoved=m;', 'if(m>4){NXmoved=m;NXusr=1;')
    once('if(NXvb[2]>=999)return void nxGHint("zoom");', 'if(NXvb[2]>=999||!NXusr)return void nxGHint(NXvb[2]>=999?"zoom":"auto");')
    once('h.textContent=t==="zoom"?"CTRL / ⌘ + SCROLL · DOUBLE-CLICK · + TO ZOOM":',
         'h.textContent=t==="zoom"?"CTRL / ⌘ + SCROLL · DOUBLE-CLICK · + TO ZOOM":t==="auto"?(tc?"DRAG TO MOVE · PINCH TO ZOOM":"DRAG TO MOVE · CTRL / ⌘ + SCROLL TO ZOOM"):')
    once('if(key!==NXkey){NXkey=key;cancelAnimationFrame(NXanim);NXvb=[0,0,1000,560];nxSetVB()}',
         'if(key!==NXkey){NXkey=key;cancelAnimationFrame(NXanim);NXvb=nxIV(v);NXusr=0;nxSetVB()}')
    # sem zoom: o nome da bolha com o mouse (ou destacada na tabela) aparece num rótulo por cima de tudo
    once('function C(e){const t=X("#g");', 'function C(e){nxHov(e);const t=X("#g");')
    # centro um pouco menor (mais perto do mapa do terminal)
    once('i.ts=("wallet"===e?86:74)/i.r', 'i.ts=("wallet"===e?70:62)/i.r')
    # anel das vistas de detalhe: esferas menores, como no terminal (o tamanho continua proporcional à fatia / ao score)
    once('sz:e.rc<1?24:30+.55*e.al', 'sz:e.rc<1?15:20+.42*e.al')
    once('sz:34+1.6*(ae[e.w].s-74)', 'sz:Math.max(13,14+.9*(ae[e.w].s-60))')
    # legenda
    once(',sel:\'<svg viewBox="0 0 22 14"><circle cx="11" cy="7" r="3.5" fill="#4f6dff"/><circle cx="11" cy="7" r="5" fill="none" stroke="#fff"/>'
         '<circle cx="11" cy="7" r="6.6" fill="none" stroke="#8fa3ff"/></svg>\'}',
         ',sel:\'<svg viewBox="0 0 22 14"><circle cx="11" cy="7" r="3.5" fill="#4f6dff"/><circle cx="11" cy="7" r="5" fill="none" stroke="#fff"/>'
         '<circle cx="11" cy="7" r="6.6" fill="none" stroke="#8fa3ff"/></svg>\'' + ICONS + '}')
    once('[["size","SIZE = NEXORA SCORE"],["glow","GLOW = CONFIDENCE"],["sel","DOUBLE OUTLINE = LAST SELECTED"]]',
         '[["size","SIZE = NEXORA SCORE"],["elite","BLUE = ELITE (≥90) · SILVER = TOP 50"],["arc","SPINNING ARCS = LAST SELECTED"]]')
    once('[["size","SIZE = WEIGHTED SCORE"],["glow","GLOW = CONFIDENCE"],["line","LINE = CONNECTION STRENGTH"],["ring","DOUBLE RING = TOKEN"]]',
         '[["size","SIZE = WEIGHTED SCORE"],["hold","GOLD LINE = HOLDING ≥ $20"],["trd","DASHED = TRADED"],["ring","RINGED SPHERE = TOKEN"]]')
    return html
