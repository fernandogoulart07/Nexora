"""FILA DO SCAN (Fase AG, 21/12/2026): análise real de um token ou de uma carteira colada no terminal da Mandy ou na caixinha
da Mandy da página. O endereço vai para /api/scan, entra numa fila (um por vez, por ordem de chegada, ~10 min cada), a Mandy diz
que está analisando e em que posição está, e o botão "VER NA FILA ›" abre a tela da fila (também por #fila).

Pedido do dono: "dentro do terminal onde vai colar o token… ela vai falar: o token está sendo analisado, a carteira está sendo
analisada, e vai mostrar… um redirecionamento que vai mostrar o token na fila… 10 minutos para análise. Se a pessoa mandou outro
token, ele vai para baixo da fila. A fila vai analisar token um por um."

Sem o armazenamento da fila na Vercel (Upstash Redis), /api/scan responde {enabled:false} e o terminal volta à busca antiga.
Tokens e carteiras que já estão no mapa continuam abrindo a ficha deles, como antes.
Chave 'scan_real' em features.py. Aplicado pelo build_site.py depois do mandy_backend.
"""

from pathlib import Path

HERE = Path(__file__).parent


def apply(html: str) -> str:
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f"scan_queue: ponto de inserção inválido: {old[:70]}")
        html = html.replace(old, new)

    if "NXSC" in html or "nxsc" in html:
        raise SystemExit("scan_queue: o prefixo nxsc / NXSC já existe na página")
    # terminal.js (mandy_backend): an address that is not on the map goes to the queue; the old lookup is the fallback.
    once('  const task = nxMandySubmitLookup(query).catch(',
         '  if (!query.known && typeof nxScanLookup === "function" && nxScanLookup(query, show, () => { NXSC.skip = 1;'
         ' try { nxMandyLookup(question, show) } finally { NXSC.skip = 0 } })) return true;\n'
         '  const task = nxMandySubmitLookup(query).catch(')
    # The buttons under Mandy's answer ("VER NA FILA ›", DEX Screener / DeBank, Blockscout).
    once('case"lookup":return nxMandyLookupLinks(n.results);',
         'case"scan":return nxScanActs(n);case"lookup":return nxMandyLookupLinks(n.results);')
    # (the start of the loop exists with and without the key trade, which adds the x.bot and x.sq branches after it)
    once('A.forEach(x=>{let b;', 'A.forEach(x=>{let b;if(x.html){d.insertAdjacentHTML("beforeend",x.html);return}')
    # With the queue open, the terminal does not take the keys (Esc closes only the queue).
    if 'function nxOvl(){' not in html:
        # without the keys trade and fomo there is no nxOvl: create it and let the terminal's key handler ask it
        import features
        html = features.once_any(html, [('if(E.open&&!NXFM.on){', 'if(E.open&&!NXFM.on&&!nxOvl()){'),
                                        ('if(E.open){if(t.stopImmediatePropagation(),"Escape"===t.key)',
                                         'if(E.open&&!nxOvl()){if(t.stopImmediatePropagation(),"Escape"===t.key)')], 'scan_queue')
        once('function P(e,t,n=!0,a){', 'function nxOvl(){return!1}function P(e,t,n=!0,a){')
    once('function nxOvl(){', 'function nxOvl(){if(self.NXSC&&NXSC.open)return!0;')

    css = (HERE / "scan_queue.css").read_text()
    js = (HERE / "scan_queue.js").read_text()
    if "</script>" in js or "</style>" in css:
        raise SystemExit("scan_queue: fonte com fechamento de tag")
    once("</head>", '<style id="nxsc-css">' + css + "</style></head>")
    once("</body>", '<script id="nxsc-js">' + js + "</script></body>")
    return html


def apply_tvs(html: str) -> str:
    """FILA DO SCAN nas TVs laterais (21/12/2026, chave 'fila_tvs'): as 3 primeiras TVs mostram a fila ao vivo no computador; no
    celular e no tablet (sem TVs) uma faixa embaixo do rádio. Dados de /api/scan?tv=1 (cópia pequena e barata da fila)."""
    if "NXTV" in html or "nxtv" in html:
        raise SystemExit("scan_queue: o prefixo nxtv / NXTV já existe na página")
    if 'id="nxsc-js"' not in html:
        raise SystemExit("scan_queue: a fila nas TVs precisa da fila (chave scan_real)")
    css = (HERE / "scan_tvs.css").read_text()
    js = (HERE / "scan_tvs.js").read_text()
    if "</script>" in js or "</style>" in css:
        raise SystemExit("scan_queue: fonte das TVs com fechamento de tag")
    for old, new in (("</head>", '<style id="nxtv-css">' + css + "</style></head>"),
                     ("</body>", '<script id="nxtv-js">' + js + "</script></body>")):
        if html.count(old) != 1:
            raise SystemExit(f"scan_queue: ponto de inserção inválido: {old}")
        html = html.replace(old, new)
    return html
