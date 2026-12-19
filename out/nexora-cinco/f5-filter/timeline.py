"""The Filter · 39 of 482 · timeline única: dados reais do funil (conferidos), eventos ancorados nas palavras da voz final,
legendas (SRT), efeitos do site e as tomadas do Grok disponíveis (grok/frames/<nome>/)."""
import collections, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import tlib

ROOT = os.path.abspath(os.path.join(D, '..', '..', '..'))
S, V = tlib.load(D)
w = tlib.Words(V['words'])

# ---------------------------------------------------------------- dados do funil (rodada do radar de 19/12/2026)
R = json.load(open(os.path.join(ROOT, 'data', 'nexora_token_radar.json')))
assert R['chain'] == 'robinhood' and R['observedAt'].startswith('2026-12-19T00:45')
MARKET = {'NO_BUYS_LAST_60_MIN', 'VOLUME_6H_LOW', 'VOLUME_24H_LOW', 'LOW_ACTIVITY_6H', 'VALUATION_BELOW_MIN', 'LIQUIDITY_TO_VALUATION_LOW',
          'LIQUIDITY_BELOW_MIN', 'PRICE_COLLAPSE', 'WASH_TRADING', 'NO_VALUATION', 'DRAWDOWN_ABOVE_MAX'}
CONTRACT = {'TRANSFER_PAUSABLE', 'UPGRADEABLE_PROXY', 'CREATOR_MADE_HONEYPOTS', 'BLACKLIST', 'MINTABLE_BY_OWNER', 'TAX_MODIFIABLE'}
SELLERS = {'FEW_TRADERS', 'FEW_INDEPENDENT_SELLERS'}
DEV = {'DEV_SOLD', 'DEV_SHARED_DEPLOYER', 'DEV_CONTROLS_LIQUIDITY'}
STAGES = [MARKET, CONTRACT, SELLERS, DEV]
toks = R['tokens']
allr = set().union(*[set(t.get('gateReasons') or []) for t in toks])
assert allr <= MARKET | CONTRACT | SELLERS | DEV, allr - (MARKET | CONTRACT | SELLERS | DEV)


def stage(t):
    rs = set(t.get('gateReasons') or [])
    for i, st in enumerate(STAGES):
        if rs & st:
            return i
    return 4


st = [stage(t) for t in toks]
left = [len(toks)] + [sum(1 for s in st if s > i) for i in range(4)]
assert left == [482, 75, 52, 51, 39], left
assert sum(1 for t in toks if t.get('gate') and not t.get('gateReasons')) == 39
mk = [t for t, s in zip(toks, st) if s > 0]                      # os 75 que passaram no mercado
cnt = collections.Counter(r for t in toks for r in (t.get('gateReasons') or []))
cnt75 = collections.Counter(r for t in mk for r in (t.get('gateReasons') or []))
assert cnt['NO_BUYS_LAST_60_MIN'] == 325 and cnt['VOLUME_6H_LOW'] == 324 and cnt['VOLUME_24H_LOW'] == 301
assert cnt['VALUATION_BELOW_MIN'] == 193 and cnt['LIQUIDITY_BELOW_MIN'] == 52
assert cnt75['DEV_SOLD'] == 20 and cnt['DEV_SOLD'] == 20 and cnt75['DEV_SHARED_DEPLOYER'] == 9 and cnt75['DEV_CONTROLS_LIQUIDITY'] == 3
G = R['gate']
assert (G['minFdv'], G['minLiquidity'], G['minVolume24h'], G['minSellers'], G['minTraders']) == (5000, 2000, 5000, 8, 15)
# uma bolha por token: etapa em que caiu (0 mercado … 3 dev, 4 passou) e tamanho pelo valor (log do FDV); nenhum nome
tok = []
for t, s in zip(toks, st):
    v = t.get('fdv') or t.get('marketCap') or 0
    import math
    sz = 0.0 if v <= 0 else max(0.0, min(1.0, (math.log10(v) - 3.0) / 3.5))
    tok.append([s, round(sz, 3)])
FX = dict(left=left, tok=tok,
          market=[['NO BUYS IN THE LAST HOUR', cnt['NO_BUYS_LAST_60_MIN']], ['6H VOLUME TOO LOW', cnt['VOLUME_6H_LOW']],
                  ['24H VOLUME UNDER $5K', cnt['VOLUME_24H_LOW']], ['VALUE UNDER $5K', cnt['VALUATION_BELOW_MIN']],
                  ['LIQUIDITY UNDER $2K', cnt['LIQUIDITY_BELOW_MIN']]],
          contract=sum(1 for s in st if s == 1), sellers=sum(1 for s in st if s == 2),
          dev=[['DEV SOLD', cnt75['DEV_SOLD']], ['LAUNCH-BOT DEPLOYER', cnt75['DEV_SHARED_DEPLOYER']],
               ['DEV CONTROLS LIQUIDITY', cnt75['DEV_CONTROLS_LIQUIDITY']]],
          snap='19 DEC 2026 · 00:45 UTC')
print('funil', left, '· mercado', FX['market'][:2], '· dev', FX['dev'])

# ---------------------------------------------------------------- legendas
CUES = [
    (1, 'Every', 'Chain.', 'Every day, more than a hundred new tokens\nstart trading on Robinhood Chain.'),
    (2, 'In', 'eighty-two.', 'In one scan, our radar caught 482.'),
    (2, 'We', 'filter.', 'We ran every one through the same filter.'),
    (3, 'Most', 'dead.', 'Most were already dead.'),
    (3, 'No', 'volume.', 'No buys in the last hour. No real volume.'),
    (3, 'Nothing', 'into.', 'Nothing to sell into.'),
    (4, 'Then', 'contract.', 'Then we open the contract.'),
    (4, 'Honeypots.', 'traps.', 'Honeypots. Hidden taxes. Owner traps.'),
    (5, 'And', 'bots.', 'And real wallets must be able to sell.\nNot bots.'),
    (6, 'One', 'bends.', 'One rule never bends.'),
    (6, 'If', 'cent,', 'If the developer sold, even one cent,'),
    (6, 'the', 'Forever.', 'the token is out. Forever.'),
    (7, 'Thirty-nine', 'it.', '39 made it.'),
    (7, 'Not', 'watching.', 'Not a buy signal.\nJust the short list worth watching.'),
]
cues = tlib.build_cues(V['words'], CUES)

# ---------------------------------------------------------------- tomadas do Grok disponíveis (quadros já tratados, 30 qps)
GROK = {}
for sc in S.SCENES:
    g = sc.get('grok')
    fd = os.path.join(D, 'grok', 'frames', g or '-')
    if g and os.path.isdir(fd):
        n = len([f for f in os.listdir(fd) if f.endswith('.jpg')])
        meta = json.load(open(os.path.join(fd, 'meta.json'))) if os.path.exists(os.path.join(fd, 'meta.json')) else {}
        if n: GROK[g] = dict(n=n, **meta)
print('tomadas do Grok:', GROK or 'nenhuma (cenas substitutas)')

E = dict(
    # 1 · lançamentos (Grok A ou substituta): data da rodada no canto
    date1=(1.0, 2.6), out1=(5.55, 6.0),
    # 2 · o enxame: as 482 bolhas, contador sobe junto de "four hundred eighty-two"
    in2=(6.0, 7.2), count2=(w(2, 'four') - .1, w(2, 'eighty-two.', end=True)), funnel2=w(2, 'We'), filt2=w(2, 'filter.'),
    # 3 · filtro de mercado: a linha varre o enxame; as reprovadas apagam e caem; 482 → 75
    sweep3=(w(3, 'Most') - .15, w(3, 'into.', end=True) + .3), chip3=[w(3, 'No', 0), w(3, 'No', 0) + .45, w(3, 'No', 1), w(3, 'Nothing'), w(3, 'Nothing') + .45],
    count3=(w(3, 'dead.') - .2, w(3, 'into.', end=True) + .4), out3=(22.05, 22.5),
    # 4 · contrato (Grok B ou substituta): rótulos nas palavras; 75 → 52
    lab4=[w(4, 'Honeypots.'), w(4, 'Hidden'), w(4, 'Owner')], laser4=(23.0, 27.6), count4=(w(4, 'traps.') - .1, w(4, 'traps.', end=True) + .3),
    # 5 · a lista do filtro e os vendedores reais; 52 → 51
    in5=(28.5, 29.4), row5=w(5, 'real'), bots5=w(5, 'Not'), count5=(w(5, 'Not'), w(5, 'bots.', end=True)), out5=(34.1, 34.5),
    # 6 · o dev: Grok C (ou o caminho do token do dev) até "cent,"; depois as 12 caem; 51 → 39; carimbo no "Forever."
    # out6: o baque vem logo depois da palavra "out.", no silêncio
    rule6=w(6, 'One'), sold6=w(6, 'sold,'), cent6=w(6, 'cent,'), c2mg=w(6, 'cent,', end=True) + .1,
    out6=w(6, 'out.', end=True) + .02, count6=(w(6, 'out.', end=True) + .02, w(6, 'out.', end=True) + .8), forever6=w(6, 'Forever.'), gold6=(43.6, 45.4),
    # 7 · os 39 (Grok D ou a Mandy na frente das bolhas); tela do site no fim
    in7=(45.5, 46.1), n39=w(7, 'Thirty-nine'), nbs7=w(7, 'Not'), site7=(51.0, 53.0),
    lockup=(S.LOCKUP[0] + .1, S.LOCKUP[0] + .9),
)
SFX = [dict(t=0.0, k='hum'),   # zumbido ambiente do site (grave, não cobre a voz); o swell fica só no logo
       dict(t=E['in2'][0], k='swoosh'), dict(t=E['in2'][0] - 1.8, k='rise'),   # o riser chega ao pico no corte para a cena 2
       dict(t=E['sweep3'][0], k='swoosh')]
SFX += [dict(t=t, k='err') for t in E['chip3'][::2]]
SFX += [dict(t=E['count3'][1] - .1, k='pulse'), dict(t=E['out3'][0], k='swoosh')]
SFX += [dict(t=t, k='metal') for t in E['lab4']]   # 'tick' do site é quase inaudível (pico .003)
# pulse depois de "traps." (não cobre a palavra); 'wallet' = baque grave do carimbo FOREVER
SFX += [dict(t=E['count4'][1] - .25, k='pulse'), dict(t=E['in5'][0], k='swoosh'), dict(t=E['row5'], k='metal'), dict(t=E['bots5'], k='err'),
        dict(t=E['out5'][0], k='swoosh'), dict(t=E['sold6'], k='err'), dict(t=E['c2mg'], k='swoosh'), dict(t=E['out6'], k='pulse'),
        dict(t=E['forever6'], k='wallet'), dict(t=E['gold6'][0], k='chime'), dict(t=E['in7'][0], k='swoosh'), dict(t=E['site7'][0], k='swoosh'),
        dict(t=E['lockup'][0], k='swell')]
SFX.sort(key=lambda d: d['t'])
tlib.save(D, S, V, cues, E, SFX, extra=dict(fx=FX, grok=GROK, lockup=S.LOCKUP))
