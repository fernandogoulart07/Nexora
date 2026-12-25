"""NEXORA PREMIUM (21/12/2026): funções que exigem $NEXORA na carteira conectada.

Pedido do dono: "0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6 é o CA do Nexora. A partir de agora, para a pessoa digitar no
terminal, a Mandy vai falar: para você digitar no terminal, você precisa ter… Para usar o Dev Bubble Map, o mapa vai mostrar
3 tokens de graça; os outros, quando a pessoa clicar, vai aparecer uma tela da Mandy falando que ele precisa ser premium.
Para a pessoa colocar token na fila também, só essas funções por enquanto. […] Verifique como funciona para conectar o
wallet no site e exija que a pessoa tenha pelo menos 250 mil tokens."

- Premium = a carteira conectada pelo RainbowKit (wallet-rainbow/) tem pelo menos CFG['min'] $NEXORA na Robinhood Chain
  (eth_call balanceOf, lido no navegador). Sem pagamento, sem assinatura e sem transação.
- Travado sem premium: digitar no terminal da Mandy e na caixinha dela na página (as perguntas prontas continuam livres),
  o mapa da CARTEIRA DO DEV fora dos CFG['free'] primeiros da lista do radar ao vivo (e os casos reais) e colocar endereço na
  FILA DO SCAN (o servidor confere de novo: api/_premium.cjs, com a configuração gravada aqui em api/_premium.json).
- A tela da Mandy (#nxpr) explica, mostra o saldo, conecta a carteira e, liberado, faz o que a pessoa tinha pedido.
Código: scripts/premium.js + .css, falas em scripts/premium_lines.py. Chave 'premium' em features.py.
Aplicado pelo build_site.py depois do scan_queue (ou sempre por último, sem ele).
"""
import glob
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import token_bar  # noqa: E402
import premium_lines  # noqa: E402

CFG = {
    'token': token_bar.TOKEN['ca'],     # $NEXORA na Robinhood Chain (confirmado pelo dono em 21/12/2026)
    'sym': token_bar.TOKEN['ticker'],
    'dec': 18,                          # lido no contrato em 21/12/2026 (oferta de 1 bilhão)
    'chain': 4663,
    'min': 250_000,                     # mínimo de tokens para o premium (pedido do dono, 21/12/2026)
    'free': 3,                          # mapas do dev grátis: os 3 primeiros da lista do radar ao vivo
    # 25/12/2026, o dono: "pessoas com a wallet recém conectada têm direito a scan grátis até o dia 3 de janeiro". max = scans de
    # token por carteira conectada (sem os 250 mil); until = 3/1/2027 às 23:59 de Brasília; day = teto do site inteiro por dia (cada
    # análise gasta comandos do Upstash grátis). Quem conta é o servidor (api/_premium.cjs). Outra promoção = outro id. Chave 'scan_gratis'.
    'promo': {'id': 'jan3', 'max': 3, 'until': 1799031600000, 'day': 300},
    'rpc': ['https://rpc.mainnet.chain.robinhood.com', 'https://robinhood-rpc.publicnode.com'],
    'buy': token_bar.TOKEN['pons'],
    'dex': token_bar.TOKEN['dex'],
}
SERVER_CFG = ROOT / 'api' / '_premium.json'
MARK = '/*nx-premium*/'

# A resposta antiga da Mandy ("chega em breve na Pons") ficou velha: o token já está na Pons.
PONS_OLD = 'return{text:"NEXORA is coming soon on Pons. This build is a preview running on demo data."}'
PONS_NEW = ('return{text:"The NEXORA token is live on Pons. Hold 250,000 $NEXORA to unlock premium: typing in the terminal, '
            'every dev map and the scan queue."}')


def busts():
    found = {}
    for f in sorted(glob.glob(str(ROOT / 'assets/mt/b[0-9][0-9].*'))):
        m = re.fullmatch(r'b(\d\d)\.[0-9a-f]+\.(webp|avif)', Path(f).name)
        if m:
            found.setdefault(m.group(2), {})[int(m.group(1))] = 'assets/mt/' + Path(f).name
    if len(found.get('webp', {})) != 18:
        raise SystemExit('premium: imagens do busto da Mandy (assets/mt/bNN) não encontradas')
    B = {k: [v.get(j, '') for j in range(18)] for k, v in found.items()}
    B.setdefault('avif', [''] * 18)
    return B


def lines():
    """[texto, gravação ou '', poses] por chave; sem gravação, a Mandy fala só com o texto."""
    from mandy_tts import vk
    man = json.loads((ROOT / 'data/voice_lines.json').read_text())
    L, miss = {}, 0
    for lang in premium_lines.LANGS:
        files = man.get(lang, {}).get('pr', {})
        L[lang] = {}
        for key, group in premium_lines.LINES.items():
            items = []
            for ln in group:
                f = files.get(vk(ln[lang]), '')
                if key in premium_lines.PROMO:
                    items.append([ln[lang], '', ln['p']])
                    continue
                if not (f and (ROOT / f).exists()):
                    f, miss = '', miss + 1
                items.append([ln[lang], f, ln['p']])
            L[lang][key] = items
    if miss:
        print(f'premium: {miss} falas da Mandy sem gravação (rode scripts/mandy_tts.py en|pt quando houver cota da ElevenLabs)')
    return L


def write_server(on, free=False):
    data = {'on': bool(on)}
    if on and free:
        data['promo'] = CFG['promo']
    if on:
        data.update({k: CFG[k] for k in ('token', 'sym', 'dec', 'min', 'chain')})
    SERVER_CFG.write_text(json.dumps(data, indent=1) + '\n')


def apply(html: str, free=False) -> str:
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'premium: ponto de inserção inválido: {old[:70]}')
        html = html.replace(old, new)

    if 'id="nxpr-cfg"' in html or 'self.NXPR=' in html:
        raise SystemExit('premium: o módulo já foi aplicado nesta página')
    if not re.fullmatch(r'0x[0-9a-f]{40}', CFG['token']):
        raise SystemExit('premium: CA do token inválido')
    cfg = dict(CFG, B=busts(), L=lines(), U=premium_lines.UI)
    if not free:
        cfg.pop('promo')
    data = json.dumps(cfg, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    css = (HERE / 'premium.css').read_text()
    js = (HERE / 'premium.js').read_text()
    if '</script>' in js or '</style>' in css:
        raise SystemExit('premium: fonte com fechamento de tag')
    # config + the key listener first of all (window, capture): Escape closes the premium screen before anything else,
    # and a non-holder typing in the terminal meets Mandy's screen
    once('</head>', '<style id="nxpr-css">' + css + '</style><script id="nxpr-cfg">self.NXPRC=' + data +
         ';addEventListener("keydown",function(e){self.nxPrKey&&nxPrKey(e)},!0)</script></head>')
    # inside the site's main block (it uses Ht, Oe, we, xe, n() and i() when called), as the ROADMAP does
    once('function P(e,t,n=!0,a){', MARK + js + '\nfunction P(e,t,n=!0,a){')
    # with the premium screen open, the terminal does not take the keys
    once('function nxOvl(){', 'function nxOvl(){if(self.NXPR&&NXPR.open)return!0;')
    if html.count(PONS_OLD) == 1:
        html = html.replace(PONS_OLD, PONS_NEW)
    return html
