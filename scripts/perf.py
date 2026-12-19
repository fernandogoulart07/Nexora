"""Otimizações de desempenho (medidas em 01/12/2026; ver CLAUDE.md, Fase K).

1. Poeira de fundo (#dust, canvas de tela cheia por cima de tudo): no celular desenha 6 manchas em vez de 12
   e 50 partículas em vez de 90. Era o maior gasto de CPU com a página parada.
2. (o ritmo do gráfico e da poeira fica a cargo do limite geral de ~30 qps no celular, item 5)
3. Ligações wallet↔token criadas sob demanda (antes: 740 ligações × 3 elementos SVG montados no carregamento).
4. Seções abaixo do gráfico com content-visibility:auto (o navegador só desenha quando chegam perto da tela).
5. Celular/toque: todas as animações (requestAnimationFrame) agrupadas e limitadas a ~30 qps, com cancelamento
   correto. CPU com a página parada caiu ~41% no teste. Computador continua a 60 qps.
6. Página parada (19/12/2026): na visão geral (TOP WALLETS / TOP TOKENS), com as bolhas paradas, o balanço delas é de
   menos de um pixel por quadro; ele passa a ser desenhado a ~7,5 qps (antes 30; cada passo fica abaixo de um quinto de
   pixel). As TVs laterais desenham a 15 qps (7,5 no modo lite) nos mesmos quadros, então a página parada produz no
   máximo ~15 quadros por segundo, e o SVG das bolhas (a parte cara) só é redesenhado em metade deles. Qualquer
   movimento (troca de vista, mouse em cima, arrastar) volta para o ritmo cheio na hora. Nas galáxias de carteira e de
   token continua a 30 qps (as ligações têm o fluxo tracejado). `nxFr(chave, ms)` diz se o quadro abre uma janela nova
   de `ms` (todas as animações do mesmo quadro veem o mesmo relógio, `document.timeline`).
Aplicado pelo scripts/build_site.py. Idempotente.
"""
MARK = '/*nx-perf*/'

CSS = MARK + '#secs .sec{content-visibility:auto;contain-intrinsic-size:auto 680px}'

CAP = (MARK + r'''(()=>{try{if(!matchMedia("(max-width:860px),(pointer:coarse)").matches||matchMedia("(prefers-reduced-motion: reduce)").matches)return}catch(e){return}const raf=window.requestAnimationFrame.bind(window);let q=new Map,id=0,tm=null;const flush=ts=>{const c=q;q=new Map;c.forEach(f=>{try{f(ts)}catch(e){setTimeout(()=>{throw e})}})};window.requestAnimationFrame=cb=>{const i=++id;q.set(i,cb);tm||(tm=setTimeout(()=>{tm=null;raf(flush)},28));return i};window.cancelAnimationFrame=i=>{q.delete(i)}})();''')

JS = (MARK + r'''self.nxFr=function(k,ms){const t=document.timeline&&document.timeline.currentTime||performance.now(),b=Math.floor(t/ms);if(nxFr[k]===b)return 0;nxFr[k]=b;return 1};const NXM=matchMedia("(max-width:860px),(pointer:coarse)").matches;function nxEdge(x){if(x.g)return x;const n=N("g",{class:"edge"},x.P),a=N("line",{class:"base"},n),s=N("line",{class:"flow"},n);s.style.opacity=.12+.8*x.e.rc;a.style.opacity=.25+.6*x.e.rc;n.style.display="none";x.g=n;x.b=a;x.f=s;return x}let NXar=0,NXvis=null;function nxVisB(){const v=NXvb;if(v[2]>=999)return NXvis=null;if(!NXar){const g=X("#g");if(!g)return NXvis=null;NXar=g.clientWidth/(g.clientHeight||1)||1.7857;self.ResizeObserver&&new ResizeObserver(E=>{const r=E[0].contentRect;r.width&&r.height&&(NXar=r.width/r.height)}).observe(g)}let[x,y,w,h]=v;if(w/h<NXar){const W=h*NXar;x-=(W-w)/2;w=W}else{const H=w/NXar;y-=(H-h)/2;h=H}const m=Math.max(80,.25*w);return NXvis=[x-m,y-m,x+w+m,y+h+m]}function nxOffV(e){const b=NXvis;if(!b)return 0;const q=e.r*e.s;return e.rx+q<b[0]||e.rx-q>b[2]||e.ry+q<b[1]||e.ry-q>b[3]}''')


def apply(html: str) -> str:
    if MARK in html:
        return html
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'perf: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)
    once('</style>', CSS + '</style>')
    # 5. limite de ~30 qps nas animações do celular, instalado antes de qualquer animação começar
    once('<script>{const j=matchMedia(', '<script>{' + CAP + 'const j=matchMedia(')
    once('function P(e,t,n=!0,a){', JS + 'function P(e,t,n=!0,a){')
    # 1. poeira de fundo mais leve no celular
    once('c=d?5:r.length,u=d?40:l.length', 'c=d?5:NXM?6:r.length,u=d?40:NXM?50:l.length')
    # 2. gráfico parado: menos atualizações por segundo no celular
    # 3. ligações sob demanda
    once('ne.forEach(e=>{const n=N("g",{class:"edge"},t),a=N("line",{class:"base"},n),s=N("line",{class:"flow"},n);s.style.opacity=.12+.8*e.rc,a.style.opacity=.25+.6*e.rc,Xe.push({e:e,g:n,b:a,f:s,op:1,top:1,fd:1e3*(2.6-1.8*e.rc)})})',
         'ne.forEach(e=>{Xe.push({e:e,g:null,b:null,f:null,op:0,top:0,hid:1,fd:1e3*(2.6-1.8*e.rc),P:t})})')
    once('Xe.forEach(n=>{const a="wallet"===e?n.e.w===t:n.e.t===t;n.top=a?1:0,',
         'Xe.forEach(n=>{const a="wallet"===e?n.e.w===t:n.e.t===t;if(a)nxEdge(n);else if(!n.g)return void(n.top=0);n.top=a?1:0,')
    # 6. página parada: balanço da visão geral e TVs laterais no mesmo quadro, ~15 qps
    once('i=!(tt&&1&++at)', 'i=!(tt&&(s?!nxFr("g",132):1&++at)),nxvb=i&&tt&&s?nxVisB():NXvis=null')
    once('l%("lite"===Ie.tier?5:3)==0&&', 'nxFr("tv","lite"===Ie.tier?132:66)&&')
    # 7. visão geral parada e com zoom: bolha fora do quadro (com folga de 25% para os nomes) não é mexida.
    #    Menos atributos trocados por quadro = menos estilo/layout do SVG (celular: ~5.400 → ~2.100 mutações a cada 5 s).
    once('if(e.hid&&(e.g.style.display="",e.hid=0),!i)continue;e.g.setAttribute("transform"',
         'if(e.hid&&(e.g.style.display="",e.hid=0),!i||nxOffV(e))continue;e.g.setAttribute("transform"')
    return html
