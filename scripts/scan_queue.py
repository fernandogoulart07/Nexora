"""FILA DO SCAN (Fase AG, 21/12/2026): análise real de um token ou de uma carteira colada no terminal da Mandy ou na caixinha
da Mandy da página. O endereço vai para /api/scan, entra numa fila (um por vez, por ordem de chegada, ~10 min cada), a Mandy diz
que está analisando e em que posição está, e o botão "VER NA FILA ›" abre a tela da fila (também por #fila).

Pedido do dono: "dentro do terminal onde vai colar o token… ela vai falar: o token está sendo analisado, a carteira está sendo
analisada, e vai mostrar… um redirecionamento que vai mostrar o token na fila… 10 minutos para análise. Se a pessoa mandou outro
token, ele vai para baixo da fila. A fila vai analisar token um por um."

22/12/2026, o dono: "existem 5 tvs, 1 sendo pesquisado em cada tv, mostrando várias fases do processo, e ao clicar na tv mostra
o token sendo investigado em tempo real": a fila roda até 5 análises ao mesmo tempo (uma por TV; SCAN_SLOTS=1 na Vercel volta
a um por vez) e cada análise tem a sua tela ao vivo, com as fases (openQ(id) em scan_queue.js).

Sem o armazenamento da fila na Vercel (Upstash Redis), /api/scan responde {enabled:false} e o terminal volta à busca antiga.
Tokens e carteiras que já estão no mapa continuam abrindo a ficha deles, como antes.
Chave 'scan_real' em features.py. Aplicado pelo build_site.py depois do mandy_backend.
"""

import re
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


def _outside(html: str, *ids: str) -> str:
    """The page without the scan modules' own blocks (they call each other: the queue script asks the TVs and the terminal
    module for help when they exist), to check that a new prefix is free in the rest of the site."""
    for i in ids:
        html = re.sub(r'<(script|style) id="' + i + r'">.*?</\1>', '', html, flags=re.S)
    return html


def apply_card(html: str) -> str:
    """O cartão do resultado (25/12/2026, chave 'cartao_scan'): a análise pronta de um token vira uma imagem de 1200 x 675, feita no
    navegador, com POSTAR NO X e SALVAR. O link do post é nexorapons.app/scan (vercel.json leva para a tela da fila)."""
    if re.search(r"\bnxcd|\bNXCD\b", _outside(html, "nxsc-js", "nxsc-css")):
        raise SystemExit("scan_queue: o prefixo nxcd / NXCD já existe na página")
    js = (HERE / "scan_card.js").read_text()
    if "</script>" in js:
        raise SystemExit("scan_queue: fonte do cartão com fechamento de tag")
    if html.count("</body>") != 1:
        raise SystemExit("scan_queue: ponto de inserção inválido: </body>")
    return html.replace("</body>", '<script id="nxcd-js">' + js + "</script></body>")


def apply_tvs(html: str) -> str:
    """FILA DO SCAN nas TVs laterais (21/12/2026, chave 'fila_tvs'): as 3 primeiras TVs mostram a fila ao vivo no computador; no
    celular e no tablet (sem TVs) uma faixa embaixo do rádio. Dados de /api/scan?tv=1 (cópia pequena e barata da fila)."""
    rest = _outside(html, "nxsc-js")
    if "NXTV" in rest or "nxtv" in rest:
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


def apply_term(html: str) -> str:
    """FILA DO SCAN dentro do terminal da Mandy (21/12/2026, chave 'fila_terminal'): cartão ao vivo da análise na resposta da
    Mandy, painel da fila no terminal e as falas de scripts/scan_lines.py (token ou carteira que já está no site, com os
    caminhos; ou que entra na fila). Sem gravação, a voz usa a frase curta já gravada (scan_lines.FALLBACK)."""
    import json
    import scan_lines

    rest = _outside(html, "nxsc-js", "nxtv-js")
    if "NXQT" in rest or "nxqt" in rest:
        raise SystemExit("scan_queue: o prefixo nxqt / NXQT já existe na página")
    if 'id="nxtv-js"' not in html:
        raise SystemExit("scan_queue: a fila no terminal precisa da fila nas TVs (chave fila_tvs)")

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f"scan_queue (terminal): ponto de inserção inválido: {old[:70]}")
        html = html.replace(old, new)

    for t in scan_lines.FALLBACK.values():   # the short recorded lines (mandy_voice.NXF) must still be in the site
        if json.dumps(t)[1:-1] not in html:
            raise SystemExit(f"scan_queue: a frase gravada de reserva sumiu do site: {t[:50]}")
    # The voice says only the recordable line (E.sayAs); the text shows the numbers after it.
    once('E.nextCtx=ctx;m(say)}', 'E.nextCtx=ctx;ctx&&ctx.sayAs&&(E.sayAs=ctx.sayAs);m(say)}')
    # A pasted token or wallet that is already on NEXORA: Mandy's line with the ways to go, then the summary.
    once('      show(profile + receipt, context);',
         '      const nxq = self.nxqtSite ? nxqtSite(query.kind, query.known) : null;\n'
         '      if (nxq && nxq.say) context.sayAs = nxq.say;\n'
         '      show((nxq && nxq.text ? nxq.text + " " : "") + profile + receipt, context);')
    # Under a token: the CARTEIRA DO DEV map is one of the ways to go (not in a comparison of two tokens).
    once('A.push({k:"t",id:t.id,l:"OPEN "+t.sym+" MAP ›"});',
         'A.push({k:"t",id:t.id,l:"OPEN "+t.sym+" MAP ›"});!c&&self.nxqtDevAct&&(x=>x&&A.push(x))(nxqtDevAct(t));')

    root = HERE.parent
    man = root / "data" / "voice_lines.json"
    voices = {}
    if man.exists():
        for lang, e in json.loads(man.read_text()).items():
            got = {k: p for k, p in (e.get("sq") or {}).items() if (root / p).exists()}
            if got:
                voices[lang] = got
    cfg = {
        "g": {g: [[x["en"], x["pt"], x.get("need", [])] for x in L] for g, L in scan_lines.LINES.items()},
        "v": voices, "fb": scan_lines.FALLBACK, "fo": scan_lines.FALLBACK_OF,
    }
    css = (HERE / "scan_term.css").read_text()
    js = (HERE / "scan_term.js").read_text()
    data = json.dumps(cfg, ensure_ascii=False, separators=(",", ":"))
    if "</script>" in js or "</style>" in css or "</" in data:
        raise SystemExit("scan_queue: fonte do terminal com fechamento de tag")
    for old, new in (("</head>", '<style id="nxqt-css">' + css + "</style></head>"),
                     ("</body>", '<script id="nxqt-js">window.NXQTC=' + data + ";" + js + "</script></body>")):
        if html.count(old) != 1:
            raise SystemExit(f"scan_queue: ponto de inserção inválido: {old}")
        html = html.replace(old, new)
    return html
