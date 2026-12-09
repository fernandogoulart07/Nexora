"""Cabals · Um padrão que vale revisar · versão em português do Brasil (mesmas janelas de imagem do filme em inglês)."""
FPS = 30
DURATION = 62.0
FRAMES = 1860
NAME = 'NEXORA-Cabals-Conceito-Base-Robinhood-PT'
TITLE = 'NEXORA · Cabals · Prévia de conceito com dados simulados (Base e Robinhood Chain)'
LANG = 'pt'
SRT = 'pt-BR'

SCENES = [
    dict(n=1, img=(0.00, 5.80), vo=(0.50, 5.40), mode='onscreen',
         say='Seis carteiras entraram cedo em três lançamentos simulados. Repare no tempo delas.'),
    dict(n=2, img=(5.80, 13.60), vo=(6.35, 12.90), mode='vo',
         say='Imagine uma tela de cabalas na Nexora. Comece com doze carteiras em duas redes.'),
    dict(n=3, img=(13.60, 21.70), vo=(14.10, 20.95), mode='vo',
         say='O lançamento A tem sete entradas na janela destacada. Siga cada carteira.'),
    dict(n=4, img=(21.70, 29.70), vo=(22.35, 28.95), mode='vo',
         say='O lançamento B troca um endereço desse grupo inicial. Seis códigos se repetem.'),
    dict(n=5, img=(29.70, 37.60), vo=(30.30, 36.80), mode='vo',
         say='O lançamento C troca de novo o endereço extra. As mesmas seis continuam alinhadas.'),
    dict(n=6, img=(37.60, 47.20), vo=(38.20, 45.95), mode='onscreen',
         say='Esse tempo repetido marca um grupo que vale revisar. Eu começaria abrindo os registros de swap.'),
    dict(n=7, img=(47.20, 55.40), vo=(47.65, 54.30), mode='vo',
         say='Selecione uma carteira para ver o tempo de entrada e os lançamentos que geraram o alerta.'),
    dict(n=8, img=(55.40, 62.00), vo=(55.85, 60.30), mode='onscreen',
         say='Se a gente construir isso, que evidência você ia querer ver depois?'),
]

# Jessica com sotaque brasileiro garantido: a fala é gravada pela Raquel (brasileira nativa) e convertida para o timbre da Jessica
VOICE = dict(id='cgSgspJ2msm6clMCkdW9', name='Jessica', model='eleven_multilingual_v2',
             sts=dict(src_id='GDzHdQOi6jjf8zaXhCYD', src_name='Raquel', model='eleven_multilingual_sts_v2',
                      settings=dict(stability=0.5, similarity_boost=0.8, style=0.1)))
SPEEDS = {'a': 1.0, 'b': 0.9, 'c': 1.0, 'd': 0.9, 'e': 0.8, 'f': 0.9, 'g': 0.9, 'h': 0.9}
TAKES = {1: 'a', 2: 'h', 3: 'c', 4: 'a', 5: 'b', 6: 'b', 7: 'e', 8: 'e'}
PAUSES = {8: {'isso,': 0.2}}
