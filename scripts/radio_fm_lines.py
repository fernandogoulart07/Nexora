"""Falas da Mandy-locutora na NEXORA FM (Fase D9 do CLAUDE.md): (inglês, português do Brasil).

Cada estação tem 4 falas, na ordem de NXR.st (scripts/radio.py):
  on    = anúncio quando a estação entra
  what  = explica o gênero (botão "O QUE É?")
  like  = diz se gosta (botão "VOCÊ GOSTA?")
  dance = chama a dança (botão "DANÇA!"; a Mandy troca para a animação de dança da estação)
Gerais: _hello (1ª visita), _back (volta), _bye (saindo), _idle (comentários de locutora de tempos em tempos),
_shuffle (aleatório).

Ao mudar um texto: python3 scripts/mandy_tts.py en  e  pt  (grava só o que falta) e rodar o build.
Regra do dono: português do Brasil, nunca de Portugal. Sem números escritos em português (a voz lê melhor por extenso).
"""

# chave de cada estação, na mesma ordem de NXR.st
KEYS = ['fm', 'lofi', 'synth', 'ambient', 'boombap', 'chillhop', 'jazz', 'house', 'techno', 'dnb', 'trap', 'citypop',
        'downtempo', 'chip', 'space', 'metal', 'aku', 'orch', 'ny']

ST = {
    'fm': {
        'on': ("This is NEXORA FM, the house station. The sound you hear when NEXORA wakes up.",
               "Essa é a NEXORA FM, a estação da casa. O som que toca quando a NEXORA acorda."),
        'what': ("NEXORA FM is our own ambient sound: warm chords, a deep bass and echoes that float around, nice and slow. Calm, but never sleepy.",
                 "A NEXORA FM é o nosso som ambiente: acordes quentes, um baixo grave e ecos que ficam flutuando, bem devagar. Calmo, mas sem dar sono."),
        'like': ("Do I like it? It's home. It was the first song I ever heard here, so yes, a lot.",
                 "Se eu gosto? É a minha casa. Foi a primeira música que eu ouvi aqui, então sim, muito."),
        'dance': ("Slow and smooth. Just sway with me.",
                  "Devagar e suave. Só balança comigo."),
    },
    'lofi': {
        'on': ("Lo-fi beats. Rainy window, warm coffee, deep focus.",
               "Lo-fi beats. Chuva na janela, café quente, foco total."),
        'what': ("Lo-fi is hip hop slowed down and softened on purpose: lazy drums with swing, jazzy chords and that vinyl crackle in the background. Made to stay out of your way.",
                 "Lo-fi é hip hop desacelerado e suavizado de propósito: bateria preguiçosa com swing, acordes de jazz e aquele chiado de vinil no fundo. Feito pra não atrapalhar."),
        'like': ("I love it. It's my work playlist. If I had a desk, this would be playing on it all day.",
                 "Eu amo. É a minha trilha de trabalho. Se eu tivesse uma mesa, isso tocaria nela o dia inteiro."),
        'dance': ("Lo-fi dance: eyes closed, head nod, tiny shoulder bounce. That's it.",
                  "Dança do lo-fi: olho fechado, cabeça no ritmo e um ombrinho de leve. Só isso."),
    },
    'synth': {
        'on': ("Synthwave. Neon lights, empty highway, nineteen eighty-something.",
               "Synthwave. Luz neon, estrada vazia, mil novecentos e oitenta e pouco."),
        'what': ("Synthwave is the eighties remembered by people who love them: analog synths, a pulsing bass, bright arpeggios and big drums. A movie soundtrack for a night drive.",
                 "Synthwave são os anos oitenta lembrados por quem ama aquela época: sintetizador analógico, baixo pulsando, arpejos brilhantes e bateria grandona. Trilha de filme pra dirigir de noite."),
        'like': ("Honestly? Yes. It makes me feel like the main character, even when I'm just reading charts.",
                 "Sinceramente? Gosto. Me faz sentir a protagonista do filme, mesmo quando eu só tô lendo gráfico."),
        'dance': ("Sunglasses on. Shoulders left, shoulders right. Drive!",
                  "Óculos escuros. Ombro pra esquerda, ombro pra direita. Acelera!"),
    },
    'ambient': {
        'on': ("Deep Ambient. No drums, just space. Breathe.",
               "Deep Ambient. Sem bateria, só espaço. Respira."),
        'what': ("Ambient music isn't made to be followed, it's made to surround you. Long chords that change slowly, little notes floating by, almost no rhythm. It turns a room into a place.",
                 "Música ambiente não é feita pra você acompanhar, é feita pra te envolver. Acordes longos que mudam devagar, notinhas passando, quase nenhum ritmo. Ela transforma um quarto num lugar."),
        'like': ("I like it for late nights. To be honest, it's a little too calm for dancing, but perfect for thinking.",
                 "Eu gosto pra madrugada. Sendo sincera, é calmo demais pra dançar, mas perfeito pra pensar."),
        'dance': ("Ambient dance? Very slow. Like floating underwater.",
                  "Dança ambiente? Bem devagar. Tipo flutuar debaixo d'água."),
    },
    'boombap': {
        'on': ("Boom Bap. Hard kick, hard snare, old school.",
               "Boom Bap. Bumbo seco, caixa seca, old school."),
        'what': ("Boom bap is the classic nineties hip hop beat. The name is the sound: boom is the kick, bap is the snare. Swinging drums, a heavy bass and short chopped chords, like a sample.",
                 "Boom bap é a batida clássica do hip hop dos anos noventa. O nome é o próprio som: boom é o bumbo, bap é a caixa. Bateria com swing, baixo pesado e acordes curtinhos, como um sample."),
        'like': ("I love it. It makes everything I say sound ten times cooler.",
                 "Eu amo. Faz tudo que eu falo parecer dez vezes mais estiloso."),
        'dance': ("Head nod on the snare. Boom, bap. Boom, bap. You got it.",
                  "Cabeça no tempo da caixa. Boom, bap. Boom, bap. Isso aí."),
    },
    'chillhop': {
        'on': ("Chillhop. Sunny afternoon, no rush.",
               "Chillhop. Tarde de sol, sem pressa nenhuma."),
        'what': ("Chillhop is lo-fi's sunnier cousin: the same relaxed hip hop drums, but with brighter jazz chords, a round bass and little melodies that pop in and out.",
                 "Chillhop é o primo mais ensolarado do lo-fi: a mesma bateria tranquila de hip hop, mas com acordes de jazz mais claros, um baixo redondo e melodias que aparecem e somem."),
        'like': ("Yes! It's the sound of a good day. I'd put this on when the charts are all green.",
                 "Sim! É o som de um dia bom. Eu colocaria isso com os gráficos todos no verde."),
        'dance': ("Little side steps, a snap on two and four. Easy.",
                  "Passinho pro lado e um estalo de dedo no dois e no quatro. Fácil."),
    },
    'jazz': {
        'on': ("Jazz Lounge. Low lights, walking bass.",
               "Jazz Lounge. Luz baixa, baixo caminhando."),
        'what': ("Lounge jazz is jazz with the volume down: a walking bass line, brushes on the snare, seventh chords and a lot of swing. It sounds like a hotel bar at midnight.",
                 "Jazz de lounge é jazz com o volume baixo: um baixo que caminha nota por nota, vassourinha na caixa, acordes com sétima e muito swing. Parece bar de hotel à meia-noite."),
        'like': ("I like it. It makes me feel very elegant, like I should be holding a drink instead of a wallet list.",
                 "Gosto. Me sinto muito elegante, como se eu devesse estar segurando uma taça em vez de uma lista de carteiras."),
        'dance': ("Finger snaps and a slow shoulder roll. Classy.",
                  "Estalo de dedo e o ombro rolando devagar. Chique."),
    },
    'house': {
        'on': ("Deep House. Feel that groove.",
               "Deep House. Sente só esse groove."),
        'what': ("Deep house is house music with soul: four kicks on the floor, claps on two and four, open hi-hats on the off-beat and warm, deep chords. It moves you without shouting.",
                 "Deep house é house com alma: quatro bumbos no chão, palmas no dois e no quatro, chimbal aberto no contratempo e acordes quentes e graves. Te faz mexer sem precisar gritar."),
        'like': ("This is one of my favorites. When the wallets start moving, this is what I hear.",
                 "Essa é uma das minhas favoritas. Quando as carteiras começam a se mexer, é isso que eu escuto."),
        'dance': ("Hands on your chest, find the kick, and groove!",
                  "Mão no peito, acha o bumbo e entra no groove!"),
    },
    'techno': {
        'on': ("Techno. Warehouse, three in the morning, no turning back.",
               "Techno. Galpão, três da manhã, sem volta."),
        'what': ("Techno is a machine that dances. A straight kick, crisp hi-hats and an acid bass line where the filter keeps opening and closing. It repeats on purpose, so your body takes over.",
                 "Techno é uma máquina que dança. Bumbo reto, chimbal seco e uma linha de baixo ácida em que o filtro fica abrindo e fechando. Repete de propósito, pro corpo assumir o controle."),
        'like': ("I like it a lot. It's pure focus with a heartbeat.",
                 "Gosto muito. É foco puro com batimento cardíaco."),
        'dance': ("Clap with me, on the beat. One, two, three, four!",
                  "Bate palma comigo, no tempo. Um, dois, três, quatro!"),
    },
    'dnb': {
        'on': ("Drum and Bass. Fast, deep and rolling.",
               "Drum and bass. Rápido, grave e rolando."),
        'what': ("Drum and bass runs at over a hundred and seventy beats per minute, but the bass moves at half speed. Broken drums on top, a huge low bass below. Fast and calm at the same time.",
                 "Drum and bass passa de cento e setenta batidas por minuto, mas o baixo anda na metade da velocidade. Bateria quebrada em cima, um baixo enorme embaixo. Rápido e calmo ao mesmo tempo."),
        'like': ("Yes, when I need energy. It's like coffee, but for your ears.",
                 "Gosto, quando preciso de energia. É tipo café, só que pro ouvido."),
        'dance': ("Half-time bounce! Your head goes slow, your feet go fast.",
                  "Balanço na metade do tempo! A cabeça vai devagar, o pé vai rápido."),
    },
    'trap': {
        'on': ("Trap. Heavy bass, rolling hi-hats.",
               "Trap. Grave pesado e chimbal rolando."),
        'what': ("Trap comes from Atlanta hip hop: a long 808 bass that slides down, the snare on beat three so it feels half-time, and fast hi-hat rolls. Dark, slow and heavy.",
                 "Trap vem do hip hop de Atlanta: um grave longo que escorrega pra baixo, a caixa no terceiro tempo, que dá a sensação de metade da velocidade, e rajadas rápidas de chimbal. Escuro, lento e pesado."),
        'like': ("I like it with the volume up. The bass hits me right in the chest.",
                 "Gosto com o volume alto. O grave bate direto no peito."),
        'dance': ("Lean back, arms loose, hit the snare. Easy with it.",
                  "Joga o corpo pra trás, braço solto e marca a caixa. Na manha."),
    },
    'citypop': {
        'on': ("City Pop. Tokyo at night, nineteen eighty-five.",
               "City Pop. Tóquio à noite, mil novecentos e oitenta e cinco."),
        'what': ("City pop is Japanese pop from the late seventies and the eighties: funky bass, bright electric piano, clean guitars and a bit of disco. The sound of a city that never sleeps.",
                 "City pop é o pop japonês do fim dos anos setenta e dos anos oitenta: baixo funkeado, piano elétrico brilhante, guitarra limpa e um pouco de disco. O som de uma cidade que não dorme."),
        'like': ("I adore it. It's happy and a little nostalgic, which is my favorite mix.",
                 "Eu adoro. É alegre e um pouco nostálgico, minha mistura favorita."),
        'dance': ("Disco point to the sky, then to the floor. Shine!",
                  "Dedo pro céu e depois pro chão, estilo disco. Brilha!"),
    },
    'downtempo': {
        'on': ("Downtempo. Slow down a little.",
               "Downtempo. Desacelera um pouquinho."),
        'what': ("Downtempo is electronic music in slow motion: a broken, relaxed beat, a deep bass and chords with echo. It grew up in the chill-out rooms of the nineties.",
                 "Downtempo é música eletrônica em câmera lenta: batida quebrada e relaxada, baixo grave e acordes com eco. Nasceu nas salas de chill-out dos anos noventa."),
        'like': ("I like it when I'm reviewing things. It keeps my mind clear.",
                 "Gosto quando tô revisando as coisas. Deixa a cabeça limpa."),
        'dance': ("Slow-motion dance. Everything at half speed. Very dramatic.",
                  "Dança em câmera lenta. Tudo na metade da velocidade. Bem dramático."),
    },
    'chip': {
        'on': ("Retro eight-bit. Insert coin!",
               "Retrô oito bits. Coloca uma ficha!"),
        'what': ("Eight-bit music is made the way old game consoles did it: square waves for the melody, a triangle wave for the bass and noise for the drums. Very few sounds, a lot of imagination.",
                 "Música de oito bits é feita do jeito dos videogames antigos: onda quadrada na melodia, onda triangular no baixo e ruído na bateria. Pouquíssimos sons e muita imaginação."),
        'like': ("I love it. It makes me want to collect coins and jump on things.",
                 "Eu amo. Me dá vontade de pegar moedinha e pular em cima das coisas."),
        'dance': ("Pixel dance! Robot arms, little jumps. Level up!",
                  "Dança de pixel! Braço de robô e pulinho. Subiu de nível!"),
    },
    'space': {
        'on': ("Space Drift. Leaving the atmosphere.",
               "Space Drift. Saindo da atmosfera."),
        'what': ("Space music is ambient pointed at the stars: huge chords that take seconds to fade in, high sparkles with echo and no drums at all. Time feels slower up here.",
                 "Música espacial é ambiente apontado pras estrelas: acordes enormes que levam segundos pra aparecer, brilhos agudos com eco e nenhuma bateria. Aqui em cima o tempo parece mais lento."),
        'like': ("I like it. It reminds me that charts are tiny compared to the universe.",
                 "Gosto. Me lembra que os gráficos são minúsculos perto do universo."),
        'dance': ("Zero gravity dance. Float, and spin very slowly.",
                  "Dança sem gravidade. Flutua e gira bem devagar."),
    },
    'metal': {
        'on': ("Metal! Turn it up!",
               "Metal! Aumenta isso!"),
        'what': ("This metal sounds like nineties sixteen-bit games: distorted guitars galloping in E minor, double kick drums and a guitar solo on top. Fast, loud and a little dramatic.",
                 "Esse metal tem o clima dos games de dezesseis bits dos anos noventa: guitarras distorcidas galopando em mi menor, bumbo duplo e um solo de guitarra por cima. Rápido, alto e meio dramático."),
        'like': ("Do I like it? I'm literally headbanging. Yes!",
                 "Se eu gosto? Eu tô literalmente batendo cabeça. Sim!"),
        'dance': ("Horns up! Headbang on three. One, two, three!",
                  "Chifrinho pra cima! Bate-cabeça no três. Um, dois, três!"),
    },
    'aku': {
        'on': ("Aku Aku Beat. Island break!",
               "Aku Aku Beat. Pausa na ilha!"),
        'what': ("This one's tropical: a wooden marimba, bongos, a shaker, funky bass, short brass hits and a whistle on the melody. A jungle adventure, made from scratch.",
                 "Essa é tropical: marimba de madeira, bongôs, chocalho, baixo funkeado, metais curtinhos e um assobio na melodia. Uma aventura na selva, feita do zero."),
        'like': ("I love it! It's impossible to stay still. Trust me, I tried.",
                 "Eu amo! É impossível ficar parada. Confia, eu tentei."),
        'dance': ("Island dance! Hips left, hips right, drum the air!",
                  "Dança da ilha! Quadril pra esquerda, quadril pra direita, batuca no ar!"),
    },
    'orch': {
        'on': ("Orchestral. Something epic is coming.",
               "Orquestral. Vem coisa épica por aí."),
        'what': ("This is a little orchestra played live: strings repeating a pattern, a choir, French horns, timpani and huge taiko drums. Then the violins take the melody. Pure movie trailer.",
                 "Isso é uma pequena orquestra tocada ao vivo: cordas repetindo um padrão, coro, trompas, tímpanos e taikôs enormes. Depois os violinos assumem a melodia. Puro trailer de filme."),
        'like': ("I like it when the stakes are high. It makes a token launch sound like a battle.",
                 "Gosto quando o momento é decisivo. Faz um lançamento de token parecer uma batalha."),
        'dance': ("Conductor mode! Arms up, and... crescendo!",
                  "Modo maestro! Braços pra cima e... crescendo!"),
    },
    'ny': {
        'on': ("NY. Late night, dark piano, heavy drums.",
               "NY. Madrugada, piano sombrio, bateria pesada."),
        'what': ("This is New York rap energy: a dark, slightly out-of-tune piano, a deep bass, hard boom bap drums, orchestra hits and a scratch every four bars. Like a battle on a rooftop.",
                 "Isso é a energia do rap de Nova York: piano sombrio e meio desafinado, baixo grave, bateria boom bap pesada, orquestra hit e um scratch a cada quatro compassos. Parece uma batalha num terraço."),
        'like': ("I love it. It makes me walk with attitude, even sitting down.",
                 "Eu amo. Me faz andar com atitude, mesmo sentada."),
        'dance': ("Arms crossed, head nod, little bounce. Don't smile. Okay, smile.",
                  "Braço cruzado, cabeça no tempo e um balancinho. Não sorri. Tá, pode sorrir."),
    },
}

GEN = {
    '_hello': [
        ("Welcome to NEXORA FM, live with me, Mandy. No data in here, just music. Pick a station and I'll tell you all about it.",
         "Que bom te ver na NEXORA FM, ao vivo comigo, a Mandy. Aqui não tem dado nenhum, só música. Escolhe uma estação que eu te conto tudo sobre ela."),
        ("Hey, you're on air! Nineteen stations, all original, all made live in your browser. Let's play.",
         "Oi, você tá no ar! Dezenove estações, todas originais, todas criadas ao vivo no seu navegador. Bora tocar."),
    ],
    '_back': [
        ("Welcome back to the studio. I kept the music warm for you.",
         "Que bom que você voltou pro estúdio. Deixei a música quentinha pra você."),
        ("You're back! Same studio, same music, same me.",
         "Voltou! Mesmo estúdio, mesma música, a mesma eu."),
    ],
    '_bye': [
        ("Back to work? The radio keeps playing up top. See you later.",
         "Voltando pro trabalho? A rádio continua tocando lá em cima. Até mais."),
        ("Leaving the studio. I'll be right here when you need a song.",
         "Saindo do estúdio. Eu fico aqui quando você precisar de uma música."),
    ],
    '_idle': [
        ("Still with me? If you're working, I'll keep quiet and let the music run.",
         "Ainda tá aí? Se você tá trabalhando, eu fico quietinha e deixo a música rolar."),
        ("Fun fact: nothing here is a recording. Every note is played live by your browser, right now.",
         "Curiosidade: nada aqui é gravado. Cada nota é tocada ao vivo pelo seu navegador, agora mesmo."),
        ("Tip: star a station in the menu, and the arrows up top only play your favorites.",
         "Dica: marca uma estação com estrela no menu, e as setinhas lá em cima tocam só as suas favoritas."),
        ("Want a surprise? Tap shuffle and I'll pick a station for you.",
         "Quer uma surpresa? Toca no aleatório que eu escolho uma estação pra você."),
        ("This is the only place in NEXORA with no numbers. Enjoy it.",
         "Esse é o único lugar da NEXORA sem números. Aproveita."),
        ("Ask me what's playing, and I'll tell you how it's made.",
         "Me pergunta o que tá tocando, que eu te conto como é feito."),
    ],
    '_shuffle': [
        ("Let me pick one for you...",
         "Deixa que eu escolho uma pra você..."),
        ("Surprise station, coming up!",
         "Estação surpresa, lá vai!"),
    ],
}


def pairs():
    """Todas as falas como (en, pt)."""
    out = []
    for k in KEYS:
        out += list(ST[k].values())
    for v in GEN.values():
        out += v
    return out


def texts(lang):
    i = 0 if lang == 'en' else 1
    return [p[i] for p in pairs()]


assert set(KEYS) == set(ST) and all(len(ST[k]) == 4 for k in KEYS)
