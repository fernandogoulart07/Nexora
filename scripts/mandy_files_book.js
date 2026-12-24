// ---- MANDY FILES, the written file of every case (24/12/2026). Owner: "os casos também estão incompletos, no files além da aba interativa,
// logo abaixo tem textos com imagens didáticas, links, hashs e etc". Right under the scene of each case, always open: the whole case
// typed on paper, in numbered parts, with drawings that explain the trick, charts made from the rows of the case, the links of each
// part and every hash in full at the end; and a button that copies all of it as text. Case 008 has its own (mandy_files_film.js).
// The end of this file is the ARCHIVE: "os casos que estiverem fechados jogue em uma pasta de arquivados, que será uma parte do site".
//   nxMfBooks[kind](c, x, k) → {intro: [text], strip: [[drawing, caption] × 4], figs: {index of the evidence: figure}, more: [part], check: [text]}
//   k.tx(hash, what) / k.ad(address, what) / k.u(url, what) → "[n]", a reference of the part it was written in

// ---- drawings: one flat set of figures, ink on paper, on a 220 × 150 panel
const nxMfInk = {
  man: (x, y, s = 1, band = "#a3121f", f = "#21170d") => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-26 44 C-26 16 -14 12 -7 10 L-7 2 H7 L7 10 C14 12 26 16 26 44 Z" fill="${f}"/><ellipse cx="0" cy="-6" rx="9.5" ry="11" fill="#e8d3a4" stroke="${f}" stroke-width="2"/><path d="M-13 -13 C-14 -31 -6 -31 0 -28 C6 -31 14 -31 13 -13 Z" fill="${f}"/><rect x="-13" y="-18" width="26" height="5" fill="${band}"/><ellipse cx="0" cy="-12" rx="21" ry="4.2" fill="${f}"/></g>`,
  coin: (x, y, r = 10, t = "Ξ") => `<g transform="translate(${x} ${y})"><circle r="${r}" fill="#e0a94c" stroke="#5a3a10" stroke-width="2"/><text y="${r * .38}" text-anchor="middle" font-size="${r * 1.1}" fill="#5a3a10">${t}</text></g>`,
  sack: (x, y, s = 1, t = "") => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-7 -20 L7 -20 L4 -12 C20 -4 23 18 14 22 H-14 C-23 18 -20 -4 -4 -12 Z" fill="#b07d2e" stroke="#4a300c" stroke-width="2.2"/><path d="M-6 -12 H6" stroke="#4a300c" stroke-width="3"/>${t ? `<text y="11" text-anchor="middle" font-size="12" fill="#21170d">${t}</text>` : ""}</g>`,
  bag: (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-9 -14 V-19 a3 3 0 0 1 3 -3 H6 a3 3 0 0 1 3 3 V-14" fill="none" stroke="#21170d" stroke-width="3.4"/><rect x="-27" y="-14" width="54" height="32" rx="4" fill="#8a5a2a" stroke="#21170d" stroke-width="2"/><path d="M-27 -1 H27 M-17 -14 V18 M17 -14 V18" stroke="#4a2c10" stroke-width="2.6"/><rect x="-5" y="-5" width="10" height="8" fill="#e9b65a" stroke="#21170d" stroke-width="1.4"/></g>`,
  clock: (x, y, r = 20, f = .3) => { const a = f * 2 * Math.PI, X = r * .84 * Math.sin(a), Y = -r * .84 * Math.cos(a); return `<g transform="translate(${x} ${y})"><circle r="${r}" fill="#f6ebcf" stroke="#21170d" stroke-width="3"/><path d="M0 0 V${(-r * .84).toFixed(1)} A${(r * .84).toFixed(1)} ${(r * .84).toFixed(1)} 0 ${f > .5 ? 1 : 0} 1 ${X.toFixed(1)} ${Y.toFixed(1)} Z" fill="#a3121f"/><path d="M0 0 L${X.toFixed(1)} ${Y.toFixed(1)}" stroke="#21170d" stroke-width="2.4"/><circle r="2.6" fill="#21170d"/></g>`; },
  bot: (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M0 -24 V-32" stroke="#21170d" stroke-width="3"/><circle cy="-34" r="3.6" fill="#a3121f"/><rect x="-20" y="-24" width="40" height="28" rx="6" fill="#6b5a3c" stroke="#21170d" stroke-width="2.4"/><circle cx="-8" cy="-11" r="4.4" fill="#ff5a68"/><circle cx="8" cy="-11" r="4.4" fill="#ff5a68"/><path d="M-9 -1 H9" stroke="#21170d" stroke-width="2.6"/><path d="M-16 8 H16 L21 38 H-21 Z" fill="#524329" stroke="#21170d" stroke-width="2.4"/></g>`,
  tank: (x, y, w, h, f) => `<g transform="translate(${x} ${y})"><rect x="${-w / 2 + 3}" y="${(h / 2 - 3 - (h - 6) * f).toFixed(1)}" width="${w - 6}" height="${((h - 6) * f).toFixed(1)}" fill="#c98f35"/><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="5" fill="none" stroke="#21170d" stroke-width="3"/><path d="M${-w / 2 - 5} ${-h / 2} H${w / 2 + 5}" stroke="#21170d" stroke-width="4" stroke-linecap="round"/></g>`,
  tag: (x, y, t, k = "", z = 12) => `<g transform="translate(${x} ${y})"><rect x="${(-t.length * z * .31 - 6).toFixed(1)}" y="${-z}" width="${(t.length * z * .62 + 12).toFixed(1)}" height="${z * 1.55}" rx="2" fill="${k === "r" ? "#a3121f" : k === "d" ? "#21170d" : "#f6ebcf"}" stroke="#21170d" stroke-width="1.2"/><text y="${(z * .22).toFixed(1)}" text-anchor="middle" font-size="${z}" fill="${k ? "#fff6df" : "#21170d"}">${t}</text></g>`,
  arr: (x1, y1, x2, y2, c = "#21170d", b = 0) => { const mx = (x1 + x2) / 2 - (y2 - y1) * b, my = (y1 + y2) / 2 + (x2 - x1) * b, d = Math.hypot(x2 - mx, y2 - my) || 1, ux = (x2 - mx) / d, uy = (y2 - my) / d; return `<path d="M${x1} ${y1} Q${mx.toFixed(1)} ${my.toFixed(1)} ${(x2 - ux * 6).toFixed(1)} ${(y2 - uy * 6).toFixed(1)}" fill="none" stroke="${c}" stroke-width="3" stroke-linecap="round"/><path d="M${x2} ${y2} L${(x2 - ux * 11 - uy * 6).toFixed(1)} ${(y2 - uy * 11 + ux * 6).toFixed(1)} L${(x2 - ux * 11 + uy * 6).toFixed(1)} ${(y2 - uy * 11 - ux * 6).toFixed(1)} Z" fill="${c}"/>`; },
  tok: (x, y, r, t = "$", f = 0) => `<g transform="translate(${x} ${y})"><circle r="${r}" fill="#f6ebcf" stroke="#21170d" stroke-width="2.6"/>${f ? `<path d="M0 0 V${-r + 2} A${r - 2} ${r - 2} 0 ${f > .5 ? 1 : 0} 1 ${((r - 2) * Math.sin(f * 6.2832)).toFixed(1)} ${(-(r - 2) * Math.cos(f * 6.2832)).toFixed(1)} Z" fill="#a3121f"/>` : ""}<text y="${r * .3}" text-anchor="middle" font-size="${Math.min(r * .95, 40 / Math.max(2, t.length) * 1.5)}" fill="#21170d">${t}</text></g>`,
  fire: (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M0 -40 C14 -22 28 -12 24 10 C22 26 10 32 0 32 C-10 32 -22 26 -24 10 C-26 -4 -12 -8 -12 -24 C-4 -20 0 -28 0 -40 Z" fill="#c8431b"/><path d="M2 -14 C10 -2 16 4 13 16 C11 26 5 30 0 30 C-6 30 -13 25 -13 14 C-13 4 -4 4 2 -14 Z" fill="#f0a531"/></g>`,
  glass: (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><circle r="19" fill="rgba(255,250,232,.55)" stroke="#21170d" stroke-width="5"/><path d="M14 14 L33 33" stroke="#21170d" stroke-width="9" stroke-linecap="round"/></g>`,
  loaf: (x, y, s = 1, cut = 0) => `<g transform="translate(${x} ${y}) scale(${s})"><ellipse rx="46" ry="33" fill="#a8672b" stroke="#21170d" stroke-width="2.6"/><ellipse cy="-4" rx="37" ry="24" fill="#cf9148"/><path d="M-22 -14 Q-14 -4 -20 8 M-2 -18 Q6 -6 -1 10 M18 -14 Q26 -4 19 8" fill="none" stroke="#6d3d12" stroke-width="3" stroke-linecap="round"/>${cut ? '<path d="M0 -2 L30 -29 A46 33 0 0 1 46 2 Z" fill="#f3dfb2" stroke="#21170d" stroke-width="2"/>' : ""}</g>`,
  crowd: (x, y, s = 1) => [[-26, 5], [26, 5], [0, 0]].map(([a, b]) => nxMfInk.man(x + a * s, y + b * s, .62 * s, "#7a6a48", "#4a3b25")).join(""),
  doc: (x, y, w, h) => `<g transform="translate(${x - w / 2} ${y - h / 2})"><rect width="${w}" height="${h}" fill="#f6ebcf" stroke="#21170d" stroke-width="2"/>${Array.from({length: Math.floor((h - 14) / 9)}, (_v, i) => `<path d="M8 ${12 + i * 9} H${w - (i % 3 ? 10 : 22)}" stroke="#8a7650" stroke-width="2"/>`).join("")}</g>`,
  bars: (x, y, V, c = "#a3121f") => V.map((v, i) => `<rect x="${x + i * 11}" y="${y - v}" width="8" height="${v}" fill="${c}"/>`).join(""),
};
function nxMfStrip(P) {
  return `<div class="nxmf-strip">${P.map(([d, t], i) => `<figure><svg viewBox="0 0 220 150" role="img" aria-label="${_(t)}"><rect width="220" height="150" fill="#d3bd8f"/><path d="M0 118 H220 V150 H0 Z" fill="#bda373"/>${d}</svg><figcaption><b>${i + 1}</b>${_(t)}</figcaption></figure>`).join("")}</div>`;
}

const nxMfDd = ts => new Intl.DateTimeFormat(nxV3T("en-US", "pt-BR"), {timeZone: "UTC", day: "2-digit", month: "2-digit"}).format(ts * 1000);
// ---- charts, made of the rows of the case. One colour carries the story (red); everything else is ink. A tap or the mouse reads each mark
const nxMfTip = t => ` data-tip="${_(t)}"`;
const nxMfFig = (t, sub, body, cls = "") => `<figure class="nxmf-fg ${cls}"><figcaption>${_(t)}${sub ? `<small>${_(sub)}</small>` : ""}</figcaption>${body}</figure>`;
function nxMfCols(t, sub, D) {          // D: [{v, l, tip, hi}]
  const m = Math.max(...D.map(d => d.v), 1e-9), all = D.length <= 8, top = D.findIndex(d => d.v === m), step = Math.ceil(D.length / 8);
  return nxMfFig(t, sub, `<div class="nxmf-cols">${D.map((d, i) => `<span class="${d.hi ? "hi" : ""}"${nxMfTip(d.tip || d.l + ": " + nxMfN(d.v))}><b>${all || i === top ? d.s || nxMfN(d.v) : ""}</b><i style="height:${Math.max(d.v ? 1.5 : 0, d.v / m * 100).toFixed(1)}%"></i><small>${all || i % step === 0 ? _(d.l) : ""}</small></span>`).join("")}</div>`);
}
function nxMfBarsH(t, sub, D) {         // D: [{l, v, s (what is written at the end), hi, tip}]
  const m = Math.max(...D.map(d => d.v), 1e-9);
  return nxMfFig(t, sub, `<div class="nxmf-hb">${D.map(d => `<div class="${d.hi ? "hi" : ""}"${nxMfTip(d.tip || `${d.l}: ${d.s}`)}><span>${d.h || _(d.l)}</span><p><i style="width:${Math.max(.6, d.v / m * 100).toFixed(2)}%"></i><b>${_(d.s)}</b></p></div>`).join("")}</div>`);
}
function nxMfLanes(t, sub, L, t0, t1) { // L: [{l, D: [{ts, tip, k}]}]: one lane per name, one dot per token
  const x = v => ((v - t0) / Math.max(1, t1 - t0) * 100).toFixed(2), n = 4;
  return nxMfFig(t, sub, `<div class="nxmf-lan">${L.map(l => `<div><span>${_(l.l)}</span><p>${l.D.map(d => `<i class="${d.k}" style="left:${x(d.ts)}%"${nxMfTip(d.tip)}></i>`).join("")}</p></div>`).join("")}<div class="ax"><span></span><p>${Array.from({length: n + 1}, (_v, i) => `<small style="left:${i * 100 / n}%">${nxMfDd(t0 + (t1 - t0) * i / n)}</small>`).join("")}</p></div></div>`);
}
// how many fall in each slot of time: [[top in seconds, label]…]
const nxMfSlots = (V, S) => S.map(([b, l], i) => { const a = i ? S[i - 1][0] : -1, n = V.filter(v => v > a && v <= b).length; return {v: n, l, tip: `${l}: ${nxMfN(n)}`}; });
const nxMfDays = R => { const m = new Map(); R.forEach(r => { const d = new Date((r.ts - 10800) * 1000).toISOString().slice(0, 10); m.set(d, (m.get(d) || 0) + 1); }); const k = [...m.keys()].sort(), out = []; for (let t = Date.parse(k[0]); t <= Date.parse(k[k.length - 1]); t += 864e5) { const d = new Date(t).toISOString().slice(0, 10); out.push({v: m.get(d) || 0, l: nxMfDay(d).slice(0, 5)}); } return out; };

// ---- what is written in each file
const nxMfBooks = {
  hub(c, x, k) {
    const T = nxV3T, R = c.rows, I = nxMfInk, m = c.money, spent = m.launch + m.buyEth, D = nxMfDemo(c), r = D.r, p = r.path, ss = R.map(q => q.ss).filter(Number.isFinite);
    return {
      intro: [T(`On the surface, ${R.length} different people launched ${R.length} different tokens. None of these devs sold anything: whoever checks only the dev's wallet sees clean hands.`, `Por fora, ${R.length} pessoas diferentes lançaram ${R.length} tokens diferentes. Nenhum desses devs vendeu nada: quem confere só a carteira do dev vê mãos limpas.`),
        T(`Now look at where the tokens went. All of the bags ended in the same wallet ${k.ad(c.wallet, "the wallet of this case")}, and it sold each of them within ${nxMfSec(Math.max(...ss))}.`, `Agora veja para onde os tokens foram. Todos os pacotes terminaram na mesma carteira ${k.ad(c.wallet, "a carteira deste caso")}, e ela vendeu cada um em até ${nxMfSec(Math.max(...ss))}.`)],
      strip: [[I.man(48, 82, 1.1) + I.man(168, 88, .8, "#7a6a48") + I.arr(80, 70, 136, 74, "#21170d", -.18) + I.coin(108, 50, 12), T("The Boss sends ETH to a bridge wallet.", "O Chefão manda ETH para uma carteira-ponte.")],
        [I.man(40, 88, .8, "#7a6a48") + I.man(112, 88, .85, "#d9c79a") + I.arr(62, 74, 88, 74) + I.arr(136, 74, 164, 66) + I.tok(188, 62, 21, "NEW") + I.coin(74, 52, 9), T("The bridge pays a brand-new dev, and he launches a token.", "A ponte paga um dev novinho, e ele lança um token.")],
        [I.man(50, 88, .85, "#d9c79a") + I.man(172, 82, 1.1) + I.arr(78, 70, 138, 66, "#21170d", -.16) + I.sack(108, 52, .95, "100%"), T("The dev hands him the whole bag. That is not a sale.", "O dev entrega a ele o pacote inteiro. Isso não é venda.")],
        [I.man(44, 82, 1.1) + I.arr(74, 72, 138, 82, "#a3121f") + I.sack(106, 56, .8) + I.tank(172, 88, 52, 56, .5) + I.clock(176, 32, 17, .2), T(`${nxMfSec(nxMfMed(ss))} later, in general, he sells it.`, `Em geral ${nxMfSec(nxMfMed(ss))} depois, ele vende.`)]],
      figs: {0: nxMfCols(T("Launches of this farm, day by day", "Lançamentos desta fazenda, dia a dia"), T("each one with its own throwaway dev", "cada um com o seu dev descartável"), nxMfDays(R)),
        3: nxMfBarsH(T("Money in, money out", "Dinheiro que entrou, dinheiro que voltou"), T("ETH, without the creator fees of the launchpad", "em ETH, sem as taxas de criador do launchpad"), [{l: T("spent on launches", "gasto em lançamentos"), v: m.launch, s: nxMfEth(m.launch)}, {l: T("spent buying them", "gasto comprando os tokens"), v: m.buyEth, s: nxMfEth(m.buyEth)}, {l: T("came back from sales", "voltou das vendas"), v: m.saleEth, s: nxMfEth(m.saleEth), hi: 1}])},
      more: [[T("One launch, from start to end", "Um lançamento, do começo ao fim"), [["p", T(`Take ${nxMfSym(r.s)}, ${nxDvDate(r.ts)}. It is the one of the scene above.`, `Pegue o ${nxMfSym(r.s)}, de ${nxDvDate(r.ts)}. É o da cena aqui em cima.`)],
        ...p.map((q, i) => ["li", T(`${nxMfSec(Math.abs(q[4]))} before the launch, ${nxMfEth(q[2])} go from ${nxDvShort(q[0])} to ${nxDvShort(q[1])}. ${k.tx(q[3], "ETH " + (i + 1))}`, `${nxMfSec(Math.abs(q[4]))} antes do lançamento, ${nxMfEth(q[2])} vão de ${nxDvShort(q[0])} para ${nxDvShort(q[1])}. ${k.tx(q[3], "ETH " + (i + 1))}`)]),
        ["li", T(`The dev launches with ${nxMfEth(r.eth)} and gets ${nxMfN(r.got, 2)}% of the supply. ${k.tx(r.tx, "launch")}`, `O dev lança com ${nxMfEth(r.eth)} e fica com ${nxMfN(r.got, 2)}% da oferta. ${k.tx(r.tx, "lançamento")}`)],
        ["li", T(`${nxMfSec(r.hs)} later he sends ${nxMfN(r.pct, 2)}% to the Boss. ${k.tx(r.htx, "hand-over")}`, `${nxMfSec(r.hs)} depois manda ${nxMfN(r.pct, 2)}% para o Chefão. ${k.tx(r.htx, "entrega")}`)],
        ["li", T(`${nxMfSec(r.ss)} after getting it, the Boss sells. ${k.tx(r.stx, "sale")}`, `${nxMfSec(r.ss)} depois de receber, o Chefão vende. ${k.tx(r.stx, "venda")}`)],
        ...(r.back ? [["li", T(`And the dev sends back the change: ${nxMfEth(r.back[0])}. ${k.tx(r.back[1], "change")}`, `E o dev devolve o troco: ${nxMfEth(r.back[0])}. ${k.tx(r.back[1], "troco")}`)]] : [])]]],
      check: [T("Open the token on the explorer and go to the transfers of the creator's wallet, not to its sales.", "Abra o token no explorador e vá nas transferências da carteira do criador, não nas vendas."), T("See who received the tokens. Open that wallet.", "Veja quem recebeu os tokens. Abra essa carteira."), T(`If it received tokens from many different creators, you found the pocket. Try it with this one: ${k.ad(c.wallet, "the Boss")}`, `Se ela recebeu tokens de muitos criadores diferentes, você achou o bolso. Teste com esta: ${k.ad(c.wallet, "o Chefão")}`)],
    };
  },
  clones(c, x, k) {
    const T = nxV3T, R = c.rows, I = nxMfInk, m = R.find(r => r.t === c.token), sold = R.filter(r => r.sold > 0), none = R.length - sold.length;
    const S = nxMfSlots(sold.map(r => r.ss), [[30, T("up to 30 s", "até 30 s")], [180, T("30 s to 3 min", "30 s a 3 min")], [900, "3–15 min"], [1e9, T("later", "depois")]]);
    return {
      intro: [T(`${nxDvDate(m.ts)}. A token called ${nxMfSym(m.s)} shows up on the launchpad. The dev is already holding ${nxMfN(m.got, 1)}% of everything, bought inside the launch itself ${k.tx(m.tx, "the launch")}.`, `${nxDvDate(m.ts)}. Um token chamado ${nxMfSym(m.s)} aparece no launchpad. O dev já segura ${nxMfN(m.got, 1)}% de tudo, comprados dentro do próprio lançamento ${k.tx(m.tx, "o lançamento")}.`),
        T(`${nxMfN(m.ss)} seconds later he sold it all in one transaction ${k.tx(m.stx, "the sale")}. In that same window the same name was launched ${R.length} times by other wallets.`, `${nxMfN(m.ss)} segundos depois ele vendeu tudo numa transação só ${k.tx(m.stx, "a venda")}. Nessa mesma janela, o mesmo nome foi lançado ${R.length} vezes por outras carteiras.`)],
      strip: [[I.man(48, 84, 1.05) + I.arr(80, 74, 128, 70) + I.tok(166, 68, 34, "", m.got / 100) + I.tag(166, 122, nxMfN(m.got) + "%", "r"), T("The dev launches and buys almost half in the same transaction.", "O dev lança e compra quase metade na mesma transação.")],
        [I.crowd(58, 88) + I.arr(104, 76, 138, 72) + I.tok(172, 70, 26, "NEW") + I.coin(120, 48, 9), T("People see a new token and start to buy.", "Quem vê um token novo começa a comprar.")],
        [I.clock(56, 70, 32, m.ss / 60) + I.tag(56, 124, nxMfN(m.ss) + " s", "d") + I.sack(128, 68, 1.2) + I.arr(148, 76, 202, 96, "#a3121f", .1), T(`At ${nxMfN(m.ss)} seconds he sells everything at once.`, `Aos ${nxMfN(m.ss)} segundos ele vende tudo de uma vez.`)],
        [[34, 74, 114, 154, 188].map((a, i) => I.tok(a, 48 + i * 13, 17, "=", 0)).join("") + I.tag(110, 136, nxMfSym(m.s).replace("$", "") + " × " + R.length, "d"), T("The name stays, and more tokens with it keep coming out.", "O nome fica, e continuam saindo tokens com ele.")]],
      figs: {2: nxMfCols(T("When the dev sold, in the tokens with this name", "Quando o dev vendeu, nos tokens com este nome"), T(`${sold.length} sold; ${none} had not when it was read`, `${sold.length} venderam; ${none} não tinham vendido na leitura`), S.map((s, i) => ({...s, hi: i < 2})))},
      more: [[T("Why 19 seconds is enough", "Por que 19 segundos bastam"), [["p", T("On a new token the price is born almost at zero and goes up with each buy. Whoever holds half of it does not need a big rise: the first buyers are already enough to pay the exit.", "Num token novo o preço nasce quase no zero e sobe a cada compra. Quem tem metade dele não precisa de uma alta grande: os primeiros compradores já pagam a saída.")],
        ["p", T(`This time it did not even work out: ${nxMfEth(m.eth)} in, ${nxMfEth(c.saleEth)} out. The buyers lost anyway: half of the supply fell on top of them.`, `Desta vez nem deu certo: entraram ${nxMfEth(m.eth)}, saíram ${nxMfEth(c.saleEth)}. Os compradores perderam do mesmo jeito: metade da oferta caiu em cima deles.`)]]]],
      check: [T("Before buying, see how much of the supply the creator bought at the launch.", "Antes de comprar, veja quanto da oferta o criador comprou no lançamento."), T("Search the name on DEX Screener: if there are many with the same one, compare the addresses.", "Procure o nome na DEX Screener: se houver vários iguais, compare os endereços."), T(`See this one with your own eyes: ${k.ad(c.dev, "the dev of the case")}`, `Veja este com os seus olhos: ${k.ad(c.dev, "o dev do caso")}`)],
    };
  },
  serial(c, x, k) {
    const T = nxV3T, R = c.rows, I = nxMfInk, S = nxMfSlots(R.map(r => r.se), [[15, T("up to 15 s", "até 15 s")], [30, "15–30 s"], [60, "30–60 s"], [180, "1–3 min"], [1e9, T("over 3 min", "mais de 3 min")]]), l = R[R.length - 1], names = [...new Set(R.map(r => r.s.toLowerCase()))].length;
    return {
      intro: [T(`One wallet ${k.ad(c.wallet, "the wallet of this case")}, ${R.length} launches. Each token has its own name, its own picture, its own promise. The ending is always the same.`, `Uma carteira ${k.ad(c.wallet, "a carteira deste caso")}, ${R.length} lançamentos. Cada token tem o seu nome, a sua imagem, a sua promessa. O fim é sempre o mesmo.`),
        T(`The latest one was ${nxMfSym(l.s)}, on ${nxDvDate(l.ts)}: bought ${nxMfN(l.got, 1)}% at the launch ${k.tx(l.tx, "launch of " + l.s)} and was out in ${nxMfSec(l.se)} ${k.tx(l.stx, "sale of " + l.s)}.`, `O mais recente foi ${nxMfSym(l.s)}, em ${nxDvDate(l.ts)}: comprou ${nxMfN(l.got, 1)}% no lançamento ${k.tx(l.tx, "lançamento do " + l.s)} e saiu em ${nxMfSec(l.se)} ${k.tx(l.stx, "venda do " + l.s)}.`)],
      strip: [[I.man(54, 84, 1.05) + I.arr(86, 72, 132, 68) + I.tok(166, 66, 28, "NEW"), T("He launches a token with a new name.", "Ele lança um token com um nome novo.")],
        [I.man(54, 84, 1.05) + I.sack(148, 70, 1.35, nxMfN(l.got) + "%") + I.arr(124, 70, 84, 72), T("Inside the same launch he buys a slice.", "Dentro do mesmo lançamento, compra uma fatia.")],
        [I.clock(52, 70, 30, .4) + I.sack(122, 70, 1.05) + I.arr(142, 74, 200, 90, "#a3121f"), T(`In about ${nxMfSec(nxMfMed(R.map(r => r.se)))} he is out.`, `Em cerca de ${nxMfSec(nxMfMed(R.map(r => r.se)))} ele já saiu.`)],
        [I.arr(150, 44, 154, 104, "#a3121f", -.5) + I.arr(70, 104, 66, 44, "#a3121f", -.5) + I.tag(110, 78, R.length + "×", "d", 24), T("And he starts again with another name.", "E começa de novo com outro nome.")]],
      figs: {0: nxMfCols(T("How long he took to be at zero", "Quanto tempo ele levou para zerar"), T(`${R.length} launches`, `${R.length} lançamentos`), S.map((s, i) => ({...s, hi: i < 3}))), 2: nxMfCols(T("Launches per day", "Lançamentos por dia"), T("Brasília time", "horário de Brasília"), nxMfDays(R))},
      more: [[T("The list says it all", "A lista já diz tudo"), [["p", T(`${names} different names in ${R.length} tokens. Some came out more than once, with minutes between them. Nobody builds a project like that: it is a production line.`, `${names} nomes diferentes em ${R.length} tokens. Alguns saíram mais de uma vez, com minutos de diferença. Ninguém constrói um projeto assim: é uma linha de produção.`)],
        ["p", T("The full list, with each launch and each sale, is in the table at the end of this page.", "A lista inteira, com cada lançamento e cada venda, está na tabela no fim desta página.")]]]],
      check: [T("On the page of the token, tap the creator's address.", "Na página do token, toque no endereço do criador."), T("Look at how many tokens that same address has already launched, and what happened to them.", "Veja quantos tokens esse mesmo endereço já lançou, e o que aconteceu com eles."), T("One launch says little. Twenty with the same ending say everything.", "Um lançamento diz pouco. Vinte com o mesmo fim dizem tudo.")],
    };
  },
  spread(c, x, k) {
    const T = nxV3T, R = c.rows, I = nxMfInk, s = R.filter(r => r.sold > 0).sort((a, b) => a.ss - b.ss), tot = R.reduce((a, r) => a + r.pct, 0), o = s[0];
    return {
      intro: [T(`Search for sales of the dev of ${nxMfSym(c.s)} ${k.ad(c.dev, "the dev")} and you find none. Zero. In any quick check, this token passes.`, `Procure vendas do dev do ${nxMfSym(c.s)} ${k.ad(c.dev, "o dev")} e você não acha nenhuma. Zero. Em qualquer checagem rápida, este token passa.`),
        T(`But he does not have the tokens any more either. He bought ${nxMfN(c.got)}% at the launch ${k.tx(c.tx, "the launch")} and passed ${nxMfN(tot)}% to ${R.length} addresses. ${s.length} of them already sold.`, `Só que ele também não tem mais os tokens. Comprou ${nxMfN(c.got)}% no lançamento ${k.tx(c.tx, "o lançamento")} e passou ${nxMfN(tot)}% para ${R.length} endereços. ${s.length} deles já venderam.`)],
      strip: [[I.man(54, 84, 1.05) + I.arr(130, 70, 86, 72) + I.sack(152, 68, 1.35, nxMfN(c.got) + "%"), T("The dev buys a slice at the launch.", "O dev compra uma fatia no lançamento.")],
        [I.man(40, 84, .95) + [[120, 36], [168, 34], [128, 84], [184, 84], [150, 122]].map(([a, b]) => I.arr(66, 74, a - 16, b) + I.sack(a, b, .55)).join(""), T(`He splits it between ${R.length} addresses. No sale, only transfers.`, `Reparte entre ${R.length} endereços. Nenhuma venda, só transferências.`)],
        [I.man(52, 88, .85, "#7a6a48") + I.sack(104, 72, .8) + I.arr(122, 76, 182, 92, "#a3121f") + I.tag(168, 48, nxMfEth(o.eth || 0), "r"), T("One of those addresses sells.", "Um desses endereços vende.")],
        [I.doc(76, 74, 88, 92) + I.tag(76, 56, T("SALES: 0", "VENDAS: 0")) + I.glass(158, 66, 1.05) + I.man(158, 70, .34), T("And the dev's own page still says: no sales.", "E a página do dev continua dizendo: nenhuma venda.")]],
      figs: {0: nxMfBarsH(T("Who got the dev's tokens", "Quem recebeu os tokens do dev"), T("share of the supply; in red, the ones that sold", "fatia da oferta; em vermelho, quem vendeu"), R.map(r => ({l: nxDvShort(r.a), v: r.pct, s: nxMfN(r.pct, 1) + "%", hi: r.sold > 0, tip: `${nxDvShort(r.a)}: ${nxMfN(r.pct, 1)}%, ${r.sold > 0 ? T(`sold ${nxMfN(r.sold, 2)}%`, `vendeu ${nxMfN(r.sold, 2)}%`) : T(`holds ${nxMfN(r.now, 1)}%`, `segura ${nxMfN(r.now, 1)}%`)}`})))},
      more: [[T("The sales, one by one", "As vendas, uma por uma"), s.map(r => ["li", T(`${nxDvShort(r.a)} got ${nxMfN(r.pct, 1)}% ${nxMfSec(r.hs)} after the launch ${k.tx(r.htx, "transfer to " + nxDvShort(r.a))} and sold ${nxMfN(r.sold, 2)}% at ${nxMfSec(r.ss)}${r.eth ? ` for ${nxMfEth(r.eth)}` : ""} ${k.tx(r.stx, "sale of " + nxDvShort(r.a))}.`,
        `${nxDvShort(r.a)} recebeu ${nxMfN(r.pct, 1)}% ${nxMfSec(r.hs)} depois do lançamento ${k.tx(r.htx, "envio para " + nxDvShort(r.a))} e vendeu ${nxMfN(r.sold, 2)}% aos ${nxMfSec(r.ss)}${r.eth ? ` por ${nxMfEth(r.eth)}` : ""} ${k.tx(r.stx, "venda de " + nxDvShort(r.a))}.`)])],
        [T("This token has namesakes", "Este token tem xarás"), [["p", T("Other tokens with this same name came out in the following hours. They are in case 011. This is the first one, the one that kept trading.", "Outros tokens com este mesmo nome saíram nas horas seguintes. Eles estão no caso 011. Este é o primeiro, o que continuou negociando.")]]]],
      check: [T("Do not stop at “the dev never sold”. Open the list of transfers of the dev's wallet.", "Não pare no “o dev nunca vendeu”. Abra a lista de transferências da carteira do dev."), T("For each address that received tokens, see whether it sold.", "Para cada endereço que recebeu tokens, veja se ele vendeu."), T("In the NEXORA scan that is the item “dev's side wallets”: one sale there rejects the token.", "No scan da NEXORA isso é o item “carteiras laterais do dev”: uma venda ali reprova o token.")],
    };
  },
  second(c, x, k) {
    const T = nxV3T, R = c.rows, I = nxMfInk, paid = R.filter(r => r.role === "paid"), bag = R.filter(r => r.role === "bag"), buy = R.filter(r => r.role === "buy"), b = paid.find(r => r.own.length === 2) || paid.find(r => r.own.length);
    return {
      intro: [T(`While I followed the Boss of case 001, another wallet kept showing up in the same launches ${k.ad(c.wallet, "the second wallet")}. In some it paid the dev. In others it was one of the first buyers.`, `Enquanto eu seguia o Chefão do caso 001, outra carteira aparecia sempre nos mesmos lançamentos ${k.ad(c.wallet, "a segunda carteira")}. Em uns ela pagava o dev. Em outros, estava entre os primeiros compradores.`),
        ...(b ? [T(`The proof that they work together is an addition. In ${nxMfSym(b.s)}, the Boss sent ${nxMfN(b.own[0][2], 5)} ETH ${k.tx(b.own[0][3], "payment of the Boss")} and this wallet ${nxMfN(b.path[0][2], 5)} ETH ${k.tx(b.path[0][3], "payment of the partner")} to the same bridge. The dev received the sum: ${nxMfN(b.path[1][2], 5)} ETH ${k.tx(b.path[1][3], "what the dev received")}.`,
          `A prova de que trabalham juntas é uma soma. No ${nxMfSym(b.s)}, o Chefão mandou ${nxMfN(b.own[0][2], 5)} ETH ${k.tx(b.own[0][3], "pagamento do Chefão")} e esta carteira ${nxMfN(b.path[0][2], 5)} ETH ${k.tx(b.path[0][3], "pagamento do sócio")} para a mesma ponte. O dev recebeu a soma: ${nxMfN(b.path[1][2], 5)} ETH ${k.tx(b.path[1][3], "o que o dev recebeu")}.`)] : [])],
      strip: [[I.man(50, 82, 1.1) + I.arr(82, 72, 140, 72) + I.man(170, 88, .8, "#7a6a48") + I.coin(110, 50, 11), T("The Boss sends part of the money to a bridge wallet.", "O Chefão manda parte do dinheiro a uma carteira-ponte.")],
        [I.man(50, 82, 1.1, "#2f5a22") + I.arr(82, 72, 140, 72) + I.man(170, 88, .8, "#7a6a48") + I.coin(110, 50, 11), T("The Partner sends the other part to the same one.", "O Sócio manda a outra parte para a mesma ponte.")],
        [I.man(44, 88, .8, "#7a6a48") + I.coin(88, 46, 10) + I.tag(110, 46, "+", "", 14) + I.coin(132, 46, 10) + I.arr(68, 78, 150, 78) + I.man(178, 88, .85, "#d9c79a"), T("The dev gets the exact sum, and launches.", "O dev recebe a soma exata, e lança.")],
        [I.man(40, 88, .8, "#d9c79a") + I.arr(64, 72, 116, 64) + I.sack(92, 46, .8) + I.man(150, 82, 1.05) + I.man(192, 92, .75, "#2f5a22"), T("The bag goes to the Boss. The Partner is close by.", "O pacote vai para o Chefão. O Sócio está por perto.")]],
      figs: {0: nxMfBarsH(T("What this wallet did in each launch", "O que esta carteira fez em cada lançamento"), T(`${R.length} launches in this file`, `${R.length} lançamentos neste arquivo`), [{l: T("paid a dev of the Boss", "pagou um dev do Chefão"), v: paid.length, s: nxMfN(paid.length), hi: 1}, {l: T("only bought the token", "só comprou o token"), v: buy.length, s: nxMfN(buy.length)}, {l: T("got the bag of its own dev", "recebeu o pacote do próprio dev"), v: bag.length, s: nxMfN(bag.length)}])},
      more: [[T("It has a farm of its own", "Ela tem a própria fazenda"), bag.map(r => ["li", T(`${nxMfSym(r.s)}: the dev handed over ${nxMfN(r.pct, 2)}% ${nxMfSec(r.hs)} after the launch ${k.tx(r.htx, "hand-over of " + r.s)}. Sold ${nxMfSec(r.ss)} later ${k.tx(r.stx, "sale of " + r.s)}.`, `${nxMfSym(r.s)}: o dev entregou ${nxMfN(r.pct, 2)}% ${nxMfSec(r.hs)} depois do lançamento ${k.tx(r.htx, "entrega do " + r.s)}. Vendido ${nxMfSec(r.ss)} depois ${k.tx(r.stx, "venda do " + r.s)}.`)])]],
      check: [T("When you find who got the bag, go one step back: who paid for the launch?", "Quando achar quem ficou com o pacote, volte um passo: quem pagou o lançamento?"), T("Add up the ETH that came into the dev's wallet in the minutes before.", "Some o ETH que entrou na carteira do dev nos minutos anteriores."), T(`Compare the two wallets of this story: ${k.ad(c.hub, "the Boss")} and ${k.ad(c.wallet, "the Partner")}`, `Compare as duas carteiras desta história: ${k.ad(c.hub, "o Chefão")} e ${k.ad(c.wallet, "o Sócio")}`)],
    };
  },
  wheel(c, x, k) {
    const T = nxV3T, R = c.rows, I = nxMfInk, S = [...R].sort((a, b) => b.n - a.n), n = R.length;
    return {
      intro: [T(`${nxMfSym(c.s)} ${k.ad(c.token, "the token")} looked alive: ${nxMfEth(c.vol)} of trades in ${nxMfN((c.last - c.first) / 3600)} hours, with the screen moving all the time.`, `O ${nxMfSym(c.s)} ${k.ad(c.token, "o token")} parecia vivo: ${nxMfEth(c.vol)} em trocas em ${nxMfN((c.last - c.first) / 3600)} horas, com a tela se mexendo o tempo todo.`),
        T(`I stopped looking at the money and started to look at who was trading. They were ${n} wallets, always the same, always in the same order.`, `Parei de olhar o dinheiro e comecei a olhar quem negociava. Eram ${n} carteiras, sempre as mesmas, sempre na mesma ordem.`)],
      strip: [[I.man(50, 86, .95) + I.arr(78, 70, 142, 70) + I.coin(110, 48, 10) + I.tank(174, 84, 46, 58, .5), T("A wallet buys the token.", "Uma carteira compra o token.")],
        [I.man(50, 86, .95) + I.arr(142, 70, 78, 70, "#a3121f") + I.coin(110, 48, 10) + I.tank(174, 84, 46, 58, .45), T("The same one sells it back.", "A mesma vende de volta.")],
        [Array.from({length: 8}, (_v, i) => { const a = i / 8 * 6.2832 - 1.57; return I.man(110 + 74 * Math.cos(a), 74 + 44 * Math.sin(a), .42, i === 2 ? "#a3121f" : "#7a6a48"); }).join("") + I.arr(84, 78, 138, 78, "#a3121f", -.5), T(`Then the next one, and the next, until all ${n} have played.`, `Depois a seguinte, e a seguinte, até as ${n} jogarem.`)],
        [I.bars(28, 118, [14, 20, 26, 24, 34, 40, 46, 52, 60, 66]) + I.tag(172, 52, "VOLUME", "d") + I.tag(172, 92, T("PEOPLE: 0", "GENTE: 0"), "r"), T("On the chart it looks like a crowd. It is a circle.", "No gráfico parece uma multidão. É uma roda.")]],
      figs: {0: nxMfCols(T("How many times each wallet traded", "Quantas vezes cada carteira negociou"), T("almost the same number for all of them: people are not like that", "quase o mesmo número para todas: gente não é assim"), S.map(r => ({v: r.n, l: r.a.slice(2, 6), tip: `${nxDvShort(r.a)}: ${nxMfN(r.n)} ${T("trades", "trocas")}, ${nxMfEth(r.eth)}`, hi: 1}))),
        2: nxMfBarsH(T("Whose volume is it", "De quem é o volume"), T("ETH traded", "ETH negociado"), [{l: T(`the ${n} wallets`, `as ${n} carteiras`), v: c.vol - c.othersEth, s: nxMfN(c.crew, 1) + "%", hi: 1}, {l: T(`everybody else (${c.others})`, `todos os outros (${c.others})`), v: c.othersEth, s: nxMfN(100 - c.crew, 1) + "%"}])},
      more: [[T("Seven buys in a row", "Sete compras seguidas"), [["p", T("A real stretch of the pool, in the order it happened:", "Um trecho real do pool, na ordem em que aconteceu:")], ...c.play.slice(0, 7).map(q => ["li", `${nxMfWhen(q[1])} UTC · ${nxDvShort(R[q[0]].a)} · ${nxMfEth(q[2])} ${k.tx(q[3], T("buy of ", "compra da ") + nxDvShort(R[q[0]].a))}`])]]],
      check: [T("Open the list of trades of the pool and read the wallets, not the values.", "Abra a lista de trocas do pool e leia as carteiras, não os valores."), T("Count how many different wallets there are in one hour. Real markets have many that show up once.", "Conte quantas carteiras diferentes há em uma hora. Mercado de verdade tem muitas que aparecem uma vez só."), T("If the same ones come back in the same order, it is a machine.", "Se as mesmas voltam na mesma ordem, é uma máquina.")],
    };
  },
  burn(c, x, k) {
    const T = nxV3T, R = c.rows, I = nxMfInk, b = R.find(r => r.k === "burn"), buys = R.filter(r => r.k === "buy");
    let v = 0;
    const D = R.map(r => { v += r.k === "burn" || r.k === "sent" || r.k === "sale" ? -r.pct : r.pct; return {v: Math.max(0, v), l: nxMfDd(r.ts), s: nxMfN(Math.max(0, v), 2) + "%", hi: r.k === "burn", tip: `${nxMfKinds.burn.node(r).lab} ${nxDvDate(r.ts)}: ${nxMfN(Math.max(0, v), 2)}%`}; });
    return {
      intro: [T(`On ${nxDvDate(b.ts)}, ${nxMfN(b.n)} tokens left the wallet of the dev of ${nxMfSym(c.s)} ${k.ad(c.dev, "the dev")} in one transaction ${k.tx(b.htx, "the transaction")}. That is what a dump looks like.`, `Em ${nxDvDate(b.ts)}, ${nxMfN(b.n)} tokens saíram da carteira do dev do ${nxMfSym(c.s)} ${k.ad(c.dev, "o dev")} numa transação ${k.tx(b.htx, "a transação")}. É a cara de um despejo.`),
        T("This is the token of this very site. That is why it is here: the rules are the same for everybody, and the accusation had to be checked in public.", "Este é o token deste próprio site. Por isso ele está aqui: as regras são as mesmas para todos, e a suspeita precisava ser conferida em público.")],
      strip: [[I.man(54, 84, 1.05) + I.arr(136, 70, 88, 72) + I.sack(156, 66, 1.2, "+") + I.tag(156, 116, buys.length + "×", "d"), T(`He bought at the launch, and ${buys.length} more times after it.`, `Ele comprou no lançamento e mais ${buys.length} vezes depois.`)],
        [I.man(50, 84, 1.05) + I.sack(112, 60, 1.1) + I.arr(130, 64, 198, 58, "#a3121f") + I.tag(162, 96, nxMfN(b.pct, 2) + "%", "r"), T("One day, everything leaves the wallet at once.", "Um dia, tudo sai da carteira de uma vez.")],
        [I.glass(68, 62, 1.35) + I.tag(142, 66, "0x000…dEaD", "d", 13) + I.tag(142, 104, T("NO KEY", "SEM CHAVE")), T("The destination is an address nobody has the key to.", "O destino é um endereço de que ninguém tem a chave.")],
        [I.fire(110, 82, 1.35) + I.tok(50, 90, 15) + I.tok(172, 92, 15), T("Burned: nobody can sell those tokens again. Not even him.", "Queimado: ninguém mais pode vender esses tokens. Nem ele.")]],
      figs: {0: nxMfCols(T("How much of the supply the dev had after each move", "Quanto da oferta o dev tinha depois de cada movimento"), T("the last one, in red, is the burn", "o último, em vermelho, é a queima"), D)},
      more: [[T("How to tell a burn from a sale", "Como separar queima de venda"), [["ok", T("In a sale, the same transaction has a swap: tokens go in, ETH comes out. Here there is none.", "Numa venda, a mesma transação tem um swap: entram tokens, sai ETH. Aqui não tem.")],
        ["ok", T(`The destination ends in dEaD. It is the address used for burning on every network of this kind. ${k.ad("0x000000000000000000000000000000000000dead", "the burn address")}`, `O destino termina em dEaD. É o endereço de queima usado em todas as redes deste tipo. ${k.ad("0x000000000000000000000000000000000000dead", "o endereço de queima")}`)],
        ["ok", T(`The dev's wallet holds ${nxMfN(c.devNow, 2)}% now, and the burn address ${nxMfN(c.burned, 2)}%.`, `A carteira do dev segura ${nxMfN(c.devNow, 2)}% agora, e o endereço de queima, ${nxMfN(c.burned, 2)}%.`)]]]],
      check: [T(`Open the transaction ${k.tx(b.htx, "the burn")} and read the “to” field.`, `Abra a transação ${k.tx(b.htx, "a queima")} e leia o campo “to”.`), T("If the address starts with 0x000 and ends in dEaD, it was burned.", "Se o endereço começa com 0x000 e termina em dEaD, foi queima."), T("If there is a swap in the same transaction, it was a sale.", "Se há um swap na mesma transação, foi venda.")],
    };
  },
  suitcase(c, x, k) {
    const T = nxV3T, R = c.rows, I = nxMfInk, A = c.bags, h = R.filter(r => r.hop && r.hop[3]), S = h.slice(-3), days = c.days.length - 1;
    return {
      intro: [T(`On Base, a contract ${k.ad(c.wallet, "the contract")} was born on ${nxDvDate(c.born)}. Since then, wallets that never did anything before have been using it to open tokens, one after the other.`, `Na Base, um contrato ${k.ad(c.wallet, "o contrato")} nasceu em ${nxDvDate(c.born)}. Desde então, carteiras que nunca fizeram nada antes usam esse contrato para abrir tokens, um atrás do outro.`),
        T(`Each wallet puts exactly ${nxMfN(A[0].eth, 6)} ETH in the pool. It looks like a token with good liquidity. ${nxMfSec(A[0].sec)} later the ETH is gone, and the next token opens with exactly ${nxMfN(A[0].eth, 6)} ETH.`, `Cada carteira põe exatos ${nxMfN(A[0].eth, 6)} ETH no pool. Parece um token com boa liquidez. ${nxMfSec(A[0].sec)} depois o ETH sumiu, e o próximo token abre com exatos ${nxMfN(A[0].eth, 6)} ETH.`)],
      strip: [[I.man(60, 84, 1.05, "#7a6a48") + I.arr(132, 74, 92, 74) + I.bag(166, 74, 1.05), T("A brand-new wallet gets the suitcase.", "Uma carteira novinha recebe a mala.")],
        [I.man(42, 86, .9, "#7a6a48") + I.arr(68, 72, 118, 68) + I.tank(158, 78, 62, 76, .82) + I.tag(158, 26, nxMfN(A[0].eth, 2) + " ETH", "d"), T("It opens a token and puts all of the money in.", "Ela abre um token e põe todo o dinheiro.")],
        [I.clock(50, 68, 30, .5) + I.tag(50, 122, nxMfSec(A[0].sec), "d") + I.tank(152, 78, 62, 76, .04) + I.arr(152, 58, 206, 26, "#a3121f"), T(`About ${nxMfSec(A[0].sec)} later, it takes everything out.`, `Cerca de ${nxMfSec(A[0].sec)} depois, tira tudo.`)],
        [I.man(42, 86, .9, "#7a6a48") + I.bag(110, 58, .85) + I.arr(70, 86, 150, 86) + I.man(180, 86, .9, "#d9c79a"), T("And hands the suitcase to the next new wallet.", "E entrega a mala para a próxima carteira nova.")]],
      figs: {0: nxMfBarsH(T("How many tokens each amount opened", "Quantos tokens cada valor abriu"), T(`since ${nxDvDate(c.born)}`, `desde ${nxDvDate(c.born)}`), A.map((a, i) => ({l: nxMfN(a.eth, 6) + " ETH", v: a.n, s: nxMfN(a.n), hi: !i, tip: `${nxMfN(a.eth, 6)} ETH: ${nxMfN(a.n)} tokens, ${nxDvDate(a.first)} → ${nxDvDate(a.last)}`}))),
        1: nxMfCols(T("Tokens opened per day of life of the contract", "Tokens abertos por dia de vida do contrato"), T(`the last one is still running`, `o último dia ainda está correndo`), c.days.map((v, i) => ({v, l: nxMfDd(c.born + i * 86400), tip: `${nxMfDd(c.born + i * 86400)}: ${nxMfN(v)}`})))},
      more: [[T("Follow it for three rooms", "Siga a mala por três quartos"), S.flatMap(r => [["p", `${nxMfSym(r.s)}, ${nxDvDate(r.ts)}`], ["li", T(`${nxDvShort(r.dev)} opens it with ${nxMfN(r.eth, 6)} ETH ${k.tx(r.tx, r.s + ": opened")}.`, `${nxDvShort(r.dev)} abre com ${nxMfN(r.eth, 6)} ETH ${k.tx(r.tx, r.s + ": abriu")}.`)], ["li", T(`${nxMfSec(r.ss)} later the same wallet takes everything out ${k.tx(r.stx, r.s + ": emptied")}.`, `${nxMfSec(r.ss)} depois a mesma carteira tira tudo ${k.tx(r.stx, r.s + ": esvaziou")}.`)],
        ["li", T(`It sends ${nxMfN(r.hop[1], 3)} ETH to ${nxDvShort(r.hop[0])} ${k.tx(r.hop[2], r.s + ": the suitcase changes hands")}.`, `Manda ${nxMfN(r.hop[1], 3)} ETH para ${nxDvShort(r.hop[0])} ${k.tx(r.hop[2], r.s + ": a mala troca de mão")}.`)]])],
        [T("Who is trading while the money is in", "Quem negocia enquanto o dinheiro está lá"), [["p", T(`The last ${R.length} tokens had ${nxMfN(c.swaps)} trades, ${nxMfEth(c.vol)} in all. It looks like a party. The signatures show ${c.crew} wallets that use the same contract, back again in token after token.`, `Os últimos ${R.length} tokens tiveram ${nxMfN(c.swaps)} trocas, ${nxMfEth(c.vol)} no total. Parece uma festa. As assinaturas mostram ${c.crew} carteiras que usam o mesmo contrato, de volta em um token atrás do outro.`)],
          ["p", T(`From outside came ${c.others} wallets, with ${nxMfN(c.othersEth, 3)} ETH in total. If this was made to catch buyers, in these ${R.length} tokens it caught almost nobody.`, `De fora vieram ${c.others} carteiras, com ${nxMfN(c.othersEth, 3)} ETH no total. Se isso foi feito para pegar compradores, nestes ${R.length} tokens não pegou quase ninguém.`)]]]],
      check: [T("When a token is minutes old and already has good liquidity, open the wallet that put it in.", "Quando um token tem minutos de vida e já tem boa liquidez, abra a carteira que colocou."), T("If that wallet was born today and only did this, be suspicious.", "Se essa carteira nasceu hoje e só fez isso, desconfie."), T("Look for a lock. Liquidity in the hands of the creator leaves with him.", "Procure uma trava. Liquidez na mão do criador vai embora com ele."), T(`See the contract working right now: ${k.ad(c.wallet, "the contract")}`, `Veja o contrato trabalhando agora mesmo: ${k.ad(c.wallet, "o contrato")}`)],
    };
  },
  robot(c, x, k) {
    const T = nxV3T, R = nxMfAll(c), I = nxMfInk, n = R.length, top = [...R].sort((a, b) => b.net - a.net), late = nxMfN(c.late / 10, 1) + " s";
    const L = nxMfSlots(R.map(r => r.late), [[12, T("up to 1.2 s", "até 1,2 s")], [15, T("1.3–1.5 s", "1,3–1,5 s")], [20, T("1.6–2 s", "1,6–2 s")], [1e9, T("over 2 s", "mais de 2 s")]]);
    return {
      intro: [T(`Between ${nxDvDate(R[0].ts)} and ${nxDvDate(R[n - 1].ts)}, ${nxMfN(c.launches)} tokens were launched on Pons. One contract ${k.ad(c.wallet, "the robot")} got into ${n} of them, almost always before anyone could read the name.`, `Entre ${nxDvDate(R[0].ts)} e ${nxDvDate(R[n - 1].ts)}, ${nxMfN(c.launches)} tokens foram lançados na Pons. Um contrato ${k.ad(c.wallet, "o robô")} entrou em ${n} deles, quase sempre antes que alguém pudesse ler o nome.`),
        T("It does not know what it is buying. It does not need to: it only has to be there before you.", "Ele não sabe o que está comprando. Nem precisa: só tem que estar lá antes de você.")],
      strip: [[I.tok(110, 66, 30, "NEW") + [20, 70, 110, 150, 200].map(a => I.arr(110 + (a - 110) * .42, 34 - Math.abs(a - 110) * -.1, 110 + (a - 110) * .72, 16 + Math.abs(a - 110) * .2, "#a3121f")).join("") + I.tag(110, 124, "0 s", "d"), T("A token is born.", "Nasce um token.")],
        [I.bot(56, 82, 1.1) + I.arr(86, 72, 136, 68) + I.tok(170, 66, 26, "NEW") + I.tag(170, 122, late, "r"), T(`The robot buys about ${late} later.`, `O robô compra cerca de ${late} depois.`)],
        [I.crowd(54, 90) + I.arr(100, 78, 136, 72) + I.tok(168, 68, 26, "NEW") + I.coin(116, 48, 9) + I.bot(196, 116, .4), T("People arrive, and each buy lifts the price.", "As pessoas chegam, e cada compra sobe o preço.")],
        [I.bot(52, 82, 1.1) + I.arr(140, 70, 86, 70, "#a3121f") + I.coin(114, 48, 12) + I.crowd(172, 92, .8), T(`It sells to them, typically after ${nxMfSec(c.hold)}.`, `Ele vende para elas, em geral depois de ${nxMfSec(c.hold)}.`)]],
      figs: {0: nxMfCols(T("How long after the launch it bought", "Quanto tempo depois do lançamento ele comprou"), T("counted in blocks of a tenth of a second", "contado em blocos de um décimo de segundo"), L.map((s, i) => ({...s, hi: i < 3}))),
        2: nxMfBarsH(T("What went in and what came out", "O que entrou e o que saiu"), "ETH", [{l: T("the robot paid", "o robô pagou"), v: c.paid, s: nxMfEth(c.paid)}, {l: T("the robot got back", "o robô recebeu"), v: c.back, s: nxMfEth(c.back), hi: 1}, {l: T("others bought after it", "outros compraram depois dele"), v: c.after[1], s: nxMfEth(c.after[1])}]),
        3: nxMfCols(T("Its result in each token", "O resultado dele em cada token"), T("ETH, fees included", "em ETH, com as taxas"), nxMfSlots(R.map(r => r.net + 1), [[.99, T("lost over 0.01", "perdeu mais de 0,01")], [1, T("lost up to 0.01", "perdeu até 0,01")], [1.01, T("won up to 0.01", "ganhou até 0,01")], [1.05, "0,01–0,05"], [9, T("won over 0.05", "ganhou mais de 0,05")]]).map((s, i) => ({...s, hi: i > 1})))},
      more: [[T("The five that paid for everything", "Os cinco que pagaram tudo"), [...top.slice(0, 5).map(r => ["li", T(`${nxMfSym(r.s)}: bought at ${nxMfN(r.late / 10, 1)} s ${k.tx(r.htx, r.s + ": buy")}, sold ${nxMfSec(r.ss)} later ${k.tx(r.stx, r.s + ": sale")}, ${nxMfSgn(r.net)}.`, `${nxMfSym(r.s)}: comprou aos ${nxMfN(r.late / 10, 1)} s ${k.tx(r.htx, r.s + ": compra")}, vendeu ${nxMfSec(r.ss)} depois ${k.tx(r.stx, r.s + ": venda")}, ${nxMfSgn(r.net)}.`)]),
        ["p", T(`Take these five away and the two days end in ${nxMfSgn(c.net - top.slice(0, 5).reduce((a, r) => a + r.net, 0))}. That is why it buys everything: nobody knows which one will work, not even the machine.`, `Tire esses cinco e os dois dias terminam em ${nxMfSgn(c.net - top.slice(0, 5).reduce((a, r) => a + r.net, 0))}. É por isso que ele compra tudo: ninguém sabe qual vai dar certo, nem a máquina.`)]]],
        [T("Is it a crime?", "É crime?"), [["p", T("Being fast is not against any rule of the chain, and there is no proof here that it knows the devs. It is in my files for another reason: whoever buys in the first minutes of a token needs to know who is on the other side.", "Ser rápido não quebra nenhuma regra da blockchain, e não há prova aqui de que ele conhece os devs. Ele está nos meus arquivos por outro motivo: quem compra nos primeiros minutos de um token precisa saber quem está do outro lado.")]]]],
      check: [T("Open the first trades of the token and look at the seconds, not the values.", "Abra as primeiras trocas do token e olhe os segundos, não os valores."), T("If somebody bought one or two seconds after the launch, it was a machine.", "Se alguém comprou um ou dois segundos depois do lançamento, foi uma máquina."), T(`See whether that wallet still holds. This one never does: ${k.ad(c.wallet, "the robot")}`, `Veja se essa carteira ainda segura. Esta nunca segura: ${k.ad(c.wallet, "o robô")}`)],
    };
  },
  twins(c, x, k) {
    const T = nxV3T, R = c.rows, G = c.groups, I = nxMfInk, real = R.find(r => r.t === c.token), g = R.filter(r => r.g === real.g), s = _(real.g), dv = R.filter(r => r.g === "TENEV").slice(0, 6);
    const V = [...g].sort((a, b) => ((b.mkt || {}).v24 || 0) - ((a.mkt || {}).v24 || 0));
    return {
      intro: [T(`Search for ${nxMfSym(real.g)} and you will find ${G[real.g].n} tokens, all launched in the same two days. The name is the same. The picture may be the same. Only one of them has real buyers ${k.ad(real.t, "the first " + real.g)}.`, `Procure por ${nxMfSym(real.g)} e você acha ${G[real.g].n} tokens, todos lançados nos mesmos dois dias. O nome é igual. A imagem pode ser igual. Só um deles tem compradores de verdade ${k.ad(real.t, "o primeiro " + real.g)}.`),
        T("It happens with every name that gets attention. This file has three of them, launch by launch.", "Acontece com todo nome que chama atenção. Este arquivo tem três deles, lançamento por lançamento.")],
      strip: [[I.man(50, 86, .95) + I.arr(80, 72, 130, 68) + I.tok(168, 66, 30, "TENEV"), T("Somebody launches a token with a catchy name.", "Alguém lança um token com um nome que chama atenção.")],
        [[[40, 50], [92, 40], [146, 48], [188, 74], [60, 98], [120, 96]].map(([a, b], i) => I.tok(a, b, 22, "TENEV", 0) + (i ? "" : "")).join("") + I.clock(182, 118, 15, .4), T("Seconds later there are others with the same name.", "Segundos depois já tem outros com o mesmo nome.")],
        [I.doc(110, 72, 150, 108) + [34, 60, 86].map(y => I.tag(82, y, "TENEV")).join("") + [34, 60, 86].map(y => I.tag(150, y, "?", "r")).join(""), T("In a search they all look alike.", "Numa busca, todos parecem iguais.")],
        [I.tag(110, 44, real.t.slice(0, 6) + "…" + real.t.slice(-4), "d", 15) + I.tag(110, 78, (g[1] || real).t.slice(0, 6) + "…" + (g[1] || real).t.slice(-4), "", 15) + I.glass(166, 94, 1.05), T("The address is what tells one from the other.", "O endereço é o que separa um do outro.")]],
      figs: {0: nxMfLanes(T("Every launch of the three names", "Todos os lançamentos dos três nomes"), T("each dot is a token; in red, the dev sold; the big one still trades", "cada ponto é um token; em vermelho, o dev vendeu; o maior ainda negocia"), Object.keys(G).map(n => ({l: "$" + n, D: R.filter(r => r.g === n).map(r => ({ts: r.ts, k: (r.mkt || {}).v24 >= c.alive ? "big" : r.sold > 0 ? "hi" : "", tip: `…${r.t.slice(-4)}, ${nxDvDate(r.ts)}${r.sold > 0 ? ", " + T("the dev sold", "o dev vendeu") : ""}`}))})), Math.min(...R.map(r => r.ts)), Math.max(...R.map(r => r.ts))),
        2: nxMfBarsH(T(`What each ${nxMfSym(real.g)} traded in 24 hours`, `Quanto cada ${nxMfSym(real.g)} negociou em 24 horas`), `DEX Screener, ${nxDvDate(c.mktAt)}`, V.slice(0, 6).map(r => ({l: "…" + r.t.slice(-4), v: (r.mkt || {}).v24 || 0, s: "US$ " + nxMfN((r.mkt || {}).v24 || 0), hi: r === real})).concat(V.length > 6 ? [{l: T(`other ${V.length - 6}`, `outros ${V.length - 6}`), v: V.slice(6).reduce((a, r) => a + ((r.mkt || {}).v24 || 0), 0), s: "US$ " + nxMfN(V.slice(6).reduce((a, r) => a + ((r.mkt || {}).v24 || 0), 0))}] : []))},
      more: [[T("The race, second by second", "A corrida, segundo a segundo"), [["p", T(`${nxMfSym("TENEV")}, ${nxDvDate(dv[0].ts)}. Each line is another wallet launching the same name:`, `${nxMfSym("TENEV")}, ${nxDvDate(dv[0].ts)}. Cada linha é um lançamento do mesmo nome:`)], ...dv.map(r => ["li", `${nxMfWhen(r.ts)} UTC · ${nxDvShort(r.dev)} · ${T("token", "token")} …${r.t.slice(-4)} ${k.tx(r.tx, "TENEV …" + r.t.slice(-4))}`]),
        ["p", T("Nobody reads, thinks and launches in one second. Part of this is made by machines that watch for names.", "Ninguém lê, pensa e lança em um segundo. Parte disso é feita por máquinas que vigiam nomes.")]]]],
      check: [T("Take the address from the project's own page or profile, never from a comment.", "Pegue o endereço na página ou no perfil do próprio projeto, nunca num comentário."), T("Compare the beginning and the end: 0x…, first six and last four characters.", "Compare o começo e o fim: 0x…, os seis primeiros e os quatro últimos caracteres."), T("If there are several with the same name, the oldest is not always the right one. The one with buyers and a public address is.", "Se há vários com o mesmo nome, o mais antigo nem sempre é o certo. O certo é o que tem compradores e um endereço público."),
        T("Paste the address in the NEXORA terminal: the scan reads the token, not the name.", "Cole o endereço no terminal da NEXORA: o scan lê o token, não o nome.")],
    };
  },
  bread(c, x, k) {
    const T = nxV3T, A = nxMfAll(c), n = A.length, I = nxMfInk, m = A.find(r => r.t === c.token), i = A.indexOf(m) + 1, S = nxMfSym(c.s), usd = v => "US$ " + nxMfN(v), w = c.money, same = A.filter(r => Math.abs(r.ts - m.ts) < 7200 && r !== m), vt = A.filter(r => /vlad|tenev/i.test(r.s)).length;
    const out = nxMfSlots(A.map(r => r.se), [[10, T("up to 10 s", "até 10 s")], [20, "11–20 s"], [60, "21–60 s"], [180, "1–3 min"], [1e9, T("over 3 min", "mais de 3 min")]]);
    const wk = new Map(); A.forEach(r => { const d = Math.floor((r.ts - 10800 - A[0].ts) / 604800); wk.set(d, (wk.get(d) || 0) + 1); });
    const W = Array.from({length: Math.max(...wk.keys()) + 1}, (_v, j) => { const t = A[0].ts + j * 604800, l = nxMfDd(t); return {v: wk.get(j) || 0, l, tip: `${T("week of", "semana de")} ${l}: ${nxMfN(wk.get(j) || 0)}`}; });
    const px = c.px.filter((_v, j) => j % Math.ceil(c.px.length / 32) === 0);
    return {
      intro: [T(`In Bulgaria there is a coin inside the Christmas Eve bread, and whoever finds it is lucky all year. On December 24, 2026 a public post told that story ${k.u(c.post[0], "the post about the bread")}. It names no token. Minutes later there were dozens of tokens with the names in it.`, `Na Bulgária, o pão da véspera de Natal leva uma moeda dentro, e quem acha tem sorte o ano todo. Em 24 de dezembro de 2026 um post público contou essa história ${k.u(c.post[0], "o post sobre o pão")}. Ele não cita nenhum token. Minutos depois já havia dezenas de tokens com os nomes dela.`),
        T(`The one that went up the most is ${S}, “little coin” in Bulgarian ${k.ad(c.token, "the token")}. This file is about the wallet that launched it ${k.ad(c.wallet, "the wallet that launched it")}.`, `O que mais subiu foi o ${S}, “moedinha” em búlgaro ${k.ad(c.token, "o token")}. Este arquivo é sobre a carteira que lançou ele ${k.ad(c.wallet, "a carteira que lançou")}.`)],
      strip: [[I.man(52, 86, 1) + I.arr(82, 74, 124, 74) + I.loaf(166, 78, 1), T("Somebody bakes a token with the name everybody is talking about.", "Alguém assa um token com o nome de que todo mundo está falando.")],
        [I.loaf(70, 84, 1, 1) + I.arr(112, 62, 146, 52, "#a3121f", -.1) + I.coin(172, 48, 17, "$") + I.tag(168, 100, nxMfN(m.got) + "%", "r"), T("Before it is served, the baker takes a fifth of it.", "Antes de servir, o padeiro tira um quinto dele.")],
        [I.clock(52, 72, 31, m.se / 60) + I.tag(52, 126, nxMfN(m.se) + " s", "d") + I.sack(122, 72, 1.05, "$") + I.arr(142, 76, 200, 94, "#a3121f", .1), T(`In ${nxMfSec(m.se)} that slice is sold to the first people who arrive.`, `Em ${nxMfSec(m.se)} essa fatia é vendida para quem chega primeiro.`)],
        [I.crowd(62, 92) + I.arr(106, 80, 134, 76) + I.loaf(176, 80, .9) + I.tag(176, 34, T("NO COIN", "SEM MOEDA"), "r"), T("People keep cutting, and the baker is already lighting the next oven.", "As pessoas continuam cortando, e o padeiro já acende o próximo forno.")]],
      figs: {1: nxMfCols(T(`The ${c.sales.length} sales of ${S}`, `As ${c.sales.length} vendas do ${S}`), T("share of the supply, by the second after the launch", "fatia da oferta, pelo segundo depois do lançamento"), c.sales.map(s => ({v: s[1], l: s[0] + " s", s: nxMfN(s[1], 1) + "%", tip: `${s[0]} s: ${nxMfN(s[1], 2)}%, US$ ${nxMfN(s[3])}`, hi: 1}))),
        2: nxMfCols(T("How long until the wallet had nothing left", "Quanto tempo até a carteira não ter mais nada"), T(`${n} launches`, `${n} lançamentos`), out.map((s, j) => ({...s, hi: j < 2}))),
        3: nxMfCols(T(`What ${S} was worth, minute by minute`, `Quanto o ${S} valia, minuto a minuto`), T("whole supply, in dollars; the launcher sold everything before the first bar", "oferta inteira, em dólares; quem lançou vendeu tudo antes da primeira barra"), px.map(p => ({v: p[1], l: nxMfWhen(p[0]).slice(0, 5), s: usd(p[1]), tip: `${nxMfWhen(p[0]).slice(0, 5)} UTC: ${usd(p[1])}`})))},
      more: [[T("The oven", "O forno"), [["p", T(`${S} was launch number ${i} of this wallet. The first one is from ${nxDvDate(A[0].ts)} ${k.tx(A[0].tx, "first launch")}. The names change with the news: ${vt} of them carry the name of the author of the post, from before he wrote it.`, `O ${S} foi o lançamento número ${i} desta carteira. O primeiro é de ${nxDvDate(A[0].ts)} ${k.tx(A[0].tx, "primeiro lançamento")}. Os nomes mudam com o assunto do dia: ${vt} deles levam o nome do autor do post, de antes de ele escrever.`)],
          ["f", nxMfCols(T("Launches per week", "Lançamentos por semana"), T("each bar starts on the date below it", "cada barra começa na data embaixo dela"), W)]]],
        [T("Does it pay?", "Compensa?"), [["p", T(`In ${w.n} of the ${n} launches the wallet paid and was paid in dollars, so the result can be read: ${usd(w.in)} went in and ${usd(w.out)} came out, before network fees. ${w.loss} of them lost money. The other launches used other currencies and are not in this sum.`, `Em ${w.n} dos ${n} lançamentos a carteira pagou e recebeu em dólar, então dá para ler o resultado: entraram ${usd(w.in)} e saíram ${usd(w.out)}, antes das taxas da rede. ${w.loss} deles deram prejuízo. Os outros lançamentos usaram outras moedas e não entram nessa conta.`)]]],
        [T("The same night", "Na mesma noite"), [["p", T("Other tokens of the same wallet around that hour:", "Outros tokens da mesma carteira perto daquela hora:")], ...same.map(r => ["li", T(`${nxMfWhen(r.ts)} UTC · ${nxMfSym(r.s)}: took ${nxMfN(r.got, 2)}% ${k.tx(r.tx, r.s + ": launch")}, nothing left ${nxMfSec(r.se)} later ${k.tx(r.stx, r.s + ": sale")}.`, `${nxMfWhen(r.ts)} UTC · ${nxMfSym(r.s)}: pegou ${nxMfN(r.got, 2)}% ${k.tx(r.tx, r.s + ": lançamento")}, zerou ${nxMfSec(r.se)} depois ${k.tx(r.stx, r.s + ": venda")}.`)])]],
        [T("If the launcher is out, why is that bad?", "Se quem lançou já saiu, por que é ruim?"), [["p", T("Because nobody who made the token has any reason to look after it. There is no team, no plan and nobody to ask. What is left is people selling to each other, and the last ones pay for the first ones.", "Porque ninguém que fez o token tem motivo para cuidar dele. Não tem equipe, nem plano, nem a quem perguntar. Sobra gente vendendo uma para a outra, e os últimos pagam os primeiros.")],
          ["p", T(`When this was read (${nxDvDate(c.mkt.at)}), ${S} was at ${usd(c.mkt.fdv)}, with ${usd(c.mkt.liq)} of liquidity in its main pool.`, `Na leitura (${nxDvDate(c.mkt.at)}), o ${S} estava em ${usd(c.mkt.fdv)}, com ${usd(c.mkt.liq)} de liquidez no pool principal.`)]]]],
      check: [T("Open the first transaction of the token and see who signed it.", "Abra a primeira transação do token e veja quem assinou."), T("In the same transaction, see how much of the supply that wallet took.", "Na mesma transação, veja quanto da oferta essa carteira pegou."), T(`Open that wallet and look at the minute after. Try with this one: ${k.ad(c.wallet, "the wallet that launched it")}`, `Abra essa carteira e olhe o minuto seguinte. Teste com esta: ${k.ad(c.wallet, "a carteira que lançou")}`),
        T("Compare the contract address: other tokens use the same name.", "Compare o endereço do contrato: outros tokens usam o mesmo nome.")],
    };
  },
};

// ---- every hash of the case: [[title of the row, [[what, hash]…]]…]
function nxMfHashRows(c) {
  const T = nxV3T, W = {l: T("launch", "lançamento"), h: T("hand-over", "entrega"), s: T("sale", "venda"), b: T("buy", "compra"), c: T("change back", "troco"), o: T("opened", "abriu"), e: T("emptied", "esvaziou"), n: T("handed on", "entregou a mala"), m: T("move", "movimento"), g: T("got tokens", "recebeu tokens")};
  const f = {hub: r => [[W.l, r.tx], ...r.path.map((p, i) => ["ETH " + (i + 1), p[3]]), [W.h, r.htx], [W.s, r.stx], ...(r.back ? [[W.c, r.back[1]]] : [])], second: r => [[W.l, r.tx], ...r.path.map((p, i) => ["ETH " + (i + 1), p[3]]), ...(r.buy ? [[W.b, r.buy[2]]] : []), [W.h, r.htx], [W.s, r.stx]], clones: r => [[W.l, r.tx], [W.s, r.stx]], serial: r => [[W.l, r.tx], [W.s, r.stx]],
    spread: r => [[W.g, r.htx], [W.s, r.stx]], wheel: r => [[W.b, r.htx], [W.s, r.stx]], burn: r => [[W.m, r.htx]], suitcase: r => [[W.o, r.tx], [W.e, r.stx], [W.n, r.hop && r.hop[2]]], robot: r => [[W.l, r.tx], [W.b, r.htx], [W.s, r.stx]], twins: r => [[W.l, r.tx], [W.s, r.stx]], bread: r => [[W.l, r.tx], [W.s, r.stx]]}[c.kind];
  return nxMfAll(c).map(r => [c.kind === "burn" ? `${nxMfKinds.burn.node(r).lab} · ${nxDvDate(r.ts)}` : r.s ? `${nxMfSym(r.s)}${r.ts ? " · " + nxDvDate(r.ts) : ""}` : nxDvShort(r.a), r.t || r.a, f(r).filter(h => h[1])]);
}

// ---- the file put together: [{id, t (title), B: [[kind, text]], fig (after the text), N: numbers of the references}]
function nxMfBook(c) {
  const T = nxV3T, x = nxMfCase(c), E = nxMfExp(), R = [];
  const pt = nxV3T(0, 1), ref = (u, l) => {              // T(en, pt) runs both sides: the second call brings the name in Portuguese
    let i = R.findIndex(r => r[1] === u);
    if (i < 0) { R.push([l, u, 1]); i = R.length - 1; } else if (R[i][2]) { if (pt) R[i][0] = l; R[i][2] = 0; }
    return `[${i + 1}]`;
  };
  const k = {tx: (h, l) => ref(`${E}/tx/${h}`, l), ad: (a, l) => ref(`${E}/address/${a}`, l), u: ref}, b = nxMfBooks[c.kind](c, x, k), S = [];
  const add = (id, t, B, o = {}) => { S.push({id, t, B, ...o}); };
  add("sum", T("The case in a few lines", "O caso em poucas linhas"), b.intro.map(t => ["p", t]));
  add("how", T("How it works, in four pictures", "Como funciona, em quatro quadros"), [], {fig: nxMfStrip(b.strip), pics: b.strip.map(s => s[1])});
  add("proof", T("The evidence", "As provas"), x.ex.flatMap((e, j) => [["h", "ABCDEFG"[j] + ". " + e[0]], ["p", e[1] + (e[2] ? " " + k.tx(e[2], e[0]) : "")], ...(b.figs && b.figs[j] ? [["f", b.figs[j]]] : [])]));
  (b.more || []).forEach(([t, B], i) => add("m" + i, t, B));
  add("check", T("Check it yourself", "Confira você mesmo"), b.check.map((t, i) => ["n", t, i + 1]));
  add("unk", T("What we do not know", "O que não sabemos"), x.unk.map(t => ["li", t]));
  add("end", T("Conclusion", "Conclusão"), [["p", x.verdict], ["q", T("Lesson: ", "Lição: ") + x.lesson]]);
  add("log", T("Log of the case", "Diário do caso"), nxMfLogRows(c, x).map(t => ["li", t]));
  const N = [], num = t => t.replace(/\[(\d+)\]/g, (_m, i) => { let j = N.indexOf(+i); if (j < 0) j = N.push(+i) - 1; return `[${j + 1}]`; });      // numbered in the order they are read
  S.forEach(s => s.B.forEach(q => { if (q[0] !== "f") q[1] = num(q[1]); }));
  S.forEach(s => { s.N = [...new Set(s.B.filter(q => q[0] !== "f").flatMap(q => [...q[1].matchAll(/\[(\d+)\]/g)].map(m => +m[1])))]; });
  return {x, S, R: N.map(i => R[i - 1]), H: nxMfHashRows(c)};
}
const nxMfOpenC = c => !!c.next;          // the work goes on: OPEN
// Owner, 24/12/2026: "dentro de 12 horas sempre que colocar um caso novo, dessa forma, passe os para as pastas, para ficar padrao; no final
// da semana a gente arquiva os que forem fechados para a pagina ficar limpa"; then: "casos fechados ficam na pagina inicial por 3 dias antes
// de ir para arquivados". The clock does both, with no new publication.
const nxMfUp = c => Date.parse(c.up || c.day + "T03:00Z");                       // when it went live (up), or the first minute of its day in Brasília
const nxMfFresh = c => Date.now() < nxMfUp(c) + 12 * 36e5;                       // in the strip of the new ones
const nxMfLeave = c => (c.shut ? Date.parse(c.shut) : nxMfUp(c)) + 3 * 864e5;     // a closed case stays 3 days on the desk, from the hour it was closed
const nxMfFiled = c => !nxMfOpenC(c) && (!!c.filed || Date.now() >= nxMfLeave(c));  // in the archive
function nxMfLogRows(c, x) {
  const T = nxV3T, u = v => c.kind === "spread" ? T(`${v} of the wallets sold`, `${v} das carteiras ${v === 1 ? "vendeu" : "venderam"}`) : c.kind === "wheel" ? v + " " + T("wallets", "carteiras") : c.kind === "burn" ? v + " " + T("moves", "movimentos") : nxMfN(v) + " tokens", L = c.log, last = L[L.length - 1], day = new Date((c.at - 10800) * 1000).toISOString().slice(0, 10);
  return [...L.map((l, i) => `${nxMfDay(l.d)}: ${i ? T("updated", "atualizado") : T("file opened", "arquivo aberto")}, ${u(l.n)}${i && l.n !== L[i - 1].n ? ` (${l.n > L[i - 1].n ? "+" : ""}${nxMfN(l.n - L[i - 1].n)})` : ""}.`),
    ...(day > last.d ? [`${nxMfDay(day)}: ${T("read again, nothing new", "lido de novo, nada mudou")}.`] : []), nxMfOpenC(c) ? T("Open. ", "Em aberto. ") + (x.next || "") : nxMfFiled(c) ? T("Closed. The file is in the archive.", "Fechado. O arquivo está nos arquivados.") : T("Closed. After 3 days on the desk the file goes to the archive.", "Fechado. Depois de 3 dias na mesa o arquivo vai para os arquivados.")];
}
function nxMfBookHtml(c, table = "") {
  const T = nxV3T, b = nxMfBook(c), rf = n => nxMfLk(b.R[n - 1][1], `[${n}]`, "rf"), say = t => _(t).replace(/0x[0-9a-fA-F]{40}/g, "<code>$&</code>").replace(/\[(\d+)\]/g, (_m, n) => rf(+n)), n = b.S.length;
  const line = q => q[0] === "f" ? q[1] : q[0] === "h" ? `<h5>${_(q[1])}</h5>` : `<p class="k-${q[0]}">${q[0] === "n" ? `<b>${q[2]}</b>` : ""}${say(q[1])}</p>`;
  const part = (s, i) => `<section id="nxmf-b-${s.id}"><h4>${i + 1}. ${_(s.t)}</h4>${s.B.map(line).join("")}${s.fig || ""}${s.N.length ? `<div class="rs"><b>${T("REFERENCES", "REFERÊNCIAS")}</b><ol>${s.N.map(m => `<li><span>[${m}]</span><p>${_(b.R[m - 1][0])}<br>${nxMfLk(b.R[m - 1][1], _(b.R[m - 1][1].replace("https://", "")))}</p></li>`).join("")}</ol></div>` : ""}</section>`;
  const E = nxMfExp(), row = ([t, a, H]) => `<li><p><b>${t}</b><br>${nxMfLk(`${E}/address/${a}`, a)}</p>${H.map(([w, h]) => `<p><i>${_(w)}</i> ${nxMfLk(`${E}/tx/${h}`, h)}</p>`).join("")}</li>`, all = b.H.reduce((a, r) => a + r[2].length, 0), few = 6;
  const toc = [...b.S.map(s => [s.id, s.t]), ["hash", T("The hashes", "Os hashes")], ["rows", T("The whole table", "A tabela inteira")]];
  return `<div class="nxmf-file nxmf-bk2"><nav class="nxmf-toc" aria-label="${T("Parts of the file", "Partes do dossiê")}"><b>${T("THE FILE", "O DOSSIÊ")}</b>${toc.map(([id, t], i) => `<button data-mfgo="${id}" type="button"><i>${i + 1}</i>${_(t)}</button>`).join("")}</nav>
    <div class="nxmf-doc"><section class="nxmf-chp"><header><h3>${T("The whole file", "O dossiê completo")}</h3><button class="nxmf-at" data-mfbk type="button">${T("COPY THE TEXT", "COPIAR O TEXTO")}</button></header>
      <div class="nxmf-tx"><p class="hd">MANDY FILES · ${T("CASE", "CASO")} ${c.id} · ${c.chain === "base" ? "BASE" : "ROBINHOOD CHAIN"}</p><h3>${_(b.x.name)}</h3>${b.S.map(part).join("")}
        <section class="hs" id="nxmf-b-hash"><h4>${n + 1}. ${T("The hashes", "Os hashes")}</h4><p>${T(`${nxMfN(all)} transactions, in full. Tap one to open it on the explorer.`, `${nxMfN(all)} transações, por inteiro. Toque em uma para abrir no explorador.`)}</p>
          <div class="rs"><ol>${b.H.slice(-few).reverse().map(row).join("")}</ol>${b.H.length > few ? `<details><summary>${T(`SHOW THE OTHER ${b.H.length - few}`, `MOSTRAR OS OUTROS ${b.H.length - few}`)}</summary><ol data-mflz="1"></ol></details>` : ""}</div></section></div></section>${table}</div></div>`;
}
// the long list of hashes is only written when it is opened
function nxMfHashMore(d) {
  const o = d.querySelector("[data-mflz]");
  if (!o || o.childElementCount) return;
  const E = nxMfExp();
  o.innerHTML = nxMfHashRows(nxMfC()).slice(0, -6).reverse().map(([t, a, H]) => `<li><p><b>${t}</b><br>${nxMfLk(`${E}/address/${a}`, a)}</p>${H.map(([w, h]) => `<p><i>${_(w)}</i> ${nxMfLk(`${E}/tx/${h}`, h)}</p>`).join("")}</li>`).join("");
}
function nxMfBookPlain(c) {             // the same, to paste anywhere
  const T = nxV3T, b = nxMfBook(c), un = s => String(s).replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&#39;|&#x27;/g, "'").replace(/&quot;/g, '"'), E = nxMfExp(), L = [`MANDY FILES · ${T("CASE", "CASO")} ${c.id}: ${b.x.name}`, b.x.title, b.x.line];
  b.S.forEach((s, i) => {
    L.push("", "", `${i + 1}. ${s.t}`);
    (s.pics || []).forEach((t, j) => L.push(...(j ? [] : [""]), `${j + 1}) ${t}`));
    s.B.forEach(q => q[0] !== "f" && L.push(...(q[0] === "li" || q[0] === "n" ? [] : [""]), {li: "• ", ok: "✓ ", n: q[2] + ") "}[q[0]] ? {li: "• ", ok: "✓ ", n: q[2] + ") "}[q[0]] + q[1] : q[1]));
    s.N.length && L.push("", T("REFERENCES", "REFERÊNCIAS"), ...s.N.map(n => `[${n}] ${b.R[n - 1][0]}: ${b.R[n - 1][1]}`));
  });
  L.push("", "", T("THE HASHES", "OS HASHES"), ...b.H.flatMap(([t, a, H]) => ["", `${un(t)} ${a}`, ...H.map(([w, h]) => `${w}: ${E}/tx/${h}`)]));
  return L.map(un).join("\n") + "\n";
}

// ---- the reading of a mark of a chart
function nxMfTipWire(el) {
  const show = e => {
    const m = e.target.closest && e.target.closest("[data-tip]"), body = el.querySelector(".nxmf-body");
    let t = el.querySelector(".nxmf-rd");
    if (!m) return void (t && (t.hidden = true));
    if (!t) { t = document.createElement("div"); t.className = "nxmf-rd"; t.setAttribute("role", "status"); el.appendChild(t); }
    t.textContent = m.dataset.tip; t.hidden = false;
    const r = m.getBoundingClientRect(), w = t.offsetWidth;
    t.style.left = Math.max(8, Math.min(innerWidth - w - 8, r.left + r.width / 2 - w / 2)) + "px";
    t.style.top = Math.max(8, r.top - t.offsetHeight - 8) + "px";
    body && !body.nxT && (body.nxT = 1, body.addEventListener("scroll", () => { t.hidden = true; }, {passive: true}));
  };
  el.addEventListener("pointerover", show);
  el.addEventListener("pointerdown", show);
  el.addEventListener("toggle", e => e.target.open && nxMfHashMore(e.target), true);
}

// ---- THE ARCHIVE: the closed cases after their 3 days on the desk, in drawers. /mandyfiles/archive
const nxMfArcRx = /^(?:arquivad\w*|archive)$/i;
function nxMfLive() {                    // closed by the live scan (top10.py): the ones with a file, and the ones that only left the list
  const files = nxDvCaseList().filter(c => c.live);
  return {files, perm: nxV3.rejOn ? nxV3RejList().filter(t => nxV3Rej(t).k === "perm" && !files.some(f => f.t === t.full)) : []};
}
function nxMfArcN() { const l = nxMfLive(); return nxMf.d.cases.filter(nxMfFiled).length + l.files.length + l.perm.length; }
function nxMfArcBtn() {                  // on the desk: the cabinet
  const T = nxV3T, n = nxMfArcN(), C = nxMf.d.cases.filter(nxMfFiled);
  return `<button class="nxmf-cab" data-mfarc type="button"><span class="dw" aria-hidden="true"><i></i><i></i><i></i></span><span class="tx"><small>${T("THE CABINET", "O ARMÁRIO")}</small><strong>${T("Archive", "Arquivados")}</strong><span>${T(`${n} closed cases. ${C.slice(-3).map(c => nxMfCase(c).name).join(", ")} and more.`, `${n} casos fechados. ${C.slice(-3).map(c => nxMfCase(c).name).join(", ")} e outros.`)}</span></span><em>${T("OPEN THE DRAWERS ›", "ABRIR AS GAVETAS ›")}</em></button>`;
}
function nxMfArchive() {
  const T = nxV3T, l = nxMfLive(), C = nxMf.d.cases.filter(nxMfFiled).reverse(), n = l.files.length + l.perm.length;
  const drawer = (t, k, sub, body, open) => `<details class="nxmf-drw"${open ? " open" : ""}><summary><span class="pt"><b>${t}</b><i>${k}</i></span><span class="hn" aria-hidden="true"></span></summary><div class="in"><p class="nt">${sub}</p>${body}</div></details>`;
  return `<div class="nxmf-ix nxmf-arc">${nxMfMandy()}<div class="nxmf-desk"><p class="nxmf-day">MANDY FILES</p><h2 id="nxmf-h">${T("Archive", "Arquivados")}</h2>
    <p class="nt">${T("A closed case stays 3 days on the desk and then comes here: the proof is complete and there is nothing left to follow. The scene and the whole file stay open to read.", "Um caso fechado fica 3 dias na mesa e depois vem para cá: a prova está completa e não sobrou nada para seguir. A cena e o dossiê inteiro continuam aqui para ler.")}</p>
    <label class="nxmf-find"><span>${T("FIND A CASE", "PROCURAR UM CASO")}</span><input type="search" data-mffind placeholder="${T("name, $token or 0x…", "nome, $token ou 0x…")}" autocomplete="off" spellcheck="false"></label>
    ${drawer(T("INVESTIGATED BY MANDY", "INVESTIGADOS PELA MANDY"), C.length, T("Full cases, each one with a scene to play and the whole file.", "Casos completos, cada um com uma cena para jogar e o dossiê inteiro."), C.length ? `<div class="nxmf-fds">${C.map(nxMfFolder).join("")}</div>` : "", 1)}
    ${drawer(T("CLOSED BY THE LIVE SCAN", "FECHADOS PELO SCAN AO VIVO"), n, T("Tokens that were on our list until the proof showed up: the dev or a wallet of his sold, the contract had a problem, or the project vanished. They come in here by themselves.", "Tokens que estavam na nossa lista até a prova aparecer: o dev ou uma carteira dele vendeu, o contrato tinha problema ou o projeto sumiu. Eles entram aqui sozinhos."),
      n ? `<div class="nxmf-ops">${l.files.map(nxMfAutoFile).join("")}${l.perm.map(t => nxMfSmall(t, 1)).join("")}</div>` : `<p class="nt">${T("None right now.", "Nenhum no momento.")}</p>`, 1)}
    <p class="nxmf-none nt" hidden>${T("No closed case with that name.", "Nenhum caso fechado com esse nome.")}</p></div></div>`;
}
function nxMfFind(v) {
  const q = v.trim().toLowerCase().replace(/^\$/, ""), D = [...document.querySelectorAll("#nxmf .nxmf-drw")];
  let any = 0;
  D.forEach(d => { let k = 0; d.querySelectorAll("[data-find]").forEach(b => { const ok = !q || b.dataset.find.includes(q); b.hidden = !ok; k += ok; }); d.hidden = !!q && !k; any += k; });
  document.querySelector("#nxmf .nxmf-none").hidden = !!any || !q;
}
