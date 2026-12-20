"""NEXORA · Mandy Signal · tempos (fonte única para a imagem e o som) → tl.json. 120 BPM: batida = 0,5 s, compasso = 2 s.
Cortes na batida: 1,0 (ato 1: o radar da Mandy varre os tokens; trava no token em 2,0), 3,5 (ato 2: por que passou, um dado
por batida, carimbo em 6,5, SEND em 7,25), 7,75–8,0 (silêncio seco), 8,0 · 8,5 · 9,0 (queda: X, Telegram e FOMO, um por
batida), 10,0 (a comunidade entra), 11,0 (o gráfico dispara), 12,0 (assinatura). Token, números do token e posts: fictícios.
Fala da Mandy (audio/vo_b = vo_a separada por vo_split.py): "Found one." na trava; "Sending it to the community." antes do SEND."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
VO_TAKE = 'b'
VO_AT = 2.2             # "Found one." 2,2–2,77 (logo depois do pico do efeito da trava) · "Sending it to the community." 5,66–7,15 (SEND em 7,25)
DUR = 15.5 if VO_TAKE else 14.5; FPS = 30
E = dict(
    logo=(0.0, 1.0), zoom1=(0.78, 1.04),
    site=(1.0, 3.5), rej=(1.25, 1.5, 1.75), lock=2.0, face=(1.85, 3.0), zoom2=(3.0, 3.5),
    act=(3.5, 8.0), head=(3.6, 7.6), checks=(4.5, 5.0, 5.5, 6.0), stamp=6.5, build=6.5, chans=(6.625, 6.75, 6.875), send=7.25,
    zoom3=(7.75, 8.0),
    drop=(8.0, 8.5, 9.0), comm=10.0, net=11.0, whip2=(11.75, 12.0),
    end=(12.0, DUR), words=(12.0, 12.5, 13.0), foot=round(DUR - 1.2, 2), out=(round(DUR - .35, 2), DUR),
)
HITS = [(0.0, 1.0), (E['lock'], .35), (E['act'][0], .6), (E['stamp'], .7), (E['send'], .5), (E['drop'][0], 1.0), (E['drop'][1], .4),
        (E['drop'][2], .4), (E['comm'], .5), (E['net'], 1.0), (E['end'][0], .7)]
SFX = [dict(t=0.0, k='pulse'), dict(t=.76, k='swoosh'), dict(t=E['lock'], k='token'), dict(t=E['zoom2'][0], k='swoosh'),
       dict(t=E['act'][0], k='wallet'), dict(t=round(E['drop'][0] - 1.86, 2), k='rise'), dict(t=E['stamp'], k='wallet'),
       dict(t=E['send'], k='token'), dict(t=E['zoom3'][0], k='swoosh'), dict(t=E['drop'][0], k='pulse'),
       dict(t=E['drop'][1], k='wallet'), dict(t=E['drop'][2], k='token'), dict(t=E['comm'], k='chime'),
       dict(t=round(E['net'] - 1.86, 2), k='rise'), dict(t=E['net'], k='pulse'),
       dict(t=round(E['whip2'][0] - .03, 2), k='swoosh'), dict(t=E['end'][0], k='swell')]
tl = dict(fps=FPS, duration=DUR, frames=int(round(DUR * FPS)), E=E, hits=HITS, sfx=sorted(SFX, key=lambda d: d['t']), words=[])
srt = os.path.join(D, 'audio', 'subs.srt')
if VO_TAKE:
    VO = json.load(open(os.path.join(D, 'audio', f'vo_{VO_TAKE}.json')))
    tl['words'] = [dict(w=w, s=round(VO_AT + s, 3), e=round(VO_AT + e, 3)) for w, s, e in VO['words']]
    tl['vo'] = dict(file=f'audio/vo_{VO_TAKE}.wav', at=VO_AT)
    assert tl['words'][-1]['e'] <= E['send'] - .05, ('a fala passa do SEND', tl['words'][-1]['e'])
elif os.path.exists(srt):
    os.remove(srt)
json.dump(tl, open(os.path.join(D, 'tl.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', DUR, 's ·', len(SFX), 'efeitos' + (f" · fala {tl['words'][0]['s']}–{tl['words'][-1]['e']}" if tl['words'] else ' · sem fala'))
