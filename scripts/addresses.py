"""O endereço de cada página (24/12/2026, o dono: "tudo está com nexorapons.app, está faltando /... o ideal seria mostrar
nexorapons.app/$name, nome do token, e isso vale pra tudo no site"). Parte 1: os tokens do site, em /$ovrd. Parte 2: os tokens
escaneados na fila, em /$nome também (no servidor, api/_scan_names.cjs). Parte 3: as carteiras, em /wallet/0x…, e o mapa da
carteira do dev, em /$nome/dev. Parte 4: as outras telas, em /tokens, /scan, /radio, /roadmap, /fomo e /terminal.

O nome nunca muda de token: data/nexora_names.json guarda a quem cada nome pertence (o primeiro que usou), também depois que o
token sai do site. Outro token com o mesmo nome fica com o fim do contrato: /$nodal-3f9a. Sem isso, um clone tomaria o
endereço do verdadeiro, e um link antigo abriria outro token (era o defeito do #token-t1).

O build registra os tokens novos sozinho. `python3 scripts/addresses.py` registra também os que entraram ao vivo (a lista do
servidor, /api/activity) e ainda não passaram por um build. A página está em scripts/addresses.js; no servidor, qualquer
endereço de uma palavra abre o site (vercel.json). Chave 'enderecos' em features.py.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILE = HERE.parent / 'data' / 'nexora_names.json'
MAX = 24


def base(sym):
    """$OVRD -> ovrd; $HRGL·F086 -> hrgl. The same as nxAdBase in addresses.js."""
    s = re.sub(r'[^\w]+', '-', sym.split('·')[0].lower())
    return re.sub(r'^[-_]+|[-_]+$', '', s)[:MAX] or 'token'


def load():
    return json.loads(FILE.read_text(encoding='utf-8'))['names'] if FILE.exists() else {}


def save(names):
    FILE.write_text(json.dumps({'version': 1, 'names': dict(sorted(names.items()))}, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')


def assign(tokens, names):
    """Gives every token its name (t['sl']) and registers the new ones in `names`. The one whose symbol came without the
    end of the contract (wallets_v3.py puts it on repeated symbols) chooses first. A token that already has a name keeps it."""
    own = {a: s for s, a in names.items()}
    for t in sorted(tokens, key=lambda t: '·' in t['sym']):      # stable: the order of the list inside each group
        b, a = base(t['sym']), t['full']
        if a not in own:
            own[a] = next(s for s in (b, f'{b}-{a[-4:]}', f'{b}-{a[2:6]}', f'{b}-{a[2:]}') if s not in names)
            names[own[a]] = a
        t['sl'] = own[a]
    return names


def pack(tokens, write, cases=()):
    """For the page: the names that belong to a token that is not on it (they are never given to another one)."""
    names = assign(tokens, load())
    assign([{'sym': '$' + c['s'].lstrip('$'), 'full': c['t']} for c in cases], names)        # the real cases of the dev maps, /$nyse/dev
    if write:
        save(names)
    here = {t['sl'] for t in tokens}
    return {k: v for k, v in sorted(names.items()) if k not in here}


CSS = ('#nxadn{position:fixed;left:50%;bottom:22px;z-index:9480;transform:translateX(-50%);display:flex;align-items:center;gap:10px;'
       'width:max-content;max-width:calc(100vw - 24px);min-height:54px;padding:9px 9px 9px 16px;border:1px solid rgba(120,150,255,.55);border-radius:4px;'
       'background:#0a1030;color:#e8edff;font:500 14px/1.3 "Barlow Condensed",system-ui,sans-serif;letter-spacing:.04em;'
       'box-shadow:0 12px 40px rgba(0,0,0,.6)}#nxadn b{overflow-wrap:anywhere}#nxadn span{padding-right:7px}#nxadn button{flex:none;min-height:36px;padding:0 12px;border:1px solid rgba(120,150,255,.55);'
       'border-radius:3px;background:none;color:inherit;font:inherit;cursor:pointer}#nxadn [data-l]{background:#2c49f0;border-color:#5f7bff}')
# who comes by the link of a token never sees the logo of the site first (nxAdStart); if the page fails, the logo comes back
GO = ('<script>(/^\\/(?!mandyfiles\\b)(wallet\\/)?[^\\/.]+(\\/dev)?\\/?$/i.test(location.pathname)||/^#(fila|queue|fm|roadmap|fomo)$/.test(location.hash))&&(document.documentElement.classList.add("nxad-go"),'
      'setTimeout(()=>document.documentElement.classList.remove("nxad-go"),8e3))</script><style>html.nxad-go #intro{visibility:hidden}</style></head>')


def apply(html):
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'addresses: trecho não encontrado/ambíguo ({html.count(old)}x): {old[:80]}')
        html = html.replace(old, new)

    def cut(a, b, new):
        nonlocal html
        if html.count(a) != 1:
            raise SystemExit(f'addresses: trecho não encontrado/ambíguo ({html.count(a)}x): {a[:80]}')
        i = html.index(a)
        j = html.index(b, i)
        assert j - i < 1200, 'addresses: trecho maior que o esperado'
        html = html[:i] + new + html[j:]

    # V(), after every change of view (and where the person was, before the new page is drawn)
    once('function V(e=!0,t){R(),', 'function V(e=!0,t){nxAd.y=scrollY,R(),')
    cut('try{history.replaceState(null,"","wallets"===ut.view?location.pathname:', '}/*nx-mandy-links*/', 'nxAdView()')
    # the page used to follow the # alone, and to open by it (#top-tokens, #token-t1, #wallet-w1)
    cut('addEventListener("hashchange",()=>{if(Tt)return;const e=location.hash,t=/^#(wallet|token)-', 'R(),Object.values(je)', 'nxAdStart(),')
    once('function z(e){if(dt(ut.view))return void(e&&m(e));', 'function z(e){if(dt(ut.view))return void(e&&m(e));if(nxAdBack(e))return;')
    # without the logo first, the page may move before the background is drawn: the parallax stopped there, with an error
    once('xt&&xt[0].isConnected||(', 'xt&&xt[0]&&xt[0].isConnected||(')
    # part 2: the token Mandy is talking about in the terminal, and the end of it
    once('R=me(),wt(n),gt(),setTimeout(It,60)}', 'R=me(),wt(n),gt(),setTimeout(It,60),nxAdTurn(n)}')
    once('E.hide=function(){if(E.open){E.open=!1,', 'E.hide=function(){if(E.open){E.open=!1,nxAd.term=null,nxAdScan(),')
    once('clearTimeout(H),E.open=!0,N=document.activeElement', 'clearTimeout(H),E.open=!0,nxAdScan(),N=document.activeElement')      # part 4: /terminal
    once('function P(e,t,n=!0,a){', (HERE / 'addresses.js').read_text(encoding='utf-8') + 'function P(e,t,n=!0,a){')
    once('</head>', f'<style id="nxad-css">{CSS}</style>' + GO)
    return html


if __name__ == '__main__':
    import urllib.request
    names, n = load(), 0
    req = urllib.request.Request('https://nexorapons.app/api/activity', headers={'User-Agent': 'nexora-build', 'Accept': 'application/json'})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    n = len(names)
    live = [{'sym': x['sym'], 'full': x['token'].lower()} for k in ('top', 'base') for q in ('list', 'rejected', 'cases')
            for x in (data.get(k) or {}).get(q) or [] if x['token'].lower() not in names.values()]
    assign([t for t in {t['full']: t for t in live}.values()], names)
    save(names)
    print(f'{len(names)} nomes ({len(names) - n} novos)', file=sys.stderr)
