"""A Mandy na NEXORA CABALS (pedido do dono em 13/12/2026): "sempre que a pessoa entrar no cabals aparecerá a Mandy
explicando que aqui é um teste e que está sendo aprimorado, com a opção de pular o diálogo e uma opção de mostrar o tutorial
completo".

- Toda vez que a NEXORA CABALS abre (menu 03, #cabals), a Mandy sobe do pé da tela, com o carimbo TESTE e o selo
  BETA · VERSÃO DE TESTE, e fala (voz gravada) que a página é um teste e está sendo melhorada. Botões: PULAR › e
  ▶ TUTORIAL COMPLETO. Esc pula. Na 1ª visita a fala é uma; depois, 3 falas em sorteio "de saquinho" (sem repetir).
  Substitui o antigo quadro "MODO DETETIVE" da 1ª visita.
- Tutorial completo: 11 passos. Cada parte da tela fica iluminada (o resto escurece) e a Mandy explica num balão com o
  retrato dela (a pose muda a cada passo), voz gravada, palavras acendendo no tempo da voz, setinha apontando para a parte.
  ‹ VOLTAR / PRÓXIMO › (ou ← →), pontinhos para pular de passo, PULAR TUTORIAL (ou Esc). Abre as abas Pistas, Carteira e
  Veredito nos passos delas e devolve a aba/carteira de antes ao terminar. No celular o balão vira uma folha embaixo e a
  página rola sozinha até a parte explicada.
- Botão "? TUTORIAL" ao lado do "‹ NEXORA" abre o tutorial de novo quando quiser.
- Voz: liga/desliga no próprio balão (nx_cmv); também respeita o VOZ da Mandy do site. Enquanto ela fala, a música abaixa
  como no site. Sem gravação ou sem som: o texto aparece inteiro.
- Falas e textos: scripts/cabals_mandy_lines.py; gravar com python3 scripts/mandy_tts.py en / pt (chave 'cab').
- Cores: --cmg (dourado) e --cmv (violeta), não --g: a NEXORA FM registra --g como <color> (@property) para o site todo, e
  aí "rgba(var(--g),.5)" deixa de valer.
- Código legível em scripts/cabals_mandy.js. Aplicado pelo scripts/build_site.py logo depois do cabals.py (chave
  'cabalas_mandy' no scripts/features.py; desligada, volta o quadro MODO DETETIVE na 1ª visita).
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import cabals_mandy_lines as LN  # noqa: E402
from mandy_tts import vk  # noqa: E402

MARK = '/*nx-cabals-mandy*/'

CSS = MARK + r'''.cb-brow{display:flex;gap:8px;align-items:center;margin-top:16px}.cb-brow .cb-back{margin-top:0}
.cb-help{height:34px;padding:0 12px;border:1px solid rgba(240,200,120,.45);background:rgba(240,200,120,.06);color:#f3dca8;font:500 13px/1 var(--f1);letter-spacing:.18em;transition:border-color .2s,box-shadow .2s}
.cb-help:hover,.cb-help:focus-visible{border-color:#f6e3b8;box-shadow:0 0 14px rgba(240,200,120,.45);outline:0}
#nxcm{--cmv:150,122,255;--cmg:240,200,120;position:fixed;inset:0;z-index:80;color:#efeaf9;font:300 13px/1.5 var(--f2);letter-spacing:.01em;opacity:0;transition:opacity .35s}
#nxcm.in{opacity:1}#nxcm[hidden]{display:none}#nxcm button{cursor:pointer;color:inherit}
#nxcm button:focus-visible{outline:1px solid #f6e3b8;outline-offset:2px}
.cm-dim{position:absolute;inset:0;background:radial-gradient(900px 640px at 30% 100%,rgba(84,56,180,.4),transparent 62%),rgba(5,4,12,.66);-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);transition:opacity .45s}
#nxcm.tour:not(.intro) .cm-dim{opacity:0}
.cm-spot{position:absolute;left:0;top:0;width:0;height:0;border-radius:12px;pointer-events:none;opacity:0;box-shadow:0 0 0 1.5px rgba(var(--cmg),.9),0 0 26px 2px rgba(var(--cmg),.3),0 0 0 200vmax rgba(5,4,12,.7);transition:opacity .4s,left .45s cubic-bezier(.3,.8,.2,1),top .45s cubic-bezier(.3,.8,.2,1),width .45s cubic-bezier(.3,.8,.2,1),height .45s cubic-bezier(.3,.8,.2,1)}
#nxcm.tour.in:not(.intro) .cm-spot.on{opacity:1}
.cm-spot::after{content:"";position:absolute;inset:-6px;border-radius:16px;border:1px solid rgba(var(--cmg),.55);animation:cmPulse 1.9s ease-out infinite}
@keyframes cmPulse{0%{opacity:.9;transform:scale(.99)}100%{opacity:0;transform:scale(1.035)}}
.cm-in{position:absolute;inset:0;pointer-events:none;visibility:hidden;transition:visibility 0s linear .7s}
#nxcm.intro .cm-in{visibility:visible;transition-delay:0s}
.cm-fig{--h:min(66vh,640px);position:absolute;bottom:0;height:var(--h);width:calc(var(--h)*1.4334);left:calc(31vw - var(--h)*.7167);transform:translateY(18%);opacity:0;transition:transform .7s cubic-bezier(.2,.8,.2,1),opacity .45s}
#nxcm.intro.in .cm-fig{transform:none;opacity:1}
.cm-floor{position:absolute;left:22%;right:22%;bottom:-14%;height:66%;border-radius:50%;background:radial-gradient(closest-side,rgba(126,100,255,.42),rgba(126,100,255,.13) 55%,transparent)}
.cm-fig picture{position:absolute;inset:0;opacity:0;transition:opacity .28s;transform-origin:50% 100%;animation:cmBreath 4.6s ease-in-out infinite}
.cm-fig picture.on{opacity:1}
.cm-fig img{display:block;width:100%;height:100%;object-fit:contain;object-position:50% 100%;filter:drop-shadow(-5px -2px 10px rgba(120,150,255,.28)) drop-shadow(6px -2px 12px rgba(240,200,120,.16))}
@keyframes cmBreath{0%,100%{transform:none}50%{transform:translateY(-.5%) scale(1.004)}}
.cm-bub{--l:calc(31vw + min(66vh,640px)*.27);position:absolute;pointer-events:auto;left:var(--l);top:46%;width:min(470px,calc(100vw - var(--l) - 24px));padding:20px 22px 18px;border:1px solid rgba(214,202,255,.34);border-radius:14px;background:linear-gradient(180deg,rgba(28,21,58,.97),rgba(11,9,22,.98));box-shadow:inset 0 1px 0 rgba(214,202,255,.35),0 30px 80px -24px #000;opacity:0;transform:translate(16px,-50%);transition:opacity .4s .15s,transform .5s .15s cubic-bezier(.2,.8,.2,1)}
#nxcm.intro.in .cm-bub{opacity:1;transform:translate(0,-50%)}
.cm-bub::before{content:"";position:absolute;left:-8px;top:34%;width:14px;height:14px;transform:rotate(45deg);background:#1a1438;border-left:1px solid rgba(214,202,255,.34);border-bottom:1px solid rgba(214,202,255,.34)}
.cm-hd{display:flex;align-items:baseline;gap:12px;padding-right:44px}
.cm-hd .who{font:600 28px/1 var(--f1);letter-spacing:.18em;color:#f6e3b8;text-shadow:0 0 18px rgba(var(--cmg),.35)}
.cm-hd .role,.cm-n{font:400 9.5px/1 var(--f2);letter-spacing:.26em;color:#9d94bf}
.cm-vo{position:absolute;right:14px;top:14px;width:32px;height:32px;padding:0;border:1px solid rgba(190,172,255,.35);border-radius:50%;background:rgba(20,14,44,.6);display:grid;place-items:center;transition:border-color .2s,box-shadow .2s}
.cm-vo:hover{border-color:#e6defc;box-shadow:0 0 12px rgba(var(--cmv),.5)}
.cm-vo svg{width:16px;height:16px;fill:none;stroke:#e6defc;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.cm-vo .x,.cm-vo.off .w{display:none}.cm-vo.off .x{display:inline}.cm-vo.off{opacity:.7}
.cm-beta{display:inline-block;margin-top:10px;padding:4px 8px 3px;border:1px solid rgba(var(--cmg),.55);border-radius:10px;background:rgba(var(--cmg),.08);font:400 9.5px/1 var(--f2);letter-spacing:.2em;color:#f3dca8}
.cm-stamp{position:absolute;right:60px;top:-15px;padding:6px 12px 5px;border:2px solid rgba(255,122,110,.85);border-radius:4px;background:rgba(34,8,16,.78);color:#ff8f82;font:700 15px/1 var(--f1);letter-spacing:.32em;transform:rotate(-8deg);opacity:0;pointer-events:none}
#nxcm.intro.in .cm-stamp{animation:cmStamp .42s 1s cubic-bezier(.3,1.6,.5,1) both}
@keyframes cmStamp{0%{opacity:0;transform:rotate(-8deg) scale(1.9)}100%{opacity:.94;transform:rotate(-8deg) scale(1)}}
.cm-tx{margin:14px 0 0;min-height:4.95em;font:400 14px/1.65 var(--f2);color:#ebe6fb}
.cm-tx span{opacity:.3;transition:opacity .18s}.cm-tx span.v,.cm-tx.all span{opacity:1}
.cm-eq{display:flex;gap:3px;align-items:flex-end;height:14px;margin-top:10px;opacity:.22;transition:opacity .3s}
.cm-eq i{width:3px;height:100%;border-radius:1px;background:linear-gradient(#f2cf86,#9c86ff);transform-origin:50% 100%;transform:scaleY(.25)}
#nxcm.talk .cm-eq{opacity:1}#nxcm.talk .cm-eq i{animation:cmEq .8s ease-in-out infinite}
.cm-eq i:nth-child(2){animation-delay:-.2s!important}.cm-eq i:nth-child(3){animation-delay:-.5s!important}.cm-eq i:nth-child(4){animation-delay:-.35s!important}.cm-eq i:nth-child(5){animation-delay:-.65s!important}
@keyframes cmEq{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}
.cm-act{display:flex;flex-wrap:wrap;gap:10px;justify-content:flex-end;margin-top:14px}
.cm-act button{height:42px;padding:0 18px;white-space:nowrap;font:500 14px/1 var(--f1);letter-spacing:.24em;transition:border-color .2s,box-shadow .2s,background .2s}
.cm-skip{border:1px solid rgba(190,172,255,.4);background:rgba(20,14,44,.5);color:#d9d0f5!important}
.cm-skip:hover{border-color:#e6defc;box-shadow:0 0 14px rgba(var(--cmv),.45)}
.cm-go,.cm-next{border:1px solid rgba(var(--cmg),.8);background:linear-gradient(180deg,rgba(var(--cmg),.22),rgba(var(--cmg),.07));color:#fff0cf!important}
.cm-go i{margin-right:10px;font-style:normal;font-size:10px;vertical-align:1px}
.cm-go:hover,.cm-next:hover{box-shadow:0 0 18px rgba(var(--cmg),.4);background:rgba(var(--cmg),.24)}
.cm-go.pulse,.cm-next.pulse{animation:cmGlow 1.6s ease-in-out 3}
@keyframes cmGlow{0%,100%{box-shadow:0 0 0 0 rgba(var(--cmg),0)}50%{box-shadow:0 0 0 5px rgba(var(--cmg),.14),0 0 22px rgba(var(--cmg),.38)}}
.cm-co{position:absolute;left:0;top:0;width:min(404px,calc(100vw - 24px));padding:14px 16px 12px;border:1px solid rgba(214,202,255,.34);border-radius:14px;background:linear-gradient(180deg,rgba(28,21,58,.97),rgba(11,9,22,.98));box-shadow:inset 0 1px 0 rgba(214,202,255,.35),0 26px 70px -20px #000;pointer-events:auto;visibility:hidden;opacity:0;transition:opacity .3s,visibility 0s .3s,left .45s cubic-bezier(.3,.8,.2,1),top .45s cubic-bezier(.3,.8,.2,1)}
#nxcm.tour.in:not(.intro) .cm-co{visibility:visible;opacity:1;transition:opacity .35s .12s,visibility 0s,left .45s cubic-bezier(.3,.8,.2,1),top .45s cubic-bezier(.3,.8,.2,1)}
.cm-co.pop .cm-tx,.cm-co.pop .cm-cht{animation:cmIn .35s ease-out}
@keyframes cmIn{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
.cm-ch{display:flex;align-items:center;gap:12px}
.cm-co .cm-vo{position:static;flex:none;align-self:flex-start}
.cm-av{position:relative;flex:none;width:58px;height:58px}
.cm-avi{position:absolute;inset:0;border-radius:50%;overflow:hidden;background:radial-gradient(circle at 50% 38%,#2c2266,#0d0a1e 72%);border:1.5px solid rgba(var(--cmg),.75);box-shadow:0 0 16px rgba(var(--cmv),.35)}
.cm-avi picture{display:block}.cm-avi img{position:absolute;width:421.5%;max-width:none;height:auto;left:-160.75%;top:17.7%}
.cm-av .ring{position:absolute;inset:-5px;border-radius:50%;border:1.5px solid rgba(var(--cmg),.6);opacity:0}
#nxcm.talk .cm-av .ring{animation:cmRing 1.1s ease-out infinite}
@keyframes cmRing{0%{opacity:.85;transform:scale(.92)}100%{opacity:0;transform:scale(1.18)}}
.cm-cht{flex:1;min-width:0}.cm-n{display:block}
.cm-h{display:block;margin-top:6px;font:600 21px/1 var(--f1);letter-spacing:.16em;color:#f6e3b8}
.cm-co .cm-tx{margin-top:10px;min-height:0;font-size:13px;line-height:1.6}
.cm-dots{display:flex;flex-wrap:wrap;gap:3px;margin-top:10px}
.cm-dots button{position:relative;width:20px;height:14px;padding:0;border:0;background:none}
.cm-dots button::before{content:"";position:absolute;left:1px;right:1px;top:5px;height:4px;border-radius:2px;background:rgba(190,172,255,.2);transition:background .25s}
.cm-dots button.seen::before{background:rgba(190,172,255,.52)}.cm-dots button.on{width:30px}.cm-dots button.on::before{background:linear-gradient(90deg,#9c86ff,#f2cf86)}
.cm-nav{display:flex;align-items:center;gap:8px;margin-top:10px}.cm-nav span{flex:1}
.cm-quit{height:34px;padding:0 2px;border:0;background:none;font:400 9.5px/1 var(--f2);letter-spacing:.12em;white-space:nowrap;color:#a39bc4!important;text-decoration:underline;text-underline-offset:3px}
.cm-quit:hover{color:#efeaf9!important}
.cm-prev,.cm-next{height:36px;padding:0 12px;font:500 13px/1 var(--f1);letter-spacing:.16em;white-space:nowrap;transition:border-color .2s,box-shadow .2s,background .2s}
.cm-prev{border:1px solid rgba(190,172,255,.4);background:rgba(20,14,44,.6);color:#e6defc!important}.cm-prev:disabled{opacity:.32;cursor:default}
.cm-arw{position:absolute;display:none;width:12px;height:12px;transform:rotate(45deg);background:#17112f;border:1px solid rgba(214,202,255,.34)}
.cm-co.s-r .cm-arw{display:block;left:-7px;top:calc(var(--a) - 6px);border-top:0;border-right:0}
.cm-co.s-l .cm-arw{display:block;right:-7px;top:calc(var(--a) - 6px);border-bottom:0;border-left:0}
.cm-co.s-b .cm-arw{display:block;top:-7px;left:calc(var(--a) - 6px);border-bottom:0;border-right:0;background:#1c1539}
.cm-co.s-t .cm-arw{display:block;bottom:-7px;left:calc(var(--a) - 6px);border-top:0;border-left:0;background:#0c0a18}
.cm-co.sheet{left:8px;right:8px;top:auto;bottom:calc(8px + env(safe-area-inset-bottom));width:auto}
@media (max-width:860px){.cb-brow{margin-top:12px}}
@media (orientation:portrait) and (max-width:1100px){.cm-fig{--h:min(46vh,600px);left:calc(50vw - var(--h)*.7167)}
.cm-bub{left:max(12px,calc(50vw - 300px));width:min(600px,calc(100vw - 24px));top:calc(58px + env(safe-area-inset-top));padding:18px 16px 14px;transform:translateY(-12px)}#nxcm.intro.in .cm-bub{transform:none}
.cm-bub::before{left:calc(50% - 7px);top:auto;bottom:-8px;border-left:0;border-right:1px solid rgba(214,202,255,.34);background:#0c0a18}
.cm-act button{flex:1 1 auto;padding:0 12px;font-size:13px;letter-spacing:.16em}}
@media (orientation:portrait) and (max-width:760px){.cm-hd .who{font-size:24px}.cm-tx{font-size:13px;line-height:1.6;min-height:0}.cm-stamp{right:54px;font-size:13px}}
@media (orientation:portrait) and (max-width:760px) and (max-height:700px){.cm-fig{--h:34vh}.cm-bub{top:calc(48px + env(safe-area-inset-top));padding:14px 14px 12px}.cm-tx{margin-top:10px;font-size:12.5px;line-height:1.55}.cm-beta{margin-top:8px}.cm-eq{margin-top:6px}.cm-act{margin-top:10px}.cm-act button{height:38px}}
@media (max-width:400px){.cm-act button{padding:0 10px;letter-spacing:.1em}.cm-prev,.cm-next{padding:0 9px;letter-spacing:.1em}.cm-quit{font-size:9px;letter-spacing:.05em}}
@media (orientation:landscape) and (max-height:500px){.cm-hd .who{font-size:22px}.cm-bub{padding:14px 16px 12px}.cm-tx{margin-top:8px;font-size:12.5px;line-height:1.5;min-height:0}.cm-beta{margin-top:6px}.cm-eq{margin-top:4px}.cm-act{margin-top:8px}.cm-act button{height:36px}
.cm-co{padding:10px 12px 8px}.cm-av{width:40px;height:40px}.cm-h{margin-top:3px;font-size:16px}.cm-co .cm-tx{margin-top:6px;font-size:12px;line-height:1.45}.cm-dots{display:none}.cm-nav{margin-top:6px}.cm-prev,.cm-next{height:30px}}
@media (max-width:640px){.cm-co{padding:12px 14px 10px}.cm-av{width:50px;height:50px}.cm-h{font-size:19px}.cm-co .cm-tx{font-size:12.5px;line-height:1.55}}
@media (prefers-reduced-motion:reduce){#nxcm,#nxcm *,#nxcm *::before,#nxcm *::after{transition:none!important;animation:none!important}#nxcm.intro.in .cm-stamp{opacity:.94}}
'''


def build_data(html):
    imgs = {}
    for m in re.finditer(r'assets/mt/b(\d\d)\.[0-9a-f]+\.(webp|avif)', html):
        imgs.setdefault(m.group(2), {})[int(m.group(1))] = m.group(0)
    if not imgs.get('webp') or len(imgs['webp']) != 18:
        raise SystemExit('cabals_mandy: imagens do busto da Mandy (assets/mt/bNN) não encontradas no site')
    B = {k: [v.get(j, '') for j in range(18)] for k, v in imgs.items()}
    B.setdefault('avif', [''] * 18)
    man = json.load(open(os.path.join(ROOT, 'data', 'voice_lines.json')))
    L, miss = {}, []
    for lang in LN.LANGS:
        files = man.get(lang, {}).get('cab', {})

        def item(t):
            f = files.get(vk(t))
            if not (f and os.path.exists(os.path.join(ROOT, f))):
                miss.append((lang, t[:40])); f = ''
            return [t, f]
        L[lang] = {'first': item(LN.INTRO[lang]['first']), 'back': [item(t) for t in LN.INTRO[lang]['back']],
                   'steps': [[s[lang][0], *item(s[lang][1])] for s in LN.STEPS], 'ui': LN.UI[lang]}
    if miss:
        print(f'cabals_mandy: {len(miss)} falas sem gravação (rode scripts/mandy_tts.py en|pt): {miss[:2]}')
    S = [{k: s[k] for k in ('id', 'sel', 'pose', 'tab') if k in s} for s in LN.STEPS]
    return {'L': L, 'S': S, 'B': B}


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'cabals_mandy: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    src = open(os.path.join(ROOT, 'scripts', 'cabals_mandy.js'), encoding='utf-8').read()
    src = src.split('*/', 1)[1] if src.startswith('/*') else src   # o cabeçalho fica só no arquivo-fonte
    data = json.dumps(build_data(html), ensure_ascii=False, separators=(',', ':'))
    once('</style>', CSS + '</style>')
    once('function P(e,t,n=!0,a){', MARK + 'const NXCMD=' + data + ';' + src + 'function P(e,t,n=!0,a){')
    # uma vez a cada abertura do site: a Mandy no lugar do quadro MODO DETETIVE (que só aparecia na 1ª visita)
    once('NXCB.st.g||setTimeout(()=>nxcbGuide(1),500)', 'setTimeout(nxcmIntro,420)')
    # botão "? TUTORIAL" ao lado do "‹ NEXORA"
    once('<button class="cb-back" data-a="back"></button>',
         '<div class="cb-brow"><button class="cb-back" data-a="back"></button><button class="cb-help" data-a="tour"></button></div>')
    once('if(a==="back")return nxcbClose();', 'if(a==="back")return nxcbClose();if(a==="tour")return nxcmTour(0);')
    once('el.querySelector(".cb-back").textContent=nxcbT("back");', 'el.querySelector(".cb-back").textContent=nxcbT("back");nxcmHelp(el);')
    # ao sair da NEXORA CABALS, a Mandy some junto (e para de falar)
    once('function nxcbClose(){if(!NXC.on)return;', 'function nxcbClose(){if(!NXC.on)return;nxcmEnd(1);')
    return html
