/* NEXORA · FILA DO SCAN nas TVs (21/12/2026). Pedido do dono: "coloque a fila nas tvs, no telefone não precisa, arrume outra
   solução". Computador (> 1240 px, onde as TVs laterais aparecem): as 3 primeiras TVs mostram a fila ao vivo (ANALISANDO AGORA,
   NA FILA, ÚLTIMOS RESULTADOS); as outras duas continuam decorativas. Celular e tablet (≤ 1240 px, sem TVs): uma faixa fina embaixo
   do rádio com o que está sendo analisado. Tocar em qualquer um abre a tela da fila (NXSC.openQ).
   Dados: GET /api/scan?tv=1, uma cópia pequena da fila guardada numa chave só do Redis e no cache da Vercel (a Upstash cobra por
   comando: olhar a TV custa 1 comando). Pede a cada 20 s com a fila andando e a cada 75 s parada; nada com a aba escondida ou com a
   NEXORA CABALS ou a NEXORA FM abertas. Com o terminal da Mandy aberto, os mesmos dados vão para o painel da fila dentro dele
   (NXTV.term, scripts/scan_term.js) e as TVs ficam paradas. Com a tela da fila aberta, usa os dados dela. NXTV.fresh(id) pede de
   novo logo depois de um envio, com um parâmetro que passa pelo cache da Vercel. Prefixo nxtv / NXTV. */
(function () {
  "use strict";
  if (window.NXTV) return;
  var NXTV = window.NXTV = { data: null, at: 0, timer: 0, fails: 0, on: false, lang: null, key: "", term: null, bust: "", bustAt: 0 };
  var API = "/api/scan?tv=1";
  var BUSY_MS = 20000, IDLE_MS = 75000, WAIT_MS = 15000;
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
      return r.passed ? "ok" : "watch";
    };
    var b = function (j) { return { id: j.id, kind: j.kind, address: j.address, symbol: j.symbol || null }; };
    var r = s.running;
    return {
      enabled: true, at: Date.now(), idle: !r && !s.waiting.length,
      running: r ? Object.assign(b(r), { stage: r.stage, progress: r.progress || 0, etaSec: r.etaSec, startedAt: r.startedAt }) : null,
      waiting: s.waiting.length,
      next: s.waiting.slice(0, 4).map(function (j) { return Object.assign(b(j), { startsInSec: j.startsInSec }); }),
      recent: s.recent.slice(0, 8).map(function (j) { return Object.assign(b(j), { v: v(j), doneAt: j.doneAt }); }),
    };
  }

  function busyPage() {
    var c = document.documentElement.className + " " + (document.body ? document.body.className : "");
    if (NXTV.term && /\bmt-on\b/.test(c)) return false;     // the terminal shows the queue too (scripts/scan_term.js)
    return /\b(mt-on|cab-on|fm-on)\b/.test(c);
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
        if (d && d.enabled) { NXTV.data = d; NXTV.at = Date.now(); NXTV.fails = 0; render(); }
        else NXTV.fails++;
        var idle = NXTV.data ? NXTV.data.idle : true;
        NXTV.timer = setTimeout(poll, NXTV.fails ? Math.min(120000, 20000 * NXTV.fails) : idle ? IDLE_MS : BUSY_MS);
      });
  }

  // Between two looks the bar keeps moving toward the expected end (never past 97%) and the minutes count down.
  function live(d) {
    var r = d && d.running;
    if (!r) return null;
    var dt = (Date.now() - (d.at || NXTV.at)) / 1000;
    var eta = r.etaSec != null ? Math.max(0, r.etaSec - dt) : null;
    var p = r.progress || 0;
    if (r.etaSec > 0) p = Math.min(0.97, p + (1 - p) * Math.min(1, dt / r.etaSec));
    return { p: Math.max(0.03, Math.min(1, p)), eta: eta };
  }

  // ---------------------------------------------------------------- desktop: the TVs
  var tvs = null;
  function setupTVs() {
    if (tvs) return tvs;
    var crt = document.getElementById("crt");
    if (!crt) return null;
    var list = crt.querySelectorAll(".tv");
    if (list.length < 3) return null;
    crt.removeAttribute("aria-hidden");
    Array.prototype.forEach.call(list, function (t, i) { if (i > 2) t.setAttribute("aria-hidden", "true"); });
    tvs = ["now", "wait", "done"].map(function (k, i) {
      var t = list[i];
      var cv = t.querySelector("canvas");
      if (cv) cv.setAttribute("aria-hidden", "true");
      var b = document.createElement("button");
      b.type = "button";
      b.className = "nxtv nxtv-" + k;
      b.setAttribute("data-scanq", "");
      t.appendChild(b);
      return { tv: t, el: b, cv: cv, k: k };
    });
    return tvs;
  }

  function head(txt, cls) { return '<div class="nxtv-h"><i class="nxtv-dot' + (cls ? " " + cls : "") + '"></i><span>' + esc(txt) + "</span></div>"; }

  function tvNow(d) {
    var r = d.running;
    if (!r) {
      var last = d.recent && d.recent[0];
      return head(T("FILA DO SCAN", "SCAN QUEUE"), "idle") + '<div class="nxtv-idle"><b>' + T("PRONTA", "READY") + "</b><small>" +
        T("Cole um token ou carteira no terminal da Mandy", "Paste a token or wallet in Mandy's terminal") + "</small>" +
        (last ? '<small class="nxtv-last">' + T("último: ", "last: ") + esc(label(last)) + " " + verdict(last.v, last.kind)[1] + "</small>" : "") +
        '<span class="nxtv-go">' + T("ABRIR A FILA ›", "OPEN THE QUEUE ›") + "</span></div>";
    }
    var l = live(d);
    return head(T("ANALISANDO AGORA", "ANALYSING NOW"), "run") +
      '<div class="nxtv-cur"><span class="nxtv-k ' + r.kind + '">' + kind(r.kind) + "</span><b>" + esc(label(r)) + "</b>" +
      '<div class="nxtv-bar"><i style="width:' + Math.round(100 * l.p) + '%"></i></div>' +
      '<div class="nxtv-row"><span class="nxtv-pct">' + Math.round(100 * l.p) + '%</span><span class="nxtv-eta">' + esc(mins(l.eta)) + "</span></div>" +
      '<small class="nxtv-st">' + esc(stage(r)) + "</small></div>";
  }
  function tvWait(d) {
    var h = head(T("NA FILA", "WAITING") + " · " + (d.waiting || 0), d.waiting ? "run" : "idle");
    if (!d.waiting) {
      return h + '<div class="nxtv-idle"><b>0</b><small>' + (d.running ? T("A próxima análise começa assim que esta terminar.", "The next analysis starts as soon as this one ends.")
        : T("Ninguém esperando: a sua começa na hora.", "Nobody waiting: yours starts right away.")) + "</small></div>";
    }
    var rows = (d.next || []).map(function (j, i) {
      return '<li><span class="nxtv-pos">#' + (i + 1) + "</span><b>" + esc(label(j)) + '</b><span class="nxtv-k ' + j.kind + '">' + (j.kind === "token" ? "T" : "W") +
        '</span><span class="nxtv-t">' + esc(mins(j.startsInSec)) + "</span></li>";
    }).join("");
    var more = d.waiting > (d.next || []).length ? '<small class="nxtv-more">+' + (d.waiting - d.next.length) + T(" esperando", " more") + "</small>" : "";
    return h + '<ol class="nxtv-list">' + rows + "</ol>" + more;
  }
  function tvDone(d) {
    var h = head(T("RESULTADOS", "LATEST RESULTS"), "");
    var rec = d.recent || [];
    if (!rec.length) return h + '<div class="nxtv-idle"><small>' + T("Ainda nenhum resultado.", "No results yet.") + "</small></div>";
    return h + '<ul class="nxtv-list">' + rec.slice(0, 6).map(function (j) {
      var v = verdict(j.v, j.kind);
      return '<li class="' + v[0] + '" title="' + esc(v[2]) + '"><span class="nxtv-ic">' + v[1] + "</span><b>" + esc(label(j)) + '</b><span class="nxtv-t">' + esc(ago(j.doneAt)) + "</span></li>";
    }).join("") + "</ul>";
  }

  function aria(d) {
    var r = d.running;
    return T("Fila do scan: ", "Scan queue: ") + (r ? T("analisando ", "analysing ") + label(r) : T("pronta", "ready")) + ", " +
      (d.waiting || 0) + T(" na fila. Abrir a fila.", " waiting. Open the queue.");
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
    var r = d.running, txt, cls = "idle";
    if (r) {
      var l = live(d);
      cls = "run";
      txt = '<span class="v">' + T("ANALISANDO ", "ANALYSING ") + "</span><b>" + esc(label(r)) + "</b>";
    } else if (d.recent && d.recent[0]) {
      var j = d.recent[0], v = verdict(j.v, j.kind);
      txt = T("ÚLTIMO ", "LAST ") + "<b>" + esc(label(j)) + '</b> <span class="' + v[0] + '">' + v[1] + " " + esc(v[2]) + "</span>";
    } else txt = T("PRONTA · COLE UM CA NO TERMINAL", "READY · PASTE A CA IN THE TERMINAL");
    var p = r ? live(d).p : 0;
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
    if (!MQ.matches) {
      var t = setupTVs();
      if (t) {
        var f = { now: tvNow, wait: tvWait, done: tvDone };
        t.forEach(function (x) {
          var html = f[x.k](d);
          if (x.el._h !== html) { x.el.innerHTML = html; x.el._h = html; }
          x.el.setAttribute("aria-label", a);
          x.tv.classList.add("nxtv-tv", "nxtv-" + x.k + "-tv");
          if (x.k === "wait" && x.cv) x.cv.style.display = "none";   // the old fake stats ("NET_SYNC… DEMO") stop being drawn
        });
      }
    }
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
    if (tvs) tvs.forEach(function (x) { x.el.innerHTML = ""; x.el._h = ""; x.tv.classList.remove("nxtv-tv"); if (x.cv) x.cv.style.display = ""; });
    if (strip) { strip.innerHTML = ""; strip._h = ""; }
    if (NXTV.term) NXTV.term(null);                 // the queue was switched off: the panel in the terminal goes too
  }

  // Once a second: the running bar and minutes move, the language follows the site, the "x min" of the results age.
  var n = 0;
  setInterval(function () {
    if (!NXTV.data || document.hidden || busyPage()) return;
    n++;
    var lang = pt() ? "pt" : "en";
    if (NXTV.data.running || lang !== NXTV.lang || n % 30 === 0) render();
  }, 1000);
  if (MQ.addEventListener) MQ.addEventListener("change", function () { if (NXTV.data) render(); });
  document.addEventListener("visibilitychange", function () { if (!document.hidden && Date.now() - NXTV.at > BUSY_MS) poll(); });

  function start() { setTimeout(poll, 1500); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
  NXTV.poll = poll;
  // right after this visitor sends a token or a wallet: a look that skips the CDN copy (another URL), so it shows at once
  NXTV.fresh = function (id) { NXTV.bust = String(id || Date.now()); NXTV.bustAt = Date.now(); setTimeout(poll, 800); };
  NXTV.dbg = function () { return { on: NXTV.on, at: NXTV.at, fails: NXTV.fails, data: NXTV.data, tvs: !!tvs, strip: !!(strip && strip.isConnected) }; };
})();
