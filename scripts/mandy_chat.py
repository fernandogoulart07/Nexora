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
               'fala mais', 'me fala', 'your voice', 'sua voz', 'how do you sound', 'can you hear me',
               'consegue me ouvir', 'me ouve', 'conversa comigo', 'converse comigo', 'vamos conversar', "let's talk",
               'lets talk'], False,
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


def lines():
    """Todas as falas novas em inglês (para conferir se estão traduzidas e gravadas)."""
    out = [FIN_NEW, NICE_SAY]
    for _, _, _, says in GROUPS:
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
    js = ['{' + MARK + 'const C=window.nxCR||(window.nxCR={}),R=(k,a)=>({text:a[(C[k]=(C[k]|0)+1)%a.length]});'
          'window.NXC=window.NXC||new Set(' + json.dumps(lines()) + ');']
    js.append('if(' + json.dumps(NICE) + '.includes(t))return{text:' + json.dumps(NICE_SAY) + '};')
    for key, words, short, says in GROUPS:
        cond = ('l&&' if short else '') + 'qe(t,' + ','.join(json.dumps(w) for w in words) + ')'
        js.append(f'if({cond})return R({json.dumps(key)},{json.dumps(says)});')
    js.append('}')
    once('if(l&&qe(t,"hi","hello","hey"', ''.join(js) + 'if(l&&qe(t,"hi","hello","hey"')
    return html
