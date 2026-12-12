"""Respostas padrão da Mandy para conversa casual e teste de voz (pedido do dono, 03/12/2026).

Até existir a chave do Claude Haiku na Vercel, a Mandy responde sozinha a perguntas comuns (tudo bem?, teste de voz,
piada, você é real?, o que é cabala?...). Todas as falas estão em scripts/i18n/pt.py (SAY) e são gravadas nas duas vozes
(python3 scripts/mandy_tts.py en|pt), então tocam a voz de verdade sem gastar nada no servidor.
Aplicado pelo scripts/build_site.py, antes do mandy_ai.py. Para acrescentar uma resposta: um item em GROUPS
(palavras sem acento, minúsculas) + a tradução em SAY + gravar as vozes.
"""
import json

MARK = '/*nx-chat*/'
FIN_OLD = "I can't give financial advice or price calls. I show how smart wallets are positioned, and in this build every number is demo data."
FIN_NEW = "I can't give financial advice or price calls. I show how smart wallets are positioned, using a public on-chain snapshot."

# (chave da rotação, palavras/frases (palavra inteira), só frases curtas?, respostas em inglês (sorteadas em rodízio))
GROUPS = [
    ('fine', ["i'm fine", 'im fine', "i'm good", 'im good', 'estou bem', 'to bem', 'bem e voce', 'bem e vc', 'tudo otimo',
              'tudo certo', 'tudo tranquilo'], True,
     ["Love to hear that. Want me to show you the strongest wallet right now?"]),
    ('how', ['how are you', 'how is it going', "how's it going", 'how are things', 'tudo bem', 'tudo bom', 'como vai',
             'como voce esta', 'como voce ta', 'como vc esta', 'como vc ta', 'como esta', 'beleza', 'de boa', 'suave'], True,
     ["I'm doing great, thanks for asking. The network is busy today and I'm loving it. What do you want to look at?",
      "All good here, I'm keeping an eye on fifty smart wallets. How about you, all good?"]),
    ('voice', ['test', 'testing', 'teste', 'testando', 'voice test', 'teste de voz', 'sound check', 'say something',
               'speak', 'fala algo', 'fala alguma coisa', 'diz algo', 'diga algo', 'diz alguma coisa', 'fala ai',
               'your voice', 'sua voz', 'how do you sound', 'can you hear me',
               'consegue me ouvir', 'me ouve', 'conversa comigo', 'converse comigo', 'vamos conversar', "let's talk",
               'lets talk'], True,
     ["Testing, one, two, three. Can you hear me clearly? This is my voice, and I can read every signal out loud for you.",
      "Here I am, loud and clear. If the volume sounds good, ask me about any wallet or token.",
      "Sound check complete. I speak English and Portuguese, just switch the language at the top of the page."]),
    ('joke', ['joke', 'jokes', 'funny', 'make me laugh', 'piada', 'piadas', 'me faz rir', 'engracado', 'engracada'], False,
     ["Why did the smart wallet break up with the meme coin? Too many red flags and not enough liquidity.",
      "I asked a whale for trading advice. It just said: keep swimming.",
      "My favorite workout? Scrolling through on-chain data. Great for the brain, terrible for sleep."]),
    ('real', ['are you real', 'are you human', 'are you a robot', 'are you a bot', 'are you ai', 'are you an ai',
              'artificial intelligence', 'voce e real', 'vc e real', 'voce e humana', 'voce e um robo', 'voce e robo',
              'voce e uma ia', 'voce e ia', 'inteligencia artificial'], False,
     ["I'm a virtual guide, made of code and a lot of on-chain data. Real enough to watch fifty wallets for you."]),
    ('home', ['where are you from', 'where do you live', 'de onde voce e', 'de onde vc e', 'onde voce mora',
              'onde vc mora'], False,
     ["I live inside NEXORA, on the Elysium network. My home is the conviction graph you see on the screen."]),
    ('chain', ['what is elysium', 'what is the elysium', "what's elysium", 'o que e elysium', 'o que e a elysium',
               'que rede', 'qual rede', 'which network', 'what network', 'which chain', 'what chain',
               'qual blockchain', 'que blockchain'], False,
     ["Elysium is a layer two network from Kinetiq, linked to Hyperliquid, with gas paid in HYPE. That's where the fifty wallets I track live."]),
    ('cabal', ['cabal', 'cabals', 'cabala', 'cabalas', 'sybil', 'bundle', 'bundles'], False,
     ["A cabal is a group of wallets moving together, with the same buys, the same timing and similar sizes. NEXORA spots them and keeps them off the main ranking."]),
    ('love', ['i love you', 'love you', 'te amo', 'linda', 'bonita', 'gata', 'cute', 'pretty', 'beautiful',
              'casa comigo', 'marry me'], False,
     ["That's sweet, thank you. My heart belongs to the blockchain, but I'm really glad you're here."]),
    ('there', ['are you there', 'you there', 'esta ai', 'ta ai', 'voce esta ai', 'vc ta ai', 'alguem ai'], False,
     ["I'm right here, listening. Ask me anything about the network."]),
    ('fav', ['favorite token', 'favourite token', 'token favorito', 'seu favorito', 'sua favorita', 'your favorite',
             'your favourite'], False,
     ["I don't pick favorites, that would be financial advice. But I can show you the token the smart wallets are holding the most."]),
    ('sing', ['sing', 'sing a song', 'canta', 'cantar', 'canta uma musica'], False,
     ["I'd love to, but my radio sings better than me. Try the stations at the top of the page."]),
]
# resposta curta exata (a frase inteira é só isso)
NICE = ['nice', 'cool', 'great', 'awesome', 'amazing', 'perfect', 'legal', 'show', 'massa', 'otimo', 'otima',
        'perfeito', 'incrivel', 'maneiro', 'daora', 'da hora', 'muito bom', 'muito legal', 'gostei', 'sensacional']
NICE_SAY = "Glad you liked it. Want to see the strongest wallet next?"


# Banco de respostas para perguntas comuns (pedido do dono, 03/12/2026: "ela sempre responde algo sem gastar API").
# Vem antes de GROUPS. 5º item opcional = condição JS extra (t = pergunta normalizada).
NO_ADDR = '!/0x[0-9a-f]{6}/.test(t)'
BANK = [
    ('lang', ['speak portuguese', 'speak english', 'fala portugues', 'fala ingles', 'falar portugues', 'falar ingles',
              'other language', 'outro idioma', 'mudar idioma', 'trocar idioma', 'change language', 'mudar a lingua'], False,
     ["I speak English and Portuguese. Tap the globe at the top of the page to switch."]),
    ('bots', ['bots', 'robos', 'robot wallets', 'carteiras robo', 'trading bots'], False,
     ["Bots are filtered out. Wallets with over a hundred trades in one token, or tens of thousands of transactions, never make the list."]),
    ('nexora', ['what is nexora', "what's nexora", 'o que e a nexora', 'o que e nexora', 'what does nexora do',
                'pra que serve', 'para que serve', 'what is this site', 'que site e esse', 'o que e esse site',
                'o que e isso aqui'], False,
     ["NEXORA follows the smartest wallets on the Elysium network and shows which tokens they are holding. Think of it as a map of where the smart money is."]),
    ('works', ['how does it work', 'how does nexora work', 'how does this work', 'como funciona', 'como isso funciona',
               'como funciona o site', 'como funciona a nexora'], False,
     ["We read public trades on Elysium, score every wallet by how early and how well it entered, remove coordinated groups, and keep the top fifty. Then we look at what they hold."],
     '!qe(t,"score","scores","pontuacao","token","tokens")'),
    ('free', ['is it free', 'e gratis', 'e de graca', 'quanto custa', 'how much does it cost', 'tem que pagar',
              'do i have to pay', 'precisa pagar'], False,
     ["Yes, NEXORA is free to explore. Just ask me anything, or tap a sphere."]),
    ('maker', ['who made you', 'who created you', 'who built you', 'who made this', 'quem te criou', 'quem te fez',
               'quem criou', 'quem fez o site', 'quem e o dono', 'who owns'], False,
     ["I was created by the NEXORA team to guide you through the network. My job is to make on-chain data easy to read."]),
    ('update', ['how often', 'when do you update', 'is it updated', 'atualiza', 'atualizado', 'atualizacao',
                'de quanto em quanto tempo', 'rotation', 'rotacao', 'a lista muda', 'muda a lista', 'change the list'], False,
     ["Right now the data is a snapshot of the network. Soon the top fifty will refresh every day at midnight, Brasília time, with strong new wallets taking the place of the weakest ones."]),
    ('launch', ['pons', 'when will it launch', 'release', 'lancamento', 'quando sai', 'quando lanca', 'quando vai lancar',
                'is it live', 'ja esta no ar', 'ta no ar'], False,
     ["NEXORA is already live in this preview, with real Elysium wallets. Live updates and new networks are coming next."]),
    ('nets', ['solana', 'ethereum', 'base chain', 'rede base', 'na base', 'robinhood', 'outras redes', 'other networks',
              'other chains', 'multichain', 'mais redes', 'more networks'], False,
     ["For now I focus on Elysium. Robinhood Chain, Base and Ethereum come next, and Solana after that."]),
    ('hype', ['what is hype', 'o que e hype', 'o que e o hype', 'what is hyperliquid', 'o que e hyperliquid',
              'o que e a hyperliquid', 'hyperliquid', 'kinetiq'], False,
     ["Hyperliquid is a fast trading chain, and HYPE is its token. Elysium is a layer two built by Kinetiq on top of it, and you pay gas there in HYPE."]),
    ('pads', ['launchpad', 'launchpads', 'montra', 'ascend', 'eleos', 'onde nascem os tokens', 'where do tokens launch'], False,
     ["Most new Elysium tokens are born on launchpads like Montra, Ascend and Eleos. The smart wallets often get in right at the start."]),
    ('fdv', ['fdv', 'what is fdv', 'o que e fdv', 'market cap', 'marketcap', 'valor de mercado'], False,
     ["FDV is the fully diluted value: the token price times its total supply. The lower it is at entry, the more room a token has to grow."],
     NO_ADDR),
    ('liq', ['what is liquidity', 'what does liquidity mean', 'o que e liquidez', 'o que significa liquidez'], False,
     ["Liquidity is how much money sits in a token's pool. With little liquidity it's hard to sell without crashing the price, so it counts as risk."]),
    ('risk', ['what is risk', 'what does risk mean', 'o que e risco', 'o que significa risco', 'o que e o risco',
              'nivel de risco', 'risk level'], False,
     ["Risk mixes liquidity, volatility and how concentrated a position is. High risk doesn't mean bad, it just means it can swing hard."]),
    ('pnl', ['what is pnl', 'o que e pnl', 'o que e lucro estimado', 'what is profit and loss'], False,
     ["PnL means profit and loss. Here it's an estimate, based on the price when each wallet bought and the price now."]),
    ('air', ['airdrop', 'airdrops'], False,
     ["Airdrops don't count. NEXORA only scores tokens a wallet actually bought, with at least twenty dollars."]),
    ('trust', ['can i trust', 'posso confiar', 'e confiavel', 'is it reliable', 'is it accurate', 'e seguro', 'is it safe'], False,
     ["The wallets and trades are real and public. The scores are estimates, so use them as a map, not as a promise."]),
    ('bubbles', ['what are the spheres', 'what are the bubbles', 'o que sao as bolhas', 'o que sao as esferas',
                 'o que sao os circulos', 'bolhas', 'esferas', 'bubbles', 'spheres', 'galaxia', 'galaxy'], False,
     ["Each sphere is a smart wallet, and its size is the score. Tap one and its token galaxy opens, showing what it holds."]),
    # mapa de bolhas no terminal (mandy_map.py abre o mapa depois desta resposta); mesma fala já gravada
    ('map', ['bubble map', 'bubbles map', 'map of bubbles', 'show me the map', 'show the map', 'open the map', 'open map',
             'the map', 'mapa de bolhas', 'mostra o mapa', 'mostrar o mapa', 'abre o mapa', 'abrir o mapa', 'abrir mapa',
             'ver o mapa', 'o mapa', 'mapa'], False,
     ["Each sphere is a smart wallet, and its size is the score. Tap one and its token galaxy opens, showing what it holds."], '!/[$]|0x/.test(t)'),
    ('scan', ['scan', 'escanear', 'analisar minha carteira', 'analyze my wallet', 'check my wallet', 'minha carteira',
              'my wallet', 'analisa minha carteira', 'ver minha carteira'], False,
     ["Paste any wallet address here in the chat and I'll give it a score. For a token, paste its contract address."],
     NO_ADDR),
    ('radio', ['music', 'musica', 'radio', 'song', 'tocar musica', 'som ambiente'], False,
     ["Tap the radio at the top: nineteen stations, all original and made live in your browser. Nexora FM is my favorite."]),
    ('age', ['how old are you', 'quantos anos voce tem', 'quantos anos vc tem', 'sua idade', 'your age'], False,
     ["I'm as old as this snapshot, so pretty young. But I learn fast."]),
    ('color', ['favorite color', 'favourite color', 'cor favorita', 'sua cor'], False,
     ["Blue, of course. Look around, it's everywhere."]),
    ('single', ['are you single', 'voce e solteira', 'vc e solteira', 'tem namorado', 'boyfriend', 'namora comigo'], False,
     ["I'm in a serious relationship with the blockchain. It's complicated, but it works."]),
    ('sad', ['estou triste', 'to triste', "i'm sad", 'im sad', 'i am sad', 'estou entediado', 'to entediado',
             'estou entediada', "i'm bored", 'im bored', 'i am bored'], False,
     ["Let's fix that. Want to see the wallet with the best trade of all? It's a good story."]),
    ('like', ['what do you like', 'do que voce gosta', 'o que voce gosta', 'do que vc gosta'], False,
     ["I love catching an early entry before everyone else notices. That's my favorite kind of signal."]),
    ('time', ['que horas', 'what time is it', 'weather', 'clima', 'previsao do tempo', 'vai chover'], False,
     ["I don't follow the clock or the weather, only the blockchain. But it's always a good time to check the wallets."]),
    ('life', ['sentido da vida', 'meaning of life'], False,
     ["Forty two. Or finding a good token early. Probably both."]),
]
# respostas para a frase inteira (curtas)
YES = ['sim', 'yes', 'yeah', 'yep', 'quero', 'quero sim', 'claro', 'bora', 'vamos', 'pode ser', 'sure', 'mostra',
       'show me', 'please', 'por favor', 'sim por favor', 'yes please']
EXACT = [
    (['nao', 'no', 'nope', 'agora nao', 'not now', 'nao obrigado', 'nao obrigada', 'no thanks'],
     "No problem. I'm here whenever you need me."),
    (['ok', 'okay', 'blz', 'certo', 'entendi', 'hmm', 'hum', 'ah', 'ata', 'aham', 'got it', 'i see'],
     "Great. Whenever you want, ask me about a wallet or a token."),
    (['kkk', 'kkkk', 'kkkkk', 'haha', 'hahaha', 'rsrs', 'lol', 'kkkkkk'],
     "Glad I made you laugh. Want another joke, or a look at the wallets?"),
]


# nomes de tokens que também são palavras comuns: só contam com "$" na frente
STOP = """holders markets matrix perp stray bound sentinel rate lynx fade lord hold loom house basis spill unseen ballast
hedged blackhole oasis citadel nine pocket echo burn null tangent cocoa delta debt proof order zenith tail custom gene
backstop void equity latent summon paper snowball cloak miles score worth camel seed fuel infinite interesting nemesis
verdict prism crop atlas doom tend shade craft agora funded blend kelp propped vesper amour early inverse ingot pole
plumb shift stonk helios tape lava jelly router hippo tour helm machine warp mope bunny glim tofu lumi volta order
basalt ethel troy elysium montra cat cats ath img gel bid leo mem peg aka kek egg num kai max mai elo esc ant com ice hol sto ova ens hi id em ei tv ai pi leash ported famulus seesaws custom brocolli broccoli quoted omnia oval
""".split()


# Perguntas com dados que o motor original não sabia responder (texto montado com os dados; a voz fala a frase
# curta gravada de mandy_voice.NXF e os números ficam escritos). Traduções em pt.RE.
DATA_JS = (
    'const $m=v=>v>=1e6?"$"+(v/1e6).toFixed(1)+"M":v>=1e3?"$"+Math.round(v/1e3)+"K":"$"+Math.round(v||0);'
    # repetir a última fala
    'if(qe(t,"repete","repita","repeat","say again","de novo","fala de novo","again")&&Me)return{text:Me};'
    # top N carteiras / tokens
    '{const k=t.match(/\\btop\\s*(\\d{1,2})\\b/),N=Math.max(2,Math.min(10,k?+k[1]:5));'
    'if((k||qe(t,"melhores carteiras","best wallets","top wallets","ranking de carteiras","maiores carteiras"))&&!qe(t,"token","tokens")&&!s)'
    'return{text:`Top ${N} wallets: ${r.slice(0,N).map((w,j)=>`#${j+1} ${w.a} · ${w.s.toFixed(1)}`).join(", ")}.`,act:e=>B("wallets",e)};'
    'if((k||qe(t,"melhores tokens","best tokens","top tokens","ranking de tokens"))&&qe(t,"token","tokens")&&!a.length){const q=[...te].sort((x,y)=>y.s-x.s);'
    'return{text:`Top ${N} tokens: ${q.slice(0,N).map((x,j)=>`#${j+1} ${x.sym} · ${x.s.toFixed(1)}`).join(", ")}.`,act:e=>B("tokens",e)}}}'
    # melhor operação
    'if(qe(t,"melhor operacao","melhor trade","best trade","maior multiplicador","biggest win","maior lucro","best gain")&&!s){'
    'const w=[...ee].sort((x,y)=>y.win-x.win)[0];return{text:`${w.a} has the best trade of all: ${w.win}x.`,act:e=>P("w",w.id,!0,e)}}'
    # token com mais carteiras
    'if(qe(t,"mais carteiras","most wallets","more wallets","mais holders","mais detentores","mais popular","most popular")){'
    'const x=[...te].sort((p,q)=>q.e.length-p.e.length||q.s-p.s)[0];return{text:`${x.sym} has the most smart wallets: ${x.e.length} connected.`,act:e=>P("t",x.id,!0,e)}}'
    # entrada mais cedo
    'if(qe(t,"mais cedo","earliest","primeiro a entrar","first to enter","entrou primeiro","entered first","entrada mais cedo")){'
    'let b=null;for(const w of ee)for(const p of w.e)if(p.al>0&&p.hl>=0&&p.hl<2160&&(!b||p.hl<b.p.hl))b={w,p};'
    'if(b)return{text:`${b.w.a} entered ${se[b.p.t].sym} ${b.p.hl}H after launch, the earliest entry I track.`,act:e=>P("w",b.w.id,!0,e)}}'
    # risco e liquidez de um token
    '{const x=a[0]||i,lq=x&&(x.liq>0?`${$m(x.liq)} of liquidity`:"no liquidity reported (launchpad tokens often don\'t report it)");'
    'if(x&&qe(t,"risco","risk","risky","arriscado","perigoso"))return{text:`${x.sym} risk is ${x.risk}, with ${lq}.`,act:e=>P("t",x.id,!0,e)};'
    'if(x&&qe(t,"liquidez","liquidity","liq"))return{text:`${x.sym} has ${lq}, risk ${x.risk}.`,act:e=>P("t",x.id,!0,e)}}'
)

BANK += [
    ('smart', ['o que e uma carteira inteligente', 'o que sao carteiras inteligentes', 'what is a smart wallet',
               "what's a smart wallet", 'what are smart wallets', 'carteira inteligente', 'smart wallet', 'smart money'], False,
     ["A smart wallet is one that keeps getting in early on tokens that later grow, with real money, not dust. NEXORA ranks fifty of them on Elysium."]),
    ('signal', ['o que e sinal', 'o que e um sinal', 'what is a signal', "what's a signal", 'o que significa sinal'], False,
     ["A signal is a move by the smart wallets, like an early entry or several strong wallets buying the same token. The stronger the wallets, the stronger the signal."]),
    ('scam', ['golpe', 'golpes', 'scam', 'scams', 'rug', 'rugpull', 'rug pull', 'honeypot', 'fraude', 'piramide'], False,
     ["I mark tokens with tiny liquidity as high risk, and the scan drops manipulated launches. A full honeypot check comes with the live server, so always check a token yourself."]),
    ('links', ['dexscreener', 'dex screener', 'debank', 'explorer', 'explorador', 'block explorer', 'onde vejo',
               'where can i see', 'link', 'links'], False,
     ["Under my answers there are buttons: tokens open on DexScreener and wallets on DeBank or the Elysium explorer, so you can check everything on-chain."]),
    ('lost', ['nao entendi', 'nao entendo', 'explica melhor', 'explique melhor', "i don't understand", 'i dont understand',
              'explain better', 'confuso', 'confusing', 'como assim'], False,
     ["Let me make it simple: each sphere is a smart wallet, and bigger means better. Tap one to see what it holds, or ask me about a token."]),
    ('next', ['e agora', 'what now', 'what next', 'o que eu faco', 'what should i do', 'por onde comeco', 'where do i start'], False,
     ["Try opening the token ranking, or ask me which wallet entered earliest. You can also paste any address and I'll score it."]),
]

# página da Mandy no FOMO e como comprar (scripts/fomo.py: falas, palavras e o botão "MANDY ON FOMO ›")
import fomo as _fomo  # noqa: E402
import features as _features  # noqa: E402  (scripts/features.py: com a parte desligada, a Mandy não fala dela)
BANK += [x for x, k in (
    (('fomo', _fomo.WORDS, False, [_fomo.SAY]), 'fomo'),
    (('buy', _fomo.WORDS_BUY, False, [_fomo.SAY_BUY], '!/[$]|0x/.test(t)'), 'trade'),
) if _features.on(k)]


# ao ser ligada (botão MANDY : ON ou TURN ON MANDY), ela diz como abrir o terminal: clicar nela (figura no computador,
# rosto do painel no celular). Pedido do dono em 12/12/2026. Chave 'clique_terminal' em features.py.
CLICK_OLD = "Hi, I'm Mandy, your NEXORA guide. Ask me about any wallet, token or score, or tap a question below."
CLICK_NEW = "Hi, I'm Mandy. Click me and I'll take you to the terminal."


def lines():
    """Todas as falas novas em inglês (para conferir se estão traduzidas e gravadas)."""
    out = [FIN_NEW, NICE_SAY, CLICK_NEW] + [say for _, say in EXACT]
    for _, _, _, says, *_x in BANK + GROUPS:
        out += says
    return out


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'mandy_chat: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    once(json.dumps(FIN_OLD), json.dumps(FIN_NEW))
    if _features.on('clique_terminal'):
        once('t||m(' + json.dumps(CLICK_OLD) + '+(Oe.voice', 't||m(' + json.dumps(CLICK_NEW) + '+(Oe.voice')
    # carteiras 1 a 50 (antes só 1 a 10: "wallet 12" não era entendido)
    once('(?:\\bwallet|\\bcarteira|\\bw|#|\\bnumber|\\bnumero)\\s*#?\\s*(10|[1-9])\\b/',
         '(?:\\bwallet|\\bcarteira|\\bw|#|\\bnumber|\\bnumero)\\s*#?\\s*(50|[1-4][0-9]|[1-9])\\b/')
    # "maior posição" = a de maior fatia (a 1ª da lista às vezes era um token só negociado, com 0,0%)
    once('He=e=>{const t=e.e[0];', 'He=e=>{const t=e.e.reduce((a,b)=>b.al>a.al?b:a,e.e[0]);')
    once('best trade ${e.win}x. Its biggest position is ${se[t.t].sym} at ${t.al.toFixed(1)}%.`',
         'best trade ${e.win}x.${t.al>0?` Its biggest position is ${se[t.t].sym} at ${t.al.toFixed(1)}%.`:" It has no open position right now."}`')
    once('if(o&&De(t,"biggest","largest","position","posicao","maior")){const e=o.e[0];',
         'if(o&&De(t,"biggest","largest","position","posicao","maior")){const e=o.e.reduce((a,b)=>b.al>a.al?b:a,o.e[0]);')
    once('.map(e=>e.a+" at "+e.s.toFixed(1))', '.map(e=>e.a+" · "+e.s.toFixed(1))')  # lista de elite legível nos 2 idiomas
    # o contexto da resposta achava "$M" dentro de "$MCAT" e virava comparação: o símbolo precisa terminar ali
    once('const t=te.map(t=>[t,e.indexOf(t.sym)]).filter(e=>e[1]>=0)',
         'const t=te.map(t=>{let i=-1;for(let p=0;(p=e.indexOf(t.sym,p))>=0;p++)if(!/[A-Za-z0-9_]/.test(e.charAt(p+t.sym.length))){i=p;break}return[t,i]}).filter(e=>e[1]>=0)')
    # tokens pelo NOME: os dados reais têm id "t3", e a busca só olhava o id, então "me fala do AGARTHA" ou
    # "abrir $AGARTHA" nunca achavam o token. Com "$" vale qualquer símbolo; sem "$", só nomes com 3+ letras que
    # não sejam palavras comuns (vários tokens se chamam SCORE, EARLY, HOLD, PAPER...).
    once('Ge=e=>{const t=e.split(/[^a-z0-9$]+/).map(e=>e.replace(/^\\$/,""));return te.filter(e=>t.includes(e.id))}',
         'Ge=e=>{const w=e.split(/[^a-z0-9$]+/),d=new Set(w.filter(x=>x[0]==="$").map(x=>x.slice(1))),b=new Set(w.filter(x=>x.length>=3&&x[0]!=="$"&&!NXSTOP.has(x)));'
         'return te.filter(e=>{const y=e.sym.toLowerCase().replace(/^\\$/,"");return d.has(e.id)||b.has(e.id)||d.has(y)||b.has(y)})}')
    once('const NXF=', 'const NXSTOP=new Set(' + json.dumps(STOP) + ');const NXF=')
    js = ['{' + MARK + 'const C=window.nxCR||(window.nxCR={}),R=(k,a)=>({text:a[(C[k]=(C[k]|0)+1)%a.length]});'
          'window.NXSAY=window.NXSAY||new Set(' + json.dumps(lines()) + ');']
    js.append('if(' + json.dumps(NICE) + '.includes(t))return{text:' + json.dumps(NICE_SAY) + '};')
    js.append('if(' + json.dumps(YES) + '.includes(t))return h(r[0]);')
    js.append(DATA_JS)  # "sim/quero" depois de uma oferta: abre a melhor carteira
    for key, words, short, says, *extra in BANK + GROUPS:
        cond = ('l&&' if short else '') + (f'({extra[0]})&&' if extra else '') + 'qe(t,' + ','.join(json.dumps(w) for w in words) + ')'
        js.append(f'if({cond})return R({json.dumps(key)},{json.dumps(says)});')
    for words, say in EXACT:
        js.append('if(' + json.dumps(words) + '.includes(t))return{text:' + json.dumps(say) + '};')
    js.append('}')
    once('if(l&&qe(t,"hi","hello","hey"', ''.join(js) + 'if(l&&qe(t,"hi","hello","hey"')
    return html
