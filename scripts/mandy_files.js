// ---- MANDY FILES (22/12/2026). Owner: "uma página que exponha o farmer, tipo um mandy files … como um caso fechado, no estilo
// detetive; enquanto não tiver red flags o caso fica aberto"; "pode ser diário, os casos em destaque; no outro dia mais casos ou
// continuar um deles"; "vamos substituir o NEXORA CABALS pelo Mandy Files … vários casos, todos com nomes diferentes, interações
// únicas, simples de entender … a Mandy como detetive … a estética de máfia dos filmes antigos".
// Full screen (menu 03, nexorapons.app/mandyfiles, the dev map and the radar list): the office = the file of the day + the open cases
// (tokens of the live list, no red flag so far); a case = a scene to play (nxMfScenes, one of its own per case), then the
// board with every launch, the stamp, the conclusion, the evidence and the whole file with every transaction.
// Data: scripts/radar/case_files.py → assets/mf.<hash>.json (scripts/mandy_files.py), downloaded when the page opens. Only
// facts read on the chain; what is not known is written in each case. This file goes before dev_wallet.js: its Escape handler
// must run before the one of the dev map. Sound: mandy_files_sound.js; prize and poster: mandy_files_win.js. Mandy uses the voice code of the dev map (NXDVM.root / NXDVM.pic).
const nxMf = {on: false, d: null, id: null, sel: null, seen: 0, st: 0, run: 0, k: 0, tm: 0, raf: 0, opener: null, rs: 0, sc: null,
  done: (() => { try { return JSON.parse(localStorage.getItem("nx_mf") || "{}") || {}; } catch (e) { return {}; } })()};
const nxMfN = (v, d = 0) => nxV3Num(v, d);
const nxMfEth = v => nxMfN(v, v >= 1 ? 2 : 4) + " ETH";
const nxMfExp = () => { const c = nxMf.d && nxMfC(); return c && c.chain === "base" ? "https://basescan.org" : "https://robinhoodchain.blockscout.com"; };   // the explorer of the chain of the case that is open
const nxMfTx = (h, label = "TX") => h ? `<a href="${nxMfExp()}/tx/${_(h)}" target="_blank" rel="noopener noreferrer">${label} ↗</a>` : "";
const nxMfAd = a => `<a class="ad" href="${nxMfExp()}/address/${_(a)}" target="_blank" rel="noopener noreferrer">${nxDvShort(a)}</a>`;
const nxMfSym = s => "$" + _(String(s).replace(/^\$/, ""));
function nxMfSec(s) {
  if (!Number.isFinite(s)) return "—";
  if (s < 90) return nxMfN(s, s < 10 ? 1 : 0) + " s";
  if (s < 5400) return Math.round(s / 60) + " min";
  return nxMfN(s / 3600, 1) + " h";
}
function nxMfMed(a) { const s = a.filter(Number.isFinite).sort((x, y) => x - y); return s.length ? s[s.length >> 1] : NaN; }

// ---- entry points
// The announcement of a case, one format for all of them (owner, 24/12/2026: "isso ficou incrível, o anúncio do filme dentro do site;
// padronize isso e sempre deixe o caso mais relevante em evidência"). nxV3.mf.b = the most relevant cases, weighed by the build
// (mandy_files.relevance); a case that stops moving loses half a point a day here, so the first place changes hands by itself.
const nxMfAds = () => { const B = nxV3.mf && nxV3.mf.b || [], now = Date.parse(nxMfToday()), w = b => b.w - .5 * Math.max(0, (now - Date.parse(b.d)) / 864e5); return [...B].sort((x, y) => w(y) - w(x) || (y.id > x.id ? 1 : -1)); };
function nxMfAdBar(b, k = "data-mf") {   // the strip: home page and office
  const T = nxV3T;
  return `<button class="nxmf-bar x" ${k}="${b.id}" type="button"${k === "data-mf" ? ` aria-haspopup="dialog"` : ""}>${b.e ? `<img src="${b.e}" alt="" loading="lazy" decoding="async">` : ""}<span class="tx"><small>MANDY FILES · ${T("CASE", "CASO")} ${b.id} · ${b.o ? T("OPEN", "ABERTO") : T("CLOSED", "FECHADO")}${b.film ? "" : nxMfSeal(b)}</small><b>${_(nxV3T(...b.n))}</b><span>${_(nxV3T(...b.h))}</span></span><em>${b.film ? T("WATCH THE FILM ›", "VER O FILME ›") : nxMfLocked(b) ? T("SEE THE PREVIEW ›", "VER A PRÉVIA ›") : T("OPEN THE CASE ›", "ABRIR O CASO ›")}</em></button>`;
}
function nxMfBill() {            // the big one, on the desk of the office
  const b = nxMfAds()[0], T = nxV3T;
  return b ? `<button class="nxmf-bill" data-mfc="${b.id}" type="button"><img src="${b.c}" alt="" decoding="async"><span class="tx"><small><i>${b.o ? T("OPEN", "ABERTO") : T("CLOSED", "FECHADO")}</i> ${T("CASE", "CASO")} ${b.id} · ${_(nxV3T(...b.t))}</small><strong>${_(nxV3T(...b.n))}</strong><span>${_(nxV3T(...b.h))}</span><em>${b.film ? "▶ " + T("WATCH THE FILM AND READ THE FILE", "VER O FILME E LER O DOSSIÊ") : nxMfLocked(b) ? T("SEE THE PREVIEW", "VER A PRÉVIA") : T("PLAY THE SCENE AND READ THE FILE", "JOGAR A CENA E LER O DOSSIÊ")}</em></span>${nxMfSeal(b)}</button>` : "";
}
function nxMfBar() {             // on top of the radar list: the most relevant case of the moment
  if (!nxV3.mf) return "";
  const b = nxMfAds()[0];
  if (b) return nxMfAdBar(b);
  return `<button class="nxmf-bar" data-mf type="button" aria-haspopup="dialog"><b>Mandy Files</b><span>${nxV3.mf.n} ${nxV3T("cases on the table, new ones every day: play the scene, find the culprit", "casos na mesa, novos todo dia: jogue a cena, ache o culpado")}</span><em>${nxV3T("ENTER ›", "ENTRAR ›")}</em></button>`;
}
function nxMfChip(bad) {        // in the dev map: the case of this token
  if (!nxV3.mf) return "";
  return `<button class="nxdv-chip nxmf-chip ${bad ? "closed" : "open"}" data-mf type="button">${bad ? nxV3T("CASE CLOSED", "CASO FECHADO") : nxV3T("CASE OPEN · NO RED FLAG SO FAR", "CASO ABERTO · SEM RED FLAG ATÉ AGORA")}</button>`;
}
function nxMfCaseBtn() {
  return nxV3.mf ? `<button class="nxdv-cs nxmf-cs" data-mf type="button"><b>MANDY FILES ›</b><span>${nxV3T("the full cases", "os casos completos")}</span></button>` : "";
}

// ---- what each case says (numbers from the data)
function nxMfCase(c) { const x = nxMfCase0(c); return c.end && c.end.k ? nxMfLast(c, x) : x; }       // c.end.k: a case closed with a last reading of its own (26/12/2026: 001, 003, 004, 005). nxMfLast: mandy_files_book.js
function nxMfCase0(c) {
  if (nxMfKinds[c.kind]) return nxMfKinds[c.kind].say(c);
  const R = c.rows, T = nxV3T;
  if (c.kind === "hub") {
    const m = c.money, loop = R.filter(r => r.path.length), back = R.filter(r => r.back), both = R.filter(r => r.path.length || r.back), ss = R.map(r => r.ss).filter(Number.isFinite);
    const same = loop.filter(r => r.path[0][2] >= .98 * r.path[r.path.length - 1][2]).length, spent = m.launch + m.buyEth, clean = R.filter(r => r.path.length && r.back)[0] || loop[0] || R[0], days = Math.ceil((R[R.length - 1].ts - R[0].ts) / 86400);
    const whole = R.filter(r => r.pct >= .99 * r.got).length;
    return {
      name: T("The Boss", "O Chefão"), title: T(`${R.length} devs, one pocket`, `${R.length} devs, um bolso só`), act: T("FOLLOW THE MONEY", "SIGA O DINHEIRO"),
      line: T(`${R.length} devs launched one token each and handed the bag to the same wallet. It sold in seconds.`, `${R.length} devs lançaram um token cada e entregaram tudo à mesma carteira. Ela vendeu em segundos.`),
      subj: c.wallet, next: T("The wallet is still active. I follow the ETH of the devs whose trail did not close.", "A carteira continua ativa. Sigo o ETH dos devs em que o rastro ainda não fechou."),
      stats: [[R.length, T("throwaway devs", "devs descartáveis")], [days + T(" days", " dias"), T("from first to last launch", "do primeiro ao último lançamento")],
        [nxMfSec(Math.min(...ss)) + " – " + nxMfSec(Math.max(...ss)), T("from getting the bag to selling it", "entre receber e vender")], [both.length, T("devs with an ETH trail to it", "devs com rastro de ETH até ela")]],
      ex: [
        [T("The bag always goes to the same wallet", "O pacote vai sempre para a mesma carteira"), T(`${R.length} creators sent it the token they had just launched, ${whole} of them everything they had. It sold ${nxMfSec(Math.min(...ss))} to ${nxMfSec(Math.max(...ss))} later.`,
          `${R.length} criadores mandaram para ela o token que tinham acabado de lançar, ${whole} deles tudo o que tinham. Ela vendeu de ${nxMfSec(Math.min(...ss))} a ${nxMfSec(Math.max(...ss))} depois.`), R[R.length - 1].htx],
        [T("It pays for the launches", "É ela quem paga os lançamentos"), T(`In ${loop.length} launches ETH left this wallet minutes before, went through a bridge wallet and reached the dev. In ${same} of them, the same amount in and out.`,
          `Em ${loop.length} lançamentos saiu ETH desta carteira minutos antes, passou por uma carteira-ponte e chegou ao dev. Em ${same} deles, o mesmo valor entrou e saiu da ponte.`), clean.path[0] && clean.path[0][3]],
        [T("The change comes back", "O troco volta"), T(`${back.length} devs sent the ETH that was left back to it right after handing over the token.`, `${back.length} devs mandaram de volta o ETH que sobrou logo depois de entregar o token.`), back[0] && back[0].back[1]],
        [T("It also buys its own tokens", "Ela também compra os próprios tokens"), T(`${m.buys} buys, ${nxMfEth(m.buyEth)}, in tokens of these same devs.`, `${m.buys} compras, ${nxMfEth(m.buyEth)}, em tokens desses mesmos devs.`), null],
      ],
      verdict: T(`One operation. Many tokens, many throwaway wallets, the same cash register. It did not get rich on these sales: about ${nxMfEth(spent)} went into launches and buys, ${nxMfEth(m.saleEth)} came back. It reads like planting many and waiting for one to take off.`,
        `Uma operação só. Muitos tokens, muitas carteiras descartáveis, o mesmo caixa. Ela não ficou rica com essas vendas: entraram cerca de ${nxMfEth(spent)} em lançamentos e compras, voltaram ${nxMfEth(m.saleEth)}. Parece plantar muitos e esperar um subir.`),
      unk: [T("Who owns the wallet. An address is not a name.", "Quem é o dono da carteira. Endereço não é nome."),
        T(`In ${R.length - both.length} of the ${R.length}, the ETH trail of the 15 minutes before the launch did not reach this wallet. The bag did.`, `Em ${R.length - both.length} dos ${R.length}, o rastro de ETH dos 15 minutos antes do lançamento não chegou até ela. O pacote chegou.`),
        T("Creator fees paid by the launchpad are not in the ETH totals.", "As taxas de criador pagas pelo launchpad não entram nas contas de ETH.")],
      lesson: T("Looking only at the dev's wallet is not enough. Look at where the token went.", "Olhar só a carteira do dev não basta. Veja para onde o token foi."),
    };
  }
  if (c.kind === "clones") {
    const main = R.find(r => r.t === c.token), sold = R.filter(r => r.sold > 0), fast = sold.filter(r => r.ss <= 180), devs = new Set(R.map(r => r.dev)).size, min = Math.round((R[R.length - 1].ts - R[0].ts) / 60);
    return {
      name: T("Nineteen Seconds", "Dezenove Segundos"), title: T(`The dev sold ${nxMfN(main.sold)}% before anyone noticed`, `O dev vendeu ${nxMfN(main.sold)}% antes de alguém notar`), act: T("RACE THE CLOCK", "CORRA CONTRA O RELÓGIO"),
      line: T(`${nxMfSym(main.s)} was launched ${R.length} times in ${min} minutes. In ${sold.length} of them the dev sold.`, `${nxMfSym(main.s)} foi lançado ${R.length} vezes em ${min} minutos. Em ${sold.length} deles o dev vendeu.`),
      subj: c.dev, 
      stats: [[nxMfN(main.sold, 1) + "%", T("of the supply, sold at once", "da oferta, vendidos de uma vez")], [nxMfN(main.ss) + " s", T("after the launch", "depois do lançamento")],
        [R.length, T(`tokens with the same name in ${min} min`, `tokens com o mesmo nome em ${min} min`)], [sold.length, T("where the dev sold", "em que o dev vendeu")]],
      ex: [
        [T("Almost half of the supply at the launch", "Quase metade da oferta no lançamento"), T(`The dev paid ${nxMfEth(main.eth)} and got ${nxMfN(main.got, 2)}% in the launch transaction itself.`, `O dev pagou ${nxMfEth(main.eth)} e recebeu ${nxMfN(main.got, 2)}% na própria transação de lançamento.`), main.tx],
        [T("Everything out in one sale", "Tudo para fora numa venda só"), T(`${nxMfN(main.ss, 1)} seconds later he sold it all for ${nxMfEth(c.saleEth)}.`, `${nxMfN(main.ss, 1)} segundos depois ele vendeu tudo por ${nxMfEth(c.saleEth)}.`), main.stx],
        [T("A name copied again and again", "Um nome copiado sem parar"), T(`${R.length} launches by ${devs} wallets in ${min} minutes. In ${fast.length} the first sale of the dev came within 3 minutes.`, `${R.length} lançamentos de ${devs} carteiras em ${min} minutos. Em ${fast.length} a primeira venda do dev veio em até 3 minutos.`), null],
      ],
      verdict: T("The dev sold everything. Whoever bought in those seconds was left holding a token whose dev was already gone.", "O dev vendeu tudo. Quem comprou nesses segundos ficou com um token cujo dev já tinha ido embora."),
      unk: [T("Whether the wallets belong to the same person: no link between them was checked.", "Se as carteiras são da mesma pessoa: nenhuma ligação entre elas foi checada."),
        T(`He did not profit on this sale: ${nxMfEth(main.eth)} in, ${nxMfEth(c.saleEth)} out.`, `Ele não lucrou nesta venda: entraram ${nxMfEth(main.eth)}, saíram ${nxMfEth(c.saleEth)}.`)],
      lesson: T("The same name says nothing. Check the contract address, always.", "O mesmo nome não diz nada. Confira o endereço do contrato, sempre."),
    };
  }
  if (c.kind === "serial") {
    const all = R.filter(r => r.sold >= .99 * r.got && r.got > 0), ss = R.map(r => r.se), days = Math.ceil((R[R.length - 1].ts - R[0].ts) / 86400), eth = R.reduce((a, r) => a + r.eth, 0), fast = R.reduce((a, r) => r.se < a.se ? r : a), slow = R.reduce((a, r) => r.se > a.se ? r : a), min1 = R.filter(r => r.se <= 60).length;
    return {
      name: T("The Repeat Offender", "O Reincidente"), title: T(`${R.length} tokens, and he kept none`, `${R.length} tokens, e ele não guardou nenhum`), act: T("TURN THE CARDS", "VIRE AS FICHAS"),
      line: T(`One wallet launched ${R.length} tokens in ${days} days and sold everything in ${all.length} of them.`, `Uma carteira lançou ${R.length} tokens em ${days} dias e vendeu tudo em ${all.length} deles.`),
      subj: c.wallet, next: T("If he launches again, the token goes into this file.", "Se ele lançar de novo, o token entra neste arquivo."),
      stats: [[R.length, T(`tokens in ${days} days`, `tokens em ${days} dias`)], [all.length, T("sold to zero", "vendidos até zerar")], [nxMfSec(nxMfMed(ss)), T("typical time to be out", "tempo típico para sair")], [min1, T("gone within a minute", "zerados em até um minuto")]],
      ex: [
        [T("The fastest exit", "A saída mais rápida"), T(`${nxMfSym(fast.s)}: all ${nxMfN(fast.sold, 2)}% sold ${nxMfSec(fast.se)} after the launch.`, `${nxMfSym(fast.s)}: os ${nxMfN(fast.sold, 2)}% vendidos ${nxMfSec(fast.se)} depois do lançamento.`), fast.stx],
        [T("The slowest one", "A mais demorada"), T(`${nxMfSym(slow.s)}: ${nxMfSec(slow.se)}. That is as patient as he gets.`, `${nxMfSym(slow.s)}: ${nxMfSec(slow.se)}. É o máximo de paciência que ele teve.`), slow.stx],
        [T("Always the same recipe", "Sempre a mesma receita"), T(`He buys ${nxMfN(Math.min(...R.map(r => r.got)), 1)}% to ${nxMfN(Math.max(...R.map(r => r.got)), 1)}% inside the launch itself. ${nxMfEth(eth)} spent in all.`, `Compra de ${nxMfN(Math.min(...R.map(r => r.got)), 1)}% a ${nxMfN(Math.max(...R.map(r => r.got)), 1)}% dentro do próprio lançamento. ${nxMfEth(eth)} gastos no total.`), R[0].tx],
      ],
      verdict: T(`No token of this wallet was ever a project. ${all.length} out of ${R.length} ended with the dev at zero.`, `Nenhum token desta carteira foi um projeto. ${all.length} de ${R.length} terminaram com o dev zerado.`),
      unk: [T("Who owns the wallet. An address is not a name.", "Quem é o dono da carteira. Endereço não é nome."), T("Whether he made money: what came back from the sales was not added up here.", "Se ele ganhou dinheiro: o que voltou das vendas não foi somado aqui."),
        T("Other wallets he may use.", "Outras carteiras que ele possa usar.")],
      lesson: T("Before the chart, look at how many tokens the dev already launched.", "Antes do gráfico, veja quantos tokens o dev já lançou."),
    };
  }
  if (c.kind === "second") {
    const paid = R.filter(r => r.role === "paid"), bag = R.filter(r => r.role === "bag"), buy = R.filter(r => r.buy), both = paid.find(r => r.own.length), solo = paid.find(r => !r.own.length), ss = bag.map(r => r.ss);
    return {
      name: T("The Partner", "O Sócio"), title: T("The Boss does not work alone", "O Chefão não trabalha sozinho"), act: T("MATCH THE RECEIPTS", "CONFIRA OS RECIBOS"),
      line: T(`It paid ${paid.length} of the Boss's devs, bought ${buy.length} of his tokens and has ${bag.length} devs of its own.`, `Ela pagou ${paid.length} devs do Chefão, comprou ${buy.length} tokens dele e tem ${bag.length} devs próprios.`),
      subj: c.wallet, next: T("I look for more wallets around the Boss.", "Procuro mais carteiras em volta do Chefão."),
      stats: [[paid.length, T("devs of the Boss paid by it", "devs do Chefão pagos por ela")], [buy.length, T("tokens of the Boss it bought", "tokens do Chefão que ela comprou")], [bag.length, T("devs that hand the bag to it", "devs que entregam o pacote a ela")],
        [nxMfSec(Math.min(...ss)) + " – " + nxMfSec(Math.max(...ss)), T("from getting those bags to selling", "entre receber esses pacotes e vender")]],
      ex: [
        ...(both ? [[T("Two wallets, one launch", "Duas carteiras, um lançamento"), T(`${nxMfSym(both.s)}: the Boss sent ${nxMfEth(both.own[0][2])} and this wallet ${nxMfEth(both.path[0][2])} to the same bridge wallet. The dev got ${nxMfEth(both.path[1][2])}: the sum.`,
          `${nxMfSym(both.s)}: o Chefão mandou ${nxMfEth(both.own[0][2])} e esta carteira ${nxMfEth(both.path[0][2])} para a mesma carteira-ponte. O dev recebeu ${nxMfEth(both.path[1][2])}: a soma.`), both.path[0][3]]] : []),
        ...(solo ? [[T("It pays, the Boss collects", "Ela paga, o Chefão recebe"), T(`${nxMfSym(solo.s)}: the ETH of the launch came from here. The bag went to the Boss, who sold it in ${nxMfSec(solo.ss)}.`, `${nxMfSym(solo.s)}: o ETH do lançamento saiu daqui. O pacote foi para o Chefão, que vendeu em ${nxMfSec(solo.ss)}.`), solo.path[0][3]]] : []),
        [T("The same trick, for itself", "O mesmo truque, para si"), T(`${bag.map(r => nxMfSym(r.s)).join(", ")}: the devs handed it the whole bag and it sold.`, `${bag.map(r => nxMfSym(r.s)).join(", ")}: os devs entregaram o pacote inteiro e ela vendeu.`), bag[0] && bag[0].stx],
        [T("It buys the Boss's tokens", "Ela compra os tokens do Chefão"), T(`${buy.length} of them, from ${nxMfSec(Math.min(...buy.map(r => r.buy[1])))} after the launch.`, `${buy.length} deles, a partir de ${nxMfSec(Math.min(...buy.map(r => r.buy[1])))} depois do lançamento.`), buy.reduce((a, r) => r.buy[1] < a.buy[1] ? r : a).buy[2]],
      ],
      verdict: T("The two wallets work on the same launches: one pays, the other collects, and in one of them both paid. The farm of case 001 is bigger than one wallet.", "As duas carteiras trabalham nos mesmos lançamentos: uma paga, a outra recebe, e em um deles as duas pagaram. A fazenda do caso 001 é maior que uma carteira."),
      unk: [T("Whether it is the same person or two people working together.", "Se é a mesma pessoa ou duas pessoas trabalhando juntas."), T("No direct token transfer between the two wallets was found in the days read.", "Nenhuma transferência direta de token entre as duas carteiras foi achada nos dias lidos.")],
      lesson: T("When a wallet pays a launch and another one gets the bag, read both.", "Quando uma carteira paga o lançamento e outra recebe o pacote, leia as duas."),
    };
  }
  const s = R.filter(r => r.sold > 0).sort((a, b) => a.ss - b.ss), one = s[0] || {}, all = s.filter(r => r.now < .01), got = s.reduce((a, r) => a + (r.eth || 0), 0), ns = s.length, many = ns > 1, eoa = R.filter(r => r.k === "eoa"), early = R.filter(r => r.hs <= 300), left = R.filter(r => !(r.sold > 0)), tot = R.reduce((a, r) => a + r.pct, 0);
  const cost = c.eth * (one.sold || 0) / c.got;
  return {
    name: T("Clean Hands", "Mãos Limpas"), title: many ? T(`The dev never sold. ${ns} other wallets did`, `O dev nunca vendeu. Outras ${ns} carteiras venderam`) : T("The dev never sold. Another wallet did", "O dev nunca vendeu. Outra carteira vendeu"), act: T("SEARCH IN THE DARK", "PROCURE NO ESCURO"),
    line: T(`He sold nothing. He passed ${nxMfN(tot)}% of the supply to ${R.length} addresses, and ${many ? ns + " of them" : "one of them"} already sold.`, `Ele não vendeu nada. Passou ${nxMfN(tot)}% da oferta para ${R.length} endereços, e ${many ? ns + " deles já venderam" : "um deles já vendeu"}.`),
    subj: c.dev, next: T(`I keep an eye on the other ${left.length}. If one sells, it goes in here.`, `Continuo de olho nas outras ${left.length}. Se uma vender, entra aqui.`),
    stats: [[c.devSold, T("sales by the dev", "vendas do dev")], [nxMfN(tot) + "%", T(`passed to ${R.length} addresses`, `passados para ${R.length} endereços`)], [early.length, T("of them in the first 5 minutes", "deles nos 5 primeiros minutos")],
      [got ? nxMfEth(got) : "—", many ? T("got by the ones that sold", "recebidos pelas que venderam") : T("got by the one that sold", "recebidos pela que vendeu")]],
    ex: [
      [T("Everything left his wallet", "Tudo saiu da carteira dele"), T(`He bought ${nxMfN(c.got)}% at the launch for ${nxMfEth(c.eth)} and holds ${nxMfN(c.devNow, 2)}% now. Not one sale: only transfers.`, `Comprou ${nxMfN(c.got)}% no lançamento por ${nxMfEth(c.eth)} e hoje segura ${nxMfN(c.devNow, 2)}%. Nenhuma venda: só transferências.`), c.tx],
      [many ? T("The first one to sell", "A primeira a vender") : T("One of the wallets sold", "Uma das carteiras vendeu"), T(`${nxDvShort(one.a)} got ${nxMfN(one.pct)}% ${nxMfSec(one.hs)} after the launch and sold it all at ${nxMfSec(one.ss)} for ${nxMfEth(one.eth || 0)}. That share had cost the dev about ${nxMfEth(cost)}.`,
        `${nxDvShort(one.a)} recebeu ${nxMfN(one.pct)}% ${nxMfSec(one.hs)} depois do lançamento e vendeu tudo aos ${nxMfSec(one.ss)} por ${nxMfEth(one.eth || 0)}. Essa fatia tinha custado ao dev cerca de ${nxMfEth(cost)}.`), one.stx],
      ...(many ? [[T("Others came after", "Outras vieram depois"), T(`${ns} wallets sold so far, ${all.length} of them down to zero. The last sale came ${nxMfSec(s[ns - 1].ss)} after the launch.`, `Até agora ${ns} carteiras venderam, ${all.length} delas até zerar. A última venda veio ${nxMfSec(s[ns - 1].ss)} depois do lançamento.`), s[ns - 1].stx]] : []),
      ...(one.bridge ? [[T("The money left through a bridge", "O dinheiro saiu por uma ponte"), T("The same transaction sent what it got to a bridge marked “solana”. From there the trail leaves this chain.", "A mesma transação mandou o que recebeu para uma ponte marcada “solana”. Dali o rastro sai desta rede."), one.stx]] : []),
    ],
    verdict: T(`The dev's hands are clean, the token's are not. ${left.length} addresses still hold ${nxMfN(left.reduce((a, r) => a + r.now, 0))}% that came from him.`, `As mãos do dev estão limpas, as do token não. ${left.length} endereços ainda seguram ${nxMfN(left.reduce((a, r) => a + r.now, 0))}% que vieram dele.`),
    unk: [T("Whether those wallets are his, or friends', or a giveaway. What is proven is where the tokens came from.", "Se essas carteiras são dele, de amigos ou de um sorteio. O que está provado é de onde os tokens vieram."),
      T(`The other ${left.length} had not sold when this was read.`, `As outras ${left.length} não tinham vendido quando isto foi lido.`)],
    lesson: T("“The dev never sold” is half of the answer. The other half is who got tokens from him.", "“O dev nunca vendeu” é metade da resposta. A outra metade é quem recebeu tokens dele."),
  };
}

// ---- the board: one bubble per launch (or wallet), in time order; REPLAY puts them on it one by one
function nxMfRole(r) {          // case of the second wallet: what it did in this token
  return r.role === "paid" ? nxV3T("paid the launch", "pagou o lançamento") : r.role === "bag" ? nxV3T("got the bag, sold in ", "recebeu o pacote, vendeu em ") + nxMfSec(r.ss) : nxV3T("bought the Boss's token", "comprou o token do Chefão");
}
function nxMfNodes(c) {          // [{r, lab, v (size), cls, tip}]
  if (nxMfKinds[c.kind]) return c.rows.map(r => ({r, ...nxMfKinds[c.kind].node(r)}));
  return c.rows.map(r => c.kind === "spread"
    ? {r, lab: nxDvShort(r.a), sub: nxMfN(r.pct) + "%", v: r.pct * 3, cls: r.sold > 0 ? "sold" : "hold"}
    : {r, lab: nxMfSym(r.s), sub: c.kind === "second" ? (r.role === "paid" ? nxV3T("paid", "pagou") : r.role === "bag" ? nxMfSec(r.ss) : nxMfN(r.buy[0], 2) + "%") : c.kind === "hub" ? nxMfSec(r.ss) : r.sold > 0 ? nxMfSec(r.se) : "—", v: c.kind === "second" ? (r.role === "buy" ? Math.max(.6, r.buy[0]) : r.pct) : c.kind === "hub" ? r.pct : r.got, cls: c.kind === "second" ? {paid: "sold", bag: "hand", buy: "hold"}[r.role] : c.kind === "hub" ? "hand" : r.sold > 0 ? (r.ss <= 180 ? "sold" : "late") : "hold"});
}
function nxMfGrads() {
  return [["hand", "#ecc98c", "#6d4313"], ["sold", "#f0747c", "#7a0c17"], ["late", "#dd9a5c", "#6a3410"], ["hold", "#b9aa8c", "#3a3024"], ["hub", "#f26a70", "#5c0710"], ["pons", "#d9d2a8", "#4c4a22"], ["pool", "#cbb291", "#3c2c1c"]].map(([k, a, b]) =>
    `<radialGradient id="nxmfG-${k}" cx=".34" cy=".28" r=".85"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></radialGradient>`).join("");
}
function nxMfBoard(box) {
  const c = nxMfC(), N = nxMfNodes(c), n = N.length, W = Math.max(300, box.clientWidth), narrow = W < 560;
  const H = narrow ? (c.kind === "clones" ? 420 : n > 24 ? 640 : 540) : Math.max(430, Math.min(540, W * .62)), cx = W / 2, cy = H / 2 - 4;
  let back = "", pts;
  if (c.kind === "clones") {
    const t0 = c.rows[0].ts, t1 = c.rows[n - 1].ts, L = 44, R = 20, B = 40, T0 = 62, y = v => H - B - Math.sqrt(v / 50) * (H - B - T0), x = t => L + (t - t0) / (t1 - t0) * (W - L - R - 14) + 8;
    back = [1, 5, 15, 30, 50].map(v => `<line class="gr" x1="${L}" x2="${W - R}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}"/><text class="ax" x="${L - 7}" y="${(y(v) + 3).toFixed(1)}" text-anchor="end">${v}%</text>`).join("") +
      [0, 1, 2, 3].filter(i => !narrow || i !== 1).map(i => `<text class="ax" x="${(x(t0 + (t1 - t0) * i / 3)).toFixed(1)}" y="${H - 14}" text-anchor="${i === 3 ? "end" : i ? "middle" : "start"}">${i ? "+" + Math.round((t1 - t0) * i / 180) + " min" : nxDvDate(t0)}</text>`).join("") +
      `<text class="ax t" x="${L}" y="20">${nxV3T("SHARE THE DEV GOT AT EACH LAUNCH", "FATIA QUE O DEV PEGOU EM CADA LANÇAMENTO")}</text>`;
    pts = N.map(p => ({...p, x: x(p.r.ts), y: y(Math.max(.2, p.v)), rr: 5 + Math.sqrt(p.v) * 2.6, big: p.r.t === c.token}));
  } else {
    const two = n > 16, inner = two ? Math.round(n * .38) : 0, rx = W / 2 - (narrow ? 40 : 62), ry = H / 2 - (narrow ? 46 : 44);
    // equal steps along the ellipse (sideways counts more: the names are wide), so that the names do not meet on a tall board
    const arc = (a, b) => { const L = [0]; for (let q = 1; q <= 360; q++) { const u = (q - .5) * Math.PI / 180; L[q] = L[q - 1] + Math.hypot(a * Math.sin(u - Math.PI / 2), .7 * b * Math.cos(u - Math.PI / 2)); }
      return f => { const z = f * L[360]; let q = 0; while (q < 359 && L[q + 1] < z) q++; return -Math.PI / 2 + (q + (z - L[q]) / (L[q + 1] - L[q])) * Math.PI / 180; }; }, at = arc(rx, ry);
    pts = N.map((p, i) => {
      // time runs clockwise; with two rings every ~3rd bubble goes to the inner one
      const isIn = two && Math.floor((i + 1) * inner / n) > Math.floor(i * inner / n), k = isIn ? Math.floor(i * inner / n) : two ? i - Math.floor(i * inner / n) : i, m = isIn ? inner : n - inner;
      const a = at((k + (isIn ? .5 : 0)) / m), f = isIn ? .56 : 1;
      return {...p, x: cx + rx * f * Math.cos(a), y: cy + ry * f * Math.sin(a), rr: (narrow ? 5 : 7) + Math.sqrt(p.v) * (narrow ? 2.6 : 3.4)};
    });
    back = `<ellipse class="gd" cx="${cx}" cy="${cy}" rx="${rx.toFixed(1)}" ry="${ry.toFixed(1)}"/>` + (two ? `<ellipse class="gd" cx="${cx}" cy="${cy}" rx="${(rx * .56).toFixed(1)}" ry="${(ry * .56).toFixed(1)}"/>` : "");
  }
  const hubR = narrow ? 34 : 44;
  const curve = (p, bend) => { const mx = (p.x + cx) / 2 + (p.y - cy) * bend, my = (p.y + cy) / 2 - (p.x - cx) * bend; return `M${p.x.toFixed(1)},${p.y.toFixed(1)} Q${mx.toFixed(1)},${my.toFixed(1)} ${cx},${cy}`; };
  const lines = c.kind === "clones" ? "" : pts.map((p, i) => `<g class="ln" data-i="${i}"><path class="${p.cls}" pathLength="1" d="${curve(p, .1)}"/>${c.kind === "hub" && (p.r.path.length || p.r.back) ? `<path class="eth" pathLength="1" d="${curve(p, -.1)}"/>` : ""}</g>`).join("");
  const center = c.kind === "clones" ? "" : `<g class="hub"><circle class="ha" cx="${cx}" cy="${cy}" r="${hubR * 1.75}"/><circle class="sp" cx="${cx}" cy="${cy}" r="${hubR}"/>
    <text class="h1" x="${cx}" y="${cy + 3}" text-anchor="middle">0</text><text class="h2" x="${cx}" y="${cy + 18}" text-anchor="middle">${nxMfKinds[c.kind] ? nxMfKinds[c.kind].hub === "TOKENS" ? "TOKENS" : nxMfKinds[c.kind].hub === "ETH" ? nxV3T("WALLETS", "CARTEIRAS") : nxV3T("MOVES", "MOVIMENTOS") : c.kind === "hub" ? "DEVS" : c.kind === "spread" ? nxV3T("SENT", "ENVIOS") : "TOKENS"}</text></g>`;
  const nodes = pts.map((p, i) => `<g class="nd ${p.cls}${p.big ? " big" : ""}" data-i="${i}" data-mfn="${i}" tabindex="0" role="button" aria-label="${p.lab} ${p.sub}">
    <circle class="hit" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${(p.rr + 9).toFixed(1)}"/><circle class="sp" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${p.rr.toFixed(1)}"/>
    ${c.kind === "clones" ? (p.big ? `<text class="l1" x="${p.x.toFixed(1)}" y="${(p.y - p.rr - 18).toFixed(1)}" text-anchor="middle">${nxMfN(p.v, 1)}%</text><text class="l2" x="${p.x.toFixed(1)}" y="${(p.y - p.rr - 6).toFixed(1)}" text-anchor="middle">${p.sub}</text>` : "")
      : `<text class="l1" x="${p.x.toFixed(1)}" y="${(p.y + p.rr + 11).toFixed(1)}" text-anchor="middle">${p.lab.length > 10 && c.kind !== "spread" && !nxMfKinds[c.kind] ? p.lab.slice(0, 9) + "…" : p.lab}</text><text class="l2" x="${p.x.toFixed(1)}" y="${(p.y + p.rr + 21).toFixed(1)}" text-anchor="middle">${p.sub}</text>`}</g>`).join("");
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="group" aria-label="${nxV3T("Evidence board", "Quadro de provas")}">
    <defs>${nxMfGrads()}</defs>${back}${lines}${center}${nodes}</svg>`;
  c.kind !== "clones" && nxMfNames(box, pts, [cx, cy, hubR], W, H);
  nxMfStep(nxMf.k, 1);
}
function nxMfStep(k, still) {
  const el = document.getElementById("nxmf"), box = el && el.querySelector(".nxmf-board");
  if (!box || !nxMf.id) return;
  const c = nxMfC(), n = c.rows.length;
  nxMf.k = Math.max(0, Math.min(n, k));
  box.classList.toggle("still", !!still);
  box.querySelectorAll("[data-i]").forEach(x => { x.classList.toggle("in", +x.dataset.i < nxMf.k); x.classList.toggle("now", +x.dataset.i === nxMf.k - 1 && !still); });
  const h = box.querySelector(".h1"), rg = el.querySelector(".nxmf-rg"), lb = el.querySelector(".nxmf-now"), r = c.rows[nxMf.k - 1];
  h && (h.textContent = nxMf.k);
  rg && (rg.value = nxMf.k);
  if (lb) lb.innerHTML = !r ? nxV3T("Press REPLAY", "Aperte REPLAY") : nxMfKinds[c.kind] ? nxMfKinds[c.kind].now(r) : c.kind === "spread" ? `<b>${nxDvShort(r.a)}</b> ${nxMfN(r.pct)}% · +${nxMfSec(r.hs)}`
    : `<b>${nxMfSym(r.s)}</b> ${nxDvDate(r.ts)} · ${c.kind === "second" ? nxMfRole(r) : c.kind === "hub" ? nxMfN(r.pct, 2) + "% → " + nxV3T("sold in ", "vendido em ") + nxMfSec(r.ss) : nxMfN(r.got, 2) + "% · " + (r.sold > 0 ? nxV3T("sold in ", "vendeu em ") + nxMfSec(r.se) : nxV3T("no sale", "sem venda"))}`;
}

// ---- one launch, step by step
function nxMfDetail(c, r) {
  const T = nxV3T, li = (t, h, tx, k = "") => `<li class="${k}"><span class="t">${t}</span><span class="d">${h}</span>${nxMfTx(tx)}</li>`, st = [];
  const rel = s => (s < 0 ? "−" : "+") + nxMfSec(Math.abs(s));
  if (nxMfKinds[c.kind]) st.push(...nxMfKinds[c.kind].steps(c, r, li));
  else if (c.kind === "second") {
    r.path.length && st.push(li(rel(r.path[0][4]), T("The second wallet sends ETH to a bridge wallet", "A segunda carteira manda ETH para uma carteira-ponte") + ` <b>${nxMfEth(r.path[0][2])}</b>`, r.path[0][3], "eth"));
    r.own.length && st.push(li(rel(r.own[0][4]), T("The Boss sends ETH to the same one", "O Chefão manda ETH para a mesma") + ` <b>${nxMfEth(r.own[0][2])}</b>`, r.own[0][3], "eth"));
    r.path.length > 1 && st.push(li(rel(r.path[1][4]), T("The bridge wallet pays the dev", "A carteira-ponte paga o dev") + ` <b>${nxMfEth(r.path[1][2])}</b><small>${nxMfAd(r.path[1][0])} → ${nxMfAd(r.dev)}</small>`, r.path[1][3], "eth"));
    st.push(li("0 s", T("The dev launches", "O dev lança") + ` <b>${nxMfSym(r.s)}</b> · ${nxMfEth(r.eth)} → ${nxMfN(r.got, 2)}%<small>${nxMfAd(r.dev)}</small>`, r.tx, "la"));
    r.buy && st.push(li(rel(r.buy[1]), T("The second wallet buys", "A segunda carteira compra") + ` <b>${nxMfN(r.buy[0], 2)}%</b>`, r.buy[2], "tok"));
    const own = r.role === "bag";
    st.push(li(rel(r.hs), (own ? T("The dev hands the bag to this wallet", "O dev entrega o pacote a esta carteira") : T("The dev hands the bag to the Boss", "O dev entrega o pacote ao Chefão")) + ` <b>${nxMfN(r.pct, 2)}%</b>`, r.htx, "tok"),
      li("+" + nxMfSec(r.ss), own ? T("later, it sells", "depois, ela vende") : T("later, the Boss sells", "depois, o Chefão vende"), r.stx, "sell"));
  } else if (c.kind === "hub") {
    r.path.forEach((p, i) => st.push(li(rel(p[4]), (!i ? T("The Boss sends ETH to a bridge wallet", "O Chefão manda ETH para uma carteira-ponte") : i === r.path.length - 1 ? T("Bridge wallet pays the dev", "A carteira-ponte paga o dev") : T("One bridge wallet to another", "De uma carteira-ponte para outra")) + ` <b>${nxMfEth(p[2])}</b><small>${nxMfAd(p[0])} → ${nxMfAd(p[1])}</small>`, p[3], "eth")));
    if (r.path.length === 1) st[0] = li(rel(r.path[0][4]), T("The Boss pays the dev", "O Chefão paga o dev") + ` <b>${nxMfEth(r.path[0][2])}</b>`, r.path[0][3], "eth");
    st.push(li("0 s", T("The dev launches", "O dev lança") + ` <b>${nxMfSym(r.s)}</b> · ${nxMfEth(r.eth)} → ${nxMfN(r.got, 2)}%<small>${nxMfAd(r.dev)} · ${r.n} ${T("transactions in its whole life", "transações na vida inteira")}</small>`, r.tx, "la"),
      li(rel(r.hs), T("Hands the bag to the Boss", "Entrega o pacote ao Chefão") + ` <b>${nxMfN(r.pct, 2)}%</b>`, r.htx, "tok"), li("+" + nxMfSec(r.ss), T("later, the Boss sells", "depois, o Chefão vende"), r.stx, "sell"));
    r.back && st.push(li("↩", T("The dev sends back the ETH left", "O dev devolve o ETH que sobrou") + ` <b>${nxMfEth(r.back[0])}</b>`, r.back[1], "eth"));
  } else if (c.kind === "spread") {
    st.push(li(rel(r.hs), T("Gets tokens from the dev", "Recebe tokens do dev") + ` <b>${nxMfN(r.pct)}%</b><small>${nxMfAd(r.a)}${r.k === "contract" ? " · " + T("contract", "contrato") : ""}</small>`, r.htx, "tok"));
    st.push(r.sold > 0 ? li(rel(r.ss), T("Sells everything", "Vende tudo") + (r.eth ? ` <b>${nxMfEth(r.eth)}</b>` : ""), r.stx, "sell") : li("—", T("Had not sold when read. Holds", "Não tinha vendido na leitura. Segura") + ` <b>${nxMfN(r.now, 2)}%</b>`, null));
  } else {
    st.push(li("0 s", T("Launches", "Lança") + ` <b>${nxMfSym(r.s)}</b> · ${nxMfEth(r.eth)} → ${nxMfN(r.got, 2)}%<small>${nxMfAd(r.dev)}</small>`, r.tx, "la"));
    st.push(r.sold > 0 ? li(rel(r.ss), T("Sells", "Vende") + ` <b>${nxMfN(r.sold, 2)}%</b>${r.n > 1 ? T(` in ${r.n} sales, out at `, ` em ${r.n} vendas, zerado aos `) + nxMfSec(r.se) : ""}`, r.stx, "sell") : li("—", T("No sale by the dev when read", "Nenhuma venda do dev na leitura"), null));
  }
  const K = nxMfKinds[c.kind], head = K && K.head ? K.head(c, r) : c.kind === "spread" || K ? nxDvShort(r.a) : nxMfSym(r.s), ad = r.t || r.a;
  return `<h3>${head}</h3>
    <p class="ca">${_(ad)} <button class="nxdv-copy sm" data-mfcopy="${_(ad)}" type="button" aria-label="${T("Copy address", "Copiar endereço")}">⧉</button></p>${r.ts ? `<p class="dt">${nxDvDate(r.ts)}</p>` : ""}<ol class="nxmf-st">${st.join("")}</ol>`;
}
function nxMfDay(d) { const [y, m, a] = d.split("-"); return nxV3T(m + "/" + a, a + "/" + m) + "/" + y; }
const nxMfToday = () => new Date(Date.now() - 108e5).toISOString().slice(0, 10);      // Brasília

// ---- the money trail of the Boss: one real launch, nodes in % of the board and the moves between them
function nxMfDemo(c) {
  const T = nxV3T, R = c.rows, e = nxMfEth, q = v => nxMfN(v, 2) + "%";
  const at = s => (s < 0 ? "−" : "+") + nxMfSec(Math.abs(s));
  const r = R.filter(x => x.path.length === 2 && x.back && x.pct >= .99 * x.got).sort((a, b) => a.ss - b.ss)[0] || R.filter(x => x.path.length === 2)[0], p = r.path;
  return {r, N: {
    hub: {x: 50, y: 23, r: 40, c: "hub", t: T("THE BOSS", "O CHEFÃO"), a: c.wallet}, br: {x: 14, y: 34, r: 22, c: "hold", t: T("BRIDGE WALLET", "CARTEIRA-PONTE"), a: p[0][1]},
    dev: {x: 30, y: 76, r: 32, c: "hand", t: "DEV", a: r.dev}, pons: {x: 72, y: 78, r: 25, c: "pons", t: "PONS", s: nxMfSym(r.s)}, pool: {x: 86, y: 34, r: 25, c: "pool", t: T("MARKET", "MERCADO")}},
    S: [{say: "hub_open", on: ["hub"]},
      {say: "funded", m: [["hub", "br", e(p[0][2]), "eth", at(p[0][4])], ["br", "dev", e(p[1][2]), "eth", at(p[1][4])]], li: [0, 1]},
      {say: "hub_launch", m: [["dev", "pons", e(r.eth), "eth", "0 s"], ["pons", "dev", q(r.got), "tok", ""]], li: [2]},
      {say: "hub_hand", m: [["dev", "hub", q(r.pct), "tok", at(r.hs)]], li: [3]},
      {say: "side", m: [["hub", "pool", q(r.pct), "sell", "+" + nxMfSec(r.ss)]], li: [4]},
      ...(r.back ? [{say: "hub_back", m: [["dev", "hub", e(r.back[0]), "eth", ""]], li: [5]}] : [])], all: "hub_all"};
}
function nxMfScene(box) {
  const c = nxMfC(), D = nxMf.demo = nxMfDemo(c), W = Math.max(300, box.clientWidth), nar = W < 560, H = nar ? 410 : Math.max(430, Math.min(540, W * .62)), f = nar ? .74 : 1, P = {};
  for (const k in D.N) { const n = D.N[k]; P[k] = {...n, X: W * n.x / 100, Y: 16 + (H - 50) * n.y / 100, R: n.r * f}; }
  let i = 0;
  const lines = [], labs = [];
  D.S.forEach((st, si) => (st.m || []).forEach(([a, b, lab, k, t], mi) => {
    const A = P[a], B = P[b], dx = B.X - A.X, dy = B.Y - A.Y, d = Math.hypot(dx, dy) || 1, bend = st.fan ? .05 : .16, ux = dx / d, uy = dy / d;
    const sx = A.X + ux * (A.R + 3), sy = A.Y + uy * (A.R + 3), ex = B.X - ux * (B.R + 8), ey = B.Y - uy * (B.R + 8), mx = (sx + ex) / 2 - dy * bend, my = (sy + ey) / 2 + dx * bend;
    lines.push(`<g class="mv ${k}" data-s="${si}" data-m="${mi}"><path id="nxmfP${i}" pathLength="1" d="M${sx.toFixed(1)},${sy.toFixed(1)} Q${mx.toFixed(1)},${my.toFixed(1)} ${ex.toFixed(1)},${ey.toFixed(1)}"/><circle class="coin" r="${st.fan ? 4 : 7}"/></g>`);
    if (lab) {
      const w = Math.max(lab.length, t.length) * 6.9 + 14, h = t ? 31 : 19, X = Math.max(w / 2 + 3, Math.min(W - w / 2 - 3, (sx + ex) / 4 + mx / 2)), Y = Math.max(h / 2 + 3, Math.min(H - h / 2 - 3, (sy + ey) / 4 + my / 2));
      labs.push(`<g class="tg ${k}" data-s="${si}" data-m="${mi}" transform="translate(${X.toFixed(1)},${Y.toFixed(1)})"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="4"/><text y="${t ? -2 : 4}" text-anchor="middle">${lab}</text>${t ? `<text class="tm" y="11" text-anchor="middle">${t}</text>` : ""}</g>`);
    }
    i++;
  }));
  const nodes = Object.keys(P).map(k => {
    const n = P[k], y = n.Y + n.R + 14, tx = (cls, yy, s) => `<text class="${cls}" x="${Math.max(s.length * 4 + 4, Math.min(W - s.length * 4 - 4, n.X)).toFixed(1)}" y="${yy.toFixed(1)}" text-anchor="middle">${s}</text>`;
    const g = `<circle class="halo" cx="${n.X.toFixed(1)}" cy="${n.Y.toFixed(1)}" r="${(n.R * 1.45).toFixed(1)}"/><circle class="sp" cx="${n.X.toFixed(1)}" cy="${n.Y.toFixed(1)}" r="${n.R.toFixed(1)}"/>` +
      (n.side ? "" : tx("l1", y, n.t) + tx("l2", y + 12, n.a ? nxDvShort(n.a) : n.s || ""));
    return n.a ? `<a class="dn ${n.c}" data-k="${k}" href="${nxMfExp()}/address/${_(n.a)}" target="_blank" rel="noopener noreferrer" aria-label="${n.t || ""} ${nxDvShort(n.a)}">${g}</a>` : `<g class="dn ${n.c}" data-k="${k}">${g}</g>`;
  }).join("");
  box.innerHTML = `<svg class="nxmf-trail" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="group" aria-label="${nxV3T("Demonstration", "Demonstração")}"><defs>${nxMfGrads()}</defs>${lines.join("")}${nodes}${labs.join("")}</svg>`;
  nxMfStage(nxMf.st, 1);
}
// put the scene at step i; the moves of the step run one after the other (still = no animation)
function nxMfStage(i, still) {
  const el = document.getElementById("nxmf"), sv = el && el.querySelector("svg.nxmf-trail"), D = nxMf.demo;
  if (!sv || !D) return 0;
  cancelAnimationFrame(nxMf.raf);
  nxMf.st = Math.max(0, Math.min(D.S.length - 1, i));
  const st = D.S[nxMf.st], M = st.m || [], each = st.fan ? 130 : 950, dur = st.fan ? 700 : 850, t0 = performance.now(), used = new Set(st.on || []);
  D.S.slice(0, nxMf.st + 1).forEach(x => (x.m || []).forEach(m => { used.add(m[0]); used.add(m[1]); }));
  M.forEach(m => { used.add(m[0]); used.add(m[1]); });
  const cur = new Set(st.on || M.flatMap(m => [m[0], m[1]]));
  sv.querySelectorAll(".dn").forEach(n => { n.classList.toggle("in", used.has(n.dataset.k)); n.classList.toggle("cur", cur.has(n.dataset.k)); });
  const parts = [...sv.querySelectorAll("[data-s]")];
  parts.forEach(g => { const s = +g.dataset.s; g.classList.toggle("old", s < nxMf.st); g.classList.toggle("in", s < nxMf.st || s === nxMf.st && still); g.classList.remove("run"); });
  if (still || !M.length) return 700;
  const mv = parts.filter(g => +g.dataset.s === nxMf.st && g.classList.contains("mv")).map(g => { const p = g.querySelector("path"); return {g, p, L: p.getTotalLength(), k: g.querySelector(".coin"), m: +g.dataset.m, tg: sv.querySelector(`.tg[data-s="${nxMf.st}"][data-m="${g.dataset.m}"]`)}; });
  const loop = now => {
    let live = 0;
    for (const v of mv) {
      const f = (now - t0 - v.m * each) / dur;
      if (f < 0) { live = 1; continue; }
      if (!v.on) { v.on = 1; v.g.classList.add("run"); v.tg && v.tg.classList.add("in"); }
      const q = Math.min(1, f), pt = v.p.getPointAtLength(v.L * q * q * (3 - 2 * q));
      v.k.setAttribute("cx", pt.x.toFixed(1)); v.k.setAttribute("cy", pt.y.toFixed(1));
      if (f < 1) live = 1; else if (!v.end) { v.end = 1; v.g.classList.remove("run"); v.g.classList.add("in"); }
    }
    if (live && nxMf.on) nxMf.raf = requestAnimationFrame(loop);
  };
  nxMf.raf = requestAnimationFrame(loop);
  return (M.length - 1) * each + dur + 350;
}

// ---- Mandy the detective: data/mandy_noir.json (M: still pictures by pose, V: her clips, played by mandy_files_act.js)
const nxMfPose = {0: 0, 2: 2, 3: 3, 4: 4, 5: 5, 7: 7, 8: 8, 10: 10, 16: 16, 9: 7, 12: 10, 13: 7, 14: 7, 15: 10, 17: 8};
const nxMfPic = p => `<picture><img alt="" src="${nxMf.d && (nxMf.d.M[nxMfPose[p] ?? 4] || nxMf.d.M[4]) || ""}" decoding="async" draggable="false"></picture>`;
function nxMfMandy() {
  if (!nxDvMOn()) return "";
  return `<div class="nxdv-mandy nxmf-m"><button class="nxdv-mav" data-dvmagain type="button" aria-label="${_(nxDvMU("again"))}"><span class="nxdv-mfig">${nxMfPic(4)}</span></button>
    <div class="nxdv-mbub"><small>MANDY</small><p class="nxdv-mtx" aria-live="polite"></p>
      <button class="nxdv-mvo${NXDVM.mute ? " off" : ""}" data-dvmvo type="button" aria-pressed="${NXDVM.mute}" aria-label="${_(nxDvMU(NXDVM.mute ? "voff" : "von"))}">${nxDvMIcon(NXDVM.mute)}</button></div></div>`;
}
// What she says for a key: the lines go by in an order of chance and none comes back before the others were said; with the voice on, first the ones that can be heard (25/12/2026).
// A case with lines of its own (CASES in mandy_files_lines.py) speaks with them: they take the place of the fixed ones when it opens and when it ends (the other parts: nxMfParts)
// (only the ones that were recorded: until then the fixed ones go on)
const nxMfOwn = part => {
  const M = nxMf.d && nxMf.d.L && (nxMf.d.L[nxV3T("en", "pt")] || nxMf.d.L.en), k = `c${nxMf.id}_${part}`, l = M && nxMf.id && !nxMf.peek && M[k];
  return l && (l.said = l.said || l.filter(x => x[1])).length ? l.said : null;
};
function nxMfItem(key) {
  const L = nxMf.d && nxMf.d.L, own = nxMfOwn(/_open$/.test(key) ? "start" : /^(closed|still|cleared)$/.test(key) ? "end" : key.replace("part_", "")), l = own || L && (L[nxV3T("en", "pt")] || L.en)[key];
  if (!l) return nxDvMOn() ? nxDvMPick(key) : null;
  const B = nxMf.bag = nxMf.bag || new Map(), b = B.get(l) || {q: [], last: null}, v = nxDvMVoiceOn(), mix = a => own ? a : a.map(x => [Math.random(), x]).sort((p, q) => p[0] - q[0]).map(x => x[1]);
  if (!b.q.length || b.v !== v) {
    const h = new Date().getHours(), day = l.filter(x => h < 5 || h > 17 || !/^(Good evening|Boa noite)/.test(x[0])), a = day.length ? day : l;      // no "good evening" in the middle of the day
    b.q = v ? [...mix(a.filter(x => x[1])), ...mix(a.filter(x => !x[1]))] : mix(a.slice());
    b.v = v;
    b.q.length > 1 && b.q[0] === b.last && b.q.push(b.q.shift());
  }
  B.set(l, b);
  return b.last = b.q.shift();
}
// the other parts of a case that has lines of its own: each one is said once, when the visitor gets to it and she is not saying something else
function nxMfParts() {
  nxMf.po && nxMf.po.disconnect();
  nxMf.po = null;
  // (a case whose lines were not recorded yet: at the evidence, one that fits them all, once in a visit)
  const any = nxMfHas("names") && !(nxMf.once || {}).names, P = [["how", "how"], ["proof", "proof"], ["dont", "unk"]].map(([p, id]) => [nxMfOwn(p) ? "part_" + p : p === "proof" && any ? "names" : "", document.getElementById("nxmf-b-" + id)]).filter(x => x[0] && x[1]);
  if (!P.length) return;
  nxMf.po = new IntersectionObserver(E => E.forEach(e => {
    if (!e.isIntersecting || NXDVM.sp || nxMf.due) return;
    nxMf.po.unobserve(e.target);
    const k = P.find(x => x[1] === e.target)[0];
    (nxMf.once = nxMf.once || {})[k] = 1;
    nxMfSay(k);
  }), {rootMargin: "-25% 0px -45% 0px"});
  P.forEach(x => nxMf.po.observe(x[1]));
}
function nxMfSay(key, done) {
  nxDvMOn() && nxDvMStop();
  const run = ++nxMf.run, it = nxMfItem(key), end = () => { if (run !== nxMf.run || !nxMf.on) return; nxMf.due = 0; done && done(); };
  nxMf.due = done ? 1 : 0;
  if (!it || !nxDvMOn()) return void setTimeout(end, 1800);
  const go = () => run === nxMf.run && nxMf.on && nxDvMSay(it, end);
  nxMnSay(key, it[1], go) || go();
}
// a line that nobody is waiting for: never over one that a scene needs to go on (then only the gesture)
function nxMfReact(key, clip) { nxMf.due || NXDVM.sp ? nxMnDo(clip) : nxMfSay(key); }
// the visitor touches her: her line; again and again, she answers that
function nxMfPoke() {
  const now = performance.now();
  nxMf.pk = now - (nxMf.pt || -1e9) < 9000 ? nxMf.pk + 1 : 0;
  nxMf.pt = now;
  if (nxMf.due) return nxMnDo(["wow", "wag", "laugh"][nxMf.pk % 3]);
  nxMfSay(nxMf.pk % 2 ? "poke" : nxMf.peek ? "peek" : nxMf.id ? "hint" : "hello");
}
const nxMfC = () => nxMf.d.cases.find(x => x.id === nxMf.id);
const nxMfBox = () => document.querySelector("#nxmf .nxmf-board");
const nxMfStill = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
function nxMfCtl(html) { const c = document.querySelector("#nxmf .nxmf-ctl"); if (c) c.innerHTML = html; }
// a timer of the scene: dies with it
function nxMfLater(f, ms) { const sc = nxMf.sc; setTimeout(() => { nxMf.on && nxMf.sc === sc && f(); }, ms); }

// ---- the scenes: start(c, box) builds it; the visitor plays; nxMfSolved() ends it. auto() = "show me"
const nxMfScenes = {
  // The Boss: tap what glows and the money moves on
  hub: {
    start(c, box) {
      nxMf.st = 0;
      nxMfScene(box);
      nxMfSay("boss_open");
      box.onclick = e => { if (e.target.closest("a") && !e.target.closest(".next")) return; e.preventDefault(); this.next(); };
      this.busy = 0;
      this.hint();
    },
    hint() {
      const D = nxMf.demo, nx = D.S[nxMf.st + 1], sv = document.querySelector("#nxmf svg.nxmf-trail");
      sv.querySelectorAll(".dn").forEach(n => n.classList.toggle("next", !!nx && n.dataset.k === nx.m[0][0]));
      nxMfCtl(`<span class="nxmf-stn">${nxMf.st} / ${D.S.length - 1}</span><button class="go" data-mfnext type="button">${nxV3T("FOLLOW THE MONEY ›", "SEGUIR O DINHEIRO ›")}</button>`);
    },
    next() {
      const D = nxMf.demo;
      if (this.busy) return;
      if (nxMf.st + 1 >= D.S.length) return;
      this.busy = 1;
      nxMfFx("paper");
      const ms = nxMfStage(nxMf.st + 1);
      (D.S[nxMf.st].m || []).forEach((m, i) => nxMfLater(() => nxMfFx(m[3] === "sell" ? "sting" : "token"), i * 950 + 700));
      nxMfSay(D.S[nxMf.st].say);
      nxMfLater(() => { this.busy = 0; nxMf.st + 1 < D.S.length ? this.hint() : nxMfLater(() => nxMfSolved(D.all), 1500); }, ms + 150);
    },
    auto() { const go = () => { this.next(); if (nxMf.st + 1 < nxMf.demo.S.length) nxMfLater(go, 3600); }; go(); },
  },

  // Eighteen Seconds: the clock runs in real time; the visitor leaves before the dev or not
  clones: {
    start(c, box) {
      const r = this.r = c.rows.find(x => x.t === c.token), T = nxV3T, R = 92, n = 24;
      this.on = 0;
      box.innerHTML = `<div class="nxmf-clk"><svg viewBox="0 0 240 240" aria-hidden="true"><circle class="rm" cx="120" cy="120" r="112"/><circle class="fc" cx="120" cy="120" r="103"/>
        ${Array.from({length: n}, (_v, i) => { const a = i / n * 2 * Math.PI, l = i % 6 ? 6 : 13; return `<line class="tk${i % 6 ? "" : " b"}" x1="${(120 + Math.sin(a) * R).toFixed(1)}" y1="${(120 - Math.cos(a) * R).toFixed(1)}" x2="${(120 + Math.sin(a) * (R - l)).toFixed(1)}" y2="${(120 - Math.cos(a) * (R - l)).toFixed(1)}"/>${i % 6 ? "" : `<text x="${(120 + Math.sin(a) * 68).toFixed(1)}" y="${(127 - Math.cos(a) * 68).toFixed(1)}" text-anchor="middle">${i || 24}</text>`}`; }).join("")}
        <g class="hd"><line x1="120" y1="136" x2="120" y2="38"/></g><circle class="pn" cx="120" cy="120" r="6"/></svg>
        <div class="nxmf-ci"><small>${nxMfSym(r.s)} · ${nxDvDate(r.ts)}</small><strong class="sec">0.0</strong><p class="ms"></p><div class="nxmf-bags"><i></i><b>${nxMfN(r.got, 2)}%</b><span>${T("in the dev's hands", "na mão do dev")}</span></div>
        <button class="nxmf-big" data-mfclk type="button">${T("START THE CLOCK", "DISPARAR O RELÓGIO")}</button></div></div>`;
      box.onclick = e => e.target.closest("[data-mfclk]") && this.tap();
      nxMfCtl("");
      nxMfSay("clk_open");
    },
    tap() { this.on ? this.out(1) : this.go(1); },
    go() {
      const box = nxMfBox(), T = nxV3T, r = this.r, t0 = performance.now(), hd = box.querySelector(".hd"), sec = box.querySelector(".sec"), b = box.querySelector(".nxmf-big");
      this.on = 1; this.t0 = t0; this.left = null;
      b.textContent = T("I'M OUT!", "SAÍ!"); b.classList.add("hot");
      box.querySelector(".ms").textContent = T(`He paid ${nxMfEth(r.eth)} and got ${nxMfN(r.got, 2)}% of everything at the launch.`, `Ele pagou ${nxMfEth(r.eth)} e pegou ${nxMfN(r.got, 2)}% de tudo no lançamento.`);
      nxMfSay("clk_run");
      let last = -1;
      const sc = nxMf.sc, loop = now => {
        if (!nxMf.on || nxMf.sc !== sc) return;
        const t = Math.min(r.ss, (now - t0) / 1000);
        hd.style.transform = `rotate(${(t / 24 * 360).toFixed(2)}deg)`;
        sec.textContent = nxMfN(t, 1);
        if ((t | 0) !== last) { last = t | 0; nxMfFx("tock", last % 2); }
        t < r.ss ? nxMf.raf = requestAnimationFrame(loop) : this.bang();
      };
      nxMf.raf = requestAnimationFrame(loop);
    },
    out() {
      if (this.left != null) return;
      this.left = (performance.now() - this.t0) / 1000;
      const b = nxMfBox().querySelector(".nxmf-big");
      b.disabled = true;
      nxMfFx("card");
      b.textContent = nxV3T(`OUT AT ${nxMfN(this.left, 1)} s`, `SAIU AOS ${nxMfN(this.left, 1)} s`);
      nxMfBox().querySelector(".ms").textContent = nxV3T("You are out. Now watch.", "Você está fora. Agora olha.");
    },
    bang() {
      const box = nxMfBox(), T = nxV3T, r = this.r, b = box.querySelector(".nxmf-big");
      this.on = 0;
      box.querySelector(".nxmf-clk").classList.add("bang");
      box.querySelector(".ms").innerHTML = T(`He sold all of it at ${nxMfN(r.ss, 1)} s.`, `Ele vendeu tudo aos ${nxMfN(r.ss, 1)} s.`) + " " + nxMfTx(r.stx);
      box.querySelector(".nxmf-bags span").textContent = T("sold in one transaction", "vendidos numa transação só");
      b.disabled = true; b.classList.remove("hot");
      if (this.left == null) b.textContent = T("TOO LATE", "TARDE DEMAIS");
      nxMfFx("sting");
      nxMfRec(this.left == null ? -1 : Math.round(this.left * 10) / 10);
      nxMfLater(() => nxMfSay(this.left == null ? "clk_late" : "clk_early"), 500);
      nxMfLater(() => nxMfSolved("clo_all"), 5200);
    },
    auto() { this.on || this.go(); },
  },

  // The Repeat Offender: turn the cards, look for one token he kept
  serial: {
    start(c, box) {
      this.n = 0; this.c = c;
      box.innerHTML = `<div class="nxmf-cards">${c.rows.map((r, i) => `<button class="nxmf-cd" data-mfcard="${i}" type="button" aria-label="${nxV3T("Card", "Ficha")} ${i + 1}"><span class="f">${String(i + 1).padStart(2, "0")}</span><span class="b"><b>${nxMfSym(r.s)}</b><i>${nxV3T("SOLD", "VENDEU")} ${nxMfN(100 * r.sold / r.got)}%</i><small>${nxMfSec(r.se)}</small></span></button>`).join("")}</div>`;
      box.onclick = e => { const b = e.target.closest("[data-mfcard]"); b && this.turn(b); };
      this.count();
      nxMfSay("ser_open");
    },
    count() {
      const N = this.c.rows.length;
      nxMfCtl(`<span class="nxmf-stn w">${nxV3T("KEPT", "GUARDOU")} <b>0</b> · ${nxV3T("SOLD", "VENDEU")} <b class="r">${this.n}</b> / ${N}</span>${this.n >= 3 && this.n < N ? `<button class="go" data-mfauto type="button">${nxV3T("TURN THEM ALL ›", "VIRAR TODAS ›")}</button>` : ""}`);
    },
    turn(b, quiet) {
      if (b.classList.contains("on")) return;
      b.classList.add("on");
      this.n++;
      nxMfFx("card");
      this.count();
      if (this.n >= this.c.rows.length) return void nxMfLater(() => nxMfSolved("ser_all"), 900);
      if (!quiet && (this.n === 1 || this.n % 3 === 0)) nxMfSay("ser_mid");
    },
    auto() {
      const l = [...nxMfBox().querySelectorAll(".nxmf-cd:not(.on)")], go = () => { const b = l.shift(); if (!b) return; this.turn(b, 1); nxMfLater(go, 110); };
      go();
    },
  },

  // Clean Hands: a dark room and a flashlight; one of the wallets sold
  spread: {
    start(c, box) {
      this.c = c; this.ok = 0; this.bad = 0;
      nxMfFx("torch");
      nxMf.k = c.rows.length;
      nxMfBoard(box);
      box.classList.add("dark");
      const d = document.createElement("div");
      d.className = "nxmf-dark";
      box.appendChild(d);
      const at = (x, y) => { box.style.setProperty("--lx", x + "px"); box.style.setProperty("--ly", y + "px"); };
      at(box.clientWidth / 2, box.clientHeight / 2);
      box.onpointermove = e => { const r = box.getBoundingClientRect(); at(e.clientX - r.left, e.clientY - r.top); };
      box.onpointerdown = box.onpointermove;
      box.onfocusin = e => { const g = e.target.closest(".nd"), q = g && g.querySelector(".sp").getBoundingClientRect(), r = box.getBoundingClientRect(); q && at(q.x + q.width / 2 - r.left, q.y + q.height / 2 - r.top); };
      box.onclick = e => { const g = e.target.closest(".nd"); if (g && !this.ok) { e.stopPropagation(); this.pick(g); } };
      nxMfCtl(`<span class="nxmf-stn w">${(this.c.rows.filter(r => r.sold > 0).length > 1 ? nxV3T("Move the light. Tap a wallet that sold.", "Mova a luz. Toque numa carteira que vendeu.") : nxV3T("Move the light. Tap the wallet that sold.", "Mova a luz. Toque na carteira que vendeu."))}</span>`);
      nxMfSay("clean", () => nxMfLater(() => this.ok || nxMfSay("spr_open"), 250));
    },
    pick(g) {
      const r = this.c.rows[+g.dataset.i];
      if (r.sold > 0) { g.classList.add("seen"); return this.found(g); }
      if (!g.classList.contains("seen")) this.bad++;
      g.classList.add("seen");
      nxMfFx("card");
      nxMfSay("spr_miss");
    },
    found(g) {
      const box = nxMfBox();
      this.ok = 1;
      nxMfRec(this.bad);
      nxMfFx("found");
      box.classList.add("lit");
      const o = this.c.rows[g ? +g.dataset.i : -1] || this.c.rows.find(r => r.sold > 0);
      nxMfCtl(`<span class="nxmf-stn w"><b class="r">${nxDvShort(o.a)}</b> ${nxV3T("sold", "vendeu")} ${nxMfN(o.sold)}%${o.eth ? " · " + nxMfEth(o.eth) : ""}</span>${nxMfTx(o.stx)}`);
      nxMfSay("spr_found", () => nxMfLater(() => nxMfSolved("spr_all"), 900));
    },
    auto() { const box = nxMfBox(), g = box.querySelector(".nd.sold"), q = g.querySelector(".sp").getBoundingClientRect(), r = box.getBoundingClientRect(); box.classList.add("move"); box.style.setProperty("--lx", q.x + q.width / 2 - r.left + "px"); box.style.setProperty("--ly", q.y + q.height / 2 - r.top + "px"); nxMfLater(() => this.found(g), 1300); },
  },

  // The Partner: which two real payments add up to what the dev got
  second: {
    start(c, box) {
      const T = nxV3T, r = this.r = c.rows.find(x => x.role === "paid" && x.own.length === 2) || c.rows.find(x => x.role === "paid"), F = nxMf.d.cases.find(x => x.id === "001");
      const good = [[r.own[0], T("THE BOSS", "O CHEFÃO")], [r.path[0], T("THE PARTNER", "O SÓCIO")]], sum = r.path[1][2];
      // two other real payments of the Boss, close in size, that do not close the sum with anything on the table
      const pool = F.rows.filter(x => x.path.length && x.t !== r.t).map(x => x.path[0]).filter(p => p[2] < sum && good.every(g => Math.abs(p[2] + g[0][2] - sum) > .001 && Math.abs(p[2] - g[0][2]) > .001)).sort((a, b) => a[2] - b[2]);
      this.sum = sum; this.pick = []; this.ok = 0; this.bad = 0;
      const all = [[pool[0], T("THE BOSS", "O CHEFÃO")], good[1], [pool[1], T("THE BOSS", "O CHEFÃO")], good[0]];
      this.all = all.map(([p, who]) => ({eth: p[2], tx: p[3], who, ok: good.some(g => g[0] === p)}));
      box.innerHTML = `<div class="nxmf-rc"><div class="nxmf-tgt"><small>${nxMfSym(r.s)} · ${T("THE DEV RECEIVED", "O DEV RECEBEU")}</small><strong>${nxMfN(sum, 5)}</strong><span>ETH</span></div>
        <div class="nxmf-slips">${this.all.map((x, i) => `<button class="nxmf-sl" data-mfslip="${i}" type="button" aria-pressed="false"><small>${T("PAYMENT", "PAGAMENTO")}</small><b>${nxMfN(x.eth, 5)}</b><i>ETH</i></button>`).join("")}</div>
        <div class="nxmf-add"><span class="x1">—</span><em>+</em><span class="x2">—</span><em>=</em><strong class="sum">0</strong></div></div>`;
      box.onclick = e => { const b = e.target.closest("[data-mfslip]"); b && this.tap(+b.dataset.mfslip); };
      nxMfCtl(`<span class="nxmf-stn w">${T("Pick two.", "Escolha dois.")}</span>`);
      nxMfSay("sec_open");
    },
    tap(i) {
      if (this.ok) return;
      const P = this.pick, at = P.indexOf(i);
      at >= 0 ? P.splice(at, 1) : (P.length > 1 && P.shift(), P.push(i));
      nxMfFx("card");
      const box = nxMfBox(), v = P.map(j => this.all[j].eth), s = Math.round(v.reduce((a, b) => a + b, 0) * 1e5) / 1e5;
      box.querySelectorAll(".nxmf-sl").forEach((b, j) => { b.classList.toggle("on", P.includes(j)); b.setAttribute("aria-pressed", String(P.includes(j))); });
      box.querySelector(".x1").textContent = v[0] == null ? "—" : nxMfN(v[0], 5); box.querySelector(".x2").textContent = v[1] == null ? "—" : nxMfN(v[1], 5);
      box.querySelector(".sum").textContent = nxMfN(s, 5);
      const full = P.length === 2, hit = full && Math.abs(s - this.sum) < 2e-5, a = box.querySelector(".nxmf-add");
      a.classList.toggle("bad", full && !hit); a.classList.toggle("hit", hit);
      if (!full) return;
      if (!hit) { this.bad++; return void nxMfSay("sec_wrong"); }
      this.ok = 1;
      nxMfRec(this.bad);
      nxMfFx("found");
      P.forEach(j => { const b = box.querySelectorAll(".nxmf-sl")[j]; b.classList.add("hit"); b.querySelector("small").textContent = this.all[j].who; });
      nxMfCtl(`<span class="nxmf-stn w">${nxV3T("Two wallets, one launch.", "Duas carteiras, um lançamento.")}</span>${P.map(j => nxMfTx(this.all[j].tx)).join(" ")}`);
      nxMfSay("sec_match", () => nxMfLater(() => nxMfSolved("sec_all"), 1200));
    },
    auto() { this.pick = []; const g = this.all.map((x, i) => x.ok ? i : -1).filter(i => i >= 0); this.tap(g[0]); nxMfLater(() => this.tap(g[1]), 700); },
  },
};
// the scene is over: every launch goes on the board, the stamp falls, the conclusion opens
function nxMfSolved(line, fast) {
  const el = document.getElementById("nxmf"), c = nxMfC(), box = nxMfBox();
  if (!box) return;
  cancelAnimationFrame(nxMf.raf);
  nxMf.sc = {};
  box.onclick = box.onkeydown = box.onpointermove = box.onpointerdown = box.onfocusin = null;
  box.className = "nxmf-board";
  nxMf.seen = 1;
  el.querySelector(".nxmf-case").classList.add("open");
  el.querySelector("[data-mfskip]").hidden = true;
  el.querySelector(".nxmf-act").textContent = nxV3T("THE WHOLE BOARD", "O QUADRO COMPLETO");
  const still = fast || nxMfStill();
  nxMf.k = still ? c.rows.length : 0;
  nxMfBoard(box);
  nxMfCtl(`<button data-mfplay type="button">▶ REPLAY</button><input class="nxmf-rg" type="range" min="0" max="${c.rows.length}" value="${nxMf.k}" aria-label="${nxV3T("Timeline", "Linha do tempo")}"><span class="nxmf-now"></span>`);
  el.querySelector(".nxmf-key").hidden = false;
  nxMfStep(nxMf.k, 1);
  line && !fast && nxMfSay(line);
  still ? nxMfShut() : nxMfPlay(1);
}
function nxMfShut() {
  const d = document.querySelector("#nxmf .nxmf-case"), c = nxMfC();
  if (!d || d.classList.contains("shut")) return;
  d.classList.add("shut");
  setTimeout(() => nxMfFx("stamp"), nxMfStill() ? 0 : 170);
  const had = nxMfOk(c.id), won = nxMf.how === "play";      // only who plays the scene solves the case
  if (won) nxMf.done[c.id] = 1; else if (!had) nxMf.done[c.id] = 2;
  nxMfSave();
  nxMfAsideSet();
  nxMfWon(c);
  const p = d.querySelector(".nxmf-paper p");
  if (p && nxMf.sel == null && nxMf.how !== "skip" && !nxMfStill()) { const s = p.textContent; p.textContent = ""; p.style.minHeight = "3em"; setTimeout(() => { if (!p.isConnected) return; p.style.minHeight = ""; p.textContent = s; nxMfType(p); }, 620); }
  const key = won && !had ? (nxMfRank().full ? "badge" : "won") : nxMf.how === "auto" && !had ? "seen" : c.next ? "still" : (nxMfKinds[c.kind] || {}).cleared ? "cleared" : "closed";
  const say = () => { if (!nxMf.on || nxMf.id !== c.id) return; NXDVM.sp ? setTimeout(say, 300) : nxMfSay(key); };
  setTimeout(say, 500);
}
function nxMfPlay(on) {
  clearInterval(nxMf.tm);
  nxMf.tm = 0;
  const b = document.querySelector("#nxmf [data-mfplay]");
  if (!b) return;
  if (on) {
    const n = nxMfC().rows.length;
    if (nxMf.k >= n) nxMfStep(0, 1);
    nxMf.tm = setInterval(() => { nxMfStep(nxMf.k + 1); if (nxMf.k >= n) { nxMfPlay(0); nxMfShut(); } }, Math.max(110, Math.min(380, 5000 / n)));
  }
  b.textContent = on ? "❚❚ " + nxV3T("PAUSE", "PAUSAR") : "▶ REPLAY";
}
function nxMfAsideSet() {
  const s = document.querySelector("#nxmf .nxmf-paper"), c = nxMfC(), x = nxMfCase(c);
  if (!s) return;
  s.innerHTML = nxMf.sel != null ? `<button class="nxmf-bk" data-mfback type="button">‹ ${nxV3T("BACK TO THE CONCLUSION", "VOLTAR À CONCLUSÃO")}</button>` + nxMfDetail(c, c.rows[nxMf.sel])
    : `<h4>${nxV3T("CONCLUSION", "CONCLUSÃO")}</h4><p>${_(x.verdict)}</p><p class="ls"><b>${nxV3T("LESSON", "LIÇÃO")}</b> ${_(x.lesson)}</p><p class="hint">${nxV3T("Tap a bubble on the board to see it step by step, with the transactions.", "Toque numa bolha do quadro para ver o passo a passo, com as transações.")}</p>`;
}

// ---- the office: the case in evidence, the new ones, the open ones, the cabinet with the closed ones and the tokens on watch
const nxMfClr = c => (nxMfKinds[c.kind] || {}).cleared;
function nxMfFolder(c) {
  const T = nxV3T, x = nxMfCase(c), ok = nxMfOk(c.id), saw = nxMf.done[c.id] === 2, op = nxMfOpenC(c), key = `${c.id} ${x.name} ${x.title} ${c.wallet || ""} ${c.dev || ""} ${c.token || ""} ${[...new Set(nxMfAll(c).map(r => (r.s || r.g || "") + " " + (r.t || r.a || "")))].join(" ")}`.toLowerCase();
  return `<button class="nxmf-fd k-${c.kind}${nxMfLocked(c) ? " lk" : ""}" data-mfc="${c.id}" data-find="${_(key)}" type="button"><span class="tab">${T("CASE", "CASO")} ${c.id}</span><strong>${_(x.name)}</strong><span class="ln">${_(x.title)}${op && c.log.length > 1 ? `<small>${T("Updated ", "Atualizado ")}${nxMfDay(c.log[c.log.length - 1].d).slice(0, 5)}</small>` : !op && !nxMfFiled(c) ? `<small>${T("Here until ", "Fica aqui até ")}${nxMfDay(new Date(nxMfLeave(c) - 108e5).toISOString().slice(0, 10)).slice(0, 5)}</small>` : ""}</span>
      ${ok ? `<span class="ok">✓ ${T("YOU SOLVED IT", "VOCÊ RESOLVEU")}</span>` : saw ? `<span class="ok w">${T("WATCHED", "ASSISTIDO")}</span>` : ""}<span class="go">${nxMfLocked(c) ? T("SEE THE PREVIEW", "VER A PRÉVIA") : _(x.act)} ›</span><span class="nxmf-stamp sm${nxMfClr(c) ? " clr" : op ? " opn" : ""}" aria-hidden="true"><b>${nxMfClr(c) ? T("CLEARED", "INOCENTE") : op ? T("OPEN", "ABERTO") : T("CLOSED", "FECHADO")}</b></span>${nxMfSeal(c)}</button>`;
}
function nxMfFilmFd(b) {        // the case with a film, when it is not the one in evidence: a folder like the others
  const T = nxV3T;
  return `<button class="nxmf-fd k-film" data-mfc="${b.id}" type="button"><span class="tab">${T("CASE", "CASO")} ${b.id}</span><strong>${_(T(...b.n))}</strong><span class="ln">${_(T(...b.t))}</span>
      <span class="go">${T("WATCH THE FILM", "VER O FILME")} ›</span><span class="nxmf-stamp sm${b.o ? " opn" : ""}" aria-hidden="true"><b>${b.o ? T("OPEN", "ABERTO") : T("CLOSED", "FECHADO")}</b></span>${nxMfSeal(b)}</button>`;
}
function nxMfSmall(t, closed) {
  const T = nxV3T, ok = nxDvOk(t), r = closed && nxV3Rej(t);
  return `<${ok ? "button" : "div"} class="nxmf-op${closed ? " cl" : ""}" data-find="${_((t.sym + " " + (t.full || "")).toLowerCase())}"${ok ? ` data-mfdv="${t.id}" type="button"` : ""}><b>${_(t.sym)}</b><i>${closed ? T("CLOSED", "FECHADO") : T("ON WATCH", "SOB VIGIA")}</i>
      <span>${closed ? _(nxV3WhyText(r.why)) : T("no red flag so far", "sem red flag até agora")}</span>${ok ? `<em>${T("DEV MAP ›", "MAPA DO DEV ›")}${nxDvBadge(t)}</em>` : ""}</${ok ? "button" : "div"}>`;
}
function nxMfAutoFile(c) {
  const T = nxV3T, w = [...new Set(c.live.links.flatMap(l => l.with.map(o => nxMfSym(o.sym))))];
  return `<button class="nxmf-op cl" data-mfcs="${_(c.t)}" data-find="${_((c.s + " " + c.t + " " + w.join(" ")).toLowerCase())}" type="button"><b>${nxMfSym(c.s)}</b><i>${T("CLOSED", "FECHADO")}</i><span>${_(nxV3WhyText(c.live.why))}</span>
      ${w.length ? `<span>${T("same wallet in ", "mesma carteira em ")}${w.slice(0, 3).join(", ")}${w.length > 3 ? " +" + (w.length - 3) : ""}</span>` : ""}<em>${T("CASE FILE ›", "ARQUIVO DO CASO ›")}${nxDvBadge(null, 1)}</em></button>`;
}
function nxMfIndex() {
  if (nxMf.arc) return nxMfArchive();
  const T = nxV3T, watch = nxV3RadarList(10), C = nxMf.d.cases, last = nxMf.d.day, B = nxMfAds(), top = B[0], fresh = B.filter(b => b !== top && nxMfFresh(b)), film = B.filter(b => b.film && b !== top && !fresh.includes(b)),
    desk = C.filter(c => c.id !== (top || {}).id && !fresh.some(b => b.id === c.id)).sort((a, b) => a.id < b.id ? -1 : 1), open = desk.filter(nxMfOpenC), shut = desk.filter(c => !nxMfOpenC(c) && !nxMfFiled(c));      // 12 hours in the strip, then the folders; the closed ones leave after 3 days
  return `<div class="nxmf-ix">${nxMfMandy()}<div class="nxmf-desk"><p class="nxmf-day">${T("FILE OF THE DAY", "ARQUIVO DO DIA")} · ${nxMfDay(last)}${last === nxMfToday() ? ` · <b>${T("TODAY", "HOJE")}</b>` : ""}</p><h2 id="nxmf-h">Mandy Files</h2>
    <p class="nt">${T("Pick a case and play the scene. Everything in it happened on the chain.", "Escolha um caso e jogue a cena. Tudo o que está nela aconteceu na blockchain.")}</p>${nxMfBill()}${nxMfAccess()}${nxMfBadge()}
    ${fresh.length ? `<h4>${T("NEW ON THE DESK", "NOVOS NA MESA")} · ${fresh.length}</h4><div class="nxmf-ads">${fresh.map(b => nxMfAdBar(b, "data-mfc")).join("")}</div>` : ""}
    <h4 id="nxmf-h-open">${T("OPEN CASES", "CASOS ABERTOS")} · ${open.length + film.length}</h4><p class="nt">${T("The wallets of these cases are still moving. I read them again and the file grows.", "As carteiras destes casos continuam se mexendo. Eu leio de novo e o arquivo cresce.")}</p>
    <div class="nxmf-fds">${open.map(nxMfFolder).join("")}${film.map(nxMfFilmFd).join("")}<div class="nxmf-fd nxt"><span class="tab">${T("NEXT", "PRÓXIMO")}</span><strong>?</strong><span class="ln">${T("Mandy is on the street. New files every day.", "A Mandy está na rua. Arquivo novo todo dia.")}</span></div></div>
    ${shut.length ? `<h4>${T("CLOSED CASES", "CASOS FECHADOS")} · ${shut.length}</h4><p class="nt">${T("The proof is complete. Each one stays here for 3 days and then goes to the archive.", "A prova está completa. Cada um fica aqui por 3 dias e depois vai para os arquivados.")}</p><div class="nxmf-fds">${shut.map(nxMfFolder).join("")}</div>` : ""}
    <h4>${T("ARCHIVE", "ARQUIVADOS")} · ${nxMfArcN()}</h4>${nxMfArcBtn()}
    <h4 id="nxmf-h-watch">${T("TOKENS ON WATCH", "TOKENS SOB VIGIA")} · ${watch.length}</h4><p class="nt">${T("The tokens of our list right now. If the dev or a wallet of his sells, a case is opened and closed by itself.", "Os tokens da nossa lista agora. Se o dev ou uma carteira dele vender, o caso abre e fecha sozinho.")}</p>
    ${watch.length ? `<div class="nxmf-ops">${watch.map(t => nxMfSmall(t)).join("")}</div>` : `<p class="nt">${T("No token passes the filter right now.", "Nenhum token passa no filtro agora.")}</p>`}</div></div>`;
}
function nxMfDossier(c) {
  const x = nxMfCase(c), T = nxV3T, list = nxMf.d.cases, nx = list[(list.indexOf(c) + 1) % list.length];
  const K = nxMfKinds[c.kind], ad = (nxV3.mf.b || []).find(b => b.id === c.id), op = nxMfOpenC(c), clr = nxMfClr(c);
  const key = K ? K.key() : c.kind === "second" ? [["sell", T("paid the Boss's dev", "pagou o dev do Chefão")], ["tok", T("got the bag", "recebeu o pacote")], ["hold", T("bought the token", "comprou o token")]] : c.kind === "hub" ? [["tok", T("token handed over", "token entregue")], ["eth", T("ETH trail", "rastro de ETH")]] : c.kind === "clones" ? [["sell", T("sold within 3 min", "vendeu em até 3 min")], ["late", T("sold later", "vendeu depois")], ["hold", T("no sale", "sem venda")]]
    : c.kind === "serial" ? [["sell", T("sold everything", "vendeu tudo")], ...(c.rows.some(r => r.ss > 180) ? [["late", T("took over 3 min", "levou mais de 3 min")]] : [])] : [["sell", T("sold", "vendeu")], ["hold", T("still holds", "ainda segura")]];
  const cols = K ? K.cols() : c.kind === "second" ? ["TOKEN", "DEV", T("LAUNCH", "LANÇAMENTO"), T("WHAT IT DID", "O QUE ELA FEZ"), T("BAG", "PACOTE"), T("SOLD AFTER", "VENDIDO EM"), "TX"] : c.kind === "hub" ? ["TOKEN", "DEV", T("LAUNCH", "LANÇAMENTO"), T("HANDED", "ENTREGOU"), T("SOLD AFTER", "VENDIDO EM"), T("ETH TRAIL", "RASTRO DE ETH"), "TX"]
    : c.kind === "spread" ? [T("ADDRESS", "ENDEREÇO"), T("GOT", "RECEBEU"), T("WHEN", "QUANDO"), T("HOLDS NOW", "SEGURA"), "STATUS", "TX"] : ["TOKEN", "DEV", T("LAUNCH", "LANÇAMENTO"), T("GOT", "PEGOU"), T("SOLD", "VENDEU"), T("OUT IN", "SAIU EM"), "TX"];
  const row = (r, j) => `<tr data-mfn="${j}" tabindex="0">` + (K ? K.row(r) : c.kind === "second" ? `<td><b>${nxMfSym(r.s)}</b> ${nxMfAd(r.t)}</td><td>${nxMfAd(r.dev)}</td><td>${nxDvDate(r.ts)}</td><td>${nxMfRole(r)}</td><td>${nxMfN(r.pct, 2)}% → ${r.role === "bag" ? T("this wallet", "esta carteira") : T("the Boss", "o Chefão")}</td><td class="r">${nxMfSec(r.ss)}</td><td>${nxMfTx(r.role === "paid" ? r.path[0][3] : r.role === "buy" ? r.buy[2] : r.stx)}</td>`
    : c.kind === "hub" ? `<td><b>${nxMfSym(r.s)}</b> ${nxMfAd(r.t)}</td><td>${nxMfAd(r.dev)}</td><td>${nxDvDate(r.ts)}</td><td>${nxMfN(r.pct, 2)}%</td><td class="r">${nxMfSec(r.ss)}</td><td>${r.path.length ? T("paid by it", "pago por ela") : ""}${r.path.length && r.back ? " + " : ""}${r.back ? T("change back", "troco de volta") : ""}${r.path.length || r.back ? "" : "—"}</td><td>${nxMfTx(r.stx)}</td>`
    : c.kind === "spread" ? `<td>${nxMfAd(r.a)}</td><td>${nxMfN(r.pct)}%</td><td>+${nxMfSec(r.hs)}</td><td>${nxMfN(r.now, 2)}%</td><td class="${r.sold > 0 ? "r" : ""}">${r.sold > 0 ? T("SOLD", "VENDEU") : T("holds", "segura")}</td><td>${nxMfTx(r.stx || r.htx)}</td>`
    : `<td><b>${nxMfSym(r.s)}</b> ${nxMfAd(r.t)}</td><td>${nxMfAd(r.dev)}</td><td>${nxDvDate(r.ts)}</td><td>${nxMfN(r.got, 2)}%</td><td class="${r.sold > 0 ? "r" : ""}">${r.sold > 0 ? nxMfN(r.sold, 2) + "%" : "—"}</td><td>${r.sold > 0 ? nxMfSec(r.se) : "—"}</td><td>${nxMfTx(r.stx || r.tx)}</td>`) + "</tr>";
  return `<article class="nxmf-case k-${c.kind}">
    <div class="nxmf-hd${ad && ad.c ? " art" : ""}">${ad && ad.c ? `<img class="ar" src="${ad.c}" alt="" decoding="async">` : ""}<div class="tt"><small>${T("CASE", "CASO")} ${c.id} · ${nxMfDay(c.day)}${nxMfSeal(c)}</small><h2 id="nxmf-h">${_(x.name)}</h2><p class="st">${_(x.title)}</p></div>
      <div class="nxmf-stamp${clr ? " clr" : op ? " opn" : ""}" role="img" aria-label="${clr ? T("Cleared", "Inocentado") : op ? T("Case open", "Caso aberto") : T("Case closed", "Caso fechado")}"><b>${clr ? T("CLEARED", "INOCENTADO") : op ? T("CASE OPEN", "CASO ABERTO") : T("CASE CLOSED", "CASO FECHADO")}</b></div></div>
    <div class="nxmf-main"><section class="nxmf-set"><div class="nxmf-sh"><span class="nxmf-act">${_(x.act)}</span><button data-mfauto2 type="button">${T("SHOW ME", "ME MOSTRA")}</button><button data-mfskip type="button">${T("SKIP", "PULAR")}<span class="lg"> ${T("TO THE CONCLUSION", "PARA A CONCLUSÃO")}</span> ›</button></div>
      <div class="nxmf-board"></div><div class="nxmf-ctl"></div><div class="nxmf-key" hidden>${key.map(([k, t]) => `<span class="${k}"><i></i>${_(t)}</span>`).join("")}</div></section>
      <aside class="nxmf-side">${nxMfMandy()}<div class="nxmf-paper"></div></aside></div>
    <div class="nxmf-won" hidden></div>
    <div class="nxmf-stats">${x.stats.map(([a, b]) => `<div><b>${a}</b><span>${_(b)}</span></div>`).join("")}</div>
    ${nxMfBookHtml(c, `<section class="nxmf-chp" id="nxmf-b-rows"><header><h3>${T("The whole table", "A tabela inteira")}</h3></header><p class="nxmf-sj">${x.label || (["hub", "serial", "second"].includes(c.kind) ? T("WALLET", "CARTEIRA") : "DEV")} <a href="${nxMfExp()}/address/${_(x.subj)}" target="_blank" rel="noopener noreferrer">${_(x.subj)} ↗</a>${x.label ? "" : ` · <a href="${nxDvDebank(x.subj)}" target="_blank" rel="noopener noreferrer">DEBANK ↗</a>`}</p>${x.note ? `<p class="nxmf-nte">${_(x.note)}</p>` : ""}
      <div class="nxmf-tb"><table><thead><tr>${cols.map(h => `<th>${h}</th>`).join("")}</tr></thead><tbody>${c.rows.map(row).join("")}</tbody></table></div>${c.rest && c.rest.length ? `<p class="nxmf-nte">${T(`The last ${c.rows.length}. The other ${c.rest.length} are in the hashes, above.`, `Os últimos ${c.rows.length}. Os outros ${c.rest.length} estão nos hashes, aqui em cima.`)}</p>` : ""}
      <p class="nxmf-foot">${T(`Read on ${c.chain === "base" ? "Base" : "the Robinhood chain"} on ${nxDvDate(c.at)}. A sale = the token left the wallet in a swap. ETH moved inside contracts does not show. The names of the cases are nicknames of ours: an address is not a person's name. Not a recommendation.`,
        `Lido na blockchain da ${c.chain === "base" ? "Base" : "Robinhood"} em ${nxDvDate(c.at)}. Venda = o token saiu da carteira num swap. ETH movido por dentro de contratos não aparece. Os nomes dos casos são apelidos nossos: endereço não é nome de pessoa. Não é recomendação.`)}</p></section>`)}
    <div class="nxmf-nav"><button data-mfhome type="button">‹ ${T("ALL CASES", "TODOS OS CASOS")}</button><button data-mfc="${nx.id}" type="button">${T("NEXT CASE", "PRÓXIMO CASO")}: ${_(nxMfCase(nx).name)} ›${nxMfSeal(nx)}</button></div></article>`;
}

// ---- shell
function nxMfRender() {
  const el = document.getElementById("nxmf");
  if (!el || !nxMf.d) return;
  nxMfPlay(0);
  cancelAnimationFrame(nxMf.raf);
  nxMf.sel = null; nxMf.seen = 0; nxMf.sc = {}; nxMf.how = "play"; NXDVM.pose = 4;
  nxMfPosterClose();
  el.classList.remove("reel");
  el.querySelector("header [data-mfhome]").hidden = !nxMf.id && !nxMf.arc;
  nxMfBack();
  nxMfUrl();
  if (nxMfX(nxMf.id)) return void nxMfFilm();
  const c = nxMf.id && nxMfC(), body = el.querySelector(".nxmf-body"), peek = nxMf.peek = !!c && nxMfLocked(c);
  body.innerHTML = peek ? nxMfPeek(c) : c ? nxMfDossier(c) : nxMfIndex();
  body.scrollTop = 0;
  nxMfNear();
  nxMfLens();
  if (nxMi.on) return void (nxMi.hi = 1);      // behind the opening: she comes in, and speaks, when it is over (nxMiHello)
  nxMfCurtain();
}
// the page is in sight: she comes in and speaks, and the scene of a case begins
function nxMfCurtain() {
  const c = nxMf.id && nxMfC();
  nxMnAt();
  if (!c) { nxMfSay(nxMf.arc ? "arc" : nxMfHi()); return void nxMfHiOn(); }      // mandy_files_hi.js: what she says at the first page
  nxMfWas(c);
  if (nxMf.peek) return void nxMfPeekRun(c);
  nxMfParts();
  nxMf.sc = nxMfScenes[c.kind];
  nxMf.sc.start(c, nxMfBox());
}
// the blur at the foot of the office: not in a case (the buttons of the scenes are down there), and gone when there is nothing more below.
// On a phone it comes with the first scroll: before that the button of the case of the day is there
function nxMfLens() {
  const b = document.querySelector("#nxmf .nxmf-body"), l = document.querySelector("#nxmf .nxmf-lens");
  b && document.querySelector("#nxmf > header").classList.toggle("sc", b.scrollTop > 8);
  l && b && l.classList.toggle("end", !!nxMf.id || b.scrollHeight - b.scrollTop - b.clientHeight < 70 || b.clientWidth <= 860 && b.scrollTop < 24);
}
const nxMfBack = () => { const b = document.querySelector("#nxmf header [data-mfhome]"); b.textContent = "‹ " + (nxMf.id && nxMf.arc ? nxV3T("ARCHIVE", "ARQUIVADOS") : nxV3T("ALL CASES", "TODOS OS CASOS")); };
const nxMfHome = () => { if (nxMf.id) nxMf.id = null; else nxMf.arc = 0; nxMfRender(); };      // a case goes back to where it was opened: the desk or the archive
// The address follows the page (24/12/2026, the owner: "o mandy files não abre em uma barra, exemplo nexorapons.app/mandyfiles,
// posteriormente o número do caso /001"): /mandyfiles = the office, /mandyfiles/001 = a case, /mandyfiles/archive = the closed ones.
// The server gives the site at all of them (vercel.json, wallet-rainbow/deploy.mjs) and the page opens by itself, without the logo
// of the site before it. Every step is a step of the browser: back and forward work. #files, #files/001, #files/arquivados and
// #cabals still open it and become the new address.
const NXMF_AT = "/mandyfiles";
function nxMfAt() {            // undefined = another page, "" = the office, "archive", "001" = a case
  const m = location.hash.match(/^#(?:files|cabals)(?:\/([\w-]+))?/) || location.pathname.match(/^\/mandyfiles(?:\/([\w-]+))?(?=\/|$)/i), x = m && m[1] || "";
  return !m ? undefined : nxMfArcRx.test(x) ? "archive" : /^\d{1,4}$/.test(x) ? x.padStart(3, "0") : "";
}
function nxMfUrl(off) {
  const c = !off && nxMf.id, arc = !off && !c && nxMf.arc, to = off ? nxMf.home || "/" : NXMF_AT + (c ? "/" + c : arc ? "/archive" : "") + location.search, at = nxMfAt();
  if (at === undefined && !off) nxMf.home = location.pathname + location.search + location.hash;
  nxMf.ttl = nxMf.ttl || (/^Mandy Files/.test(document.title) ? document.querySelector('meta[name="nx-t"]')?.content || "NEXORA" : document.title);      // the page at /mandyfiles comes with its own name
  const x = c && nxMfX(c) ? nxMfP((nxV3.mf.b.find(b => b.id === c) || {}).n) : c ? nxMfCase(nxMfC()).name : arc ? nxV3T("Archive", "Arquivados") : "";
  document.title = off ? nxMf.ttl : x ? `${x} · Mandy Files${c ? " " + c : ""}` : "Mandy Files · NEXORA";
  if (off) nxMf.ttl = "";
  if (location.pathname + location.search + location.hash !== to && !(off && at === undefined)) try { history[nxMf.rep ? "replaceState" : "pushState"](null, "", to); } catch (e) {}
  nxMf.rep = 0;
}
// COPY LINK, on top of every page of the files (24/12/2026, the owner: "como vou compartilhar isso"); on a phone, the share menu of the phone
const nxMfLinkIc = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13.5a4.5 4.5 0 0 0 6.6.4l3-3a4.5 4.5 0 0 0-6.4-6.4l-1.4 1.4"/><path d="M14 10.5a4.5 4.5 0 0 0-6.6-.4l-3 3a4.5 4.5 0 0 0 6.4 6.4l1.4-1.4"/></svg>';
const nxMfLinkT = () => nxV3T("<i>COPY </i>LINK", "<i>COPIAR </i>LINK");
function nxMfLink(b) {
  const u = nxMfSite + (nxMf.id ? "/" + nxMf.id : nxMf.arc ? "/archive" : ""), T = nxV3T, t = b.querySelector("span"), ask = () => prompt(T("Copy the link:", "Copie o link:"), u);
  const ok = () => { nxMfReact("taste", "wink"); b.classList.add("ok"); t.textContent = "✓ " + T("LINK COPIED", "LINK COPIADO"); clearTimeout(nxMf.lt); nxMf.lt = setTimeout(() => { b.classList.remove("ok"); t.innerHTML = nxMfLinkT(); }, 1800); };
  const copy = () => navigator.clipboard ? navigator.clipboard.writeText(u).then(ok, ask) : ask();
  if (navigator.share && matchMedia("(pointer:coarse)").matches) navigator.share({title: document.title, url: u}).catch(e => { e.name !== "AbortError" && copy(); });
  else copy();
}
// the words of the cases, asked for once
const nxMfData = () => nxMf.d ? Promise.resolve(nxMf.d) : nxMf.dp = nxMf.dp || fetch(nxV3.mf.u).then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }).then(d => nxMf.d = d).catch(e => { nxMf.dp = null; throw e; });
async function nxMfOpen(id, opener, arc = 0) {
  if (!nxV3.mf) return;
  let el = document.getElementById("nxmf");
  if (!el) {
    el = document.createElement("div");
    el.id = "nxmf";
    el.setAttribute("data-noi18n", "");
    el.setAttribute("role", "dialog");
    el.setAttribute("aria-modal", "true");
    el.setAttribute("aria-labelledby", "nxmf-h");
    document.body.appendChild(el);
    el.addEventListener("click", nxMfClick);
    el.addEventListener("input", e => { if (e.target.matches(".nxmf-rg")) { nxMfPlay(0); nxMfStep(+e.target.value, 1); } else if (e.target.matches("[data-mffind]")) nxMfFind(e.target.value); });
    nxMfTipWire(el);
  }
  const first = !nxMf.on;
  if (nxMi.dim || nxMi.bye && nxMf.on) return;
  nxMi.fin && nxMi.fin();                                                     // the file was still falling: it is wanted again
  if (first) nxMf.opener = opener || document.activeElement;
  // the first time after the site was loaded: the opening (mandy_files_open.js); from the site, its lights go out first
  const grand = first && nxMiWant(id, arc), lamp = first && !grand && !!nxMi.H && !nxMfStill();
  if (grand) { nxMiWarm(); if (!nxMi.direct) await nxMiDim(); }
  nxDvMOn() && nxDvMStop();
  NXDVM.root = "#nxmf";
  NXDVM.pic = p => nxMfPic(nxMnHow() ? 4 : p); NXDVM.act = on => { nxMfNearSay(on); nxMnVoice(on); };
  el.innerHTML = `<div class="nxmf-room" aria-hidden="true"><i class="lamp"></i><i class="blinds"></i><i class="smoke"></i></div>
    <header><button data-mfhome type="button" hidden>‹ ${nxV3T("ALL CASES", "TODOS OS CASOS")}</button><button class="lk" data-mfln type="button" aria-label="${nxV3T("Copy the link", "Copiar o link")}">${nxMfLinkIc}<span>${nxMfLinkT()}</span></button><button class="mu" data-mfmus type="button"></button><button class="x" data-mfx type="button">${nxV3T("LEAVE", "SAIR")} ✕</button></header>
    <div class="nxmf-body"></div><div class="nxmf-lens" aria-hidden="true"><i></i><i></i><i></i></div><div class="nxmf-grain" aria-hidden="true"><i></i></div>${grand ? nxMiHtml() : lamp ? nxMiHtml(nxMi.nq || nxMiNext()) : ""}`;
  el.querySelector(".nxmf-body").addEventListener("scroll", nxMfLens, {passive: true});
  el.classList.add("on");
  el.classList.toggle("flat", nxMnHow() !== "gl");
  document.documentElement.classList.add("nxdv-lock", "nxmf-on");
  nxMf.on = true; nxMf.id = id || null; nxMf.arc = arc;
  if (grand) { nxMiBegin(el); nxMi.undim && nxMi.undim(); } else { lamp && nxMiLamp(el); nxMi.H && nxMi.H.z && (nxMi.H.z.remove(), nxMi.H.z = null); }
  lamp || grand || nxMiCover();
  nxMfMusic();
  if (!grand && !lamp) { first && nxMfFx("paper"); el.querySelector(".x").focus({preventScroll: true}); }
  try {
    await nxMfData();
    if (!nxMfX(id) && !nxMf.d.cases.some(c => c.id === id)) nxMf.id = null;      // a link to a premium file opens its preview
    nxMf.pre = nxMf.pre || (nxMnHow() ? [nxMf.d.M[4]] : Object.values(nxMf.d.M)).map(u => { const m = new Image(); m.src = u; return m; });      // still pictures: the poses change in the middle of a line
    if (!nxMf.on) return;
    nxMfRender();
  } catch (err) {
    nxMi.on && nxMiOver();
    if (nxMf.on) el.querySelector(".nxmf-body").innerHTML = `<div class="nxdv-load err">${nxV3T("Could not open the files now.", "Não deu para abrir o arquivo agora.")}<button class="nx-v3-open" data-mf type="button">${nxV3T("TRY AGAIN", "TENTAR DE NOVO")}</button></div>`;
  }
}
// the visitor leaves: the way out (nxMiBye), and the site. rep: by the back button, the address has changed already. (nxMfClose alone: another page of the site takes this place at once)
function nxMfExit(rep) {
  const shut = () => { nxMf.rep = rep ? 1 : 0; nxMfClose(); };
  if (!nxMf.on || nxMi.bye) return;
  nxMi.H && !nxMfStill() ? nxMiBye(shut) : shut();
}
function nxMfClose() {
  const el = document.getElementById("nxmf");
  if (!el || !nxMf.on) return;
  nxMfPlay(0);
  cancelAnimationFrame(nxMf.raf);
  nxMf.run++;
  nxDvMOn() && nxDvMStop();
  nxMf.on = false; nxMf.sc = null; nxMf.pos = null; nxMf.was = null;
  clearTimeout(nxMf.wt); nxMf.hio && nxMf.hio.disconnect(); nxMf.nr && nxMf.nr.disconnect();
  if (nxMi.on) { nxMiQuiet(); nxMi.hi = 0; nxMiOver(); }
  nxMfMusic();
  nxMnOff();
  NXDVM.root = "#nxdv"; NXDVM.pic = NXDVM.act = null; NXDVM.pose = -1;
  el.classList.remove("on", "reel");
  el.querySelectorAll("video").forEach(v => v.pause());
  el.innerHTML = "";
  document.documentElement.classList.remove("nxmf-on");
  if (!nxDv.on) document.documentElement.classList.remove("nxdv-lock");
  nxMfUrl(1);
  const b = nxMf.opener;
  nxMf.opener = null;
  b && b.isConnected && b.focus && b.focus({preventScroll: true});
}
function nxMfSelect(i) {
  const el = document.getElementById("nxmf"), c = nxMfC();
  if (!nxMf.seen) { nxMf.how = "skip"; nxMfSolved("", 1); }
  nxMfPlay(0);
  if (i != null) nxMfShut();
  nxMf.sel = i;
  if (i != null && nxMf.k <= i) nxMfStep(c.rows.length, 1);
  nxMfAsideSet();
  el.querySelectorAll(".nd,.ln").forEach(x => x.classList.toggle("sel", i != null && +x.dataset.i === i));
  nxMfBox().classList.toggle("has", i != null);
  if (i != null) el.querySelector(".nxmf-paper").scrollIntoView({block: "nearest", behavior: "smooth"});
}
function nxMfClick(e) {
  e.stopPropagation();
  const q = s => e.target.closest(s);
  if (e.defaultPrevented) return;
  if (q("a")) return;
  if (q("[data-mfmus]")) return nxMfMusic(1);
  if (q("[data-mfln]")) return nxMfLink(q("[data-mfln]"));
  if (q("[data-mfposx]") || e.target.classList.contains("nxmf-pos")) return void nxMfPosterClose();
  if (q("[data-mfsh]")) return nxMfShare();
  const xp = q("[data-mfx1]"), po = q("[data-mfpos]");
  if (xp) return void nxMfPostX(xp.dataset.mfx1);
  if (po) return nxMfPosterOpen(po.dataset.mfpos, po);
  if (q("[data-mfx]")) return nxMfExit();
  if (nxMfX(nxMf.id) && nxMfFilmClick(q)) return;
  if (q("[data-mfhome]")) return nxMfHome();
  if (q("[data-mfarc]")) { nxMf.arc = 1; nxMfFx("paper"); return nxMfRender(); }
  const go = q("[data-mfgo]"), bk = q("[data-mfbk]");
  if (go) { const s = document.getElementById("nxmf-b-" + go.dataset.mfgo); s && s.scrollIntoView({behavior: nxMfStill() ? "auto" : "smooth", block: "start"}); return; }
  if (bk) { navigator.clipboard && navigator.clipboard.writeText(nxMfBookPlain(nxMfC())).then(() => { bk.textContent = "✓ " + nxV3T("COPIED", "COPIADO"); setTimeout(() => { bk.textContent = nxV3T("COPY THE TEXT", "COPIAR O TEXTO"); }, 1500); }, () => {}); return; }
  const cp = q("[data-mfcopy]");
  if (cp) { navigator.clipboard && navigator.clipboard.writeText(cp.dataset.mfcopy).then(() => { cp.textContent = "✓"; setTimeout(() => { cp.textContent = "⧉"; }, 1400); }, () => {}); return; }
  if (q("[data-mfunl]")) return nxMfUnlock();
  const f = q("[data-mfc]");
  if (f) { nxMfFx("paper"); return nxMfGo(f.dataset.mfc); }
  const cs = q("[data-mfcs]");
  if (cs) { const o = nxMf.opener, t = cs.dataset.mfcs; nxMfClose(); if (!nxDv.on) nxDv.opener = o; return nxDvOpenCase(t); }
  const dv = q("[data-mfdv]");
  if (dv) { const o = nxMf.opener, id = dv.dataset.mfdv; nxMfClose(); return nxDvOpen(id, o); }
  if (q("[data-mfplay]")) return nxMfPlay(!nxMf.tm);
  if (q("[data-mfnext]")) return nxMf.sc.next && nxMf.sc.next();
  if (q("[data-mfauto2]")) {                       // "show me": she says so, and does it
    const sc = nxMf.sc, go = () => nxMf.on && nxMf.sc === sc && !nxMf.seen && sc.auto();
    nxMf.how = "auto";
    return sc && sc.auto && (nxDvMVoiceOn() ? nxMfSay("show", go) : go());
  }
  if (q("[data-mfauto]")) return nxMf.sc && nxMf.sc.auto && nxMf.sc.auto();
  if (q("[data-mfskip]")) { nxMf.how = "skip"; return nxMfSolved("", 1); }
  if (q("[data-dvmvo]")) return nxDvMVoice();
  if (q("[data-dvmagain]")) return nxMfPoke();
  if (q("[data-mfback]")) return nxMfSelect(null);
  const n = q("[data-mfn]");
  if (n) nxMfSelect(+n.dataset.mfn);
}
document.addEventListener("click", e => {
  const b = e.target.closest && e.target.closest("[data-mf]");
  if (!b) return;
  e.preventDefault();
  e.stopPropagation();
  nxMfOpen(b.dataset.mf || null, b);
}, true);
addEventListener("keydown", e => {
  if (!nxMf.on || nxMiKey(e)) return;
  if (e.key === "Escape") {
    e.preventDefault();
    e.stopImmediatePropagation();
    if (nxMfPosterClose()) return;
    if (nxMf.sel != null) nxMfSelect(null);
    else if (nxMf.id || nxMf.arc) nxMfHome();
    else nxMfExit();
  } else if ((e.key === "Enter" || e.key === " ") && e.target.matches && e.target.matches("[data-mfn]")) {
    e.preventDefault();
    e.target.dispatchEvent(new MouseEvent("click", {bubbles: true, cancelable: true}));
  } else if (e.key === "Tab") {
    const f = [...document.querySelectorAll((nxMf.pos ? "#nxmf .nxmf-pos" : "#nxmf") + " :is(a,button,input,video[controls],[tabindex='0'])")].filter(x => x.getClientRects().length);
    if (!f.length) return;
    if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
    else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
  }
}, true);
addEventListener("resize", () => {
  if (!nxMf.on || !nxMf.id) return;
  clearTimeout(nxMf.rs);
  nxMf.rs = setTimeout(() => { const b = nxMfBox(), c = b && nxMfC(); if (!b) return; if (nxMf.peek) nxMfPeekBoard(c, 1); else if (nxMf.seen) nxMfBoard(b); else if (c.kind === "hub") { const s = nxMf.st; nxMfScene(b); nxMfStage(s, 1); nxMf.sc.hint(); } else if (c.kind === "spread" || c.kind === "wheel") nxMf.sc.start(c, b); }, 180);
});
// the balance was read, or the wallet left: the seals of the office follow it (premium.js)
addEventListener("nx-premium", () => { if (nxMf.on && nxMf.d && !nxMf.id && document.querySelector("#nxmf .nxmf-ix")) { const b = document.querySelector("#nxmf .nxmf-desk"), t = document.createElement("div"); t.innerHTML = nxMfIndex(); b && b.replaceWith(t.querySelector(".nxmf-desk")); nxMfNear(); nxMfHiOn(); self.nxPrOk && nxPrOk() && !(NXPR && NXPR.open) && nxMfOnce("unlock"); } });
// direct link, back and forward
(() => {
  const go = () => {
    const at = nxMfAt(), arc = at === "archive" ? 1 : 0, id = arc ? "" : at;
    if (nxMi.bye) { nxMi.again = go; return; }      // the file is still falling: right after it
    if (at === undefined) return void (nxMf.on && nxMfExit(1));
    if (!nxV3.mf) return;
    nxMf.rep = 1;                 // the address is already in the history
    // a link to the file opens the file: the logo of the site (click, letters, 5.6 s) stays for who comes in by the front door
    nxMi.direct = Tt ? 1 : 0;
    if (Tt) { n(); K(); X("#intro").style.display = "none"; }
    const op = !nxMf.on || !nxMf.d ? nxMfOpen(id, null, arc) : 0;
    document.documentElement.classList.remove("nxmf-go");
    if (op) return;
    nxMf.id = id && (nxMfX(id) || nxMf.d.cases.some(c => c.id === id)) ? id : null;
    if (!nxMf.id) nxMf.arc = arc;
    nxMfRender();
  };
  addEventListener("popstate", go);      // also fires when only the # changes
  // the pack of the visitor's language comes a moment later than the page: wait for it, or the first texts stay in English
  let k = 0;
  const late = () => { try { return localStorage.getItem("nx_lang") === "pt" && !/^pt/.test(document.documentElement.lang); } catch (e) { return false; } };
  const w = () => { nxMfAt() !== undefined && (late() && k++ < 60 ? setTimeout(w, 50) : go()); };
  setTimeout(w, 0);
})();
