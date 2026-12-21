"""FILA DO SCAN (Fase AG, 21/12/2026): análise real de um token ou de uma carteira colada no terminal da Mandy ou na caixinha
da Mandy da página. O endereço vai para /api/scan, entra numa fila (um por vez, por ordem de chegada, ~10 min cada), a Mandy diz
que está analisando e em que posição está, e o botão "VER NA FILA ›" abre a tela da fila (também por #fila).

Pedido do dono: "dentro do terminal onde vai colar o token… ela vai falar: o token está sendo analisado, a carteira está sendo
analisada, e vai mostrar… um redirecionamento que vai mostrar o token na fila… 10 minutos para análise. Se a pessoa mandou outro
token, ele vai para baixo da fila. A fila vai analisar token um por um."

Sem o armazenamento da fila na Vercel (Upstash Redis), /api/scan responde {enabled:false} e o terminal volta à busca antiga.
Tokens e carteiras que já estão no mapa continuam abrindo a ficha deles, como antes.
Chave 'scan_real' em features.py. Aplicado pelo build_site.py depois do mandy_backend.

MANDY AO VIVO (pedido do dono, 21/12/2026: "quando a pessoa clique no token que está sendo escaneado, abra uma aba
petitinha com a Mandy analisando o token, informações aparecendo na tela… e se possível ela falar também"): tocar no token
que está sendo analisado (ou na sua análise na fila, ou em ▶ VER AO VIVO na resposta do terminal) abre um painel pequeno
(scripts/scan_live.js) em que a Mandy narra o que já foi lido on-chain, linha por linha, com os alertas em vermelho, e fala
nos momentos-chave com falas JÁ gravadas (LV_VOICE). Dados: /api/scan?id= → job.live (worker) ou job.result.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent

# MANDY AO VIVO (painel da fila): só falas JÁ gravadas, sem chamar a ElevenLabs (cota da conta acaba em ~03/01/2027).
# chave do painel -> (grupo do data/voice_lines.json, texto em inglês, poses do busto [[andamento 0-1, pose]])
LV_VOICE = {
    'devf': ('dv', "Let me check this dev's wallet."),
    'deep': ('dv', "Scanning the dev's moves."),
    'dclean': ('dv', "The dev never sold. Not one cent."),
    'dsold': ('dv', "Red flag: the dev sold."),
    'side': ('dv', "The dev sold through a side wallet. Out."),
    'sideok': ('dv', "His side wallets didn't sell either."),
    'burn': ('dv', "He burned part of his tokens."),
    'done': ('files', "Done. Take a look at the screen."),
    'wwatch': ('files', "Wallet scanned. Worth watching, not following yet."),
}
LV_POSES = {'done': [[0, 17]], 'wwatch': [[0, 10], [.6, 14]]}


def live_cfg():
    """Bustos da Mandy (assets/mt/bNN.webp, por pose) e as falas gravadas que o painel usa, nos dois idiomas."""
    sys.path.insert(0, str(HERE))
    import dev_lines
    from mandy_tts import vk
    sys.path.insert(0, str(HERE / 'i18n'))
    from pt import SAY as PT_SAY
    busts = {}
    for f in (ROOT / 'assets/mt').glob('b[0-9][0-9].*.webp'):
        m = re.fullmatch(r'b(\d\d)\.[0-9a-f]+\.webp', f.name)
        if m:
            busts[int(m.group(1))] = 'assets/mt/' + f.name
    if len(busts) != 18:
        raise SystemExit('scan_queue: imagens do busto da Mandy (assets/mt/bNN.webp) não encontradas')
    dv = {ln['en']: ln for group in dev_lines.LINES.values() for ln in group}
    man = json.loads((ROOT / 'data/voice_lines.json').read_text())
    L, miss = {'en': {}, 'pt': {}}, []
    for key, (group, en) in LV_VOICE.items():
        for lang in ('en', 'pt'):
            if group == 'dv':
                text, poses = dv[en][lang], dv[en]['p']
            else:
                text, poses = (en if lang == 'en' else PT_SAY[en]), LV_POSES[key]
            f = man.get(lang, {}).get(group, {}).get(vk(text), '')
            if not (f and (ROOT / f).exists()):
                miss.append(f'{lang}:{key}')
                continue
            L[lang][key] = [text, f, poses]
    if miss:
        print('scan_queue: falas do painel sem gravação (ficam só no texto): ' + ', '.join(miss))
    return {'B': [busts[i] for i in range(18)], 'L': L}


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
    once('if(x.bot){d.insertAdjacentHTML("beforeend",nxBotH(x.bot,"mt-act-b"));return}',
         'if(x.html){d.insertAdjacentHTML("beforeend",x.html);return}'
         'if(x.bot){d.insertAdjacentHTML("beforeend",nxBotH(x.bot,"mt-act-b"));return}')
    # With the queue (or Mandy's live panel) open, the terminal does not take the keys (Esc closes only what is on top).
    if 'function nxOvl(){' in html:
        once('function nxOvl(){', 'function nxOvl(){if(self.NXSC&&(NXSC.open||NXSC.lv&&NXSC.lv.open))return!0;')
    # The site's audio for the live panel (the queue script runs outside the main block): AudioContext, music ducking while
    # Mandy speaks (0.55 -> 0.2, as everywhere on the site), the site's sound effects and the VOICE switch of Mandy.
    once('function P(e,t,n=!0,a){',
         'self.NXSCA={ctx:()=>{try{we.ctx||n()}catch(e){}try{return we.ctx}catch(e){return null}},'
         'duck:o=>{try{Ht.spk=!!o}catch(e){}try{xe.run&&xe.g&&xe.g.gain.setTargetAtTime(o?.2:.55,we.ctx.currentTime,.25)}catch(e){}},'
         'sfx:x=>{try{i(x)}catch(e){}},voice:()=>!(typeof Oe!=="undefined"&&Oe.voice===false)};function P(e,t,n=!0,a){')

    css = (HERE / "scan_queue.css").read_text()
    js = (HERE / "scan_queue.js").read_text() + "\nwindow.NXSC_LV=" + json.dumps(live_cfg(), ensure_ascii=False, separators=(',', ':')) + ";\n" + \
        (HERE / "scan_live.js").read_text()
    if "</script>" in js or "</style>" in css:
        raise SystemExit("scan_queue: fonte com fechamento de tag")
    once("</head>", '<style id="nxsc-css">' + css + "</style></head>")
    once("</body>", '<script id="nxsc-js">' + js + "</script></body>")
    return html
