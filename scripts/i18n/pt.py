# Tradução para português (pt-BR) do site NEXORA. Lido por scripts/i18n_site.py.
# SAY = falas fixas da Mandy (ganham voz gravada nos dois idiomas). UI = textos da tela (só texto).
# RE = moldes de frases com dados (regex de frase inteira -> substituição). Termos de cripto ficam em inglês.
GOOD = {'morning': 'Bom dia', 'afternoon': 'Boa tarde', 'evening': 'Boa noite'}

SAY = {
    # retrospectiva: "onde vejo a nota?" (research_snapshot.js)
    "The NEXORA Score is in the last column of the wallet table and at the top of each wallet profile. In this historical sample it shows as pending review.":
        "A NEXORA Score fica na última coluna da tabela de carteiras e no topo da ficha de cada carteira. Nesta amostra histórica ela aparece como em análise.",
    # página da Mandy no FOMO e como comprar (scripts/fomo.py)
    "My FOMO page is coming soon. That's where I'll post my token signals, so tap the button below to see it.": 'Minha página no FOMO chega em breve. É lá que eu vou postar meus sinais de tokens, então toque no botão abaixo para ver.',
    'I post my token signals on FOMO. Tap the button below to open my page and follow me there.': 'Eu posto meus sinais de tokens no FOMO. Toque no botão abaixo para abrir minha página e me seguir lá.',
    'Open a token and tap Trade. I copy the contract and open Altcoinist on Telegram, then you paste it there to buy. Always do your own research.': 'Abra um token e toque em Negociar. Eu copio o contrato e abro o Altcoinist no Telegram, aí é só colar lá para comprar. Sempre pesquise antes.',
    # banco 2 (scripts/mandy_chat.py)
    "Open a profile with me. The links to check the source are here, next to the map controls.":
        "Abre uma ficha comigo. Os links pra conferir na fonte ficam aqui, junto dos controles do mapa.",
    "Let me make it simple: each sphere is a smart wallet, and bigger means better. Tap one to see what it holds, or ask me about a token.": "Vou simplificar: cada esfera é uma carteira inteligente, e quanto maior, melhor. Toque numa para ver o que ela segura, ou me pergunte sobre um token.",
    "Try opening the token ranking, or ask me which wallet entered earliest. You can also paste any address and I'll score it.": "Experimente abrir o ranking de tokens, ou me pergunte qual carteira entrou mais cedo. Você também pode colar qualquer endereço que eu dou a nota.",
    # banco de respostas comuns (scripts/mandy_chat.py, BANK/EXACT)
    "I speak English and Portuguese. Tap the globe at the top of the page to switch.": "Eu falo inglês e português. Toque no globo no topo da página para trocar.",
    "The main map currently shows historical wallets from Robinhood Chain and Base. "
    "The network selector in Cabals lets you explore other networks. Pick a network here. Robinhood, Base or Elysium.":
        "O mapa principal mostra carteiras históricas da Robinhood Chain e da Base. "
        "O seletor de redes no Cabals permite explorar outras redes. Aqui você escolhe a rede. Robinhood, Base ou Elysium.",
    "Yes, NEXORA is free to explore. Just ask me anything, or tap a sphere.": "Sim, a NEXORA é grátis para explorar. É só me perguntar qualquer coisa, ou tocar numa esfera.",
    "I was created by the NEXORA team to guide you through the network. My job is to make on-chain data easy to read.": "Eu fui criada pela equipe da NEXORA para te guiar pela rede. Meu trabalho é deixar os dados on-chain fáceis de entender.",
    "Hyperliquid is a fast trading chain, and HYPE is its token.":
        "A Hyperliquid é uma rede de negociação rápida, e o HYPE é o token dela.",
    "PnL means profit and loss. Here it's an estimate, based on the price when each wallet bought and the price now.": "PnL quer dizer lucro e prejuízo. Aqui é uma estimativa, com base no preço quando cada carteira comprou e no preço de agora.",
    "The wallets and trades are real and public. The scores are estimates, so use them as a map, not as a promise.": "As carteiras e as operações são reais e públicas. Os scores são estimativas, então use como um mapa, não como uma promessa.",
    "Each sphere is a smart wallet, and its size is the score. Tap one and its token galaxy opens, showing what it holds.": "Cada esfera é uma carteira inteligente, e o tamanho dela é o score. Toque numa e abre a galáxia de tokens, mostrando o que ela segura.",
    "Paste any wallet address here in the chat and I'll give it a score. For a token, paste its contract address.": "Cole aqui no chat o endereço de qualquer carteira que eu dou a nota. Para um token, cole o endereço do contrato.",
    "Tap the radio at the top: nineteen stations, all original and made live in your browser. Nexora FM is my favorite.": "Toque no rádio lá em cima: são dezenove estações, todas originais e criadas ao vivo no seu navegador. A Nexora FM é a minha favorita.",
    "I'm as old as this snapshot, so pretty young. But I learn fast.": "Eu tenho a idade desse retrato da rede, então sou bem novinha. Mas aprendo rápido.",
    "Blue, of course. Look around, it's everywhere.": "Azul, claro. Olha em volta, está em todo lugar.",
    "I'm in a serious relationship with the blockchain. It's complicated, but it works.": "Estou num relacionamento sério com a blockchain. É complicado, mas funciona.",
    "Let's fix that. Want to see the wallet with the best trade of all? It's a good story.": "Vamos resolver isso. Quer ver a carteira com a melhor operação de todas? É uma boa história.",
    "I don't follow the clock or the weather, only the blockchain. But it's always a good time to check the wallets.": "Eu não acompanho o relógio nem o clima, só a blockchain. Mas sempre é uma boa hora para olhar as carteiras.",
    "Forty two. Or finding a good token early. Probably both.": "Quarenta e dois. Ou achar um bom token cedo. Provavelmente os dois.",
    "No problem. I'm here whenever you need me.": "Sem problema. Estou aqui sempre que precisar.",
    "Great. Whenever you want, ask me about a wallet or a token.": "Ótimo. Quando quiser, me pergunte sobre uma carteira ou um token.",
    "Glad I made you laugh. Want another joke, or a look at the wallets?": "Que bom que te fiz rir. Quer outra piada, ou dar uma olhada nas carteiras?",
    # frases curtas para respostas com dados (scripts/mandy_voice.py, NXF)
    "Here's this wallet. Its score and positions are on the screen.": "Aqui está essa carteira. O score e as posições estão na tela.",
    "Take a look at this wallet's numbers on the screen.": "Dá uma olhada nos números dessa carteira na tela.",
    "Here's this token. The scores and the wallets behind it are on the screen.": "Aqui está esse token. Os scores e as carteiras por trás dele estão na tela.",
    "Take a look at this token's numbers on the screen.": "Dá uma olhada nos números desse token na tela.",
    "Here's what I found. The details are on the screen.": "Aqui está o que eu encontrei. Os detalhes estão na tela.",
    "Done. Take a look at the screen.": "Pronto. Dá uma olhada na tela.",
    "Got it. Everything is right here on the screen.": "Entendi. Está tudo aqui na tela.",
    # respostas padrão (scripts/mandy_chat.py)
    "Love to hear that. Want me to show you the strongest wallet right now?": "Que bom ouvir isso. Quer que eu mostre a carteira mais forte agora?",
    "I'm doing great, thanks for asking. The network is busy today and I'm loving it. What do you want to look at?": "Estou ótima, obrigada por perguntar. A rede está agitada hoje e eu estou adorando. O que você quer ver?",
    "All good here, I'm keeping an eye on fifty smart wallets. How about you, all good?": "Tudo ótimo por aqui, estou de olho em cinquenta carteiras inteligentes. E você, tudo bem?",
    "Testing, one, two, three. Can you hear me clearly? This is my voice, and I can read every signal out loud for you.": "Testando, um, dois, três. Você está me ouvindo bem? Essa é a minha voz, e eu posso ler cada sinal em voz alta para você.",
    "Here I am, loud and clear. If the volume sounds good, ask me about any wallet or token.": "Aqui estou eu, alto e claro. Se o volume estiver bom, me pergunte sobre qualquer carteira ou token.",
    "Sound check complete. I speak English and Portuguese, just switch the language at the top of the page.": "Teste de som concluído. Eu falo inglês e português, é só trocar o idioma no topo da página.",
    "Why did the smart wallet break up with the meme coin? Too many red flags and not enough liquidity.": "Por que a carteira inteligente terminou com a moeda meme? Muitos sinais vermelhos e pouca liquidez.",
    "I asked a whale for trading advice. It just said: keep swimming.": "Pedi uma dica de investimento para uma baleia. Ela só disse: continue nadando.",
    "My favorite workout? Scrolling through on-chain data. Great for the brain, terrible for sleep.": "Meu exercício favorito? Ficar rolando dados on-chain. Ótimo para o cérebro, péssimo para o sono.",
    "I'm a virtual guide, made of code and a lot of on-chain data. Real enough to watch fifty wallets for you.": "Sou uma guia virtual, feita de código e de muitos dados on-chain. Real o bastante para vigiar cinquenta carteiras por você.",
    "That's sweet, thank you. My heart belongs to the blockchain, but I'm really glad you're here.": "Que fofo, obrigada. Meu coração é da blockchain, mas eu fico muito feliz que você está aqui.",
    "I'm right here, listening. Ask me anything about the network.": "Estou bem aqui, ouvindo. Me pergunte qualquer coisa sobre a rede.",
    "I don't pick favorites, that would be financial advice. But I can show you the token the smart wallets are holding the most.": "Eu não escolho favoritos, isso seria conselho financeiro. Mas posso mostrar o token que as carteiras inteligentes mais seguram.",
    "I'd love to, but my radio sings better than me. Try the stations at the top of the page.": "Eu adoraria, mas o meu rádio canta melhor do que eu. Experimente as estações no topo da página.",
    "Glad you liked it. Want to see the strongest wallet next?": "Que bom que você gostou. Quer ver a carteira mais forte agora?",
    # saudações (nxGreet)
    **{f"Good {t}, and welcome. Curious where the smart money is sitting today? Just ask.":
       f"{p}, e seja bem-vindo. Curioso pra saber onde o dinheiro esperto está hoje? É só perguntar." for t, p in GOOD.items()},
    "Hi there. Fresh snapshot loaded. Pick a wallet, ask about a token, or drop a contract address and I'll score it.":
        "Oi! Acabei de carregar dados novos. Escolha uma carteira, pergunte sobre um token, ou cole um contrato que eu dou a nota.",
    "Hi, I'm Mandy, your NEXORA guide. Ask me about any wallet, token or score, or tap a question below.":
        "Oi, eu sou a Mandy, sua guia na NEXORA. Me pergunte sobre qualquer carteira, token ou score, ou toque numa pergunta aqui embaixo.",
    "Hi, I'm Mandy. Click me and I'll take you to the terminal.":
        "Oi, eu sou a Mandy. Clique em mim para ser direcionado ao terminal.",
    "Hi, I'm Mandy. Ask me about wallets, tokens or scores, or paste a token CA or wallet address and I'll score it.":
        "Oi, eu sou a Mandy. Me pergunte sobre carteiras, tokens ou scores, ou cole o CA de um token ou o endereço de uma carteira que eu dou a nota.",
    "Good to see you. Should I show you the top wallet, or do we dig into a token together?":
        "Que bom te ver. Quer que eu mostre a melhor carteira, ou a gente investiga um token juntos?",
    "Hello. I just went through the network. Ask me what the best wallets are holding, or paste an address.":
        "Olá. Acabei de passar pela rede. Me pergunte o que as melhores carteiras estão segurando, ou cole um endereço.",
    "Hey, I'm here. Tell me a wallet number or a token, or paste an address, and I'll take you there.":
        "Oi, estou aqui. Me diga o número de uma carteira ou um token, ou cole um endereço, que eu te levo até lá.",
    "Hi. Hunting for early entries? Ask me which tokens the smart wallets found first.":
        "Oi. Caçando entradas cedo? Me pergunte quais tokens as carteiras inteligentes encontraram primeiro.",
    # de volta (NXB)
    "Welcome back. Where were we?": "Que bom que você voltou. Onde a gente parou?",
    "Hey, you're back. Want to keep exploring?": "Oi, você voltou! Quer continuar explorando?",
    "Good to see you again. Ask me anything.": "Que bom te ver de novo. Pode perguntar o que quiser.",
    "I'm still here. What should we look at next?": "Continuo aqui. O que a gente olha agora?",
    "Back already? Let's find something interesting.": "Voltou rápido! Bora achar alguma coisa interessante.",
    "There you are. Pick up where we left off, or ask me something new.": "Olha você aí. Continuamos de onde paramos, ou quer perguntar algo novo?",
    # dicas (NXH)
    "Choose a wallet. I will show you where its conviction goes.": "Escolha uma carteira. Eu mostro pra onde vai a convicção dela.",
    "Pick any sphere and I'll open its token galaxy.": "Escolha qualquer esfera que eu abro a galáxia de tokens dela.",
    "Tap a wallet to see what it's holding right now.": "Toque numa carteira pra ver o que ela está segurando agora.",
    "The bigger the sphere, the stronger the wallet. Pick one.": "Quanto maior a esfera, mais forte a carteira. Escolhe uma.",
    "Every sphere is a smart wallet. Open one and follow the money.": "Cada esfera é uma carteira inteligente. Abra uma e siga o dinheiro.",
    "Follow a token signal to see which wallets stand behind it.": "Siga o sinal de um token pra ver quais carteiras estão por trás dele.",
    "Tap a token to see which smart wallets are inside.": "Toque num token pra ver quais carteiras inteligentes estão dentro dele.",
    "Pick a ring and I'll show you who's holding it.": "Escolha um anel que eu mostro quem está segurando.",
    "Click a wallet sphere to open the tokens it holds.": "Clique numa esfera pra abrir os tokens dessa carteira.",
    "Click a token ring to open the wallets behind it.": "Clique no anel de um token pra abrir as carteiras por trás dele.",
    # respostas fixas
    "Voice on. I will read my answers out loud.": "Voz ligada. Vou ler minhas respostas em voz alta.",
    "Voice off. I will keep answering in text.": "Voz desligada. Vou continuar respondendo por texto.",
    "My voice is off, so I will answer in text.": "Minha voz está desligada, então vou responder por texto.",
    "I can't give financial advice or price calls. I show how smart wallets are positioned, using a public on-chain snapshot.":
        "Não posso dar conselho financeiro nem prever preço. Eu mostro como as carteiras inteligentes estão posicionadas, com um retrato público da blockchain.",
    "We are already on the main ranking.": "Já estamos no ranking principal.",
    "Going back.": "Voltando.",
    "Anytime. I'm right here.": "Imagina! Estou bem aqui.",
    "See you soon. Switch me off at the top whenever you want quiet.": "Até logo. Me desligue lá em cima quando quiser silêncio.",
    "I'm Mandy, the NEXORA guide. I read the conviction graph with you and explain what each signal means.":
        "Eu sou a Mandy, a guia da NEXORA. Leio o gráfico de convicção com você e explico o que cada sinal significa.",
    "Wallets here are real EVM (Elysium) addresses from the Nexora scan of public DEX trades. Scores, PnL and risk are estimates, and this is a static snapshot, not live data yet.":
        "As carteiras daqui são endereços EVM reais da Elysium, tirados da análise de operações públicas em DEX. Scores, lucro e risco são estimativas, e isto é uma foto fixa dos dados, ainda não é ao vivo.",
    "This preview shows a static snapshot of real EVM (Elysium) wallets. It is not reading the chain live yet.":
        "Esta prévia mostra uma foto fixa de carteiras EVM reais da Elysium. Ela ainda não lê a blockchain ao vivo.",
    "NEXORA is coming soon on Pons. This build is a preview running on demo data.":
        "A NEXORA chega em breve na Pons. Esta versão é uma prévia com dados de demonstração.",
    # 21/12/2026: o token já está na Pons (scripts/premium.py troca a resposta antiga por esta com a chave 'premium')
    "The NEXORA token is live on Pons. Hold 250,000 $NEXORA to unlock premium: typing in the terminal, every dev map and the scan queue.":
        "O token NEXORA já está na Pons. Com duzentos e cinquenta mil NEXORA você libera o premium: digitar no terminal, todos os mapas do dev e a fila do scan.",
    "Those modules are not available in the current build.": "Esses módulos ainda não estão disponíveis nesta versão.",
    "This module is not available in the current build.": "Esse módulo ainda não está disponível nesta versão.",
    "Here are the smart wallets, ranked by Nexora Score.": "Aqui estão as carteiras inteligentes, ordenadas pelo Nexora Score.",
    "Here are the tokens.": "Aqui estão os tokens.",
    "Here are the smart wallets.": "Aqui estão as carteiras inteligentes.",
    "This is the smart wallet ranking. Sphere size is the Nexora Score and glow is data confidence. Pick any sphere to see where its conviction goes.":
        "Este é o ranking de carteiras inteligentes. O tamanho da esfera é o Nexora Score, e o brilho é a confiança dos dados. Escolha uma esfera pra ver pra onde vai a convicção dela.",
    "This is the token ranking. Ring size is the Intelligence Score and ring segments are qualified wallets. Pick a token to see who stands behind it.":
        "Este é o ranking de tokens. O tamanho do anel é o score de inteligência, e os segmentos são as carteiras qualificadas. Escolha um token pra ver quem está por trás dele.",
    "I didn't catch that. Try a token name, a wallet like wallet 2, or paste a CA or wallet address.":
        "Não entendi. Tente o nome de um token, uma carteira, tipo a carteira 2, ou cole um CA ou o endereço de uma carteira.",
    "Token scanned. The score is high, and the signal is bullish.": "Token analisado. O score é alto, e o sinal é de alta.",
    "Token scanned. Smart wallets are accumulating.": "Token analisado. As carteiras inteligentes estão acumulando.",
    "Token scanned. The signal is neutral for now.": "Token analisado. Por enquanto, o sinal é neutro.",
    "Token scanned. Careful, the signal shows distribution.": "Token analisado. Cuidado, o sinal mostra distribuição.",
    "Wallet scanned. This one rates elite.": "Carteira analisada. Essa é de elite.",
    "Wallet scanned. Worth watching, not following yet.": "Carteira analisada. Vale acompanhar, mas ainda não vale seguir.",
    "Names can be faked. Addresses can't.": "Nomes podem ser falsificados. Endereços, não.",
    "On Robinhood Chain, some memes trade against stock tokens like NVIDIA or SpaceX instead of ETH. Same meme, priced in a stock.":
        "Na Robinhood Chain, algumas memecoins são negociadas contra tokens de ações, como NVIDIA ou SpaceX, em vez de ETH. A mesma meme, com preço em ação.",
    "Careful. On Pons, buys in the first five seconds pay a tax that starts at 99% and decays to zero. Snipers pay the most.":
        "Cuidado. Na Pons, compras nos primeiros cinco segundos pagam uma taxa que começa em noventa e nove por cento e cai até zero. Os snipers pagam mais.",
    "Got an address on Base. Is it a token contract or a wallet?": "Recebi um endereço na Base. É o contrato de um token ou uma carteira?",
    "Guide offline. Turn me on to talk about wallets, tokens and scores.": "Guia desligada. Me ligue pra conversar sobre carteiras, tokens e scores.",
    # troca de idioma
    "Done! NEXORA is now in English.": "Pronto! Agora a NEXORA está em português.",
    # sigilo da metodologia (13/12/2026): falas que dizem onde olhar, no lugar das que explicavam a nota
    "The methodology stays internal to NEXORA. I can show you how to open a wallet or compare the information on the detail screens.":
        "A metodologia fica interna à NEXORA. Posso te mostrar como abrir uma carteira ou comparar os dados que aparecem nas fichas.",
    "Every score is on screen: on each sphere, in the ranking tables under the map and at the top of each profile. Tap a sphere to open a profile.":
        "Toda nota está na tela: em cada esfera, nas tabelas de ranking embaixo do mapa e no topo de cada perfil. Toque numa esfera para abrir um perfil.",
    "NEXORA reads the on-chain network. Smart wallets are spheres, tokens are double rings, and the lines show where conviction flows.":
        "A NEXORA lê a rede on-chain. As carteiras inteligentes são esferas, os tokens são anéis duplos, e as linhas mostram pra onde a convicção flui.",
    "Hi! Ask me about a wallet, a token, or where to find a score.":
        "Oi! Me pergunte sobre uma carteira, um token, ou onde achar uma nota.",
    "Ask me about a token, a wallet like wallet 3 or where to find a score, or paste a token CA or wallet address and I'll score it. I can open any view for you.":
        "Me pergunte sobre um token, uma carteira, tipo a carteira 3, ou onde achar uma nota. Ou cole o CA de um token ou o endereço de uma carteira que eu dou a nota. Posso abrir qualquer tela pra você.",
    "Start with the token's profile: liquidity and risk are there, and the wallet table shows who's in. Then check the chart on DexScreener.":
        "Comece pelo perfil do token: liquidez e risco ficam ali, e a tabela de carteiras mostra quem está dentro. Depois confira o gráfico no DexScreener.",
    "Curious how a wallet trades? Open its profile and follow the DeBank or explorer link to see every transaction it made.":
        "Quer ver como uma carteira opera? Abra o perfil dela e siga o link do DeBank ou do explorador para ver cada transação que ela fez.",
    "Right now the data is a snapshot of the network, not a live feed. The snapshot label sits at the top of the map.":
        "Por enquanto os dados são um retrato da rede, não uma leitura ao vivo. A etiqueta do retrato fica no topo do mapa.",
    "FDV is the fully diluted value: the token price times its total supply. The DexScreener button under my answers shows it live.":
        "FDV é o valor totalmente diluído: o preço do token vezes a quantidade total. O botão do DexScreener embaixo das minhas respostas mostra isso ao vivo.",
    "Liquidity is how much money sits in a token's pool. With little of it, a sale can move the price a lot. Each token profile shows its liquidity.":
        "Liquidez é quanto dinheiro tem na pool do token. Com pouca, uma venda pode mexer muito no preço. O perfil de cada token mostra a liquidez dele.",
    "Risk is a label on each profile. High risk doesn't mean bad, it just means it can swing hard. Open a token to see its risk next to its liquidity.":
        "Risco é uma etiqueta em cada perfil. Risco alto não quer dizer ruim, só que pode oscilar forte. Abra um token para ver o risco ao lado da liquidez.",
    "Airdrops arrive on-chain like any other transfer. Open a wallet and use the explorer link on its profile to see where each token came from.":
        "Airdrops chegam na blockchain como qualquer outra transferência. Abra uma carteira e use o link do explorador no perfil dela para ver de onde veio cada token.",
    "I love the moment someone opens a wallet and finds a good story in it. That's my favorite part of the job.":
        "Eu adoro quando alguém abre uma carteira e encontra uma boa história nela. É a minha parte favorita do trabalho.",
    "A cabal is a group of wallets that seem to move together. You can follow the cases in NEXORA Cabals, right in the menu.":
        "Uma cabala é um grupo de carteiras que parece se mover junto. Você pode acompanhar os casos na NEXORA Cabalas, direto no menu.",
    "Smart wallets are the ones NEXORA highlights on the map, one sphere each. Open any sphere to see its profile, positions and trades.":
        "Carteiras inteligentes são as que a NEXORA destaca no mapa, uma esfera para cada. Abra qualquer esfera para ver o perfil, as posições e as operações.",
    "A signal is a move the smart wallets make on-chain, like a new entry in a token. The latest ones are under Recent Network Signals, on the home screen.":
        "Sinal é um movimento que as carteiras inteligentes fazem na blockchain, como uma entrada nova num token. Os mais recentes ficam em Sinais Recentes da Rede, na tela inicial.",
    "Always check a token yourself before anything. Its profile shows liquidity and risk, and the buttons under my answers open it on DexScreener.":
        "Sempre confira um token você mesmo antes de qualquer coisa. O perfil dele mostra liquidez e risco, e os botões embaixo das minhas respostas abrem o token no DexScreener.",
    "Welcome to Nexora. I can open any wallet's galaxy for you, compare tokens, or show you where each score lives.":
        "Bem-vindo à NEXORA. Posso abrir a galáxia de qualquer carteira, comparar tokens ou te mostrar onde fica cada nota.",
    "Every ring is a token. Open one to see its score up close.":
        "Cada anel é um token. Abra um para ver a nota de perto.",
    # comandos da Mandy com as carteiras pontuadas (Fase Y, scripts/wallets_v3.js NXV3_LINES)
    'Hi! Want the bubble map, the token radar, or a look at what the watched wallets are buying right now?':
        'Oi! Quer o mapa de bolhas, o radar de tokens ou ver o que as carteiras vigiadas estão comprando agora?',
    'Hey, good to see you. Tap BUBBLE MAP up top, or ask me about any wallet or token.':
        'Oi, que bom te ver. Toque em MAPA DE BOLHAS lá em cima ou me pergunte sobre qualquer carteira ou token.',
    "Hello! Ask me for the token radar, a wallet number or a token ticker, and I'll open it.":
        'Olá! Peça o radar de tokens, o número de uma carteira ou o ticker de um token, e eu abro pra você.',
    "Hi there. I keep an eye on the watched wallets all day. Ask what they're buying now.":
        'Oi. Eu fico de olho nas carteiras vigiadas o dia todo. Pergunte o que elas estão comprando agora.',
    'I can open the bubble map, show the low-cap token radar, tell you what the watched wallets are buying now, open any wallet or token, and open the buy menu.':
        'Eu abro o mapa de bolhas, mostro o radar de tokens de baixo valor, conto o que as carteiras vigiadas estão comprando agora, abro qualquer carteira ou token e abro o menu de compra.',
    "Try: bubble map, token radar, buying now, wallet one, or a token ticker. I'll take you there.":
        'Experimente: mapa de bolhas, radar de tokens, comprando agora, carteira um ou o ticker de um token. Eu te levo até lá.',
    "Here's the bubble map. Radar tokens in the middle, the best wallets around them. Tap any bubble.":
        'Aqui está o mapa de bolhas. Os tokens do radar no meio e as melhores carteiras em volta. Toque em qualquer bolha.',
    "Map's open. Colors show each token's moment, and the lines show which wallets traded it.":
        'Mapa aberto. As cores mostram o momento de cada token e as linhas mostram quais carteiras negociaram.',
    'There you go. Switch between RADAR and TOP WALLETS at the top of the map.':
        'Pronto. Alterne entre RADAR e TOP CARTEIRAS no alto do mapa.',
    'Open any token and tap BUY TOKEN. It shows FOMO, Altcoinist and BasedBot and copies the contract for you. Nothing here is a buy signal.':
        'Abra qualquer token e toque em COMPRAR TOKEN. Aparecem o FOMO, o Altcoinist e o BasedBot, e o contrato já vai copiado. Nada aqui é sinal de compra.',
    'Pick a token on the radar, then tap BUY TOKEN: FOMO, Altcoinist or BasedBot. Paste the contract there. Always do your own research.':
        'Escolha um token no radar e toque em COMPRAR TOKEN: FOMO, Altcoinist ou BasedBot. Cole o contrato lá. Sempre faça sua própria pesquisa.',
    'No trades from the watched wallets in the last two days.':
        'Nenhuma operação das carteiras vigiadas nos últimos dois dias.',
    'The live feed is unavailable right now. Try again in a minute.':
        'A atividade ao vivo está indisponível agora. Tente de novo em um minuto.',
    'Loading the live feed. Ask me again in a few seconds.':
        'Estou carregando a atividade ao vivo. Pergunte de novo em alguns segundos.',
}

# textos que só aparecem na tela (sem voz)
# comentários curtos da Mandy na página ao trocar de estação (radio_page.js; texto em scripts/radio_fm_lines.py)
import os as _os, sys as _sys  # noqa: E402
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..'))
from radio_fm_lines import PAGE as _PAGE, PAGE_BACK as _PAGE_BACK  # noqa: E402
for _e, _p in _PAGE + _PAGE_BACK:
    SAY.setdefault(_e, _p)

UI = {
    # terminal da Mandy: botão do mapa, sugestões e abas do mapa (Fase Y)
    "BUBBLE MAP": "MAPA DE BOLHAS", "MAP": "MAPA", "@title:Bubble map": "Mapa de bolhas",
    "Token radar": "Radar de tokens", "Buying now?": "Comprando agora?", "How do I buy?": "Como eu compro?",
    "Who trades it?": "Quem negocia?", "What is it buying?": "O que ela está comprando?", "Best trade?": "Melhor operação?",
    "TOP WALLETS": "TOP CARTEIRAS",
    # botão TRADE (scripts/trade.py) e cartão "Mandy no FOMO" (scripts/fomo.py)
    'TRADE ▾': 'NEGOCIAR ▾',
    'TRADE': 'NEGOCIAR',
    'COPY CA': 'COPIAR CA',
    'COPIED ✓': 'COPIADO ✓',
    'TELEGRAM · COPIES THE CA': 'TELEGRAM · COPIA O CA',
    'LINK COMING SOON': 'LINK EM BREVE',
    'NOT ON THIS NETWORK': 'NÃO OPERA NESTA REDE',
    'Opens the bot in Telegram and copies the contract. Paste it in the chat to trade. DYOR, not financial advice.': 'Abre o bot no Telegram e copia o contrato. Cole no chat para negociar. Pesquise antes; não é recomendação de investimento.',
    'Copies the contract and opens FOMO or the bot in Telegram. Paste it there to buy. DYOR, not financial advice.': 'Copia o contrato e abre o FOMO ou o bot no Telegram. Cole lá para comprar. Pesquise antes; não é recomendação de investimento.',
    'APP · COPIES THE CA': 'APP · COPIA O CA',
    'BUY TOKEN': 'COMPRAR',
    'BUY TOKEN ▾': 'COMPRAR TOKEN ▾',
    '@title:NEXORA on Pons': 'NEXORA na Pons',
    '@aria-label:NEXORA on Pons': 'NEXORA na Pons',
    '@title:NEXORA on Telegram': 'NEXORA no Telegram',
    '@aria-label:NEXORA on Telegram': 'NEXORA no Telegram',
    '@title:NEXORA on DEX Screener': 'NEXORA no DEX Screener',
    '@aria-label:NEXORA on DEX Screener': 'NEXORA no DEX Screener',
    'CA COPIED': 'CA COPIADO',
    'CA COPIED · PASTE IT IN THE BOT': 'CA COPIADO · COLE NO BOT',
    '04 MANDY FOMO': '04 MANDY FOMO',
    'SIGNALS · FOMO': 'SINAIS · FOMO',
    'MANDY ON FOMO': 'MANDY NO FOMO',
    'COMING SOON': 'EM BREVE',
    "Mandy posts NEXORA's strongest token signals on FOMO: the token, the smart wallets behind it and the score. Follow her there to catch every new call.": 'A Mandy posta no FOMO os sinais mais fortes da NEXORA: o token, as carteiras inteligentes por trás dele e o score. Siga ela lá para não perder nenhum sinal novo.',
    "OPEN MANDY'S FOMO ↗": 'ABRIR O FOMO DA MANDY ↗',
    'PROFILE COMING SOON': 'PERFIL EM BREVE',
    'WHAT IS FOMO? ↗': 'O QUE É O FOMO? ↗',
    'SCAN TO FOLLOW ON YOUR PHONE': 'APONTE A CÂMERA PARA SEGUIR NO CELULAR',
    'TODAY ON NEXORA': 'HOJE NA NEXORA',
    'SNAPSHOT · NOT A FOMO POST': 'SNAPSHOT · NÃO É POST DO FOMO',
    'SMART WALLETS': 'CARTEIRAS INTELIGENTES',
    'SMART WALLET': 'CARTEIRA INTELIGENTE',
    'MAP ›': 'MAPA ›',
    'Signals are not financial advice. FOMO is a third-party app (fomo.family).': 'Sinais não são recomendação de investimento. O FOMO é um app de terceiros (fomo.family).',
    'MANDY ON FOMO ›': 'MANDY NO FOMO ›',
    '@title:MANDY ON FOMO': 'MANDY NO FOMO',
    '@aria-label:Mandy on FOMO': 'Mandy no FOMO',
    '@aria-label:Trade': 'Negociar',
    '@title:TELEGRAM · COPIES THE CA': 'TELEGRAM · COPIA O CA',
    '@aria-label:Close': 'Fechar',
    # menu de estações do rádio (scripts/radio.py)
    "RADIO STATIONS": "ESTAÇÕES DE RÁDIO",
    "ORCHESTRAL": "ORQUESTRAL",
    "Tap a station to play it. Starred stations show up on the arrows.": "Toque numa estação para tocar. As estações com estrela aparecem nas setinhas.",
    "ORIGINAL": "ORIGINAL",
    "@title:All stations": "Todas as estações",
    "@title:Add to favorites": "Favoritar",
    "@title:Remove from favorites": "Desfavoritar",
    "@aria-label:Radio stations": "Estações de rádio",
    "CTRL / ⌘ + SCROLL · DOUBLE-CLICK · + TO ZOOM": "CTRL / ⌘ + RODA · DUPLO CLIQUE · + PARA ZOOM",
    "DRAG TO MOVE · PINCH TO ZOOM": "ARRASTE PARA MOVER · PINCE PARA ZOOM",
    "DRAG · SCROLL · ARROWS TO MOVE": "ARRASTE · RODA · SETAS PARA MOVER",
    "DRAG TO MOVE · CTRL / ⌘ + SCROLL TO ZOOM": "ARRASTE PARA MOVER · CTRL / ⌘ + RODA PARA ZOOM",
    "SCROLL TO ZOOM · DRAG TO MOVE": "RODA PARA ZOOM · ARRASTE PARA MOVER",
    "SCROLL · DOUBLE-CLICK · + TO ZOOM": "RODA · DUPLO CLIQUE · + PARA ZOOM",

    # varredura completa (2ª rodada, 03/12/2026): o site em português fica todo em português
    "// ADDRESS": "// ENDEREÇO", "// TOKEN RANK": "// RANKING DO TOKEN", "// TOKEN SIGNAL": "// SINAL DO TOKEN",
    "14D ACCUMULATION": "ACUMULAÇÃO 14D", "30D CHANGE": "VARIAÇÃO 30D", "90D REALIZED": "REALIZADO 90D",
    "@aria-label:Breadcrumb": "Navegação", "@aria-label:Mandy is thinking": "A Mandy está pensando", "@aria-label:Zoom level": "Nível de zoom",
    "@title:Answers by Claude": "Respostas geradas pelo Claude", "@title:Language": "Idioma",
    "ACTION": "AÇÃO", "ADD": "AUMENTO", "BUY": "COMPRA", "SELL": "VENDA", "TRIM": "REDUÇÃO", "EXIT": "SAÍDA", "AMOUNT": "VALOR",
    "AVG HOLD TIME": "TEMPO MÉDIO NA POSIÇÃO", "AWAITING": "AGUARDANDO",
    "BULLISH": "EM ALTA", "ACCUMULATING": "ACUMULANDO", "DISTRIBUTING": "DISTRIBUINDO", "NEUTRAL": "NEUTRO", "DISTRIBUTION": "DISTRIBUIÇÃO",
    "STRONG": "FORTE", "WATCH": "OBSERVAR",
    "CHAIN": "REDE", "CONVICTION SCORE": "SCORE DE CONVICÇÃO", "COST": "CUSTO", "CURRENT STATUS": "SITUAÇÃO ATUAL",
    "DATA CONFIDENCE": "CONFIANÇA DOS DADOS", "EARLY ENTRIES": "ENTRADAS CEDO", "ELITE / QUALIFIED": "ELITE / QUALIFICADAS",
    "ENTRY FDV": "FDV NA ENTRADA", "ENTRY PRICE": "PREÇO DE ENTRADA", "ENTRY TIMELINE": "LINHA DO TEMPO DAS ENTRADAS",
    "ENTRY TIMING": "MOMENTO DA ENTRADA", "FORMAT": "FORMATO", "FREE · NO QUESTION USED": "GRÁTIS · NENHUMA PERGUNTA USADA",
    "HISTORICAL PERFORMANCE": "DESEMPENHO HISTÓRICO", "LARGEST POSITION": "MAIOR POSIÇÃO", "LINE = CONNECTION STRENGTH": "LINHA = FORÇA DA CONEXÃO",
    "LIQUIDITY": "LIQUIDEZ", "Loading language": "Carregando idioma", "NET ACCUMULATION": "ACUMULAÇÃO LÍQUIDA", "NOW": "AGORA",
    "NUMBER OF QUALIFIED WALLETS": "NÚMERO DE CARTEIRAS QUALIFICADAS", "QUALITY OF CONNECTED WALLETS": "QUALIDADE DAS CARTEIRAS CONECTADAS",
    "RECENT TRANSACTIONS": "TRANSAÇÕES RECENTES",
    "RING SEGMENTS = QUALIFIED WALLETS": "SEGMENTOS DO ANEL = CARTEIRAS QUALIFICADAS", "RISK AND LIQUIDITY": "RISCO E LIQUIDEZ",
    "RISK LEVEL": "NÍVEL DE RISCO", "RISK PROFILE": "PERFIL DE RISCO", "SIZE": "TAMANHO", "SIZE = INTELLIGENCE SCORE": "TAMANHO = SCORE DE INTELIGÊNCIA",
    "SMART WALLETS": "CARTEIRAS INTELIGENTES", "STOP DISCIPLINE": "DISCIPLINA DE STOP", "SYNCHRONIZATION BETWEEN ENTRIES": "SINCRONIA ENTRE AS ENTRADAS",
    "THINKING": "PENSANDO", "TIME": "HORA", "TOKEN SCORE": "SCORE DO TOKEN", "TOKENS HELD": "TOKENS NA CARTEIRA", "TOKENS HOLDINGS": "POSIÇÕES EM TOKENS",
    "TOKENS RANKED BY WEIGHTED SMART-WALLET CONVICTION": "TOKENS ORDENADOS PELA CONVICÇÃO PONDERADA DAS CARTEIRAS INTELIGENTES",
    "TOP CATEGORY": "CATEGORIA PRINCIPAL", "TRADED": "NEGOCIADO", "TRANSACTIONS": "TRANSAÇÕES", "TYPE": "TIPO",
    "WALLET DETAIL": "DETALHE DA CARTEIRA", "TOKEN DETAIL": "DETALHE DO TOKEN", "WALLET WEIGHT": "PESO DA CARTEIRA", "WEIGHTED": "PONDERADO",
    "Who leads it?": "Quem lidera?", "Elite wallets": "Carteiras de elite", "Token CA": "CA de token", "Wallet": "Carteira", "Token": "Token",
    "ALLOCATION": "ALOCAÇÃO", "FX · HIGH": "EFEITOS · ALTO", "FX · LITE": "EFEITOS · LEVE", "FX · AUTO · HIGH": "EFEITOS · AUTO · ALTO", "FX · AUTO · LITE": "EFEITOS · AUTO · LEVE", "EXPLORER ↗": "EXPLORADOR ↗",
    "FULL PORTFOLIO · DEBANK ↗": "CARTEIRA COMPLETA · DEBANK ↗", "guest@nexora": "visitante@nexora",
    "Click a token ring to open the wallets behind it. Rankings below are clickable. Real EVM (Elysium) wallets · metrics are estimates from a static snapshot.":
        "Clique no anel de um token pra abrir as carteiras por trás dele. Os rankings abaixo são clicáveis. Carteiras EVM reais (Elysium) · métricas estimadas a partir de uma foto fixa dos dados.",
    # linhas de "log" do terminal
    "query": "consulta", "graph.scan": "grafo.varredura", "intent": "intenção", "match": "resultado", "render": "exibição", "resolve": "resolver",
    "glossary.lookup": "glossário.busca", "cache.hit": "cache.encontrado", "cache.miss": "cache.vazio", "score.model": "modelo.score", "quota": "cota",
    "locked": "bloqueado", "ok": "ok",

    # telas de wallet/token, terminal e glossário (varredura de 03/12/2026)
    "AI WALLET INTELLIGENCE": "INTELIGÊNCIA DE CARTEIRAS",
    "YOU": "VOCÊ", "Biggest position?": "Maior posição?", "Its risk": "O risco dela", "Go back": "Voltar",
    "WALLET PROFILE": "PERFIL DA CARTEIRA", "// WALLET PROFILE": "// PERFIL DA CARTEIRA", "POSITIONS": "POSIÇÕES", "EST. PNL": "LUCRO EST.",
    "RISK": "RISCO", "HIGH": "ALTO", "MEDIUM": "MÉDIO", "LOW": "BAIXO", "LIQUIDITY AND RISK": "LIQUIDEZ E RISCO",
    "SIGNAL EXPLANATION": "EXPLICAÇÃO DO SINAL", "DOUBLE RING = TOKEN": "ANEL DUPLO = TOKEN", "TOKENS INTELLIGENCE": "INTELIGÊNCIA DE TOKENS",
    "TOKEN CONVICTION MAP": "MAPA DE CONVICÇÃO DO TOKEN", "Holder concentration": "Concentração de detentores",
    "Smart-wallet overlap": "Sobreposição de carteiras inteligentes", "SCORED FROM 0 TO 100": "NOTA DE 0 A 100", "SIZE = WEIGHTED SCORE": "TAMANHO = SCORE PONDERADO",
    "CONNECTED WALLET RANK": "RANKING DE CARTEIRAS CONECTADAS", "LEADING WALLETS": "CARTEIRAS NA FRENTE", "@aria-label:Live data": "Dados ao vivo",
    "of the weighted signal.": "do sinal ponderado.", "TOKEN CONTRACT OR WALLET?": "CONTRATO DE TOKEN OU CARTEIRA?",
    "WALLET ENTRY SYNCHRONIZATION": "SINCRONIA DE ENTRADA DAS CARTEIRAS", "CLUSTER": "GRUPO", "CONNECTED": "CONECTADAS",
    "CONVICTION GRAPH": "GRÁFICO DE CONVICÇÃO", "INTELLIGENCE SCORE": "SCORE DE INTELIGÊNCIA", "MARKET STRUCTURE": "ESTRUTURA DE MERCADO",
    "MAX DRAWDOWN": "QUEDA MÁXIMA", "RISK FACTORS": "FATORES DE RISCO", "RISK SUMMARY": "RESUMO DE RISCO", "SCORE COMPONENTS": "COMPONENTES DO SCORE",
    "SIGNAL": "SINAL",    "RISK-ADJ. PERFORMANCE 30%": "DESEMPENHO AJUST. AO RISCO 30%", "RISK-ADJ. PERF.": "DESEMP. AJUST. RISCO",
    "White markers: entries made before that token's smart-wallet cluster formed (green line).":
        "Marcas brancas: entradas feitas antes de o grupo de carteiras inteligentes desse token se formar (linha verde).",
    "CLICK TO INITIALIZE": "CLIQUE PARA INICIAR", "CLICK TO START": "CLIQUE PARA INICIAR", "NEXORA // CINEMATIC BUILD 0.5": "NEXORA // VERSÃO CINEMATOGRÁFICA 0.5",
    "AI WALLET INTELLIGENCE": "INTELIGÊNCIA DE CARTEIRAS COM IA", "INTRO": "INTRO", "RADIO": "RÁDIO",
    "MUSIC : ON": "MÚSICA : LIGADA", "MUSIC : OFF": "MÚSICA : DESLIGADA", "SOUND : ON": "SOM : LIGADO", "SOUND : OFF": "SOM : DESLIGADO",
    "MANDY : ON": "MANDY : LIGADA", "MANDY : OFF": "MANDY : DESLIGADA", "VOICE : ON": "VOZ : LIGADA", "VOICE : OFF": "VOZ : DESLIGADA",
    "TALK": "FALAR", "CLICK TO TALK": "CLIQUE PARA FALAR", "TURN ON MANDY": "LIGAR A MANDY",
    "01 TOP WALLETS": "01 MELHORES CARTEIRAS", "03 CABALS": "03 CABALAS", "NEW": "NOVO", "IN TEST": "EM TESTE", "02 TOP TOKENS": "02 MELHORES TOKENS", "TOP WALLETS": "MELHORES CARTEIRAS", "TOP TOKENS": "MELHORES TOKENS", "REJECTED TOKENS": "TOKENS REJEITADOS",
    "SMART WALLETS RANKED BY NEXORA SCORE": "CARTEIRAS INTELIGENTES ORDENADAS PELO NEXORA SCORE",
    "SNAPSHOT DATA": "DADOS FIXOS", "· SNAPSHOT DATA": "· DADOS FIXOS", "CLICK TO OPEN · SNAPSHOT DATA": "CLIQUE PARA ABRIR · DADOS FIXOS",
    "LIVE": "AO VIVO", "NETWORK STATUS": "STATUS DA REDE", "// NETWORK STATUS": "// STATUS DA REDE",
    "WALLETS TRACKED": "CARTEIRAS MONITORADAS", "TOKENS MAPPED": "TOKENS MAPEADOS", "LIVE CONNECTIONS": "CONEXÕES AO VIVO",
    "ELITE WALLETS": "CARTEIRAS DE ELITE", "ELITE WALLETS (≥90)": "CARTEIRAS DE ELITE (≥90)", "STRONGEST SIGNAL": "SINAL MAIS FORTE",
    "LAST SYNC": "ÚLTIMA SINC.", "SMART WALLETS × TOKENS": "CARTEIRAS INTELIGENTES × TOKENS",
    "Click a wallet sphere to open the tokens it holds. Rankings below are clickable. Real EVM (Elysium) wallets · metrics are estimates from a static snapshot.":
        "Clique numa esfera pra abrir os tokens dessa carteira. Os rankings abaixo são clicáveis. Carteiras EVM reais (Elysium) · métricas estimadas a partir de uma foto fixa dos dados.",
    "SIZE = NEXORA SCORE": "TAMANHO = NEXORA SCORE", "BLUE = ELITE (≥90) · SILVER = TOP 50": "AZUL = ELITE (≥90) · PRATA = TOP 50", "SPINNING ARCS = LAST SELECTED": "ARCOS GIRANDO = ÚLTIMA ESCOLHIDA", "GOLD LINE = HOLDING ≥ $20": "DOURADA = SEGURA ≥ $20", "DASHED = TRADED": "TRACEJADA = NEGOCIOU", "RINGED SPHERE = TOKEN": "ESFERA COM ARO = TOKEN", "GLOW = CONFIDENCE": "BRILHO = CONFIANÇA", "DOUBLE OUTLINE = LAST SELECTED": "CONTORNO DUPLO = ÚLTIMA ESCOLHIDA",
    "BLUE = BASE · GREEN = ROBINHOOD": "AZUL = BASE · VERDE = ROBINHOOD",
    # retrospectiva (research_snapshot.js): os mesmos textos do nxResearchText, para a 1ª montagem da tela já sair em português
    "UNDER OBSERVATION": "EM OBSERVAÇÃO", "PENDING REVIEW": "EM ANÁLISE",
    "PAIRED TRADE SCORE": "NOTA DE OPERAÇÕES PAREADAS", "PERFORMANCE SCORE": "NOTA DE DESEMPENHO",
    "MATCHED BUY–SELL PAIRS": "COMPRAS E VENDAS PAREADAS", "SINCE SIMULATED ENTRY": "DESDE A ENTRADA SIMULADA",
    "SINCE PRIOR MARKET REVIEW": "DESDE A REVISÃO ANTERIOR",
    "OBSERVED RISK": "RISCO OBSERVADO", "PARTIAL RISK": "RISCO PARCIAL",
    "VERIFIED BUYS": "COMPRAS VERIFICADAS", "OBSERVED SALES": "VENDAS OBSERVADAS",
    "BUYERS IN SAMPLE": "COMPRADORES NA AMOSTRA", "HISTORICAL TOKEN": "TOKEN HISTÓRICO",
    "No token cleared the checks for a current signal.": "Nenhum token passou pelas verificações para virar sinal atual.", "These are verified historical buys by this wallet.": "Estas são compras históricas confirmadas desta wallet.",
    "These wallets bought this token in the period studied.": "Estas wallets compraram este token no período analisado.", "Explore the Robinhood Chain and Base wallets and their historical trades.": "Explore as wallets da Robinhood Chain e da Base e seus trades históricos.",
    "NETWORK": "REDE", "RISK SNAPSHOT": "RECORTE DO RISCO",
    "VERIFIED BUYERS IN SAMPLE": "COMPRADORES VERIFICADOS NA AMOSTRA", "Higher scores mean more observed risk.": "Quanto maior a nota, maior o risco observado.",
    "PERIOD STUDIED": "RECORTE HISTÓRICO", "MAPPED TOKENS": "TOKENS NO MAPA",
    "SNAPSHOT": "RECORTE", "Buy": "Compra",
    "Later sale": "Venda posterior", "OBSERVED TRADE VALUES": "VALORES DAS TRANSAÇÕES OBSERVADAS",
    "VERIFIED HISTORICAL BUYS": "COMPRAS HISTÓRICAS VERIFICADAS", "Buy transaction": "Transação de compra",
    "BUY SIZE": "VALOR DA COMPRA", "LATER MARKET MOVE": "ALTA POSTERIOR DO TOKEN",
    "No purchases among tokens shown on the map.": "Nenhuma compra nos tokens exibidos no mapa.", "Risk reflects the evidence available at each review.": "O risco reflete os dados disponíveis em cada revisão.",
    "BUYERS": "COMPRADORES", "No tokens on the map.": "Nenhum token no mapa.",
    "HISTORICAL TOKEN MAP": "MAPA HISTÓRICO DE TOKENS", "WALLETS UNDER OBSERVATION": "WALLETS EM OBSERVAÇÃO",
    "BUYS": "COMPRAS", "About the sample": "Sobre a amostra",
    "HISTORICAL": "HISTÓRICO", "Research sample": "Amostra de pesquisa",
    "WALLETS RANKED BY NEXORA SCORE": "CARTEIRAS PELA NEXORA SCORE", "LOW-CAP TOKEN RADAR": "RADAR DE TOKENS DE BAIXO VALOR",
    "ON-CHAIN · 30D": "ON-CHAIN · 30 DIAS", "SIZE = LINKED WALLETS": "TAMANHO = CARTEIRAS LIGADAS",
    "RING = TOKEN UNDER OBSERVATION": "ARO = TOKEN EM OBSERVAÇÃO",
    "SIZE = VERIFIED BUYS": "TAMANHO = COMPRAS VERIFICADAS", "DASHED = VERIFIED BUY": "TRACEJADO = COMPRA VERIFICADA",
    "SIZE = HISTORICAL BUYERS": "TAMANHO = COMPRADORES HISTÓRICOS", "GOLD RING = TOKEN": "ARO DOURADO = TOKEN",
    "SMART WALLET RANK": "RANKING DE CARTEIRAS INTELIGENTES", "TOKENS INTELLIGENCE RANK": "RANKING DE INTELIGÊNCIA DE TOKENS",
    "WALLET": "CARTEIRA", "SCORE": "SCORE", "CONVICTION": "CONVICÇÃO", "TOP TOKENS ": "MELHORES TOKENS", "CONFIDENCE": "CONFIANÇA",
    "BEST TRADE": "MELHOR OPERAÇÃO", "ENTRY": "ENTRADA", "TOKEN": "TOKEN", "NETWORK WT.": "PESO NA REDE", "HOLDERS": "DETENTORES",
    "RECENT NETWORK SIGNALS": "SINAIS RECENTES DA REDE", "SCORING METHODOLOGY": "METODOLOGIA DO SCORE",
    "WALLET NEXORA SCORE": "NEXORA SCORE DA CARTEIRA", "TOKEN INTELLIGENCE SCORE": "SCORE DE INTELIGÊNCIA DO TOKEN",
    "Risk-adjusted performance": "Desempenho ajustado ao risco", "Entry timing": "Momento da entrada", "Consistency": "Consistência",
    "Realized PnL": "Lucro realizado", "Risk control": "Controle de risco", "Market influence": "Influência no mercado",
    "Quality of connected wallets": "Qualidade das carteiras conectadas", "Number of qualified wallets": "Número de carteiras qualificadas",
    "Net accumulation": "Acumulação líquida", "Synchronization between entries": "Sincronia entre as entradas", "Risk and liquidity": "Risco e liquidez",
    "Wallet count never sets a token's rank on its own. One excellent wallet can outweigh several with no proven history. Wallets flagged as cabals (coordinated groups, bundles and sybil farms) are kept off this ranking.":
        "A quantidade de carteiras sozinha nunca define a posição de um token. Uma carteira excelente pode pesar mais que várias sem histórico. Carteiras marcadas como cabala (grupos coordenados, bundles e fazendas de carteiras) ficam fora deste ranking.",
    "1,280 wallets flagged as cabals (coordinated groups) were kept off this ranking": "1.280 carteiras marcadas como cabala (grupos coordenados) ficaram fora deste ranking",
    "NEXORA GUIDE": "GUIA NEXORA", "NEXORA GUIDE ·": "GUIA NEXORA ·", "ONLINE": "ONLINE", "OFFLINE": "INATIVA", "SPEAKING": "FALANDO",
    "Best wallet?": "Melhor carteira?", "Top token?": "Melhor token?",    "What's a smart wallet?": "O que é uma carteira inteligente?", "Latest signal": "Último sinal", "Bubble map": "Mapa de bolhas", "BUBBLE MAP ›": "MAPA DE BOLHAS ›", "What can you do?": "O que você sabe fazer?",
    "Is this real data?": "Os dados são reais?", "Explain this signal": "Explique este sinal", "Explain this wallet": "Explique esta carteira",
    "Why are memes paired with stocks?": "Por que memes são pareadas com ações?",
    "Positioning, not financial advice": "Posicionamento, não conselho financeiro", "Scores shown on demo data until live": "Scores com dados de demonstração até ficar ao vivo",
    "As reported for Pons launches · not financial advice": "Conforme informado para lançamentos na Pons · não é conselho financeiro",
    "ENTER TO SEND · ESC TO CLOSE ·": "ENTER PARA ENVIAR · ESC PARA FECHAR ·", "‹ BACK": "‹ VOLTAR", "SKIP ›": "PULAR ›", "FILTER": "FILTRO",
    "LOCKED": "BLOQUEADO", "SOON": "EM BREVE", "COPIED": "COPIADO", "Copy the token contract address": "Copiar o endereço do contrato do token", "NEXORA on X": "NEXORA no X", "DEV WALLET · $NEXORA": "CARTEIRA DO DEV · $NEXORA", "@title:Map of the NEXORA dev wallet": "Mapa da carteira do dev da NEXORA", "Token page on Pons": "Página do token na Pons", "Contract address copied": "Endereço do contrato copiado", "Roadmap coming soon": "Roadmap em breve", "SCAN": "ANALISAR", "SHOW MORE": "VER MAIS", "SHOW LESS": "VER MENOS",
    "session.open": "sessão.aberta", "link": "conexão", "encrypted · channel 01": "criptografada · canal 01", "online": "online",
    "NEXORA v0.5 · CINEMATIC BUILD": "NEXORA v0.5 · VERSÃO CINEMATOGRÁFICA", "NEXORA · BETA 1.1": "NEXORA · BETA 1.1",
    "@placeholder:Ask Mandy or paste a CA / wallet…": "Pergunte à Mandy ou cole um CA / carteira…",
    "@placeholder:Ask or paste a CA / wallet  ( / )": "Pergunte ou cole um CA / carteira  ( / )",
    "@title:Turn Mandy on or off": "Ligar ou desligar a Mandy", "@title:Replay intro": "Ver a intro de novo", "@title:Background music": "Música de fundo",
    "@title:Sound (M)": "Som (M)", "@title:Mandy's voice": "Voz da Mandy", "@title:Talk to Mandy (T)": "Falar com a Mandy (T)",
    "@title:Talk (microphone)": "Falar (microfone)", "@title:Visual effects quality (auto)": "Qualidade dos efeitos visuais (auto)",
    "@aria-label:Send": "Enviar", "@aria-label:Talk to Mandy": "Falar com a Mandy", "@aria-label:Ask Mandy": "Perguntar à Mandy",
    "@aria-label:Main menu": "Menu principal", "@aria-label:Zoom in": "Aproximar", "@aria-label:Zoom out": "Afastar", "@aria-label:Fit all": "Mostrar tudo",
    "@aria-label:Reset view": "Voltar ao início", "@aria-label:Close (Esc)": "Fechar (Esc)", "@aria-label:Previous station": "Estação anterior",
    "@aria-label:Next station": "Próxima estação", "@aria-label:Radio station": "Estação de rádio", "@aria-label:Suggested questions": "Perguntas sugeridas",
    "@aria-label:Conversation": "Conversa", "@aria-label:Move up": "Mover para cima", "@aria-label:Move down": "Mover para baixo",
    "@aria-label:Move left": "Mover para a esquerda", "@aria-label:Move right": "Mover para a direita",
    "@aria-label:Mini map: click or drag to move": "Minimapa: clique ou arraste para mover",
    "@aria-label:Conviction graph of smart wallets and tokens": "Gráfico de convicção das carteiras inteligentes e tokens",
    # sigilo da metodologia (13/12/2026): falas que dizem onde olhar, no lugar das que explicavam a nota
    "Where do I see the score?":
        "Onde vejo a nota?",
    "What can I check on a token?":
        "O que dá pra conferir num token?",
    "WHERE":
        "ONDE",
    "EACH SPHERE":
        "CADA ESFERA",
    "TAP TO SEE THE PROFILE":
        "TOQUE PARA VER O PERFIL",
    "YOUR CHECKLIST":
        "SUA LISTA",
    "WHERE TO LOOK ON NEXORA":
        "ONDE OLHAR NA NEXORA",
    "1 · LIQUIDITY":
        "1 · LIQUIDEZ",
    "TOKEN PROFILE":
        "PERFIL DO TOKEN",
    "2 · RISK":
        "2 · RISCO",
    "3 · WALLETS":
        "3 · CARTEIRAS",
    "WALLET TABLE":
        "TABELA DE CARTEIRAS",
    "4 · CONTRACT":
        "4 · CONTRATO",
    "5 · CHART":
        "5 · GRÁFICO",
    "// METHODOLOGY":
        "// METODOLOGIA",
    "INTERNAL":
        "INTERNA",
    "KEPT INTERNAL":
        "FICA INTERNA",
    "WHERE TO SEE A SCORE":
        "ONDE VER UMA NOTA",
    "EACH PROFILE":
        "CADA PERFIL",
    "TAP A SPHERE":
        "TOQUE NUMA ESFERA",
    "SECOND TAB":
        "SEGUNDA ABA",
    "DETAIL SCREENS":
        "FICHAS",
    "COMPARE":
        "COMPARAR",
    "WALLETS":
        "CARTEIRAS",
    "TAP A TOKEN TO OPEN IT":
        "TOQUE NUM TOKEN PARA ABRIR",
    "// CHECKLIST":
        "// LISTA",
    "Many wallets are connected, but most have short histories and small allocations. Wallet count does not lift the score on its own, so the signal stays weak.":
        "Muitas carteiras estão conectadas, mas a maioria tem histórico curto e posições pequenas. A quantidade de carteiras sozinha não sobe o score, então o sinal continua fraco.",
}

RE = [
    # rótulo das bolhas da retrospectiva montado antes do pacote de português chegar ("Robinhood · 3 buys")
    (r"^(Robinhood|Base) · 1 buy$", r"\1 · 1 compra"),
    (r"^(Robinhood|Base) · (\d+) buys$", r"\1 · \2 compras"),
    (r"^(.+?) has a Nexora Score of ([\d.]+), status (\w+), best trade ([\d.]+)x\. It has no open position right now\.$",
     r"\1 tem Nexora Score \2, status \3, melhor operação de \4x. No momento não tem nenhuma posição aberta."),
    (r"^(\S+) risk is (\w+), with no liquidity reported \(launchpad tokens often don't report it\)\.$",
     r"O risco de \1 é \2, e a liquidez não foi informada (tokens de launchpad costumam não informar)."),
    (r"^(\S+) has no liquidity reported \(launchpad tokens often don't report it\), risk (\w+)\.$",
     r"\1 não tem liquidez informada (tokens de launchpad costumam não informar), risco \2."),
    (r"^Top (\d+) wallets: (.+)\.$", r"As \1 melhores carteiras: \2."),
    (r"^Top (\d+) tokens: (.+)\.$", r"Os \1 melhores tokens: \2."),
    (r"^(\S+) has the best trade of all: ([\d.]+)x\.$", r"\1 tem a melhor operação de todas: \2x."),
    (r"^(\S+) has the most smart wallets: (\d+) connected\.$", r"\1 é o token com mais carteiras inteligentes: \2 conectadas."),
    (r"^(\S+) entered (\S+) ([\d.]+)H after launch, the earliest entry I track\.$", r"\1 entrou em \2 \3 horas depois do lançamento, a entrada mais cedo que eu acompanho."),
    (r"^(\S+) risk is (\w+), with (\S+) of liquidity\.$", r"O risco de \1 é \2, com \3 de liquidez."),
    (r"^(\S+) has (\S+) of liquidity, risk (\w+)\.$", r"\1 tem \2 de liquidez, risco \3."),
    (r"^(\S+) has 1 elite wallet: (.+)\.$", r"\1 tem 1 carteira de elite: \2."),
    (r"^(\S+) has (\d+) elite wallets: (.+)\.$", r"\1 tem \2 carteiras de elite: \3."),
    (r"^(\S+) scores ([\d.]+), signal (\w+)\. 1 elite and 1 qualified wallets out of 1 connected\.$", r"\1 tem score \2, sinal \3. 1 carteira conectada, de elite e qualificada."),
    (r"^(\S+) scores ([\d.]+), signal (\w+)\. 1 elite and (\d+) qualified wallets out of (\d+) connected\.$", r"\1 tem score \2, sinal \3. 1 carteira de elite e \4 qualificadas, de \5 conectadas."),
    (r"^(\S+) scores ([\d.]+), signal (\w+)\. 0 elite and (\d+) qualified wallets out of (\d+) connected\.$", r"\1 tem score \2, sinal \3. Nenhuma carteira de elite e \4 qualificadas, de \5 conectadas."),

    # varredura completa (2ª rodada): rótulos com números
    (r"^(\d+) TRADES$", r"\1 OPERAÇÕES"), (r"^(\d+) DAYS$", r"\1 DIAS"), (r"^1 DAY$", r"1 DIA"),
    (r"^EARLY \((-?[\d.]+D)\)$", r"CEDO (\1)"), (r"^LATE \((-?[\d.]+D)\)$", r"TARDE (\1)"), (r"^STANDARD \((-?[\d.]+D)\)$", r"NORMAL (\1)"),
    (r"^EARLY$", r"CEDO"), (r"^LATE$", r"TARDE"), (r"^STANDARD$", r"NORMAL"),
    (r"^ALLOC ([\d.]+)%$", r"ALOC. \1%"), (r"^DOWN (.+)$", r"QUEDA \1"), (r"^UP (.+)$", r"ALTA \1"), (r"^FLAT (.+)$", r"ESTÁVEL \1"),
    (r"^SHOW MORE \(\+(\d+)\)$", r"VER MAIS (+\1)"), (r"^OPEN (\$\S+|0x\S+) ›$", r"ABRIR \1 ›"), (r"^Open (\$\S+)$", r"Abrir \1"),
    (r"^Why is (\S+) last\?$", r"Por que \1 está em último?"), (r"^#(\d+) OF (\d+)$", r"#\1 DE \2"),
    (r"^TOP WALLETS / WALLET / (\S+)$", r"MELHORES CARTEIRAS / CARTEIRA / \1"), (r"^TOP TOKENS / WALLET / (\S+)$", r"MELHORES TOKENS / CARTEIRA / \1"),
    (r"^TOP WALLETS / TOKEN / (\S+)$", r"MELHORES CARTEIRAS / TOKEN / \1"), (r"^TOP TOKENS / TOKEN / (\S+)$", r"MELHORES TOKENS / TOKEN / \1"),
    (r"^ELITE · (.+)$", r"ELITE · \1"), (r"^STRONG · (.+)$", r"FORTE · \1"), (r"^WATCH · (.+)$", r"OBSERVAR · \1"),
    (r"^resolving(.*)$", r"entendendo\1"), (r"^nodes:(\d+) edges:(\d+)$", r"nós:\1 conexões:\2"),
    (r"^NETWORK status · live:(\d+)$", r"REDE status · ao vivo:\1"), (r"^ADDRESS evm · type:\?$", r"ENDEREÇO evm · tipo:?"),
    (r"^WALLET (\S+) · score:([\d.]+)$", r"CARTEIRA \1 · score:\2"), (r"^POLICY methodology_internal$", r"POLÍTICA metodologia_interna"),
    (r"^RANK tokens · n:(\d+)$", r"RANKING tokens · n:\1"), (r"^SCAN (token|wallet) · score:([\d.]+) · (cached|sim)$", r"ANÁLISE \1 · score:\2 · \3"),

    (r"^([\d.]+)% OF PORTFOLIO$", r"\1% DA CARTEIRA"), (r"^OPEN (\S+) MAP ›$", r"ABRIR MAPA DE \1 ›"),
    (r"^OPEN (\S+) IN GRAPH ›$", r"ABRIR \1 NO GRÁFICO ›"), (r"^RANK #(\d+)$", r"POSIÇÃO #\1"),
    (r"^(\$\S+) entry (-?[\d.]+)D$", r"entrada em \1: \2D"), (r"^Compare with (\S+)$", r"Comparar com \1"),
    (r"^Compare (\S+) and (\S+)$", r"Comparar \1 e \2"),
    (r"^(\S+) entered (\$\S+) ([\d.]+)H after launch · now ([\d.]+)x$", r"\1 entrou em \2 \3 h após o lançamento · hoje \4x"),
    (r"^Net accumulation by tracked wallets per day\. Total: (\S+) units\.$", r"Acumulação líquida das carteiras monitoradas por dia. Total: \1 unidades."),
    (r"^(\S+) ranks #(\d+) with a Nexora Score of ([\d.]+) · best trade ([\d.]+)x$", r"\1 está em #\2 com Nexora Score \3 · melhor operação \4x"),
    (r"^(\d+) elite wallets? entered within (\d+) days of each other\. White markers are elite wallets; the blue band is their entry window\.$",
     r"\1 carteira(s) de elite entraram com até \2 dia(s) de diferença. As marcas brancas são carteiras de elite; a faixa azul é a janela de entrada."),
    (r"^\. (\d+) elite wallets? and (\d+) qualified wallets are connected out of (\d+)\. The top three wallets hold$",
     r". \1 carteira(s) de elite e \2 qualificadas conectadas, de \3. As três maiores carteiras detêm"),
    (r"^Signal status:$", r"Status do sinal:"),
    (r"^(\d+)M AGO$", r"HÁ \1 MIN"), (r"^(\d+) MIN AGO$", r"HÁ \1 MIN"), (r"^SYNC (\d+)M AGO$", r"SINC. HÁ \1 MIN"),
    (r"^(\d+)H AGO$", r"HÁ \1 H"), (r"^FREE · (\d+)/(\d+) LEFT THIS HOUR$", r"GRÁTIS · \1/\2 RESTANTES NESTA HORA"),
    (r"^(\S+) scores ([\d.]+), signal (\w+)\. (\d+) elite and (\d+) qualified wallets out of (\d+) connected\.$",
     r"\1 tem score \2, sinal \3. \4 carteiras de elite e \5 qualificadas, de \6 conectadas."),
    (r"^(.+?) has a Nexora Score of ([\d.]+), status (\w+), best trade ([\d.]+)x\. Its biggest position is (\S+) at ([\d.]+)%\.$",
     r"\1 tem Nexora Score \2, status \3, melhor operação de \4x. A maior posição é \5, com \6%."),
    (r"^(\S+) leads at ([\d.]+) against (\S+) at ([\d.]+)\. \S+ has (\d+) elite wallets, \S+ has (\d+)\.$",
     r"\1 lidera com \2, contra \4 de \3. \1 tem \5 carteiras de elite; \3 tem \6."),
    (r"^(\S+) has no elite wallets connected\.$", r"\1 não tem nenhuma carteira de elite conectada."),
    (r"^(\d+) wallets are elite, with a score of 90 or more: (.+)\.$", r"\1 carteiras são de elite, com score 90 ou mais: \2."),
    (r"^(.+?) has an estimated PnL of \+(.+?) and a best trade of ([\d.]+)x\.$", r"\1 tem lucro estimado de +\2 e melhor operação de \3x."),
    (r"^Its biggest position is (\S+) at ([\d.]+)% of the portfolio, entered EARLY at ([\d.]+) days\.$", r"A maior posição é \1, com \2% da carteira, comprada CEDO, em \3 dias."),
    (r"^Its biggest position is (\S+) at ([\d.]+)% of the portfolio, entered STANDARD at ([\d.]+) days\.$", r"A maior posição é \1, com \2% da carteira, comprada NO TEMPO NORMAL, em \3 dias."),
    (r"^Its biggest position is (\S+) at ([\d.]+)% of the portfolio, entered LATE at ([\d.]+) days\.$", r"A maior posição é \1, com \2% da carteira, comprada TARDE, em \3 dias."),
    (r"^(.+?) is first on (\S+)'s wallet list\.$", r"\1 é a primeira da lista de carteiras de \2."),
    (r"^(.+?) has the highest estimated PnL, \+(.+?), with a best trade of ([\d.]+)x\.$", r"\1 tem o maior lucro estimado, +\2, com melhor operação de \3x."),
    (r"^(\S+) risk is (\w+), with liquidity of (.+?)\. Data confidence (\d+)%\.$", r"O risco de \1 é \2, com liquidez de \3. Confiança dos dados: \4%."),
    (r"^Risk level (\w+)\. Largest position ([\d.]+)% in (\S+)\. Data confidence (\d+)%\.$", r"Nível de risco \1. Maior posição: \2% em \3. Confiança dos dados: \4%."),
    (r"^This demo tracks (\d+) wallets, (\d+) tokens and (\d+) live connections\. (\d+) wallets are elite\.$",
     r"A NEXORA acompanha \1 carteiras, \2 tokens e \3 conexões. \4 carteiras são de elite."),
    (r"^Token scanned on Base\. Simulated Token Score ([\d.]+), signal (\w+): (\d+) elite and (\d+) qualified wallets, (.+?) liquidity, and the top ten hold ([\d.]+)%\.$",
     r"Token analisado na Base. Score simulado \1, sinal \2: \3 carteiras de elite e \4 qualificadas, liquidez de \5, e os dez maiores detêm \6%."),
    (r"^Wallet scanned on Base\. Simulated Nexora Score ([\d.]+), status (\w+): ([\d.]+)% win rate, (.+?) estimated PnL and (\d+) early entries\.$",
     r"Carteira analisada na Base. Nexora Score simulado \1, status \2: \3% de acerto, PnL estimado de \4 e \5 entradas cedo."),
    (r"^Entries were synchronized: the strongest wallets moved before the cluster formed at (\d+)D, and net accumulation keeps rising\.$",
     r"As entradas foram sincronizadas: as carteiras mais fortes se moveram antes de o grupo se formar, em \1D, e a acumulação líquida continua subindo."),
    (r"^This wallet entered (\S+) before the cluster began to form\.$", r"Esta carteira entrou em \1 antes de o grupo começar a se formar."),
    (r"^Latest signal, (.+?): (.+)\.$", r"Último sinal, \1: \2."),
    (r"^(\d+) / (\d+) TOKENS$", r"\1 / \2 TOKENS"),
    (r"^Buy (\$\S+)$", r"Comprar \1"), (r"^Open wallet (\d+)$", r"Abrir carteira \1"),
]


# palavras em maiúsculas dentro das frases com dados (aplicadas depois dos moldes RE; "$EARLY" e outros tokens ficam)
WORDS = {
    "BULLISH": "EM ALTA", "ACCUMULATING": "ACUMULANDO", "DISTRIBUTING": "DISTRIBUINDO", "NEUTRAL": "NEUTRO",
    "BEARISH": "EM BAIXA", "ELITE": "ELITE", "STRONG": "FORTE", "WATCH": "OBSERVAR", "HIGH": "ALTO",
    "MEDIUM": "MÉDIO", "LOW": "BAIXO", "EARLY": "CEDO", "STANDARD": "NORMAL", "LATE": "TARDE",
}
