"""Legenda em português presa à fala em inglês: cada frase começa na palavra em inglês correspondente.
Grava inputs_pt.js (legenda queimada na versão PT do vídeo) e NEXORA-Sinal-001-VELOUR.pt.srt."""
import json, re
from pathlib import Path
D = Path(__file__).parent
TL = json.load(open(D / 'timeline.json'))

# (primeiras palavras da fala em inglês, texto em português)
CUES = {
  's1': [("Mandy", "A Mandy acaba de encontrar o primeiro sinal."),
         ("After", "Depois que o sistema da NEXORA foi atualizado e melhorado,"),
         ("with help", "com a ajuda e o feedback da comunidade,"),
         ("one token", "um token subiu para o primeiro lugar.")],
  's2': [("Velour", "Velour."),
         ("Ticker", "Ticker VELOUR, lançado na Pons, na Robinhood Chain."),
         ("The first", "O primeiro token a ficar em primeiro lugar desde a atualização,"),
         ("and that's", "e é isso que o torna interessante.")],
  's3': [("Twenty-eight", "28 das carteiras que a NEXORA acompanha compraram,"),
         ("twenty-one", "21 nos primeiros 5 minutos."),
         ("Most", "A maioria já realizou lucro, uma delas com 5,6 vezes."),
         ("Right now", "Agora, 126 carteiras seguram o token.")],
  's4': [("Now", "Agora, a queima."),
         ("Fifty-five", "55,9 milhões de VELOUR estão no endereço de queima, 0x000…dEaD."),
         ("Five point", "5,6% do supply, fora de circulação para sempre."),
         ("The developer", "O dev comprou esses tokens no lançamento"),
         ("and burned", "e queimou todos cerca de 2 minutos depois."),
         ("The dev", "O dev nunca vendeu.")],
  's5': [("How", "Como funciona?"),
         ("Velour is", "O Velour é um marketplace de IA sem censura na Robinhood Chain:"),
         ("a browser", "chat no navegador, uma API, um servidor MCP para agentes"),
         ("and a tool", "e uma ferramenta para rodar modelos no seu próprio Mac."),
         ("Holders", "Quem segura o token resgata crédito de IA todo dia,"),
         ("with no", "sem staking e sem trava,"),
         ("paid", "pago com metade da receita da plataforma"),
         ("plus", "mais 10% das taxas do criador.")],
  's6': [("One", "1 bilhão de supply fixo, todo lançado na pool."),
         ("No presale", "Sem pré-venda, sem tokens para o time."),
         ("About", "Cerca de 11 mil dólares de liquidez,"),
         ("at a", "com valor de mercado perto de 17 mil.")],
  's7': [("The short", "A tese curta:"),
         ("a real", "um produto de verdade, utilidade real para quem segura,"),
         ("a fair", "um lançamento justo e um dev que queimou a própria parte."),
         ("The risks", "Os riscos são igualmente reais:"),
         ("it's tiny", "é muito pequeno, a liquidez é baixa e as primeiras carteiras já venderam."),
         ("It can", "Pode ir a zero.")],
  's8': [("So", "Então, deixando claro:"),
         ("this is", "isto não é recomendação de compra."),
         ("Not", "Não é conselho financeiro."),
         ("Do", "Faça sua própria pesquisa."),
         ("The real", "O objetivo de verdade é testar o sistema."),
         ("We'll", "Vamos operar esses sinais com o nosso próprio dinheiro, gerado por taxas,"),
         ("and feel", "e sentir cada ganho e cada perda."),
         ("Profits", "Os lucros vão para a recompra do nosso próprio token, o NEXORA,"),
         ("which", "que no futuro pode servir para trancar e para prêmios da comunidade.")],
  's9': [("NEXORA", "NEXORA."), ("Signal", "Sinal número um:"), ("Velour", "Velour.")],
}

norm = lambda w: re.sub(r'[^\w\'-]', '', w).lower()
caps = []
for s in TL['scenes']:
    words, pos, idx = s['words'], 0, []
    for snip, pt in CUES[s['id']]:
        toks = [norm(x) for x in snip.split()]
        while pos < len(words) and [norm(w['w']) for w in words[pos:pos + len(toks)]] != toks: pos += 1
        assert pos < len(words), (s['id'], snip)
        idx.append(pos); pos += 1
    for k, (snip, pt) in enumerate(CUES[s['id']]):
        a, z = idx[k], (idx[k + 1] if k + 1 < len(idx) else len(words))
        ws = pt.split(); n = sum(len(w) + 1 for w in ws); t0, t1 = words[a]['a'], words[z - 1]['b']
        out, c = [], 0
        for w in ws:  # cada palavra acende na proporção do texto dentro da frase falada
            wa = t0 + (t1 - t0) * c / n; c += len(w) + 1
            out.append({'w': w, 'a': round(wa, 3), 'b': round(t0 + (t1 - t0) * c / n, 3)})
        caps.append({'words': out, 'a': round(t0, 3), 'b': round(t1, 3)})

(D / 'inputs_pt.js').write_text('window.CAP_PT=' + json.dumps(caps, ensure_ascii=False) + ';\n')
ts = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
rows = []
for i, c in enumerate(caps):
    nx = caps[i + 1]['a'] if i + 1 < len(caps) else None
    end = c['b'] + .45 if nx is None or nx - c['b'] >= 1.2 else nx - .02
    rows.append(f"{i + 1}\n{ts(c['a'])} --> {ts(end)}\n{' '.join(w['w'] for w in c['words'])}\n")
(D / 'NEXORA-Sinal-001-VELOUR.pt.srt').write_text('\n'.join(rows))
print(len(caps), 'legendas; a maior tem', max(len(' '.join(w['w'] for w in c['words'])) for c in caps), 'caracteres')
