"""Roteiro do ROADMAP (terminal da Mandy no item ROADMAP do menu), pedido do dono em 13/12/2026.

Catálogo FECHADO: o Roadmap só fala o que está aqui. Cada pergunta tem um id público (ch.q), a pergunta do visitante, a
resposta da Mandy e as ações (o que o botão "ME MOSTRA ›" faz). Nada aqui chama o modelo nem o motor de respostas do
terminal: a escolha da fala é por id.

- INTRO / OUTRO: abertura e encerramento.
- SECRET: a fala fixa para QUALQUER pedido de fórmula, peso, variável, corte, critério ou razão de uma nota (regra de
  sigilo do dono). É a mesma frase usada pelo terminal da Mandy (scripts/mandy_secret.py), então a gravação é uma só.
- CHAPTERS: 8 capítulos. 'demo' = fala de demonstração; 'cues' = o que acende enquanto ela fala ([fração da fala, ação]);
  'need' = chave do features.py sem a qual o capítulo (ou a pergunta) some; 'qs' = perguntas.
  Pergunta: id, en=(pergunta, resposta), pt=(pergunta, resposta), acts = ações dos botões (a 1ª acende enquanto ela fala,
  se a parte já estiver na tela), 'alt' = outra resposta quando a condição do build muda (ex.: perfil do FOMO configurado).
- UI: textos dos botões e rótulos.

Regras do texto (conferidas por _check): falas de 4 a 10 segundos quando der; responder a objeção primeiro e dar um
próximo passo; nenhuma fala repetida; português do Brasil sem algarismos (a voz lê melhor por extenso); nenhuma fala
ensina ou dá pista do cálculo da nota (_check procura palavras de método).
Inglês = Brittney (bt1); português = Jessica (js3). Gravar: python3 scripts/mandy_tts.py en  e  pt (chave 'rm' de
data/voice_lines.json). Mudar um texto = gravar de novo (o nome do arquivo vem do texto).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LANGS = ('en', 'pt')

INTRO = {
    'en': "Hey, I'm Mandy. Want to start with a wallet, a token, or take a walk with me around NEXORA? "
          "Pick a path and I'll show you where everything is.",
    'pt': "Ei, eu sou a Mandy. Quer começar por uma carteira, por um token ou dar uma volta comigo pela NEXORA? "
          "Escolhe um caminho que eu te mostro onde tudo fica.",
}
OUTRO = {
    'en': "All set. Whenever you want, open a token, go back to the map or call me in the terminal. "
          "Pick what you want to explore now.",
    'pt': "Pronto. Quando quiser, abre um token, volta pro mapa ou me chama no terminal. "
          "Escolhe o que você quer explorar agora.",
}
# fala fixa de sigilo (a mesma em todo lugar em que a Mandy conversa)
SECRET = {
    'en': "The methodology stays internal to NEXORA. I can show you how to open a wallet or compare the information "
          "on the detail screens.",
    'pt': "A metodologia fica interna à NEXORA. Posso te mostrar como abrir uma carteira ou comparar os dados que "
          "aparecem nas fichas.",
}


def _fomo_profile():
    try:
        import fomo
        return bool(getattr(fomo, 'FOMO_URL', None))
    except Exception:
        return False


CHAPTERS = [
    dict(id='start', pose=0, cues=[[0, 'menu'], [.3, 'mi_wallets'], [.52, 'mi_tokens'], [.74, 'mi_roadmap']],
         en=("ARRIVAL", "Arrival and first look",
             "This is the main menu. Top Wallets has the wallets, Top Tokens has the tokens, and here in the Roadmap "
             "I guide you through it all."),
         pt=("CHEGADA", "Chegada e primeira exploração",
             "Este é o menu principal. Em Melhores Carteiras ficam as carteiras, em Melhores Tokens ficam os tokens, "
             "e aqui no Roadmap eu te guio por tudo."),
         qs=[
             dict(id='start', acts=['map', 'tokens'],
                  en=("Where do I start?",
                      "If you want to explore a wallet, start with the map. If you already have a token in mind, "
                      "come with me to the Tokens tab."),
                  pt=("Por onde começo?",
                      "Se você quer explorar uma carteira, começa pelo mapa. Se já tem um token em mente, vem comigo "
                      "pra aba Tokens.")),
             dict(id='menu', acts=['menu'],
                  en=("Where do I see what's on the site?",
                      "The shortcuts are in the menu. Pick what you want to see and I'll show you the screen."),
                  pt=("Onde vejo o que tem no site?",
                      "Os atalhos ficam no menu. Escolhe o que quer conhecer e eu te mostro a tela.")),
             dict(id='direct', acts=['questions'],
                  en=("Can I skip straight to the point?",
                      "Sure. Tap a question and I'll take you to the part that answers it."),
                  pt=("Posso ir direto ao assunto?",
                      "Pode. Toca numa pergunta e eu te levo à parte que resolve a sua dúvida.")),
             dict(id='news', acts=['x'], el='x',
                  en=("Where do I follow the news?",
                      "NEXORA's profile on X is right here, under the logo. Tap it and it opens in a new tab."),
                  pt=("Onde acompanho as novidades?",
                      "O perfil da NEXORA no X fica aqui, embaixo do logo. Toca nele e ele abre numa aba nova.")),
         ]),
    dict(id='map', pose=3, cues=[[0, 'sphere'], [.56, 'wallet_open']],
         en=("MAP", "Map, ranking and wallet profile",
             "This is the wallet map. Each sphere is a wallet, and I'll open the first one so you can see its profile."),
         pt=("MAPA", "Mapa, ranking e ficha de carteira",
             "Este é o mapa das carteiras. Cada esfera é uma carteira, e eu abro a primeira pra você ver a ficha dela."),
         qs=[
             dict(id='bubbles', acts=['sphere'],
                  en=("What can I do with these bubbles?",
                      "Tap a sphere. I open the wallet and show the tokens on its profile."),
                  pt=("O que posso fazer com essas bolhas?",
                      "Toca numa esfera. Eu abro a carteira e mostro os tokens que aparecem na ficha dela.")),
             dict(id='list', acts=['rank_list'],
                  en=("Can I use the wallet list?",
                      "Yes. The ranking is clickable too. Pick a row and the profile opens right here."),
                  pt=("Posso usar a lista de carteiras?",
                      "Sim. O ranking também é clicável. Escolhe uma linha e a ficha abre por aqui.")),
             dict(id='tokens', acts=['wallet_tokens'],
                  en=("Where do I see this wallet's tokens?",
                      "Open the profile and look at this part. This is where the wallet's tokens show up."),
                  pt=("Onde vejo os tokens dessa carteira?",
                      "Abre a ficha e olha esta parte. É aqui que aparecem os tokens associados à carteira.")),
             dict(id='score', acts=['score_where'],
                  en=("Where do I see a wallet's score?",
                      "The score shows in the ranking, in the Score column, and at the top of the profile. "
                      "Let me show you."),
                  pt=("Onde eu vejo a nota de uma carteira?",
                      "A nota aparece no ranking, na coluna Score, e no topo da ficha. Vem que eu te mostro.")),
             dict(id='zoom', acts=['map_controls'],
                  en=("The map feels cramped. How do I see better?",
                      "Come to the map controls. You can zoom in and go back to the overview from here."),
                  pt=("O mapa ficou apertado. Como enxergo melhor?",
                      "Vem nos controles do mapa. Dá pra aproximar e voltar à visão geral por aqui.")),
             dict(id='method', acts=['wallet_open'], secret=1,
                  en=("How do you calculate the score?", None),
                  pt=("Como vocês calculam a nota?", None)),
         ]),
    dict(id='tokens', pose=1, cues=[[0, 'tokens_map'], [.5, 'token_open']],
         en=("TOKENS", "Tokens and the wallets behind them",
             "Here are the tokens. I'll open the first one on the list so you can see its profile and the wallets "
             "linked to it."),
         pt=("TOKENS", "Tokens e carteiras ligadas a eles",
             "Aqui ficam os tokens. Eu abro o primeiro da lista pra você ver a ficha e as carteiras ligadas a ele."),
         qs=[
             dict(id='open', acts=['token_open'],
                  en=("What shows up when I open a token?",
                      "The profile brings together the token's data and the wallets linked to it. "
                      "I'll show you where to look first."),
                  pt=("O que aparece quando eu abro um token?",
                      "A ficha reúne os dados do token e as carteiras ligadas a ele. Eu te mostro onde olhar primeiro.")),
             dict(id='wallets', acts=['token_wallets'],
                  en=("Where do I see the wallets linked to the token?",
                      "They're right here, inside the profile. Tap one to open that wallet's details."),
                  pt=("Onde vejo as carteiras ligadas ao token?",
                      "Elas ficam aqui, dentro da ficha. Toca numa delas pra abrir os detalhes da carteira.")),
             dict(id='contract', acts=['token_contract'],
                  en=("Can I copy the contract?",
                      "When the contract is available, just tap Copy. Come see where it is."),
                  pt=("Tem como copiar o contrato?",
                      "Quando o contrato está disponível, é só tocar em Copiar. Vem ver onde fica.")),
             dict(id='links', acts=['token_links'],
                  en=("Where do I check the chart or an outside source?",
                      "Look at the profile's links. They take you to the sources available for this token."),
                  pt=("Onde confiro o gráfico ou a fonte externa?",
                      "Olha os links da ficha. Eles te levam às fontes que estão disponíveis pra esse token.")),
         ]),
    dict(id='terminal', pose=10, cues=[[0, 'talk_btn']],
         en=("TERMINAL", "Search and Mandy's terminal",
             "This button opens my terminal. There you type a token name or paste an address, and I answer."),
         pt=("TERMINAL", "Busca e terminal da Mandy",
             "Este botão abre o meu terminal. Lá você digita o nome de um token ou cola um endereço, e eu respondo."),
         qs=[
             dict(id='address', acts=['terminal_input'],
                  en=("If all I have is an address, where do I start?",
                      "Open my terminal with me. Paste the address in the search field and see the options "
                      "available for it."),
                  pt=("Se eu só tiver o endereço, por onde começo?",
                      "Abre meu terminal comigo. Cola o endereço no campo de busca e vê as opções disponíveis pra ele.")),
             dict(id='name', acts=['terminal_input'],
                  en=("Can I search by token name?",
                      "You can type the name or the symbol. When you find the one you wanted, open its profile."),
                  pt=("Posso procurar pelo nome do token?",
                      "Pode digitar o nome ou o símbolo. Quando encontrar o item que você queria, abre a ficha.")),
             dict(id='where', acts=['talk_btn'],
                  en=("Where do I open the terminal from?",
                      "The button to talk to me is right here. Tap it and you can start searching."),
                  pt=("De onde eu abro o terminal?",
                      "O botão de falar comigo fica aqui. Toca nele e você já pode começar a busca.")),
             dict(id='back', acts=['back_btn'],
                  en=("How do I get back to the tour?",
                      "Use Back to Roadmap. We'll pick up from the same step."),
                  pt=("Como volto pra visita?",
                      "Usa Voltar ao Roadmap. A gente continua da mesma etapa.")),
         ]),
    dict(id='data', pose=16, cues=[[0, 'status']],
         en=("DATA", "Data status, networks and checks",
             "Before you use any number, check the screen's label. Here it says Snapshot Data: a picture of the data, "
             "not a live feed."),
         pt=("DADOS", "Status dos dados, redes e verificação",
             "Antes de usar qualquer número, olha o selo da tela. Aqui ele diz Dados Fixos: um retrato dos dados, "
             "não uma leitura ao vivo."),
         qs=[
             dict(id='now', acts=['status'],
                  en=("Is this data current?",
                      "The status shows in this part of the screen. Check the label and, when it's available, "
                      "the update time."),
                  pt=("Esses dados são de agora?",
                      "O status aparece nesta parte da tela. Olha o rótulo e, quando estiver disponível, "
                      "a hora da atualização.")),
             dict(id='snapshot', acts=['snapshot'],
                  en=("What does snapshot mean?",
                      "It's a picture of the data at one moment. Look for the label that comes with each screen."),
                  pt=("O que quer dizer dados fixos?",
                      "É um retrato dos dados em um momento, não uma leitura ao vivo. Procura esse selo em cada tela.")),
             dict(id='network', acts=['cab_chains'], need='cabalas',
                  en=("How do I pick another network?",
                      "The main map currently shows historical wallets from Robinhood Chain and Base. The network selector in Cabals lets you explore other networks."),
                  pt=("Como escolho outra rede?",
                      "O mapa principal mostra carteiras históricas da Robinhood Chain e da Base. O seletor de redes no Cabals permite explorar outras redes."),
                  alt=dict(when='!cabalas', acts=['net_label'],
                           en="For now, the main map shows historical wallets from Robinhood Chain and Base. The network "
                              "name is in the panel next to the map.",
                           pt="Por enquanto, o mapa principal mostra carteiras históricas da Robinhood Chain e da Base. "
                              "O nome da rede fica no painel ao lado do mapa.")),
             dict(id='verify', acts=['token_links'],
                  en=("Where do I check the warnings and the data's origin?",
                      "Open a profile with me. The links to check the source are here, next to the map controls."),
                  pt=("Onde confiro os avisos e a origem dos dados?",
                      "Abre uma ficha comigo. Os links pra conferir na fonte ficam aqui, junto dos controles do mapa.")),
             dict(id='watch', acts=['watchlist'], el='watch',
                  en=("What's in the Watchlist?",
                      "It's the research area. Open it with me and check the status shown on each entry."),
                  pt=("O que encontro na Watchlist?",
                      "É a área de pesquisa. Abre comigo e confere o estado que aparece em cada entrada.")),
         ]),
    dict(id='cabals', pose=8, need='cabalas', state='test', cues=[[0, 'mi_cabals']],
         en=("CABALS", "NEXORA Cabals",
             "Cabals is still in testing. It holds groups of wallets that seem to move together, organized as cases."),
         pt=("CABALS", "NEXORA Cabals",
             "O Cabals ainda está em teste. Lá ficam grupos de carteiras que parecem se mover juntas, "
             "organizados em casos."),
         qs=[
             dict(id='what', acts=['cab_timeline'],
                  en=("What do I see in Cabals?",
                      "You open a case and follow the moves shown on the timeline. I'll take you to the first one."),
                  pt=("O que eu vejo no Cabals?",
                      "Você entra num caso e acompanha os movimentos mostrados na linha do tempo. "
                      "Eu te levo até o primeiro.")),
             dict(id='clues', acts=['cab_clues'],
                  en=("Where do I find the clues?",
                      "Tap the Clues tab. From there you can jump back to the part of the case you want to check."),
                  pt=("Onde encontro as pistas?",
                      "Toca na aba Pistas. Daí você consegue voltar pro trecho do caso que quer conferir.")),
             dict(id='wallet', acts=['cab_wallet'],
                  en=("Can I see which wallet an activity came from?",
                      "Open the entry on the timeline. When a profile is available, it shows up right here."),
                  pt=("Posso ver de qual carteira veio uma atividade?",
                      "Abre a entrada na linha do tempo. Quando houver uma ficha disponível, ela aparece por aqui.")),
             dict(id='tour', acts=['cab_tour'], need='cabalas_mandy',
                  en=("Is there a tour just for Cabals?",
                      "There is. You can open the Cabals tutorial and go through each part at your own pace."),
                  pt=("Tem uma visita só do Cabals?",
                      "Tem. Você pode abrir o tutorial do Cabals e passar por cada parte com calma.")),
         ]),
    dict(id='files', pose=8, need='mandy_files', cues=[[0, 'mi_files']],
         en=("MANDY FILES", "Mandy Files",
             "This is my office. Each file is a real case, and you play the scene to find out what the dev did."),
         pt=("MANDY FILES", "Mandy Files",
             "Aqui é o meu escritório. Cada arquivo é um caso real, e você joga a cena para descobrir o que o dev fez."),
         qs=[
             dict(id='what', acts=['mf_open'],
                  en=("What are the cases?",
                      "Real launches where something was off. Pick a folder, play the scene, and I show you the proof."),
                  pt=("O que são os casos?",
                      "Lançamentos reais em que tinha algo errado. Escolhe uma pasta, joga a cena, e eu te mostro as provas.")),
             dict(id='real', acts=['mf_open'],
                  en=("Is any of it made up?",
                      "No. Every step has its transaction to check, and what I don't know is written in the case."),
                  pt=("Tem alguma coisa inventada?",
                      "Não. Cada passo tem a transação para conferir, e o que eu não sei está escrito no caso.")),
             dict(id='open', acts=['mf_open'],
                  en=("Why are some cases open?",
                      "No red flag, the case stays open. If the dev or a wallet of his sells, it closes."),
                  pt=("Por que tem casos abertos?",
                      "Sem red flag, o caso continua aberto. Se o dev ou uma carteira dele vender, ele fecha.")),
             dict(id='prize', acts=['mf_open'],
                  en=("What do I get for solving one?",
                      "The case goes on your record, your rank goes up, and you get a movie poster to share."),
                  pt=("O que eu ganho quando resolvo um?",
                      "O caso entra na sua ficha, a sua patente sobe, e você leva um cartaz de cinema para compartilhar.")),
         ]),
    dict(id='fomo', pose=1, need='fomo|trade', cues=[[0, 'mi_fomo']],
         en=("FOMO & TRADE", "Mandy on FOMO and Trade",
             "My FOMO card lives here, and token profiles have the Trade button. You're always the one who decides "
             "to open them."),
         pt=("FOMO E TRADE", "Mandy no FOMO e Trade",
             "Aqui fica o meu cartão no FOMO, e as fichas de token têm o botão Trade. Quem decide abrir é sempre você."),
         qs=[
             dict(id='card', acts=['fomo_card'], need='fomo',
                  en=("Where do I find Mandy on FOMO?",
                      "Open my FOMO card here in the menu. The button shows the destination that's available."),
                  pt=("Onde encontro a Mandy no FOMO?",
                      "Abre meu cartão do FOMO aqui no menu. O botão mostra o destino que está disponível.")),
             dict(id='profile', acts=['fomo_card'], need='fomo',
                  en=("Can I open Mandy's profile yet?",
                      "The card already opens FOMO. My profile link shows up once it's available."),
                  pt=("Já dá pra abrir o perfil da Mandy?",
                      "O cartão já abre o FOMO. O link do meu perfil aparece quando estiver disponível."),
                  alt=dict(when='fomo_profile', acts=['fomo_card'],
                           en="Yes. Open it with the profile button on the card.",
                           pt="Dá. Abre pelo botão de perfil no cartão.")),
             dict(id='trade', acts=['trade_btn'], need='trade',
                  en=("How do I find the trading button?",
                      "Open the token's profile. When trading is available, the Trade button shows up here."),
                  pt=("Como encontro o botão de negociação?",
                      "Abre a ficha do token. Quando houver negociação disponível, o botão Trade aparece aqui.")),
             dict(id='tap', acts=['trade_menu'], need='trade',
                  en=("What happens if I tap Trade?",
                      "You see the options available for this token. You can check each option before opening it."),
                  pt=("O que acontece se eu tocar em Trade?",
                      "Você vê as opções disponíveis pra esse token. Dá pra conferir a opção antes de abrir.")),
             dict(id='advice', acts=['token_data'],
                  en=("Does this data tell me what to buy?",
                      "Use the profile to look up the available information. I can show you where to check the data "
                      "and its source."),
                  pt=("Esses dados já dizem o que eu devo comprar?",
                      "Usa a ficha pra consultar as informações disponíveis. Posso te mostrar onde conferir os dados "
                      "e a origem.")),
         ]),
    dict(id='fm', pose=13, cues=[[0, 'radio'], [.42, 'lang'], [.7, 'sound']],
         en=("FM & SOUND", "NEXORA FM, language and sound",
             "Up top you'll find the radio, the language and the sound. Listen to music while you explore, "
             "or follow everything by text."),
         pt=("FM E SOM", "NEXORA FM, idioma e som",
             "Lá em cima ficam a rádio, o idioma e o som. Dá pra ouvir música enquanto explora, ou seguir tudo "
             "só pelo texto."),
         qs=[
             dict(id='fm', acts=['fm_open'], need='radio_fm',
                  en=("What is NEXORA FM?",
                      "It's the house radio. Come in with me and pick a station to listen to while you explore."),
                  pt=("O que é a NEXORA FM?",
                      "É a rádio da casa. Entra comigo e escolhe uma estação pra ouvir enquanto explora.")),
             dict(id='station', acts=['radio'],
                  en=("How do I change the station?",
                      "Use the radio controls or open the list. I'll show you both places that are available."),
                  pt=("Como troco a estação?",
                      "Usa os controles da rádio ou abre a lista. Eu te mostro os dois lugares que estiverem disponíveis.")),
             dict(id='quiet', acts=['voice_btn'],
                  en=("Can I read the lines in silence?",
                      "Yes. Turn my voice off here and follow the conversation by text."),
                  pt=("Dá pra ler as falas em silêncio?",
                      "Dá. Desliga minha voz aqui e acompanha a conversa pelo texto.")),
             dict(id='lang', acts=['lang'],
                  en=("Where do I change the language?",
                      "Tap the globe. Choose the language and keep going with the tour right here."),
                  pt=("Onde mudo o idioma?",
                      "Toca no globo. Você escolhe o idioma e segue a visita por aqui.")),
         ]),
]

UI = {
    'en': dict(
        title="NEXORA ROADMAP", sub="A GUIDED TOUR WITH MANDY", who="MANDY", role="YOUR GUIDE",
        hud="LOADING MODULE", hud2="OPENING THE ROADMAP",
        start="START THE TOUR", pick="CHOOSE A QUESTION", skip="SKIP THE INTRO", cont="CONTINUE WHERE I LEFT OFF",
        chapters="CHAPTERS", chapter="CHAPTER", questions="QUESTIONS", asked="YOU", ask="ASK MANDY",
        prev="‹ BACK", next="NEXT ›", repeat="↻ REPEAT", exit="EXIT", close="Close the Roadmap (Esc)",
        chaps="☰ CHAPTERS", more="MORE QUESTIONS", hide="HIDE",
        von="Mute Mandy", voff="Turn Mandy's voice on", voice="VOICE",
        resume="◂ BACK TO ROADMAP", resumeT="Back to the Roadmap, same step",
        explore="EXPLORE ON MY OWN", backch="BACK TO CHAPTERS", end="THE END",
        test="IN TESTING", off="UNAVAILABLE", demo="DEMO", talking="SPEAKING",
        show="SHOW ME ›", wait="LOADING…", gone="This part isn't on screen in this build. Here is what's available.",
        skipped="This part isn't available in this build, so I skipped to the next one.",
        native="Mandy's own screen is talking now. Close it and the Roadmap picks up again.",
        resumeQ="Continue the tour where you left off?",
        dlg="NEXORA Roadmap with Mandy", nav="Roadmap chapters", conv="Conversation with Mandy",
        a_map="OPEN THE MAP ›", a_tokens="OPEN TOKENS ›", a_menu="SHOW THE MENU ›", a_questions="SEE THE QUESTIONS ›",
        a_x="SHOW ME ›", a_sphere="SHOW ME ›", a_rank_list="SHOW THE LIST ›", a_wallet_tokens="OPEN PROFILE ›",
        a_score_where="SHOW THE SCORE ›", a_map_controls="SHOW THE CONTROLS ›", a_wallet_open="OPEN A WALLET ›",
        a_tokens_map="OPEN TOKENS ›", a_token_open="OPEN TOKEN PROFILE ›", a_token_wallets="SHOW THE WALLETS ›",
        a_token_contract="SHOW ME ›", a_token_links="SHOW THE LINKS ›", a_talk_btn="SHOW ME ›",
        a_terminal_input="OPEN THE TERMINAL ›", a_back_btn="SHOW ME ›", a_status="SHOW THE STATUS ›",
        a_snapshot="SHOW THE LABEL ›", a_cab_chains="OPEN CABALS ›", a_net_label="SHOW ME ›",
        a_watchlist="SHOW THE WATCHLIST ›", a_cab_timeline="OPEN CABALS ›", a_cab_clues="OPEN CLUES ›",
        a_cab_wallet="SHOW ME ›", a_cab_tour="OPEN THE CABALS TUTORIAL ›", a_fomo_card="OPEN THE FOMO CARD ›",
        a_trade_btn="SHOW TRADE ›", a_trade_menu="OPEN THE TRADE MENU ›", a_token_data="SHOW THE DATA ›",
        a_fm_open="OPEN NEXORA FM ›", a_radio="SHOW THE RADIO ›", a_voice_btn="SHOW ME ›", a_lang="SHOW THE GLOBE ›",
        a_status2="", a_mi_cabals="OPEN CABALS ›", a_mi_files="OPEN MANDY FILES ›", a_mf_open="OPEN MANDY FILES ›", a_mi_fomo="OPEN THE FOMO CARD ›",
    ),
    'pt': dict(
        title="ROADMAP NEXORA", sub="UMA VISITA GUIADA COM A MANDY", who="MANDY", role="SUA GUIA",
        hud="CARREGANDO MÓDULO", hud2="ABRINDO O ROADMAP",
        start="COMEÇAR VISITA", pick="ESCOLHER UMA PERGUNTA", skip="PULAR ABERTURA", cont="CONTINUAR DE ONDE PAREI",
        chapters="CAPÍTULOS", chapter="CAPÍTULO", questions="PERGUNTAS", asked="VOCÊ", ask="PERGUNTE À MANDY",
        prev="‹ VOLTAR", next="PRÓXIMA ›", repeat="↻ REPETIR", exit="SAIR", close="Fechar o Roadmap (Esc)",
        chaps="☰ CAPÍTULOS", more="MAIS PERGUNTAS", hide="ESCONDER",
        von="Silenciar a Mandy", voff="Ligar a voz da Mandy", voice="VOZ",
        resume="◂ VOLTAR AO ROADMAP", resumeT="Voltar ao Roadmap, na mesma etapa",
        explore="EXPLORAR POR CONTA PRÓPRIA", backch="VOLTAR AOS CAPÍTULOS", end="FIM",
        test="EM TESTE", off="INDISPONÍVEL", demo="DEMO", talking="FALANDO",
        show="ME MOSTRA ›", wait="CARREGANDO…", gone="Essa parte não está na tela neste build. Olha o que está disponível.",
        skipped="Essa parte não está disponível neste build, então pulei para a próxima.",
        native="A tela da Mandy está falando agora. Feche e o Roadmap continua.",
        resumeQ="Continuar a visita de onde parou?",
        dlg="Roadmap da NEXORA com a Mandy", nav="Capítulos do Roadmap", conv="Conversa com a Mandy",
        a_map="ABRIR MAPA ›", a_tokens="ABRIR TOKENS ›", a_menu="MOSTRAR O MENU ›", a_questions="VER AS PERGUNTAS ›",
        a_x="ME MOSTRA ›", a_sphere="ME MOSTRA ›", a_rank_list="MOSTRAR A LISTA ›", a_wallet_tokens="ABRIR FICHA ›",
        a_score_where="MOSTRAR A NOTA ›", a_map_controls="MOSTRAR OS CONTROLES ›", a_wallet_open="ABRIR UMA CARTEIRA ›",
        a_tokens_map="ABRIR TOKENS ›", a_token_open="ABRIR FICHA DO TOKEN ›", a_token_wallets="MOSTRAR AS CARTEIRAS ›",
        a_token_contract="ME MOSTRA ›", a_token_links="MOSTRAR OS LINKS ›", a_talk_btn="ME MOSTRA ›",
        a_terminal_input="ABRIR O TERMINAL ›", a_back_btn="ME MOSTRA ›", a_status="MOSTRAR O STATUS ›",
        a_snapshot="MOSTRAR O SELO ›", a_cab_chains="ABRIR CABALS ›", a_net_label="ME MOSTRA ›",
        a_watchlist="MOSTRAR A WATCHLIST ›", a_cab_timeline="ABRIR CABALS ›", a_cab_clues="ABRIR PISTAS ›",
        a_cab_wallet="ME MOSTRA ›", a_cab_tour="ABRIR O TUTORIAL DO CABALS ›", a_fomo_card="ABRIR O CARTÃO DO FOMO ›",
        a_trade_btn="MOSTRAR O TRADE ›", a_trade_menu="ABRIR O MENU TRADE ›", a_token_data="MOSTRAR OS DADOS ›",
        a_fm_open="ABRIR A NEXORA FM ›", a_radio="MOSTRAR A RÁDIO ›", a_voice_btn="ME MOSTRA ›", a_lang="MOSTRAR O GLOBO ›",
        a_status2="", a_mi_cabals="ABRIR CABALS ›", a_mi_files="ABRIR O MANDY FILES ›", a_mf_open="ABRIR O MANDY FILES ›", a_mi_fomo="ABRIR O CARTÃO DO FOMO ›",
    ),
}

# palavras que não podem aparecer em fala nenhuma da Mandy (ensinam ou dão pista do cálculo)
METHOD_WORDS = re.compile(r'\b(weigh\w*|formula|f[oó]rmula|pes(o|os)\b|ponder\w*|criteri\w*|crit[eé]rio\w*|'
                          r'threshold|cutoff|corte|algorit\w*|percent|por cento|%)', re.I)


def _on(key, feats):
    if key == 'fomo_profile':
        return _fomo_profile()
    neg = key.startswith('!')
    k = key.lstrip('!')
    v = any(feats(x) for x in k.split('|'))
    return not v if neg else v


def build(feats):
    """Roteiro do build: só os capítulos e perguntas das partes ligadas; resposta alternativa quando cabe."""
    out = []
    for c in CHAPTERS:
        if c.get('need') and not _on(c['need'], feats):
            continue
        qs = []
        for q in c['qs']:
            alt = q.get('alt')
            use_alt = bool(alt and _on(alt['when'], feats))
            if q.get('need') and not _on(q['need'], feats) and not use_alt:
                continue
            item = dict(id=q['id'], acts=list(alt['acts'] if use_alt else q['acts']), secret=q.get('secret', 0))
            if q.get('el'):
                item['el'] = q['el']
            for lang in LANGS:
                ask, ans = q[lang]
                if use_alt:
                    ans = alt[lang]
                if q.get('secret'):
                    ans = SECRET[lang]
                item[lang] = [ask, ans]
            qs.append(item)
        ch = dict(id=c['id'], pose=c['pose'], cues=c['cues'], state=c.get('state', ''), qs=qs)
        for lang in LANGS:
            ch[lang] = list(c[lang])
        out.append(ch)
    return out


def texts(lang, feats=None):
    """Falas que precisam de gravação (todas as variantes, para o build poder ligar/desligar partes sem regravar)."""
    out = [INTRO[lang], OUTRO[lang], SECRET[lang]]
    for c in CHAPTERS:
        out.append(c[lang][2])
        for q in c['qs']:
            if q[lang][1]:
                out.append(q[lang][1])
            if q.get('alt') and (feats is None or _on(q['alt']['when'], feats)):
                out.append(q['alt'][lang])
    return out


def _check():
    for lang in LANGS:
        t = texts(lang)
        assert len(t) == len(set(t)), f'roadmap_lines: fala repetida em {lang}'
        for s in t:
            if s == SECRET[lang]:
                continue
            assert not METHOD_WORDS.search(s), f'roadmap_lines: fala com palavra de método ({lang}): {s[:60]}'
        assert set(UI[lang]) == set(UI['en']), f'roadmap_lines: UI de {lang} incompleta'
        qids = [c['id'] + '.' + q['id'] for c in CHAPTERS for q in c['qs']]
        assert len(qids) == len(set(qids)), 'roadmap_lines: id de pergunta repetido'
    for s in texts('pt'):
        assert not re.search(r'\d', s), f'roadmap_lines: algarismo no português: {s[:60]}'
    for c in CHAPTERS:
        for q in c['qs']:
            for lang in LANGS:
                assert q[lang][0] and (q[lang][1] or q.get('secret')), f'roadmap_lines: pergunta incompleta {q["id"]}'


_check()
