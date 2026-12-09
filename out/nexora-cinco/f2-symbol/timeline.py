"""Same Symbol · timeline única: eventos ancorados nas palavras da voz final, legendas (SRT) e eventos de som."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import tlib

S, V = tlib.load(D)
w = tlib.Words(V['words'])
# contratos públicos de WETH (conferidos: 42 caracteres, 0x + 40 hexadecimais)
FX = dict(base=dict(net='BASE', id=8453, ca='0x4200000000000000000000000000000000000006'),
          hood=dict(net='ROBINHOOD CHAIN', id=4663, ca='0x0Bd7D308f8E1639FAb988df18A8011f41EAcAD73'))
for k, v in FX.items():
    assert len(v['ca']) == 42 and v['ca'][:2] == '0x' and all(c in '0123456789abcdefABCDEF' for c in v['ca'][2:]), (k, v)
    v['short'] = v['ca'][:6] + '…' + v['ca'][-4:]
assert FX['base']['short'] == '0x4200…0006' and FX['hood']['short'] == '0x0Bd7…AD73'
CUES = [
    (1, 'Both', 'WETH.', 'Both cards say WETH.'),
    (1, "Let's", 'details.', "Let's open the details."),
    (2, 'Open', 'card.', 'Open the Base card.'),
    (2, 'The', 'here.', 'The network and token contract\nare right here.'),
    (3, 'Switch', 'Chain.', 'Switch to Robinhood Chain.'),
    (3, 'WETH', 'network.', 'WETH has its own contract\non this network.'),
    (4, 'When', 'together.', 'When I open a token, I read\nthe network and contract together.'),
    (5, 'Copy', 'inspecting.', "Copy the address from the card\nfor the network you're inspecting."),
    (6, 'Which', 'first?', 'Which detail do you check first?'),
]
cues = tlib.build_cues(V['words'], CUES)
E = dict(
    # 1 · em quadro: dois cartões quase alinhados; só o símbolo aparece durante o giro
    cards1=(0.0, .9), turn=(.55, 2.05), sym=w(1, 'WETH') - .05, v1end=w(1, 'details', end=True), go2=(5.25, 6.0),
    # 2 · Base: rede e contrato; a luz percorre símbolo → rede → endereço
    ins2=(5.7, 6.9), litSym=(6.4, 7.1), tag2=w(2, 'Base') - .1, litTag=(w(2, 'Base'), w(2, 'card', end=True)),
    ca2=w(2, 'token') - .05, litCa=(w(2, 'contract'), w(2, 'here', end=True) + .3),
    # 3 · Robinhood Chain: uma borda gira e encaixa na outra
    hinge=(12.95, 14.25), tag3=w(3, 'Robinhood') + .05, ca3=w(3, 'contract') - .2, litCa3=(w(3, 'contract'), w(3, 'network', end=True) + .3),
    # 4 · em quadro: Mandy entre os cartões; o foco volta ao rosto em "together"
    m4=(19.85, 20.7), cmp4=(w(4, 'read'), w(4, 'contract', end=True)), focus4=(w(4, 'together') - .05, w(4, 'together') + .55), out4=(28.4, 29.0),
    # 5 · usar a interface: COPY CONTRACT → COPIED; volta curta da câmera
    ins5=(28.6, 29.6), btn5=w(5, 'Copy') - .1, tap5=w(5, 'card') + .05, copied=w(5, 'card') + .2, orbit=(w(5, 'network'), 35.6), side=(29.4, 30.6),
    # 6 · em quadro: pergunta; o reflexo vira uma faixa branca e o logo
    m6=(36.9, 37.6), v6end=w(6, 'first', end=True), down6=(w(6, 'first', end=True) + .35, w(6, 'first', end=True) + 1.35),
    glint=(42.05, 42.95), band=(42.55, 43.35), lockup=(43.25, 43.9),
)
SFX = [dict(t=E['cards1'][0] + .15, k='glass', pan=-.2), dict(t=E['turn'][0] + .1, k='turn'), dict(t=E['sym'], k='sym'),
       dict(t=E['go2'][0], k='move'), dict(t=E['litSym'][0], k='lit', m=84), dict(t=E['tag2'], k='tag', m=86), dict(t=E['ca2'], k='band'),
       dict(t=E['hinge'][0] + .05, k='hinge'), dict(t=E['hinge'][1] - .1, k='seat'), dict(t=E['tag3'], k='tag', m=81), dict(t=E['ca3'], k='band'),
       dict(t=E['m4'][0], k='move'), dict(t=E['focus4'][0], k='focus'),
       dict(t=E['ins5'][0] + .2, k='move'), dict(t=E['btn5'], k='lit', m=88), dict(t=E['tap5'], k='copy'), dict(t=E['copied'], k='copied'),
       dict(t=E['orbit'][0], k='orbit'), dict(t=E['m6'][0], k='move'), dict(t=E['down6'][0], k='glass', pan=.2),
       dict(t=E['glint'][0], k='glint'), dict(t=E['lockup'][0], k='lockup')]
SFX.sort(key=lambda d: d['t'])
tlib.save(D, S, V, cues, E, SFX, extra=dict(fx=FX))
