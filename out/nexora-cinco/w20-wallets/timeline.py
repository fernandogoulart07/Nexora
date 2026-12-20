"""NEXORA · Top Wallets · tempos (fonte única para a imagem e o som) → tl.json. 120 BPM: batida = 0,5 s, compasso = 2 s.
Cortes na batida: 1,0 (ato 1: o site, trava no 01 TOP WALLETS), 3,5 (ato 2: a tabela das carteiras pontuadas, uma linha por
batida, carimbo SCORED em 6,5), 7,75–8,0 (silêncio seco com zoom brusco na carteira #1), 8,0 (queda: a carteira aberta e a nota
contando), 9,0 (os números dela, um a cada meia batida), 10,0 (os tokens ligados, um a cada semicolcheia), 11,0 (AO VIVO: o que
ela acabou de fazer), 12,0 (assinatura SCORE · OPEN · WATCH). Dados simulados (carteiras e tokens fictícios).
Fala da Mandy (opcional): grave com ../common/short_vo.py PASTA "texto" --tag=a e ponha VO_TAKE = 'a'. Com fala, DUR = 15,5."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
VO_TAKE = None          # 'a' depois de gravar audio/vo_a.wav + audio/vo_a.json
VO_AT = 12.75           # a fala começa aqui (na assinatura; termine pelo menos 0,4 s antes do fim)
DUR = 15.5 if VO_TAKE else 14.5; FPS = 30
E = dict(
    logo=(0.0, 1.0), zoom1=(0.78, 1.04),
    site=(1.0, 3.5), menu=(1.1, 1.6), lock=2.0, cur1=(2.45, 2.9), click1=3.0, zoom2=(3.0, 3.5),
    act=(3.5, 8.0), head=(3.6, 7.6), checks=(4.5, 5.0, 5.5, 6.0), stamp=6.5, build=6.5, zoom3=(7.75, 8.0),
    drop=(8.0, 9.0, 10.0), score=(8.1, 8.7), stats=(9.0, 9.25, 9.5), toks=(10.0, 10.125, 10.25, 10.375), net=11.0, whip2=(11.75, 12.0),
    end=(12.0, DUR), words=(12.0, 12.5, 13.0), foot=round(DUR - 1.2, 2), out=(round(DUR - .35, 2), DUR),
)
# tremida (+ aberração cromática) em cada pancada: (tempo, força)
HITS = [(0.0, 1.0), (E['lock'], .25), (E['act'][0], .6), (E['stamp'], .8), (E['drop'][0], 1.0), (E['drop'][1], .35),
        (E['drop'][2], .35), (E['stats'][1], .15), (E['stats'][2], .15), (E['net'], .5), (E['end'][0], .7)]
# efeitos do site (picos: swoosh 0,23 s depois do início, rise 1,86 s, token 0,15 s, pulse 0,11 s, wallet 0,05 s, swell 3,0 s)
SFX = [dict(t=0.0, k='pulse'), dict(t=.76, k='swoosh'), dict(t=E['lock'], k='token'), dict(t=E['zoom2'][0], k='swoosh'),
       dict(t=E['act'][0], k='wallet'), dict(t=round(E['drop'][0] - 1.86, 2), k='rise'), dict(t=E['stamp'], k='wallet'),
       dict(t=E['checks'][-1] + 1.25, k='token'), dict(t=E['zoom3'][0], k='swoosh'), dict(t=E['drop'][0], k='pulse'),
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
