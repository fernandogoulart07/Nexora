"""O filtro da NEXORA · a Mandy analisa as carteiras e escolhe os tokens (site real gravado quadro a quadro, relógio virtual).
Dados reais da rodada de 19/12/2026 (data/nexora_token_radar.json, 00:45 UTC): 482 candidatos → 39 aprovados no filtro, 443 fora.
Carteiras: 1.122 da Robinhood analisadas em 30 dias, 139 no mapa (frase pública do próprio site).
Regra do segredo (Fase V): só as categorias que a ficha do token já mostra (✓/✕), nenhum número de corte, peso ou nota.
Caminho: terminal da Mandy → MAPA DE BOLHAS → TOP CARTEIRAS (varredura) → camada do filtro sobre o mapa (482 tokens reais,
carimbados pelos motivos do site) → RADAR (os 39) → fim. As janelas `vo` saem do timeline.py."""
import os, sys
FPS = 30
LANG = os.environ.get('NXLANG', 'pt')
NAME = {'pt': 'NEXORA-Filtro-Mandy', 'en': 'NEXORA-Filter-Mandy'}[LANG]

SAY = {
    'pt': [
        "Quatrocentos e oitenta e dois tokens entraram no meu radar. Só trinta e nove passaram. Vem ver por quê.",
        "Eu começo pelas carteiras: mil cento e vinte e duas, trinta dias de operações na Robinhood.",
        "Robôs, grupos coordenados e quem está no prejuízo saem. Cento e trinta e nove ficam no mapa.",
        "O que elas compram, junto com os tokens novos da rede, vira candidato.",
        "Sem liquidez, sem volume, ninguém comprando na última hora? Fora.",
        "Contrato com armadilha ou volume de robô? Fora também.",
        "E a regra mais dura: o dev nunca pode ter vendido. Nem um centavo.",
        "Sobraram trinta e nove. Os outros quatrocentos e quarenta e três ficaram de fora.",
        "Isso não é sinal de compra. É por onde eu começo a olhar.",
    ],
    'en': [
        "Four hundred eighty-two tokens hit my radar. Only thirty-nine made it through. Let me show you why.",
        "I start with the wallets: one thousand one hundred twenty-two, thirty days of trades on Robinhood.",
        "Bots, coordinated groups and wallets in the red are out. One hundred thirty-nine stay on the map.",
        "What they buy, plus the new tokens on the chain, becomes a candidate.",
        "No liquidity, no volume, nobody buying in the last hour? Out.",
        "A contract with a trap, or bot volume? Out too.",
        "And the hardest rule: the dev can never have sold. Not a single cent.",
        "Thirty-nine left. The other four hundred forty-three stayed out.",
        "This is not a buy signal. It's where I start looking.",
    ],
}[LANG]
SCENES = [dict(n=i + 1, vo=(0, 99), say=s) for i, s in enumerate(SAY)]

VOICES = dict(
    en=dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2'),
    pt=dict(id='cgSgspJ2msm6clMCkdW9', name='Jessica', model='eleven_multilingual_v2',
            sts=dict(src_id='GDzHdQOi6jjf8zaXhCYD', src_name='Raquel', model='eleven_multilingual_sts_v2',
                     settings=dict(stability=0.5, similarity_boost=0.8, style=0.1))),
)
VOICE = VOICES[LANG]
TAKES = {n: LANG for n in range(1, 10)}
SPEEDS = {LANG: 1.0}
PAUSES = {}
DURATION = 99.0
# janelas reais (escritas pelo timeline.py, uma por idioma)
import json as _j
try:
    _W = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio', f'windows_{LANG}.json')))
    for _s in SCENES: _s['vo'] = tuple(_W[str(_s['n'])])
    DURATION = _W['_dur']
except FileNotFoundError:
    pass
FRAMES = int(round(DURATION * FPS))
