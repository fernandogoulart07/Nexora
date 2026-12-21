/* NEXORA · FILA DO SCAN · MANDY AO VIVO (Fase AG). A small panel where Mandy narrates the analysis that is running: each fact
   read on-chain appears as a line typed on screen (launch, market, contract, real sellers, the dev, the wallets the dev funded),
   red flags in red, and she speaks at the key moments with lines already recorded on the site (no live voice API).
   Opened from the queue (the token being analysed, or your own one waiting in line). Data: /api/scan?id= → job.live while it
   runs (facts read so far, from the worker), job.result when done. Only public numbers: never a weight, a cut or a threshold.
   Uses NXSC.h (helpers of scan_queue.js), NXSC_LV (poses and recorded lines, from scan_queue.py), NXSCA (site audio). */
(function () {
  "use strict";
  var NXSC = window.NXSC, H = NXSC.h, CFG = window.NXSC_LV || { B: [], L: {} };
  var T = H.T, esc = H.esc, num = H.num, usd = H.usd, short = H.short;
  var LV = NXSC.lv = { open: false, id: null, job: null, el: null, shown: {}, todo: [], typing: false, timer: 0, poll: 0, raf: 0,
    said: {}, sp: null, buf: new Map(), pose: 8, mute: (function () { try { return localStorage.getItem("nx_scv") === "1"; } catch (e) { return false; } })() };
  var lang = function () { return window.NXI && NXI.lang === "pt" ? "pt" : "en"; };
  var A = function () { return window.NXSCA || null; };

  // ------------------------------------------------------------- facts: [key, tone (i ok bad skip), text, voice key]
  function when(sec) {
    if (!sec) return "";
    var d = new Date(sec * 1000), p2 = function (x) { return String(x).padStart(2, "0"); };
    var hm = p2(d.getUTCHours()) + ":" + p2(d.getUTCMinutes()) + " UTC";
    var M = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    var age = Math.max(0, Date.now() / 1000 - sec), ag = age < 3600 ? Math.max(1, Math.round(age / 60)) + " min" : age < 172800 ? Math.round(age / 3600) + " h" : Math.round(age / 86400) + T(" dias", " days");
    return T(p2(d.getUTCDate()) + "/" + p2(d.getUTCMonth() + 1) + "/" + d.getUTCFullYear() + " às " + hm + " (há " + ag + ")",
      M[d.getUTCMonth()] + " " + d.getUTCDate() + ", " + d.getUTCFullYear() + " at " + hm + " (" + ag + " ago)");
  }
  function pct(v, d) { return num(v, d == null ? 1 : d) + "%"; }
  var flag = function (k, code) { return [k + ":" + code, "bad", T("Alerta: ", "Red flag: ") + H.reason(code) + "."]; };
  // first line, by status: in line (yours), running, or a finished one opened from its result
  function startLine(j, tok, name) {
    var d = tok ? ["o token ", "do token ", "no token "] : ["a carteira ", "da carteira ", "na carteira "], en = (tok ? "" : "wallet ") + name;
    if (j.status === "queued") return ["goq", "i", T((tok ? "O token " : "A carteira ") + name + " está na fila" + (j.position ? ", posição #" + j.position : "") + ". Fica aqui que eu narro quando começar.",
      (tok ? "" : "Wallet ") + name + " is in line" + (j.position ? " (#" + j.position + ")" : "") + ". Stay here and I'll narrate it when it starts.")];
    if (j.status === "done") return ["god", "i", T("Veja o que eu achei " + d[2] + name + ".", "Here's what I found on " + en + ".")];
    return ["go", "i", T("Começando a análise " + d[1] + name + ". Vou te contando o que eu acho.", "Starting the analysis of " + en + ". I'll tell you what I find.")];
  }

  // the result of a finished token, in the shape of job.live
  function liveOfResult(r) {
    var c = r.checks || {}, m = r.market, d = r.dev, dp = r.deep;
    var o = { at: "finish", meta: { symbol: r.symbol, name: r.name } };
    if (m) o.market = { fdv: m.fdv, liquidity: m.liquidity, volume24h: m.volume24h, buys1h: m.buys1h, sells1h: m.sells1h, drawdownPct: m.drawdownPct, createdAt: m.createdAt, flags: c.market || [] };
    else o.market = { flags: c.market || [] };
    o.contract = { holders: r.contract ? r.contract.holders : null, tax: r.contract ? r.contract.tax : null, flags: c.contract || [] };
    o.trades = r.sellers24h != null ? { sellers24h: r.sellers24h, traders24h: r.traders24h, flags: c.trades || [] } : { flags: c.trades || [] };
    o.dev = d ? { address: d.address, launchBlock: d.launchBlock, done: true, status: d.status, burns: d.burns, group: d.cluster, flags: c.dev || [] } : { done: true, flags: c.dev || [] };
    if (dp) o.deep = { status: dp.status, linked: dp.linked, holdPct: dp.holdPct, soldVia: dp.soldVia || [], sold: (dp.soldTx || []).length, reused: dp.reused, hours: dp.hours };
    else if (c.deepSkipped) o.deep = { skipped: true };
    return o;
  }

  function tokenFacts(j) {
    var L = j.result ? liveOfResult(j.result) : j.live, F = [], sym = H.label(j);
    F.push(startLine(j, true, sym));
    if (!L) return F;
    if (L.meta && L.meta.name) F.push(["meta", "i", T("Contrato lido: " + esc(L.meta.name) + (L.meta.symbol ? " ($" + esc(L.meta.symbol) + ")" : "") + ".", "Contract read: " + esc(L.meta.name) + (L.meta.symbol ? " ($" + esc(L.meta.symbol) + ")" : "") + ".")]);
    var m = L.market;
    if (m) {
      if (m.createdAt) F.push(["launch", "i", T("Lançado em " + when(m.createdAt) + ".", "Launched on " + when(m.createdAt) + ".")]);
      if (m.fdv != null) F.push(["mkt", "i", T("Mercado: FDV " + usd(m.fdv) + " · liquidez " + usd(m.liquidity) + " · volume 24h " + usd(m.volume24h) + ".",
        "Market: FDV " + usd(m.fdv) + " · liquidity " + usd(m.liquidity) + " · 24h volume " + usd(m.volume24h) + ".")]);
      if (m.buys1h != null) F.push(["act", "i", T("Última hora: " + num(m.buys1h) + " compras e " + num(m.sells1h) + " vendas" + (m.drawdownPct != null ? " · " + pct(m.drawdownPct) + " abaixo do topo" : "") + ".",
        "Last hour: " + num(m.buys1h) + " buys and " + num(m.sells1h) + " sells" + (m.drawdownPct != null ? " · " + pct(m.drawdownPct) + " below the high" : "") + ".")]);
      if (m.flags) { if (m.flags.length) m.flags.forEach(function (c) { F.push(flag("mf", c)); }); else if (L.contract || L.at !== "market") F.push(["mok", "ok", T("Mercado dentro do filtro.", "Market inside the filter.")]); }
    }
    var c = L.contract;
    if (c) {
      if (c.holders != null || c.tax) F.push(["ct", "i", T("Contrato: " + (c.holders != null ? num(c.holders) + " holders · " : "") + "taxa de compra / venda " + (c.tax ? c.tax.map(function (t) { return t == null ? "—" : pct(100 * t); }).join(" / ") : "—") + ".",
        "Contract: " + (c.holders != null ? num(c.holders) + " holders · " : "") + "buy / sell tax " + (c.tax ? c.tax.map(function (t) { return t == null ? "—" : pct(100 * t); }).join(" / ") : "—") + ".")]);
      if (c.flags.length) c.flags.forEach(function (x) { F.push(flag("cf", x)); });
      else F.push(["cok", "ok", T("Sem honeypot, sem taxa alta, sem poder do dono.", "No honeypot, no high tax, no owner powers.")]);
    }
    var tr = L.trades;
    if (tr) {
      if (tr.sellers24h != null) F.push(["tr", "i", T("Negociação: " + num(tr.sellers24h) + " vendedores de verdade e " + num(tr.traders24h) + " carteiras negociando em 24h.",
        "Trading: " + num(tr.sellers24h) + " real sellers and " + num(tr.traders24h) + " wallets trading in 24h.")]);
      var tf = (tr.flags || []).filter(function (x) { return x !== "DEV_SOLD"; });
      if (tf.length) tf.forEach(function (x) { F.push(flag("tf", x)); });
      else if (tr.sellers24h != null) F.push(["tok", "ok", T("Tem gente de verdade conseguindo vender.", "Real people are able to sell.")]);
    }
    var d = L.dev;
    if (d) {
      if (d.address) F.push(["devf", "i", T("Achei o dev: " + short(d.address) + ". O token foi lançado no bloco " + num(d.launchBlock) + ".",
        "Found the dev: " + short(d.address) + ". The token was launched in block " + num(d.launchBlock) + "."), "devf"]);
      if (d.done) {
        var dsold = (d.flags || []).concat(tr && tr.flags && tr.flags.indexOf("DEV_SOLD") >= 0 ? ["DEV_SOLD"] : []);
        var seen = {};
        dsold.forEach(function (x) { if (seen[x]) return; seen[x] = 1; var f = flag("df", x); if (x === "DEV_SOLD") f[3] = "dsold"; F.push(f); });
        if (!dsold.length && d.status === "CLEAN") F.push(["dok", "ok", T("O dev nunca vendeu.", "The dev never sold."), "dclean"]);
        if (d.burns) F.push(["burn", "i", T("O dev queimou tokens " + (d.burns > 1 ? num(d.burns) + " vezes." : "uma vez."), "The dev burned tokens " + (d.burns > 1 ? num(d.burns) + " times." : "once.")), "burn"]);
        if (d.group > 1) F.push(["grp", "i", T("Grupo do dev: " + num(d.group) + " carteiras que receberam o token dele.", "Dev group: " + num(d.group) + " wallets that got the dev's tokens.")]);
      }
    }
    var dp = L.deep;
    if (dp) {
      if (dp.skipped) F.push(["dskip", "skip", T("Carteiras laterais do dev não checadas: o token já falhou antes.", "Dev side wallets not checked: the token already failed.")]);
      else {
        var h = dp.hours || [3, 1];
        F.push(["dps", "i", T("Cruzando os dados: sigo o ETH do dev de " + h[0] + " h antes até " + h[1] + " h depois do lançamento.",
          "Crossing the data: following the dev's ETH from " + h[0] + " h before to " + h[1] + " h after the launch."), "deep"]);
        if (dp.reused) F.push(["dpr", "i", T("O radar da NEXORA já tinha lido essa janela: aproveito a leitura.", "The NEXORA radar already read this window: I reuse it.")]);
        if (dp.status === "SOLD") {
          var side = (dp.soldVia || []).some(function (v) { return v !== "funder" && v !== "sibling"; });
          F.push(["dsold", "bad", T("Alerta: ", "Red flag: ") + H.reason(side ? "DEV_SIDE_WALLET_SOLD" : "DEV_SIBLING_SOLD") + ".", side ? "side" : null]);
        } else if (dp.status === "CLEAN") {
          F.push(["dclean", "ok", dp.linked ? T(num(dp.linked) + " carteiras ligadas ao dev, nenhuma vendeu.", num(dp.linked) + " wallets linked to the dev, none sold.")
            : T("Nenhuma carteira ligada ao dev na janela do lançamento.", "No wallet linked to the dev around the launch."), dp.linked ? "sideok" : null]);
        } else if (dp.status === "TOO_WIDE") F.push(flag("dw", "DEEP_TOO_WIDE"));
        else if (dp.status === "ERROR") F.push(flag("de", "DEEP_INCOMPLETE"));
        if (dp.status && dp.holdPct != null) F.push(["dhold", "i", T("O grupo do dev ainda segura " + pct(dp.holdPct, 2) + " da oferta.", "The dev group still holds " + pct(dp.holdPct, 2) + " of the supply.")]);
      }
    }
    return F;
  }

  function walletFacts(j) {
    var L = j.live || {}, r = j.result, F = [];
    F.push(startLine(j, false, short(j.address)));
    if (L.kind === "contract" || (r && (r.reasons || []).indexOf("CONTRACT") >= 0)) F.push(["kind", "bad", T("Esse endereço é um contrato, não uma carteira.", "That address is a contract, not a wallet.")]);
    else if (L.kind || r) F.push(["kind", "ok", T("É uma carteira de verdade (não é contrato).", "It is a real wallet (not a contract).")]);
    if (L.known && L.known.rank) F.push(["known", "i", T("Ela já está no mapa da NEXORA (#" + L.known.rank + ").", "It is already on the NEXORA map (#" + L.known.rank + ").")]);
    if (L.window || r) F.push(["win", "i", T("Lendo os últimos 30 dias de operações na Robinhood Chain.", "Reading the last 30 days of trades on Robinhood Chain.")]);
    var past = function (st) { var S = ["kind", "window", "discover", "outgoing", "receipts", "pools", "meta", "prices", "market", "finish"]; return S.indexOf(L.at) > S.indexOf(st); };
    if (L.transfers != null && past("discover")) F.push(["tf", "i", T("Achei " + num(L.transfers) + " transferências de tokens" + (L.cut ? " (li " + num(L.window && L.window.read, 1) + " dos 30 dias no tempo da análise)" : "") + ".",
      "Found " + num(L.transfers) + " token transfers" + (L.cut ? " (read " + num(L.window && L.window.read, 1) + " of the 30 days in time)" : "") + ".")]);
    if (L.tokens != null) F.push(["tk", "i", T(num(L.tokens) + " tokens diferentes passaram por ela.", num(L.tokens) + " different tokens went through it.")]);
    if (L.txs != null) F.push(["tx", "i", T(num(L.txs) + " transações para conferir.", num(L.txs) + " transactions to check.")]);
    if (L.pools != null && past("pools")) F.push(["pl", "i", T("Identifiquei " + num(L.pools) + " pools de negociação.", "Identified " + num(L.pools) + " trading pools.")]);
    if (L.symbols && L.symbols.length) F.push(["sy", "i", T("Os que ela mais negociou: ", "Most traded: ") + L.symbols.slice(0, 5).map(function (s) { return "$" + esc(s); }).join(", ") + "."]);
    if (L.bot) F.push(flag("bot", "BOT_HIGH_FREQUENCY"));
    if (past("meta") && !r) F.push(["px", "i", T("Calculando o valor de cada operação, hora a hora.", "Pricing every trade, hour by hour.")]);
    if (r && r.kind === "wallet") {
      var st = r.stats || {};
      if (r.score != null) F.push(["sc", "i", T("Nota NEXORA: ", "NEXORA score: ") + num(r.score, 1) + "."]);
      if (st.closed != null) F.push(["st", "i", T(num(st.closed) + " posições fechadas · " + (st.winRate != null ? num(100 * st.winRate) + "% de acerto" : "") + (st.x2 ? " · " + num(st.x2) + " com 2× ou mais" : "") + ".",
        num(st.closed) + " closed positions · " + (st.winRate != null ? num(100 * st.winRate) + "% hit rate" : "") + (st.x2 ? " · " + num(st.x2) + " at 2× or more" : "") + ".")]);
      if (st.realizedPnlUsd != null) F.push(["pnl", st.realizedPnlUsd >= 0 ? "ok" : "bad", T("Resultado realizado: " + usd(st.realizedPnlUsd) + " · em carteira " + usd(st.openValueUsd) + ".", "Realized result: " + usd(st.realizedPnlUsd) + " · holding " + usd(st.openValueUsd) + ".")]);
      (r.reasons || []).filter(function (x) { return x !== "CONTRACT"; }).forEach(function (x) { F.push(flag("wf", x)); });
    }
    return F;
  }

  function facts(j) {
    var F = j.kind === "wallet" ? walletFacts(j) : tokenFacts(j);
    if (j.status === "done" && j.result) {
      var v = H.verdict(j.kind, j.result), r = j.result;
      var vk = j.kind === "wallet" && r.status === "WATCHLIST" ? "wwatch" : "done";
      F.push(["end", v[0] === "ok" ? "ok" : v[0] === "no" ? "bad" : "i", T("Resultado: ", "Result: ") + esc(v[1]) + ".", vk]);
      if (j.kind === "token" && r.passed) F.push(["end2", "i", T("Melhor resultado possível: QUARENTENA. Não é recomendação de compra.", "Best possible result: QUARANTINE. Not a buy recommendation.")]);
      if (j.kind === "wallet" && r.candidate) F.push(["end2", "i", T("Pode entrar no mapa numa próxima atualização (ainda falta a checagem de independência).", "It may join the map in a future update (the independence check is still pending).")]);
    }
    return F;
  }

  // ------------------------------------------------------------- voice (recorded lines only)
  function line(k) { var L = (CFG.L[lang()] || {})[k]; return L && L[1] ? L : null; }
  function voiceOn() { var a = A(); return !LV.mute && !!a && a.voice(); }
  function pose(p) {
    LV.pose = p;
    var img = LV.el && LV.el.querySelector(".lv-pf img");
    if (img && CFG.B[p] && img.getAttribute("src") !== CFG.B[p]) img.src = CFG.B[p];
  }
  function stopVoice() {
    LV.wait = null;
    var sp = LV.sp; LV.sp = null;
    if (sp) { try { sp.src && (sp.src.onended = null, sp.src.stop()); } catch (e) {} sp.end(); }
  }
  var RANK = { done: 3, wwatch: 3, side: 2, dsold: 2 };
  function say(k, bad) {
    var ln = line(k);
    if (!ln || LV.said[k]) return;
    if (LV.sp && !(bad && !LV.sp.bad)) {                 // one line at a time; a red flag can cut a calm line
      var w = LV.wait;                                   // the next one waits (the more important wins), for at most 6 s
      if (!w || (RANK[k] || 0) >= (RANK[w.k] || 0)) LV.wait = { k: k, bad: bad, at: performance.now() };
      return;
    }
    LV.said[k] = 1; LV.wait = null;
    var P = ln[2] || [[0, 10]];
    pose(P[0][1]);
    if (!voiceOn()) return;
    var a = A(), ctx = a.ctx();
    if (!ctx) return;
    stopVoice();
    var sp = LV.sp = { bad: !!bad, end: function () {
      if (sp.ended) return; sp.ended = 1;
      a.duck(0); LV.el && LV.el.classList.remove("talk"); if (LV.sp === sp) LV.sp = null; pose(LV.job && LV.job.status === "done" ? 17 : 8);
      var w = LV.wait; LV.wait = null;
      if (w && LV.open && performance.now() - w.at < 6000) setTimeout(function () { if (LV.open && !LV.sp) say(w.k, w.bad); }, 350);
    } };
    var play = function (buf) {
      if (LV.sp !== sp || !LV.open) return;
      if (!LV.vg) {
        LV.vg = ctx.createGain(); var Lm = ctx.createDynamicsCompressor(), pre = ctx.createGain(); pre.gain.value = .565;
        Lm.threshold.value = -9; Lm.knee.value = 3; Lm.ratio.value = 12; Lm.attack.value = .003; Lm.release.value = .15;
        LV.vg.connect(pre); pre.connect(Lm); Lm.connect(ctx.destination);
      }
      var s = ctx.createBufferSource(); s.buffer = buf; s.connect(LV.vg); sp.src = s;
      s.onended = function () { sp.end(); };
      a.duck(1); LV.el && LV.el.classList.add("talk"); a.sfx("blip");
      var t0 = performance.now(), dur = buf.duration;
      var step = function () { if (LV.sp !== sp) return; var f = (performance.now() - t0) / 1000 / dur; var p = P[0][1]; P.forEach(function (x) { if (f >= x[0]) p = x[1]; }); if (p !== LV.pose) pose(p); if (f < 1) requestAnimationFrame(step); };
      s.start(); requestAnimationFrame(step);
    };
    var get = function () {
      var b = LV.buf.get(ln[1]); if (b) return play(b);
      fetch(ln[1]).then(function (r) { if (!r.ok) throw 0; return r.arrayBuffer(); })
        .then(function (ab) { return new Promise(function (res, rej) { ctx.decodeAudioData(ab, res, rej); }); })
        .then(function (buf) { LV.buf.set(ln[1], buf); play(buf); })
        .catch(function () { if (LV.sp === sp) sp.end(); });
    };
    if (ctx.state !== "running") { try { ctx.resume(); } catch (e) {} setTimeout(function () { ctx.state === "running" ? get() : sp.end(); }, 250); }
    else get();
  }

  // ------------------------------------------------------------- the panel
  function el() {
    if (LV.el) return LV.el;
    var o = LV.el = document.createElement("div");
    o.id = "nxlv"; o.hidden = true;
    o.setAttribute("data-noi18n", ""); o.setAttribute("role", "dialog"); o.setAttribute("aria-labelledby", "nxlv-t");
    document.body.appendChild(o);
    o.addEventListener("click", function (e) {
      var b = e.target.closest("[data-l]"); if (!b) return;
      var a = b.getAttribute("data-l");
      if (a === "x") close();
      else if (a === "vo") { LV.mute = !LV.mute; try { localStorage.setItem("nx_scv", LV.mute ? "1" : "0"); } catch (x) {} if (LV.mute) stopVoice(); head(); }
      else if (a === "res") { var id = LV.id; close(); NXSC.openQ(id); }
    });
    return o;
  }
  function head() {
    var o = el(), j = LV.job || { kind: "token", address: "" };
    var h = o.querySelector(".lv-h");
    var html = '<div class="lv-pf"><img alt="" src="' + esc(CFG.B[LV.pose] || "") + '"></div><div class="lv-t"><b id="nxlv-t">' + T("MANDY · ANÁLISE AO VIVO", "MANDY · LIVE ANALYSIS") + '</b><small>' +
      H.kindTag(j.kind) + "<span>" + H.label(j) + "</span>" + (H.label(j) !== short(j.address) ? "<em>" + esc(short(j.address)) + "</em>" : "") + '</small></div>' +
      (line("devf") ? '<button type="button" class="lv-b lv-vo' + (LV.mute ? " off" : "") + '" data-l="vo" aria-pressed="' + LV.mute + '" aria-label="' + (LV.mute ? T("Ligar a voz da Mandy", "Turn Mandy's voice on") : T("Silenciar a Mandy", "Mute Mandy")) + '">' +
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4 9v6h4l5 4V5L8 9z" stroke-linejoin="round"/>' + (LV.mute ? '<path d="M16 9.5l5 5M21 9.5l-5 5"/>' : '<path d="M16 9a4 4 0 0 1 0 6M18.5 6.5a7.5 7.5 0 0 1 0 11"/>') + "</svg></button>" : "") +
      '<button type="button" class="lv-b" data-l="x" aria-label="' + T("Fechar", "Close") + '">✕</button>';
    if (!h) { o.innerHTML = '<header class="lv-h"></header><div class="lv-pg"></div><ol class="lv-feed" aria-live="polite"></ol><footer class="lv-f"></footer>'; h = o.querySelector(".lv-h"); }
    h.innerHTML = html;
  }
  function status() {
    var o = el(), j = LV.job; if (!j) return;
    var pg = o.querySelector(".lv-pg"), f = o.querySelector(".lv-f");
    if (j.status === "done") {
      var v = H.verdict(j.kind, j.result);
      pg.innerHTML = '<div class="lv-v ' + v[0] + '">' + esc(v[1]) + "</div>";
      f.innerHTML = '<button type="button" class="lv-go" data-l="res">' + T("VER O RESULTADO COMPLETO ›", "SEE THE FULL RESULT ›") + "</button><span>" + T("Não é recomendação de compra.", "Not a buy recommendation.") + "</span>";
      return;
    }
    var s = j.status === "running" ? H.stageText(j) : T("na fila", "in line") + (j.position ? " · #" + j.position : "") + (j.startsInSec != null ? " · " + T("começa em ", "starts in ") + H.mins(j.startsInSec) : "");
    var dp = j.live && j.live.deep;
    if (j.status === "running" && dp && dp.found != null && !dp.status) s += " · " + T("carteiras ligadas achadas: ", "linked wallets found: ") + num(dp.found);
    pg.innerHTML = '<div class="nxsc-bar"><i style="width:' + Math.round(Math.max(3, Math.min(100, 100 * (j.progress || 0)))) + '%"></i></div><div class="lv-st"><i class="nxsc-pulse"></i><span>' + esc(s) + '</span><em>' +
      (j.etaSec != null && j.status === "running" ? T("falta ", "") + H.mins(j.etaSec) + T("", " left") : "") + "</em></div>";
    f.innerHTML = "<span>" + T("Dados públicos da Robinhood Chain · não é recomendação de compra", "Public Robinhood Chain data · not a buy recommendation") + "</span>";
  }
  // new facts go to the end of the line, typed one by one
  function feed() {
    var F = facts(LV.job);
    F.forEach(function (f) {
      if (LV.shown[f[0]] || (f[0] === "god" && Object.keys(LV.shown).length)) return;
      LV.shown[f[0]] = 1; LV.todo.push(f);
    });
    if (!LV.typing) next();
  }
  function next() {
    var f = LV.todo.shift(), ol = LV.el && LV.el.querySelector(".lv-feed");
    if (!f || !ol || !LV.open) { LV.typing = false; dots(); return; }
    LV.typing = true; dots(true);
    var li = document.createElement("li"); li.className = f[1];
    li.innerHTML = "<i>" + ({ ok: "✓", bad: "!", skip: "–" }[f[1]] || "•") + "</i><span></span>";
    ol.appendChild(li);
    if (f[3]) say(f[3], f[1] === "bad");
    else if (f[1] === "bad") pose(5);
    var tmp = document.createElement("span"); tmp.innerHTML = f[2]; var txt = tmp.textContent, sp = li.querySelector("span"), k = 0;
    var cps = LV.todo.length > 4 ? 140 : 55, t0 = performance.now();
    var tick = function () {
      if (!LV.open) return;
      k = Math.min(txt.length, Math.round((performance.now() - t0) / 1000 * cps));
      sp.textContent = txt.slice(0, k);
      ol.scrollTop = ol.scrollHeight;
      if (k < txt.length) { LV.raf = requestAnimationFrame(tick); return; }
      sp.innerHTML = f[2];
      LV.timer = setTimeout(next, LV.todo.length > 4 ? 120 : 380);
    };
    LV.raf = requestAnimationFrame(tick);
  }
  function dots(off) {
    var ol = LV.el && LV.el.querySelector(".lv-feed"); if (!ol) return;
    var d = ol.querySelector(".lv-dots");
    var on = !off && LV.job && LV.job.status !== "done";
    if (on && !d) { d = document.createElement("li"); d.className = "lv-dots"; d.innerHTML = "<i>•</i><span><b></b><b></b><b></b></span>"; ol.appendChild(d); ol.scrollTop = ol.scrollHeight; }
    else if (!on && d) d.remove();
    else if (on && d && d !== ol.lastElementChild) ol.appendChild(d);
    if (off && d) d.remove();
  }
  function poll() {
    clearTimeout(LV.poll);
    if (!LV.open || !LV.id) return;
    H.api("?id=" + encodeURIComponent(LV.id)).then(function (r) {
      if (!LV.open) return;
      if (r && r.job) {
        var was = LV.job && LV.job.status;
        LV.job = r.job;
        if (r.job.status === "done") { NXSC.full[r.job.id] = r.job; if (was && was !== "done") pose(17); }
        status(); feed();
      }
      if (!LV.job || LV.job.status !== "done") LV.poll = setTimeout(poll, document.hidden ? 15000 : 5000);
    });
  }
  function open(id, job) {
    var o = el();
    if (LV.open && LV.id === id) return;
    if (LV.open) close(true);
    if (!LV.open) LV.opener = document.activeElement;
    LV.open = true; LV.id = id; LV.job = job || null; LV.shown = {}; LV.todo = []; LV.said = {}; LV.typing = false;
    pose(job && job.status === "done" ? 17 : 8);
    head();
    o.querySelector(".lv-feed").innerHTML = "";
    o.hidden = false;
    requestAnimationFrame(function () { o.classList.add("on"); });
    var q = document.getElementById("nxsc"); q && q.classList.add("lvon");
    if (LV.job) { status(); feed(); }
    poll();
    var x = o.querySelector('[data-l="x"]'); x && setTimeout(function () { x.focus({ preventScroll: true }); }, 60);
  }
  function close(swap) {
    var o = LV.el; if (!o || !LV.open) return;
    LV.open = false; clearTimeout(LV.poll); clearTimeout(LV.timer); cancelAnimationFrame(LV.raf); stopVoice();
    o.classList.remove("on", "talk");
    var q = document.getElementById("nxsc"); q && !swap && q.classList.remove("lvon");
    if (!swap) {
      setTimeout(function () { if (!LV.open) o.hidden = true; }, 220);
      var op = LV.opener; LV.opener = null;
      if (op && op.isConnected && op.focus) try { op.focus({ preventScroll: true }); } catch (e) {}
    }
  }
  LV.openPanel = open; LV.closePanel = close; LV.facts = facts;
  NXSC.lvOpen = open; NXSC.lvClose = close;
})();
