/* NEXORA · FILA DO SCAN dentro do terminal da Mandy (21/12/2026). Pedidos do dono: "A fila de tokens deve estar presente no
   terminal: quando a pessoa manda o token ou wallet e não tiver, ele passa a ser analisado" e "deixe várias falas prontas pra
   quando eu tiver crédito no ElevenLabs: ela falando do token que já está no site e apresentando caminhos, ou falando que o
   token ou wallet não tem no site e entrará na fila de análise".
   - Falas (NXQTC.g, de scripts/scan_lines.py): nxqtSay(grupo) devolve {text, say}. O texto aparece no terminal com os números
     depois; a voz fala só a frase (E.sayAs). Sem gravação dessa frase, fala a frase curta já gravada do mesmo tipo (NXQTC.fb).
     Sorteio "de saquinho" por grupo (nx_qtb no navegador), nunca a mesma em seguida.
   - Cartão ao vivo na resposta da Mandy (nxqtCard): posição, barra, %, tempo, etapa e, no fim, o resultado. Segue o que a
     fila já consulta para as análises da própria pessoa (NXSC.st, /api/scan?id= a cada 6 s com o terminal aberto).
   - Painel FILA DO SCAN no terminal: computador = canto de baixo à direita, embaixo do painel da direita; celular = no meio
     da conversa, depois do painel de status. Dados de /api/scan?tv=1 (o mesmo das TVs, scripts/scan_tvs.js).
   Tocar no cartão ou numa linha abre a tela da fila (NXSC.openQ pelo [data-scanq]). Prefixo nxqt / NXQT. */
(function () {
  "use strict";
  if (window.NXQT) return;
  var C = window.NXQTC || { g: {}, v: {}, fb: {}, fo: {} };
  var NXQT = window.NXQT = { el: null, h: "", n: 0 };
  var pt = function () { return !!(window.NXI && NXI.lang === "pt"); };
  var T = function (p, e) { return pt() ? p : e; };
  var esc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  };
  var short = function (a) { return a ? a.slice(0, 6) + "…" + a.slice(-4) : ""; };
  var label = function (j) { return j.kind === "token" && j.symbol ? "$" + String(j.symbol).replace(/^\$/, "") : short(j.address); };
  var mins = function (sec) {
    if (sec == null || !isFinite(sec)) return "—";
    if (sec < 60) return "<1 min";
    return "~" + Math.round(sec / 60) + " min";
  };
  var ago = function (ms) {
    if (!ms) return "";
    var s = Math.max(0, (Date.now() - ms) / 1000);
    if (s < 90) return T("agora", "now");
    if (s < 3600) return Math.round(s / 60) + " min";
    if (s < 86400) return Math.round(s / 3600) + " h";
    return Math.round(s / 86400) + " d";
  };
  var termOn = function () { return document.documentElement.classList.contains("mt-on"); };

  // ---------------------------------------------------------------- the recorded voices of these lines
  function voices() {
    if (!window.NXI || !NXI.v) return setTimeout(voices, 500);
    Object.keys(C.v || {}).forEach(function (l) {
      var m = NXI.v[l] || (NXI.v[l] = {});
      Object.keys(C.v[l]).forEach(function (k) { m[k] = C.v[l][k]; });
    });
  }
  voices();
  function recorded(text) {
    try { return typeof vk === "function" && typeof nxVoH === "function" && nxVoH(vk(text)); } catch (e) { return false; }
  }

  // ---------------------------------------------------------------- lines: a bag per group, never the same one twice in a row
  function bag() { try { var o = JSON.parse(localStorage.getItem("nx_qtb") || "{}"); return o && typeof o === "object" ? o : {}; } catch (e) { return {}; } }
  function pick(group, has) {
    var L = (C.g[group] || []).map(function (x, i) { return { x: x, i: i }; }).filter(function (o) {
      return !(o.x[2] || []).some(function (n) { return !has[n]; });
    });
    if (!L.length) return null;
    var b = bag(), used = Array.isArray(b[group]) ? b[group] : [];
    var pool = L.filter(function (o) { return used.indexOf(o.i) < 0; });
    if (!pool.length) pool = L.filter(function (o) { return o.i !== used[0]; });
    if (!pool.length) pool = L;
    var o = pool[Math.random() * pool.length | 0];
    used = [o.i].concat(used.filter(function (i) { return i !== o.i; })).slice(0, Math.max(1, L.length - 1));
    b[group] = used;
    try { localStorage.setItem("nx_qtb", JSON.stringify(b)); } catch (e) {}
    return o.x;
  }
  // {text, say}: text in the language of the page; say = what the voice says (the line if it has a recording, otherwise the
  // short recorded line of the same kind; in English, the site translates it with nxT before looking up the recording)
  window.nxqtSay = function (group, has) {
    var x = pick(group, has || {});
    var fb = C.fb[C.fo[group] || "g"] || "";
    if (!x) return { text: "", say: fb };
    var text = pt() ? x[1] : x[0];
    return { text: text, say: recorded(text) ? text : fb };
  };
  // a pasted token or wallet that is already on NEXORA (terminal.js, before the summary)
  window.nxqtSite = function (kind, o) {
    if (kind === "wallet") return nxqtSay("site_w", { debank: !!(o && o.full) });
    var rej = false;
    try { rej = !!((typeof nxV3Rej === "function" && nxV3Rej(o)) || (typeof nxV3LiveFail === "function" && nxV3LiveFail(o))); } catch (e) {}
    var dev = false;
    try { dev = typeof nxDvOk === "function" && nxDvOk(o); } catch (e) {}
    return nxqtSay(rej ? "site_rj" : "site_t", { dev: dev, buy: !!(o && o.full) && !rej });
  };
  // the CARTEIRA DO DEV button under a token on NEXORA (opens over the terminal; premium rules stay in dev_wallet.js)
  window.nxqtDevAct = function (t) {
    try { if (!(typeof nxDvOk === "function" && nxDvOk(t))) return null; } catch (e) { return null; }
    return { html: '<button type="button" class="mt-act-b go nxqt-dv" data-dv="' + esc(t.id) + '" aria-haspopup="dialog">' + T("CARTEIRA DO DEV ›", "DEV WALLET ›") + "</button>" };
  };

  // ---------------------------------------------------------------- the live card of one analysis (in Mandy's answer)
  function stateOf(id) {
    var full = window.NXSC && NXSC.full && NXSC.full[id];
    if (full && full.status === "done") return { job: full, at: Date.now() };
    var s = window.NXSC && NXSC.st && NXSC.st[id];
    var d = window.NXTV && NXTV.data;
    // the shared TV copy may be newer for a running job (up to 5 run at a time, one per side TV)
    var run = d && NXTV.runs ? NXTV.runs(d).filter(function (r) { return r.id === id; })[0] : null;
    if (run && (!s || s.job.status !== "done") && NXTV.at > (s ? s.at : 0)) {
      return { job: Object.assign({}, s ? s.job : {}, run, { status: "running", position: 0 }), at: d.at || NXTV.at };
    }
    if (d && d.recent && (!s || s.job.status !== "done")) {
      var r = d.recent.filter(function (j) { return j.id === id; })[0];
      if (r) return { job: Object.assign({}, s ? s.job : {}, r, { status: "done" }), at: d.at || NXTV.at, v: r.v };
    }
    return s || null;
  }
  var VICON = { no: "✕", ok: "✓", watch: "◐", q: "·", nc: "–" };
  function cardHTML(id) {
    var s = stateOf(id);
    if (!s) return "";
    var j = s.job, dt = (Date.now() - s.at) / 1000, tag = '<span class="nxqt-k ' + j.kind + '">' + (j.kind === "token" ? "TOKEN" : T("CARTEIRA", "WALLET")) + "</span>";
    var name = "<b>" + esc(label(j)) + "</b>";
    if (j.status === "done") {
      var v = j.result && window.NXSC && NXSC.verdict ? NXSC.verdict(j.kind, j.result) : [s.v || "q", { no: T("REPROVADO", "REJECTED"), ok: T("PASSOU NO FILTRO", "PASSED THE FILTER"),
        watch: j.kind === "token" ? T("FORA DO FILTRO", "OUTSIDE THE FILTER") : T("EM OBSERVAÇÃO", "WATCHLIST"), q: T("SEM DADOS", "NO DATA"), nc: T("NÃO CHECADO", "NOT CHECKED") }[s.v || "q"]];
      return '<span class="nxqt-r1">' + tag + name + '<span class="nxqt-st done">' + T("ANÁLISE PRONTA", "ANALYSIS READY") + "</span></span>" +
        '<span class="nxqt-r2 ' + v[0] + '"><i class="nxqt-ic">' + (VICON[v[0]] || "·") + "</i><span class=\"nxqt-v\">" + esc(v[1]) + '</span><span class="nxqt-go">' + T("VER RESULTADO ›", "SEE THE RESULT ›") + "</span></span>";
    }
    if (j.status === "running") {
      var p = j.progress || 0, eta = j.etaSec != null ? Math.max(0, j.etaSec - dt) : null;
      if (j.etaSec > 0) p = Math.min(0.97, p + (1 - p) * Math.min(1, dt / j.etaSec));
      p = Math.max(0.03, p);
      var now = window.NXSC && NXSC.phaseNow ? NXSC.phaseNow(j) : null;
      var st = now && now.ph.st === "run" ? now.ph.name + (now.text ? " · " + now.text : "") : window.NXSC && NXSC.stage ? NXSC.stage(j) : "";
      var er = window.NXSC && NXSC.early ? NXSC.early(j) : null;
      if (er) {
        return '<span class="nxqt-r1">' + tag + name + '<span class="nxqt-st run"><i class="nxqt-dot"></i>' + esc(er[2].toUpperCase()) + "</span></span>" +
          '<span class="nxqt-bar"><i style="width:' + Math.round(100 * p) + '%"></i></span>' +
          '<span class="nxqt-r2 ' + er[0] + '"><i class="nxqt-ic">' + (VICON[er[0]] || "·") + '</i><span class="nxqt-v">' + esc(er[1]) + '</span><span class="nxqt-go">' + T("VER O MOTIVO ›", "SEE WHY ›") + "</span></span>";
      }
      var two = window.NXSC && NXSC.two && NXSC.two(j), m = window.NXSC && NXSC.lastMsg ? NXSC.lastMsg(j) : null;
      return '<span class="nxqt-r1">' + tag + name + '<span class="nxqt-st run' + (two ? " two" : "") + '"><i class="nxqt-dot"></i>' + (two ? T("PASSOU · FASE 2", "PASSED · PHASE 2") : T("ANALISANDO", "ANALYSING")) + "</span></span>" +
        '<span class="nxqt-bar"><i style="width:' + Math.round(100 * p) + '%"></i></span>' +
        '<span class="nxqt-r2"><span class="nxqt-pct">' + Math.round(100 * p) + '%</span><span class="nxqt-stg">' + esc(st) + '</span><span class="nxqt-eta">' + esc(mins(eta)) + "</span></span>" +
        (m ? '<span class="nxqt-msg ' + m[0] + '">' + esc(m[1]) + "</span>" : "");
    }
    var left = j.startsInSec != null ? Math.max(0, j.startsInSec - dt) : null;
    return '<span class="nxqt-r1">' + tag + name + '<span class="nxqt-st wait">' + T("NA FILA", "IN THE QUEUE") + (j.position ? " · #" + j.position : "") + "</span></span>" +
      '<span class="nxqt-bar wait"><i></i></span>' +
      '<span class="nxqt-r2"><span class="nxqt-stg">' + (left != null && left < 5 ? T("começando…", "starting…") : T("começa em ", "starts in ") + esc(mins(left))) +
      '</span><span class="nxqt-eta">' + T("resultado ", "result ") + esc(mins(j.etaSec != null ? Math.max(0, j.etaSec - dt) : null)) + "</span></span>";
  }
  window.nxqtCard = function (job) {
    if (!job || !job.id) return "";
    if (window.NXSC && NXSC.st && !NXSC.st[job.id]) NXSC.st[job.id] = { job: job, at: Date.now() };
    return '<button type="button" class="nxqt-job" data-scanq="' + esc(job.id) + '" data-qt="' + esc(job.id) + '" aria-label="' +
      esc(T("Ver esta análise na fila", "See this analysis in the queue")) + '">' + cardHTML(job.id) + "</button>";
  };
  function cards() {
    var list = document.querySelectorAll(".nxqt-job[data-qt]");
    for (var i = 0; i < list.length; i++) {
      var el = list[i], h = cardHTML(el.getAttribute("data-qt"));
      if (h && el._h !== h) { el.innerHTML = h; el._h = h; }
    }
  }

  // ---------------------------------------------------------------- the queue panel inside the terminal
  function panel() {
    if (NXQT.el && NXQT.el.isConnected) return NXQT.el;
    var mt = document.getElementById("mt"), right = document.getElementById("mtr");
    if (!mt) return null;
    var el = document.createElement("section");
    el.id = "nxqt";
    el.setAttribute("aria-label", "FILA DO SCAN");
    if (right && right.parentNode === mt) right.insertAdjacentElement("afterend", el);
    else mt.appendChild(el);
    NXQT.el = el; NXQT.h = "";
    return el;
  }
  function verdictTV(v, k) {
    var t = { no: k === "wallet" ? T("REPROVADA", "REJECTED") : T("REPROVADO", "REJECTED"), ok: T("PASSOU", "PASSED"),
      watch: k === "token" ? T("FORA DO FILTRO", "OUTSIDE") : T("OBSERVAÇÃO", "WATCH"), q: T("SEM DADOS", "NO DATA"), nc: T("NÃO CHECADO", "NOT CHECKED") }[v] || T("SEM DADOS", "NO DATA");
    return [v === "nc" ? "q" : VICON[v] ? v : "q", VICON[v] || "·", t];
  }
  // the newest message of an analysis (scripts/scan_queue.js), with its phase when the token already passed
  function lineOf(r) {
    var m = window.NXSC && NXSC.lastMsg ? NXSC.lastMsg(r) : null, two = m && NXSC.two && NXSC.two(r);
    return m ? '<span class="nxqt-msg ' + m[0] + '">' + (two ? T("FASE 2 · ", "PHASE 2 · ") : "") + esc(m[1]) + "</span>" : "";
  }
  function panelHTML(d) {
    var mine = function (id) { return !!(window.NXSC && NXSC.mine && NXSC.mine(id)); };
    var you = function (id) { return mine(id) ? '<em class="nxqt-you">' + T("SUA", "YOURS") + "</em>" : ""; };
    var R = NXTV.runs ? NXTV.runs(d) : d.running ? [d.running] : [];
    R = R.slice().sort(function (a, b) { return (a.slot || 0) - (b.slot || 0); });
    var h = '<button type="button" class="nxqt-hd" data-scanq=""><i class="nxqt-dot ' + (R.length ? "run" : "idle") + '"></i><span>' + T("FILA DO SCAN", "SCAN QUEUE") +
      '</span><small>' + (R.length > 1 ? R.length + T(" analisando · ", " scanning · ") : "") + (d.waiting || 0) + T(" na fila", " waiting") + '</small><span class="nxqt-open">' + T("ABRIR ›", "OPEN ›") + "</span></button>";
    // up to 3 of the running analyses (the side TVs show all 5); each one opens its live screen
    R.slice(0, 3).forEach(function (r) {
      var dt = (Date.now() - (d.at || NXTV.at)) / 1000, p = r.progress || 0, eta = r.etaSec != null ? Math.max(0, r.etaSec - dt) : null;
      if (r.etaSec > 0) p = Math.min(0.97, p + (1 - p) * Math.min(1, dt / r.etaSec));
      p = Math.max(0.03, p);
      var now = window.NXSC && NXSC.phaseNow ? NXSC.phaseNow(Object.assign({ status: "running" }, r)) : null;
      var stg = now && now.ph.st === "run" ? now.ph.short + (now.text ? " · " + now.text : "") : window.NXSC && NXSC.stage ? NXSC.stage(Object.assign({ status: "running" }, r)) : "";
      h += '<button type="button" class="nxqt-now' + (mine(r.id) ? " me" : "") + '" data-scanq="' + esc(r.id) + '"><span class="nxqt-r1"><span class="nxqt-k ' + r.kind + '">' +
        (r.kind === "token" ? "T" : "W") + "</span><b>" + esc(label(r)) + "</b>" + you(r.id) + (R.length > 1 && r.slot != null ? '<span class="nxqt-tv">TV ' + (r.slot + 1) + "</span>" : "") +
        '<span class="nxqt-eta">' + esc(mins(eta)) + "</span></span>" +
        '<span class="nxqt-bar"><i style="width:' + Math.round(100 * p) + '%"></i></span><span class="nxqt-r2"><span class="nxqt-pct">' + Math.round(100 * p) + "%</span>" +
        '<span class="nxqt-stg">' + esc(stg) + "</span></span>" + lineOf(r) + "</button>";
    });
    if (R.length > 3) h += '<small class="nxqt-more">+' + (R.length - 3) + T(" analisando agora", " more scanning now") + "</small>";
    if (!R.length) {
      h += '<p class="nxqt-idle"><b>' + T("PRONTA", "READY") + "</b> " + T("Cole um token ou uma carteira aqui embaixo: se não estiver na NEXORA, entra na fila.",
        "Paste a token or a wallet below: if it isn't on NEXORA, it joins the queue.") + "</p>";
    }
    var next = (d.next || []).slice(0, 3);
    if (next.length) {
      h += '<ol class="nxqt-list nxqt-next">' + next.map(function (j, i) {
        return '<li><button type="button" data-scanq="' + esc(j.id) + '"' + (mine(j.id) ? ' class="me"' : "") + '><span class="nxqt-pos">#' + (i + 1) + "</span><b>" + esc(label(j)) + "</b>" + you(j.id) +
          '<span class="nxqt-t">' + esc(mins(j.startsInSec)) + "</span></button></li>";
      }).join("") + "</ol>";
      if (d.waiting > next.length) h += '<small class="nxqt-more">+' + (d.waiting - next.length) + T(" esperando", " more waiting") + "</small>";
    }
    var rec = (d.recent || []).slice(0, next.length || R.length > 1 ? 2 : 4);
    if (rec.length) {
      h += '<div class="nxqt-sub">' + T("RESULTADOS", "RESULTS") + '</div><ul class="nxqt-list nxqt-done">' + rec.map(function (j) {
        var v = verdictTV(j.v, j.kind);
        return '<li class="' + v[0] + '"><button type="button" data-scanq="' + esc(j.id) + '"' + (mine(j.id) ? ' class="me"' : "") + ' title="' + esc(v[2]) + '"><i class="nxqt-ic">' + v[1] +
          "</i><b>" + esc(label(j)) + "</b>" + you(j.id) + '<span class="nxqt-v">' + esc(v[2]) + '</span><span class="nxqt-t">' + esc(ago(j.doneAt)) + "</span></button></li>";
      }).join("") + "</ul>";
    }
    return h;
  }
  function term(d) {
    if (!d) { if (NXQT.el) { NXQT.el.hidden = true; NXQT.el.innerHTML = ""; NXQT.h = ""; } return; }
    if (!termOn()) return;
    var el = panel();
    if (!el) return;
    var h = d ? panelHTML(d) : "";
    if (h !== NXQT.h) { el.innerHTML = h; NXQT.h = h; }
    el.hidden = !h;
  }
  // scripts/scan_tvs.js calls NXTV.term(data) on every drawing, and keeps asking while the terminal is open
  if (window.NXTV) NXTV.term = term;
  else document.addEventListener("DOMContentLoaded", function () { if (window.NXTV) NXTV.term = term; });

  // Once a second while the terminal is open: the bars move, the minutes count down, the language follows the site.
  setInterval(function () {
    if (document.hidden || !termOn()) return;
    NXQT.n++;
    cards();
    if (window.NXTV && NXTV.data) term(NXTV.data);  // same string = no DOM change; the bar and the minutes move between looks
  }, 1000);
  // opening the terminal: draw at once with what is known, and ask for fresh data if it is old
  new MutationObserver(function () {
    if (!termOn()) return;
    if (window.NXTV) {
      if (NXTV.data) term(NXTV.data);
      if (Date.now() - (NXTV.at || 0) > 15000 && NXTV.poll) NXTV.poll();
    }
    cards();
  }).observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });

  NXQT.dbg = function () {
    var b = bag();
    return { panel: !!(NXQT.el && NXQT.el.isConnected), hidden: NXQT.el ? NXQT.el.hidden : null, cards: document.querySelectorAll(".nxqt-job").length,
      groups: Object.keys(C.g).map(function (g) { return g + ":" + C.g[g].length; }), voices: Object.keys(C.v || {}).map(function (l) { return l + ":" + Object.keys(C.v[l]).length; }), bag: b };
  };
})();
