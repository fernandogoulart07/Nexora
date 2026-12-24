/* NEXORA · FILA DO SCAN nas TVs (21/12/2026; 5 TVs em 22/12/2026). Pedidos do dono: "coloque a fila nas tvs, no telefone não
   precisa, arrume outra solução" e depois "existem 5 tvs, 1 sendo pesquisado em cada tv, mostrando várias fases do processo, e
   ao clicar na tv mostra o token sendo investigado em tempo real". Computador (> 1240 px, onde as TVs laterais aparecem): a
   fila roda até 5 análises ao mesmo tempo (api/_scan_queue.cjs, uma vaga por TV) e cada TV mostra a da sua vaga: as fases
   (✓ passou, ✕ falhou, – pulada, ● agora), a fase atual com o que já foi lido, a barra, o tempo correndo e quanto falta.
   TV sem análise: a próxima da fila começando, um resultado recente ou LIVRE (com o desenho de antes por trás). Tocar numa
   TV abre a investigação ao vivo daquela análise (NXSC.openQ(id), scripts/scan_queue.js); numa TV livre, a fila.
   Celular e tablet (≤ 1240 px, sem TVs): uma faixa fina embaixo do rádio com o que está sendo analisado.
   Dados: GET /api/scan?tv=1, uma cópia pequena da fila guardada numa chave só do Redis e no cache da Vercel (a Upstash cobra por
   comando: olhar a TV custa 1 comando). Pede a cada 12 s com a fila andando e a cada 75 s parada; nada com a aba escondida ou
   com o MANDY FILES ou a NEXORA FM abertos. Com o terminal da Mandy aberto, os mesmos dados vão para o painel da fila dentro
   dele (NXTV.term, scripts/scan_term.js) e as TVs ficam paradas. Com a tela da fila aberta, usa os dados dela. NXTV.fresh(id)
   pede de novo logo depois de um envio, com um parâmetro que passa pelo cache da Vercel. Entre duas leituras só os números que
   andam (tempo, barra, minutos) mudam, uma vez por segundo, sem redesenhar a TV. Prefixo nxtv / NXTV. */
(function () {
  "use strict";
  if (window.NXTV) return;
  var NXTV = window.NXTV = { data: null, at: 0, timer: 0, fails: 0, on: false, lang: null, key: "", term: null, bust: "", bustAt: 0 };
  var API = "/api/scan?tv=1";
  var BUSY_MS = 12000, IDLE_MS = 75000, WAIT_MS = 15000;
  var MQ = window.matchMedia ? matchMedia("(max-width:1240px)") : { matches: false };
  var pt = function () { return !!(window.NXI && NXI.lang === "pt"); };
  var T = function (p, e) { return pt() ? p : e; };
  var esc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  };
  var short = function (a) { return a ? a.slice(0, 6) + "…" + a.slice(-4) : ""; };
  var label = function (j) { return j.kind === "token" && j.symbol ? "$" + String(j.symbol).replace(/^\$/, "") : short(j.address); };
  var kind = function (k) { return k === "token" ? "TOKEN" : T("CARTEIRA", "WALLET"); };
  var mins = function (sec) {
    if (sec == null || !isFinite(sec)) return "—";
    if (sec < 60) return T("<1 min", "<1 min");
    return "~" + Math.round(sec / 60) + " min";
  };
  var ago = function (ms) {
    if (!ms) return "";
    var s = Math.max(0, (Date.now() - ms) / 1000);
    if (s < 90) return T("agora", "now");
    if (s < 3600) return Math.round(s / 60) + " min";
    if (s < 86400) return Math.round(s / 3600) + " h";
    return Math.round(s / 86400) + T(" d", " d");
  };
  // Short stage names (the TV is ~150 px wide); the queue screen keeps the long ones.
  var STAGE = {
    meta: ["contrato", "contract"], market: ["mercado", "market"], contract: ["segurança do contrato", "contract safety"],
    trades: ["quem compra e vende", "who buys and sells"], dev: ["o dev", "the dev"], deep: ["carteiras do dev", "dev wallets"],
    finish: ["fechando", "wrapping up"], kind: ["endereço", "address"], window: ["30 dias", "30 days"],
    discover: ["30 dias de operações", "30 days of trades"], outgoing: ["vendas", "sales"], receipts: ["transações", "transactions"],
    pools: ["pools", "pools"], prices: ["preço do ETH", "ETH price"],
  };
  var stage = function (j) { var s = STAGE[j.stage]; return s ? T(s[0], s[1]) : T("começando", "starting"); };
  // verdict: [css, icon, text]
  var VERD = {
    no: ["no", "✕", ["REPROVADO", "REJECTED"]], ok: ["ok", "✓", ["PASSOU", "PASSED"]],
    watch: ["watch", "◐", ["OBSERVAÇÃO", "WATCH"]], q: ["q", "·", ["SEM DADOS", "NO DATA"]],
    nc: ["q", "–", ["NÃO CHECADO", "NOT CHECKED"]],
  };
  var verdict = function (v, k) {
    var x = VERD[v] || VERD.q;
    var t = v === "no" && k === "wallet" ? ["REPROVADA", "REJECTED"] : v === "watch" && k === "token" ? ["FORA DO FILTRO", "OUTSIDE"] : x[2];
    return [x[0], x[1], T(t[0], t[1])];
  };

  // The same short copy from the queue screen's own data (when it is open it already asks every 5 s).
  function fromSnap(s) {
    var v = function (j) {
      var r = j.result;
      if (!r) return "q";
      if (r.verdict === "REJECTED") return "no";
      if (j.kind === "wallet") return r.status === "WATCHLIST" ? "watch" : "q";
      return r.passed ? "ok" : r.unchecked ? "nc" : "watch";
    };
    var b = function (j) { return { id: j.id, kind: j.kind, address: j.address, symbol: j.symbol || null }; };
    var run = function (r) { return Object.assign(b(r), { slot: r.slot, stage: r.stage, progress: r.progress || 0, etaSec: r.etaSec, startedAt: r.startedAt, detail: r.detail || null, live: r.live || null, log: r.log || null, early: r.early || null }); };
    var runs = runsOf(s).map(run);
    return {
      enabled: true, at: Date.now(), idle: !runs.length && !s.waiting.length, slots: s.slots || 1,
      running: s.running ? run(s.running) : null, runs: runs,
      waiting: s.waiting.length,
      next: s.waiting.slice(0, 4).map(function (j) { return Object.assign(b(j), { startsInSec: j.startsInSec }); }),
      recent: s.recent.slice(0, 8).map(function (j) { return Object.assign(b(j), { v: v(j), doneAt: j.doneAt }, j.p ? { p: j.p } : {}); }),
    };
  }
  // every analysis running now (one per slot / TV); a copy from before the 5 TVs has only `running`
  function runsOf(d) { return d ? d.runs || (d.running ? [Object.assign({ slot: 0 }, d.running)] : []) : []; }
  NXTV.runs = runsOf;

  function busyPage() {
    var c = document.documentElement.className + " " + (document.body ? document.body.className : "");
    if (NXTV.term && /\bmt-on\b/.test(c)) return false;     // the terminal shows the queue too (scripts/scan_term.js)
    return /\b(mt-on|nxmf-on|fm-on)\b/.test(c);
  }
  function termPage() { return /\bmt-on\b/.test(document.documentElement.className); }

  // ---------------------------------------------------------------- data
  function poll() {
    clearTimeout(NXTV.timer);
    if (document.hidden || busyPage()) { NXTV.timer = setTimeout(poll, WAIT_MS); return; }
    if (window.NXSC && NXSC.open && NXSC.snap) {
      NXTV.data = fromSnap(NXSC.snap); NXTV.at = Date.now(); NXTV.fails = 0;
      render(); NXTV.timer = setTimeout(poll, 6000); return;
    }
    if (NXTV.bust && Date.now() - NXTV.bustAt > 20 * 60000) NXTV.bust = "";
    fetch(API + (NXTV.bust ? "&j=" + encodeURIComponent(NXTV.bust) : ""), { cache: "default", signal: AbortSignal.timeout ? AbortSignal.timeout(12000) : undefined })
      .then(function (r) { return r.ok ? r.json() : null; })
      .catch(function () { return null; })
      .then(function (d) {
        if (d && d.enabled === false) { NXTV.data = null; off(); NXTV.timer = setTimeout(poll, 10 * 60000); return; }
        if (d && d.enabled) { NXTV.data = d; NXTV.at = Date.now(); NXTV.fails = 0; render(); try { self.nxP2 && nxP2.seen(d.recent); } catch (e) {} }
        else NXTV.fails++;
        var idle = NXTV.data ? NXTV.data.idle : true;
        NXTV.timer = setTimeout(poll, NXTV.fails ? Math.min(120000, 20000 * NXTV.fails) : idle ? IDLE_MS : BUSY_MS);
      });
  }

  // Between two looks the bar keeps moving toward the expected end (never past 97%) and the minutes count down.
  function live(d, r) {
    r = r || runsOf(d)[0];
    if (!r) return null;
    var dt = (Date.now() - (d.at || NXTV.at)) / 1000;
    var eta = r.etaSec != null ? Math.max(0, r.etaSec - dt) : null;
    var p = r.progress || 0;
    if (r.etaSec > 0) p = Math.min(0.97, p + (1 - p) * Math.min(1, dt / r.etaSec));
    return { p: Math.max(0.03, Math.min(1, p)), eta: eta };
  }
  var clock = function (ms) {
    if (ms == null || !isFinite(ms) || ms < 0) return "";
    var t = Math.floor(ms / 1000);
    return Math.floor(t / 60) + ":" + String(t % 60).padStart(2, "0");
  };

  // ---------------------------------------------------------------- desktop: the 5 TVs
  var tvs = null;
  function setupTVs() {
    if (tvs) return tvs;
    var crt = document.getElementById("crt");
    if (!crt) return null;
    var list = crt.querySelectorAll(".tv");
    if (list.length < 3) return null;
    crt.removeAttribute("aria-hidden");
    tvs = Array.prototype.map.call(list, function (t, i) {
      var cv = t.querySelector("canvas");
      if (cv) cv.setAttribute("aria-hidden", "true");
      var b = document.createElement("button");
      b.type = "button";
      b.className = "nxtv";
      b.setAttribute("data-scanq", "");
      t.appendChild(b);
      return { tv: t, el: b, cv: cv, i: i, fake: !!(cv && cv.getAttribute("data-k") === "txt") };
    });
    return tvs;
  }

  // What each TV shows: TV n = slot n of the queue. A TV without an analysis: the next job of the queue starting there (a
  // free slot takes the next job within seconds), else a recent result, else LIVRE.
  function assign(d) {
    var n = tvs.length, out = new Array(n), slots = d.slots || 1;
    runsOf(d).forEach(function (r) {
      var i = r.slot != null && r.slot < n && !out[r.slot] ? r.slot : -1;
      if (i < 0) for (var x = 0; x < n; x++) if (!out[x]) { i = x; break; }
      if (i >= 0) out[i] = { k: "run", j: r };
    });
    var next = d.waiting ? (d.next || []).slice() : [], rec = (d.recent || []).slice();
    for (var i = 0; i < n; i++) {
      if (out[i]) continue;
      if (next.length && i < slots) out[i] = { k: "next", j: next.shift() };
      else if (rec.length) out[i] = { k: "res", j: rec.shift() };
      else out[i] = { k: "idle" };
    }
    return out;
  }

  function head(txt, cls, right) {
    return '<div class="nxtv-h"><i class="nxtv-dot' + (cls ? " " + cls : "") + '"></i><span>' + esc(txt) + "</span>" + (right || "") + "</div>";
  }
  function nm(j) { return '<div class="nxtv-nm"><span class="nxtv-k ' + j.kind + '">' + kind(j.kind) + "</span><b>" + esc(label(j)) + "</b></div>"; }
  // the phases as small squares; with the queue screen's names when it is there (scripts/scan_queue.js)
  function phases(j, status) {
    if (!window.NXSC || !NXSC.phases) return [];
    return NXSC.phases(Object.assign({ status: status }, j));
  }
  function pips(L) {
    return L.length ? '<div class="nxtv-ph" aria-hidden="true">' + L.map(function (p) { return '<i class="' + p.st + '"></i>'; }).join("") + "</div>" : "";
  }
  function tvRun(x, j, d) {
    var L = phases(j, "running"), now = window.NXSC && NXSC.phaseNow ? NXSC.phaseNow(Object.assign({ status: "running" }, j)) : null;
    var run = L.filter(function (p) { return p.st === "run"; })[0];
    var bad = L.filter(function (p) { return p.st === "no"; }).pop();
    var l = live(d, j);
    var st = run ? '<small class="nxtv-st"><span>' + esc(run.short) + "</span>" + (now && now.ph.k === run.k && now.text ? " · " + esc(now.text) : "") + "</small>"
      : '<small class="nxtv-st">' + esc(stage(j)) + "</small>";
    var er = window.NXSC && NXSC.early ? NXSC.early(Object.assign({ status: "running" }, j)) : null;
    var fail = er ? '<small class="nxtv-fail ' + er[0] + '">' + (er[0] === "no" ? "✕ " : "◐ ") + "<b>" + esc(er[1]) + "</b>" + (bad ? " · " + esc(NXSC.phaseWhy(bad)) : "") + "</small>" : bad && window.NXSC && NXSC.phaseWhy ? '<small class="nxtv-fail">✕ ' + esc(NXSC.phaseWhy(bad)) + "</small>" : "";
    // the last thing the analysis found, in one line; without room for both, it takes the place of the phase's own line
    var m = !fail && window.NXSC && NXSC.lastMsg ? NXSC.lastMsg(j) : null, two = window.NXSC && NXSC.two && NXSC.two(j);
    if (m) st = (run ? '<small class="nxtv-st nxtv-st1"><span>' + esc(run.short) + "</span>" + (now && now.ph.k === run.k && now.text ? " · " + esc(now.text) : "") + "</small>" : "") + '<small class="nxtv-msg ' + m[0] + '">' + esc(m[1]) + "</small>";
    return head("TV " + (x.i + 1) + (two ? "" : " · " + T("AO VIVO", "LIVE")), "run", (two ? '<span class="nxtv-two">' + T("FASE 2", "PHASE 2") + "</span>" : "") + '<em class="nxtv-el" data-nx="el">' + clock(j.startedAt ? Date.now() - j.startedAt : null) + "</em>") +
      nm(j) + pips(L) + st + fail +
      '<div class="nxtv-bar"><i data-nx="bar" style="width:' + Math.round(100 * l.p) + '%"></i></div>' +
      '<div class="nxtv-row"><span class="nxtv-pct" data-nx="pct">' + Math.round(100 * l.p) + '%</span><span class="nxtv-eta" data-nx="eta">' + esc(mins(l.eta)) + "</span></div>" +
      (x.last && d.waiting ? '<small class="nxtv-more">+' + d.waiting + T(" na fila", " waiting") + " ›</small>" : "");
  }
  function tvNext(x, j) {
    return head("TV " + (x.i + 1) + " · " + T("COMEÇANDO", "STARTING"), "next") + nm(j) + pips(phases(j, "queued")) +
      '<small class="nxtv-st">' + T("próximo da fila · começa agora", "next in the queue · starting now") + "</small>";
  }
  function tvRes(x, j) {
    var v = verdict(j.v, j.kind);
    return head("TV " + (x.i + 1) + " · " + T("FEITO", "DONE"), "", '<em class="nxtv-el">' + esc(ago(j.doneAt)) + "</em>") + nm(j) +
      (j.p ? pips(phases(j, "done")) : "") + '<div class="nxtv-v ' + v[0] + '"><span class="nxtv-ic">' + v[1] + "</span>" + esc(v[2]) + "</div>" +
      '<small class="nxtv-go">' + T("VER O RESULTADO ›", "SEE THE RESULT ›") + "</small>";
  }
  function tvIdle(x, d, first) {
    var last = d.recent && d.recent[0];
    return head("TV " + (x.i + 1) + " · " + T("LIVRE", "FREE"), "idle") +
      (first ? '<div class="nxtv-idle"><small>' + T("Cole um token ou uma carteira no terminal da Mandy: a análise aparece aqui, ao vivo.",
        "Paste a token or a wallet in Mandy's terminal: the analysis shows up here, live.") + "</small>" +
        (last ? "" : '<span class="nxtv-go">' + T("ABRIR A FILA ›", "OPEN THE QUEUE ›") + "</span>") + "</div>" : "");
  }
  function ariaTV(x, a) {
    var j = a.j;
    if (a.k === "run") return "TV " + (x.i + 1) + ": " + T("analisando ", "scanning ") + label(j) + ". " + T("Abrir a investigação ao vivo.", "Open the live investigation.");
    if (a.k === "next") return "TV " + (x.i + 1) + ": " + T("começando ", "starting ") + label(j) + ". " + T("Abrir.", "Open.");
    if (a.k === "res") return "TV " + (x.i + 1) + ": " + label(j) + ", " + verdict(j.v, j.kind)[2] + ". " + T("Ver o resultado.", "See the result.");
    return "TV " + (x.i + 1) + ": " + T("livre. Abrir a fila do scan.", "free. Open the scan queue.");
  }
  function aria(d) {
    var r = runsOf(d);
    return T("Fila do scan: ", "Scan queue: ") + (r.length ? r.length + T(" analisando agora", " scanning now") : T("pronta", "ready")) + ", " +
      (d.waiting || 0) + T(" na fila. Abrir a fila.", " waiting. Open the queue.");
  }
  function drawTVs(d) {
    var t = setupTVs();
    if (!t) return;
    var A = assign(d), firstIdle = true;
    t.forEach(function (x, i) {
      var a = A[i];
      x.last = i === t.length - 1;
      var html = a.k === "run" ? tvRun(x, a.j, d) : a.k === "next" ? tvNext(x, a.j) : a.k === "res" ? tvRes(x, a.j) : tvIdle(x, d, firstIdle && !runsOf(d).length);
      if (a.k === "idle") firstIdle = false;
      if (x.el._h !== html) {
        x.el.innerHTML = html; x.el._h = html;
        x.dyn = a.k === "run" ? { el: x.el.querySelector('[data-nx="el"]'), bar: x.el.querySelector('[data-nx="bar"]'), pct: x.el.querySelector('[data-nx="pct"]'), eta: x.el.querySelector('[data-nx="eta"]') } : null;
      }
      x.job = a.k === "run" ? a.j : null;
      x.el.setAttribute("data-scanq", a.j ? a.j.id : "");
      x.el.setAttribute("aria-label", ariaTV(x, a));
      x.tv.className = x.tv.className.replace(/\s*nxtv-(tv|s-\w+)\b/g, "") + " nxtv-tv nxtv-s-" + a.k;
      // the old drawing goes on only behind a free TV (and never the fake stats one); hidden = not drawn (scripts: #crt canvas)
      if (x.cv) x.cv.style.display = a.k === "idle" && !x.fake ? "" : "none";
    });
  }
  // once a second: only the numbers that move (time, bar, %, minutes left)
  function tickTVs(d) {
    if (!tvs) return;
    tvs.forEach(function (x) {
      if (!x.job || !x.dyn) return;
      var l = live(d, x.job), D = x.dyn, p = Math.round(100 * l.p) + "%";
      if (D.el && x.job.startedAt) { var c = clock(Date.now() - x.job.startedAt); if (D.el.textContent !== c) D.el.textContent = c; }
      if (D.bar && D.bar.style.width !== p) D.bar.style.width = p;
      if (D.pct && D.pct.textContent !== p) D.pct.textContent = p;
      if (D.eta) { var m = mins(l.eta); if (D.eta.textContent !== m) D.eta.textContent = m; }
    });
  }

  // ---------------------------------------------------------------- phone / tablet: the strip under the radio
  var strip = null;
  function setupStrip() {
    if (strip && strip.isConnected) return strip;
    var anchor = document.querySelector("#nxradio.mob") || document.querySelector("#hud nav");
    if (!anchor) return null;
    strip = document.createElement("button");
    strip.type = "button";
    strip.id = "nxtvm";
    strip.setAttribute("data-scanq", "");
    anchor.insertAdjacentElement("afterend", strip);
    return strip;
  }
  function stripHTML(d) {
    var R = runsOf(d).slice().sort(function (a, b) { return (a.startedAt || 0) - (b.startedAt || 0); }), r = R[0], txt, cls = "idle";
    if (r) {
      cls = "run";
      var two = window.NXSC && NXSC.two && NXSC.two(r), m = window.NXSC && NXSC.lastMsg ? NXSC.lastMsg(r) : null;
      txt = '<span class="v">' + (two ? T("FASE 2 ", "PHASE 2 ") : T("ANALISANDO ", "SCANNING ")) + "</span><b>" + esc(label(r)) + "</b>" + (two && m ? " · " + esc(m[1]) : "") + (R.length > 1 ? ' <span class="v">+' + (R.length - 1) + "</span>" : "");
    } else if (d.recent && d.recent[0]) {
      var j = d.recent[0], v = verdict(j.v, j.kind);
      txt = T("ÚLTIMO ", "LAST ") + "<b>" + esc(label(j)) + '</b> <span class="' + v[0] + '">' + v[1] + " " + esc(v[2]) + "</span>";
    } else txt = T("PRONTA · COLE UM CA NO TERMINAL", "READY · PASTE A CA IN THE TERMINAL");
    var p = r ? live(d, r).p : 0;
    return '<i class="nxtv-dot ' + cls + '"></i><span class="nxtvm-t">' + T("FILA", "QUEUE") + '</span><span class="nxtvm-x">' + txt + "</span>" +
      (r ? '<span class="nxtvm-p">' + Math.round(100 * p) + "%</span>" : "") +
      '<span class="nxtvm-n">' + (d.waiting || 0) + T(" NA FILA", " WAITING") + '</span><span class="nxtvm-go">›</span>' +
      (r ? '<i class="nxtvm-bar" style="width:' + Math.round(100 * p) + '%"></i>' : "");
  }

  // ---------------------------------------------------------------- drawing
  function render() {
    var d = NXTV.data;
    if (!d) return;
    NXTV.lang = pt() ? "pt" : "en";
    if (!NXTV.on) { NXTV.on = true; document.documentElement.classList.add("nxtv-on"); }
    var a = aria(d);
    if (NXTV.term) NXTV.term(d);
    if (termPage()) return;                         // the page behind the terminal is hidden: the TVs wait
    if (!MQ.matches) drawTVs(d);
    var s = setupStrip();
    if (s) {
      var h2 = stripHTML(d);
      if (s._h !== h2) { s.innerHTML = h2; s._h = h2; }
      s.setAttribute("aria-label", a);
    }
  }
  function off() {
    if (!NXTV.on) return;
    NXTV.on = false;
    document.documentElement.classList.remove("nxtv-on");
    if (tvs) tvs.forEach(function (x) {
      x.el.innerHTML = ""; x.el._h = ""; x.job = null; x.dyn = null; x.el.setAttribute("data-scanq", "");
      x.tv.className = x.tv.className.replace(/\s*nxtv-(tv|s-\w+)\b/g, ""); if (x.cv) x.cv.style.display = "";
    });
    if (strip) { strip.innerHTML = ""; strip._h = ""; }
    if (NXTV.term) NXTV.term(null);                 // the queue was switched off: the panel in the terminal goes too
  }

  // Once a second: the moving numbers of the TVs (and the strip and the terminal panel, which are small) follow the clock; the
  // language follows the site; every 30 s the "x min" of the results age.
  var n = 0;
  setInterval(function () {
    if (!NXTV.data || document.hidden || busyPage()) return;
    n++;
    var lang = pt() ? "pt" : "en";
    if (lang !== NXTV.lang || n % 30 === 0) { render(); return; }
    if (!runsOf(NXTV.data).length) return;
    if (termPage()) { if (NXTV.term) NXTV.term(NXTV.data); return; }
    if (!MQ.matches) tickTVs(NXTV.data);
    var s2 = strip && strip.isConnected ? strip : null;
    if (s2 && MQ.matches) { var h2 = stripHTML(NXTV.data); if (s2._h !== h2) { s2.innerHTML = h2; s2._h = h2; } }
  }, 1000);
  if (MQ.addEventListener) MQ.addEventListener("change", function () { if (NXTV.data) render(); });
  document.addEventListener("visibilitychange", function () { if (!document.hidden && Date.now() - NXTV.at > BUSY_MS) poll(); });

  function start() { setTimeout(poll, 1500); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
  NXTV.poll = poll;
  // right after this visitor sends a token or a wallet: a look that skips the CDN copy (another URL), so it shows at once
  NXTV.fresh = function (id) { NXTV.bust = String(id || Date.now()); NXTV.bustAt = Date.now(); setTimeout(poll, 800); };
  NXTV.dbg = function () {
    return { on: NXTV.on, at: NXTV.at, fails: NXTV.fails, data: NXTV.data, tvs: !!tvs, strip: !!(strip && strip.isConnected),
      shows: tvs ? tvs.map(function (x) { return (x.tv.className.match(/nxtv-s-(\w+)/) || [])[1] || ""; }) : [] };
  };
})();
