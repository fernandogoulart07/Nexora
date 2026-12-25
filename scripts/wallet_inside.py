"""Style of each wallet and who is still in a token (key 'carteiras_por_dentro', 25/12/2026).

Puts wallet_inside.js / .css in the page and joins them to the map: the style filter of the overview, the marks on the bubbles, the
second line of the names around a wallet or a token. Applied by build_site.py after galaxy_physics (it patches the final R and
nxLbPlace). The tables, the panels, the live feed and Mandy ask `typeof nxWiX === "function"` in wallets_v3.js: without the key the
page is the one of before.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARK = '/*nx-wi*/'


def apply(html):
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'wallet_inside: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('function q(){return nxResearchSidebar()}', MARK + (HERE / 'wallet_inside.js').read_text(encoding='utf-8') + 'function q(){return nxResearchSidebar()}')
    html = html.replace('</style>', (HERE / 'wallet_inside.css').read_text(encoding='utf-8') + '</style>', 1)
    # the overview: with a style chosen only its wallets are on the map, on rings of their own
    once('if(e.k===t&&("t"!==t||nxV3MapPos(e.d))){const n="t"===t?nxV3MapPos(e.d):_e[e.id];',
         'if(e.k===t&&("t"===t?nxV3MapPos(e.d):nxWiPos(e.d))){const n="t"===t?nxV3MapPos(e.d):nxWiPos(e.d);')
    if 'function nxRelax()' in html:                                            # key fisica_bolhas
        once('if(!(ut.view==="tokens"&&typeof nxV3MapPos==="function")){let x1=', 'if(!(ut.view==="tokens"&&typeof nxV3MapPos==="function")&&!nxWiF()){let x1=')
    # names: the ones that left the map have none; the ones that stay always show theirs
    if 'p=v==="tokens"?n&&nxV3MapPos(d)&&[n.tx,n.ty]:_e[d.id];' in html:       # key bolhas_novas
        once('p=v==="tokens"?n&&nxV3MapPos(d)&&[n.tx,n.ty]:_e[d.id];', 'p=v==="tokens"?n&&nxV3MapPos(d)&&[n.tx,n.ty]:nxWiF()?n&&nxWiPos(d)&&[n.tx,n.ty]:_e[d.id];')
        once('const on=ut.view==="tokens"||1/U>=.1*nxLbF();', 'const on=ut.view==="tokens"||nxWiF()||1/U>=.1*nxLbF();')
        once('on=v==="tokens"||P>=.1*f,', 'on=v==="tokens"||nxWiF()||P>=.1*f,')
        once('if(on!==g.classList.contains("nxlbl")){', 'if(!!on!==g.classList.contains("nxlbl")){')
        once('g.classList.toggle("nxlbl",on);', 'g.classList.toggle("nxlbl",!!on);')
        once('(/TRADED| 0\\.0%/.test(e.lab)?"":" al")', '(/TRADED|LEFT|SAIU| 0\\.0%/.test(e.lab)?"":" al")')
    once('lab:e.rc<1?"TRADED":"ALLOC "+e.al.toFixed(1)+"%"', 'lab:nxWiLab(e)||(e.rc<1?"TRADED":"ALLOC "+e.al.toFixed(1)+"%")')
    once('lab:"SCORE "+ae[e.w].s.toFixed(1)', 'lab:nxWiLab(e)||"SCORE "+ae[e.w].s.toFixed(1)')
    once('nxCtl(e,t),Object.values(je).forEach(e=>{e.g.style.pointerEvents', 'nxCtl(e,t),nxWiPaint(),Object.values(je).forEach(e=>{e.g.style.pointerEvents')
    return html
