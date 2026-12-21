"""O som do site volta depois de sair dele (21/12/2026).

Pedido do dono: "às vezes o site fica sem áudio quando saiu dele. Aconteceu 2 vezes já, na verdade sempre acontece."
Ao sair do site (outro app, outra aba, a janela da carteira), o iPhone deixa o som da página "interrupted"; na volta o
site recomeçava a música sem acordar o som. scripts/audio_wake.js acorda o som na volta e no 1º toque depois dela, e
recomeça a música onde o site a teria recomeçado. Chave 'audio_volta' em features.py.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARK = '/*nx-audio-wake*/'
ANCHOR = 'function P(e,t,n=!0,a){'


def apply(html: str) -> str:
    if MARK in html:
        raise SystemExit('audio_wake: o módulo já foi aplicado nesta página')
    if html.count(ANCHOR) != 1:
        raise SystemExit('audio_wake: ponto de inserção não encontrado ou repetido')
    # the music engine of the site (d() starts it; the page used to call it on coming back without waking the sound)
    if 'document.addEventListener("visibilitychange",()=>{document.hidden?u():Tt||d()})' not in html:
        raise SystemExit('audio_wake: o trecho da música na volta mudou (conferir d(), u() e Tt)')
    js = (HERE / 'audio_wake.js').read_text(encoding='utf-8')
    if '</script>' in js:
        raise SystemExit('audio_wake: fonte com fechamento de tag')
    # the effects, the voice and the unlock on the first touch woke only "suspended": wake "interrupted" too (iPhone)
    for old, new in (('"suspended"===we.ctx.state&&we.ctx.resume()', '/^(suspended|interrupted)$/.test(we.ctx.state)&&we.ctx.resume()'),
                     ('"suspended"===c.state&&c.resume()', '/^(suspended|interrupted)$/.test(c.state)&&c.resume()')):
        if old not in html:
            raise SystemExit(f'audio_wake: trecho não encontrado: {old}')
        html = html.replace(old, new)
    # inside the site's main block: it uses we, xe, Tt and d() when called
    return html.replace(ANCHOR, MARK + js + '\n' + ANCHOR, 1)
