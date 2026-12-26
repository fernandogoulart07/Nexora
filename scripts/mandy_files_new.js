// ---- MANDY FILES, the file of 24/12/2026: three more kinds of case, each one whole in here (what it says, its bubbles, its table and
// its scene), as in mandy_files_more.js. Data: scripts/radar/case_more.py.
//   suitcase  BASE: the same ETH opens one token after another. Scene: the hats on the table, follow the suitcase.
//   robot     a contract that buys the launches in the first seconds. Scene: a duel, three steps to buy before it does.
//   twins     tokens with the same name. Scene: a police line-up, find the real one by its address.
//   bread     (case 012) one wallet that launches whatever people are talking about and is out in seconds. Scene: a bread with a coin
//             inside; the visitor cuts it slice by slice, or leaves the table.
const nxMfWhen = ts => new Intl.DateTimeFormat(nxV3T("en-US", "pt-BR"), {timeZone: "UTC", hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23"}).format(ts * 1000);
const nxMfSgn = v => (v < 0 ? "−" : "+") + nxMfN(Math.abs(v), Math.abs(v) >= 1 ? 2 : 4) + " ETH";
const nxMfAll = c => (c.rest || []).concat(c.rows);

Object.assign(nxMfKinds, {
  suitcase: {
    pose: 8,
    say(c) {
      const T = nxV3T, R = c.rows, n = nxMfN(c.n), days = c.days.length - 1, hop = R.filter(r => r.hop && r.hop[3]).length, A = c.bags, q = nxMfN(100 * c.n / c.pools), last = R[R.length - 1], h = R.filter(r => r.hop && r.hop[3]).pop();
      return {
        name: T("The Suitcase", "A Mala"), title: T(`One suitcase of cash, ${n} tokens`, `Uma mala de dinheiro, ${n} tokens`), act: T("DON'T LOSE THE SUITCASE", "NÃO PERCA A MALA DE VISTA"),
        line: T(`The same amounts of ETH opened ${n} tokens on Base in ${days} days. The money stays about ${nxMfSec(A[0].sec)} in each one.`, `Os mesmos valores em ETH abriram ${n} tokens na Base em ${days} dias. O dinheiro fica cerca de ${nxMfSec(A[0].sec)} em cada um.`),
        subj: c.wallet, label: T("CONTRACT", "CONTRATO"), next: T("The suitcase is still walking. I count its rooms again at every reading.", "A mala continua andando. Eu conto os quartos de novo a cada leitura."),
        stats: [[n, T(`tokens opened in ${days} days`, `tokens abertos em ${days} dias`)], [nxMfN(c.devs), T("wallets, almost all used only once", "carteiras, quase todas usadas uma vez só")], [nxMfSec(A[0].sec), T("the money stays in each token", "o dinheiro fica em cada token")], [q + "%", T("of the simple ETH pools opened on Uniswap v4 on Base in those days", "dos pools simples em ETH abertos na Uniswap v4 da Base nesses dias")]],
        ex: [
          [T("The same money, to the sixth decimal", "O mesmo dinheiro, até a sexta casa decimal"), T(`${nxMfN(A[0].n)} tokens opened with exactly ${nxMfN(A[0].eth, 6)} ETH, ${nxMfN(A[1].n)} with ${nxMfN(A[1].eth, 6)}, ${nxMfN(A[2].n)} with ${nxMfN(A[2].eth, 6)}. ${A.length} amounts in all, and they never change.`,
            `${nxMfN(A[0].n)} tokens abertos com exatos ${nxMfN(A[0].eth, 6)} ETH, ${nxMfN(A[1].n)} com ${nxMfN(A[1].eth, 6)}, ${nxMfN(A[2].n)} com ${nxMfN(A[2].eth, 6)}. São ${A.length} valores no total, e eles nunca mudam.`), last.tx],
          [T("In, and out minutes later", "Entra, e sai minutos depois"), T(`In the last day the biggest suitcase opened ${nxMfN(c.oneDay)} tokens. Typical stay: ${nxMfSec(A[0].sec)}. ${c.overlap ? `Only ${c.overlap} times` : "Not once"} were two of them open together.`,
            `No último dia a mala maior abriu ${nxMfN(c.oneDay)} tokens. Tempo típico: ${nxMfSec(A[0].sec)}. ${c.overlap ? `Só ${c.overlap} vezes` : "Nenhuma vez"} dois deles ficaram abertos juntos.`), last.stx],
          [T("The suitcase changes hands", "A mala troca de mão"), T(`The wallet that empties the token sends all of its ETH to a new wallet, and that one opens the next token. It was so in ${hop} of the last ${R.length}.`, `A carteira que esvazia o token manda todo o ETH dela para uma carteira nova, e essa abre o próximo token. Foi assim em ${hop} dos últimos ${R.length}.`), h && h.hop[2]],
          [T("Almost nobody else in the room", "Quase mais ninguém no quarto"), T(`These ${R.length} tokens had ${nxMfN(c.swaps)} trades. ${c.crew} wallets that use the same contract made nearly all of them. Other buyers: ${c.others} wallets, ${nxMfN(c.othersEth, 3)} ETH in total.`,
            `Esses ${R.length} tokens tiveram ${nxMfN(c.swaps)} trocas. ${c.crew} carteiras que usam o mesmo contrato fizeram quase todas. Outros compradores: ${c.others} carteiras, ${nxMfN(c.othersEth, 3)} ETH no total.`), null],
        ],
        verdict: T("It is one suitcase walking from room to room. The liquidity you see is real, for three minutes. Then it leaves through the same door and opens the next token.", "É uma mala só, andando de quarto em quarto. A liquidez que você vê é de verdade, por três minutos. Depois sai pela mesma porta e abre o próximo token."),
        unk: [T("Who carries it. An address is not a name.", "Quem carrega a mala. Endereço não é nome."), T("What it is for. A token with money and trades shows up in the lists of new tokens; whether that is the goal, the chain does not say.", "Para que serve. Um token com dinheiro e trocas aparece nas listas de tokens novos; se o objetivo é esse, a blockchain não diz."),
          T(`Whether the ${A.length} amounts belong to the same people. What is proven: they go through the same contract. Another amount, ${nxMfN(c.aside[0], 6)} ETH (${nxMfN(c.aside[1])} tokens), only does so part of the time, and is not counted here.`, `Se os ${A.length} valores são das mesmas pessoas. O que está provado: passam pelo mesmo contrato. Outro valor, ${nxMfN(c.aside[0], 6)} ETH (${nxMfN(c.aside[1])} tokens), só passa por ele parte das vezes, e não entrou na conta.`)],
        lesson: T("Liquidity is only worth something if it stays. See who put it in, and whether it is locked.", "Liquidez só vale se ela fica. Veja quem colocou, e se está travada."),
      };
    },
    node: r => ({lab: nxMfSym(r.s), sub: r.sold ? nxMfSec(r.ss) : nxV3T("open", "aberto"), v: 5, cls: r.sold ? "hand" : "hold"}),
    hub: "ETH", hubLab: () => "TOKENS",
    now: r => `<b>${nxMfSym(r.s)}</b> ${nxDvDate(r.ts)} · ${nxMfN(r.eth, 6)} ETH${r.sold ? " · " + nxV3T("emptied in ", "esvaziado em ") + nxMfSec(r.ss) : ""}`,
    head: (c, r) => nxMfSym(r.s),
    steps(c, r, li) {
      const T = nxV3T;
      return [li("0 s", T("A wallet that never did anything opens the token with", "Uma carteira que nunca fez nada abre o token com") + ` <b>${nxMfN(r.eth, 6)} ETH</b><small>${nxMfAd(r.dev)}</small>`, r.tx, "eth"),
        ...(r.sold ? [li("+" + nxMfSec(r.ss), T("The same wallet takes all of the liquidity out", "A mesma carteira tira toda a liquidez"), r.stx, "sell")] : [li("—", T("The money was still in when read", "O dinheiro ainda estava dentro na leitura"), null)]),
        ...(r.hop ? [li("→", (r.hop[3] ? T("It sends everything to the next wallet", "Ela manda tudo para a próxima carteira") : T("It sends everything to another wallet", "Ela manda tudo para outra carteira")) + ` <b>${nxMfN(r.hop[1], 2)} ETH</b><small>${nxMfAd(r.hop[0])}</small>`, r.hop[2], "eth")] : [])];
    },
    key: () => [["tok", nxV3T("opened and emptied", "aberto e esvaziado")]],
    cols: () => ["TOKEN", nxV3T("WALLET", "CARTEIRA"), nxV3T("OPENED", "ABRIU"), "ETH", nxV3T("EMPTIED IN", "ESVAZIOU EM"), nxV3T("SENT ON TO", "MANDOU PARA"), "TX"],
    row: r => `<td><b>${nxMfSym(r.s)}</b> ${nxMfAd(r.t)}</td><td>${nxMfAd(r.dev)}</td><td>${nxDvDate(r.ts)}</td><td>${nxMfN(r.eth, 6)}</td><td class="r">${r.sold ? nxMfSec(r.ss) : "—"}</td><td>${r.hop ? nxMfAd(r.hop[0]) + " " + nxMfTx(r.hop[2]) : "—"}</td><td>${nxMfTx(r.stx || r.tx)}</td>`,
    did(c, v) { return v ? nxV3T(`I kept my eyes on the suitcase through three rooms, after ${v} empty ${v === 1 ? "hat" : "hats"}. It has been in ${nxMfN(c.n)}.`, `Segui a mala por três quartos, depois de ${v} ${v === 1 ? "chapéu vazio" : "chapéus vazios"}. Ela já passou por ${nxMfN(c.n)}.`) : nxV3T(`I never lost the suitcase. It has been in ${nxMfN(c.n)} rooms.`, `Não perdi a mala de vista nenhuma vez. Ela já passou por ${nxMfN(c.n)} quartos.`); },
  },

  robot: {
    pose: 16,
    say(c) {
      const T = nxV3T, R = nxMfAll(c), n = R.length, late = nxMfN(c.late / 10, 1) + " s", best = R.reduce((a, r) => r.net > a.net ? r : a), fast = R.reduce((a, r) => r.late < a.late ? r : a), last = R[R.length - 1], top = [...R].sort((a, b) => b.net - a.net).slice(0, 5).reduce((a, r) => a + r.net, 0);
      return {
        name: T("The Fastest Hand", "A Mão Mais Rápida"), title: T(`${n} tokens in two days, and it kept none`, `${n} tokens em dois dias, e não guardou nenhum`), act: T("DUEL THE ROBOT", "DUELE COM O ROBÔ"),
        line: T(`A robot bought ${n} launches about ${late} after they opened, and sold every one of them.`, `Um robô comprou ${n} lançamentos cerca de ${late} depois de abrirem, e vendeu todos.`),
        subj: c.wallet, label: T("CONTRACT", "CONTRATO"), next: T("It is still buying. I add its launches at every reading.", "Ele continua comprando. Somo os lançamentos dele a cada leitura."),
        stats: [[n, T(`tokens bought in ${nxMfN(c.hours)} hours`, `tokens comprados em ${nxMfN(c.hours)} horas`)], [late, T("after the launch, typically", "depois do lançamento, em geral")], [nxMfSec(c.hold), T("typical time holding it", "tempo típico segurando")], [nxMfSgn(c.net), T(`with ${c.win} hits and ${c.loss} losses`, `com ${c.win} acertos e ${c.loss} perdas`)]],
        ex: [
          [T("First in line, every time", "Primeiro da fila, sempre"), T(`It got into ${n} of the ${nxMfN(c.launches)} launches of those two days. The fastest buy, in ${nxMfSym(fast.s)}, came ${nxMfN(fast.late / 10, 1)} s after the launch.`, `Entrou em ${n} dos ${nxMfN(c.launches)} lançamentos desses dois dias. A compra mais rápida, em ${nxMfSym(fast.s)}, veio ${nxMfN(fast.late / 10, 1)} s depois do lançamento.`), fast.htx],
          [T("It never stays", "Ele nunca fica"), T(`It sold ${R.filter(r => r.stx).length} of the ${n}, typically after ${nxMfSec(c.hold)}. ${c.hands} wallets press the button to buy; only one sells.`, `Vendeu ${R.filter(r => r.stx).length} dos ${n}, em geral depois de ${nxMfSec(c.hold)}. ${c.hands} carteiras apertam o botão de comprar; só uma vende.`), last.stx],
          [T("Somebody has to come after", "Alguém precisa vir depois"), T(`While it held those tokens, ${nxMfN(c.after[0])} other buys put in ${nxMfN(c.after[1], 1)} ETH. That is the money its sales take from.`, `Enquanto ele segurava esses tokens, outras ${nxMfN(c.after[0])} compras puseram ${nxMfN(c.after[1], 1)} ETH. É desse dinheiro que as vendas dele tiram.`), null],
          [T(`It loses ${nxMfN(100 * c.loss / n)}% of the time`, `Ele perde ${nxMfN(100 * c.loss / n)}% das vezes`), T(`${c.loss} losses, ${c.win} hits, ${nxMfSgn(c.net)} at the end. The five best paid ${nxMfN(top, 2)} ETH; ${nxMfSym(best.s)} alone, ${nxMfN(best.net, 2)}.`, `${c.loss} perdas, ${c.win} acertos, ${nxMfSgn(c.net)} no fim. Os cinco melhores pagaram ${nxMfN(top, 2)} ETH; só ${nxMfSym(best.s)}, ${nxMfN(best.net, 2)}.`), best.stx],
        ],
        verdict: T("It is not luck, and it is not a person with good taste. It buys the noise of a launch and sells it to whoever arrives next. Few hits pay for all the rest.", "Não é sorte, nem alguém com bom gosto. Ele compra o barulho do lançamento e vende para quem chega depois. Poucos acertos pagam todo o resto."),
        unk: [T("Who runs it. An address is not a name.", "Quem controla. Endereço não é nome."), T(`Whether it knows any of the devs: the ${n} tokens came from ${c.devs} different wallets, and no link between them was checked.`, `Se conhece algum dev: os ${n} tokens saíram de ${c.devs} carteiras diferentes, e nenhuma ligação entre elas foi checada.`),
          T("What it did before these two days.", "O que ele fez antes desses dois dias.")],
        lesson: T("If you run to buy a new token, a machine already bought it and is waiting for you. Do not race.", "Se você corre para comprar um token novo, uma máquina já comprou e está esperando você. Não dispute corrida."),
      };
    },
    node: r => ({lab: nxMfSym(r.s), sub: (r.net < 0 ? "−" : "+") + nxMfN(Math.abs(r.net), 3), v: 2 + Math.min(14, Math.abs(r.net) * 90), cls: r.net > 0 ? "hand" : "hold"}),
    hub: "ETH", hubLab: () => "TOKENS",
    now: r => `<b>${nxMfSym(r.s)}</b> ${nxDvDate(r.ts)} · ${nxV3T("bought at", "comprou em")} ${nxMfN(r.late / 10, 1)} s · ${nxMfSgn(r.net)}`,
    head: (c, r) => nxMfSym(r.s),
    steps(c, r, li) {
      const T = nxV3T;
      return [li("0 s", T("The token is launched", "O token é lançado") + `<small>${nxMfAd(r.dev)}</small>`, r.tx, "la"), li("+" + nxMfN(r.late / 10, 1) + " s", T("The robot buys", "O robô compra") + ` <b>${nxMfN(r.pct, 2)}%</b> · ${nxMfEth(r.paid)}<small>${r.late} ${T("blocks later", "blocos depois")}</small>`, r.htx, "tok"),
        ...(r.after[0] ? [li("↓", nxMfN(r.after[0]) + " " + T("other buys come in after it", "outras compras vêm depois dele") + ` <b>${nxMfEth(r.after[1])}</b>`, null)] : []), li("+" + nxMfSec(r.ss), T("later, it sells everything", "depois, vende tudo") + ` <b>${nxMfEth(r.back)}</b><small>${T("result", "resultado")}: ${nxMfSgn(r.net)}</small>`, r.stx, "sell")];
    },
    key: () => [["tok", nxV3T("it won", "ganhou")], ["hold", nxV3T("it lost", "perdeu")]],
    cols: () => ["TOKEN", nxV3T("LAUNCH", "LANÇAMENTO"), nxV3T("BOUGHT AT", "COMPROU EM"), nxV3T("PAID", "PAGOU"), nxV3T("HELD FOR", "SEGUROU"), nxV3T("GOT BACK", "RECEBEU"), nxV3T("RESULT", "RESULTADO"), "TX"],
    row: r => `<td><b>${nxMfSym(r.s)}</b> ${nxMfAd(r.t)}</td><td>${nxDvDate(r.ts)}</td><td>+${nxMfN(r.late / 10, 1)} s</td><td>${nxMfN(r.paid, 4)}</td><td>${nxMfSec(r.ss)}</td><td>${nxMfN(r.back, 4)}</td><td class="${r.net < 0 ? "r" : ""}">${nxMfSgn(r.net)}</td><td>${nxMfTx(r.htx, nxV3T("BUY", "COMPRA"))} ${nxMfTx(r.stx, nxV3T("SALE", "VENDA"))}</td>`,
    did(c, v) { return v ? nxV3T(`I beat the robot in ${v} of 3 draws. It does this all day.`, `Ganhei do robô em ${v} de 3 duelos. Ele faz isso o dia inteiro.`) : nxV3T(`Three draws against the robot, three times too late. It buys in ${nxMfN(c.late / 10, 1)} s.`, `Três duelos com o robô, três vezes tarde demais. Ele compra em ${nxMfN(c.late / 10, 1)} s.`); },
  },

  twins: {
    pose: 5,
    say(c) {
      const T = nxV3T, R = c.rows, G = c.groups, k = Object.keys(G), real = R.find(r => r.t === c.token), g = R.filter(r => r.g === real.g), rest = g.filter(r => r !== real), sum = rest.reduce((a, r) => a + ((r.mkt || {}).v24 || 0), 0), big = k.reduce((a, x) => G[x].n > G[a].n ? x : a), run = R.filter(r => r.g === "TENEV"), rush = run.filter(r => r.ts - run[0].ts <= 180), usd = v => "US$ " + nxMfN(v), sold = R.filter(r => r.sold > 0).length, alive = k.reduce((a, x) => a + G[x].live, 0), B = R.filter(r => r.g === big);
      return {
        name: T("The Namesakes", "Os Xarás"), title: T(`${R.length} tokens, three names`, `${R.length} tokens, três nomes`), act: T("FIND THE REAL ONE", "ACHE O VERDADEIRO"),
        line: T(`In two days, ${R.length} tokens came out with only three names. ${alive === 1 ? "One" : alive} of them still has real trading.`, `Em dois dias saíram ${R.length} tokens com só três nomes. ${alive === 1 ? "Um" : alive} deles ainda tem negociação de verdade.`),
        subj: c.token, label: "TOKEN", note: T(`The address above is the first ${nxMfSym(real.s)}, the one of the scene.`, `O endereço acima é o do primeiro ${nxMfSym(real.s)}, o da cena.`),
        stats: [[R.length, T("tokens, three names", "tokens, três nomes")], [G[big].n, T(`of them called ${nxMfSym(big)}`, `deles chamados ${nxMfSym(big)}`)], [sold, T("where the dev sold", "em que o dev vendeu")], [alive, T(`still trading over ${usd(c.alive)} a day`, `ainda negociando mais de ${usd(c.alive)} por dia`)]],
        ex: [
          [T(`${G[big].n} times the same name`, `${G[big].n} vezes o mesmo nome`), T(`${nxMfSym(big)} was launched by ${G[big].devs} different wallets in ${nxMfSec(G[big].last - G[big].first)}. In ${G[big].sold} of them the dev sold.`, `${nxMfSym(big)} foi lançado por ${G[big].devs} carteiras diferentes em ${nxMfSec(G[big].last - G[big].first)}. Em ${G[big].sold} deles o dev vendeu.`), B[0].tx],
          [T("A race for the name", "Uma corrida pelo nome"), T(`${rush.length} tokens called ${nxMfSym("TENEV")} in ${nxMfN(rush[rush.length - 1].ts - rush[0].ts)} seconds. The first and the second are ${nxMfN(rush[1].ts - rush[0].ts)} seconds apart.`, `${rush.length} tokens chamados ${nxMfSym("TENEV")} em ${nxMfN(rush[rush.length - 1].ts - rush[0].ts)} segundos. Entre o primeiro e o segundo passaram ${nxMfN(rush[1].ts - rush[0].ts)} segundos.`), rush[1].tx],
          [T("One has buyers, the others have a name", "Um tem compradores, os outros têm um nome"), T(`The first ${nxMfSym(real.s)} traded ${usd(real.mkt.v24)} in 24 hours. The other ${rest.length} together: ${usd(sum)}.`, `O primeiro ${nxMfSym(real.s)} negociou ${usd(real.mkt.v24)} em 24 horas. Os outros ${rest.length}, somados: ${usd(sum)}.`), real.tx],
          [T("Being the real one is not a certificate", "Ser o verdadeiro não é atestado"), T("The real one is in my files too: it is the token of case 004.", "O verdadeiro também está nos meus arquivos: é o token do caso 004."), null],
        ],
        verdict: T("A name costs nothing: anybody can launch another token with the same one, seconds later. The only thing nobody can copy is the contract address.", "O nome não custa nada: qualquer um lança outro token com o mesmo, segundos depois. A única coisa que ninguém consegue copiar é o endereço do contrato."),
        unk: [T("Why each copy was made. Fooling people and running after the same news look the same on the chain.", "Por que cada cópia foi feita. Enganar gente e correr atrás da mesma notícia parecem iguais na blockchain."), T(`What each token will be tomorrow: the market numbers are from DEX Screener, ${nxDvDate(c.mktAt)}.`, `O que cada token vai ser amanhã: os números de mercado são da DEX Screener, ${nxDvDate(c.mktAt)}.`)],
        lesson: T("Never buy by the name. Compare the contract address, character by character.", "Nunca compre pelo nome. Compare o endereço do contrato, caractere por caractere."),
      };
    },
    node: r => ({lab: nxMfSym(r.g), sub: "…" + r.t.slice(-4), v: (r.mkt || {}).v24 >= 1e4 ? 14 : 2.4, cls: (r.mkt || {}).v24 >= 1e4 ? "hand" : r.sold > 0 ? "sold" : "hold"}),
    hub: "ETH", hubLab: () => "TOKENS",
    now: r => `<b>${nxMfSym(r.g)}</b> …${r.t.slice(-4)} · ${nxDvDate(r.ts)}${r.sold > 0 ? " · " + nxV3T("the dev sold", "o dev vendeu") : ""}`,
    head: (c, r) => nxMfSym(r.s),
    steps(c, r, li) {
      const T = nxV3T, m = r.mkt;
      return [li("0 s", T("Launched, and the dev got", "Lançado, e o dev pegou") + ` <b>${nxMfN(r.got, 2)}%</b><small>${nxMfAd(r.dev)}</small>`, r.tx, "la"), r.sold > 0 ? li("+" + nxMfSec(r.ss), T("The dev starts selling", "O dev começa a vender") + `<small>${nxMfN(r.sold, 2)}% ${T("sold when read", "vendidos na leitura")}</small>`, r.stx, "sell") : li("—", T("No sale by the dev when read", "Nenhuma venda do dev na leitura"), null),
        li("$", m ? `${T("Traded in 24 hours", "Negociado em 24 horas")} <b>US$ ${nxMfN(m.v24)}</b>` : T("Not even listed on DEX Screener", "Nem aparece na DEX Screener"), null)];
    },
    key: () => [["tok", nxV3T("still trading", "ainda negocia")], ["sell", nxV3T("the dev sold", "o dev vendeu")], ["hold", nxV3T("no sale by the dev", "sem venda do dev")]],
    cols: () => ["TOKEN", "DEV", nxV3T("LAUNCH", "LANÇAMENTO"), nxV3T("DEV GOT", "DEV PEGOU"), nxV3T("DEV SOLD", "DEV VENDEU"), nxV3T("TRADED IN 24 H", "NEGOCIADO EM 24 H"), "TX"],
    row: r => `<td><b>${nxMfSym(r.g)}</b> ${nxMfAd(r.t)}</td><td>${nxMfAd(r.dev)}</td><td>${nxDvDate(r.ts)}</td><td>${nxMfN(r.got, 2)}%</td><td class="${r.sold > 0 ? "r" : ""}">${r.sold > 0 ? nxMfN(r.sold, 2) + "%" : "—"}</td><td>${r.mkt ? "US$ " + nxMfN(r.mkt.v24) : "—"}</td><td>${nxMfTx(r.tx)}</td>`,
    did(c, v) { return v ? nxV3T(`I read ${v} wrong ${v === 1 ? "address" : "addresses"} before I found the real one. The name was the same on all of them.`, `Li ${v} ${v === 1 ? "endereço errado" : "endereços errados"} antes de achar o verdadeiro. O nome era o mesmo em todos.`) : nxV3T("I found the real one at the first try: by the address, not by the name.", "Achei o verdadeiro de primeira: pelo endereço, não pelo nome."); },
  },

  bread: {
    pose: 8,
    say(c) {
      const T = nxV3T, A = nxMfAll(c), n = A.length, m = A.find(r => r.t === c.token), S = nxMfSym(c.s), usd = v => "US$ " + nxMfN(v), days = Math.round((A[n - 1].ts - A[0].ts) / 86400), q = A.filter(r => r.se <= 20).length, last = A[n - 1], late = nxMfSec(c.peak[0] - m.ts - m.se), w = c.look, p = v => nxMfN(v, 2) + "%", e = c.end, f1 = v => nxMfN(v, 1) + "%";      // e: the reading that closed the case (26/12/2026)
      return {
        name: T("The Coin in the Bread", "A Moeda no Pão"), title: T(`${n} tokens baked, and no coin left in any`, `${n} tokens no forno, e nenhuma moeda sobrou`), act: T("FIND THE COIN", "ACHE A MOEDA"),
        line: e ? T(`${w.n} wallets tied to one account held ${nxMfN(w.peak[1], 1)}% of ${S} within ${w.peak[0]} seconds and sold it all. The alerts were given. ${S} fell ${f1(e.fall[0])} from its top, to ${usd(e.cap)}. Not 100% a scam. Case closed.`, `${w.n} carteiras ligadas a uma mesma conta tiveram ${nxMfN(w.peak[1], 1)}% do ${S} em ${w.peak[0]} segundos e venderam tudo. Os alertas foram dados. O ${S} caiu ${f1(e.fall[0])} desde o topo, para ${usd(e.cap)}. Não era 100% scam. Caso fechado.`) : T(`${w.n} wallets tied to one account held ${nxMfN(w.peak[1], 1)}% of ${S} within ${w.peak[0]} seconds and sold it all. The launch is a red flag. The token today is not 100% proven a scam.`, `${w.n} carteiras ligadas a uma mesma conta tiveram ${nxMfN(w.peak[1], 1)}% do ${S} em ${w.peak[0]} segundos e venderam tudo. O lançamento é um red flag. O token hoje não está 100% provado como scam.`),
        subj: c.wallet, label: T("WALLET", "CARTEIRA"), note: T(`${S} is ${c.token}. Other tokens use the same name: compare the address.`, `${S} é ${c.token}. Outros tokens usam o mesmo nome: compare o endereço.`), next: T("The oven is still on, and the questions in “What we do not know” have no answer yet.", "O forno continua aceso, e as perguntas de “O que não sabemos” ainda não têm resposta."),
        stats: [[n, T(`tokens launched in ${days} days`, `tokens lançados em ${days} dias`)], [nxMfN(w.peak[1], 1) + "%", T(`of ${S} with ${w.n} tied wallets, ${w.peak[0]} s after the launch`, `do ${S} com ${w.n} carteiras ligadas, ${w.peak[0]} s depois do lançamento`)], ["0%", T("left with those wallets", "restam com essas carteiras")], e ? ["−" + f1(e.fall[0]), T(`from the top to the day the case was closed: ${usd(e.cap)}`, `do topo ao dia em que o caso fechou: ${usd(e.cap)}`)] : [p(w.all[0]), T(`in the hands worth watching: ${usd(w.all[1])}`, `nas mãos que pedem atenção: ${usd(w.all[1])}`)]],
        ex: [
          [T("The coin had an owner", "A moeda já tinha dono"), T(`${nxMfWhen(m.ts)} UTC: ${S} is born. In the same transaction, the wallet that launched it takes ${nxMfN(m.got, 2)}% for ${usd(c.spent)}.`, `${nxMfWhen(m.ts)} UTC: nasce o ${S}. Na mesma transação, a carteira que lançou pega ${nxMfN(m.got, 2)}% por ${usd(c.spent)}.`), m.tx],
          [T(`Out in ${nxMfSec(m.se)}`, `Fora em ${nxMfSec(m.se)}`), T(`${c.sales.length} sales in a row. The first came ${nxMfSec(m.ss)} after the launch, the last at ${nxMfSec(m.se)}. ${usd(c.made)} came out.`, `${c.sales.length} vendas seguidas. A primeira veio ${nxMfSec(m.ss)} depois do lançamento, a última aos ${nxMfSec(m.se)}. Saíram ${usd(c.made)}.`), m.stx],
          [T(`The same recipe, ${n} times`, `A mesma receita, ${n} vezes`), T(`One wallet signed ${n} launches. In all of them its slice left the wallet; in ${q}, within 20 seconds.`, `Uma carteira só assinou ${n} lançamentos. Em todos a fatia dela saiu da carteira; em ${q}, em até 20 segundos.`), last.stx],
          [T("The price went up without the launcher", "O preço subiu sem quem lançou"), T(`${S} reached ${usd(c.peak[1])} at ${nxMfWhen(c.peak[0]).slice(0, 5)} UTC, ${late} after that wallet sold its last token. At ${nxMfWhen(c.at).slice(0, 5)} UTC, ${nxMfN(c.holders)} wallets were holding it.`, `O ${S} chegou a ${usd(c.peak[1])} às ${nxMfWhen(c.peak[0]).slice(0, 5)} UTC, ${late} depois de essa carteira vender o último token. Às ${nxMfWhen(c.at).slice(0, 5)} UTC, ${nxMfN(c.holders)} carteiras seguravam.`), null],
          [T(`The launcher was not alone: ${w.n} wallets`, `Quem lançou não estava sozinho: ${w.n} carteiras`), T(`Another ${w.n - 1} wallets bought through the same trading bot, with the same commission account as the launcher. Together they paid ${usd(w.in)} and took out ${usd(w.out)}. The last one sold at ${nxMfWhen(w.last)} UTC, and none of them holds ${S} any more.`, `Outras ${w.n - 1} carteiras compraram pelo mesmo robô de compra, com a mesma conta de comissão de quem lançou. Juntas pagaram ${usd(w.in)} e tiraram ${usd(w.out)}. A última vendeu às ${nxMfWhen(w.last)} UTC, e nenhuma tem mais ${S}.`), w.tx[0]],
          [T("It is always the same group", "É sempre o mesmo grupo"), T(`At least one of them bought in ${w.with} of the ${n} launches of this wallet, and in ${w.others[0] || "none"} of ${w.others[1]} launches made by other people. The commission account has also sent ETH straight to the launcher.`, `Pelo menos uma delas comprou em ${w.with} dos ${n} lançamentos desta carteira, e em ${w.others[0] || "nenhum"} de ${w.others[1]} lançamentos feitos por outras pessoas. A conta de comissão também já mandou ETH direto para quem lançou.`), w.tx[2]],
          [T("What there is to watch today", "O que há para vigiar hoje"), T(`New wallets, buyers of the first minute, one big holder and people who emptied other launches: ${p(w.all[0])} of the supply in all, about ${usd(w.all[1])}. None of it is proof of a scam. The pool has ${usd(w.pool)}, so all of it sold at once would hurt.`, `Carteiras novas, quem comprou no primeiro minuto, um dono grande e gente que esvaziou outros lançamentos: ${p(w.all[0])} da oferta ao todo, cerca de ${usd(w.all[1])}. Nada disso é prova de golpe. O pool tem ${usd(w.pool)}, então tudo vendido de uma vez ia doer.`), null],
          ...(e ? [[T("The last page", "A última página"), T(`${nxDvDate(e.at)}: ${S} is worth ${usd(e.cap)}, ${f1(e.fall[0])} below its top and ${f1(e.fall[1])} below the day of the alerts. The ${w.n} wallets of the launch still hold nothing and the liquidity never left the contract of Pons. The big holder of the alerts emptied its wallet.`, `${nxDvDate(e.at)}: o ${S} vale ${usd(e.cap)}, ${f1(e.fall[0])} abaixo do topo e ${f1(e.fall[1])} abaixo do dia dos alertas. As ${w.n} carteiras do lançamento continuam sem nada e a liquidez nunca saiu do contrato da Pons. O dono grande dos alertas esvaziou a carteira.`), null]] : []),
        ],
        verdict: e ? T(`My first impression was a scam, because of the launch: ${w.n} wallets tied to one account took more than half of the token in seconds and sold it to the people who came after. Then I looked at who was left: those wallets had nothing, the liquidity was in a contract of Pons and I found no link between the launcher and the biggest holders. So I said only what I could prove: the launch is a red flag, the token is not 100% proven a scam, eyes open. On ${nxDvDate(e.at)} I read it one last time. ${S} is worth ${usd(e.cap)}: ${f1(e.fall[0])} below its top and ${f1(e.fall[1])} below the day of the alerts. The wallets of the launch still have nothing and the liquidity was never pulled. The big holder I pointed at emptied its wallet. It was not 100% a scam. But the alerts were given, and whoever read them knew the risk. Case closed.`,
          `Minha primeira impressão foi de golpe, por causa do lançamento: ${w.n} carteiras ligadas a uma mesma conta pegaram mais da metade do token em segundos e venderam para quem chegou depois. Depois olhei quem tinha ficado: essas carteiras não tinham mais nada, a liquidez estava num contrato da Pons e não achei ligação entre quem lançou e os maiores donos. Então eu disse só o que dava para provar: o lançamento é um red flag, o token não está 100% provado como golpe, olhos abertos. Em ${nxDvDate(e.at)} li tudo uma última vez. O ${S} vale ${usd(e.cap)}: ${f1(e.fall[0])} abaixo do topo e ${f1(e.fall[1])} abaixo do dia dos alertas. As carteiras do lançamento continuam sem nada e a liquidez nunca foi tirada. O dono grande que eu apontei esvaziou a carteira. Não era 100% golpe. Mas os alertas foram dados, e quem leu sabia do risco. Caso fechado.`) : T(`My first impression was a scam, because of the launch: ${w.n} wallets tied to one account took more than half of the token in seconds and sold it to the people who came after. The token today is another matter. Those wallets have nothing left, the liquidity is in a contract of Pons and I found no link between the launcher and the biggest holders. So: the launch is a red flag, and the token today is not 100% proven a scam. The case stays open. No panic, eyes open.`,
          `Minha primeira impressão foi de golpe, por causa do lançamento: ${w.n} carteiras ligadas a uma mesma conta pegaram mais da metade do token em segundos e venderam para quem chegou depois. O token hoje é outra história. Essas carteiras não têm mais nada, a liquidez está num contrato da Pons e não achei ligação entre quem lançou e os maiores donos. Então: o lançamento é um red flag, e o token hoje não está 100% provado como golpe. O caso continua aberto. Sem pânico, olhos abertos.`),
        unk: [T("Who controls these wallets. An address is not a name, and a wallet is not a person.", "Quem controla essas carteiras. Endereço não é nome, e carteira não é pessoa."), T(`Whether the same people still hold ${S} in a wallet with another account and money from somewhere else. That would leave no trace here. Nor do I know whether the launcher earns fees from the trades.`, `Se as mesmas pessoas ainda têm ${S} numa carteira com outra conta e dinheiro de outro lugar. Isso não deixaria rastro aqui. Também não sei se quem lançou ganha taxas das negociações.`),
          T(`Who is behind the ${w.new[0]} new wallets: people who just arrived, or a few people with many wallets. The first buy of ${w.new[5]} of them was sent by an app, so the origin of the money does not show.`, `Quem está por trás das ${w.new[0]} carteiras novas: gente que acabou de chegar, ou poucas pessoas com muitas carteiras. A primeira compra de ${w.new[5]} delas foi enviada por um aplicativo, então a origem do dinheiro não aparece.`),
          T("The author of the post has no link to the token that anybody has shown: the post talks about a Bulgarian tradition and names no token.", "Ninguém mostrou ligação do autor do post com o token: o post fala de uma tradição búlgara e não cita nenhum token.")],
        lesson: e ? T("An alert is not a sentence. It is the risk said out loud, before the chart says it. Look at who launched and at who bought in the same seconds.", "Um alerta não é uma sentença. É o risco dito em voz alta, antes de o gráfico dizer. Olhe quem lançou e quem comprou nos mesmos segundos.") : T("Before the chart, look at who launched it and at who bought in the same seconds. A bad launch is a reason to be careful, not a sentence for whoever is there today.", "Antes do gráfico, olhe quem lançou e quem comprou nos mesmos segundos. Um lançamento ruim é motivo para cuidado, não uma sentença para quem está lá hoje."),
      };
    },
    node: r => { const s = nxMfSym(r.s); return {lab: s.length > 11 ? [...s].slice(0, 10).join("") + "…" : s, sub: nxMfSec(r.se), v: 1 + Math.min(10, r.got / 4), cls: "sold"}; },
    hub: "TOKENS", hubLab: () => "TOKENS",
    now: r => `<b>${nxMfSym(r.s)}</b> ${nxDvDate(r.ts)} · ${nxMfN(r.got, 1)}% · ${nxV3T("out in ", "zerou em ")}${nxMfSec(r.se)}`,
    head: (c, r) => nxMfSym(r.s),
    steps(c, r, li) {
      const T = nxV3T, usd = v => "US$ " + nxMfN(v);
      return [li("0 s", T("Launched. In the same transaction the wallet takes", "Lançado. Na mesma transação a carteira pega") + ` <b>${nxMfN(r.got, 2)}%</b>${r.usd > 10 ? `<small>${T("paying", "pagando")} ${usd(r.usd)}</small>` : ""}`, r.tx, "la"), li("+" + nxMfSec(r.ss), T("First sale", "Primeira venda"), r.stx, "sell"),
        li("+" + nxMfSec(r.se), T("Nothing left", "Não sobrou nada") + `<small>${r.n} ${r.n === 1 ? T("sale", "venda") : T("sales", "vendas")}${r.backUsd ? " · " + usd(r.backUsd) : ""}</small>`, null, "sell")];
    },
    key: () => [["sell", nxV3T("taken at the launch, sold right after", "pego no lançamento, vendido em seguida")]],
    cols: () => ["TOKEN", nxV3T("LAUNCH", "LANÇAMENTO"), nxV3T("TOOK", "PEGOU"), nxV3T("PAID", "PAGOU"), nxV3T("OUT IN", "ZEROU EM"), nxV3T("GOT BACK", "RECEBEU"), "TX"],
    row: r => `<td><b>${nxMfSym(r.s)}</b> ${nxMfAd(r.t)}</td><td>${nxDvDate(r.ts)}</td><td>${nxMfN(r.got, 2)}%</td><td>${r.usd > 1 ? "US$ " + nxMfN(r.usd) : "—"}</td><td class="r">${nxMfSec(r.se)}</td><td>${r.backUsd ? "US$ " + nxMfN(r.backUsd) : "—"}</td><td>${nxMfTx(r.tx, nxV3T("LAUNCH", "LANÇ."))} ${nxMfTx(r.stx, nxV3T("SALE", "VENDA"))}</td>`,
    did(c, v) { const n = nxMfAll(c).length; return v < 6 ? nxV3T(`I left the table after ${v} ${v === 1 ? "slice" : "slices"}. The same wallet has served ${n} of these.`, `Saí da mesa depois de ${v} ${v === 1 ? "fatia" : "fatias"}. A mesma carteira já serviu ${n} desses.`) : nxV3T(`I cut the whole bread looking for the coin. It was gone in ${nxMfSec(c.sales[c.sales.length - 1][0])}.`, `Cortei o pão inteiro procurando a moeda. Ela sumiu em ${nxMfSec(c.sales[c.sales.length - 1][0])}.`); },
  },
});

// ---- the scenes
// a drawn hat: the wallet the suitcase is under
const nxMfHatSvg = `<svg class="ht" viewBox="0 0 160 112" aria-hidden="true"><ellipse cx="80" cy="92" rx="76" ry="14" fill="#1a120a"/><path d="M34 88 C30 34 44 12 62 16 C70 18 74 24 80 24 C86 24 92 18 100 16 C118 12 130 34 126 88 Z" fill="#3b2b1b"/><path d="M34 88 C32 72 32 66 33 62 C60 74 102 74 127 62 C128 68 128 74 126 88 C100 98 60 98 34 88 Z" fill="#a3121f"/><path d="M4 90 C10 74 30 80 34 84 C60 96 100 96 126 84 C132 80 150 74 156 90 C150 108 112 108 80 108 C48 108 10 108 4 90 Z" fill="#4a3724"/><path d="M50 26 C46 40 44 52 44 60" stroke="#6a5033" stroke-width="3" fill="none" stroke-linecap="round"/></svg>`;
const nxMfBagSvg = `<svg class="mn" viewBox="0 0 120 84" aria-hidden="true"><path d="M44 18 V9 a5 5 0 0 1 5 -5 H71 a5 5 0 0 1 5 5 V18" fill="none" stroke="#2b1a0c" stroke-width="6"/><rect x="6" y="18" width="108" height="62" rx="7" fill="#8a5a2a"/><rect x="6" y="18" width="108" height="24" rx="7" fill="#a06c36"/><path d="M6 42 H114" stroke="#2b1a0c" stroke-width="3"/><rect x="50" y="35" width="20" height="15" rx="2" fill="#e9b65a" stroke="#2b1a0c" stroke-width="2"/><path d="M22 18 V80 M98 18 V80" stroke="#5e3a17" stroke-width="5"/></svg>`;

// The Suitcase: three real launches in a row. The hats move, the visitor says under which one the money is
nxMfScenes.suitcase = {
  start(c, box) {
    const ok = c.rows.filter(r => r.sold && r.hop && r.hop[3]);
    this.c = c; this.L = ok.slice(-3); this.k = 0; this.bad = 0; this.ask = 0; this.end = 0; this.at = 1; this.pos = [0, 1, 2];
    box.innerHTML = `<div class="nxmf-cup"><div class="nxmf-tgt"><small></small><strong>${nxMfN(c.bags[0].eth, 6)}</strong><span>ETH</span></div>
      <div class="tb">${[0, 1, 2].map(i => `<button class="nxmf-hat" data-mfhat="${i}" type="button" aria-label="${nxV3T("Hat", "Chapéu")} ${i + 1}" style="--p:${i}">${nxMfBagSvg}${nxMfHatSvg}</button>`).join("")}</div><p class="ms" aria-live="polite"></p></div>`;
    box.onclick = e => { const b = e.target.closest("[data-mfhat]"); b && this.pick(+b.dataset.mfhat); };
    this.bar();
    nxMfSay("cup_open");
    this.round(1500);
  },
  bar() { nxMfCtl(`<span class="nxmf-stn w">${nxV3T("ROOMS", "QUARTOS")} <b>${this.k}</b> / 3${this.bad ? ` · ${nxV3T("EMPTY HATS", "CHAPÉUS VAZIOS")} <b class="r">${this.bad}</b>` : ""}</span>`); },
  hats() { return [...nxMfBox().querySelectorAll(".nxmf-hat")]; },
  ms(h) { nxMfBox().querySelector(".ms").innerHTML = h; },
  round(wait) {
    const r = this.L[this.k], T = nxV3T, H = this.hats();
    H.forEach((h, i) => { h.classList.remove("up", "no", "hit"); h.classList.toggle("has", i === this.at); });
    nxMfBox().querySelector(".nxmf-tgt small").textContent = `${nxDvShort(r.dev)} · $${r.s.replace(/^\$/, "")}`;
    this.ms(T(`${nxMfWhen(r.ts)} UTC. This wallet opens <b>${nxMfSym(r.s)}</b> with the money of the suitcase.`, `${nxMfWhen(r.ts)} UTC. Esta carteira abre <b>${nxMfSym(r.s)}</b> com o dinheiro da mala.`));
    H[this.at].classList.add("up");
    nxMfLater(() => { nxMfFx("card"); H[this.at].classList.remove("up"); }, wait);
    nxMfLater(() => this.mix([4, 6, 8][this.k], [470, 360, 270][this.k]), wait + 520);
  },
  mix(n, ms) {                  // swap two hats, n times
    if (!n) { this.ask = 1; nxMfBox().querySelector(".nxmf-cup").classList.add("ask"); return void this.ms(nxV3T("Under which hat is the suitcase?", "Embaixo de qual chapéu está a mala?")); }
    const H = this.hats(), a = Math.random() * 3 | 0, b = (a + 1 + (Math.random() * 2 | 0)) % 3, A = this.pos.indexOf(a), B = this.pos.indexOf(b), w = nxMfStill() ? 700 : ms;
    const go = (el, from, to, up) => { el.style.setProperty("--p", to); el.animate([{transform: `translateX(${from * 100}%)`}, {transform: `translate(${(from + to) * 50}%, ${up > 0 ? 9 : -30}%) scale(${1 - up * .1})`, zIndex: up > 0 ? 1 : 3}, {transform: `translateX(${to * 100}%)`}], {duration: w * .92, easing: "ease-in-out"}); };
    go(H[A], a, b, -1); go(H[B], b, a, 1);
    this.pos[A] = b; this.pos[B] = a;
    nxMfFx("tock", n % 2);
    nxMfLater(() => this.mix(n - 1, ms), w);
  },
  pick(i) {
    if (!this.ask || this.end) return;
    const H = this.hats(), h = H[i], T = nxV3T, r = this.L[this.k];
    if (h.classList.contains("no")) return;
    h.classList.add("up");
    if (i !== this.at) { this.bad++; this.bar(); h.classList.add("no"); nxMfFx("card"); return void nxMfSay("cup_miss"); }
    this.ask = 0; this.k++;
    nxMfBox().querySelector(".nxmf-cup").classList.remove("ask");
    h.classList.add("hit"); this.bar(); nxMfFx("found");
    this.ms(T(`<b>${nxMfSec(r.ss)}</b> later the wallet took everything out and handed ${nxMfN(r.hop[1], 2)} ETH to ${nxMfAd(r.hop[0])}. ${nxMfTx(r.hop[2])}`, `<b>${nxMfSec(r.ss)}</b> depois a carteira tirou tudo e entregou ${nxMfN(r.hop[1], 2)} ETH para ${nxMfAd(r.hop[0])}. ${nxMfTx(r.hop[2])}`));
    if (this.k < 3) { this.k === 1 && nxMfSay("cup_ok"); return void nxMfLater(() => this.round(1700), 2600); }
    this.end = 1;
    nxMfRec(this.bad);
    nxMfLater(() => {           // and now all of the rooms
      const b = nxMfBox(), s = b.querySelector(".nxmf-tgt strong"), t0 = performance.now(), sc = nxMf.sc, n = this.c.n;
      nxMfSay("cup_all");
      b.querySelector(".nxmf-cup").classList.add("sum");
      b.querySelector(".nxmf-tgt small").textContent = nxV3T("TOKENS OPENED WITH THE SAME AMOUNTS", "TOKENS ABERTOS COM OS MESMOS VALORES");
      b.querySelector(".nxmf-tgt span").textContent = nxV3T(`in ${this.c.days.length - 1} days`, `em ${this.c.days.length - 1} dias`);
      const loop = now => { if (nxMf.sc !== sc || !nxMf.on) return; const q = nxMfStill() ? 1 : Math.min(1, Math.max(0, (now - t0) / 2600)); s.textContent = nxMfN(3 + (n - 3) * q * q * q); q < 1 ? nxMf.raf = requestAnimationFrame(loop) : nxMfFx("sting"); };
      nxMf.raf = requestAnimationFrame(loop);
      nxMfLater(() => nxMfSolved(""), 5200);
    }, 2600);
  },
  auto() { const go = () => { if (this.end) return; this.ask && this.pick(this.at); nxMfLater(go, 600); }; go(); },
};

// The Fastest Hand: a bell, three steps to buy, and the robot that does it all in a second and a half
const nxMfS1 = v => v.toFixed(1).replace(".", nxV3T(".", ","));      // a clock always shows its decimal
nxMfScenes.robot = {
  start(c, box) {
    const R = nxMfAll(c).filter(r => r.stx && r.late <= 20), T = nxV3T, best = R.reduce((a, r) => r.net > a.net ? r : a), S = [...R].sort((a, b) => a.net - b.net);
    this.c = c; this.L = [S[S.length >> 1], S[S.length * .9 | 0], best]; this.k = 0; this.won = 0; this.st = "idle";       // a typical one, a good one and its best one
    box.innerHTML = `<div class="nxmf-duel"><div class="nxmf-sign"><small></small><strong></strong></div>
      <div class="you"><small>${T("YOU", "VOCÊ")}</small><b class="sec"></b><div class="pad" aria-live="polite"></div></div>
      <div class="bell" aria-hidden="true"><svg viewBox="0 0 60 64"><path d="M30 6 C16 6 12 18 12 30 C12 42 6 46 6 50 H54 C54 46 48 42 48 30 C48 18 44 6 30 6 Z" fill="#d99f48" stroke="#3b2812" stroke-width="3"/><circle cx="30" cy="56" r="6" fill="#8a5a2a" stroke="#3b2812" stroke-width="2"/></svg><i></i></div>
      <div class="bot"><small>${T("ROBOT", "ROBÔ")} ${nxDvShort(c.wallet)}</small><b class="sec"></b><div class="pad"><svg viewBox="0 0 120 96" aria-hidden="true"><path d="M60 14 V4" stroke="#b9a680" stroke-width="4"/><circle class="lt" cx="60" cy="5" r="5"/><rect x="26" y="14" width="68" height="46" rx="9" fill="#5c4a30" stroke="#b9a680" stroke-width="3"/><circle class="ey" cx="46" cy="36" r="7"/><circle class="ey" cx="74" cy="36" r="7"/><path d="M44 51 H76" stroke="#b9a680" stroke-width="4"/><path d="M34 66 H86 L94 94 H26 Z" fill="#46371f" stroke="#b9a680" stroke-width="3"/></svg><em></em></div></div>
      <p class="ms" aria-live="polite"></p></div>`;
    box.onclick = e => { const b = e.target.closest("[data-mfdl]"); b && this.tap(b.dataset.mfdl, b); };
    this.bar();
    this.ready();
    nxMfSay("duel_open");
  },
  q(s) { return nxMfBox().querySelector(s); },
  bar() { nxMfCtl(`<span class="nxmf-stn w">${nxV3T("YOU", "VOCÊ")} <b>${this.won}</b> × <b class="r">${this.k - this.won}</b> ${nxV3T("ROBOT", "ROBÔ")}</span>`); },
  btn(k, l, at = 1) { this.q(".you .pad").innerHTML = `<button class="nxmf-big s${at}" data-mfdl="${k}" type="button">${l}</button>`; },
  ready() {
    const T = nxV3T;
    this.st = "idle";
    this.q(".nxmf-duel").className = "nxmf-duel";
    this.q(".nxmf-sign small").textContent = T(`DRAW ${this.k + 1} OF 3`, `DUELO ${this.k + 1} DE 3`);
    this.q(".nxmf-sign strong").textContent = "?";
    this.q(".you .sec").textContent = this.q(".bot .sec").textContent = nxMfS1(0);
    this.q(".bot em").textContent = "";
    this.q(".ms").textContent = T("When the bell rings a token is born. Buy it: three taps.", "Quando o sino tocar, nasce um token. Compre: são três toques.");
    this.btn("go", T("I'M READY", "ESTOU PRONTO"));
  },
  tap(k, b) {
    const T = nxV3T;
    if (k === "go") {
      this.st = "wait";
      this.btn("wait", T("WAIT FOR THE BELL…", "ESPERE O SINO…"));
      const n = this.n = (this.n || 0) + 1;
      return void nxMfLater(() => this.st === "wait" && n === this.n && this.ring(), 1100 + Math.random() * 1900);
    }
    if (k === "wait") { this.st = "idle"; this.n++; nxMfFx("card"); this.q(".ms").textContent = T("Too early. There is nothing to buy yet.", "Cedo demais. Ainda não tem o que comprar."); return void nxMfLater(() => this.ready(), 1300); }
    if (k === "next") { this.ready(); return this.tap("go"); }
    if (this.st !== "run") return;
    nxMfFx("card");
    this.s++;
    this.s < 3 ? this.step() : this.mine();
  },
  step() {
    const r = this.r, T = nxV3T, at = [0, 1, 2].filter(x => x !== this.last)[Math.random() * 2 | 0];
    this.last = at;
    this.btn("s" + this.s, [T("1 · OPEN ", "1 · ABRIR ") + nxMfSym(r.s), T("2 · TYPE THE AMOUNT", "2 · PÔR O VALOR"), T("3 · SIGN", "3 · ASSINAR")][this.s], at);
    this.q(".you .nxmf-big").focus({preventScroll: true});
  },
  ring() {
    const r = this.r = this.L[this.k], T = nxV3T, bot = r.late / 10, t0 = this.t0 = performance.now(), sc = nxMf.sc, D = this.q(".nxmf-duel");
    this.st = "run"; this.s = 0; this.me = null; this.done = 0; this.last = 1;
    nxMfFx("found");
    D.classList.add("ring");
    this.q(".nxmf-sign strong").innerHTML = nxMfSym(r.s);
    this.q(".nxmf-sign small").textContent = T("JUST LAUNCHED", "ACABOU DE LANÇAR");
    this.q(".ms").textContent = "";
    this.step();
    const loop = now => {
      if (nxMf.sc !== sc || !nxMf.on || t0 !== this.t0) return;
      const t = (now - t0) / 1000;
      this.q(".bot .sec").textContent = nxMfS1(Math.min(t, bot));
      if (this.me == null) this.q(".you .sec").textContent = nxMfS1(t);
      if (!this.done && t >= bot) { this.done = 1; D.classList.add("shot"); this.q(".bot em").textContent = T("BOUGHT", "COMPROU"); nxMfFx("sting"); this.me != null && this.over(); }
      if (this.me == null && t > 20) { this.mine(1); }
      if (!this.done || this.me == null) nxMf.raf = requestAnimationFrame(loop);
    };
    nxMf.raf = requestAnimationFrame(loop);
  },
  mine(late) {
    this.me = (performance.now() - this.t0) / 1000;
    this.q(".you .sec").textContent = nxMfS1(this.me);
    this.q(".you .pad").innerHTML = `<em>${late ? nxV3T("NOT YET", "AINDA NÃO") : nxV3T("BOUGHT", "COMPROU")}</em>`;
    this.done && this.over();
  },
  over() {
    const r = this.r, T = nxV3T, win = this.me < r.late / 10;
    this.st = "end"; this.k++; win && this.won++;
    this.bar();
    this.q(".nxmf-duel").classList.add(win ? "w" : "l");
    this.q(".ms").innerHTML = T(`${win ? "You were faster. " : ""}The robot bought at <b>${nxMfN(r.late / 10, 1)} s</b> and sold everything <b>${nxMfSec(r.ss)}</b> later: <b>${nxMfSgn(r.net)}</b>. ${nxMfTx(r.htx, "BUY")} ${nxMfTx(r.stx, "SALE")}`,
      `${win ? "Você foi mais rápido. " : ""}O robô comprou aos <b>${nxMfN(r.late / 10, 1)} s</b> e vendeu tudo <b>${nxMfSec(r.ss)}</b> depois: <b>${nxMfSgn(r.net)}</b>. ${nxMfTx(r.htx, "COMPRA")} ${nxMfTx(r.stx, "VENDA")}`);
    if (this.k < 3) { nxMfSay(win ? "duel_win" : "duel_lose"); return void nxMfLater(() => { this.btn("next", T("NEXT DRAW ›", "PRÓXIMO DUELO ›")); this.bot && this.tap("next"); }, 900); }
    nxMfRec(this.won);
    nxMfSay("duel_all", () => nxMfLater(() => nxMfSolved(""), 1600));
  },
  auto() {                      // the demonstration plays with a quick human hand
    this.bot = 1;
    const go = () => { if (this.k >= 3) return; const b = this.q("[data-mfdl]"); if (b && b.dataset.mfdl !== "wait") this.tap(b.dataset.mfdl, b); nxMfLater(go, this.st === "run" ? 720 : 1100); };
    go();
  },
};

// The Namesakes: a police line-up. All of them wear the same name; the witness only remembers the end of the address
const nxMfSusSvg = i => { const h = [0, 9, -6, 5, -10, 3, 12, -3, 7, -8, 1, -5][i % 12], f = ["#1b130b", "#20170d", "#170f08"][i % 3]; return `<svg viewBox="0 0 100 130" preserveAspectRatio="xMidYMax meet" aria-hidden="true"><g transform="translate(0 ${10 + h})"><path d="M8 130 C8 88 26 76 42 73 L42 62 H58 L58 73 C74 76 92 88 92 130 V160 H8 Z" fill="${f}"/><ellipse cx="50" cy="47" rx="16" ry="20" fill="${f}"/><path d="M30 34 C28 8 40 6 50 10 C60 6 72 8 70 34 Z" fill="${f}"/><rect x="30" y="27" width="40" height="7" fill="#7c0f1a"/><ellipse cx="50" cy="36" rx="31" ry="6" fill="${f}"/></g></svg>`; };
nxMfScenes.twins = {
  start(c, box) {
    const T = nxV3T, real = this.real = c.rows.find(r => r.t === c.token), g = c.rows.filter(r => r.g === real.g);
    for (let i = g.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [g[i], g[j]] = [g[j], g[i]]; }
    this.c = c; this.g = g; this.bad = 0; this.ok = 0;
    box.innerHTML = `<div class="nxmf-lup"><div class="nxmf-tgt"><small>${T("WHAT THE WITNESS REMEMBERS", "O QUE A TESTEMUNHA LEMBRA")}</small><span>${T("The address of the real", "O endereço do verdadeiro")} ${nxMfSym(real.s)} ${T("ends in", "termina em")}</span><strong>${real.t.slice(-4)}</strong></div>
      <div class="wall">${g.map((r, i) => `<button class="nxmf-sus" data-mfsus="${i}" type="button" aria-label="${T("Suspect", "Suspeito")} ${i + 1}: ${nxMfSym(r.s)}">${nxMfSusSvg(i)}<span class="pl"><b>${nxMfSym(r.s)}</b><i>${r.t.slice(0, 6)}…<u>${r.t.slice(-4)}</u></i></span></button>`).join("")}</div></div>`;
    box.onclick = e => { const b = e.target.closest("[data-mfsus]"); b && this.pick(b); };
    this.bar();
    nxMfSay("twin_open");
  },
  bar() { nxMfCtl(`<span class="nxmf-stn w">${nxV3T("Tap one to read its address.", "Toque num para ler o endereço.")}${this.bad ? ` ${nxV3T("COPIES", "CÓPIAS")} <b class="r">${this.bad}</b>` : ""}</span>`); },
  pick(b) {
    if (this.ok || b.classList.contains("on")) return;
    const r = this.g[+b.dataset.mfsus];
    b.classList.add("on");
    if (r !== this.real) { this.bad++; this.bar(); nxMfFx("card"); return void ((this.bad === 1 || this.bad % 3 === 0) && nxMfSay("twin_miss")); }
    this.ok = 1;
    nxMfRec(this.bad);
    nxMfFx("found");
    b.classList.add("hit");
    nxMfBox().querySelector(".nxmf-lup").classList.add("found");
    const sum = this.g.filter(x => x !== r).reduce((a, x) => a + ((x.mkt || {}).v24 || 0), 0), T = nxV3T;
    nxMfCtl(`<span class="nxmf-stn w">${T(`This one traded <b>US$ ${nxMfN(r.mkt.v24)}</b> in 24 hours. The other ${this.g.length - 1} together, US$ ${nxMfN(sum)}.`, `Este negociou <b>US$ ${nxMfN(r.mkt.v24)}</b> em 24 horas. Os outros ${this.g.length - 1} somados, US$ ${nxMfN(sum)}.`)}</span>${nxMfTx(r.tx)}`);
    nxMfSay("twin_found", () => nxMfLater(() => nxMfSolved("twin_all"), 2200));
  },
  auto() {
    const L = [...nxMfBox().querySelectorAll(".nxmf-sus:not(.on)")], hit = L.find(b => this.g[+b.dataset.mfsus] === this.real), S = L.filter(b => b !== hit).slice(0, 3).concat(hit);
    const go = () => { const b = S.shift(); if (!b) return; this.pick(b); nxMfLater(go, 750); };
    go();
  },
};

// The Coin in the Bread: six slices. Each cut moves the clock along the real sales of the launcher; the visitor can leave the table
nxMfScenes.bread = {
  start(c, box) {
    const T = nxV3T, n = 6, R = 132, w = 2 * Math.PI / n, at = (r, a) => `${(r * Math.cos(a)).toFixed(1)} ${(r * Math.sin(a)).toFixed(1)}`;
    this.c = c; this.m = nxMfAll(c).find(r => r.t === c.token); this.k = 0; this.end = 0;
    this.cum = c.sales.reduce((a, s) => (a.push([s[0], (a.length ? a[a.length - 1][1] : 0) + s[1], (a.length ? a[a.length - 1][2] : 0) + s[3], s[4]]), a), []);
    const slice = i => { const a = -Math.PI / 2 + i * w, b = a + w, q = a + w / 2;
      return `<g class="sl" data-mfsl="${i}" tabindex="0" role="button" aria-label="${T("Slice", "Fatia")} ${i + 1}" style="--x:${(Math.cos(q) * 34).toFixed(1)}px;--y:${(Math.sin(q) * 34).toFixed(1)}px"><path class="cr" d="M0 0 L${at(R, a)} A${R} ${R} 0 0 1 ${at(R, b)} Z"/><path class="tp" d="M${at(16, q)} L${at(R - 13, a + .1)} A${R - 13} ${R - 13} 0 0 1 ${at(R - 13, b - .1)} Z"/><path class="sc" d="M${at(58, q - .26)} Q${at(82, q)} ${at(58, q + .26)} M${at(88, q - .24)} Q${at(114, q)} ${at(88, q + .24)}"/></g>`; };
    box.innerHTML = `<div class="nxmf-brd"><div class="nxmf-tgt"><small>${nxMfSym(c.s)} · ${nxMfWhen(this.m.ts)} UTC</small><strong>0 s</strong><span></span></div>
      <svg class="lf" viewBox="-190 -178 380 356" role="group" aria-label="${T("A bread cut in six", "Um pão cortado em seis")}"><ellipse cy="14" rx="178" ry="160" class="pt"/><ellipse cy="10" rx="150" ry="136" class="pi"/><g class="co"><circle r="25"/><circle r="18"/><path d="M-8 8 L8 -8 M-8 -8 L8 8"/></g>${Array.from({length: n}, (_v, i) => slice(i)).join("")}</svg>
      <p class="ms" aria-live="polite"></p><button class="nxmf-big" data-mflv type="button">${T("LEAVE THE TABLE", "SAIR DA MESA")}</button></div>`;
    box.onclick = e => { if (e.target.closest("[data-mflv]")) return this.leave(); const g = e.target.closest("[data-mfsl]"); g && this.cut(g); };
    box.onkeydown = e => { const g = (e.key === "Enter" || e.key === " ") && e.target.closest("[data-mfsl]"); if (g) { e.preventDefault(); this.cut(g); } };
    this.show(null);
    this.q(".ms").innerHTML = T("There is a coin inside, and it is worth a fifth of the bread. Cut a slice.", "Tem uma moeda aí dentro, e ela vale um quinto do pão. Corte uma fatia.");
    this.bar();
    nxMfSay("bread_open");
  },
  q(s) { return nxMfBox().querySelector(s); },
  bar() { nxMfCtl(`<span class="nxmf-stn w">${nxV3T("SLICES", "FATIAS")} <b>${this.k}</b> / 6</span>`); },
  show(x) {                     // x = [second, % sold so far, dollars so far, transaction]
    const T = nxV3T, left = Math.max(0, this.m.got - (x ? x[1] : 0));
    this.q(".nxmf-tgt strong").textContent = (x ? x[0] : 0) + " s";
    this.q(".nxmf-tgt span").textContent = left < .01 ? T("the baker has nothing left", "o padeiro não tem mais nada") : T(`the baker holds ${nxMfN(left, 1)}%`, `o padeiro segura ${nxMfN(left, 1)}%`);
  },
  cut(g) {
    if (this.end || g.classList.contains("on")) return;
    const T = nxV3T, x = this.cum[Math.ceil(this.cum.length * ++this.k / 6) - 1];
    g.classList.add("on");
    nxMfFx("card");
    this.bar();
    this.show(x);
    this.q(".ms").innerHTML = T(`No coin. By second <b>${x[0]}</b> the baker had sold <b>${nxMfN(x[1], 1)}%</b> for <b>US$ ${nxMfN(x[2])}</b>. ${nxMfTx(x[3])}`, `Sem moeda. Até o segundo <b>${x[0]}</b>, o padeiro já tinha vendido <b>${nxMfN(x[1], 1)}%</b> por <b>US$ ${nxMfN(x[2])}</b>. ${nxMfTx(x[3])}`);
    if (this.k < 6) return void ((this.k === 1 || this.k === 4) && nxMfSay("bread_miss"));
    this.end = 1;
    nxMfRec(6);
    this.close("bread_none");
  },
  leave() {
    if (this.end) return;
    this.end = 1;
    nxMfRec(this.k);
    const T = nxV3T, x = this.cum[this.cum.length - 1];
    nxMfFx("found");
    this.show(x);
    this.q(".ms").innerHTML = T(`Good call. At second <b>${x[0]}</b> the coin was already sold, for <b>US$ ${nxMfN(x[2])}</b>. ${nxMfTx(x[3])}`, `Boa. No segundo <b>${x[0]}</b> a moeda já estava vendida, por <b>US$ ${nxMfN(x[2])}</b>. ${nxMfTx(x[3])}`);
    this.close("bread_left");
  },
  close(line) {                 // the empty place of the coin, and then all the breads of the same oven
    this.q(".nxmf-brd").classList.add("done");
    nxMfSay(line);
    nxMfLater(() => {
      const b = nxMfBox(), s = b.querySelector(".nxmf-tgt strong"), t0 = performance.now(), sc = nxMf.sc, n = nxMfAll(this.c).length;
      nxMfSay("bread_all");
      b.querySelector(".nxmf-brd").classList.add("sum");
      b.querySelector(".nxmf-tgt small").textContent = nxV3T("TOKENS LAUNCHED BY THE SAME WALLET", "TOKENS LANÇADOS PELA MESMA CARTEIRA");
      b.querySelector(".nxmf-tgt span").textContent = nxV3T("it kept none of them", "não guardou nenhum");
      const loop = now => { if (nxMf.sc !== sc || !nxMf.on) return; const q = nxMfStill() ? 1 : Math.min(1, Math.max(0, (now - t0) / 2400)); s.textContent = nxMfN(Math.round(1 + (n - 1) * q * q * q)); q < 1 ? nxMf.raf = requestAnimationFrame(loop) : nxMfFx("sting"); };
      nxMf.raf = requestAnimationFrame(loop);
      nxMfLater(() => nxMfSolved(""), 5000);
    }, 3400);
  },
  auto() { const L = [...nxMfBox().querySelectorAll(".sl:not(.on)")], go = () => { const g = L.shift(); if (!g || this.end) return; this.cut(g); nxMfLater(go, 900); }; go(); },
};
