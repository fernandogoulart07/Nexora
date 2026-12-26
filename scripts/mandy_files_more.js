// ---- MANDY FILES, the file of 23/12/2026: two more kinds of case, each one whole in here (what it says, its bubbles, its table and
// its scene), and the seal FREE / 250K $NEXORA of every folder (the owner: "haverá arquivos grátis mas para acessar a maioria
// precisa ter o supply de 250k de Nexora"). mandy_files.js asks nxMfKinds[c.kind] before its own branches.
//   wheel  fake volume: a few wallets that trade among themselves in the same order. Scene: say who buys next.
//   burn   a dev that emptied the wallet in one move. Scene: pick the door the tokens went through. This one ends CLEARED.

// ---- free or premium
const nxMfLocked = c => !!self.NXPRC && !c.free && !(self.nxPrOk && nxPrOk());
function nxMfSeal(c) {
  if (!self.NXPRC) return "";
  const U = NXPRC.U[nxV3T("en", "pt")] || NXPRC.U.en, k = Math.round(NXPRC.min / 1000);
  return c.free ? `<span class="nxmf-seal free">${U.free}</span>` : self.nxPrOk && nxPrOk() ? "" : `<span class="nxmf-seal lock">${self.nxPrLock ? nxPrLock() : ""}${k}K $${_(NXPRC.sym)}</span>`;
}
const nxMfPremPic = {0: 0, 2: 2, 3: 3, 5: 5, 7: 7, 8: 8, 10: 10, 12: 10, 13: 10, 16: 16};
function nxMfSepia(p) { return nxMf.on && nxMf.d ? nxMf.d.M[nxMfPremPic[p] ?? 4] || nxMf.d.M[4] : ""; }      // for premium.js
// open a case: the whole file, or its preview when it is locked (nxMfRender decides)
function nxMfGo(id) {
  if (!nxMfX(id) && !nxMf.d.cases.some(x => x.id === id)) return;
  if (!nxMf.on) return void nxMfOpen(id);
  nxMf.id = id;
  nxMfRender();
}
// ---- the preview of a premium file (24/12/2026, the owner: "os casos que não são free dão uma prévia do caso, mas exigem o
// supply de 250k do token"): the first launches of the board, two numbers and the first proof with its transaction. The scene,
// the conclusion, the other proofs and the table stay closed (they are not written in the page at all) until the wallet has them.
const nxMfPeekN = n => Math.max(3, Math.min(6, Math.round(n / 5)));
const nxMfBars = (...w) => `<span class="nxmf-hid" aria-hidden="true">${w.map(x => `<i style="width:${x}%"></i>`).join("")}</span>`;
function nxMfPeek(c) {
  const x = nxMfCase(c), T = nxV3T, L = "ABCDEFGHIJ", list = nxMf.d.cases, nx = list[(list.indexOf(c) + 1) % list.length], n = nxMfAll(c).length, k = nxMfPeekN(c.rows.length), ad = (nxV3.mf.b || []).find(b => b.id === c.id), min = `${nxMfN(NXPRC.min)} $${_(NXPRC.sym)}`;
  const go = `<button class="go" data-mfunl type="button">${self.nxPrLock ? nxPrLock() : ""}${T("OPEN THE WHOLE CASE", "ABRIR O CASO COMPLETO")} · ${min}</button>`;
  return `<article class="nxmf-case peek k-${c.kind}">
    <div class="nxmf-hd${ad && ad.c ? " art" : ""}">${ad && ad.c ? `<img class="ar" src="${ad.c}" alt="" decoding="async">` : ""}<div class="tt"><small>${T("CASE", "CASO")} ${c.id} · ${nxMfDay(c.day)}${nxMfSeal(c)}</small><h2 id="nxmf-h">${_(x.name)}</h2><p class="st">${_(x.title)}</p></div>
      <div class="nxmf-stamp"><b>${T("PREVIEW", "PRÉVIA")}</b></div></div>
    <div class="nxmf-main"><section class="nxmf-set"><div class="nxmf-sh"><span class="nxmf-act"><i>${T("PREVIEW", "PRÉVIA")} · </i>${T("HOW IT STARTS", "COMO COMEÇA")}</span><span class="nxmf-now"></span></div>
      <div class="nxmf-bdw"><div class="nxmf-board"></div><div class="nxmf-cur"><p>${T(`These are ${k} of ${n}. The rest is in the whole case.`, `Estes são ${k} de ${n}. O resto está no caso completo.`)}</p>${go}</div></div></section>
      <aside class="nxmf-side">${nxMfMandy()}<div class="nxmf-paper"><h4>${T("PREVIEW", "PRÉVIA")}</h4><p>${_(x.line)}</p><div class="ls"><b>${T("IN THE WHOLE CASE", "NO CASO COMPLETO")}</b>
        <ul><li>${T("The scene for you to play", "A cena para você jogar")}: ${_(x.act.toLowerCase())}</li><li>${T("The conclusion and the lesson", "A conclusão e a lição")}</li><li>${T(`${x.ex.length} proofs, with the transactions`, `${x.ex.length} provas, com as transações`)}</li>
        <li>${T("The whole file: texts, drawings, links and hashes", "O dossiê inteiro: textos, desenhos, links e hashes")}</li><li>${T(`The ${n} lines of the file, step by step`, `As ${n} linhas do arquivo, passo a passo`)}</li><li>${T("The poster of who solves it", "O cartaz de quem resolve")}</li></ul></div></div></aside></div>
    <div class="nxmf-after"><div class="nxmf-stats">${x.stats.map(([a, b], j) => j < 2 ? `<div><b>${a}</b><span>${_(b)}</span></div>` : `<div class="no"><b>${nxMfBars(62)}</b><span>${_(b)}</span></div>`).join("")}</div>
      <h4>${T("EVIDENCE", "PROVAS")}</h4><div class="nxmf-ex">${x.ex.map((e, j) => `<div class="ex${j ? " no" : ""}"><span class="n">${L[j]}</span><h5>${_(e[0])}</h5>${j ? nxMfBars(100, 92, 48) : `<p>${_(e[1])}</p>${e[2] ? nxMfTx(e[2], T("SEE THE TRANSACTION", "VER A TRANSAÇÃO")) : ""}`}</div>`).join("")}</div>
      <div class="nxmf-unl"><div><h3>${T("The conclusion is in the whole case", "A conclusão está no caso completo")}</h3>
        <p>${T(`It opens with <b>${min}</b> in your wallet. No payment and no signature: I only read the balance.`, `Ele abre com <b>${min}</b> na sua carteira. Sem pagamento e sem assinatura: eu só leio o saldo.`)}</p></div>${go}</div></div>
    <div class="nxmf-nav"><button data-mfhome type="button">‹ ${T("ALL CASES", "TODOS OS CASOS")}</button><button data-mfc="${nx.id}" type="button">${T("NEXT CASE", "PRÓXIMO CASO")}: ${_(nxMfCase(nx).name)} ›${nxMfSeal(nx)}</button></div></article>`;
}
function nxMfPeekBoard(c, still) {
  const box = nxMfBox(), k = nxMfPeekN(c.rows.length);
  if (!box) return;
  nxMf.k = still ? k : 1;
  nxMfBoard(box);
  box.querySelector("svg").removeAttribute("role");
  box.querySelectorAll(".nd").forEach(g => {      // nothing to tap here; the closed ones have no name, no number and no color
    const i = +g.dataset.i;
    for (const a of ["data-mfn", "tabindex", "role", "aria-label"]) g.removeAttribute(a);
    if (i < k) return void (c.kind === "spread" && g.classList.replace("sold", "hold"));      // who sold is what the scene asks
    g.removeAttribute("data-i");
    g.setAttribute("class", "nd veil in");
    g.querySelectorAll("text").forEach(t => t.remove());
  });
  const put = [];         // the first ones stand side by side: a name that would touch another one waits for the whole case
  box.querySelectorAll(".nd:not(.veil)").forEach(g => {
    const b = [...g.querySelectorAll("text")].map(t => t.getBBox()), hit = b.some(r => put.some(q => r.x < q.x + q.width && q.x < r.x + r.width && r.y + 2 < q.y + q.height && q.y + 2 < r.y + r.height));
    hit ? g.querySelectorAll("text").forEach(t => t.remove()) : put.push(...b);
  });
  box.querySelectorAll(".ln").forEach(g => { +g.dataset.i >= k ? g.remove() : c.kind === "spread" && g.querySelectorAll(".sold").forEach(p => p.setAttribute("class", "hold")); });
}
function nxMfPeekRun(c) {
  const still = nxMfStill(), k = nxMfPeekN(c.rows.length), end = () => { const a = document.querySelector("#nxmf .peek"); a && a.classList.add("cut"); };
  nxMfPeekBoard(c, still);
  nxMfSay("peek");
  if (still) return end();
  nxMf.tm = setInterval(() => { nxMfStep(nxMf.k + 1); if (nxMf.k >= k) { clearInterval(nxMf.tm); nxMf.tm = 0; nxMfLater(end, 500); } }, 620);
}
function nxMfUnlock() {
  const c = nxMf.id && nxMfC();
  if (!c) return;
  const open = () => { if (!nxMf.on) return void nxMfOpen(c.id); if (nxMf.id === c.id && !nxMf.peek) return; nxMf.id = c.id; nxMfRender(); };
  nxPrGate("files", {sym: nxMfCase(c).name}, open) || open();
}
// the wallet got there with the preview open (the premium screen, when it is up, opens the case itself)
addEventListener("nx-premium", () => { if (nxMf.on && nxMf.d && nxMf.peek && nxMfC() && !nxMfLocked(nxMfC()) && !(self.NXPR && NXPR.open)) nxMfRender(); });
function nxMfAccess() {         // on the desk, over the folders
  if (!self.NXPRC || self.nxPrOk && nxPrOk()) return "";
  const n = nxMfN(NXPRC.min), f = nxMf.d.cases.filter(c => c.free).length, all = nxMf.d.cases.length;
  return `<p class="nxmf-acc"><span class="nxmf-seal free">${(NXPRC.U[nxV3T("en", "pt")] || NXPRC.U.en).free}</span> ${nxV3T(`${f} of the ${all} files are open to everyone.`, `${f} dos ${all} arquivos são abertos para todos.`)}
    ${nxV3T(`The others show a preview, and the whole case opens with <b>${n} $${_(NXPRC.sym)}</b> in your wallet. No payment: I only read the balance.`, `Os outros mostram uma prévia, e o caso completo abre com <b>${n} $${_(NXPRC.sym)}</b> na sua carteira. Sem pagamento: eu só leio o saldo.`)}</p>`;
}

const nxMfKinds = {
  wheel: {
    pose: 3,
    say(c) {
      const T = nxV3T, R = c.rows, n = R.length, h = (c.last - c.first) / 3600, vol = nxMfEth(c.vol), sw = nxMfN(c.swaps), top = R.reduce((a, r) => r.n > a.n ? r : a);
      return {
        name: T("The Music Box", "A Caixa de Música"), title: T(`${n} wallets, always in the same order`, `${n} carteiras, sempre na mesma ordem`), act: T("SAY WHO BUYS NEXT", "DIGA QUEM COMPRA AGORA"),
        line: T(`${nxMfSym(c.s)} showed ${vol} of trades. ${n} wallets made ${nxMfN(c.crew, 1)}% of it, taking turns.`, `${nxMfSym(c.s)} mostrava ${vol} em trocas. ${n} carteiras fizeram ${nxMfN(c.crew, 1)}% disso, uma de cada vez.`),
        subj: c.token, label: "TOKEN",
        stats: [[vol, T(`traded in ${nxMfN(h)} hours`, `negociados em ${nxMfN(h)} horas`)], [nxMfN(c.crew, 1) + "%", T(`of it by the same ${n} wallets`, `disso pelas mesmas ${n} carteiras`)], [nxMfSec(c.gap), T("from one buy to the next, typically", "entre uma compra e a seguinte, em geral")],
          [nxMfN(c.same) + "%", T("of the time the next buyer is the expected one", "das vezes quem compra é quem se espera")]],
        ex: [
          [T("The same few wallets", "As mesmas carteiras"), T(`${sw} trades by ${n + c.others} wallets. These ${n} made nearly all of them: ${nxDvShort(top.a)} alone traded ${nxMfN(top.n)} times.`, `${sw} trocas de ${n + c.others} carteiras. Estas ${n} fizeram quase todas: só a ${nxDvShort(top.a)} negociou ${nxMfN(top.n)} vezes.`), top.htx],
          [T("One after the other, in the same order", "Uma depois da outra, na mesma ordem"), T(`Each wallet buys, sells, and the next one buys. In ${nxMfN(c.same, 1)}% of the buys the one that follows is always the same wallet.`, `Cada carteira compra, vende, e a próxima compra. Em ${nxMfN(c.same, 1)}% das compras quem vem depois é sempre a mesma carteira.`), c.play[0][3]],
          [T("Almost nobody else", "Quase mais ninguém"), T(`The other ${c.others} wallets traded ${nxMfEth(c.othersEth)} in all.`, `As outras ${c.others} carteiras negociaram ${nxMfEth(c.othersEth)} no total.`), null],
          ...(c.pulled ? [[T("Then the music stopped", "Aí a música parou"), T(`On ${nxDvDate(c.pulled.ts)} the wallet that put the liquidity in took all of it out. The last trade was ${nxMfSec(c.pulled.ts - c.last)} earlier.`, `Em ${nxDvDate(c.pulled.ts)} a carteira que colocou a liquidez tirou tudo. A última troca foi ${nxMfSec(c.pulled.ts - c.last)} antes.`), c.pulled.tx]] : []),
        ],
        verdict: T(`The volume is not people. It is the same ETH going round between ${n} wallets, on a clock. Take them away and there is almost no trade left.`, `O volume não é gente. É o mesmo ETH dando voltas entre ${n} carteiras, no relógio. Tire elas e quase não sobra troca.`),
        unk: [T("Who runs the wallets. An address is not a name.", "Quem controla as carteiras. Endereço não é nome."), T("Whether anybody bought because of that volume, or lost money with it.", "Se alguém comprou por causa desse volume, ou perdeu dinheiro com ele.")],
        lesson: T("Volume is not people. Count the wallets, not the dollars.", "Volume não é gente. Conte as carteiras, não os dólares."),
      };
    },
    node: r => ({lab: r.a.slice(0, 6), sub: nxMfN(r.n) + "×", v: 5.5, cls: "hand"}),
    hub: "ETH",
    now: r => `<b>${nxDvShort(r.a)}</b> ${nxMfN(r.n)} ${nxV3T("trades", "trocas")} · ${nxMfEth(r.eth)}`,
    steps(c, r, li) {
      const i = c.rows.indexOf(r), nx = c.rows[(i + 1) % c.rows.length], T = nxV3T;
      return [li("+" + nxMfSec(r.hs), T("Buys for the first time", "Compra pela primeira vez"), r.htx, "tok"), li(nxMfN(r.n) + "×", T("Buys and sells, again and again", "Compra e vende, de novo e de novo") + ` <b>${nxMfEth(r.eth)}</b><small>${nxMfN(r.pct, 1)}% ${T("of the volume of the pool", "do volume do pool")}</small>`, null, "eth"),
        ...(r.stx ? [li("—", T("Its last sale when read", "A última venda dela na leitura"), r.stx, "sell")] : []), li("→", T("After it buys, the next is", "Depois dela, compra a") + ` ${nxMfAd(nx.a)}`, null)];
    },
    key: () => [["tok", nxV3T("in the order they buy", "na ordem em que compram")]],
    cols: () => [nxV3T("ADDRESS", "ENDEREÇO"), nxV3T("TRADES", "TROCAS"), "VOLUME", nxV3T("SHARE", "PARTE"), nxV3T("FIRST BUY", "1ª COMPRA"), "TX"],
    row: r => `<td>${nxMfAd(r.a)}</td><td>${nxMfN(r.n)}</td><td>${nxMfEth(r.eth)}</td><td>${nxMfN(r.pct, 2)}%</td><td>+${nxMfSec(r.hs)}</td><td>${nxMfTx(r.htx)}</td>`,
    did(c, v) { return v ? nxV3T(`I said who buys next, three times, after ${v} wrong ${v === 1 ? "guess" : "guesses"}. It is a machine.`, `Eu disse três vezes quem ia comprar, depois de errar ${v}. É uma máquina.`) : nxV3T("I said who buys next three times in a row. It is a machine.", "Eu disse três vezes seguidas quem ia comprar. É uma máquina."); },
  },
  burn: {
    pose: 0, cleared: 1,
    say(c) {
      const T = nxV3T, R = c.rows, b = R.find(r => r.k === "burn"), buys = R.filter(r => r.k === "buy"), l = R.find(r => r.k === "launch"), sent = R.filter(r => r.k === "sent"), p = nxMfN(b.pct, 2) + "%", s = nxMfSym(c.s), more = nxMfN(buys.reduce((a, r) => a + r.pct, 0), 2) + "%";
      return {
        name: T("The Suspect", "A Suspeita"), title: T("The dev emptied the wallet in one move", "O dev esvaziou a carteira de uma vez"), act: T("PICK THE DOOR", "ESCOLHA A PORTA"),
        line: T(`${p} of ${s} left the dev's wallet in one transaction. It was not a sale: it was burned.`, `${p} de ${s} saíram da carteira do dev numa transação. Não foi venda: foi queima.`),
        subj: c.dev, label: "DEV", note: T(`${s} is the token of this site. It was read with the same rules as every other case.`, `${s} é o token deste site. Foi lido com as mesmas regras de todos os outros casos.`),
        stats: [[nxMfN(b.n), T("tokens out in one transaction", "tokens para fora numa transação")], [p, T("of the supply", "da oferta")], [0, T("sales by the dev", "vendas do dev")], [buys.length, T("buys after the launch", "compras depois do lançamento")]],
        ex: [
          [T("He kept buying", "Ele continuou comprando"), T(`${nxMfN(l.pct, 2)}% at the launch, then ${buys.length} more buys: +${more}.`, `${nxMfN(l.pct, 2)}% no lançamento, depois mais ${buys.length} compras: +${more}.`), buys[0] && buys[0].htx],
          [T("Then all of it left at once", "Aí tudo saiu de uma vez"), T(`${nxMfN(b.n)} tokens, ${p} of the supply, on ${nxDvDate(b.ts)}. That is what looks bad from outside.`, `${nxMfN(b.n)} tokens, ${p} da oferta, em ${nxDvDate(b.ts)}. É o que parece ruim olhando de fora.`), b.htx],
          [T("To an address nobody can open", "Para um endereço que ninguém abre"), T("0x000…dEaD is where tokens are burned. What goes in does not come out.", "0x000…dEaD é onde tokens são queimados. O que entra não sai."), b.htx],
        ],
        verdict: T("Cleared. The dev did not sell and did not hide it: he burned everything this wallet held.", "Inocentado. O dev não vendeu e não escondeu: queimou tudo o que esta carteira tinha."),
        unk: [T("What comes next. A burn shows what he did, not what he will do.", "O que vem depois. Uma queima mostra o que ele fez, não o que vai fazer."), T("Other wallets he may have: here only the wallet that launched the token was read.", "Outras carteiras que ele possa ter: aqui só foi lida a carteira que lançou o token."), ...(sent.length ? [T(`${sent.length} small transfers that were not sales.`, `${sent.length} transferências pequenas que não foram vendas.`)] : [])],
        lesson: T("A big transfer is not a sale. Look at where it went.", "Transferência grande não é venda. Veja para onde foi."),
      };
    },
    node: r => ({lab: {launch: nxV3T("LAUNCH", "LANÇOU"), buy: nxV3T("BUY", "COMPRA"), burn: nxV3T("BURN", "QUEIMA"), sent: nxV3T("SENT", "ENVIO")}[r.k], sub: (r.k === "burn" ? "−" : "+") + nxMfN(r.pct, 2) + "%", v: r.pct * 9, cls: r.k === "burn" ? "sold" : "hold"}),
    hub: "TX",
    now: r => `<b>${nxMfKinds.burn.node(r).lab}</b> ${nxDvDate(r.ts)} · ${nxMfN(r.pct, 2)}%`,
    head: (c, r) => nxMfKinds.burn.node(r).lab,
    steps(c, r, li) {
      const T = nxV3T, t = {launch: T("Launches the token and keeps", "Lança o token e fica com"), buy: T("Buys more", "Compra mais"), burn: T("Sends everything to 0x000…dEaD", "Manda tudo para 0x000…dEaD"), sent: T("Sends to another address", "Manda para outro endereço")}[r.k];
      return [li(nxDvDate(r.ts).split(" ").slice(0, 2).join(" "), `${t} <b>${nxMfN(r.pct, 2)}%</b><small>${nxMfN(r.n)} tokens</small>`, r.htx, r.k === "burn" ? "sell" : "tok")];
    },
    key: () => [["hold", nxV3T("came in", "entrou")], ["sell", nxV3T("burned", "queimado")]],
    cols: () => [nxV3T("MOVE", "MOVIMENTO"), nxV3T("WHEN", "QUANDO"), "TOKENS", nxV3T("SHARE", "PARTE"), "TX"],
    row: r => `<td><b>${nxMfKinds.burn.node(r).lab}</b></td><td>${nxDvDate(r.ts)}</td><td>${nxMfN(r.n)}</td><td class="${r.k === "burn" ? "r" : ""}">${r.k === "burn" ? "−" : "+"}${nxMfN(r.pct, 2)}%</td><td>${nxMfTx(r.htx)}</td>`,
    did(c, v) { const p = nxMfN(c.rows.find(r => r.k === "burn").pct, 2) + "%"; return v ? nxV3T(`I opened ${v} wrong ${v === 1 ? "door" : "doors"} before I found the ${p}: burned, not sold.`, `Abri ${v} ${v === 1 ? "porta errada" : "portas erradas"} antes de achar os ${p}: queimados, não vendidos.`) : nxV3T(`I found the ${p} behind the first door: burned, not sold.`, `Achei os ${p} na primeira porta: queimados, não vendidos.`); },
  },
};

// ---- the scenes
// The Music Box: the real buys of the pool light up one by one; three times it stops and the visitor says who comes next
nxMfScenes.wheel = {
  start(c, box) {
    const n = c.rows.length, W = Math.max(300, box.clientWidth), nar = W < 560, H = nar ? 400 : Math.max(430, Math.min(520, W * .6)), cx = W / 2, cy = H / 2, rx = W / 2 - (nar ? 30 : 74), ry = H / 2 - 44, r = nar ? 11 : 17;
    this.c = c; this.k = 0; this.hit = 0; this.bad = 0; this.ask = 0; this.end = 0;
    this.P = c.rows.map((_r, i) => { const a = -Math.PI / 2 + i / n * 2 * Math.PI; return [cx + rx * Math.cos(a), cy + ry * Math.sin(a)]; });
    box.innerHTML = `<svg class="nxmf-whl" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="group" aria-label="${nxV3T("The wheel of wallets", "A roda das carteiras")}"><defs>${nxMfGrads()}</defs>
      <ellipse class="gd" cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}"/><g class="tr"></g>
      <g class="ct"><text class="q" x="${cx}" y="${cy - 8}" text-anchor="middle"></text><text class="s" x="${cx}" y="${cy + 22}" text-anchor="middle"></text></g>
      ${this.P.map(([x, y], i) => `<g class="wn" data-w="${i}" tabindex="0" role="button" aria-label="${nxDvShort(c.rows[i].a)}"><circle class="hit" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r + 9}"/><circle class="sp" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}"/>
        ${nar ? "" : `<text class="l2" x="${x.toFixed(1)}" y="${(y + r + 13).toFixed(1)}" text-anchor="middle">${c.rows[i].a.slice(0, 6)}</text>`}</g>`).join("")}</svg>`;
    const tap = e => { const g = e.target.closest(".wn"); g && this.tap(+g.dataset.w); };
    box.onclick = tap;
    box.onkeydown = e => { if ((e.key === "Enter" || e.key === " ") && e.target.closest(".wn")) { e.preventDefault(); tap(e); } };
    this.txt("", nxV3T("watch the order", "olhe a ordem"));
    this.bar();
    nxMfSay("whl_open");
    nxMfLater(() => this.run(6), 1500);
  },
  bar() { nxMfCtl(`<span class="nxmf-stn w">${nxV3T("PREDICTED", "ACERTOS")} <b>${this.hit}</b> / 3${this.bad ? ` · ${nxV3T("WRONG", "ERROS")} <b class="r">${this.bad}</b>` : ""}</span>`); },
  txt(q, s) { const b = nxMfBox(); b.querySelector(".ct .q").textContent = q; b.querySelector(".ct .s").textContent = s; },
  light(slow) {                 // one real buy
    const b = nxMfBox(), p = this.c.play[this.k % this.c.play.length], i = p[0], g = b.querySelector(`[data-w="${i}"]`), a = this.last;
    b.querySelectorAll(".wn.on").forEach(x => x.classList.remove("on"));
    g.classList.add("on", "was");
    if (a != null) { const [x0, y0] = this.P[a], [x1, y1] = this.P[i]; b.querySelector(".tr").insertAdjacentHTML("beforeend", `<path pathLength="1" d="M${x0.toFixed(1)},${y0.toFixed(1)} L${x1.toFixed(1)},${y1.toFixed(1)}"/>`); }
    this.last = i; this.k++;
    nxMfFx("note", this.k);
    slow && this.txt(nxMfEth(p[2]), nxV3T("bought by ", "compra da ") + nxDvShort(this.c.rows[i].a));
  },
  run(n) { if (!n) return void this.stop(); this.light(1); nxMfLater(() => this.run(n - 1), 560); },
  stop() { this.ask = 1; nxMfBox().querySelector("svg").classList.add("ask"); this.txt("?", nxV3T("who buys next? tap", "quem compra agora? toque")); },
  tap(i) {
    if (!this.ask || this.end) return;
    const ok = i === this.c.play[this.k][0], b = nxMfBox();
    if (!ok) { const g = b.querySelector(`[data-w="${i}"]`); this.bad++; this.bar(); g.classList.remove("no"); void g.getBoundingClientRect(); g.classList.add("no"); nxMfFx("card"); return void nxMfSay("sec_wrong"); }
    this.ask = 0; this.hit++;
    b.querySelector("svg").classList.remove("ask");
    this.bar(); this.light(1); nxMfFx("found");
    if (this.hit < 3) { this.hit === 1 && nxMfSay("whl_ok"); return void nxMfLater(() => this.run(3), 900); }
    this.end = 1;
    nxMfRec(this.bad);
    nxMfSay("whl_all");
    let n = this.c.rows.length;
    const go = () => { if (!n--) return void nxMfLater(() => nxMfSolved(""), 1500); this.light(); nxMfLater(go, 95); };
    nxMfLater(() => { this.txt(nxMfN(this.c.crew, 1) + "%", nxV3T("of the volume, in a circle", "do volume, em círculo")); go(); }, 700);
  },
  next() { return this.c.play[this.k][0]; },
  auto() { const go = () => { if (this.end) return; this.ask && this.tap(this.c.play[this.k][0]); nxMfLater(go, 700); }; go(); },
};

// The Suspect: the bag left the wallet; behind which door is it?
nxMfScenes.burn = {
  start(c, box) {
    const T = nxV3T, r = this.r = c.rows.find(x => x.k === "burn"), D = [["sold", T("THE DEV SOLD IT", "O DEV VENDEU")], ["hid", T("THE DEV HID IT", "O DEV ESCONDEU")], ["burn", T("THE DEV BURNED IT", "O DEV QUEIMOU")]];
    this.c = c; this.bad = 0; this.end = 0;
    box.innerHTML = `<div class="nxmf-drs"><div class="nxmf-tgt"><small>${nxMfSym(c.s)} · ${nxDvDate(r.ts)}</small><strong>${nxMfN(r.n)}</strong><span>${T(`tokens, ${nxMfN(r.pct, 2)}% of the supply, left the dev's wallet in one transaction`, `tokens, ${nxMfN(r.pct, 2)}% da oferta, saíram da carteira do dev numa transação`)}</span>
      <code>${T("to", "para")} ${_(r.a.slice(0, 22))}<wbr>${_(r.a.slice(22, 38))}<b>dEaD</b></code></div>
      <div class="ds">${D.map(([k, l]) => `<button class="nxmf-dr k-${k}" data-mfdoor="${k}" type="button"><span class="in">${k === "burn" ? "<i></i><i></i><i></i><i></i><i></i><b></b>" : `<em>${k === "sold" ? T("No swap in this transaction.", "Não há swap nesta transação.") : T("Nobody holds a key to this address.", "Ninguém tem a chave deste endereço.")}</em>`}</span><span class="lf"><u></u></span><span class="nm">${l}</span></button>`).join("")}</div></div>`;
    box.onclick = e => { const b = e.target.closest("[data-mfdoor]"); b && this.open(b); };
    nxMfCtl(`<span class="nxmf-stn w">${T("Read the address. Open one door.", "Leia o endereço. Abra uma porta.")}</span>`);
    nxMfSay("sus_look", () => nxMfLater(() => this.end || nxMfSay("sus_open"), 250));
  },
  open(b) {
    if (this.end || b.classList.contains("op")) return;
    b.classList.add("op");
    nxMfFx("door");
    if (b.dataset.mfdoor !== "burn") { this.bad++; return void nxMfLater(() => nxMfSay("sus_no"), 450); }
    this.end = 1;
    nxMfRec(this.bad);
    const box = nxMfBox(), s = box.querySelector(".nxmf-tgt strong"), n = this.r.n, t0 = performance.now(), sc = nxMf.sc;
    nxMfFx("fire");
    box.querySelector(".nxmf-drs").classList.add("hot");
    const loop = now => { if (nxMf.sc !== sc || !nxMf.on) return; const q = Math.min(1, Math.max(0, (now - t0 - 500) / 2400)); s.textContent = nxMfN(Math.round(n * (1 - q * q * (3 - 2 * q)))); q < 1 && (nxMf.raf = requestAnimationFrame(loop)); };
    nxMf.raf = requestAnimationFrame(loop);
    nxMfCtl(`<span class="nxmf-stn w">${nxV3T("Burned.", "Queimado.")} <b>0</b> ${nxV3T("sales by the dev.", "vendas do dev.")}</span>${nxMfTx(this.r.htx)}`);
    nxMfSay("burnall", () => nxMfLater(() => nxMfSolved("clean"), 900));
  },
  auto() { this.open(nxMfBox().querySelector('[data-mfdoor="burn"]')); },
};
function nxMfScenesDbg() { return nxMfScenes.wheel.next(); }      // for tests
