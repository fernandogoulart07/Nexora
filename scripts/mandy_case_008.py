"""MANDY FILES, case 008 (24/12/2026, key 'caso_008'): the film "Four Signatures" and the whole file of it, chapter by chapter.
Owner: "deixe o caso da o1 dentro do mandy files em destaque"; "esse video servira para divulgar".

What the page shows is here (every text in English and Portuguese) and in data/nexora_case_008.json (the 28 withdrawals with their
signatures, the sales hour by hour, the three coins). The build turns both into assets/mf8/case.<hash>.json, downloaded only when the
case opens; the film (assets/mf8/film.*) is downloaded only when somebody presses play. Page: mandy_files_film.js.

Rules of this case, do not loosen them when editing:
- an address is not a person: nothing here says that somebody by name signed, sold or holds a key;
- what other people said carries their @ and the link; what we read on the chain is marked ('chain');
- Coinbase, Base and their people: only their public posts, with the date. We ask, we do not accuse;
- what we do not know and what speaks in o1's favor stay on the page. The case is OPEN, never CLOSED."""
import glob
import hashlib
import json
import re
from pathlib import Path

import paths

ROOT = Path(__file__).resolve().parents[1]
X, BASE, HOOD = 'https://x.com/', 'https://basescan.org/', 'https://robinhoodchain.blockscout.com/'
DOCS = 'https://docs.o1.exchange/token/'
ID, DAY = '008', '2026-12-24'
NAME = ('Four Signatures', 'Quatro Assinaturas')
TITLE = ('The o1 case', 'O caso o1')
HOOK = ('98 million $O tokens left three vaults. Every door needed four signatures.', '98 milhões de tokens $O saíram de três cofres. Cada porta exigia quatro assinaturas.')
LEAD = [
    ('On December 22, at 5:25 AM UTC, @stambouli_o1, founder of @o1_exchange, writes: “at this point, there\'re only the true believers.”',
     'Em 22 de dezembro, às 5h25 (UTC), @stambouli_o1, fundador da @o1_exchange, escreve: “at this point, there\'re only the true believers”. Em português: “a esta altura, só restam os que acreditam de verdade”.', X + 'stambouli_o1/status/2135245230722982074'),
    ('Five hours earlier, seven withdrawals had taken **28.8 million $O** out of one of the project\'s vaults, in 3 minutes and 5 seconds. In the hour before and the hour after that post, wallets fed by the vaults sold $O **3,704 times**.',
     'Cinco horas antes, sete retiradas tinham tirado **28,8 milhões de $O** de um dos cofres do projeto, em 3 minutos e 5 segundos. Na hora antes e na hora depois desse post, carteiras abastecidas pelos cofres venderam $O **3.704 vezes**.', None),
]
STATS = [
    (('97.99M', '97,99 mi'), ('$O taken out of the three vaults', 'de $O retirados dos três cofres')),
    (('28 × 4', '28 × 4'), ('withdrawals, four signatures each', 'retiradas, quatro assinaturas em cada')),
    (('134,353', '134.353'), ('sales by the 20 wallets they fed, on Base', 'vendas das 20 carteiras abastecidas, na Base')),
    (('−87%', '−87%'), ('$O in six days, Dec 17 to 23', '$O em seis dias, de 17 a 23/dez')),
]
# the film: chapter = [second it starts, name, chapter of the file it belongs to]
FILM = [
    (0, ('True believers', 'Os que acreditam'), None), (16, ('One detective', 'O detetive'), 'warn'), (36, ('The sleepers', 'As adormecidas'), 'sleep'),
    (56, ('The applause', 'Os aplausos'), 'stage'), (80, ('They wake up', 'Elas acordam'), 'coins'), (104, ('Who paid the gas', 'Quem pagou a taxa'), 'gas'),
    (124, ('The vaults', 'Os cofres'), 'vaults'), (144, ('The machine', 'A máquina'), 'machine'), (168, ('Four signatures', 'Quatro assinaturas'), 'keys'),
    (180, ('The questions', 'As perguntas'), 'ask'),
]
# the file: each line = (date, kind, English, Portuguese, links). kind: chain = read by us on the blockchain; said = public post; doc
C, S, D = 'chain', 'said', 'doc'
FILE = [
    dict(id='before', t=56, name=('Before the warning', 'Antes do alerta'), ev=[
        (('Aug 2025', 'ago/2025'), D, 'o1 raises its seed round, co-led by Coinbase Ventures.', 'A o1 capta sua rodada inicial, com a Coinbase Ventures entre os líderes.', ['https://www.rootdata.com/news/340960']),
        (('Sep 18, 2025', '18/set/2025'), S, '@buildonbase puts Jerry Pan, o1\'s founder, in an official Base workshop.', '@buildonbase leva Jerry Pan, fundador da o1, a um workshop oficial da Base.', [X + 'buildonbase/status/1968775196984127978']),
        (('Feb 12, 2026', '12/fev/2026'), S, '@buildonbase names o1 among its “key partners”.', '@buildonbase põe a o1 entre os seus “parceiros-chave”.', [X + 'buildonbase/status/2022065512348614690']),
        (('Jun 2', '2/jun'), D, 'o1 publishes the rules of $O. About its Treasury, 16% of the supply: “Only used for long-term development of the platform and does not benefit insiders.” Team and investors are locked for a year.',
         'A o1 publica as regras do $O. Sobre o caixa do projeto (Treasury), 16% da oferta: “Usado apenas para o desenvolvimento de longo prazo da plataforma e não beneficia pessoas de dentro.” Time e investidores ficam travados por um ano.', [DOCS + 'disclosure']),
        (('Jun 16', '16/jun'), S, '@CoinbaseMarkets announces support for $O. The token goes live the next day.', '@CoinbaseMarkets anuncia suporte ao $O. O token estreia no dia seguinte.', [X + 'CoinbaseMarkets/status/2066914819286900973']),
    ]),
    dict(id='warn', t=16, name=('One detective', 'O detetive'), ev=[
        (('Jun 24', '24/jun'), S, '@votesa takes the airdrop apart on-chain and posts it in public: “95% of the tokens claimed so far went to wallets that had never made a single transaction, and almost none of it has moved since.”',
         '@votesa desmonta o airdrop na blockchain e publica: “95% dos tokens retirados até agora foram para carteiras que nunca tinham feito uma única transação, e quase nada se moveu desde então.”', [X + 'votesa/status/2069856283428081802']),
        (('Jul 16', '16/jul'), S, '@stambouli_o1 thanks the Base team by name, @jessepollak and @Nibel_eth included.', '@stambouli_o1 agradece ao time da Base pelo nome, incluindo @jessepollak e @Nibel_eth.', [X + 'stambouli_o1/status/2077825794814931101']),
        (('Jul 17', '17/jul'), S, '@votesa says o1\'s core developer had promised a full report on those findings. No report. Instead, a screenshot: blocked by @o1_exchange and by @stambouli_o1. “apparently the report concluded that blocking me was cheaper.”',
         '@votesa conta que o principal desenvolvedor da o1 tinha prometido um relatório completo sobre os achados. O relatório não veio. No lugar dele, uma captura de tela: bloqueio de @o1_exchange e de @stambouli_o1. “pelo visto, o relatório concluiu que me bloquear saía mais barato.”', [X + 'votesa/status/2078074808483369166']),
        (('Aug 18', '18/ago'), S, 'o1 removes vesting and allocations from its launchpad. @stambouli_o1 cites user concerns about them being “heavily misused for rugs and scams”.',
         'A o1 tira do seu launchpad a trava e a reserva de tokens. @stambouli_o1 cita a preocupação dos usuários de que elas estavam sendo “muito usadas para rugs e golpes”.', [X + 'stambouli_o1/status/2089576920908234799']),
    ]),
    dict(id='sleep', t=36, name=('The sleepers', 'As adormecidas'), ev=[
        (('Jun 26', '26/jun'), C, 'We found **10,657** of those airdrop wallets. That day they held 26,233,111 $O.', 'Encontramos **10.657** dessas carteiras do airdrop. Nesse dia elas tinham 26.233.111 $O.', []),
        (('Oct 25', '25/out'), C, 'Four months later every balance was the same. Not one token had moved.', 'Quatro meses depois, todos os saldos eram os mesmos. Nenhum token tinha saído do lugar.', []),
    ], end=('What were they waiting for?', 'O que elas estavam esperando?')),
    dict(id='stage', t=60, name=('The applause', 'Os aplausos'), intro=('After the June 24 warning, we counted **12 public posts** from Base, @jessepollak and @Nibel_eth giving o1 or its founder a stage.', 'Depois do alerta de 24 de junho, contamos **12 posts públicos** da Base, de @jessepollak e de @Nibel_eth dando palco à o1 ou ao fundador dela.'), ev=[
        (('Aug 8', '8/ago'), S, '@base: “its largest launchpad”', '@base: “seu maior launchpad”', [X + 'base/status/2086000799902015520']),
        (('Aug 22', '22/ago'), S, '@base: “$200 million in total trading volume”', '@base: “US$ 200 milhões em volume total negociado”', [X + 'base/status/2091078873521750227']),
        (('Aug 27', '27/ago'), S, '@jessepollak, quoting Jerry Pan: “I\'m bullish on experimentation with pairing”', '@jessepollak, citando Jerry Pan: “Estou otimista com os experimentos de pareamento”', [X + 'jessepollak/status/2093014677861331308']),
        (('Sep 3', '3/set'), S, '@base: o1 in the “25 things” of the month', '@base: a o1 na lista das “25 coisas” do mês', [X + 'base/status/2095480324616593599']),
        (('Sep 16', '16/set'), S, '@buildonbase: first Builder Roundtable, with o1', '@buildonbase: primeira Builder Roundtable, com a o1', [X + 'buildonbase/status/2100291096114782389']),
        (('Sep 30', '30/set'), S, '@Nibel_eth: “@baseapac cooking with @stambouli_o1 and @juliezize”', '@Nibel_eth: “@baseapac mandando ver com @stambouli_o1 e @juliezize”', [X + 'Nibel_eth/status/2105275166360211686']),
        (('Oct 6', '6/out'), S, '@base: o1 in the monthly list again', '@base: a o1 de novo na lista do mês', [X + 'base/status/2107418741524815878']),
        (('Oct 21', '21/out'), S, '@jessepollak, replying to Jerry Pan: “true”', '@jessepollak, respondendo a Jerry Pan: “verdade”', [X + 'jessepollak/status/2112940959273243088']),
        (('Nov 20', '20/nov'), S, '@buildonbase: Base Builder Show with Jerry Pan, two posts', '@buildonbase: Base Builder Show com Jerry Pan, dois posts', [X + 'buildonbase/status/2123757931195928850', X + 'buildonbase/status/2123812542195605736']),
        (('Nov 20', '20/nov'), S, '@Nibel_eth: “I asked @stambouli_o1 what makes @o1_exchange unique?”', '@Nibel_eth: “Perguntei a @stambouli_o1 o que torna a @o1_exchange única?”', [X + 'Nibel_eth/status/2123812815685460143']),
        (('Dec 11', '11/dez'), S, '@buildonbase: Roundtable with o1 and Jerry Pan', '@buildonbase: Roundtable com a o1 e Jerry Pan', [X + 'buildonbase/status/2131312655667482889']),
    ], more=[
        (('Aug 24', '24/ago'), S, '@CoinbaseMarkets announces trading for $BASECAT, a token born on o1\'s launchpad.', '@CoinbaseMarkets anuncia a negociação do $BASECAT, um token nascido no launchpad da o1.', [X + 'CoinbaseMarkets/status/2091917535335563606', 'https://iq.wiki/wiki/basecat/milestones']),
        (('Nov 5', '5/nov'), S, '@0xDeployer, of Bankr, says in public that “95% of the o1 airdrop routed to team wallets”. The accusation is @0xDeployer\'s, and it credits @votesa\'s receipts.',
         '@0xDeployer, da Bankr, diz em público que “95% do airdrop da o1 foi parar em carteiras do time”. A acusação é de @0xDeployer e dá o crédito às provas de @votesa.', [X + '0xDeployer/status/2118239501462163627']),
    ]),
    dict(id='coins', t=80, board='coins', name=('They wake up', 'Elas acordam'), intro=('Three coins are born on o1\'s own launchpad, on Robinhood Chain. They trade against wstO, which is $O wrapped. A small group buys first. Then the sleeping airdrop walks in.',
         'Três moedas nascem no launchpad da própria o1, na Robinhood Chain. Elas são negociadas contra wstO, que é o $O embrulhado. Um grupo pequeno compra primeiro. Depois entra o airdrop adormecido.'), ev=[
        (('Dec 21', '21/dez'), C, 'TRIANGLE: 14 of the 31 early wallets buy in the same second. Then **8,736** airdrop wallets make 17,317 buys and zero sales.', 'TRIANGLE: 14 das 31 carteiras do começo compram no mesmo segundo. Depois, **8.736** carteiras do airdrop fazem 17.317 compras e nenhuma venda.', [HOOD + 'token/0x0cb84df6a838dd458b58d0e995da3e8266741101']),
        (('Dec 23, 03:44', '23/dez, 3h44'), C, 'The early wallets, 94 in total, start moving 25,509,789 $O back to Base.', 'As carteiras do começo, 94 no total, começam a levar 25.509.789 $O de volta para a Base.', []),
    ]),
    dict(id='gas', t=104, name=('Who paid the gas', 'Quem pagou a taxa'), ev=[
        (None, C, 'Those airdrop wallets made **43,126 trades** in the three coins. Five wallets signed all of them.', 'Essas carteiras do airdrop fizeram **43.126 negociações** nas três moedas. Cinco carteiras assinaram todas.', []),
        (('Nov 29, 17:14', '29/nov, 17h14'), C, 'One of the five gets 0.01 ETH from 0x3f80…8433, 56 minutes before JERRY is launched.', 'Uma das cinco recebe 0,01 ETH de 0x3f80…8433, 56 minutos antes do lançamento da JERRY.', [HOOD + 'tx/0x514ab7010a63bf418e27800e12af7a2ec51d7411d5bba28db5b7a78421e51a37']),
        (('Dec 20, 16:18', '20/dez, 16h18'), C, 'In six minutes, all five get 0.01 ETH from that same address.', 'Em seis minutos, as cinco recebem 0,01 ETH desse mesmo endereço.', [HOOD + 'tx/' + h for h in (
            '0xcf279f11bb814f5599d8daabc7b2d12cbb703005c5c8cfb23bdbcf746a3fffea', '0xf134c34b90543ea557e3bc950c706a22dc38f13bd06b190bd430a410e3180f4a', '0xd27eeacff2958cf6597f2f03b7a8152008a125b01f473f221036ba54fd5ed144',
            '0x5ba2e3aa27331d99456c1f02897774218dbdcfedb1b9de0e89599f8ae1e3238f', '0xb3bffb5456eb6899469527d9c35b1fcac0b27e360606b9b2ec36ea23924f19e2')]),
        (None, C, 'The public name of that address is **o1exchangerewards.base.eth**. It has more than 35,500 transactions on Base.', 'O nome público desse endereço é **o1exchangerewards.base.eth**. Ele tem mais de 35.500 transações na Base.', [HOOD + 'address/0x3f80f138221cd5aa201b41456f6400f379508433']),
    ], end=('Fair warning: anyone can register a .base.eth name. Names can be faked. Payments can\'t.', 'Aviso justo: qualquer pessoa pode registrar um nome .base.eth. Nomes podem ser falsos. Pagamentos, não.')),
    dict(id='vaults', t=124, name=('The vaults', 'Os cofres'), intro=('In May, one address received the full supply of 1 billion $O and split it. The amounts match o1\'s published table: 40 million (Treasury) to vault C, 120 million (Treasury) to the contract that feeds vault A, 60 million (Liquidity) to vault B.',
         'Em maio, um único endereço recebeu a oferta inteira, 1 bilhão de $O, e dividiu tudo. Os valores batem com a tabela que a o1 publicou: 40 milhões (Treasury, o caixa) no cofre C, 120 milhões (Treasury) no contrato que alimenta o cofre A e 60 milhões (Liquidity, a liquidez) no cofre B.'), ev=[
        (('Nov 29', '29/nov'), C, '7.5 million $O in under 2 minutes, less than an hour before JERRY was launched.', '7,5 milhões de $O em menos de 2 minutos, menos de uma hora antes do lançamento da JERRY.', []),
        (('Dec 1 and 2', '1 e 2/dez'), C, '5.1 million.', '5,1 milhões.', []),
        (('Dec 11', '11/dez'), C, '2 million.', '2 milhões.', []),
        (('Dec 12', '12/dez'), C, '29 million, 8 withdrawals in 98 minutes.', '29 milhões, 8 retiradas em 98 minutos.', []),
        (('Dec 20', '20/dez'), C, '11.5 million.', '11,5 milhões.', []),
        (('Dec 21', '21/dez'), C, '14 million.', '14 milhões.', []),
        (('Dec 22', '22/dez'), C, '**28.8 million**, 7 withdrawals in 3 minutes.', '**28,8 milhões**, 7 retiradas em 3 minutos.', []),
        (('Dec 24', '24/dez'), C, 'All three vaults read zero. Another 105 million $O still sit behind vault A.', 'Os três cofres marcam zero. Outros 105 milhões de $O continuam atrás do cofre A.', []),
    ], links=[(('Vault A', 'Cofre A'), BASE + 'address/0x6b10326e82ada7bd701d9a4ad48feee4e9dec47a'), (('Vault B', 'Cofre B'), BASE + 'address/0x139a5bedaef0be8d9775238e9681f3ff0ebc8de2'), (('Vault C', 'Cofre C'), BASE + 'address/0x5b07984626c4b1faa3cfc1710052bf57857adad2'),
              (('The contract behind vault A', 'O contrato por trás do cofre A'), BASE + 'address/0x7022c09e1a7fb3823a3ec26585bc7a2b00df8fe5'), (('The $O token', 'O token $O'), BASE + 'token/0x182fa643e5f29d5eca75e7b9cf9336a3fe4620b2')]),
    dict(id='machine', t=144, board='sales', name=('The machine', 'A máquina'), intro=('20 wallets, all fed by the vaults, 18 of them directly. **134,353 sales** on Base, 70.56 million $O, about $26 million (our estimate, using the average price of each hour).',
         '20 carteiras, todas abastecidas pelos cofres, 18 delas direto. **134.353 vendas** na Base, 70,56 milhões de $O, cerca de US$ 26 milhões (estimativa nossa, pelo preço médio de cada hora).'), ev=[
        (('Dec 20 on', 'Desde 20/dez'), C, 'From that evening, 13 of the 14 wallets still to sell keep the same rhythm: typically one sale every 4 seconds.', 'A partir dessa noite, 13 das 14 carteiras que ainda iam vender seguem o mesmo ritmo: em geral, uma venda a cada 4 segundos.', []),
        (None, C, '57% of the sales landed in the same block as a sale from another wallet of the group. In **1,211 blocks**, six of them sold at once. A block lasts 0.2 seconds.', '57% das vendas caíram no mesmo bloco que a venda de outra carteira do grupo. Em **1.211 blocos**, seis delas venderam ao mesmo tempo. Um bloco dura 0,2 segundo.', [BASE + 'block/73797342']),
        (('Dec 23', '23/dez'), S, '@OnchainSynapse: “$15.6M left one Safe and spread across 11 wallets.”', '@OnchainSynapse: “US$ 15,6 milhões saíram de um Safe e se espalharam por 11 carteiras.”', [X + 'OnchainSynapse/status/2135588928841240812']),
        (('Dec 23', '23/dez'), S, '@0xDeployer counts “225,000+ automated micro-sells” across several networks and exchanges. We counted Base only.', '@0xDeployer conta “mais de 225.000 microvendas automatizadas” em várias redes e corretoras. Nós contamos só a Base.', [X + '0xDeployer/status/2135590629459783687', X + '0xDeployer/status/2135782361245823172']),
        (('Dec 23', '23/dez'), S, '@votesa closes the loop from June: “Airdrop wallets: -$8.4M” and “Launch wallets, 94 in total: +$8.1M”.', '@votesa fecha o ciclo aberto em junho: “Carteiras do airdrop: -US$ 8,4 mi” e “Carteiras do lançamento, 94 no total: +US$ 8,1 mi”.', [X + 'votesa/status/2135790295900213286']),
    ]),
    dict(id='keys', t=168, board='keys', name=('Four signatures', 'Quatro assinaturas'), intro=('No single key could open those vaults. Each one has six keys and needs four signatures. We read all 28 withdrawals: four signatures, every time. Eight different keys exist across the three vaults, and all eight signed at least once.',
         'Nenhuma chave sozinha abria esses cofres. Cada um tem seis chaves e exige quatro assinaturas. Lemos as 28 retiradas: quatro assinaturas, todas as vezes. Somando os três cofres, existem oito chaves diferentes, e as oito assinaram pelo menos uma vez.'), ev=[],
         end=('At least four approvals. 28 times. Nobody opened those doors by accident.', 'Pelo menos quatro aprovações. 28 vezes. Ninguém abriu essas portas sem querer.')),
]
UNK = [
    ('Who holds the eight keys. A blockchain shows wallets, not people. In our film the suspect is the founder, because he is the face of the project and has the most to explain. **We found nothing that ties him, or anyone else by name, to a key, a signature or a sale.**',
     'Quem segura as oito chaves. A blockchain mostra carteiras, não pessoas. No nosso filme, o suspeito é o fundador, porque ele é o rosto do projeto e quem mais tem a explicar. **Não achamos nada que ligue ele, ou qualquer outra pessoa com nome, a uma chave, a uma assinatura ou a uma venda.**'),
    ('Whether Coinbase, Base or @Nibel_eth knew any of this. A public post of support does not prove it.', 'Se a Coinbase, a Base ou @Nibel_eth sabiam de algo disso. Um post público de apoio não prova isso.'),
    ('Whether the sales alone caused the crash.', 'Se as vendas, sozinhas, causaram a queda.'),
]
FAVOR = [
    ('The team\'s 100 million and the investors\' 180 million $O have not moved since launch.', 'Os 100 milhões de $O do time e os 180 milhões dos investidores não se moveram desde o lançamento.', None),
    ('o1 had disclosed that 40 million $O of the Treasury and all 60 million of Liquidity would be unlocked from day one.', 'A o1 já tinha avisado que 40 milhões de $O do caixa e todos os 60 milhões da liquidez estariam liberados desde o primeiro dia.', DOCS + 'disclosure'),
    ('Its whitepaper reserves the right to use the treasury for “discretionary market operations such as liquidity support”.', 'O whitepaper reserva o direito de usar o caixa em “operações discricionárias de mercado, como suporte de liquidez”.', DOCS + 'whitepaper'),
]
ASK = [
    (['o1_exchange', 'stambouli_o1'], [('Who holds the eight keys?', 'Quem segura as oito chaves?'), ('Who approved the 28 withdrawals?', 'Quem aprovou as 28 retiradas?'), ('Where did the money go?', 'Para onde foi o dinheiro?'), ('Who paid the gas for the airdrop wallets?', 'Quem pagou a taxa das carteiras do airdrop?')]),
    (['coinbase', 'base', 'jessepollak', 'Nibel_eth'], [('After June 24, who checked?', 'Depois de 24 de junho, quem conferiu?')]),
]
REPLY = ('As of December 24 we have found no public answer to these findings. If one comes, it goes in this file.', 'Até 24 de dezembro, não encontramos nenhuma resposta pública a estes achados. Se vier uma, ela entra neste arquivo.')
THANKS = ('@votesa, you saw it first.', '@votesa, você viu primeiro.')
LAST = ('We know the keys. Not the hands.', 'Conhecemos as chaves. Não as mãos.')


# the whole case written out, at the end of the page (24/12, the owner: "no arquivo no final coloque o texto maior com os links de referência
# dividido em cada parte com os hash no final"). Source: data/nexora_case_008_en.txt and _pt.txt, one line = one line on the page:
# "1. TITLE" opens a part, "• " = item, "✅ " = read on the chain, [n] = link n of the REFERENCES list closing the file.
GAS = [(1795972440, '0x514ab7010a63bf418e27800e12af7a2ec51d7411d5bba28db5b7a78421e51a37'), (1797783480, '0xcf279f11bb814f5599d8daabc7b2d12cbb703005c5c8cfb23bdbcf746a3fffea'), (1797783780, '0xf134c34b90543ea557e3bc950c706a22dc38f13bd06b190bd430a410e3180f4a'),
       (1797783780, '0xd27eeacff2958cf6597f2f03b7a8152008a125b01f473f221036ba54fd5ed144'), (1797783780, '0x5ba2e3aa27331d99456c1f02897774218dbdcfedb1b9de0e89599f8ae1e3238f'), (1797783840, '0xb3bffb5456eb6899469527d9c35b1fcac0b27e360606b9b2ec36ea23924f19e2')]
GAS_TO = ['0x6b24…d693', '0x6b24…d693', '0x52a9…c434', '0x53ce…21d4', '0x123d…f179', '0xf337…beac']


def _text(path):
    """{t: title, s: [[part title, [[kind, text]…], [numbers of its links]]…], r: {n: [label, url]}}"""
    head, refs = re.split(r'\n(?:REFERENCES|REFERÊNCIAS)\n', path.read_text(encoding='utf-8'))
    R = {}
    for n, label, url in re.findall(r'^\[(\d+)\] (?:(.+) )?(https://\S+)$', refs, re.M):
        R[int(n)] = [label, url]
    lines = head.strip().split('\n')
    title, parts, last = lines[1], [['', [], []]], ''
    for l in lines[2:]:
        l = re.sub(r'"([^"]*)"', '“\\1”', l.strip())
        if re.fullmatch(r'\d+\. [^a-z]+|THE QUESTIONS|AS PERGUNTAS', l):
            parts.append([l, [], []])
        elif l:
            B, k = parts[-1][1], {'•': 'li', '✅': 'ok'}.get(l[0], 'p')
            t = l if k == 'p' else l[2:]
            if k == 'p' and last and B and B[-1][0] != 'li':
                B[-1][1] += '\n' + t      # a line right under another one belongs to it
            else:
                B.append([k, t])
            parts[-1][2] += [int(n) for n in re.findall(r'\[(\d+)\]', l) if int(n) not in parts[-1][2]]
        last = l
    for q in parts:
        q[2].sort()
    return dict(t=title, s=parts, r=R)


def _check_text(en, pt, url):
    assert [len(x['s']) for x in (en, pt)] == [12, 12], [[q[0] for q in x['s']] for x in (en, pt)]
    assert {n: r[1] for n, r in en['r'].items()} == {n: r[1] for n, r in pt['r'].items()} and sorted(en['r']) == list(range(1, 43))
    used = set()
    for a, b in zip(en['s'], pt['s']):
        assert sorted(a[2]) == sorted(b[2]) and [k for k, _ in a[1]] == [k for k, _ in b[1]], ('the two languages do not match', a[0], b[0])
        ta, tb = (' '.join(t for _, t in q[1]) for q in (a, b))
        assert sorted(re.findall(r'@\w+', ta)) == sorted(re.findall(r'@\w+', tb)), ('@ of the two languages', a[0])
        used |= set(a[2])
    assert used == set(en['r']) and all(url.fullmatch(r[1]) for r in en['r'].values())
    assert len(GAS) == len(GAS_TO) == 6 and all(re.fullmatch(r'0x[0-9a-f]{64}', h) for _, h in GAS)


def _check(p):
    """This page accuses in public: every link in full, every text in both languages, every withdrawal with its four signatures."""
    url = re.compile(r'https://(x\.com/\w+/status/\d{19}|(basescan\.org|robinhoodchain\.blockscout\.com)/((tx/0x[0-9a-f]{64})|((address|token)/0x[0-9a-f]{40})|(block/\d+))|docs\.o1\.exchange/token/\w+|www\.rootdata\.com/news/\d+|iq\.wiki/[\w/]+)')
    said = 0
    for ch in FILE:
        for date, kind, en, pt, links in ch['ev'] + ch.get('more', []):
            assert kind in (C, S, D) and en and pt and all(url.fullmatch(u) for u in links), (ch['id'], en)
            assert kind == C or links, ('a quote without its link', en)
            said += kind == S
            for tag in re.findall(r'@\w+', en):
                assert tag in pt, ('@ missing in the Portuguese text', tag, pt)
    V, K = p['vaults'], p['keys']
    assert len(V) == 28 and sum(v[2] for v in V) == 97988579 and len(K) == len(set(K)) == 8
    assert all(re.fullmatch(r'0x[0-9a-f]{64}', v[3]) and len(set(v[4])) == 4 for v in V) and all(0 in v[4] for v in V)
    assert sum(h[0] for h in p['hours']) == 134353 and all(any(k in v[4] for v in V) for k in range(8))
    _check_text(p['text'][0], p['text'][1], url)
    assert {h for _, h in GAS} == {u[-66:] for ch in FILE if ch['id'] == 'gas' for e in ch['ev'] for u in e[4] if '/tx/' in u}
    ids = {ch['id'] for ch in FILE} | {'ask'}
    assert all(f[2] is None or f[2] in ids for f in FILM)


def _one(pattern):
    f = glob.glob(str(ROOT / 'assets/mf8' / pattern))
    assert len(f) == 1, f'mandy_case_008: assets/mf8/{pattern} ({len(f)} found)'
    return 'assets/mf8/' + Path(f[0]).name


# our own post of this case on X, linked at the end of the page ('' = no link)
POST = 'https://x.com/nexora_Pons/status/2135958682332504552'


def write(data_dir, enabled=True):
    """assets/mf8/case.<hash>.json + what the office and the home page need to announce the case (nxV3.mf.x)."""
    src, old = Path(data_dir) / 'nexora_case_008.json', glob.glob(str(ROOT / 'assets/mf8/case.*.json'))
    if not enabled or not src.exists():
        for f in old:
            Path(f).unlink()
        return None
    p = json.loads(src.read_text())
    p['text'] = [_text(Path(data_dir) / f'nexora_case_008_{lang}.txt') for lang in ('en', 'pt')]
    p['gas'] = [[ts, to, h] for (ts, h), to in zip(GAS, GAS_TO)]
    _check(p)
    d = dict(id=ID, day=DAY, name=NAME, title=TITLE, hook=HOOK, lead=LEAD, stats=STATS, film=FILM, file=FILE, unk=UNK, favor=FAVOR, ask=ASK, reply=REPLY, thanks=THANKS, last=LAST, post=POST, p=p,
             v=[[_one('film.*.av1.mp4'), 'video/mp4; codecs="av01.0.09M.10"'], [_one('film.*.avc.mp4'), 'video/mp4; codecs="avc1.640020"']], cover=_one('cover.*.webp'))
    raw = paths.pack(json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode())
    out = ROOT / f'assets/mf8/case.{hashlib.sha1(raw).hexdigest()[:8]}.json'
    for f in old:
        if Path(f) != out:
            Path(f).unlink()
    out.write_bytes(raw)
    print(f'mandy_files: caso {ID} em destaque, {len(raw) / 1024:.0f} KB + filme')
    return dict(id=ID, u='assets/mf8/' + out.name, n=NAME, t=TITLE, h=HOOK, c=d['cover'], e=_one('eyes.*.webp'), day=DAY, size=int(STATS[2][0][0].replace(',', '')))
