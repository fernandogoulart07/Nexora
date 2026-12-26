"""The entrance of the site, as small as it can be (26/12/2026, the owner, of the films with Mandy: "Isso está ficando muito bizarro, cancele do site essa intro e crie uma muito minimalista").

Black, the name in thin white letters, a small START. A touch: one line of light is drawn under the name, then the name goes to its place at the top of the page and the line to its own, over the black; only
then the page comes. 1.9 s, one soft sound, nothing else: no particles, no glow, no reflection, no Mandy.
- intro_min.js (prefix nxIm); the first screen itself (name, START, opens alone after 7 s) is of intro_beta.py. Less motion: the page simply appears. Esc or Enter while the line is drawn: the letters go at once.
- Key `abertura_minima` (needs `intro_beta`; not together with `abertura_site`). Off: the letters that form out of particles, as before.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CSS = ('html.intro-on:not(.fm-on):not(.nxmf-on),html.nxim-fly{scrollbar-color:transparent transparent}'      # the scroll bar of the page is not seen on the black (taking it away would change the width of the page)
       '#intro #ic,#intro #itxt,#intro #skip{display:none!important}'
       # the name: thin and white, and it settles; START comes after it
       '#ilogo .base{-webkit-box-reflect:initial!important}#ilogo .ch{opacity:1!important;filter:none!important;transform:none!important;transition:none!important;text-shadow:none!important;color:#fff!important;'
       'animation:nximA 1.5s cubic-bezier(.16,1,.3,1) both;animation-delay:calc(.12s + var(--i)*45ms)}'
       '@keyframes nximA{from{opacity:0;transform:translateX(calc((var(--i) - 2.5)*.14em))}to{opacity:1;transform:none}}'
       '#cti{transition:opacity .22s ease;animation:nximS .9s ease 1.35s both}@keyframes nximS{from{opacity:0}to{opacity:1}}#intro.nxim #cti{opacity:0!important;animation:none!important;pointer-events:none}'
       '#cti .nxck{animation:none!important;opacity:.55!important;transition:opacity .25s ease}#cti:hover .nxck,#intro:hover .nxck{opacity:.95!important}'
       # leaving
       '#intro.nxim{cursor:default}#intro.nxim.go{transition:opacity .8s cubic-bezier(.3,0,.3,1) .44s!important}#intro.nxim.nxim-hold{opacity:1!important;transition:none!important}#intro.nxim-fly #ilogo{visibility:hidden}'
       'html.nxim-fly .logo h1,html.nxim-fly .logo p::after{visibility:hidden}'
       '#nximl{position:fixed;inset:0;z-index:151;pointer-events:none;overflow:hidden}#nximl span{position:absolute;display:block;line-height:1;width:1em;height:1em;transform-origin:0 .9em;will-change:transform;font-family:var(--f1);font-weight:300;color:#fff;white-space:pre}'
       '#nximl span i{position:absolute;left:0;top:0;font-style:normal;color:#f4f6ff;text-shadow:0 0 30px rgba(120,150,255,.45),0 0 2px rgba(255,255,255,.5);opacity:0}'
       '#nximl hr{position:absolute;height:1px;margin:0;border:0;transform-origin:0 0;will-change:transform}#nximl hr b{position:absolute;inset:0;background:linear-gradient(90deg,transparent,#fff 14%,#fff 86%,transparent)}#nximl hr b+b{background:linear-gradient(90deg,var(--warm),transparent);opacity:0}'
       '@media (prefers-reduced-motion:reduce){#ilogo .ch,#cti{animation:none!important}}')


def _one(s, a, b, who):
    if s.count(a) != 1:
        raise SystemExit(f'intro_min: trecho não encontrado/ambíguo ({who}): {s.count(a)}')
    return s.replace(a, b)


def apply(s):
    s = _one(s, 'function Y(){if(bt)return;', (ROOT / 'scripts/intro_min.js').read_text() + '\nfunction Y(){if(bt)return;if(nxImGo())return;', 'Y')
    return _one(s, '</head>', '<style id="nx-im">' + CSS + '</style></head>', 'head')
