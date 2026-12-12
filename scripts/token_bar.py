"""Faixa do token (Fase S do CLAUDE.md): CA para copiar, link do X e página do token na Pons.

- Fica logo abaixo de "AI WALLET INTELLIGENCE", discreta, no computador e no celular.
- Clicar no CA copia o endereço completo e mostra "COPIED" por 1,6 s; na tela ele aparece abreviado.
- X e Pons abrem em nova aba.
- Item "ROADMAP" com o selo "SOON" no menu (a seção detalhada vem depois). Ocupa o 1º "..." bloqueado que sobrar; com
  03 CABALAS e 04 MANDY FOMO ligadas, entra como 05 no fim do menu.
- Campo vazio = item escondido. Com os três vazios, a faixa não aparece (o ROADMAP aparece sempre).
- Textos em inglês; o português está em scripts/i18n/pt.py.
Aplicado pelo scripts/build_site.py. Idempotente.
"""
import html as _html
import re
from urllib.parse import urlparse

MARK = '/*nx-tokbar*/'

# Preencha com os dados reais do dono. Nunca coloque aqui chave, seed phrase ou dado privado.
TOKEN = {
    'ca': '',      # contrato do token, endereço completo (ex.: 0x + 40 caracteres)
    'x': 'https://x.com/nexora_Pons',  # perfil da NEXORA no X (@nexora_Pons, enviado pelo dono em 07/12/2026)
    'pons': '',    # link da página do token na Pons (https://...)
    'ticker': '',  # ticker sem o $, para a seção do roadmap (próxima fase)
}

CSS = MARK + r'''#nxtok{display:flex;align-items:center;gap:8px;margin-top:12px;pointer-events:auto;font:400 10.5px/1 var(--f2);letter-spacing:.14em;color:#8e9ab8}
#nxtok .ca,#nxtok .soc{display:inline-flex;align-items:center;justify-content:center;gap:7px;height:26px;padding:0 9px;border:1px solid rgba(160,180,255,.22);background:rgba(6,9,22,.55);color:#c9d3ee;font:inherit;letter-spacing:inherit;text-decoration:none;white-space:nowrap;cursor:pointer;transition:border-color .2s,color .2s}
#nxtok .ca b{font-weight:400;color:#8e9ab8}#nxtok svg{width:12px;height:12px;flex:none}#nxtok .soc.x{min-width:28px;padding:0 8px}
#nxtok .ca:hover,#nxtok .soc:hover,#nxtok .ca:focus-visible,#nxtok .soc:focus-visible{border-color:rgba(160,180,255,.6);color:#fff;outline:0}
#nxtok .ca.ok{border-color:rgba(255,200,90,.6);color:#ffd36a}
.nxsr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap}
.mi.rm{color:#c9d3ee}.mi.rm .soon{margin-left:10px;padding:2px 6px;border:1px solid rgba(255,200,90,.45);font:400 9px/1 var(--f2);letter-spacing:.16em;color:#ffd36a}
.mi.rm .soon.fl{animation:nxsoon .7s}@keyframes nxsoon{30%{background:rgba(255,200,90,.28);color:#fff}}
@media (prefers-reduced-motion:reduce){.mi.rm .soon.fl{animation:none}}
@media (min-width:861px) and (max-width:1100px){#nxtok{gap:6px;font-size:9.5px;letter-spacing:.06em}#nxtok .ca,#nxtok .soc{gap:5px;padding:0 7px}}
@media (max-width:860px){#nxtok{margin:12px 0 4px}}'''

ICON_COPY = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">'
             '<rect x="8" y="8" width="12" height="12" rx="1.5"/>'
             '<path d="M16 8V5.5A1.5 1.5 0 0 0 14.5 4h-9A1.5 1.5 0 0 0 4 5.5v9A1.5 1.5 0 0 0 5.5 16H8"/></svg>')
ICON_X = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.244 2.25h3.308l-7.227 8.26 '
          '8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833'
          'L7.084 4.126H5.117z"/></svg>')

LOCK = '<li><button class="mi lock" data-nav data-menu="lock"><span class="bul"></span>...<span class="lk">LOCKED</span></button></li>'
ROADMAP = '<li><button class="mi rm" type="button" data-nav><span class="bul"></span>{n:02d}  ROADMAP<span class="soon">SOON</span></button></li>'
MENU_END = '</ul></nav></header>'

JS = MARK + r'''(function(){const sr=document.createElement("span");sr.className="nxsr";sr.setAttribute("role","status");sr.setAttribute("aria-live","polite");document.body.appendChild(sr);
const say=s=>{sr.textContent="";setTimeout(()=>{sr.textContent=s},30)};
const b=document.querySelector("#nxtok .ca");if(b){const v=b.querySelector(".v"),o=v.textContent;let h=0;
const done=()=>{b.style.minWidth=b.offsetWidth+"px";v.textContent="COPIED";b.classList.add("ok");say("Contract address copied");clearTimeout(h);h=setTimeout(()=>{v.textContent=o;b.classList.remove("ok");b.style.minWidth=""},1600)};
const fb=()=>{const a=document.createElement("textarea");a.value=b.dataset.ca;a.setAttribute("readonly","");a.style.cssText="position:fixed;top:-99px;left:0;opacity:0";document.body.appendChild(a);a.select();let ok=!1;try{ok=document.execCommand("copy")}catch(e){}a.remove();ok&&done()};
b.addEventListener("click",()=>{navigator.clipboard&&window.isSecureContext?navigator.clipboard.writeText(b.dataset.ca).then(done,fb):fb()})}
const r=document.querySelector(".mi.rm");r&&r.addEventListener("click",()=>{const s=r.querySelector(".soon");s.classList.remove("fl");s.offsetWidth;s.classList.add("fl");say("Roadmap coming soon")})})();
'''


def _clean():
    """Confere os dados antes de pôr no site; para o build se algo estiver estranho."""
    t = {k: str(TOKEN.get(k, '')).strip() for k in ('ca', 'x', 'pons', 'ticker')}
    ca = t['ca']
    if ca and not (re.fullmatch(r'0x[0-9a-fA-F]{40}', ca) or re.fullmatch(r'[1-9A-HJ-NP-Za-km-z]{32,44}', ca)):
        raise SystemExit(f'token_bar: CA com formato inesperado: {ca!r}')
    for k, hosts in (('x', {'x.com', 'twitter.com'}), ('pons', None)):
        u = t[k]
        if not u:
            continue
        p = urlparse(u)
        host = (p.hostname or '').lower()
        if p.scheme != 'https' or not host or (hosts and host.removeprefix('www.') not in hosts):
            raise SystemExit(f'token_bar: link {k} inválido (precisa ser https{" no x.com" if hosts else ""}): {u!r}')
    t['ticker'] = t['ticker'].lstrip('$').upper()
    if t['ticker'] and not re.fullmatch(r'[A-Z0-9]{1,12}', t['ticker']):
        raise SystemExit(f'token_bar: ticker inesperado: {t["ticker"]!r}')
    return t


def strip_html(t):
    e = lambda s: _html.escape(s, quote=True)
    parts = []
    if t['ca']:
        short = t['ca'][:6] + '…' + t['ca'][-4:]
        parts.append(f'<button class="ca" type="button" data-ca="{e(t["ca"])}" title="Copy the token contract address" '
                     f'aria-label="Copy the token contract address"><b>CA</b><span class="v">{e(short)}</span>{ICON_COPY}</button>')
    if t['x']:
        parts.append(f'<a class="soc x" href="{e(t["x"])}" target="_blank" rel="noopener noreferrer" title="NEXORA on X" '
                     f'aria-label="NEXORA on X">{ICON_X}</a>')
    if t['pons']:
        parts.append(f'<a class="soc" href="{e(t["pons"])}" target="_blank" rel="noopener noreferrer" title="Token page on Pons" '
                     f'aria-label="Token page on Pons">PONS <span aria-hidden="true">↗</span></a>')
    return f'<div id="nxtok">{"".join(parts)}</div>' if parts else ''


def apply(html: str) -> str:
    if MARK in html:
        return html
    t = _clean()

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'token_bar: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    once('</style>', CSS + '</style>')
    bar = strip_html(t)
    if bar:
        once('<p>AI WALLET INTELLIGENCE</p></div>', '<p>AI WALLET INTELLIGENCE</p>' + bar + '</div>')
    i = html.find(LOCK)
    if i < 0:  # sem item bloqueado sobrando (03 CABALAS e 04 MANDY FOMO ligadas): entra no fim do menu
        i = html.find(MENU_END)
        if i < 0 or html.count(MENU_END) != 1:
            raise SystemExit('token_bar: fim do menu não encontrado/ambíguo')
        nav = html[html.rfind('<nav', 0, i):i]
        html = html[:i] + ROADMAP.format(n=nav.count('<li>') + 1) + html[i:]
    else:
        nav = html[html.rfind('<nav', 0, i):i]
        html = html[:i] + ROADMAP.format(n=nav.count('<li>') + 1) + html[i + len(LOCK):]
    once('function P(e,t,n=!0,a){', JS + 'function P(e,t,n=!0,a){')
    return html
