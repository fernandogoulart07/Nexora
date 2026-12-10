"""Mandy fala a sua língua · roteiro e janelas (fonte única para voz, timeline, legendas e áudio).
Terminal da Mandy em inglês → toque no globo da barra de cima (o mesmo menu e a mesma tela "LOADING LANGUAGE" do site)
→ a Mandy confirma em português com a frase que o site usa e mostra uma carteira → um globo com os idiomas que vêm aí,
cada um com um "oi" da Mandy na língua. Dados da carteira simulados, rotulados na tela."""
FPS = 30
DURATION = 32.0
FRAMES = 960
NAME = 'NEXORA-Mandy-Speaks-Your-Language-32s'
TITLE = 'NEXORA · Mandy speaks your language · English → Português → more soon'
LANG = 'en'

# v = voz (VOICES), lang = idioma para conferir a pronúncia no Scribe
SCENES = [
    dict(n=1, vo=(0.90, 3.45), mode='onscreen', pose='listening', v='en', lang='eng', say="Hi, I'm Mandy, your NEXORA guide."),
    dict(n=2, vo=(3.75, 6.60), mode='onscreen', pose='listening', v='en', lang='eng', say='Want me in another language? Just tap the globe.'),
    dict(n=3, vo=(8.70, 11.20), mode='onscreen', pose='listening', v='pt', lang='por', say='Pronto! Agora a NEXORA está em português.'),
    dict(n=4, vo=(13.75, 17.60), mode='onscreen', pose='listening', v='pt', lang='por', say='Aqui está essa carteira. O score e as posições estão na tela.'),
    dict(n=5, vo=(17.95, 21.00), mode='onscreen', pose='listening', v='pt', lang='por', say='E em breve, a NEXORA chega a mais países.'),
    dict(n=6, vo=(21.30, 22.00), mode='onscreen', pose='listening', v='en', lang='spa', say='¡Hola!', ctx='¿Qué tal? Bienvenidos a NEXORA.'),
    dict(n=7, vo=(22.50, 23.30), mode='onscreen', pose='listening', v='en', lang='fra', say='Bonjour !', ctx='Bienvenue sur NEXORA, mes amis.'),
    dict(n=8, vo=(23.70, 24.40), mode='onscreen', pose='listening', v='en', lang='deu', say='Hallo!', ctx='Willkommen bei NEXORA, meine Freunde.'),
    dict(n=9, vo=(24.90, 25.80), mode='onscreen', pose='listening', v='en', lang='jpn', say='こんにちは！', ctx='NEXORAへようこそ。'),
    dict(n=10, vo=(26.10, 27.10), mode='onscreen', pose='listening', v='en', lang='kor', say='안녕하세요!', ctx='NEXORA에 오신 것을 환영합니다.'),
    dict(n=11, vo=(28.30, 29.00), mode='onscreen', pose='wave', v='en', lang='ita', say='Ciao!', ctx='Benvenuti su NEXORA, amici.'),
]

# inglês e as saudações: Brittney (a voz da Mandy). Português: Jessica com pronúncia brasileira garantida
# (gravado pela Raquel, brasileira nativa, e convertido para o timbre da Jessica, como no site).
VOICES = dict(
    en=dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2'),
    pt=dict(id='cgSgspJ2msm6clMCkdW9', name='Jessica', model='eleven_multilingual_v2',
            sts=dict(src_id='GDzHdQOi6jjf8zaXhCYD', src_name='Raquel', model='eleven_multilingual_sts_v2',
                     settings=dict(stability=0.5, similarity_boost=0.8, style=0.1))),
)
VOICE = VOICES['en']
SPEEDS = {'a': 1.0, 'b': 0.95, 'c': 1.05}
TAKES = {1: 'a', 2: 'a', 3: 'a', 4: 'a', 5: 'b', 6: 'a', 7: 'a', 8: 'b', 9: 'a', 10: 'a', 11: 'a'}   # 5a dizia "Nezora", 8a dizia "Hello"
PAUSES = {}
