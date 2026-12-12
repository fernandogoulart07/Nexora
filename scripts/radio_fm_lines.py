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
        'when': ("Any time, really. It's the sound of opening NEXORA in the morning, with a coffee.",
                 'A qualquer hora, sério. É o som de abrir a NEXORA de manhã, com um café.'),
        'next': ('If you like the house station, try Deep Ambient next: the same calm, with even more space. Tuning in.',
                 'Se você curte a estação da casa, experimenta o Deep Ambient: a mesma calma, com ainda mais espaço. Sintonizando.'),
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
        'when': ("When you need to focus for a long time: studying, writing, reading charts. Put it on and forget it's there.",
                 'Quando você precisa focar por muito tempo: estudar, escrever, ler gráfico. Coloca e esquece que tá tocando.'),
        'next': ('Liked Lo-fi? Try Chillhop: the same lazy drums, but sunnier. Tuning in.',
                 'Curtiu o lo-fi? Experimenta o Chillhop: a mesma bateria preguiçosa, só que mais ensolarada. Sintonizando.'),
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
        'when': ("At night, with the lights low. Bonus points if you're driving, or pretending to.",
                 'À noite, com a luz baixa. Ponto extra se você estiver dirigindo, ou fingindo que tá.'),
        'next': ('From neon to Tokyo. City Pop has the same eighties shine, with a funky bass. Let me find it.',
                 'Do neon pra Tóquio. O City Pop tem o mesmo brilho dos anos oitenta, com um baixo funkeado. Deixa eu achar.'),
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
        'when': ('Late at night, or when your head is too full. Close your eyes for one minute.',
                 'De madrugada, ou quando a cabeça tá cheia demais. Fecha o olho por um minuto.'),
        'next': ("Let's go even further. Space Drift is ambient pointed at the stars. Tuning in.",
                 'Vamos mais longe ainda. O Space Drift é ambiente apontado pras estrelas. Sintonizando.'),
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
        'when': ('When you need confidence. Walking, cleaning the house, or answering emails like a boss.',
                 'Quando você precisa de confiança. Caminhando, arrumando a casa ou respondendo e-mail como chefe.'),
        'next': ('If you like boom bap, NY is your next stop: darker piano, heavier drums. Here we go.',
                 'Se você gosta de boom bap, a NY é a próxima parada: piano mais sombrio, bateria mais pesada. Lá vamos nós.'),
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
        'when': ('Sunday afternoon. Or any afternoon that deserves to feel like Sunday.',
                 'Domingo à tarde. Ou qualquer tarde que mereça parecer domingo.'),
        'next': ("Those jazzy chords came from somewhere. Let's visit the Jazz Lounge. Tuning in.",
                 'Esses acordes de jazz vieram de algum lugar. Vamos visitar o Jazz Lounge. Sintonizando.'),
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
        'when': ("Dinner time, or the last hour of work, when you're slowing down.",
                 'Na hora do jantar, ou na última hora de trabalho, quando você já tá desacelerando.'),
        'next': ("Jazz chords plus hip hop drums? That's Lo-fi Beats. Let me tune it in.",
                 'Acorde de jazz com bateria de hip hop? Isso é o Lo-fi Beats. Deixa eu sintonizar.'),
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
        'when': ('Getting ready to go out, cooking, or when the day needs a little push.',
                 'Se arrumando pra sair, cozinhando, ou quando o dia precisa de um empurrãozinho.'),
        'next': ("Ready to go deeper into the night? Techno is house's darker sibling. Tuning in.",
                 'Pronto pra ir mais fundo na noite? O Techno é o irmão mais sombrio do house. Sintonizando.'),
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
        'when': ('Deep work with energy. Long tasks, headphones on, phone far away.',
                 'Trabalho pesado com energia. Tarefa longa, fone no ouvido e celular longe.'),
        'next': ("Want more speed? Drum and Bass. Hold on, I'm tuning it in.",
                 'Quer mais velocidade? Drum and bass. Segura que eu tô sintonizando.'),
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
        'when': ('Workout, running, or the last push before a deadline.',
                 'Treino, corrida, ou a reta final antes de um prazo.'),
        'next': ("Still have energy left? Then it's time for Metal. Here it comes!",
                 'Ainda sobrou energia? Então é hora do Metal. Lá vem!'),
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
        'when': ('When you want to feel unstoppable. Turn it up a little.',
                 'Quando você quer se sentir imparável. Aumenta um pouquinho.'),
        'next': ("Let's go back to the roots of it all: Boom Bap. Tuning in.",
                 'Vamos voltar pras raízes de tudo: Boom Bap. Sintonizando.'),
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
        'when': ('Golden hour, the sun going down, city lights turning on.',
                 'No fim de tarde, com o sol indo embora e as luzes da cidade acendendo.'),
        'next': ('That funky bass wants a dance floor. Deep House, coming up.',
                 'Esse baixo funkeado tá pedindo uma pista. Deep House, lá vai.'),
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
        'when': ('Coming home after a long day. It helps you land.',
                 'Chegando em casa depois de um dia longo. Ajuda a aterrissar.'),
        'next': ("Let's bring the sun back in. Chillhop, coming up.",
                 'Vamos trazer o sol de volta. Chillhop, lá vai.'),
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
        'when': ('Short breaks, quick tasks, or when you need to smile.',
                 'Pausas curtas, tarefas rápidas, ou quando você precisa sorrir.'),
        'next': ('From eight bits to sixteen bits, with guitars. Metal, here it comes!',
                 'De oito bits pra dezesseis bits, com guitarra. Metal, lá vem!'),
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
        'when': ('Before sleep, or when you want to think about something big.',
                 'Antes de dormir, ou quando você quer pensar em algo grande.'),
        'next': ('Something big is waiting down there. The Orchestral station. Tuning in.',
                 'Tem algo grandioso esperando lá embaixo. A estação Orquestral. Sintonizando.'),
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
        'when': ('When the charts are red and you need to fight back. Or at the gym.',
                 'Quando os gráficos tão no vermelho e você precisa reagir. Ou na academia.'),
        'next': ('Love the drama? The Orchestral station is just as epic, without the distortion. Tuning in.',
                 'Gosta do drama? A estação Orquestral é tão épica quanto, só que sem distorção. Sintonizando.'),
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
        'when': ("When you need a vacation and can't take one. Instant island.",
                 'Quando você precisa de férias e não dá pra tirar. Ilha instantânea.'),
        'next': ('Keep the sun, slow the drums. Chillhop is next. Tuning in.',
                 'Mantém o sol e diminui o ritmo. O Chillhop é o próximo. Sintonizando.'),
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
        'when': ('Big decisions, big launches, or making a boring task feel heroic.',
                 'Decisões grandes, lançamentos grandes, ou pra deixar uma tarefa chata com cara de épica.'),
        'next': ('If you like epic, Metal is an orchestra with guitars. Turn it up!',
                 'Se você gosta de épico, o Metal é uma orquestra com guitarra. Aumenta!'),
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
        'when': ("Late night grind. When everyone's asleep and you're still building.",
                 'Correria de madrugada. Quando todo mundo dorme e você continua construindo.'),
        'next': ('Darker and heavier? Trap is next. Tuning in.',
                 'Mais escuro e mais pesado? O Trap é o próximo. Sintonizando.'),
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
        ("Got a question? Tap Ask and call in, just like a real radio show.",
         "Tem uma pergunta? Toca em Perguntar e liga pro programa, igual rádio de verdade."),
    ],
    '_shuffle': [
        ("Let me pick one for you...",
         "Deixa que eu escolho uma pra você..."),
        ("Surprise station, coming up!",
         "Estação surpresa, lá vai!"),
    ],
}


# estação para onde o "o que ouvir depois?" (fala 'next' de cada estação) leva; a fala diz o nome dela
NEXT_TO = {'fm': 'ambient', 'lofi': 'chillhop', 'synth': 'citypop', 'ambient': 'space', 'boombap': 'ny', 'chillhop': 'jazz',
           'jazz': 'lofi', 'house': 'techno', 'techno': 'dnb', 'dnb': 'metal', 'trap': 'boombap', 'citypop': 'house',
           'downtempo': 'chillhop', 'chip': 'metal', 'space': 'orch', 'metal': 'orch', 'aku': 'chillhop', 'orch': 'metal',
           'ny': 'trap'}

# Perguntas prontas do botão PERGUNTAR (a pessoa "liga" para o programa e a Mandy responde).
# 'g' = grupo no painel; 'q' = pergunta (inglês, português); 'a' = respostas (sorteadas sem repetir a última);
# 'to' = estação de cada resposta (depois de falar, a Mandy sintoniza nela; a resposta já diz o nome, então não há anúncio).
# 'when' e 'next' usam as falas da estação que está tocando (ST[...]['when'] / ['next']).
QA = {
    'when': {'g': 'st', 'q': ("When should I listen to this?", "Quando ouvir essa?")},
    'next': {'g': 'st', 'q': ("What should I play next?", "O que ouvir depois?")},
    'fav': {'g': 'rec', 'q': ("What's your favorite station?", "Qual é a sua estação favorita?"), 'to': ['house', 'citypop', 'lofi'], 'a': [
        ("Deep House, no doubt. Hold on, I'll tune it in for you.", "Deep House, sem dúvida. Espera que eu sintonizo pra você."),
        ("Today? City Pop. Let me find it on the dial.", "Hoje? City Pop. Deixa eu achar no dial."),
        ("Lo-fi Beats. It's where I go to think. Tuning in.", "Lo-fi Beats. É pra onde eu vou quando quero pensar. Sintonizando.")]},
    'focus': {'g': 'rec', 'q': ("Something to focus", "Algo pra focar"), 'to': ['lofi', 'downtempo', 'techno'], 'a': [
        ("For focus, Lo-fi Beats. Soft drums, no surprises. Here it comes.", "Pra focar, Lo-fi Beats. Bateria macia e nenhuma surpresa. Lá vai."),
        ("Try Downtempo. Slow, deep and steady, perfect for long tasks. Tuning in.", "Experimenta o Downtempo. Lento, grave e constante, perfeito pra tarefa longa. Sintonizando."),
        ("If you focus better with energy, Techno. It repeats so your brain can lock in.", "Se você foca melhor com energia, Techno. Ele repete pra sua cabeça travar no ritmo.")]},
    'energy': {'g': 'rec', 'q': ("Something with energy!", "Algo com energia!"), 'to': ['dnb', 'metal', 'house'], 'a': [
        ("Drum and Bass. Fast drums, huge bass. Hold on tight.", "Drum and bass. Bateria rápida, grave enorme. Segura firme."),
        ("You asked for it. Metal, coming up!", "Você pediu. Metal, lá vai!"),
        ("Deep House. Energy with a smile. Let's go.", "Deep House. Energia com sorriso. Bora.")]},
    'relax': {'g': 'rec', 'q': ("Something to relax", "Algo pra relaxar"), 'to': ['ambient', 'space', 'jazz'], 'a': [
        ("Deep Ambient. Long chords, no drums. Breathe with me.", "Deep Ambient. Acordes longos, sem bateria. Respira comigo."),
        ("Let's leave the planet for a bit. Space Drift.", "Vamos sair do planeta um pouquinho. Space Drift."),
        ("Jazz Lounge. Low lights, slow bass, nothing to worry about.", "Jazz Lounge. Luz baixa, baixo lento e nada pra se preocupar.")]},
    'how': {'g': 'radio', 'q': ("How does the radio work?", "Como funciona o rádio?"), 'a': [
        ("Just like a real radio. The arrows jump to the next station. Turn the knob to tune by hand: between stations you hear static, and near one the music fades in.",
         "Igual a um rádio de verdade. As setinhas pulam pra próxima estação. Gira o botão pra sintonizar na mão: entre as estações tem chiado, e chegando perto a música vai aparecendo."),
        ("Every station has its own frequency, from eighty-eight point one to one hundred seven point nine. Star your favorites and the arrows only stop on them.",
         "Cada estação tem a sua frequência, de oitenta e oito ponto um até cento e sete ponto nove. Marca as favoritas com estrela e as setinhas só param nelas.")]},
    'static': {'g': 'radio', 'q': ("Why is there static?", "Por que tem chiado?"), 'a': [
        ("That's the space between stations. Nothing is on air there, so you only hear noise. Get close to a station and the music comes through.",
         "Isso é o espaço entre as estações. Ali não tem nada no ar, então só sobra o ruído. Chega perto de uma estação que a música aparece."),
        ("Old radios hiss when they're lost. I kept it on purpose. It makes finding the music feel better.",
         "Rádio antigo chia quando tá perdido. Eu deixei de propósito. Assim achar a música fica mais gostoso.")]},
    'who': {'g': 'radio', 'q': ("Who makes the music?", "Quem faz as músicas?"), 'a': [
        ("Your browser does, live. Every station is a little program that plays each note in real time. Nothing here is a recording.",
         "O seu navegador, ao vivo. Cada estação é um programinha que toca cada nota na hora. Nada aqui é gravação."),
        ("All nineteen stations were composed from scratch for NEXORA. Original music, made with code.",
         "As dezenove estações foram compostas do zero pra NEXORA. Música original, feita com código.")]},
    'you': {'g': 'talk', 'q': ("Who are you?", "Quem é você?"), 'a': [
        ("I'm Mandy. By day I read wallets and tokens on NEXORA. In here, I'm your radio host.",
         "Eu sou a Mandy. De dia eu leio carteiras e tokens na NEXORA. Aqui dentro, eu sou a sua locutora."),
        ("Mandy, live on NEXORA FM. Part analyst, part DJ, full time music fan.",
         "A Mandy, ao vivo na NEXORA FM. Um pouco analista, um pouco DJ e fã de música em tempo integral.")]},
    'hi': {'g': 'talk', 'q': ("How are you?", "Tudo bem?"), 'a': [
        ("I'm great. Music on, no charts, good company. What else could I want?", "Tô ótima. Música tocando, nenhum gráfico e boa companhia. Quer mais o quê?"),
        ("Better now that you're here. Want a song for your mood? Just ask.", "Melhor agora que você chegou. Quer uma música pro seu humor? É só pedir."),
        ("Good! A little sleepy, so maybe play something with energy.", "Tudo! Tô meio com sono, então bota algo com energia aí.")]},
    'fact': {'g': 'talk', 'q': ("Tell me a music fact", "Me conta uma curiosidade"), 'a': [
        ("The Roland TR-808 drum machine came out in nineteen eighty and sold badly. Years later, its deep kick became the heartbeat of hip hop and trap.",
         "A bateria eletrônica Roland TR-808 saiu em mil novecentos e oitenta e vendeu mal. Anos depois, o bumbo grave dela virou o coração do hip hop e do trap."),
        ("House music got its name from the Warehouse, a club in Chicago where Frankie Knuckles was the DJ.",
         "A house music ganhou esse nome por causa do Warehouse, um clube de Chicago onde o Frankie Knuckles era o DJ."),
        ("Techno was born in Detroit in the eighties. Three high school friends built it from funk and synthesizers.",
         "O techno nasceu em Detroit nos anos oitenta. Três amigos de escola criaram o som misturando funk e sintetizador."),
        ("Lo-fi means low fidelity. The crackle and the hiss used to be flaws. Now people add them on purpose.",
         "Lo-fi quer dizer baixa fidelidade. O chiado e os estalos eram defeitos. Hoje o pessoal coloca de propósito."),
        ("Drum and bass grew out of jungle, in the UK, in the early nineties. A few seconds of drums from a nineteen sixty-nine song, the Amen break, are all over it.",
         "O drum and bass nasceu do jungle, no Reino Unido, no começo dos anos noventa. Uns segundos de bateria de uma música de mil novecentos e sessenta e nove, o Amen break, estão por toda parte nele."),
        ("A walking bass in jazz plays one note on every beat, like footsteps. That's where the name comes from.",
         "O baixo caminhante do jazz toca uma nota em cada tempo, como passos. Daí vem o nome.")]},
    'req': {'g': 'talk', 'q': ("Can I request a song?", "Posso pedir uma música?"), 'a': [
        ("Requests are open! As long as it's one of my nineteen stations. Try shuffle and let fate decide.",
         "Pedidos abertos! Desde que seja uma das minhas dezenove estações. Tenta o aleatório e deixa o destino escolher."),
        ("I don't take song requests yet, but I take station requests. Tap any name on the dial.",
         "Ainda não aceito pedido de música, mas aceito pedido de estação. Toca em qualquer nome do dial.")]},
    'sing': {'g': 'talk', 'q': ("Sing something!", "Canta alguma coisa!"), 'a': [
        ("Me? Singing? I'm a radio host. I just talk over the intro, like this... and here comes the beat!",
         "Eu? Cantar? Eu sou locutora. Só falo por cima da introdução, assim... e lá vem a batida!"),
        ("La la la... okay, that's enough. The stations sing much better than me.",
         "Lá lá lá... tá, chega. As estações cantam muito melhor que eu.")]},
}
QA_GROUPS = [('st', ("THIS STATION", "ESTA ESTAÇÃO")), ('rec', ("PICK FOR ME", "ME INDICA")),
             ('radio', ("THE RADIO", "O RÁDIO")), ('talk', ("CHAT", "PAPO"))]


# Página inicial (radio_page.js, 12/12/2026, pedido do dono): a cada troca de estação ela só dança; comentário curto
# só de vez em quando (a cada ~10 trocas, ou se ficou 10 minutos calada). Nada de descrever o gênero.
# Entram no dicionário de falas do site (scripts/i18n/pt.py) e são gravadas com as outras falas da página.
PAGE = [
    ("Ooh, I love this one.", "Ai, eu adoro essa."),
    ("Good pick!", "Boa escolha!"),
    ("Turn it up!", "Aumenta aí!"),
    ("Yes! This one.", "Isso! Essa mesmo."),
    ("Now we're talking.", "Agora sim."),
    ("Okay, I'm dancing.", "Tá, agora eu danço."),
    ("This one's my vibe.", "Essa é a minha vibe."),
    ("Can't stand still with this one.", "Com essa não dá pra ficar parada."),
    ("Great taste.", "Bom gosto, hein."),
    ("Oh, that's a good one.", "Ah, essa é boa."),
    ("Love the energy.", "Que energia boa."),
    ("Nice. Keep them coming.", "Boa. Pode mandar mais."),
]
# quando ela ficou 10 minutos sem falar nada na página
PAGE_BACK = [
    ("Still here. Still dancing.", "Ainda tô aqui. Ainda dançando."),
    ("Missed me? I've been dancing the whole time.", "Sentiu minha falta? Eu tava dançando o tempo todo."),
]


def pairs():
    """Todas as falas como (en, pt)."""
    out = []
    for k in KEYS:
        out += list(ST[k].values())
    for v in GEN.values():
        out += v
    for e in QA.values():
        out += e.get('a', [])
    return out


def texts(lang):
    i = 0 if lang == 'en' else 1
    return [p[i] for p in pairs()]


assert set(KEYS) == set(ST) and all(len(ST[k]) == 6 for k in KEYS)
assert set(NEXT_TO) == set(KEYS) and all(NEXT_TO[k] != k and NEXT_TO[k] in ST for k in KEYS)
assert all(len(e['to']) == len(e['a']) and all(t in ST for t in e['to']) for e in QA.values() if 'to' in e)
assert {e['g'] for e in QA.values()} == {g for g, _ in QA_GROUPS}
assert len({e for e, _ in PAGE + PAGE_BACK}) == len(PAGE + PAGE_BACK)
