"""O site percebe que está velho e se atualiza (24/12/2026, o dono: "o site está bugado, em algumas abas o mandy files aparece
como cabals"). A aba aberta antes de uma publicação ficava com a página antiga, com o menu de uma página que já não existe.

A publicação (wallet-rainbow/deploy.mjs) escreve a versão no <meta name="nx-v"> e no /v.json; scripts/fresh.js compara.
Chave 'pagina_nova' em features.py.
"""
from pathlib import Path

CSS = ('#nxnew{position:fixed;left:50%;bottom:22px;z-index:9490;transform:translateX(-50%);display:flex;align-items:center;gap:10px;'
       'width:max-content;max-width:calc(100vw - 24px);padding:9px 9px 9px 16px;border:1px solid rgba(120,150,255,.55);border-radius:4px;'
       'background:#0a1030;color:#e8edff;font:500 13px/1.3 "Barlow Condensed",system-ui,sans-serif;letter-spacing:.04em;'
       'box-shadow:0 12px 40px rgba(0,0,0,.6)}#nxnew button{flex:none;min-height:36px;padding:0 12px;border:1px solid rgba(120,150,255,.55);'
       'border-radius:3px;background:none;color:inherit;font:inherit;cursor:pointer}#nxnew [data-y]{background:#2c49f0;border-color:#5f7bff}')


def apply(s):
    js = (Path(__file__).parent / 'fresh.js').read_text(encoding='utf-8')
    if s.count('</body>') != 1 or 'id="nx-fresh"' in s:
        raise SystemExit('fresh: </body> não encontrado ou script já no site')
    return s.replace('</body>', f'<style>{CSS}</style><script id="nx-fresh">\n{js}</script></body>', 1)
