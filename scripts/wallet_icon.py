"""Wallet RainbowKit opcional: símbolo pequeno, conexão sem saldo obrigatório."""
import re
from pathlib import Path

CSS = ".nx-wallet-icon{pointer-events:auto;cursor:pointer;justify-content:center;flex:none}\n.nx-wallet-icon--row{display:none}\n@media (max-width:520px){\n  .nx-wallet-icon--top.has-row{display:none}\n  .nx-wallet-icon--top:not(.has-row){position:fixed;top:54px;right:12px;z-index:60}\n  .cab-sc .nx-wallet-icon--top:not(.has-row){opacity:0}\n  #nxtok .nx-wallet-icon--row{display:flex;margin-left:auto;height:30px;padding:0 10px}\n  #nxtok .nx-wallet-icon--row svg{width:14px;height:14px}\n}\n.nx-wallet-icon[data-connected=\"true\"]{border-color:#98d96a;box-shadow:0 0 8px rgba(152,217,106,.25)}\n.nx-wallet-icon[data-loading]{opacity:.55;animation:nxRainbowPulse .75s alternate infinite}\n@keyframes nxRainbowPulse{to{opacity:1}}\n@media(prefers-reduced-motion:reduce){.nx-wallet-icon[data-loading]{animation:none}}\n#nx-rainbow-fallback{background:#080c1b;color:#dce6ff;border:1px solid #4f6dff;padding:20px;max-width:min(90vw,400px);font:500 16px/1.45 system-ui;z-index:2147483647}\n#nx-rainbow-fallback::backdrop{background:#0009}\n#nx-rainbow-fallback h2{font-size:18px;margin:0 0 16px}\n#nx-rainbow-fallback a,#nx-rainbow-fallback button{display:block;margin:12px 0;color:#b8c7ff;font:inherit}\n#nx-rainbow-fallback button{cursor:pointer;background:#131e46;border:1px solid #4f6dff;padding:8px 12px}\nbody.cc [data-rk],body.cc [data-rk] *,body.cc #nx-rainbow-fallback,body.cc #nx-rainbow-fallback *{cursor:auto!important}\nbody.cc [data-rk] button,body.cc [data-rk] button *,body.cc [data-rk] a,body.cc [data-rk] a *,body.cc [data-rk] [role=button],body.cc #nx-rainbow-fallback button,body.cc #nx-rainbow-fallback a{cursor:pointer!important}\nhtml.nx-wm #cur{visibility:hidden}\n[data-rk] *{min-width:auto}\n"
SVG = "<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.6\" aria-hidden=\"true\"><rect x=\"3\" y=\"6\" width=\"18\" height=\"13\" rx=\"2\"/><path d=\"M16 12.5h2M3 9h15V6\"/></svg>"
ANCHOR = "<span class=\"lbl\">SOUND : ON</span></button></div><header id=\"hud\">"

def icon(variant):
    return f'<button type="button" class="tbtn nx-wallet-icon nx-wallet-icon--{variant}" data-nx-rainbow data-noi18n aria-haspopup="dialog" aria-label="Connect wallet" title="Connect wallet">{SVG}</button>'

def apply(s):
    if s.count(ANCHOR) != 1:
        raise SystemExit('wallet_icon: ponto de inserção do ícone não encontrado/ambíguo')
    row = re.search(r'(<div id="nxtok">[\s\S]*?)(</div>)', s)
    if row:
        s = s[:row.start()] + row.group(1) + icon('row') + row.group(2) + s[row.end():]
    top = icon('top has-row' if row else 'top')
    s = s.replace(ANCHOR, ANCHOR.replace('</button></div>', '</button> ' + top + '</div>'))
    loader = (Path(__file__).resolve().parent.parent / 'wallet-rainbow' / 'loader.js').read_text(encoding='utf-8')
    s = s.replace('</head>', '<style id="nx-wallet-icon-css">' + CSS + '</style></head>', 1)
    return s.replace('</body>', '<div id="nx-rainbow-root" data-noi18n></div><script id="nx-rainbow-loader">' + loader + '</script></body>', 1)
