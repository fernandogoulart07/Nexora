// ---- MANDY FILES, the case with a film (24/12/2026): the owner: "deixe o caso da o1 dentro do mandy files em destaque". It is not a
// scene to play, it is the film plus the whole file: the film on top, its chapters under it (a tap goes to that moment), then the file
// chapter by chapter, with every link, the board of the 28 withdrawals and their signatures, what we do not know and what speaks for
// the other side. Data and texts: mandy_case_008.py → assets/mf8/case.<hash>.json, downloaded when it opens; the film only on play.
// It does not count in the visitor's record (nothing to solve): the case is OPEN. nxV3.mf.x = {id, u, n, t, h, c cover, e eyes}.
const nxMfX = id => { const x = nxV3.mf && nxV3.mf.x; return x && x.id === id ? {id, free: 1, film: 1} : null; };
const nxMfP = p => p ? nxV3T(p[0], p[1]) : "";
const nxMfFm = {d: null, k: -1, key: 0, tm: 0};
// **strong**, @name (goes to the profile) and nothing else
const nxMfRich = s => _(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/(^|[^\w/.])@([A-Za-z0-9_]{2,15})/g, '$1<a href="https://x.com/$2" target="_blank" rel="noopener noreferrer nofollow">@$2</a>');
const nxMfClk = s => Math.floor(s / 60) + ":" + String(Math.floor(s % 60)).padStart(2, "0");
const nxMfUtc = (ts, day) => new Intl.DateTimeFormat(nxV3T("en-US", "pt-BR"), {timeZone: "UTC", month: "short", day: "numeric", ...(day ? {} : {hour: "2-digit", minute: "2-digit", hourCycle: "h23"})}).format(ts * 1000);

// ---- on the home page and in the office
function nxMfBarX() {
  const x = nxV3.mf.x;
  return `<button class="nxmf-bar x" data-mf="${x.id}" type="button" aria-haspopup="dialog"><img src="${x.e}" alt="" loading="lazy" decoding="async"><span class="tx"><small>MANDY FILES · ${nxV3T("CASE", "CASO")} ${x.id} · ${nxV3T("OPEN", "ABERTO")}</small><b>${_(nxMfP(x.n))}</b><span>${_(nxMfP(x.h))}</span></span><em>${nxV3T("WATCH THE FILM ›", "VER O FILME ›")}</em></button>`;
}
function nxMfBill() {
  const x = nxV3.mf.x, T = nxV3T;
  if (!x) return "";
  return `<button class="nxmf-bill" data-mfc="${x.id}" type="button"><img src="${x.c}" alt="" decoding="async"><span class="tx"><small><i>${T("OPEN", "ABERTO")}</i> ${T("CASE", "CASO")} ${x.id} · ${_(nxMfP(x.t))}</small><strong>${_(nxMfP(x.n))}</strong><span>${_(nxMfP(x.h))}</span><em>▶ ${T("WATCH THE FILM AND READ THE FILE", "VER O FILME E LER O DOSSIÊ")}</em></span>${nxMfSeal({free: 1})}</button>`;
}

// ---- the page
async function nxMfFilm() {
  const el = document.getElementById("nxmf"), x = nxV3.mf.x, body = el.querySelector(".nxmf-body");
  nxDvMOn() && nxDvMStop();
  nxMf.vp && nxMf.vp.set(false);
  if (!nxMfFm.d) {
    body.innerHTML = `<div class="nxdv-load">${nxV3T("Opening the case…", "Abrindo o caso…")}</div>`;
    try { nxMfFm.d = await fetch(x.u).then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }); }
    catch (e) { if (nxMf.on && nxMf.id === x.id) body.innerHTML = `<div class="nxdv-load err">${nxV3T("Could not open this case now.", "Não deu para abrir este caso agora.")}<button class="nx-v3-open" data-mfc="${x.id}" type="button">${nxV3T("TRY AGAIN", "TENTAR DE NOVO")}</button></div>`; return; }
    if (!nxMf.on || nxMf.id !== x.id) return;
  }
  nxMfFm.k = -1; nxMfFm.key = 0;
  body.innerHTML = nxMfFilmHtml(nxMfFm.d);
  body.scrollTop = 0;
  const v = body.querySelector("video");
  v.addEventListener("timeupdate", () => nxMfFilmAt(v.currentTime));
  v.addEventListener("play", () => { clearTimeout(nxMfFm.tm); el.classList.add("reel"); body.querySelector(".nxmf-cin").classList.add("on"); v.controls = true; nxMfTune(nxMfHush); });
  const rest = () => { el.classList.remove("reel"); nxMf.on && nxMfMusic(); };      // the jazz of the office comes back
  v.addEventListener("pause", () => { clearTimeout(nxMfFm.tm); nxMfFm.tm = setTimeout(() => v.paused && rest(), 1600); });
  v.addEventListener("ended", () => { clearTimeout(nxMfFm.tm); rest(); });
  v.addEventListener("error", () => nxMfFilmErr(body));
  [...v.children].pop().addEventListener("error", () => nxMfFilmErr(body));
  nxMfSalesWire(body.querySelector(".nxmf-hrs"));
  // a machine that would stutter on the 1080p version (AV1) starts on the light one (H.264, 720p)
  const [hi, lo] = nxMfFm.d.v, mc = navigator.mediaCapabilities, down = () => { if (v.children.length > 1 && v.paused && !v.currentTime && v.canPlayType(lo[1])) { v.firstElementChild.remove(); v.load(); } };
  if (document.querySelector(".lite")) down();
  else if (mc && mc.decodingInfo) mc.decodingInfo({type: "file", video: {contentType: hi[1], width: 1920, height: 1080, bitrate: 14e5, framerate: 60}}).then(r => { r.supported && !r.smooth && down(); }, () => {});
}
function nxMfFilmErr(body) {
  const c = body.querySelector(".nxmf-cin");
  c.classList.remove("on"); c.classList.add("bad");
  c.querySelector(".nxmf-pl b").textContent = nxV3T("The film did not load. Try again.", "O filme não carregou. Tente de novo.");
}
function nxMfFilmPlay(t) {
  const v = document.querySelector("#nxmf .nxmf-cin video");
  if (!v) return;
  if (v.error || v.networkState === 3) v.load();
  const at = () => { v.currentTime = t; };
  if (t != null) v.readyState > 0 ? at() : v.addEventListener("loadedmetadata", at, {once: true});
  const p = v.play();
  p && p.catch(() => {});
  t != null && document.querySelector("#nxmf .nxmf-cin").scrollIntoView({block: "center", behavior: nxMfStill() ? "auto" : "smooth"});
}
function nxMfFilmAt(s) {
  const F = nxMfFm.d.film;
  let k = 0;
  F.forEach((f, i) => { if (s >= f[0] - .05) k = i; });
  if (k === nxMfFm.k) return;
  nxMfFm.k = k;
  const row = document.querySelector("#nxmf .nxmf-chs");
  row.querySelectorAll("button").forEach((b, i) => { b.classList.toggle("on", i === k); i === k ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current"); });
  const b = row.children[k];      // the row follows the film on a phone; never the page
  row.scrollWidth > row.clientWidth && row.scrollTo({left: b.offsetLeft - row.clientWidth / 2 + b.offsetWidth / 2, behavior: "smooth"});
}

const nxMfWho = {chain: ["READ ON-CHAIN", "LIDO NA BLOCKCHAIN"], said: ["SAID IN PUBLIC", "DITO EM PÚBLICO"], doc: ["DOCUMENT", "DOCUMENTO"]};
// the label of the line is written once: the next ones of the same kind only bring their links
function nxMfEv(e, i, all) {
  const [d, k, en, pt, L] = e, n = L.length, one = k === "chain" ? nxV3T("CHECK", "CONFERIR") : nxV3T("SOURCE", "FONTE"), lab = !i || all[i - 1][1] !== k;
  return `<li class="k-${k}"><span class="d">${_(nxMfP(d))}</span><div><p>${nxMfRich(nxV3T(en, pt))}</p>${lab || n ? `<span class="w">${lab ? `<i>${nxMfP(nxMfWho[k])}</i>` : ""}${L.map((u, j) => `<a href="${_(u)}" target="_blank" rel="noopener noreferrer nofollow">${one}${n > 1 ? " " + (j + 1) : ""} ↗</a>`).join("")}</span>` : ""}</div></li>`;
}
function nxMfFilmHtml(d) {
  const T = nxV3T, F = d.film, toc = [...d.file.map(c => [c.id, nxMfP(c.name)]), ["unk", T("What we do not know", "O que não sabemos")], ["ask", T("The questions", "As perguntas")], ["text", T("The full text", "O texto completo")], ["hash", T("The hashes", "Os hashes")], ...(d.post ? [["post", T("Our post on X", "Nosso post no X")]] : [])];
  const jump = (t, big) => `<button class="nxmf-at" data-mfat="${t}" type="button">▶ ${nxMfClk(t)}${big ? ` <span>${T("IN THE FILM", "NO FILME")}</span>` : ""}</button>`;
  const chap = (c, i) => `<section class="nxmf-chp" id="nxmf-c-${c.id}"><header><span class="n">${i + 1}</span><h3>${_(nxMfP(c.name))}</h3>${jump(c.t, 1)}</header>
    ${c.intro ? `<p class="in">${nxMfRich(nxMfP(c.intro))}</p>` : ""}${c.board === "coins" ? nxMfCoins(d.p) : c.board === "sales" ? nxMfSales(d.p) : c.board === "keys" ? nxMfKeys(d.p) : ""}
    ${c.ev.length ? `<ol class="nxmf-ev">${c.ev.map(nxMfEv).join("")}</ol>` : ""}${c.more ? `<ol class="nxmf-ev alt">${c.more.map(nxMfEv).join("")}</ol>` : ""}
    ${c.links ? `<p class="nxmf-lk">${c.links.map(([n, u]) => `<a href="${_(u)}" target="_blank" rel="noopener noreferrer nofollow">${_(nxMfP(n))} ↗</a>`).join("")}</p>` : ""}${c.end ? `<p class="fin">${_(nxMfP(c.end))}</p>` : ""}</section>`;
  return `<article class="nxmf-film">
    <div class="nxmf-hd"><div class="tt"><small>${T("CASE", "CASO")} ${d.id} · ${nxMfDay(d.day)}${nxMfSeal({free: 1})}</small><h2 id="nxmf-h">${_(nxMfP(d.name))}</h2><p class="st">${_(nxMfP(d.title))}. ${_(nxMfP(d.hook))}</p></div>
      <div class="nxmf-stamp" role="img" aria-label="${T("Case open", "Caso aberto")}"><b>${T("OPEN", "ABERTO")}</b></div></div>
    <div class="nxmf-cin"><video preload="none" playsinline poster="${d.cover}" aria-label="${_(nxMfP(d.name))}">${d.v.map(([u, t]) => `<source src="${u}" type='${t}'>`).join("")}</video>
      <button class="nxmf-pl" data-mfat="" type="button"><i aria-hidden="true"></i><b>${T("WATCH THE FILM", "VER O FILME")}</b><span>${nxMfClk(208)} · ${T("SOUND ON", "LIGUE O SOM · EM INGLÊS")}</span></button></div>
    <div class="nxmf-chs" role="group" aria-label="${T("Chapters of the film", "Capítulos do filme")}">${F.map(f => `<button data-mfat="${f[0]}" type="button"><i>${nxMfClk(f[0])}</i>${_(nxMfP(f[1]))}</button>`).join("")}</div>
    <div class="nxmf-stats">${d.stats.map(([a, b]) => `<div><b>${_(nxMfP(a))}</b><span>${_(nxMfP(b))}</span></div>`).join("")}</div>
    <div class="nxmf-file"><nav class="nxmf-toc" aria-label="${T("Chapters of the file", "Capítulos do dossiê")}"><b>${T("THE FILE", "O DOSSIÊ")}</b>${toc.map(([id, n], i) => `<button data-mfto="${id}" type="button"><i>${i + 1}</i>${_(n)}</button>`).join("")}</nav>
      <div class="nxmf-doc"><div class="nxmf-lead">${d.lead.map(l => `<p>${nxMfRich(nxV3T(l[0], l[1]))}${l[2] ? ` <a class="src" href="${_(l[2])}" target="_blank" rel="noopener noreferrer nofollow">${T("SOURCE", "FONTE")} ↗</a>` : ""}</p>`).join("")}</div>
        ${d.file.map(chap).join("")}
        <section class="nxmf-chp" id="nxmf-c-unk"><header><span class="n">${d.file.length + 1}</span><h3>${T("What we do not know", "O que não sabemos")}</h3></header>
          <div class="nxmf-two"><div><h4>${T("NOT PROVEN", "NÃO ESTÁ PROVADO")}</h4><ul>${d.unk.map(u => `<li>${nxMfRich(nxMfP(u))}</li>`).join("")}</ul></div>
          <div><h4>${T("IN o1'S FAVOR", "A FAVOR DA o1")}</h4><ul>${d.favor.map(f => `<li>${nxMfRich(nxV3T(f[0], f[1]))}${f[2] ? ` <a class="src" href="${_(f[2])}" target="_blank" rel="noopener noreferrer nofollow">${T("SOURCE", "FONTE")} ↗</a>` : ""}</li>`).join("")}</ul></div></div></section>
        <section class="nxmf-chp nxmf-ask" id="nxmf-c-ask"><header><span class="n">${d.file.length + 2}</span><h3>${T("The questions", "As perguntas")}</h3>${jump(180, 1)}</header>
          ${d.ask.map(([w, q]) => `<p class="to">${w.map(a => nxMfRich("@" + a)).join(" ")}</p><ul>${q.map(x => `<li>${_(nxMfP(x))}</li>`).join("")}</ul>`).join("")}
          <p class="rp">${_(nxMfP(d.reply))}</p><p class="rp">${nxMfRich(nxMfP(d.thanks))}</p><p class="fin">${_(nxMfP(d.last))}</p>
          <p class="nxmf-sh2"><button data-mfsh8="x" type="button">${T("POST THIS CASE ON X", "POSTAR ESTE CASO NO X")} ↗</button><button data-mfsh8="cp" type="button">${T("COPY THE LINK", "COPIAR O LINK")}</button>${d.post ? nxMfLk(d.post, T("SEE OUR POST", "VER O NOSSO POST") + " ↗") : ""}</p></section>${nxMfText(d)}</div></div>
    <p class="nxmf-foot">${T("Read on Base and on Robinhood Chain on December 23 and 24, 2026. All times are UTC. An address is not a person: no signature, sale or key here is tied to a name. What other people said carries their name and the link. Not a recommendation.",
      "Lido na Base e na Robinhood Chain em 23 e 24 de dezembro de 2026. Horários em UTC. Endereço não é pessoa: nenhuma assinatura, venda ou chave aqui está ligada a um nome. O que outras pessoas disseram leva o nome delas e o link. Não é recomendação.")}</p>
    <div class="nxmf-nav"><button data-mfhome type="button">‹ ${T("ALL CASES", "TODOS OS CASOS")}</button><button data-mfc="${nxMf.d.cases[0].id}" type="button">${T("NEXT CASE", "PRÓXIMO CASO")}: ${_(nxMfCase(nxMf.d.cases[0]).name)} ›${nxMfSeal(nxMf.d.cases[0])}</button></div></article>`;
}

// ---- the whole case written out, a typed report at the end of the page: the links of each part under it, every hash at the end
const nxMfLk = (u, t, c = "") => `<a${c ? ` class="${c}"` : ""} href="${_(u)}" target="_blank" rel="noopener noreferrer nofollow">${t}</a>`;
function nxMfHashes(p) {      // [title, [[what, link, the hash or address]…]]
  const T = nxV3T, B = "https://basescan.org/", H = "https://robinhoodchain.blockscout.com/", when = t => nxMfD8(t) + ", " + new Date(t * 1000).toISOString().slice(11, 16);
  return [[T("THE 28 WITHDRAWALS, ON BASE", "AS 28 RETIRADAS, NA BASE"), p.vaults.map((v, i) => [`${i + 1}. ${when(v[0])} · ${T("Vault", "Cofre")} ${v[1]} · ${nxMfN(v[2])}\u00a0$O`, B + "tx/" + v[3], v[3]])],
    [T("THE GAS MONEY, ON ROBINHOOD CHAIN: 0.01 ETH EACH, FROM 0x3f80…8433", "O DINHEIRO DA TAXA, NA ROBINHOOD CHAIN: 0,01 ETH CADA, DE 0x3f80…8433"), p.gas.map(([t, to, h], i) => [`${i + 1}. ${when(t)} · ${T("to", "para")} ${to}`, H + "tx/" + h, h])],
    [T("THE EIGHT KEYS, ON BASE", "AS OITO CHAVES, NA BASE"), p.keys.map((k, i) => [`${i + 1}. ${T("signed", "assinou")} ${p.vaults.filter(v => v[4].includes(i)).length} ${T("of the 28", "das 28")}`, B + "address/" + k, k])]];
}
function nxMfText(d) {
  const T = nxV3T, x = d.p.text[T(0, 1)], R = x.r, ref = n => nxMfLk(R[n][1], `[${n}]`, "rf");
  const say = t => _(t).replace(/0x[0-9a-f]{40}/g, "<code>$&</code>").replace(/@(\w+)/g, (_m, a) => nxMfLk("https://x.com/" + a, "@" + a)).replace(/\[(\d+)\]/g, (_m, n) => ref(n)).replace(/\n/g, "<br>");
  const part = ([h, B, N]) => `<section>${h ? `<h4>${_(h)}</h4>` : ""}${B.map(([k, t]) => `<p class="k-${k}">${say(t)}</p>`).join("")}
    ${N.length ? `<div class="rs"><b>${T("REFERENCES", "REFERÊNCIAS")}</b><ol>${N.map(n => `<li><span>[${n}]</span><p>${R[n][0] ? _(R[n][0]) + "<br>" : ""}${nxMfLk(R[n][1], _(R[n][1].replace("https://", "")))}</p></li>`).join("")}</ol></div>` : ""}</section>`;
  return `<section class="nxmf-chp" id="nxmf-c-text"><header><span class="n">${d.file.length + 3}</span><h3>${T("The full text", "O texto completo")}</h3><button class="nxmf-at" data-mfsh8="tx" type="button">${T("COPY THE TEXT", "COPIAR O TEXTO")}</button></header>
    <div class="nxmf-tx"><p class="hd">MANDY FILES · ${T("CASE", "CASO")} ${d.id}</p><h3>${_(x.t)}</h3>${x.s.map(part).join("")}
      <section class="hs" id="nxmf-c-hash"><h4>${T("THE HASHES", "OS HASHES")}</h4><p>${T("Every transaction and every key, in full. Tap one to open it on the explorer.", "Cada transação e cada chave, por inteiro. Toque em uma para abrir no explorador.")}</p>
        ${nxMfHashes(d.p).map(([h, L]) => `<div class="rs"><b>${h}</b><ol>${L.map(([w, u, k]) => `<li><p>${w}<br>${nxMfLk(u, k)}</p></li>`).join("")}</ol></div>`).join("")}</section>
      ${d.post ? `<section class="ps" id="nxmf-c-post"><h4>${T("OUR POST ON X", "O NOSSO POST NO X")}</h4><p>${T("The film and the case, posted on December 24, 2026.", "O filme e o caso, publicados em 24 de dezembro de 2026.")}</p><p>${nxMfLk(d.post, _(d.post.replace("https://", "")))}</p></section>` : ""}</div></section>`;
}
function nxMfPlain(d) {       // the same, to paste anywhere
  const T = nxV3T, x = d.p.text[T(0, 1)], R = x.r, L = [`MANDY FILES · ${T("CASE", "CASO")} ${d.id}`, x.t];
  x.s.forEach(([h, B, N]) => {
    h && L.push("", "", h);
    B.forEach(([k, t], i) => L.push(...(k === "li" && i && B[i - 1][0] === "li" ? [] : [""]), {li: "• ", ok: "✓ ", p: ""}[k] + t));
    N.length && L.push("", T("REFERENCES", "REFERÊNCIAS"), ...N.map(n => `[${n}] ${R[n][0] ? R[n][0] + " " : ""}${R[n][1]}`));
  });
  L.push("", "", T("THE HASHES", "OS HASHES"));
  nxMfHashes(d.p).forEach(([h, A]) => L.push("", h, ...A.map(([w, u]) => w + "\n" + u)));
  d.post && L.push("", "", T("OUR POST ON X", "O NOSSO POST NO X"), "", d.post);
  return L.join("\n") + "\n";
}

// ---- the three coins: what the early wallets put in and what they took out
function nxMfCoins(p) {
  const T = nxV3T;
  return `<div class="nxmf-co">${p.coins.map(c => `<div><h5>${_(c.s)}</h5><small>${nxMfUtc(c.ts)} UTC · <a href="https://robinhoodchain.blockscout.com/token/${c.t}" target="_blank" rel="noopener noreferrer nofollow">${nxDvShort(c.t)} ↗</a></small>
    <dl><dt>${T("early wallets", "carteiras do começo")}</dt><dd>${nxMfN(c.early)}</dd><dt>${T("airdrop wallets", "carteiras do airdrop")}</dt><dd>${nxMfN(c.air)}</dd></dl>
    <p><span>${T("The early wallets put in", "As do começo puseram")}</span><b>${nxMfN(c.put)} $O</b><span>${T("and took out", "e tiraram")}</span><b class="big">${nxMfN(c.got)} $O</b></p></div>`).join("")}</div>`;
}

// ---- 28 withdrawals x 8 keys. A tap on a key follows it down the board
// "Nov 29" / "29/nov", the way the file writes its dates
function nxMfD8(ts) { const d = new Date(ts * 1000), m = d.getUTCMonth(), n = d.getUTCDate(); return nxV3T("JanFebMarAprMayJunJulAugSepOctNovDec".slice(m * 3, m * 3 + 3) + " " + n, n + "/" + "janfevmarabrmaijunjulagosetoutnovdez".slice(m * 3, m * 3 + 3)); }
function nxMfKeys(p) {
  const T = nxV3T, K = p.keys, sum = K.map((_k, i) => p.vaults.filter(v => v[4].includes(i)).length);
  let day = "";
  const row = v => { const d = nxMfD8(v[0]), h = nxMfUtc(v[0]).slice(-5), nw = d !== day; day = d;
    return `<tr${nw ? ' class="nd"' : ""}><th scope="row"><span>${nw ? d : ""}</span> ${h}</th><td class="v">${v[1]}</td><td class="q">${nxMfN(v[2] / 1e6, 2)}M</td>${K.map((_k, i) => `<td class="k${v[4].includes(i) ? " on" : ""}" data-k="${i}">${v[4].includes(i) ? `<i></i><span class="sr">${T("signed", "assinou")}</span>` : ""}</td>`).join("")}<td class="tx"><a href="https://basescan.org/tx/${v[3]}" target="_blank" rel="noopener noreferrer nofollow" aria-label="${T("Transaction", "Transação")} ${d} ${h}">TX<em> ↗</em></a></td></tr>`; };
  return `<div class="nxmf-kb" data-key="0"><p class="cap">${nxMfKeyCap(p, 0)}</p><div class="sc"><table><thead><tr><th scope="col">UTC</th><th scope="col">${T("VAULT", "COFRE")}</th><th scope="col" class="q">$O</th>${K.map((k, i) => `<th scope="col" class="k" data-k="${i}"><button data-mfkey="${i}" type="button" aria-pressed="${!i}" aria-label="${T("Key", "Chave")} ${nxDvShort(k)}, ${sum[i]} ${T("of", "de")} 28">${k.slice(2, 6)}</button></th>`).join("")}<th></th></tr></thead>
    <tbody>${p.vaults.map(row).join("")}</tbody><tfoot><tr><th scope="row" colspan="2">${T("TOTAL", "TOTAL")}</th><td class="q">${nxMfN(p.vaults.reduce((a, v) => a + v[2], 0) / 1e6, 2)}M</td>${sum.map((n, i) => `<td class="k" data-k="${i}">${n}</td>`).join("")}<td></td></tr></tfoot></table></div></div>`;
}
function nxMfKeyCap(p, i) {
  const k = p.keys[i], n = p.vaults.filter(v => v[4].includes(i)).length;
  return `<span>${nxV3T("KEY", "CHAVE")}</span> <a href="https://basescan.org/address/${k}" target="_blank" rel="noopener noreferrer nofollow">${nxDvShort(k)} ↗</a> <b>${n === 28 ? nxV3T("signed all 28 withdrawals", "assinou as 28 retiradas") : nxV3T(`signed ${n} of the 28`, `assinou ${n} das 28`)}</b><small>${nxV3T("Tap a key to follow it.", "Toque numa chave para seguir.")}</small>`;
}
function nxMfKeyTap(i) {
  const b = document.querySelector("#nxmf .nxmf-kb");
  b.dataset.key = i;
  b.querySelector(".cap").innerHTML = nxMfKeyCap(nxMfFm.d.p, i);
  b.querySelectorAll("[data-mfkey]").forEach(x => x.setAttribute("aria-pressed", String(+x.dataset.mfkey === i)));
}

// ---- the sales, hour by hour, and the price of $O
function nxMfSales(p) {
  const T = nxV3T, H = p.hours, n = H.length, W = 1000, h = 190, top = 6000, B = 22, L = 46, bw = (W - L) / n, y = v => h - B - v / top * (h - B - 12), post = 77 + 25 / 60;
  const max = Math.max(...p.price.map(x => x[1]));
  return `<figure class="nxmf-hrs" tabindex="0" role="group" aria-label="${T("Sales per hour, December 19 to 23. Peak: 5,388 sales in one hour, December 22 at 15:00. Use the arrow keys to read each hour.", "Vendas por hora, de 19 a 23 de dezembro. Pico: 5.388 vendas em uma hora, em 22 de dezembro às 15h. Use as setas para ler cada hora.")}"><figcaption>${T("SALES PER HOUR, ALL 20 WALLETS", "VENDAS POR HORA, AS 20 CARTEIRAS")}</figcaption>
    <div class="ch"><svg viewBox="0 0 ${W} ${h}" preserveAspectRatio="none" aria-hidden="true">${[2000, 4000, 6000].map(v => `<line x1="${L}" x2="${W}" y1="${y(v)}" y2="${y(v)}"/>`).join("")}${H.map((x, i) => x[0] ? `<rect data-h="${i}" x="${(L + i * bw + bw * .14).toFixed(2)}" y="${y(x[0]).toFixed(1)}" width="${(bw * .72).toFixed(2)}" height="${(h - B - y(x[0])).toFixed(1)}"/>` : "").join("")}<line class="ax" x1="${L}" x2="${W}" y1="${h - B}" y2="${h - B}"/></svg>
      ${[2000, 4000, 6000].map(v => `<span class="gl" style="top:${(y(v) / h * 100).toFixed(1)}%">${v / 1000}K</span>`).join("")}${[0, 1, 2, 3, 4].map(i => `<span class="dl" style="left:${((L + i * 24 * bw) / W * 100).toFixed(2)}%">${nxMfD8(p.h0 + i * 86400)}</span>`).join("")}
      <span class="pm" style="left:${((L + post * bw) / W * 100).toFixed(2)}%"><b>${T("“only the true believers”", "“só restam os que acreditam”")}</b></span><span class="tip" hidden></span></div><p class="sr" aria-live="polite"></p></figure>
    <figure class="nxmf-prc"><figcaption>${T("PRICE OF $O ON COINBASE", "PREÇO DO $O NA COINBASE")} <small>${T("the highest of each day; the last one is Dec 23, 9 PM", "o mais alto de cada dia; o último é de 23/dez, 21h")}</small></figcaption><div>${p.price.map(([d, v]) => `<span><b>${T("$" + v.toFixed(2), "US$ " + v.toFixed(2).replace(".", ","))}</b><i style="height:${(v / max * 92).toFixed(0)}px"></i><small>${nxMfD8(Date.parse(d + "T12:00:00Z") / 1000)}</small></span>`).join("")}</div></figure>`;
}
function nxMfSalesWire(f) {
  if (!f) return;
  const p = nxMfFm.d.p, H = p.hours, box = f.querySelector(".ch"), tip = f.querySelector(".tip"), live = f.querySelector(".sr"), bars = [...f.querySelectorAll("rect")];
  let cur = -1;
  const show = (i, say) => {
    cur = Math.max(0, Math.min(H.length - 1, i));
    const [n, o] = H[cur], t = nxMfUtc(p.h0 + cur * 3600), left = 4.6 + (cur + .5) / H.length * 95.4;
    bars.forEach(b => b.classList.toggle("on", +b.dataset.h === cur));
    tip.hidden = false;
    tip.innerHTML = `<b>${nxMfN(n)}</b> ${nxV3T("sales", "vendas")}<br>${nxMfN(o / 1e6, 2)}M $O<br><small>${t} UTC</small>`;
    tip.style.left = left + "%";
    tip.classList.toggle("r", left > 72);
    if (say) live.textContent = `${t}: ${nxMfN(n)} ${nxV3T("sales", "vendas")}`;
  };
  const off = () => { cur = -1; tip.hidden = true; bars.forEach(b => b.classList.remove("on")); };
  box.addEventListener("pointermove", e => { const r = box.getBoundingClientRect(), q = ((e.clientX - r.left) / r.width - .046) / .954; q >= 0 && show(Math.floor(q * H.length)); });
  box.addEventListener("pointerdown", e => { const r = box.getBoundingClientRect(), q = ((e.clientX - r.left) / r.width - .046) / .954; q >= 0 && show(Math.floor(q * H.length)); });
  box.addEventListener("pointerleave", off);
  f.addEventListener("blur", off);
  f.addEventListener("keydown", e => { const s = {ArrowLeft: -1, ArrowRight: 1}[e.key]; if (!s) return; e.preventDefault(); e.stopPropagation(); show(cur < 0 ? 87 : cur + s, 1); });
}

// ---- taps of this page (called first by nxMfClick); true = done
function nxMfFilmClick(q) {
  const at = q("[data-mfat]"), to = q("[data-mfto]"), k = q("[data-mfkey]"), sh = q("[data-mfsh8]"), x = nxV3.mf.x;
  if (at) { nxMfFilmPlay(at.dataset.mfat === "" ? null : +at.dataset.mfat); return true; }
  if (to) { const s = document.getElementById("nxmf-c-" + to.dataset.mfto); s && s.scrollIntoView({block: "start", behavior: nxMfStill() ? "auto" : "smooth"}); return true; }
  if (k) { nxMfKeyTap(+k.dataset.mfkey); return true; }
  if (!sh) return false;
  const u = nxMfSite + "/" + x.id;
  if (sh.dataset.mfsh8 === "x") window.open("https://x.com/intent/post?text=" + encodeURIComponent(`${nxMfP(x.h)}\n\n${nxV3T("Case 008 is open. Mandy Files, at $Nexora", "O caso 008 está aberto. Mandy Files, na $Nexora")}`) + "&url=" + encodeURIComponent(u), "_blank", "noopener");
  else navigator.clipboard && navigator.clipboard.writeText(sh.dataset.mfsh8 === "tx" ? nxMfPlain(nxMfFm.d) : u).then(() => { const t = sh.textContent; sh.textContent = "✓ " + nxV3T("COPIED", "COPIADO"); setTimeout(() => { sh.textContent = t; }, 1500); }, () => {});
  return true;
}
