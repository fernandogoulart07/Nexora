"""NEXORA · Radio · tempos (fonte única para a imagem e o som) → tl.json. 120 BPM: batida = 0,5 s, compasso = 2 s.
Cortes na batida: 1,0 (ato 1: o site, a rádio do topo abre o menu de estações), 3,5 (ato 2: a NEXORA FM por dentro, a Mandy
fala), 7,75–8,0 (silêncio seco), 8,0 (queda: uma estação por segundo), 11,0 (METAL + as 19 estações), 12,0 (assinatura).
Fala da Mandy: "NEXORA is fun! Pick a station and dance with me." (audio/vo_a), termina antes do clique em DANCE!."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
VO_TAKE = 'a'
VO_AT = 3.62            # 3,62 → 7,15; o clique em DANCE! é em 7,25
DUR = 15.5 if VO_TAKE else 14.5; FPS = 30
E = dict(
    logo=(0.0, 1.0), zoom1=(0.78, 1.04),
    site=(1.0, 3.5), cur0=(1.05, 1.4), click0=1.5, menu=(1.55, 1.95), lock=2.0, cur1=(2.45, 2.9), click1=3.0, zoom2=(3.0, 3.5),
    act=(3.5, 8.0), checks=(4.5, 5.0, 5.5, 6.0), build=6.5, cur2=(6.6, 7.05), stamp=7.25, tune=(7.3, 7.75), zoom3=(7.75, 8.0),
    drop=(8.0, 9.0, 10.0), net=11.0, whip2=(11.75, 12.0),
    end=(12.0, DUR), words=(12.0, 12.5, 13.0), foot=round(DUR - 1.2, 2), out=(round(DUR - .35, 2), DUR),
)
HITS = [(0.0, 1.0), (E['click0'], .2), (E['lock'], .25), (E['act'][0], .6), (E['stamp'], .6), (E['drop'][0], 1.0),
        (E['drop'][1], .4), (E['drop'][2], .4), (E['net'], .6), (E['end'][0], .7)]
SFX = [dict(t=0.0, k='pulse'), dict(t=.76, k='swoosh'), dict(t=E['lock'], k='token'), dict(t=E['zoom2'][0], k='swoosh'),
       dict(t=E['act'][0], k='wallet'), dict(t=round(E['drop'][0] - 1.86, 2), k='rise'), dict(t=E['stamp'], k='token'),
       dict(t=E['zoom3'][0], k='swoosh'), dict(t=E['drop'][0], k='pulse'), dict(t=E['drop'][1], k='wallet'),
       dict(t=E['drop'][2], k='token'), dict(t=round(E['net'] - .24, 2), k='swoosh'),
       dict(t=round(E['whip2'][0] - .03, 2), k='swoosh'), dict(t=E['end'][0], k='swell')]
tl = dict(fps=FPS, duration=DUR, frames=int(round(DUR * FPS)), E=E, hits=HITS, sfx=sorted(SFX, key=lambda d: d['t']), words=[])
srt = os.path.join(D, 'audio', 'subs.srt')
if VO_TAKE:
    VO = json.load(open(os.path.join(D, 'audio', f'vo_{VO_TAKE}.json')))
    tl['words'] = [dict(w=w, s=round(VO_AT + s, 3), e=round(VO_AT + e, 3)) for w, s, e in VO['words']]
    tl['vo'] = dict(file=f'audio/vo_{VO_TAKE}.wav', at=VO_AT)
    assert tl['words'][-1]['e'] <= E['stamp'] - .05, ('a fala passa do clique', tl['words'][-1]['e'])
elif os.path.exists(srt):
    os.remove(srt)
json.dump(tl, open(os.path.join(D, 'tl.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', DUR, 's ·', len(SFX), 'efeitos' + (f" · fala {tl['words'][0]['s']}–{tl['words'][-1]['e']}" if tl['words'] else ' · sem fala'))
