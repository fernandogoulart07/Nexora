"""Falas da Mandy no terminal quando a pessoa cola um token ou uma carteira (21/12/2026), nos dois idiomas.

Pedido do dono: "Deixe várias falas prontas pra quando eu tiver crédito no ElevenLabs. Ela falando do token que já está no
site e apresentando caminhos, ou ela falando que o token ou wallet não tem no site e entrará na fila de análise."

Grupos (o terminal escolhe pelo caso; dentro do grupo, sorteio "de saquinho", sem repetir a última):
  site_t   token que já está na NEXORA e passa no filtro: apresenta os caminhos (mapa, carteira do dev, compra)
  site_rj  token que está na NEXORA mas está fora do filtro agora (TOKENS REJEITADOS ou mercado fraco)
  site_w   carteira que já está na NEXORA: galáxia, DeBank
  q_t      token que não está na NEXORA: entra na fila de análise
  q_w      carteira que não está na NEXORA: entra na fila de análise
  inq      o endereço já estava na fila (outra pessoa mandou): acompanha a mesma análise
  done     o endereço foi analisado há pouco (menos de 30 min): o resultado já está pronto

Cada fala é genérica (sem símbolo, sem número): a Mandy fala só a frase; os números e o nome ficam escritos depois dela.
'need' = a fala cita um botão que só aparece às vezes ('dev' = mapa da CARTEIRA DO DEV; 'buy' = menu de compra;
'debank' = link do DeBank): sem o botão, a fala não é sorteada.

Voz: chave 'sq' de data/voice_lines.json. Sem gravação, a Mandy fala a frase curta que já está gravada (FALLBACK) e o texto
novo aparece escrito. Para gravar quando houver crédito na ElevenLabs:
  python3 scripts/mandy_tts.py en --dry   (mostra quantas faltam e quantos caracteres)
  python3 scripts/mandy_tts.py en  e  python3 scripts/mandy_tts.py pt   →   depois o build
Português sem algarismos (a voz lê melhor por extenso). O arquivo confere: nenhuma fala repetida, nenhum algarismo no
português, nenhuma palavra do método da nota (Fase V) e todo grupo com pelo menos 3 falas.
"""
import re

LANGS = ('en', 'pt')

LINES = {
    'site_t': [
        {'need': ['dev'],
         'en': "This token is already on NEXORA. Open its map to see the wallets behind it, or check the dev's wallet map right below.",
         'pt': "Esse token já está na NEXORA. Abra o mapa para ver as carteiras por trás dele, ou confira o mapa da carteira do dev logo abaixo."},
        {'en': "I already follow this one. The numbers are right here, and the buttons below take you to its map.",
         'pt': "Esse eu já acompanho. Os números estão aqui, e os botões logo abaixo levam você para o mapa dele."},
        {'need': ['dev'],
         'en': "Found it on NEXORA. Open the bubble map to see who holds it, or the dev wallet map to see what the dev did.",
         'pt': "Achei na NEXORA. Abra o mapa de bolhas para ver quem segura, ou o mapa da carteira do dev para ver o que o dev fez."},
        {'need': ['buy'],
         'en': "This one is on the radar. Check the numbers first; if you want to trade it, the buy menu is right below. It's not a buy signal.",
         'pt': "Esse está no radar. Confira os números primeiro; se quiser negociar, o menu de compra está logo abaixo. Não é sinal de compra."},
        {'en': "No need for the queue: this token is already on NEXORA. Tap the map button to see its galaxy.",
         'pt': "Nem precisa de fila: esse token já está na NEXORA. Toque no botão do mapa para ver a galáxia dele."},
        {'need': ['dev'],
         'en': "This token is on NEXORA already. Start with its galaxy, then open the dev wallet map and see where the money went.",
         'pt': "Esse token já está na NEXORA. Comece pela galáxia dele, depois abra o mapa da carteira do dev e veja para onde foi o dinheiro."},
        {'en': "I've got this one on the map. Here's the summary; the next step is its galaxy, just below.",
         'pt': "Esse está no meu mapa. Aqui vai o resumo; o próximo passo é a galáxia dele, logo abaixo."},
    ],
    'site_rj': [
        {'en': "This token is on NEXORA, but it's out of my filter right now. Read why here before anything else.",
         'pt': "Esse token está na NEXORA, mas está fora do meu filtro agora. Leia o motivo aqui antes de qualquer coisa."},
        {'need': ['dev'],
         'en': "I know this one, and it's flagged right now. Open the dev wallet map to see what happened.",
         'pt': "Esse eu conheço, e está marcado agora. Abra o mapa da carteira do dev para ver o que aconteceu."},
        {'en': "Careful with this one: it's on NEXORA, but it didn't hold up in the filter. The reasons are right here.",
         'pt': "Cuidado com esse: ele está na NEXORA, mas não se segurou no filtro. Os motivos estão aqui."},
        {'en': "This token is on my rejected side for now. Check the map and the reasons before anything.",
         'pt': "Esse token está do lado dos rejeitados por enquanto. Confira o mapa e os motivos antes de qualquer coisa."},
        {'en': "Found it, but it fell out of my filter. A weak market can bring it back; a dev sale can't.",
         'pt': "Achei, mas ele caiu do meu filtro. Mercado fraco pode trazer de volta; venda do dev, não."},
    ],
    'site_w': [
        {'en': "This wallet is already on NEXORA. Open its galaxy to see every token it touched.",
         'pt': "Essa carteira já está na NEXORA. Abra a galáxia dela para ver cada token que ela tocou."},
        {'en': "I already watch this wallet. Its score is here, and the button below opens its galaxy.",
         'pt': "Essa carteira eu já vigio. A nota está aqui, e o botão logo abaixo abre a galáxia dela."},
        {'en': "No need for the queue: this wallet is on the map. Want to see what it's buying? Open its galaxy.",
         'pt': "Nem precisa de fila: essa carteira está no mapa. Quer ver o que ela está comprando? Abra a galáxia dela."},
        {'need': ['debank'],
         'en': "Found it on NEXORA. Open the galaxy here, or the full portfolio on DeBank.",
         'pt': "Achei na NEXORA. Abra a galáxia aqui, ou a carteira completa no DeBank."},
        {'en': "This wallet is one of the ones I watch. Here's the summary; its galaxy is one tap away.",
         'pt': "Essa é uma das carteiras que eu vigio. Aqui vai o resumo; a galáxia dela está a um toque."},
        {'en': "Good pick, this wallet is already on the map. Follow the lines in its galaxy to see where its money goes.",
         'pt': "Boa escolha, essa carteira já está no mapa. Siga as linhas da galáxia dela para ver para onde vai o dinheiro."},
    ],
    'q_t': [
        {'en': "This token isn't on NEXORA yet, so it just went into the analysis queue. You can follow it right here.",
         'pt': "Esse token ainda não está na NEXORA, então entrou na fila de análise. Dá para acompanhar aqui mesmo."},
        {'en': "I don't have this token yet. I've put it in the queue; I'll check the market, the contract and the dev.",
         'pt': "Ainda não tenho esse token. Coloquei na fila; vou conferir o mercado, o contrato e o dev."},
        {'en': "New token for me. It's in the scan queue now; your place and the time are right below.",
         'pt': "Token novo para mim. Ele já está na fila do scan; a sua posição e o tempo estão logo abaixo."},
        {'en': "Not on the map yet, so I'll analyse it. Up to five at a time, in order of arrival: watch the bar move.",
         'pt': "Ainda não está no mapa, então eu vou analisar. Até cinco ao mesmo tempo, por ordem de chegada: acompanhe a barra."},
        {'en': "This one is new to NEXORA. It's in line for a full scan, including the wallets the dev funded.",
         'pt': "Esse é novo na NEXORA. Ele entrou na fila para um scan completo, inclusive das carteiras que o dev abasteceu."},
        {'en': "I haven't scanned this token yet. It's in the queue now; if the dev ever sold, I'll find it.",
         'pt': "Ainda não escaneei esse token. Ele já está na fila; se o dev já vendeu alguma vez, eu vou achar."},
    ],
    'q_w': [
        {'en': "This wallet isn't on NEXORA yet, so it just went into the analysis queue. Follow it right here.",
         'pt': "Essa carteira ainda não está na NEXORA, então entrou na fila de análise. Acompanhe aqui mesmo."},
        {'en': "I don't know this wallet yet. It's in the queue; I'll read its last thirty days of trades.",
         'pt': "Ainda não conheço essa carteira. Ela está na fila; vou ler os últimos trinta dias de operações."},
        {'en': "New wallet for me. It's in the scan queue now; your place and the time are right below.",
         'pt': "Carteira nova para mim. Ela já está na fila do scan; a sua posição e o tempo estão logo abaixo."},
        {'en': "Not on the map yet, so I'll study it: closed trades, wins and what it holds now.",
         'pt': "Ainda não está no mapa, então eu vou estudar: operações fechadas, acertos e o que ela segura agora."},
        {'en': "This wallet is new to NEXORA. It's in line; when it's done, you'll see its score here.",
         'pt': "Essa carteira é nova na NEXORA. Ela está na fila; quando terminar, você vê a nota dela aqui."},
        {'en': "I haven't read this wallet yet. It's in the queue now; good wallets can join the map later.",
         'pt': "Ainda não li essa carteira. Ela já está na fila; carteira boa pode entrar no mapa depois."},
    ],
    'inq': [
        {'en': "Someone already sent this one: it's in the queue. You can follow it right here.",
         'pt': "Alguém já mandou esse: ele está na fila. Dá para acompanhar aqui mesmo."},
        {'en': "This address is already in line. Same scan, same result for everyone; watch it here.",
         'pt': "Esse endereço já está na fila. Mesmo scan, mesmo resultado para todo mundo; acompanhe aqui."},
        {'en': "It's already being taken care of: it's in the queue now. Its progress is right below.",
         'pt': "Já está sendo cuidado: ele está na fila agora. O andamento está logo abaixo."},
    ],
    'done': [
        {'en': "I analysed this one a little while ago. The result is right below.",
         'pt': "Eu analisei esse há pouco. O resultado está logo abaixo."},
        {'en': "This one just went through the queue. Here's what I found.",
         'pt': "Esse acabou de passar pela fila. Olha o que eu achei."},
        {'en': "Fresh result: I checked this address minutes ago. Tap it to see every check.",
         'pt': "Resultado fresquinho: eu conferi esse endereço há poucos minutos. Toque para ver cada checagem."},
        {'en': "No need to wait: the analysis is ready. Open it to see the details.",
         'pt': "Nem precisa esperar: a análise já está pronta. Abra para ver os detalhes."},
    ],
}

# Already recorded in both voices (mandy_voice.NXF): spoken while a line above has no recording. The build checks that they
# are still in the site.
FALLBACK = {
    't': "Here's this token. The scores and the wallets behind it are on the screen.",
    'w': "Here's this wallet. Its score and positions are on the screen.",
    'g': "Got it. Everything is right here on the screen.",
}
FALLBACK_OF = {'site_t': 't', 'site_rj': 't', 'site_w': 'w', 'q_t': 'g', 'q_w': 'g', 'inq': 'g', 'done': 'g'}

NEEDS = {'dev', 'buy', 'debank'}
# Fase V: no line may talk about how a score is made.
METHOD = re.compile(r'\b(weight|formula|peso|fórmula|criteri|critério|cutoff|corte)', re.I)


def texts(lang):
    """Todas as falas de um idioma (para o scripts/mandy_tts.py gravar)."""
    return [ln[lang] for group in LINES.values() for ln in group]


def check():
    seen = set()
    for g, group in LINES.items():
        if g not in FALLBACK_OF:
            raise SystemExit(f'scan_lines: grupo {g} sem frase gravada de reserva')
        if len(group) < 3:
            raise SystemExit(f'scan_lines: o grupo {g} precisa de pelo menos 3 falas')
        for ln in group:
            for lang in LANGS:
                t = ln[lang].strip()
                if not t or t in seen:
                    raise SystemExit(f'scan_lines: fala vazia ou repetida: {t[:60]}')
                seen.add(t)
                if METHOD.search(t):
                    raise SystemExit(f'scan_lines: fala com palavra de método (Fase V): {t[:60]}')
            if re.search(r'\d', ln['pt']):
                raise SystemExit(f'scan_lines: português com algarismo: {ln["pt"][:60]}')
            bad = set(ln.get('need', [])) - NEEDS
            if bad:
                raise SystemExit(f'scan_lines: need desconhecido {bad}')
    return True


check()
