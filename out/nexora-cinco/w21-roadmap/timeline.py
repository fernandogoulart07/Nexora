"""NEXORA · Roadmap · tempos (fonte única para a imagem e o som) → tl.json. 120 BPM: batida = 0,5 s, compasso = 2 s.
Cortes na batida: 1,0 (o site: menu 05 ROADMAP), 3,5 (HUD e a tela do Roadmap: Mandy, 8 capítulos, ESCOLHER UMA PERGUNTA),
7,75–8,0 (silêncio seco), 8,0 (queda: uma pergunta por segundo, respondida na tela de verdade com o destaque dourado),
11,0 (8 capítulos · 36 perguntas), 12,0 (assinatura). Sem fala (as falas aparecem escritas). Dados simulados."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
VO_TAKE = None          # 'a' depois de gravar audio/vo_a.wav + audio/vo_a.json
VO_AT = 12.75           # a fala começa aqui (na assinatura; termine pelo menos 0,4 s antes do fim)
DUR = 15.5 if VO_TAKE else 14.5; FPS = 30
E = dict(
    logo=(0.0, 1.0), zoom1=(0.78, 1.04),
    site=(1.0, 3.5), menu=(1.1, 1.6), lock=2.0, cur1=(2.45, 2.9), click1=3.0, zoom2=(3.0, 3.5),
    act=(3.5, 8.0), hud=(3.5, 4.0), rm=4.0, bal=(4.3, 5.6), checks=tuple(round(4.25 + .25 * i, 3) for i in range(8)),
    btns=(5.5, 5.625, 5.75), cur2=(5.95, 6.35), stamp=6.5, build=6.5, qs=(6.75, 7.0, 7.25), cur3=(6.95, 7.35), click3=7.5,
    zoom3=(7.75, 8.0),
    drop=(8.0, 9.0, 10.0), net=11.0, whip2=(11.75, 12.0),
    end=(12.0, DUR), words=(12.0, 12.5, 13.0), foot=round(DUR - 1.2, 2), out=(round(DUR - .35, 2), DUR),
)
# tremida (+ aberração cromática) em cada pancada: (tempo, força)
HITS = [(0.0, 1.0), (E['lock'], .25), (E['act'][0], .6), (E['rm'], .4), (E['stamp'], .5), (E['click3'], .3), (E['drop'][0], 1.0), (E['drop'][1], .35),
        (E['drop'][2], .35), (E['net'], .5), (E['end'][0], .7)]
# efeitos do site (picos: swoosh 0,23 s depois do início, rise 1,86 s, token 0,15 s, pulse 0,11 s, wallet 0,05 s, swell 3,0 s)
SFX = [dict(t=0.0, k='pulse'), dict(t=.76, k='swoosh'), dict(t=E['lock'], k='token'), dict(t=E['zoom2'][0], k='swoosh'),
       dict(t=E['rm'], k='wallet'), dict(t=round(E['drop'][0] - 1.86, 2), k='rise'), dict(t=E['stamp'], k='token'),
       dict(t=E['click3'], k='token'), dict(t=E['zoom3'][0], k='swoosh'), dict(t=E['drop'][0], k='pulse'),
       dict(t=E['drop'][1], k='wallet'), dict(t=E['drop'][2], k='token'), dict(t=round(E['net'] - .24, 2), k='swoosh'),
       dict(t=round(E['whip2'][0] - .03, 2), k='swoosh'), dict(t=E['end'][0], k='swell')]
tl = dict(fps=FPS, duration=DUR, frames=int(round(DUR * FPS)), E=E, hits=HITS, sfx=sorted(SFX, key=lambda d: d['t']), words=[])
srt = os.path.join(D, 'audio', 'subs.srt')
if VO_TAKE:
    VO = json.load(open(os.path.join(D, 'audio', f'vo_{VO_TAKE}.json')))
    tl['words'] = [dict(w=w, s=round(VO_AT + s, 3), e=round(VO_AT + e, 3)) for w, s, e in VO['words']]
    tl['vo'] = dict(file=f'audio/vo_{VO_TAKE}.wav', at=VO_AT)
    assert tl['words'][-1]['e'] <= DUR - .4, ('a fala passa do fim', tl['words'][-1]['e'])
elif os.path.exists(srt):
    os.remove(srt)      # sem fala: legenda velha sairia como faixa no vídeo
json.dump(tl, open(os.path.join(D, 'tl.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', DUR, 's ·', len(SFX), 'efeitos' + (f" · fala {tl['words'][0]['s']}–{tl['words'][-1]['e']}" if tl['words'] else ' · sem fala'))
