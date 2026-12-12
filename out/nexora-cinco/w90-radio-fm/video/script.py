"""NEXORA RADIO FM · vídeo de apresentação da rádio (v1, 11/12/2026).
Terminal da rádio feito só para o vídeo (../terminal), a Mandy das animações do dono (../clips, montar.py --rgba-seq),
as estações do site tocando de verdade (motor do site), os efeitos sonoros reais do site e a voz da Brittney.
Ela fala como locutora: o nome de cada estação na troca, a abertura e o encerramento. As animações em que ela fala
(abertura, locutora, tchau) ainda não chegaram; quando chegarem, entram nos blocos de abertura e encerramento."""
FPS = 60
NAME = 'NEXORA-Radio-FM'
LANG = 'en'

SCENES = [
    dict(n=1, vo=(0, 99), say="You're tuned in to Nexora FM."),
    dict(n=2, vo=(0, 99), say="Lo-fi beats."),
    dict(n=3, vo=(0, 99), say="Synthwave!"),
    dict(n=4, vo=(0, 99), say="Deep house!"),
    dict(n=5, vo=(0, 99), say="Techno!"),
    dict(n=6, vo=(0, 99), say="Aku Aku Beat!"),
    dict(n=7, vo=(0, 99), say="Metal!"),
    dict(n=8, vo=(0, 99), say="Nexora FM. Nineteen stations, all original, made live in your browser."),
]
VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
TAKES = {**{n: 'a' for n in range(1, 9)}, 6: 'b'}   # 6: a tomada 'a' saiu corrida (0,7 s)
