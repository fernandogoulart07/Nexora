"""Ícone de carteira exclusivamente visual — sem conexão, API, scripts ou eventos."""
import re

CSS = ".nx-wallet-icon{pointer-events:none;cursor:default;justify-content:center;flex:none}\n.nx-wallet-icon--row{display:none}\n@media (max-width:520px){\n  .nx-wallet-icon--top.has-row{display:none}\n  .nx-wallet-icon--top:not(.has-row){position:fixed;top:54px;right:12px;z-index:60}\n  .cab-sc .nx-wallet-icon--top:not(.has-row){opacity:0}\n  #nxtok .nx-wallet-icon--row{display:flex;margin-left:auto;height:30px;padding:0 10px}\n  #nxtok .nx-wallet-icon--row svg{width:14px;height:14px}\n}"
SVG = "<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.6\" aria-hidden=\"true\"><rect x=\"3\" y=\"6\" width=\"18\" height=\"13\" rx=\"2\"/><path d=\"M16 12.5h2M3 9h15V6\"/></svg>"
ANCHOR = "<span class=\"lbl\">SOUND : ON</span></button></div><header id=\"hud\">"

def icon(variant):
    return f'<span class="tbtn nx-wallet-icon nx-wallet-icon--{variant}" aria-hidden="true">{SVG}</span>'

def apply(s):
    if s.count(ANCHOR) != 1:
        raise SystemExit('wallet_icon: ponto de inserção do ícone não encontrado/ambíguo')
    row = re.search(r'(<div id="nxtok">[\s\S]*?)(</div>)', s)
    if row:
        s = s[:row.start()] + row.group(1) + icon('row') + row.group(2) + s[row.end():]
    top = icon('top has-row' if row else 'top')
    s = s.replace(ANCHOR, ANCHOR.replace('</button></div>', '</button> ' + top + '</div>'))
    return s.replace('</head>', '<style id="nx-wallet-icon-css">' + CSS + '</style></head>', 1)
