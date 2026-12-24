// ---- MANDY FILES, the prize (22/12/2026): a case closed by playing goes on the visitor's record, gives a rank and a film poster of
// the case to share (drawn in a canvas, nothing leaves the browser). "SHOW ME" and "SKIP" open the case but do not count as solved.
// nx_mf: {"001": 1 solved | 2 only watched, "r001": what the visitor did (seconds, wrong tries, cards)}
const nxMfSite = "https://nexorapons.app/mandyfiles";
const nxMfOk = id => nxMf.done[id] === 1;
const nxMfRec = v => { if (nxMf.how === "play") nxMf.done["r" + nxMf.id] = v; };
function nxMfSave() { try { localStorage.setItem("nx_mf", JSON.stringify(nxMf.done)); } catch (e) {} }
function nxMfRank() {
  const n = nxMf.d.cases.filter(c => nxMfOk(c.id)).length, all = nxMf.d.cases.length, T = nxV3T;
  const L = [T("NO CASE YET", "NENHUM CASO AINDA"), T("RECRUIT", "RECRUTA"), T("AGENT", "AGENTE"), T("DETECTIVE", "DETETIVE"), T("CHIEF DETECTIVE", "DETETIVE-CHEFE"), T("MANDY'S RIGHT HAND", "BRAÇO DIREITO DA MANDY")];
  const k = !n ? 0 : n >= all ? 5 : Math.max(1, Math.min(4, Math.ceil(4 * n / Math.max(1, all - 1))));
  return {n, all, k, name: L[k], full: n >= all};
}
const nxMfStars = k => `<span class="nxmf-stars" aria-hidden="true">${[1, 2, 3, 4, 5].map(i => `<i class="${i <= k ? "on" : ""}">★</i>`).join("")}</span>`;
function nxMfBadge() {           // on the desk of the office
  const r = nxMfRank();
  return `<div class="nxmf-bdg">${nxMfStars(r.k)}<b>${r.name}</b><span>${r.n} / ${r.all} ${nxV3T("solved by you", "resolvidos por você")}</span>${r.full ? `<button data-mfpos="all" type="button">${nxV3T("GET YOUR POSTER ›", "PEGAR O SEU CARTAZ ›")}</button>` : ""}</div>`;
}
// what the visitor did in this case, in one sentence
function nxMfDid(c) {
  const T = nxV3T, v = nxMf.done["r" + c.id];
  if (!nxMfOk(c.id)) return nxMfCase(c).line;
  if (nxMfKinds[c.kind]) return nxMfKinds[c.kind].did(c, v);
  if (c.kind === "clones") {
    const r = c.rows.find(x => x.t === c.token), s = `${nxMfN(r.sold)}%`, a = nxMfN(r.ss, 1);
    return v > 0 ? T(`I was out at ${nxMfN(v, 1)}\u00a0s. The dev sold his ${s} at ${a}\u00a0s.`, `Eu saí aos ${nxMfN(v, 1)}\u00a0s. O dev vendeu os ${s} dele aos ${a}\u00a0s.`) : T(`The dev sold his ${s} at ${a}\u00a0s. I was still in.`, `O dev vendeu os ${s} dele aos ${a}\u00a0s. Eu ainda estava dentro.`);
  }
  if (c.kind === "serial") return T(`I turned ${c.rows.length} cards looking for one token he kept. There is none.`, `Virei ${c.rows.length} fichas procurando um token que ele guardou. Não tem.`);
  if (c.kind === "spread") return v ? T(`I found the wallet that sold, in the dark, after ${v} wrong ${v === 1 ? "one" : "ones"}.`, `Achei no escuro a carteira que vendeu, depois de errar ${v}.`) : T("I found the wallet that sold, in the dark, at the first try.", "Achei no escuro, de primeira, a carteira que vendeu.");
  if (c.kind === "second") return v ? T(`I matched the two receipts after ${v} wrong ${v === 1 ? "pair" : "pairs"}.`, `Achei os dois recibos que fecham a conta depois de errar ${v} ${v === 1 ? "par" : "pares"}.`) : T("I matched the two receipts at the first try.", "Achei de primeira os dois recibos que fecham a conta.");
  return T(`I followed the money of ${c.rows.length} devs to the same pocket.`, `Segui o dinheiro de ${c.rows.length} devs até o mesmo bolso.`);
}
function nxMfPost(id) {          // text and address of the post
  const T = nxV3T;
  if (id === "all") return {t: T(`All ${nxMfRank().all} cases closed.\n\nMandy says I'm her right hand now.\n\nOpen the files at $Nexora`, `Os ${nxMfRank().all} casos fechados.\n\nA Mandy disse que agora eu sou o braço direito dela.\n\nAbra os arquivos na $Nexora`), u: nxMfSite};
  const c = nxMf.d.cases.find(x => x.id === id), x = nxMfCase(c);
  return {t: `${T("Case", "Caso")} ${c.id}: ${x.name}\n\n${nxMfDid(c)}\n\n${T("Can you close it? Mandy Files, at $Nexora", "Você fecha esse caso? Mandy Files, na $Nexora")}`, u: nxMfSite + "/" + c.id};
}

// ---- the poster (1080 x 1350)
const nxMfPp = {};               // finished posters of this visit: key = case + language + result
const nxMfImg = src => new Promise((ok, no) => { const m = new Image(); m.onload = () => ok(m); m.onerror = no; m.src = src; });
function nxMfWrap(g, s, w) {
  const L = []; let l = "";
  s.split(/ +/).forEach(x => { const n = l ? l + " " + x : x; if (l && g.measureText(n).width > w) { L.push(l); l = x; } else l = n; });
  l && L.push(l);
  return L;
}
async function nxMfPoster(id) {
  const T = nxV3T, all = id === "all", c = all ? null : nxMf.d.cases.find(x => x.id === id), x = c && nxMfCase(c), rk = nxMfRank(), won = all || nxMfOk(id), did = all ? T("Every file on her desk is closed.", "Todos os arquivos da mesa dela estão fechados.") : nxMfDid(c);
  const key = [id, T("en", "pt"), did, rk.k].join("|");
  if (nxMfPp[key]) return nxMfPp[key];
  const pose = all ? 10 : {hub: 5, clones: 16, serial: 2, spread: 8, second: 7}[c.kind] ?? nxMfKinds[c.kind].pose, src = nxMf.d.M[pose] || nxMf.d.M[4];
  const F = (s, f = "nxElite") => `400 ${s}px ${f}, Georgia, serif`;
  const [im] = await Promise.all([nxMfImg(src), document.fonts.load(F(60, "nxLime")), document.fonts.load(F(40))]);
  const W = 1080, H = 1350, cv = document.createElement("canvas"), g = cv.getContext("2d");
  cv.width = W; cv.height = H;
  // the room: one lamp, the light of the blinds
  g.fillStyle = "#0b0806"; g.fillRect(0, 0, W, H);
  let q = g.createRadialGradient(610, 330, 40, 610, 380, 780);
  q.addColorStop(0, "rgba(226,166,86,.62)"); q.addColorStop(.42, "rgba(112,68,28,.42)"); q.addColorStop(1, "rgba(11,8,6,0)");
  g.fillStyle = q; g.fillRect(0, 0, W, H);
  g.save(); g.translate(0, 210); g.rotate(-.2);
  for (let i = 0; i < 17; i++) { g.fillStyle = `rgba(255,214,146,${(.13 - i * .006).toFixed(3)})`; g.fillRect(-120, i * 46, 1500, 17); }
  g.restore();
  // Mandy, going into the dark
  const iw = 930, ih = iw * im.naturalHeight / im.naturalWidth;
  g.drawImage(im, 118, 78, iw, ih);
  q = g.createLinearGradient(0, 560, 0, 78 + ih);
  q.addColorStop(0, "rgba(11,8,6,0)"); q.addColorStop(.75, "rgba(11,8,6,.94)"); q.addColorStop(1, "#0b0806");
  g.fillStyle = q; g.fillRect(0, 560, W, H - 560);
  // titles
  g.textBaseline = "alphabetic"; g.textAlign = "left";
  g.fillStyle = "#f6e8c6"; g.font = F(44, "nxLime"); g.fillText("Mandy Files", 66, 122);
  g.fillStyle = "#c79a4a"; g.font = F(27); g.fillText(all ? `${rk.n} / ${rk.all} ${T("CASES", "CASOS")}` : `${T("CASE", "CASO")} ${c.id}`, 68, 164);
  const name = all ? T("Case closed. All of them.", "Caso fechado. Todos.") : x.name;
  let fs = 150, L;
  do { fs -= 4; g.font = F(fs, "nxLime"); L = nxMfWrap(g, name, W - 132); } while (fs > 70 && (L.length > (fs > 112 ? 1 : 2) || L.some(l => g.measureText(l).width > W - 132)));
  const sub = all ? rk.name : x.title;
  g.font = F(33); const S = nxMfWrap(g, sub, W - 140);
  g.font = F(34); const D = nxMfWrap(g, did, 850), boxH = D.length * 44 + 42;
  let y = H - 118 - boxH - 34 - S.length * 42 - (L.length - 1) * fs * .98;
  g.shadowColor = "rgba(0,0,0,.8)"; g.shadowOffsetY = 6; g.shadowBlur = 10;
  g.fillStyle = "#f6e8c6"; g.font = F(fs, "nxLime"); L.forEach((l, i) => g.fillText(l, 64, y + i * fs * .98));
  g.shadowColor = "transparent"; g.shadowOffsetY = g.shadowBlur = 0;
  y += (L.length - 1) * fs * .98 + 52;
  g.fillStyle = all ? "#f0c98a" : "#cdbb96"; g.font = F(33); S.forEach((l, i) => g.fillText(l, 68, y + i * 42));
  y += (S.length - 1) * 42 + 32;
  // the note of the visitor, typed on a piece of paper
  g.save(); g.translate(64, y); g.rotate(-.008);
  q = g.createLinearGradient(0, 0, 0, boxH); q.addColorStop(0, "#e4d2aa"); q.addColorStop(1, "#c6aa76");
  g.shadowColor = "rgba(0,0,0,.7)"; g.shadowOffsetY = 10; g.shadowBlur = 22; g.fillStyle = q; g.fillRect(0, 0, W - 128, boxH); g.shadowColor = "transparent"; g.shadowOffsetY = g.shadowBlur = 0;
  g.fillStyle = "#a3121f"; g.fillRect(0, 0, 9, boxH);
  g.fillStyle = "#20140a"; g.font = F(34); D.forEach((l, i) => g.fillText(l, 40, 56 + i * 44));
  g.restore();
  // stamp, worn by the ink
  const st = document.createElement("canvas"), k = st.getContext("2d");
  st.width = 640; st.height = 210;
  k.strokeStyle = k.fillStyle = "#d6303f"; k.textAlign = "center"; k.textBaseline = "middle";
  const sw = won ? T("SOLVED", "RESOLVIDO") : c && (nxMfKinds[c.kind] || {}).cleared ? T("CLEARED", "INOCENTADO") : T("CASE CLOSED", "CASO FECHADO");
  k.font = F(won ? 86 : 70); const tw = k.measureText(sw).width + 64;
  k.lineWidth = 7; k.strokeRect(320 - tw / 2, 34, tw, 138); k.lineWidth = 2.5; k.strokeRect(320 - tw / 2 + 12, 46, tw - 24, 114);
  k.fillText(sw, 320, 110);
  k.globalCompositeOperation = "destination-out";
  for (let i = 0; i < 900; i++) { k.globalAlpha = Math.random() * .8; k.fillRect(Math.random() * 640, Math.random() * 210, 1 + Math.random() * 3.5, 1 + Math.random() * 2.5); }
  g.save(); g.translate(Math.max(262, 62 + (tw / 2 + 4) * .98), 640); g.rotate(-.2); g.globalAlpha = .96; g.drawImage(st, -320, -105); g.restore();
  // rank and address
  g.font = F(27); g.fillStyle = "#c79a4a"; g.fillText("nexorapons.app/mandyfiles", 68, H - 62);
  g.textAlign = "right"; g.fillStyle = "#cdbb96"; const rt = won ? rk.name : "$NEXORA", rw = g.measureText(rt).width; g.fillText(rt, W - 66, H - 62);
  if (won) { g.fillStyle = "#e9b65a"; g.font = "30px Georgia, serif"; g.fillText("★".repeat(rk.k), W - 66 - rw - 16, H - 61); }
  g.textAlign = "left";
  // frame, grain and the scratches of the copy
  g.strokeStyle = "#8a6b3d"; g.lineWidth = 3; g.strokeRect(26, 26, W - 52, H - 52); g.lineWidth = 1; g.strokeRect(37, 37, W - 74, H - 74);
  for (let i = 0; i < 5200; i++) { g.fillStyle = i % 2 ? "rgba(255,238,200,.07)" : "rgba(0,0,0,.16)"; g.fillRect(Math.random() * W, Math.random() * H, 1.6, 1.6); }
  for (let i = 0; i < 5; i++) { g.fillStyle = "rgba(255,238,200,.05)"; g.fillRect(Math.random() * W, 0, 1.4, H); }
  const blob = t => new Promise((ok, no) => cv.toBlob(b => b ? ok(b) : no(new Error("poster")), t, .92));
  const [png, jpg] = await Promise.all([blob("image/png"), blob("image/jpeg")]);
  return nxMfPp[key] = {png, jpg, url: URL.createObjectURL(jpg), name: `mandy-files-${id}.jpg`};
}

// ---- after the stamp: what you did, your rank and the poster
function nxMfWon(c) {
  const el = document.querySelector("#nxmf .nxmf-won"), T = nxV3T;
  if (!el) return;
  const ok = nxMfOk(c.id), r = nxMfRank();
  el.hidden = false;
  el.classList.toggle("ok", ok);
  el.innerHTML = `<button class="th" data-mfpos="${c.id}" type="button" aria-label="${T("Open the poster", "Abrir o cartaz")}"></button>
    <div class="tx"><small>${ok ? T("YOU SOLVED IT", "VOCÊ RESOLVEU") : T("YOU WATCHED THIS ONE", "ESSE VOCÊ SÓ ASSISTIU")}</small><strong>${ok ? _(nxMfDid(c)) : T("Play the scene and the case goes on your record.", "Jogue a cena e o caso entra na sua ficha.")}</strong>
      <p>${nxMfStars(r.k)} <b>${r.name}</b> ${r.n} / ${r.all}</p></div>
    <div class="bt">${ok ? `<button class="go" data-mfx1="${c.id}" type="button">${T("POST ON X ›", "POSTAR NO X ›")}</button>` : `<button class="go" data-mfc="${c.id}" type="button">${T("PLAY THE SCENE ›", "JOGAR A CENA ›")}</button>`}
      <button data-mfpos="${c.id}" type="button">${T("SEE THE POSTER", "VER O CARTAZ")}</button>${r.full && ok ? `<button data-mfpos="all" type="button">${T("ALL CASES CLOSED ★", "TODOS OS CASOS FECHADOS ★")}</button>` : ""}</div>`;
  nxMfPoster(c.id).then(p => { const b = el.querySelector(".th"); b && nxMf.id === c.id && (b.innerHTML = `<img alt="" src="${p.url}" width="1080" height="1350">`); }).catch(() => el.classList.add("nop"));
}
function nxMfPosterOpen(id, from) {
  const root = document.getElementById("nxmf"), T = nxV3T;
  nxMfPosterClose();
  nxMfFx("paper");
  const d = document.createElement("div");
  d.className = "nxmf-pos";
  d.setAttribute("role", "dialog"); d.setAttribute("aria-modal", "true"); d.setAttribute("aria-label", T("Poster of the case", "Cartaz do caso"));
  d.innerHTML = `<div class="fr"><div class="im"><p>${T("Printing…", "Imprimindo…")}</p></div><div class="bt"></div></div>`;
  root.appendChild(d);
  nxMf.pos = {id, from, d};
  nxMfPoster(id).then(p => {
    if (!nxMf.pos || nxMf.pos.d !== d) return;
    nxMf.pos.p = p;
    let file = null;
    try { file = new File([p.jpg], p.name, {type: "image/jpeg"}); if (!(navigator.canShare && navigator.canShare({files: [file]}) && matchMedia("(pointer:coarse)").matches)) file = null; } catch (e) { file = null; }
    nxMf.pos.file = file;
    d.querySelector(".im").innerHTML = `<img alt="${_(id === "all" ? nxMfRank().name : nxMfCase(nxMf.d.cases.find(x => x.id === id)).name)}" src="${p.url}" width="1080" height="1350">`;
    d.querySelector(".bt").innerHTML = `${file ? `<button class="go" data-mfsh type="button">${T("SHARE ›", "COMPARTILHAR ›")}</button>` : ""}<button class="${file ? "" : "go"}" data-mfx1="${id}" type="button">${T("POST ON X ›", "POSTAR NO X ›")}</button>
      <a class="b" href="${p.url}" download="${p.name}" data-mfdl>${T("SAVE THE IMAGE", "SALVAR A IMAGEM")}</a><button data-mfposx type="button">${T("CLOSE", "FECHAR")} ✕</button>`;
    d.querySelector(".go").focus({preventScroll: true});
  }).catch(() => { if (nxMf.pos && nxMf.pos.d === d) d.querySelector(".im").innerHTML = `<p>${T("Could not print the poster here.", "Não deu para montar o cartaz aqui.")}</p><button data-mfposx type="button">${T("CLOSE", "FECHAR")}</button>`; });
}
function nxMfPosterClose() {
  const p = nxMf.pos;
  if (!p) return false;
  nxMf.pos = null;
  p.d.remove();
  p.from && p.from.isConnected && p.from.focus({preventScroll: true});
  return true;
}
// X does not take an image by link: on a computer the poster goes to the clipboard first, ready to paste in the post
async function nxMfPostX(id) {
  const T = nxV3T, {t, u} = nxMfPost(id), go = () => window.open("https://x.com/intent/post?text=" + encodeURIComponent(t) + "&url=" + encodeURIComponent(u), "_blank", "noopener");
  let ok = false;
  if (matchMedia("(pointer:fine)").matches && typeof ClipboardItem !== "undefined" && navigator.clipboard && navigator.clipboard.write) {
    try { const p = await nxMfPoster(id); await navigator.clipboard.write([new ClipboardItem({"image/png": p.png})]); ok = true; } catch (e) {}
  }
  go();
  typeof nxToast === "function" && ok && nxToast(T("POSTER COPIED · PASTE IT IN THE POST (CTRL+V)", "CARTAZ COPIADO · COLE NO POST (CTRL+V)"));
}
function nxMfShare() {
  const p = nxMf.pos;
  if (!p || !p.file) return;
  const {t, u} = nxMfPost(p.id);
  navigator.share({files: [p.file], text: t + "\n" + u}).catch(() => {});
}
