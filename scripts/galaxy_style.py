"""Novo visual das bolhas da página inicial (carteiras e tokens), no estilo do mapa do terminal da Mandy (Fase D7).

Pedido do dono (10/12/2026): "atualizar a página inicial, onde tem o mapa de bolha das wallets e o mapa de bolha dos
tokens, para ficar com esse design mais moderno". O gráfico continua o mesmo (SVG, zoom, minimapa, anéis, SHOW MORE,
links com as tabelas e com a Mandy); muda só a aparência:
- palco escuro (espaço) com brilho azul no meio e poeira de estrelas fixa, sem a grade;
- esferas de vidro: azul = elite (score ≥ 90, como no terminal e no "ELITE WALLETS (≥90)"), prata = demais; tokens
  escuros com aro dourado; sem a textura em losangos e sem o reflexo branco;
- rótulo das carteiras sem caixa ("#1 · 96.0"); na visão geral os rótulos de dentro das esferas somem (aparecem ao
  passar o mouse ou com zoom) e as 4 primeiras carteiras / 6 primeiros tokens ganham rótulo por fora, como no terminal;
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
       '#g[data-v=wallets]:not(.nxdet) .node.wallet:not(.hl):not(:hover) text,#g[data-v=tokens]:not(.nxdet) .node.token:not(.hl):not(:hover) .sym{opacity:0}'
       '#elabs{pointer-events:none}.elab.ov .l1{font:500 16px var(--f1);fill:#eef2ff;letter-spacing:.05em}.elab.ov .l2{font:11px var(--f2);fill:rgba(170,186,230,.95);letter-spacing:.1em}'
       '#g[data-v=wallets].nxdet .elab.ov,#g[data-v=tokens].nxdet .elab.ov{display:none}.elab.ov.al .l2{fill:#ffd8ac}'
       '#g[data-v=wallet]:not(.nxdet) .node:not(.ctr):not(:hover) text,#g[data-v=token]:not(.nxdet) .node:not(.ctr):not(:hover) text{opacity:0}'
       '#g .node.wallet text{transition:opacity .25s}#g[data-v=wallet] .node.token .sym{transition:opacity .25s}'
       # carteira escolhida: arcos girando (no lugar do contorno duplo e dos cantos)
       '#g .node .sel path{display:none}'
       '#g .node .sel .a1{stroke:rgba(200,214,255,.85);stroke-width:1.4;stroke-dasharray:25 25 17.5 32.5;stroke-linecap:round;'
       'transform-box:fill-box;transform-origin:center}#g .node.selw .sel .a1{animation:nxgs 7.8s linear infinite paused}'
       # o giro só roda com o mouse sobre o gráfico (animação contínua faz o SVG inteiro ser redesenhado a cada quadro)
       '.gwrap .fig:hover #g .node.selw .sel .a1,.gwrap .fig:hover #nxrg ellipse{animation-play-state:running}'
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
       '@media (prefers-reduced-motion:reduce){#g .node.selw .sel .a1,#g #nxrg ellipse{animation:none}}'
       '.lite #g .node text{paint-order:normal;stroke:none}')

# ícones novos da legenda (mesmo tamanho dos antigos: 22×14)
ICONS = (',elite:\'<svg viewBox="0 0 22 14"><circle cx="7" cy="7" r="4.6" fill="#4f6dff"/><circle cx="16" cy="7" r="3.4" fill="#9aa3bd"/></svg>\''
         ',hold:\'<svg viewBox="0 0 22 14"><path d="M1 7h20" stroke="#ffd6a6" stroke-width="2"/></svg>\''
         ',trd:\'<svg viewBox="0 0 22 14"><path d="M1 7h20" stroke="#8fa3ff" stroke-width="1.4" stroke-dasharray="3 3"/></svg>\''
         ',arc:\'<svg viewBox="0 0 22 14"><circle cx="11" cy="7" r="3.2" fill="#4f6dff"/><path d="M5.2 4.2A6.4 6.4 0 0 1 13.9 1.3" fill="none" stroke="#e4eaff" stroke-width="1.2"/>'
         '<path d="M16.8 9.8A6.4 6.4 0 0 1 9.4 13.2" fill="none" stroke="#e4eaff" stroke-width="1.2"/></svg>\'')

JS = (MARK + r'''function nxOvLab(k){const L=k==="w"?ee.slice(0,8):te.slice(0,10),B=[];let c=0;L.forEach((d,j)=>{const nd=je[d.id],p=_e[d.id];if(!nd||!p||c>=(k==="w"?4:5))return;const a=Math.atan2(p[1]-280,p[0]-500),ca=Math.cos(a),sa=Math.sin(a),rv=nd.r*nd.ts+12,l1=k==="w"?d.a:d.sym,l2=k==="w"?"#"+(j+1)+" · "+d.s.toFixed(1):d.s.toFixed(1)+" · "+d.sig,w=Math.max(8.4*l1.length,6.6*l2.length)+14;let x=p[0]+ca*rv,y=p[1]+sa*rv*.9;ca<-.2?x-=w:Math.abs(ca)<=.2&&(x-=w/2);const bb=[x,y-16,x+w,y+20];if(B.some(q=>bb[0]<q[2]&&bb[2]>q[0]&&bb[1]<q[3]&&bb[3]>q[1]))return;B.push(bb);c++;const o=N("g",{class:"elab ov"},X("#elabs"));N("text",{x:7,y:-3,class:"l1"},o).textContent=l1;N("text",{x:7,y:12,class:"l2"},o).textContent=l2;o.style.opacity=0;Qe.push({g:o,n:nd,a:a,w:w,o:0})})}function nxGR(v){const g=document.getElementById("nxrg");if(!g)return;const R="wallet"===v?[300,195]:[335,192],E=g.children;E[0].setAttribute("rx",R[0]);E[0].setAttribute("ry",R[1]);E[1].setAttribute("rx",(R[0]*.62).toFixed(1));E[1].setAttribute("ry",(R[1]*.62).toFixed(1))}''')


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
    once('Xe.forEach(e=>{e.top=0})}else{const i=je[t];', 'Xe.forEach(e=>{e.top=0}),nxOvLab(t)}else{const i=je[t];')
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
