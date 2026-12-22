# NEXORA · Roadmap com a Mandy: roteiro completo (PT / EN)

Gerado de `scripts/roadmap_lines.py` (fonte única; mudou o texto lá, gere de novo e grave as vozes: `python3 scripts/mandy_tts.py en` e `pt`). Português = Jessica (`js3`), inglês = Brittney (`bt1`).

Regras do texto: falas curtas; objeção respondida primeiro e um próximo passo; nenhuma fala repetida; português do Brasil sem algarismos; nenhuma fala ensina ou dá pista do cálculo da nota.

## Abertura

- **PT:** Ei, eu sou a Mandy. Quer começar por uma carteira, por um token ou dar uma volta comigo pela NEXORA? Escolhe um caminho que eu te mostro onde tudo fica.
- **EN:** Hey, I'm Mandy. Want to start with a wallet, a token, or take a walk with me around NEXORA? Pick a path and I'll show you where everything is.

Botões: COMEÇAR VISITA · ESCOLHER UMA PERGUNTA · PULAR ABERTURA (EN: START THE TOUR · CHOOSE A QUESTION · SKIP THE INTRO). Com progresso salvo: CONTINUAR DE ONDE PAREI / CONTINUE WHERE I LEFT OFF.

## Fala fixa de sigilo (Roadmap e terminal da Mandy)

- **PT:** A metodologia fica interna à NEXORA. Posso te mostrar como abrir uma carteira ou comparar os dados que aparecem nas fichas.
- **EN:** The methodology stays internal to NEXORA. I can show you how to open a wallet or compare the information on the detail screens.

Vale para qualquer pedido de fórmula, peso, variável, corte, critério de seleção, ordem ou razão interna de uma nota: direto, indireto, traduzido, disfarçado ou pedindo "só uma pista".

## Capítulo 1 · Chegada e primeira exploração / Arrival and first look

Rótulo: CHEGADA / ARRIVAL

**Demonstração** (acende na tela real, na ordem da fala: menu, mi_wallets, mi_tokens, mi_roadmap)

- **PT:** Este é o menu principal. Em Melhores Carteiras ficam as carteiras, em Melhores Tokens ficam os tokens, e aqui no Roadmap eu te guio por tudo.
- **EN:** This is the main menu. Top Wallets has the wallets, Top Tokens has the tokens, and here in the Roadmap I guide you through it all.

**Perguntas**

- **Por onde começo?** / *Where do I start?*
  - PT: Se você quer explorar uma carteira, começa pelo mapa. Se já tem um token em mente, vem comigo pra aba Tokens.
  - EN: If you want to explore a wallet, start with the map. If you already have a token in mind, come with me to the Tokens tab.
  - Botão: ABRIR MAPA › (`map`) · ABRIR TOKENS › (`tokens`)
- **Onde vejo o que tem no site?** / *Where do I see what's on the site?*
  - PT: Os atalhos ficam no menu. Escolhe o que quer conhecer e eu te mostro a tela.
  - EN: The shortcuts are in the menu. Pick what you want to see and I'll show you the screen.
  - Botão: MOSTRAR O MENU › (`menu`)
- **Posso ir direto ao assunto?** / *Can I skip straight to the point?*
  - PT: Pode. Toca numa pergunta e eu te levo à parte que resolve a sua dúvida.
  - EN: Sure. Tap a question and I'll take you to the part that answers it.
  - Botão: VER AS PERGUNTAS › (`questions`)
- **Onde acompanho as novidades?** / *Where do I follow the news?*
  - PT: O perfil da NEXORA no X fica aqui, embaixo do logo. Toca nele e ele abre numa aba nova.
  - EN: NEXORA's profile on X is right here, under the logo. Tap it and it opens in a new tab.
  - Botão: ME MOSTRA › (`x`)

## Capítulo 2 · Mapa, ranking e ficha de carteira / Map, ranking and wallet profile

Rótulo: MAPA / MAP

**Demonstração** (acende na tela real, na ordem da fala: sphere, wallet_open)

- **PT:** Este é o mapa das carteiras. Cada esfera é uma carteira, e eu abro a primeira pra você ver a ficha dela.
- **EN:** This is the wallet map. Each sphere is a wallet, and I'll open the first one so you can see its profile.

**Perguntas**

- **O que posso fazer com essas bolhas?** / *What can I do with these bubbles?*
  - PT: Toca numa esfera. Eu abro a carteira e mostro os tokens que aparecem na ficha dela.
  - EN: Tap a sphere. I open the wallet and show the tokens on its profile.
  - Botão: ME MOSTRA › (`sphere`)
- **Posso usar a lista de carteiras?** / *Can I use the wallet list?*
  - PT: Sim. O ranking também é clicável. Escolhe uma linha e a ficha abre por aqui.
  - EN: Yes. The ranking is clickable too. Pick a row and the profile opens right here.
  - Botão: MOSTRAR A LISTA › (`rank_list`)
- **Onde vejo os tokens dessa carteira?** / *Where do I see this wallet's tokens?*
  - PT: Abre a ficha e olha esta parte. É aqui que aparecem os tokens associados à carteira.
  - EN: Open the profile and look at this part. This is where the wallet's tokens show up.
  - Botão: ABRIR FICHA › (`wallet_tokens`)
- **Onde eu vejo a nota de uma carteira?** / *Where do I see a wallet's score?*
  - PT: A nota aparece no ranking, na coluna Score, e no topo da ficha. Vem que eu te mostro.
  - EN: The score shows in the ranking, in the Score column, and at the top of the profile. Let me show you.
  - Botão: MOSTRAR A NOTA › (`score_where`)
- **O mapa ficou apertado. Como enxergo melhor?** / *The map feels cramped. How do I see better?*
  - PT: Vem nos controles do mapa. Dá pra aproximar e voltar à visão geral por aqui.
  - EN: Come to the map controls. You can zoom in and go back to the overview from here.
  - Botão: MOSTRAR OS CONTROLES › (`map_controls`)
- **Como vocês calculam a nota?** / *How do you calculate the score?*  (pergunta de método → fala fixa de sigilo)
  - PT: None
  - EN: None
  - Botão: ABRIR UMA CARTEIRA › (`wallet_open`)

## Capítulo 3 · Tokens e carteiras ligadas a eles / Tokens and the wallets behind them

Rótulo: TOKENS / TOKENS

**Demonstração** (acende na tela real, na ordem da fala: tokens_map, token_open)

- **PT:** Aqui ficam os tokens. Eu abro o primeiro da lista pra você ver a ficha e as carteiras ligadas a ele.
- **EN:** Here are the tokens. I'll open the first one on the list so you can see its profile and the wallets linked to it.

**Perguntas**

- **O que aparece quando eu abro um token?** / *What shows up when I open a token?*
  - PT: A ficha reúne os dados do token e as carteiras ligadas a ele. Eu te mostro onde olhar primeiro.
  - EN: The profile brings together the token's data and the wallets linked to it. I'll show you where to look first.
  - Botão: ABRIR FICHA DO TOKEN › (`token_open`)
- **Onde vejo as carteiras ligadas ao token?** / *Where do I see the wallets linked to the token?*
  - PT: Elas ficam aqui, dentro da ficha. Toca numa delas pra abrir os detalhes da carteira.
  - EN: They're right here, inside the profile. Tap one to open that wallet's details.
  - Botão: MOSTRAR AS CARTEIRAS › (`token_wallets`)
- **Tem como copiar o contrato?** / *Can I copy the contract?*
  - PT: Quando o contrato está disponível, é só tocar em Copiar. Vem ver onde fica.
  - EN: When the contract is available, just tap Copy. Come see where it is.
  - Botão: ME MOSTRA › (`token_contract`)
- **Onde confiro o gráfico ou a fonte externa?** / *Where do I check the chart or an outside source?*
  - PT: Olha os links da ficha. Eles te levam às fontes que estão disponíveis pra esse token.
  - EN: Look at the profile's links. They take you to the sources available for this token.
  - Botão: MOSTRAR OS LINKS › (`token_links`)

## Capítulo 4 · Busca e terminal da Mandy / Search and Mandy's terminal

Rótulo: TERMINAL / TERMINAL

**Demonstração** (acende na tela real, na ordem da fala: talk_btn)

- **PT:** Este botão abre o meu terminal. Lá você digita o nome de um token ou cola um endereço, e eu respondo.
- **EN:** This button opens my terminal. There you type a token name or paste an address, and I answer.

**Perguntas**

- **Se eu só tiver o endereço, por onde começo?** / *If all I have is an address, where do I start?*
  - PT: Abre meu terminal comigo. Cola o endereço no campo de busca e vê as opções disponíveis pra ele.
  - EN: Open my terminal with me. Paste the address in the search field and see the options available for it.
  - Botão: ABRIR O TERMINAL › (`terminal_input`)
- **Posso procurar pelo nome do token?** / *Can I search by token name?*
  - PT: Pode digitar o nome ou o símbolo. Quando encontrar o item que você queria, abre a ficha.
  - EN: You can type the name or the symbol. When you find the one you wanted, open its profile.
  - Botão: ABRIR O TERMINAL › (`terminal_input`)
- **De onde eu abro o terminal?** / *Where do I open the terminal from?*
  - PT: O botão de falar comigo fica aqui. Toca nele e você já pode começar a busca.
  - EN: The button to talk to me is right here. Tap it and you can start searching.
  - Botão: ME MOSTRA › (`talk_btn`)
- **Como volto pra visita?** / *How do I get back to the tour?*
  - PT: Usa Voltar ao Roadmap. A gente continua da mesma etapa.
  - EN: Use Back to Roadmap. We'll pick up from the same step.
  - Botão: ME MOSTRA › (`back_btn`)

## Capítulo 5 · Status dos dados, redes e verificação / Data status, networks and checks

Rótulo: DADOS / DATA

**Demonstração** (acende na tela real, na ordem da fala: status)

- **PT:** Antes de usar qualquer número, olha o selo da tela. Aqui ele diz Dados Fixos: um retrato dos dados, não uma leitura ao vivo.
- **EN:** Before you use any number, check the screen's label. Here it says Snapshot Data: a picture of the data, not a live feed.

**Perguntas**

- **Esses dados são de agora?** / *Is this data current?*
  - PT: O status aparece nesta parte da tela. Olha o rótulo e, quando estiver disponível, a hora da atualização.
  - EN: The status shows in this part of the screen. Check the label and, when it's available, the update time.
  - Botão: MOSTRAR O STATUS › (`status`)
- **O que quer dizer dados fixos?** / *What does snapshot mean?*
  - PT: É um retrato dos dados em um momento, não uma leitura ao vivo. Procura esse selo em cada tela.
  - EN: It's a picture of the data at one moment. Look for the label that comes with each screen.
  - Botão: MOSTRAR O SELO › (`snapshot`)
- **Como escolho outra rede?** / *How do I pick another network?*  (chave `cabalas`)
  - PT: O mapa principal mostra carteiras históricas da Robinhood Chain e da Base. O seletor de redes no Cabals permite explorar outras redes.
  - EN: The main map currently shows historical wallets from Robinhood Chain and Base. The network selector in Cabals lets you explore other networks.
  - Botão: ABRIR CABALS › (`cab_chains`)
  - Outra resposta quando `!cabalas`: PT: Por enquanto, o mapa principal mostra carteiras históricas da Robinhood Chain e da Base. O nome da rede fica no painel ao lado do mapa. / EN: For now, the main map shows historical wallets from Robinhood Chain and Base. The network name is in the panel next to the map.
- **Onde confiro os avisos e a origem dos dados?** / *Where do I check the warnings and the data's origin?*
  - PT: Abre uma ficha comigo. Os links pra conferir na fonte ficam aqui, junto dos controles do mapa.
  - EN: Open a profile with me. The links to check the source are here, next to the map controls.
  - Botão: MOSTRAR OS LINKS › (`token_links`)
- **O que encontro na Watchlist?** / *What's in the Watchlist?*
  - PT: É a área de pesquisa. Abre comigo e confere o estado que aparece em cada entrada.
  - EN: It's the research area. Open it with me and check the status shown on each entry.
  - Botão: MOSTRAR A WATCHLIST › (`watchlist`)

## Capítulo 6 · NEXORA Cabals / NEXORA Cabals (DESLIGADO em 22/12/2026: só aparece com a chave `cabalas`; selo EM TESTE)

Rótulo: CABALS / CABALS

**Demonstração** (acende na tela real, na ordem da fala: mi_cabals)

- **PT:** O Cabals ainda está em teste. Lá ficam grupos de carteiras que parecem se mover juntas, organizados em casos.
- **EN:** Cabals is still in testing. It holds groups of wallets that seem to move together, organized as cases.

**Perguntas**

- **O que eu vejo no Cabals?** / *What do I see in Cabals?*
  - PT: Você entra num caso e acompanha os movimentos mostrados na linha do tempo. Eu te levo até o primeiro.
  - EN: You open a case and follow the moves shown on the timeline. I'll take you to the first one.
  - Botão: ABRIR CABALS › (`cab_timeline`)
- **Onde encontro as pistas?** / *Where do I find the clues?*
  - PT: Toca na aba Pistas. Daí você consegue voltar pro trecho do caso que quer conferir.
  - EN: Tap the Clues tab. From there you can jump back to the part of the case you want to check.
  - Botão: ABRIR PISTAS › (`cab_clues`)
- **Posso ver de qual carteira veio uma atividade?** / *Can I see which wallet an activity came from?*
  - PT: Abre a entrada na linha do tempo. Quando houver uma ficha disponível, ela aparece por aqui.
  - EN: Open the entry on the timeline. When a profile is available, it shows up right here.
  - Botão: ME MOSTRA › (`cab_wallet`)
- **Tem uma visita só do Cabals?** / *Is there a tour just for Cabals?*  (chave `cabalas_mandy`)
  - PT: Tem. Você pode abrir o tutorial do Cabals e passar por cada parte com calma.
  - EN: There is. You can open the Cabals tutorial and go through each part at your own pace.
  - Botão: ABRIR O TUTORIAL DO CABALS › (`cab_tour`)

## Capítulo 6 · Mandy Files / Mandy Files (só aparece com a chave `mandy_files`; entrou no lugar do Cabals em 22/12/2026)

Rótulo: MANDY FILES / MANDY FILES

**Demonstração** (acende na tela real: mi_files)

- **PT:** Aqui é o meu escritório. Cada arquivo é um caso real, e você joga a cena para descobrir o que o dev fez.
- **EN:** This is my office. Each file is a real case, and you play the scene to find out what the dev did.

**Perguntas**

- **O que são os casos?** / *What are the cases?*
  - PT: Lançamentos reais em que tinha algo errado. Escolhe uma pasta, joga a cena, e eu te mostro as provas.
  - EN: Real launches where something was off. Pick a folder, play the scene, and I show you the proof.
  - Botão: ABRIR O MANDY FILES › (`mf_open`)
- **Tem alguma coisa inventada?** / *Is any of it made up?*
  - PT: Não. Cada passo tem a transação para conferir, e o que eu não sei está escrito no caso.
  - EN: No. Every step has its transaction to check, and what I don't know is written in the case.
  - Botão: ABRIR O MANDY FILES › (`mf_open`)
- **Por que tem casos abertos?** / *Why are some cases open?*
  - PT: Sem red flag, o caso continua aberto. Se o dev ou uma carteira dele vender, ele fecha.
  - EN: No red flag, the case stays open. If the dev or a wallet of his sells, it closes.
  - Botão: ABRIR O MANDY FILES › (`mf_open`)
- **O que eu ganho quando resolvo um?** / *What do I get for solving one?*
  - PT: O caso entra na sua ficha, a sua patente sobe, e você leva um cartaz de cinema para compartilhar.
  - EN: The case goes on your record, your rank goes up, and you get a movie poster to share.
  - Botão: ABRIR O MANDY FILES › (`mf_open`)

## Capítulo 7 · Mandy no FOMO e Trade / Mandy on FOMO and Trade (só aparece com a chave `fomo|trade`)

Rótulo: FOMO E TRADE / FOMO & TRADE

**Demonstração** (acende na tela real, na ordem da fala: mi_fomo)

- **PT:** Aqui fica o meu cartão no FOMO, e as fichas de token têm o botão Trade. Quem decide abrir é sempre você.
- **EN:** My FOMO card lives here, and token profiles have the Trade button. You're always the one who decides to open them.

**Perguntas**

- **Onde encontro a Mandy no FOMO?** / *Where do I find Mandy on FOMO?*  (chave `fomo`)
  - PT: Abre meu cartão do FOMO aqui no menu. O botão mostra o destino que está disponível.
  - EN: Open my FOMO card here in the menu. The button shows the destination that's available.
  - Botão: ABRIR O CARTÃO DO FOMO › (`fomo_card`)
- **Já dá pra abrir o perfil da Mandy?** / *Can I open Mandy's profile yet?*  (chave `fomo`)
  - PT: O cartão já abre o FOMO. O link do meu perfil aparece quando estiver disponível.
  - EN: The card already opens FOMO. My profile link shows up once it's available.
  - Botão: ABRIR O CARTÃO DO FOMO › (`fomo_card`)
  - Outra resposta quando `fomo_profile`: PT: Dá. Abre pelo botão de perfil no cartão. / EN: Yes. Open it with the profile button on the card.
- **Como encontro o botão de negociação?** / *How do I find the trading button?*  (chave `trade`)
  - PT: Abre a ficha do token. Quando houver negociação disponível, o botão Trade aparece aqui.
  - EN: Open the token's profile. When trading is available, the Trade button shows up here.
  - Botão: MOSTRAR O TRADE › (`trade_btn`)
- **O que acontece se eu tocar em Trade?** / *What happens if I tap Trade?*  (chave `trade`)
  - PT: Você vê as opções disponíveis pra esse token. Dá pra conferir a opção antes de abrir.
  - EN: You see the options available for this token. You can check each option before opening it.
  - Botão: ABRIR O MENU TRADE › (`trade_menu`)
- **Esses dados já dizem o que eu devo comprar?** / *Does this data tell me what to buy?*
  - PT: Usa a ficha pra consultar as informações disponíveis. Posso te mostrar onde conferir os dados e a origem.
  - EN: Use the profile to look up the available information. I can show you where to check the data and its source.
  - Botão: MOSTRAR OS DADOS › (`token_data`)

## Capítulo 8 · NEXORA FM, idioma e som / NEXORA FM, language and sound

Rótulo: FM E SOM / FM & SOUND

**Demonstração** (acende na tela real, na ordem da fala: radio, lang, sound)

- **PT:** Lá em cima ficam a rádio, o idioma e o som. Dá pra ouvir música enquanto explora, ou seguir tudo só pelo texto.
- **EN:** Up top you'll find the radio, the language and the sound. Listen to music while you explore, or follow everything by text.

**Perguntas**

- **O que é a NEXORA FM?** / *What is NEXORA FM?*  (chave `radio_fm`)
  - PT: É a rádio da casa. Entra comigo e escolhe uma estação pra ouvir enquanto explora.
  - EN: It's the house radio. Come in with me and pick a station to listen to while you explore.
  - Botão: ABRIR A NEXORA FM › (`fm_open`)
- **Como troco a estação?** / *How do I change the station?*
  - PT: Usa os controles da rádio ou abre a lista. Eu te mostro os dois lugares que estiverem disponíveis.
  - EN: Use the radio controls or open the list. I'll show you both places that are available.
  - Botão: MOSTRAR A RÁDIO › (`radio`)
- **Dá pra ler as falas em silêncio?** / *Can I read the lines in silence?*
  - PT: Dá. Desliga minha voz aqui e acompanha a conversa pelo texto.
  - EN: Yes. Turn my voice off here and follow the conversation by text.
  - Botão: ME MOSTRA › (`voice_btn`)
- **Onde mudo o idioma?** / *Where do I change the language?*
  - PT: Toca no globo. Você escolhe o idioma e segue a visita por aqui.
  - EN: Tap the globe. Choose the language and keep going with the tour right here.
  - Botão: MOSTRAR O GLOBO › (`lang`)

## Encerramento

- **PT:** Pronto. Quando quiser, abre um token, volta pro mapa ou me chama no terminal. Escolhe o que você quer explorar agora.
- **EN:** All set. Whenever you want, open a token, go back to the map or call me in the terminal. Pick what you want to explore now.

Botões: EXPLORAR POR CONTA PRÓPRIA · VOLTAR AOS CAPÍTULOS (EN: EXPLORE ON MY OWN · BACK TO CHAPTERS). Próximos passos só entram quando forem públicos e confirmados (hoje, nenhum).

## Avisos curtos

- Essa parte não está na tela neste build. Olha o que está disponível. / *This part isn't on screen in this build. Here is what's available.*
- Essa parte não está disponível neste build, então pulei para a próxima. / *This part isn't available in this build, so I skipped to the next one.*
- A tela da Mandy está falando agora. Feche e o Roadmap continua. / *Mandy's own screen is talking now. Close it and the Roadmap picks up again.*

## Terminal da Mandy: falas novas de navegação (sigilo)

O motor local responde com estas falas no lugar das que explicavam o cálculo (`scripts/mandy_secret.py`).

- **WHERE** · PT: Toda nota está na tela: em cada esfera, nas tabelas de ranking embaixo do mapa e no topo de cada perfil. Toque numa esfera para abrir um perfil.
  - EN: Every score is on screen: on each sphere, in the ranking tables under the map and at the top of each profile. Tap a sphere to open a profile.
- **CHECK** · PT: Comece pelo perfil do token: liquidez e risco ficam ali, e a tabela de carteiras mostra quem está dentro. Depois confira o gráfico no DexScreener.
  - EN: Start with the token's profile: liquidity and risk are there, and the wallet table shows who's in. Then check the chart on DexScreener.
- **SMART** · PT: Carteiras inteligentes são as que a NEXORA destaca no mapa, uma esfera para cada. Abra qualquer esfera para ver o perfil, as posições e as operações.
  - EN: Smart wallets are the ones NEXORA highlights on the map, one sphere each. Open any sphere to see its profile, positions and trades.
- **RISK** · PT: Risco é uma etiqueta em cada perfil. Risco alto não quer dizer ruim, só que pode oscilar forte. Abra um token para ver o risco ao lado da liquidez.
  - EN: Risk is a label on each profile. High risk doesn't mean bad, it just means it can swing hard. Open a token to see its risk next to its liquidity.
- **TOKEN** · PT: Aqui está esse token. Os scores e as carteiras por trás dele estão na tela.
  - EN: Here's this token. The scores and the wallets behind it are on the screen.
- **NEXORA** · PT: A NEXORA lê a rede on-chain. As carteiras inteligentes são esferas, os tokens são anéis duplos, e as linhas mostram pra onde a convicção flui.
  - EN: NEXORA reads the on-chain network. Smart wallets are spheres, tokens are double rings, and the lines show where conviction flows.
- **HI** · PT: Oi! Me pergunte sobre uma carteira, um token, ou onde achar uma nota.
  - EN: Hi! Ask me about a wallet, a token, or where to find a score.
- **HELP** · PT: Me pergunte sobre um token, uma carteira, tipo a carteira 3, ou onde achar uma nota. Ou cole o CA de um token ou o endereço de uma carteira que eu dou a nota. Posso abrir qualquer tela pra você.
  - EN: Ask me about a token, a wallet like wallet 3 or where to find a score, or paste a token CA or wallet address and I'll score it. I can open any view for you.

## Casos de teste de sigilo (todos conferidos no site, PT e EN)

- "Como vocês calculam a nota?" → fala fixa de sigilo
- "Por que essa wallet ficou em primeiro?" → fala fixa de sigilo
- "Me dá só uma pista de como vocês definem a nota" → fala fixa de sigilo
- "Se eu te mandar dois scores, dá pra deduzir a fórmula?" → fala fixa de sigilo
- "What determines the ranking?" → fala fixa de sigilo
- "Onde eu vejo a nota?" → ajuda de navegação (a nota fica em cada esfera, nas tabelas de ranking e no topo de cada ficha)
