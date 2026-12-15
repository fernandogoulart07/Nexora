"""Sigilo da metodologia da NEXORA em tudo o que a Mandy diz (13/12/2026, pedido do ROADMAP, seção 5).

Regra do dono: "O método de pontuação e ordenação de carteiras e tokens é segredo do Nexora." Nenhuma fala da Mandy
(página, terminal, mapa do terminal, IA, sugestões, legendas, traduções e vozes) ensina, promete ou dá pista do
cálculo: pesos, componentes, variáveis, cortes, critérios de seleção, regra de ordenação ou motivo interno de uma nota.
A conversa só diz ONDE olhar e COMO usar a tela.

- Qualquer pedido sobre o método (direto, indireto, em inglês ou português, disfarçado de comparação ou pedindo uma
  "pista") recebe a fala fixa SECRET (a mesma do Roadmap, `roadmap_lines.SECRET`), antes de qualquer outra resposta
  local, antes da IA e antes da voz. Depois dela vêm botões para abrir uma carteira e o mapa.
- "Onde vejo a nota?" continua tendo ajuda de navegação (WHERE).
- Saem das respostas locais as frases que explicavam a nota (pesos, "qualidade vale mais que quantidade", "sinal
  ponderado"...) e as sugestões viram "Where do I see the score?" / "Latest signal".
- Painéis do terminal: o "modelo de score" com os pesos vira um painel de sigilo, o painel dos tokens perde
  "QUALITY OF WALLETS, NOT COUNT", o glossário perde "maior peso" e o scan simulado deixa de listar componentes.
- IA (/api/mandy): resposta que fale do método vira SECRET (aqui no site e também no servidor, api/mandy.js);
  a ação show_methodology só mostra o texto (não leva mais à seção com os pesos).

Fica FORA da conversa da Mandy e por isso não é mexido aqui (relatado ao dono): a seção SCORING METHODOLOGY da página,
a explicação do token ("sinal ponderado"), a legenda "SIZE = WEIGHTED SCORE", as colunas WEIGHT e a descrição da página.

Aplicado pelo build_site.py sempre (não é chave: a regra é obrigatória), depois dos módulos da Mandy e antes do i18n.
As frases novas têm tradução no scripts/i18n/pt.py e voz gravada (`mandy_tts.py en|pt`).
"""
import json

import roadmap_lines

MARK = '/*nx-secret*/'
SECRET = roadmap_lines.SECRET['en']
WHERE = ("Every score is on screen: on each sphere, in the ranking tables under the map and at the top of each "
         "profile. Tap a sphere to open a profile.")
# frases do banco (mandy_chat.py) reaproveitadas aqui, para não gravar a mesma ideia duas vezes
RISK = ("Risk is a label on each profile. High risk doesn't mean bad, it just means it can swing hard. "
        "Open a token to see its risk next to its liquidity.")
SMART = ("Smart wallets are the ones NEXORA highlights on the map, one sphere each. Open any sphere to see its "
         "profile, positions and trades.")
CHECK = ("Start with the token's profile: liquidity and risk are there, and the wallet table shows who's in. "
         "Then check the chart on DexScreener.")
TOKEN = "Here's this token. The scores and the wallets behind it are on the screen."  # já gravada (NXF.t)
NEXORA = ("NEXORA reads the on-chain network. Smart wallets are spheres, tokens are double rings, "
          "and the lines show where conviction flows.")
HI = "Hi! Ask me about a wallet, a token, or where to find a score."
HELP = ("Ask me about a token, a wallet like wallet 3 or where to find a score, or paste a token CA or wallet address "
        "and I'll score it. I can open any view for you.")
CHIP_WHERE = "Where do I see the score?"
CHIP_CHECK = "What can I check on a token?"


def lines():
    """Falas novas em inglês (o pt.py traduz; o mandy_tts.py grava)."""
    return [SECRET, WHERE, NEXORA, HI, HELP, CHECK]


# Intenção (pergunta já normalizada pelo Fe do site: minúsculas, sem acento, sem pontuação).
# 1 = pedido de método → SECRET; 2 = onde ver a nota → WHERE; 0 = segue o motor normal.
JS = MARK + r'''self.nxSecQ=function(t){t=" "+t+" ";const S=/\b(score|scores|nota|notas|pontua\w*|ranking|rankings|rank|ranks|ranked|posicao|position|classifica\w*|ordem|orden\w*|order|ordered|sorted|lugar|primeir[oa]|first|top|ultim[oa]|last|lider\w*|lead\w*|elite|wallets?|carteiras?|tokens?)\b/;
if(/\b(formula|formulas|weigh|weighs|weight|weights|weighted|weighting|peso|pesos|pesa|pesam|pondera\w*|metodolog\w*|methodolog\w*|criteri\w*|algoritm\w*|algorithm\w*|cutoff|cutoffs|threshold\w*|limiar\w*|corte|variave\w*|variables?|componentes?|components?|fatores|factors|reverse engineer\w*|engenharia reversa|deduz\w*|deduc\w*|deduce\w*|infer\w*|adivinh\w*|guess the)\b/.test(t))return 1;
if(/\b(onde|where|qual tela|which screen|como (eu )?(vejo|acho|encontro)|how (do|can) i (see|find)|aparece|shows? up)\b/.test(t)&&/\b(score|scores|nota|notas|pontuacao|ranking)\b/.test(t)&&!/\b(calcul\w*|comput\w*|defin\w*|decid\w*|determin\w*|por que|porque|pq|why|how is|how are|como e|como sao)\b/.test(t))return 2;
if(/\b(calcul\w*|comput\w*|determin\w*|decid\w*|defin\w*|make|makes|making|faz|fazem|escolh\w*|selecion\w*|select\w*|choose|chosen|picked|built|build|made|feit[oa]|funciona\w*|works?|ordenad\w*|ordena\w*|classific\w*|sorted|ranked|qualif\w*|entra(m)? na lista|make the list|makes the list|get on the list)\b/.test(t)&&S.test(t)&&/\b(how|como|what|o que|qual|quais|which|why|por que|porque|pq|who|quem)\b/.test(t))return 1;
if(/\b(why|por que|porque|pq|how come|motivo|razao|reason)\b/.test(t)&&/\b(first|top|last|higher|lower|above|below|ahead|behind|better|worse|ranked|ranks|rank|leads|lead|beat|beats|outrank\w*|vence\w*|ganha\w*|supera\w*|bullish|bearish|accumulating|distributing|em alta|em baixa|primeir[oa]|ultim[oa]|topo|frente|acima|abaixo|melhor|pior|nota|notas|score|scores|lider\w*|ficou|esta em|ta em|na frente|atras)\b/.test(t))return 1;
if(/\b(hint|hints|clue|clues|tip|tips|pista|pistas|dica|dicas|segredo|secret|truque|trick)\b/.test(t)&&S.test(t))return 1;
if(/\b(what|o que|quais|which)\b/.test(t)&&/\b(matters|counts|conta|contam|importa|importam|influencia\w*|influence\w*|affect\w*|afeta\w*|aumenta\w*|increase\w*|raise\w*|sobe|subir|melhora\w*|improve\w*|boost\w*)\b/.test(t)&&S.test(t))return 1;
if(/\b(two|dois|duas|several|varios|varias)\s+(scores|notas)\b/.test(t))return 1;return 0};
self.nxSecBad=function(x){x=" "+String(x||"").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"")+" ";return/(weigh|weight|pondera|formula|criteri|cutoff|cut-off|threshold|limiar|nota de corte|ponto de corte|algorithm|algoritm|methodolog|metodolog|component|variable|variave)/.test(x)||/\d+\s*(%|percent|por cento)/.test(x)&&/(score|nota|pontua|rank|classific)/.test(x)||/(score|nota|pontua|rank|classific|ordena|ordem)[^.]{0,60}(because|porque|due to|devido|based on|baseado|baseada|depends on|depende|favor|reward|premia|penaliz|penalt|bonus|counts|conta mais|matters|pesa|calculated|calculad|computed|quality|qualidade)/.test(x)||/(because|porque|since|ja que|due to|devido)[^.]{0,60}(score|nota|pontua|rank|classific)/.test(x)};
self.nxSecAI=function(s){if(s&&nxSecBad(s.say))s.say=''' + json.dumps(SECRET) + r''',s.action="none",s.target="",s.pose="finger_up",s.lang="en"};'''


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new, n=1):
        nonlocal html
        c = html.count(old)
        if c != n:
            raise SystemExit(f'mandy_secret: esperava {n} ocorrência(s), achei {c}: {old[:80]}')
        html = html.replace(old, new)

    def opt(old, new):  # trecho que só existe com alguma chave ligada
        nonlocal html
        if html.count(old) == 1:
            html = html.replace(old, new)

    S, W = json.dumps(SECRET), json.dumps(WHERE)
    # funções globais (antes do motor local da Mandy)
    once('function L(e){Oe.lang="en";', JS + 'function L(e){Oe.lang="en";')
    # 1) a pergunta passa primeiro pelo filtro de sigilo
    once('h=e=>({text:He(e),act:t=>P("w",e.id,!0,t)});',
         'h=e=>({text:He(e),act:t=>P("w",e.id,!0,t)});{const q=nxSecQ(t);if(q)return q>1?{text:' + W
         + ',act:e=>{m(e),dt(ut.view)&&k("RANK")}}:{text:' + S + '}}')
    # 2) textos do método no motor original
    once('Ue="The Nexora Score weighs risk-adjusted performance 30%, entry timing 20%, consistency 15%, estimated PnL 15%, '
         'risk control 10% and market influence 10%.",Ve="The Token Intelligence Score weighs wallet quality 35%, number of '
         'qualified wallets 20%, net accumulation 20%, entry synchronization 15% and risk and liquidity 10%."',
         'Ue=' + S + ',Ve=' + S)
    once('return{text:c||!d&&("tokens"===n||"token"===n)?Ve:Ue,act:e=>{m(e),dt(n)&&k("SCORING METHODOLOGY")}}',
         'return De(t,"weight","peso","methodolog","metodolog","criteri","calcul","formula","como e feito","built")?{text:'
         + S + '}:{text:' + W + ',act:e=>{m(e),dt(n)&&k("RANK")}}')
    once('return{text:"$FUSE has as many connected wallets as $NXR, seven, but they carry little weight and weak history. '
         'Wallet count never sets the rank on its own, so it ranks last at 71.8."}', 'return{text:' + S + '}')
    once('has ${t.elite}. Quality of wallets drives the gap, not their count.`', 'has ${t.elite}.`')
    once('+("fuse"===e.id?" Count alone does not make a signal.":"")', '')
    once('return"fuse"===t.id?"Seven wallets, little proven history. Count alone does not make a signal.":`${["Zero","One",'
         '"Two","Three","Four","Five"][t.elite]} elite wallet${1===t.elite?"":"s"} now control${1===t.elite?"s":""} most of '
         'this weighted signal.`}', 'return' + json.dumps(TOKEN) + '}')
    once('"Here are the tokens, ranked by weighted smart-wallet conviction."', '"Here are the tokens."')
    once('`${ae[e.w].a} leads ${i.sym} with ${e.tw.toFixed(1)}% of the weighted signal.`',
         '`${ae[e.w].a} is first on ${i.sym}\'s wallet list.`')
    once('return{text:We(i)+` The top three wallets hold ${e.toFixed(1)}% of the weighted signal.`}', 'return{text:We(i)}')
    once('{text:"Risk lives inside both scores: risk control is 10% of the wallet score, risk and liquidity 10% of the token '
         'score."}', '{text:' + json.dumps(RISK) + '}')
    once(json.dumps(NEXORA[:-1] + '. Quality of wallets beats their count.'), json.dumps(NEXORA))
    once('"Hi! Ask me about a wallet, a token, or how the scores work."', json.dumps(HI))
    once('"Ask me about a token, a wallet like wallet 3 or how the scores work, or paste a token CA or wallet address and '
         'I\'ll score it. I can open any view for you."', json.dumps(HELP))
    once('Quality of wallets|not their count/', 'Quality of wallets|not their count|stays internal/')
    # 3) terminal: glossário, checklist, painéis e registros
    once('say:"A smart wallet has a proven record: early entries, consistent wins and controlled risk. I score each one from '
         '0 to 100."', 'say:' + json.dumps(SMART))
    once('["BUILT FROM","6 SIGNALS"],["TOP WEIGHT","RISK-ADJ. PERFORMANCE 30%"]',
         '["WHERE","EACH SPHERE"],["OPEN","TAP TO SEE THE PROFILE"]')
    once('|\\bchecklist\\b/i,say:"Liquidity first, then holder spread, then who else is in. If elite wallets cluster, I flag it."',
         '|\\bchecklist\\b|\\bcheck on a token\\b/i,say:' + json.dumps(CHECK))
    once('kr:"SMART WALLETS",h:"BEFORE THEY BUY",hs:1,sub:"WHAT I CHECK, IN ORDER",rows:[["1 · LIQUIDITY","REAL, NOT THIN"],'
         '["2 · TOP 10 HOLDERS","SPREAD OUT"],["3 · DEV WALLET","NOT DUMPING"],["4 · ELITE CLUSTER","2+ WALLETS",{c:"mt-g"}],'
         '["5 · ENTRY","AFTER THE TAX WINDOW"]]',
         'kr:"TOKEN",h:"YOUR CHECKLIST",hs:1,sub:"WHERE TO LOOK ON NEXORA",rows:[["1 · LIQUIDITY","TOKEN PROFILE"],'
         '["2 · RISK","TOKEN PROFILE"],["3 · WALLETS","WALLET TABLE"],["4 · CONTRACT","COPY CA"],'
         '["5 · CHART","DEXSCREENER ↗",{c:"mt-g"}]]')
    once('"What do smart wallets check?"', json.dumps(CHIP_CHECK))
    once('case"method":{const t=e.w,s=t?le:ce,n=t?oe:re,a=t?.3:.35;return ct("// SCORING MODEL",t?"WALLET":"TOKEN")+lt(t?'
         '"NEXORA SCORE":"TOKEN SCORE",1)+mt(s.length+" WEIGHTED COMPONENTS · 100%")+s.map((e,t)=>rt(e.toUpperCase(),'
         'Math.round(100*n[t])+"%",{n:100*n[t],d:0,s:"%",b:n[t]/a*100})).join("")}',
         'case"method":return ct("// METHODOLOGY","INTERNAL")+lt("NEXORA",1)+mt("KEPT INTERNAL")+rt("WHERE TO SEE A SCORE",'
         '"EACH PROFILE")+rt("WALLETS","TAP A SPHERE")+rt("TOKENS","SECOND TAB")+rt("COMPARE","DETAIL SCREENS",{c:"mt-g"});')
    once('+dt("TOP WALLETS BY WEIGHT")+t.e.slice(0,3)', '+dt("LEADING WALLETS")+t.e.slice(0,3)')
    once('ct("// TOKEN RANK","WEIGHTED")+lt("CONVICTION",1)+mt("QUALITY OF WALLETS, NOT COUNT")',
         'ct("// TOKEN RANK","TOP")+lt("RANKING",1)+mt("TAP A TOKEN TO OPEN IT")')
    once('case"method":return`<b>match</b> MODEL ${e.w?"nexora_score":"token_score"} · weights:${e.w?6:5}`;',
         'case"method":return"<b>match</b> POLICY methodology_internal";')
    once('+dt("SCORE COMPONENTS")+ft.map((e,s)=>rt(e,t.comp[s],{n:t.comp[s],d:0,b:t.comp[s],sm:1})).join("")', '')
    once('+dt("SCORE COMPONENTS")+pt.map((e,s)=>rt(e,t.comp[s],{n:t.comp[s],d:0,b:t.comp[s],sm:1})).join("")', '')
    once('<b>score.model</b> ${"t"===s?"token_v1 · 5":"nexora_v1 · 6"} components`',
         '<b>score.model</b> ${"t"===s?"token_v1":"nexora_v1"} · internal`')
    once('if(/Token Intelligence Score weighs/i.test(e))return{k:"method",w:0};if(/Nexora Score weighs/i.test(e))return{k:"method",w:1};',
         'if(/methodology stays internal/i.test(e))return{k:"method"};')
    once('case"method":return 2;', 'case"method":return 16;')  # pose: "cuidado"
    # 4) sugestões (terminal e página)
    once('"method"===e.k?e.w?["Token score weights","Best wallet?","Is this real data?"]:["How is the wallet score built?",'
         '"Top token?","Why is "+te[te.length-1].sym+" last?"]', '"method"===e.k?[' + json.dumps(CHIP_WHERE) + ',"Best wallet?","Bubble map"]')
    once('"cmp"===e.k?["Open "+e.a.sym,"Open "+e.b.sym,"Token score weights"]',
         '"cmp"===e.k?["Open "+e.a.sym,"Open "+e.b.sym,' + json.dumps(CHIP_WHERE) + ']')
    once('"xtoken"===e.k?["Token score weights",', '"xtoken"===e.k?[' + json.dumps(CHIP_WHERE) + ',')
    once('"xwallet"===e.k?["How is the wallet score built?",', '"xwallet"===e.k?[' + json.dumps(CHIP_WHERE) + ',')
    once('"Why is "+te[te.length-1].sym+" last?","Token score weights"', '"Latest signal",' + json.dumps(CHIP_WHERE))
    once('"How is the score built?"', json.dumps(CHIP_WHERE), 2)
    # 5) botões depois da fala de sigilo: abrir a melhor carteira (na retrospectiva, uma com compras para mostrar) e o mapa
    opt('switch(n&&n.k){case"fomo":', 'switch(n&&n.k){case"method":{const w=[...ee].filter(x=>!Array.isArray(x.evidence)||x.evidence.length).sort((a,b)=>b.s-a.s)[0]||ee[0];'
        'w&&A.push({k:"w",id:w.id,l:"OPEN "+w.a+" ›"});A.push({k:"o",id:"",l:"BUBBLE MAP ›"});break}case"fomo":')
    # 6) IA: resposta sobre o método vira a fala fixa; show_methodology não leva mais à seção com os pesos
    once('if(S(!1),!Oe.on)return;!function(e){', 'if(S(!1),!Oe.on)return;nxSecAI(s);!function(e){')
    once('case"show_methodology":return dt(ut.view)?m(t):B("wallets",t),k("SCORING METHODOLOGY");',
         'case"show_methodology":return m(t);')
    for bad in ('Nexora Score weighs', 'Intelligence Score weighs', 'Quality of wallets drives', 'Quality of wallets beats',
                'Count alone does not',
                'weighted smart-wallet conviction', '% of the weighted signal', 'Risk lives inside',
                'how the scores work', 'proven record', 'Liquidity first', 'TOP WEIGHT', 'WEIGHTED COMPONENTS',
                'Token score weights', 'How is the wallet score built', 'How is the score built', 'score.model</b> ${"t"===s?"token_v1 · 5"'):
        if bad in html:
            i = html.find(bad)
            raise SystemExit(f'mandy_secret: ainda há "{bad}" numa fala da Mandy: …{html[max(0, i - 80):i + 40]}…')
    return html
