"""Mandy · idiomas (o final do filme de 32 s, sozinho) · roteiro e janelas.
Globo dos idiomas: a Mandy começa a frase em inglês ("Hi! I already speak English,") e termina em português
("…e português!"): os dois primeiros idiomas, já disponíveis. Depois "em breve, mais países" e um "oi" em cada língua
que vem aí. Fim com o aceno ("Ciao!") e a marca. As saudações são as mesmas tomadas do filme de 32 s (w32-lang)."""
FPS = 30
DURATION = 19.0
FRAMES = 570
NAME = 'NEXORA-Mandy-Languages-19s'
TITLE = 'NEXORA · Mandy speaks your language · English and Português first, more soon'
LANG = 'en'

SCENES = [
    dict(n=1, vo=(0.80, 2.60), mode='onscreen', pose='listening', v='en', lang='eng', say="Hi! I already speak English,", ctx='and Portuguese!'),
    dict(n=2, vo=(2.85, 6.60), mode='onscreen', pose='listening', v='pt', lang='por', say='e português! E em breve, a NEXORA chega a mais países.',
         prev='Oi! Eu já falo inglês,'),
    dict(n=3, vo=(7.20, 7.90), mode='onscreen', pose='listening', v='en', lang='spa', say='¡Hola!'),
    dict(n=4, vo=(8.40, 9.20), mode='onscreen', pose='listening', v='en', lang='fra', say='Bonjour !'),
    dict(n=5, vo=(9.60, 10.30), mode='onscreen', pose='listening', v='en', lang='deu', say='Hallo!'),
    dict(n=6, vo=(10.80, 11.70), mode='onscreen', pose='listening', v='en', lang='jpn', say='こんにちは！'),
    dict(n=7, vo=(12.00, 13.00), mode='onscreen', pose='listening', v='en', lang='kor', say='안녕하세요!'),
    dict(n=8, vo=(14.20, 14.90), mode='onscreen', pose='wave', v='en', lang='ita', say='Ciao!'),
]
VOICES = dict(
    en=dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2'),
    pt=dict(id='cgSgspJ2msm6clMCkdW9', name='Jessica', model='eleven_multilingual_v2',
            sts=dict(src_id='GDzHdQOi6jjf8zaXhCYD', src_name='Raquel', model='eleven_multilingual_sts_v2',
                     settings=dict(stability=0.5, similarity_boost=0.8, style=0.1))),
)
VOICE = VOICES['en']
SPEEDS = {'a': 1.0, 'b': 0.95, 'c': 1.05}
# 3–8: tomadas do w32-lang (vo6_a, vo7_a, vo8_b, vo9_a, vo10_a, vo11_a), copiadas com o número novo
TAKES = {1: 'b', 2: 'a', 3: 'a', 4: 'a', 5: 'b', 6: 'a', 7: 'a', 8: 'a'}
PAUSES = {}
