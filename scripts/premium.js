/* NEXORA PREMIUM (21/12/2026, pedido do dono): some features need at least C.min $NEXORA in the connected wallet.
   - typing in Mandy's terminal and in Mandy's box on the page (the ready-made questions stay free);
   - the DEV WALLET map outside the first C.free tokens of the live radar list (and the real cases);
   - putting a token or a wallet in the SCAN QUEUE (also checked by /api/scan on the server).
   The wallet comes from RainbowKit (wallet-rainbow/entry.jsx: window.nxWallet + the "nx-wallet" event); the balance is read
   with eth_call balanceOf on the Robinhood Chain RPC. No payment, no signature, no transaction (the owner removed the
   signature on 16/12/2026: "rápido e prático"). Blocked → Mandy's premium screen (#nxpr), which reruns the action once unlocked.
   FREE SCANS (25/12/2026, the owner: "pessoas com a wallet recém conectada têm direito a scan grátis até o dia 3 de janeiro"):
   until C.promo.until, any connected wallet sends C.promo.max tokens to the queue without the minimum. The server counts
   (api/_premium.cjs); here only the texts, the counter (S.free) and the way in. After the date all of it goes away by itself.
   Runs inside the site's main block (inserted before function P), so it can use Ht, Oe, we, xe, n() and i() at call time.
   Config self.NXPRC (scripts/premium.py): token, sym, dec, min, free, rpc, buy, dex, B (bust poses), L (lines), U (texts).
   Prefix nxpr / NXPR. Tests: nxPrDbg(). */
;(function () {
  "use strict";
  var C = self.NXPRC;
  if (!C) return;
  var LS = "nx_prem", DAY = 864e5;
  var S = self.NXPR = { addr: null, raw: null, bal: null, ok: false, st: "none", at: 0, open: false, why: null, info: null, retry: null,
    seq: 0, offTo: 0, opener: null, goSeq: 0, quiet: false, wm: false, wasOk: false, sp: null, raf: 0, vg: null, pose: -1, buf: new Map(),
    mute: (function () { try { return localStorage.getItem("nx_prv") === "1"; } catch (e) { return false; } })() };
  var HAS_BIG = typeof BigInt === "function";
  var MIN = HAS_BIG ? BigInt(C.min) * BigInt(10) ** BigInt(C.dec) : C.min * Math.pow(10, C.dec);
  var pt = function () { return !!(self.NXI && NXI.lang === "pt"); };
  var lang = function () { return pt() ? "pt" : "en"; };
  var esc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  };
  var fmt = function (v) {
    if (v == null || !isFinite(v)) return "—";
    return new Intl.NumberFormat(pt() ? "pt-BR" : "en-US", { maximumFractionDigits: v >= 1000 || v === 0 ? 0 : 2 }).format(v);
  };
  var short = function (a) { return a ? a.slice(0, 6) + "…" + a.slice(-4) : ""; };
  var U = function (k, v) {
    var s = (C.U[lang()] || C.U.en)[k] || "";
    return s.replace(/\{(\w+)\}/g, function (_, x) {
      if (v && v[x] != null) return v[x];
      return x === "min" ? fmt(C.min) : x === "sym" ? C.sym : x === "free" ? String(C.free) : "";
    });
  };
  var sfx = function (k) { try { i(k); } catch (e) {} };

  // ------------------------------------------------------------- the free scans of the promotion
  function promo() { return C.promo && Date.now() < C.promo.until ? C.promo : null; }
  function left() { var p = promo(); return !p || S.ok ? 0 : S.free && S.free.a === S.addr ? S.free.left : p.max; }   // not read yet = all of them
  function setFree(f) { if (f && S.addr && isFinite(f.left)) { S.free = { a: S.addr, left: f.left }; paint(); window.dispatchEvent(new Event("nx-free")); } }
  function readFree(a) {
    var opt = { cache: "no-store" };
    if (self.AbortSignal && AbortSignal.timeout) opt.signal = AbortSignal.timeout(4000);
    return fetch("/api/scan?free=" + a, opt).then(function (r) { return r.json(); })
      .then(function (r) { if (r && r.free && a === S.addr) S.free = { a: a, left: r.free.left }; }).catch(function () {});
  }
  // what Mandy says for the reason the screen opened
  function key(why) {
    if (S.ok) return "ok";
    if (why === "queue" && promo()) {
      if (S.no === "free_token_only") return "freew";
      if (S.no === "free_day") return "freed";
      if (!left()) return "used";
      return "free";
    }
    return S.st === "low" ? "low" : why;
  }

  // ------------------------------------------------------------- balance
  function rpcBalance(a) {
    var body = JSON.stringify({ jsonrpc: "2.0", id: 1, method: "eth_call",
      params: [{ to: C.token, data: "0x70a08231000000000000000000000000" + a.slice(2) }, "latest"] });
    var k = 0;
    function next() {
      if (k >= C.rpc.length) return Promise.reject(new Error("rpc"));
      var opt = { method: "POST", headers: { "Content-Type": "application/json" }, body: body, cache: "no-store" };
      if (self.AbortSignal && AbortSignal.timeout) opt.signal = AbortSignal.timeout(8000);
      return fetch(C.rpc[k++], opt).then(function (r) { return r.json(); }).then(function (j) {
        var h = j && j.result;
        if (typeof h !== "string" || !/^0x[0-9a-fA-F]*$/.test(h)) throw new Error("bad");
        if (h === "0x") h = "0x0";
        return HAS_BIG ? BigInt(h) : parseInt(h, 16);
      }).catch(next);
    }
    return next();
  }
  function tokens(raw) {
    if (HAS_BIG && typeof raw === "bigint") return Number(raw / BigInt(10) ** BigInt(Math.max(0, C.dec - 2))) / 100;
    return raw / Math.pow(10, C.dec);
  }
  function load() {
    try {
      var o = JSON.parse(localStorage.getItem(LS) || "null");
      if (o && /^0x[0-9a-f]{40}$/.test(o.a)) return o;
    } catch (e) {}
    return null;
  }
  function save() {
    try {
      if (S.addr) localStorage.setItem(LS, JSON.stringify({ a: S.addr, b: S.bal, t: S.at }));
      else localStorage.removeItem(LS);
    } catch (e) {}
  }
  function check() {
    var a = S.addr;
    if (!a) return;
    var seq = ++S.seq;
    S.st = "check";
    paint();
    rpcBalance(a).then(function (raw) {
      if (seq !== S.seq || a !== S.addr) return;
      var low = raw < MIN;
      return (low && promo() ? readFree(a) : Promise.resolve()).then(function () {
        if (seq !== S.seq || a !== S.addr) return;
        S.raw = raw;
        S.bal = tokens(raw);
        S.at = Date.now();
        S.st = low ? "low" : "ok";
        save();
        setOk(!low);
        window.dispatchEvent(new Event("nx-free"));
      });
    }, function () {
      if (seq !== S.seq) return;
      S.st = "err";               // a failing RPC keeps what was known (a holder is not locked out by a hiccup)
      paint();
    });
  }
  function setAddr(a) {
    if (a === S.addr && Date.now() - S.at < 30000 && S.st !== "err") return;
    if (a !== S.addr) { S.addr = a; S.bal = null; S.raw = null; S.at = 0; S.free = null; S.no = null; setOk(false); }
    check();
  }
  function clearAddr() {
    S.seq++;
    S.addr = null; S.bal = null; S.raw = null; S.at = 0; S.st = "none"; S.free = null; S.no = null;
    save();
    setOk(false);
    window.dispatchEvent(new Event("nx-free"));
  }
  // connected with what the person asked for already allowed: a moment on the screen, then it closes and the action runs
  function pass(text) {
    var r = S.retry, k = ++S.goSeq;
    S.retry = null; stop();
    setTimeout(function () {
      if (k !== S.goSeq || !S.open) return;
      try { typeof nxToast === "function" && nxToast(text); } catch (e) {}
      close();
      setTimeout(r, 80);
    }, 650);
  }
  function setOk(ok) {
    var was = S.ok;
    S.ok = !!ok;
    document.documentElement.classList.toggle("nxpr-on", S.ok);
    document.querySelectorAll("[data-nx-rainbow]").forEach(function (b) { b.toggleAttribute("data-premium", S.ok); });
    lockInputs();
    paint();
    if (S.ok !== was) window.dispatchEvent(new Event("nx-premium"));   // MANDY FILES repaints the seals of its folders
    if (S.open && S.ok && !was) {
      sfx("blip");
      // the person came for something (typing, a dev map, the queue): with the wallet connected and the balance there, it just
      // happens (a moment on PREMIUM UNLOCKED, then the screen closes and the action runs)
      if (S.retry) return pass(U("toast_ok", { bal: fmt(S.bal) }));
      talk("ok");
    }
    // the free scans: the wallet is connected, that is all it takes
    else if (S.open && !S.ok && S.st === "low" && S.why === "queue" && S.retry && !S.no && left() > 0) { sfx("blip"); pass(U("toast_free", { n: left() })); }
    else if (S.open && !S.ok && S.st === "low") talk(key(S.why));
  }

  // ------------------------------------------------------------- the connected wallet (RainbowKit bridge)
  addEventListener("nx-wallet", function (e) {
    var d = e.detail || {};
    clearTimeout(S.offTo);
    if (d.address && /^0x[0-9a-f]{40}$/.test(d.address)) return setAddr(d.address);
    // only "disconnected" means the person left; wagmi says it for a moment before reconnecting, so wait a little
    if (d.status === "disconnected" && S.addr) S.offTo = setTimeout(clearAddr, 1500);
  });
  addEventListener("nx-wallet-modal", function (e) {
    var open = !!(e.detail && e.detail.open), was = S.wm;
    S.wm = open;
    if (!S.open || (!open && !was)) return;   // only a window that opened and then closed counts
    if (open) { if (S.sp) { stop(); S.quiet = true; } return; }
    // closed: with no wallet (or a balance too low) Mandy says why; while the balance is being read, setOk() decides
    if (S.quiet && !S.ok && S.st !== "check") { S.quiet = false; talk(key(S.why), 1); }
    else if (S.quiet && S.st === "check") S.quiet = false;
  });
  self.nxPrConnect = function () {
    sfx("tick");
    if (typeof self.nxWalletConnect === "function") return self.nxWalletConnect();
    var b = document.querySelector("[data-nx-rainbow]");
    b && b.click();
  };

  // ------------------------------------------------------------- locked inputs (terminal and the box on the page)
  var INPUTS = { mtin: "ph_term", min: "ph_box" };
  var phObs = null;
  function lockInputs() {
    Object.keys(INPUTS).forEach(function (id) {
      var el = document.getElementById(id);
      if (!el) return;
      var form = el.form || el.closest("form");
      var mine = "🔒 " + U(INPUTS[id]);
      if (!S.ok) {
        if (el.dataset.nxprPh == null) { el.dataset.nxprPh = el.placeholder; el.dataset.nxprAl = el.getAttribute("aria-label") || ""; }
        el.readOnly = true;
        el.value = "";
        if (el.placeholder !== mine) { el.dataset.nxprMine = mine; el.placeholder = mine; }
        el.setAttribute("aria-label", mine);
        form && form.classList.add("nxpr-lk");
      } else if (el.readOnly && el.dataset.nxprPh != null) {
        el.readOnly = false;
        el.placeholder = el.dataset.nxprPh;
        el.setAttribute("aria-label", el.dataset.nxprAl || "Ask Mandy");
        delete el.dataset.nxprPh;
        delete el.dataset.nxprAl;
        delete el.dataset.nxprMine;
        form && form.classList.remove("nxpr-lk");
      }
    });
    if (!phObs && self.MutationObserver) {
      // the site (and the translation) rewrite the placeholder: keep the newest one for later, show the premium one now
      phObs = new MutationObserver(function (list) {
        list.forEach(function (m) {
          var el = m.target;
          if (S.ok || el.dataset.nxprPh == null || el.placeholder === el.dataset.nxprMine) return;
          el.dataset.nxprPh = el.placeholder;
          el.placeholder = el.dataset.nxprMine;
        });
      });
      Object.keys(INPUTS).forEach(function (id) {
        var el = document.getElementById(id);
        el && phObs.observe(el, { attributes: true, attributeFilter: ["placeholder"] });
      });
      new MutationObserver(function () { lockInputs(); paint(); if (S.open) talk(key(S.why), 1); })
        .observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
    }
  }
  function lockedInput(t) { return !S.ok && t && t.closest && t.closest("#mtin,#min"); }
  function termOpen() { try { return !!Ht.open; } catch (e) { return false; } }
  function overlay() { try { return typeof nxOvl === "function" && nxOvl(); } catch (e) { return false; } }
  function focusLater(el) { return function () { el && el.isConnected && setTimeout(function () { el.focus({ preventScroll: true }); }, 60); }; }

  document.addEventListener("click", function (e) {
    var inp = lockedInput(e.target);
    var mic = !S.ok && e.target.closest && e.target.closest("#mmic,#mtmic");
    if (!inp && !mic) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    var el = inp || document.getElementById(mic.id === "mmic" ? "min" : "mtin");
    gate("type", null, focusLater(el));
  }, true);
  document.addEventListener("submit", function (e) {
    if (S.ok || !e.target || (e.target.id !== "mform" && e.target.id !== "mtf")) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    gate("type", null, focusLater(e.target.querySelector("input")));
  }, true);
  document.addEventListener("paste", function (e) {
    var inp = lockedInput(e.target);
    if (!inp) return;
    e.preventDefault();
    // a token address pasted while the scans are free goes straight to the scan
    var v = ((e.clipboardData && e.clipboardData.getData("text")) || "").trim();
    if (promo() && left() > 0 && /^0x[0-9a-fA-F]{40}$/.test(v)) return NXSC.free(v);
    gate("type", null, focusLater(inp));
  }, true);
  // keys: called first of all (the listener is registered in the <head>, scripts/premium.py)
  self.nxPrKey = function (e) {
    // the RainbowKit window (opened by CONNECT WALLET) sits above this screen: its keys (Tab, Esc) are its own. Escape closes
    // only the wallet window (its own handler is on the document, where the dev map and the terminal would close too)
    var rk = document.querySelector('[data-rk] [role="dialog"]');
    if (rk) {
      var x = e.key === "Escape" && rk.querySelector('button[aria-label="Close"],button[aria-label="Fechar"]');
      if (x) { e.preventDefault(); e.stopImmediatePropagation(); x.click(); }
      return;
    }
    if (S.open) {
      if (e.key === "Escape") { e.preventDefault(); e.stopImmediatePropagation(); return close(); }
      if (e.key === "Tab") {
        var f = Array.prototype.filter.call(document.querySelectorAll("#nxpr button, #nxpr a"), function (x) { return x.getClientRects().length; });
        if (f.length) {
          var k = f.indexOf(document.activeElement);
          if (e.shiftKey && k <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
          else if (!e.shiftKey && (k < 0 || k === f.length - 1)) { e.preventDefault(); f[0].focus(); }
        }
      }
      e.stopImmediatePropagation();          // the terminal and the page shortcuts do not see keys while the screen is open
      return;
    }
    if (S.ok || e.metaKey || e.ctrlKey || e.altKey || overlay()) return;
    var a = document.activeElement, onInp = lockedInput(a);
    var printable = e.key && e.key.length === 1;
    var otherField = a && /INPUT|TEXTAREA|SELECT/.test(a.tagName) && !onInp;
    var termKey = termOpen() && printable && !otherField && !(e.key === " " && a && a.tagName === "BUTTON");
    if ((onInp && (printable || e.key === "Enter" || e.key === "Backspace")) || termKey) {
      e.preventDefault();
      e.stopImmediatePropagation();
      gate("type", null, focusLater(onInp ? a : document.getElementById("mtin")));
    }
  };

  // ------------------------------------------------------------- the premium screen
  // opened from the MANDY FILES office: the detective, in sepia (the site stays blue, the office is a film noir)
  function noir(p) { try { return typeof nxMfSepia === "function" && nxMfSepia(p) || ""; } catch (e) { return ""; } }
  function pic(p) {
    var n = noir(p);
    if (n) return '<picture><img alt="" src="' + esc(n) + '" decoding="async" draggable="false"></picture>';
    return '<picture><source type="image/avif" srcset="' + esc(C.B.avif[p] || "") + '"><img alt="" src="' + esc(C.B.webp[p] || "") + '" decoding="async" draggable="false"></picture>';
  }
  function icon(off) {
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z" fill="currentColor"/>' + (off
      ? '<path d="M16 9l5 6M21 9l-5 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>'
      : '<path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>') + "</svg>";
  }
  var LOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2" fill="currentColor"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5" fill="none" stroke="currentColor" stroke-width="2"/></svg>';
  self.nxPrLock = function () { return LOCK; };
  function el() {
    var o = document.getElementById("nxpr");
    if (o) return o;
    o = document.createElement("div");
    o.id = "nxpr";
    o.className = "nxpr";
    o.hidden = true;
    o.setAttribute("data-noi18n", "");
    o.setAttribute("role", "dialog");
    o.setAttribute("aria-modal", "true");
    o.setAttribute("aria-labelledby", "nxpr-h");
    o.innerHTML = '<div class="nxpr-bg" data-pra="x"></div><div class="nxpr-box">' +
      '<button class="nxpr-x" data-pra="x" type="button">✕</button>' +
      '<div class="nxpr-mandy"><button class="nxpr-av" data-pra="again" type="button"><span class="nxpr-fig">' + pic(12) + '</span></button>' +
      '<div class="nxpr-bub"><small class="nxpr-who"></small><p class="nxpr-tx" aria-live="polite"></p></div>' +
      '<button class="nxpr-vo" data-pra="vo" type="button"></button></div>' +
      '<div class="nxpr-main"></div></div>';
    document.body.appendChild(o);
    o.addEventListener("click", function (e) {
      e.stopPropagation();
      var b = e.target.closest("[data-pra]");
      if (!b) return;
      var a = b.getAttribute("data-pra");
      if (a === "x") close();
      else if (a === "connect") self.nxPrConnect();
      else if (a === "retry") { sfx("tick"); check(); }
      else if (a === "again") talk(key(S.why), 1);
      else if (a === "free") { close(); setTimeout(function () { NXSC.free(); }, 80); }
      else if (a === "vo") voice();
      else if (a === "go") { var r = S.retry; S.retry = null; close(); r && setTimeout(r, 80); }
      else if (a === "copy") {
        try {
          navigator.clipboard.writeText(C.token).then(function () { b.textContent = U("copied"); setTimeout(function () { b.textContent = U("copy"); }, 1400); });
        } catch (x) {}
      }
    });
    return o;
  }
  function paint() {
    var o = document.getElementById("nxpr");
    if (!o || !S.open) return;
    var main = o.querySelector(".nxpr-main");
    o.classList.toggle("ok", S.ok);
    o.querySelector(".nxpr-x").setAttribute("aria-label", U("close"));
    o.querySelector(".nxpr-who").textContent = U("who") + " · " + U("role");
    o.querySelector(".nxpr-av").setAttribute("aria-label", U("again"));
    var vo = o.querySelector(".nxpr-vo");
    vo.innerHTML = icon(S.mute);
    vo.classList.toggle("off", S.mute);
    vo.setAttribute("aria-pressed", String(S.mute));
    vo.setAttribute("aria-label", U(S.mute ? "voff" : "von"));
    var a = S.addr ? short(S.addr) : "";
    var pct = S.bal != null ? Math.max(0, Math.min(100, 100 * S.bal / C.min)) : 0;
    var st = S.st === "check" ? '<i class="nxpr-sp"></i>' + esc(U("st_check", { a: a }))
      : S.st === "ok" ? "✓ " + esc(U("st_ok", { a: a, bal: fmt(S.bal) }))
      : S.st === "low" ? esc(U("st_low", { a: a, bal: fmt(S.bal), miss: fmt(Math.max(0, C.min - S.bal)) }))
      : S.st === "err" ? esc(U("st_err")) : esc(U("st_none"));
    var perk = function (k, txt) { return '<li class="' + (S.why === k ? "hl" : "") + '"><b>✓</b><span>' + esc(txt) + "</span></li>"; };
    var head = '<h2 id="nxpr-h" class="nxpr-h"><span class="nxpr-gem" aria-hidden="true">' + LOCK + "</span>" + esc(S.ok ? U("unlocked") : S.why === "queue" && promo() && left() > 0 && !S.no ? U("fr_h") : U("title")) + "</h2>";
    var need = '<div class="nxpr-need"><b>' + esc(fmt(C.min)) + " $" + esc(C.sym) + "</b><span>" + esc(U("need")) + "</span><small>" + esc(U("needS")) + "</small></div>";
    var fr = S.ok ? null : promo(), n = left(), only = fr && S.why === "queue" && n > 0 && !S.no;
    var free = !fr ? "" : '<div class="nxpr-fr' + (n > 0 ? "" : " end") + '"><b>' + esc(n > 0 ? U(S.addr ? "fr_left" : "fr_t", { n: n }) : U("fr_end", { n: fr.max })) + "</b><span>" + esc(n > 0 ? U(S.addr ? "fr_go" : "fr_s") : U("fr_ends")) + "</span>" +
      (n > 0 && (S.why !== "queue" || S.no) ? '<button class="nxpr-b" data-pra="free" type="button">' + esc(U("fr_b")) + "</button>" : "") + "</div>";
    var perks = '<div class="nxpr-pk"><small>' + esc(U("perks")) + "</small><ul>" + perk("type", U("p_type")) + perk("dev", U("p_dev")) + perk("queue", U("p_queue")) + (typeof nxMfOpen === "function" ? perk("files", U("p_files")) : "") + "</ul></div>";
    var status = '<div class="nxpr-st ' + S.st + '" aria-live="polite"><p>' + st + "</p>" +
      (S.bal != null ? '<div class="nxpr-bar"><i style="width:' + pct.toFixed(1) + '%"></i></div>' : "") + "</div>";
    var over = fr && S.addr && !n;          // the free scans are used: from here on the way is to hold the minimum
    var buy = '<a class="nxpr-b ' + (over ? "main" : "buy") + '" href="' + esc(C.buy) + '" target="_blank" rel="noopener noreferrer">' + esc(U("buy")) + "</a>";
    var acts = S.ok
      ? '<button class="nxpr-b go" data-pra="go" type="button">' + esc(U("go")) + "</button>"
      : (over ? buy : "") + '<button class="nxpr-b' + (over ? "" : " main") + '" data-pra="connect" type="button">' + esc(S.addr ? U("change") : U("connect")) + "</button>" +
        (S.addr && S.st !== "check" ? '<button class="nxpr-b" data-pra="retry" type="button">' + esc(U("retry")) + "</button>" : "") + (over ? "" : buy) +
        '<button class="nxpr-b ghost" data-pra="x" type="button">' + esc(U("later")) + "</button>";
    var ca = '<div class="nxpr-ca"><span>CA</span><code>' + esc(short(C.token)) + '</code><button type="button" data-pra="copy">' + esc(U("copy")) + "</button>" +
      '<a href="' + esc(C.dex) + '" target="_blank" rel="noopener noreferrer">DEX SCREENER ↗</a></div>';
    var keep = document.activeElement && o.contains(document.activeElement) ? document.activeElement.getAttribute("data-pra") : null;
    main.innerHTML = head + free + (S.ok ? status : only ? status : need + perks + status) + '<div class="nxpr-acts">' + acts + "</div>" + ca;
    if (keep) { var k = main.querySelector('[data-pra="' + keep + '"]') || main.querySelector(".nxpr-b"); k && k.focus({ preventScroll: true }); }
  }
  function show(why, info, retry, quiet) {
    var o = el();
    if (!S.open) S.opener = document.activeElement;
    S.open = true;
    S.why = why;
    S.info = info || null;
    S.retry = retry || null;
    S.goSeq++;
    var dark = !!noir(4);
    if (o.classList.contains("noir") !== dark) { o.classList.toggle("noir", dark); S.pose = null; o.querySelector(".nxpr-fig").innerHTML = pic(4); }
    o.hidden = false;
    document.documentElement.classList.add("nxpr-lock");
    paint();
    requestAnimationFrame(function () { o.classList.add("on"); });
    sfx("tick");
    S.quiet = !!quiet;
    if (quiet) write(key(why));               // the wallet window opens on top: the line is there, Mandy talks when it closes
    else talk(key(why));
    if (S.addr && S.st !== "check" && Date.now() - S.at > 30000) check();
    setTimeout(function () { var b = o.querySelector(".nxpr-b"); b && b.focus({ preventScroll: true }); }, 60);
  }
  function close() {
    var o = document.getElementById("nxpr");
    if (!o || !S.open) return;
    S.open = false;
    S.goSeq++;
    S.quiet = false;
    S.no = null;
    stop();
    o.classList.remove("on");
    document.documentElement.classList.remove("nxpr-lock");
    setTimeout(function () { if (!S.open) o.hidden = true; }, 220);
    var back = S.opener;
    S.opener = null;
    if (back && back.isConnected && back.focus) try { back.focus({ preventScroll: true }); } catch (e) {}
  }
  // 21/12/2026 (the owner: "quando eu clicar em uma função premium e não tiver com a wallet conectada, ele me redireciona
  // direto para a página de conectar a wallet"): with no wallet, the wallet window (RainbowKit) opens straight away, on top of
  // Mandy's screen; connected with the balance, what the person asked for just happens (setOk). With a wallet that holds too
  // little, Mandy's screen shows how much is missing.
  function gate(why, info, retry) {
    if (S.addr) return show(why, info, retry);
    show(why, info, retry, 1);
    self.nxPrConnect();
  }
  self.nxPrShow = show;
  self.nxPrClose = close;
  // Gate: true = blocked (the premium screen opened; retry() runs once unlocked).
  self.nxPrGate = function (why, info, retry) {
    if (S.ok) return false;
    if (why === "queue" && S.addr && left() > 0) return false;      // a free scan: the server counts it
    gate(why, info, retry);
    return true;
  };
  self.nxPrOk = function () { return !!S.ok; };
  self.nxPrHolder = function () { return S.addr || null; };
  // the server said the balance is not enough (stale cache in this browser): check again and show the screen
  self.nxPrDenied = function (why, retry, r) {
    S.at = 0;
    if (r && r.reason === "low_balance") C.promo = null;              // the server has no promotion (any more)
    if (r && r.free) setFree(r.free);
    S.no = r && /^free_/.test(r.reason || "") ? r.reason : null;
    setOk(false);
    gate(why, null, S.no ? null : retry);
  };
  // the free scans, for the scan screen and the strip of the home page: null when there is no promotion (or the visitor is premium)
  self.nxPrFree = function () { var p = S.ok ? null : promo(); return p ? { left: left(), max: p.max, until: p.until, on: !!S.addr } : null; };
  self.nxPrFreeSet = setFree;
  // the strip on top of the radar list (home page), only while the scans are free
  self.nxPrStrip = function () {
    var f = self.nxPrFree();
    if (!f || (f.on && !f.left)) return "";
    return '<button class="nxpr-strip" data-nxfree type="button" aria-haspopup="dialog" data-noi18n><b>' + esc(U("fr_h")) + "</b><span>" + esc(U(f.on ? "strip_on" : "strip", { n: f.left })) + "</span><em>" + esc(U("fr_b")) + "</em></button>";
  };
  addEventListener("nx-free", function () {
    var h = self.nxPrStrip();
    document.querySelectorAll(".nxpr-strip").forEach(function (b) { h ? b.outerHTML !== h && (b.outerHTML = h) : b.remove(); });
  });
  document.addEventListener("click", function (e) {
    if (e.target.closest && e.target.closest("[data-nxfree]")) { e.preventDefault(); sfx("tick"); self.NXSC && NXSC.free(); }
  });

  // ------------------------------------------------------------- Mandy talks (recorded voice when it exists; text only otherwise)
  function voice() {
    S.mute = !S.mute;
    try { localStorage.setItem("nx_prv", S.mute ? "1" : "0"); } catch (e) {}
    sfx("tick");
    if (S.mute && S.sp && S.sp.src) { try { S.sp.src.stop(); } catch (e) {} }
    paint();
  }
  function voiceOn() { try { return !S.mute && Oe.voice !== false; } catch (e) { return !S.mute; } }
  function duck(on) {
    try { Ht.spk = !!on; } catch (e) {}
    try { xe.run && xe.g && xe.g.gain.setTargetAtTime(on ? .2 : .55, we.ctx.currentTime, .25); } catch (e) {}
  }
  function fig(p) {
    var f = document.querySelector("#nxpr .nxpr-fig");
    if (!f || S.pose === p) return;
    S.pose = p;
    var w = document.createElement("div");
    w.innerHTML = pic(p);
    var pc = w.firstChild, img = pc.querySelector("img");
    f.appendChild(pc);
    var on = function () {
      if (!pc.isConnected) return;
      pc.classList.add("on");
      setTimeout(function () {
        if (pc.isConnected && f.lastElementChild === pc) Array.prototype.forEach.call(f.querySelectorAll("picture"), function (x) { x !== pc && x.remove(); });
      }, 320);
    };
    img.complete && img.naturalWidth ? requestAnimationFrame(on) : (img.onload = on, img.onerror = on);
  }
  function stop() {
    var sp = S.sp;
    S.sp = null;
    cancelAnimationFrame(S.raf);
    if (sp) { clearTimeout(sp.to); try { sp.src && (sp.src.onended = null, sp.src.stop()); } catch (e) {} sp.fin(1); }
  }
  function write(key) {
    var L = C.L[lang()] || C.L.en, item = (L[key] || [])[0], tx = document.querySelector("#nxpr .nxpr-tx");
    if (!item || !tx) return;
    stop();
    S.said = null;
    tx.innerHTML = item[0].split(/\s+/).map(function (w) { return '<span class="v">' + esc(w) + "</span>"; }).join(" ");
    fig(item[2][0][1]);
  }
  function talk(key, again) {
    if (!S.open || !key) return;
    if (!again && S.said === key + lang() && S.sp) return;
    S.said = key + lang();
    var L = C.L[lang()] || C.L.en, item = (L[key] || [])[0];
    if (!item) return;
    stop();
    say(item);
  }
  function say(item) {
    var tx = document.querySelector("#nxpr .nxpr-tx"), row = document.querySelector("#nxpr .nxpr-mandy");
    if (!tx || !row) return;
    var text = item[0], url = item[1], P = item[2], W = text.split(/\s+/), at = [], c = 0;
    tx.innerHTML = W.map(function (w) { return "<span>" + esc(w) + "</span>"; }).join(" ");
    var spans = Array.prototype.slice.call(tx.children);
    W.forEach(function (w) { at.push(c); c += w.length + 1; });
    var sp = S.sp = { dur: Math.max(1.6, text.length / 15), t0: performance.now(), done: 0 };
    var pose = function (f) { var p = P[0][1]; P.forEach(function (x) { if (f >= x[0]) p = x[1]; }); fig(p); };
    var showF = function (f) { var lim = f * c + 1; spans.forEach(function (x, j) { x.classList.toggle("v", at[j] <= lim); }); pose(f); };
    sp.fin = function (cut) {
      if (sp.done) return;
      sp.done = 1;
      if (S.sp === sp) S.sp = null;
      cancelAnimationFrame(S.raf);
      if (sp.talking) duck(0);
      row.classList.remove("talk");
      spans.forEach(function (x) { x.classList.add("v"); });
    };
    var loop = function () {
      if (S.sp !== sp) return;
      var f = Math.min(1, (performance.now() - sp.t0) / 1000 / sp.dur);
      showF(f);
      f < 1 ? S.raf = requestAnimationFrame(loop) : sp.fin(0);
    };
    var silent = function () { if (S.sp !== sp) return; sp.t0 = performance.now(); row.classList.add("talk"); S.raf = requestAnimationFrame(loop); };
    showF(0);
    if (!matchMedia("(prefers-reduced-motion: no-preference)").matches && !url) { sp.fin(0); fig(P[P.length - 1][1]); return; }
    var ctx = null;
    if (url && voiceOn()) { try { if (!we.ctx) n(); ctx = we.ctx; } catch (e) { ctx = null; } }
    if (!ctx) return silent();
    var play = function (buf) {
      if (S.sp !== sp) return;
      if (!S.vg) {
        // voice → limiter → output (as in the dev map and NEXORA FM): with the music on, the voice never clips
        S.vg = ctx.createGain();
        var lim = ctx.createDynamicsCompressor(), pre = ctx.createGain();
        pre.gain.value = .565;
        lim.threshold.value = -9; lim.knee.value = 3; lim.ratio.value = 12; lim.attack.value = .003; lim.release.value = .15;
        S.vg.connect(pre); pre.connect(lim); lim.connect(ctx.destination);
      }
      var src = ctx.createBufferSource();
      src.buffer = buf; src.connect(S.vg); sp.src = src;
      sp.t0 = performance.now(); sp.dur = buf.duration; sp.talking = 1;
      src.onended = function () { sp.fin(0); };
      duck(1);
      row.classList.add("talk");
      src.start();
      cancelAnimationFrame(S.raf);
      S.raf = requestAnimationFrame(loop);
    };
    var get = function () {
      var b = S.buf.get(url);
      if (b) return void play(b);
      fetch(url).then(function (r) { if (!r.ok) throw 0; return r.arrayBuffer(); })
        .then(function (ab) { return new Promise(function (res, rej) { ctx.decodeAudioData(ab, res, rej); }); })
        .then(function (buf) { S.buf.set(url, buf); play(buf); })
        .catch(silent);
    };
    if (ctx.state !== "running") {           // the iPhone pauses the site audio: wake it up before speaking
      var tries = 0;
      try { ctx.resume(); } catch (e) {}
      var wait = function () {
        if (S.sp !== sp) return;
        if (ctx.state === "running") return get();
        if (++tries < 8) return void (sp.to = setTimeout(wait, 150));
        silent();
      };
      return void (sp.to = setTimeout(wait, 120));
    }
    get();
  }

  self.nxPrDbg = function () {
    return { free: self.nxPrFree(), no: S.no, addr: S.addr, bal: S.bal, ok: S.ok, st: S.st, open: S.open, why: S.why, at: S.at,
      locked: Object.keys(INPUTS).map(function (id) { var e = document.getElementById(id); return e ? id + ":" + (e.readOnly ? "ro" : "rw") : id + ":-"; }) };
  };

  // ------------------------------------------------------------- start: the wallet checked last time (re-read now)
  function start() {
    var o = load();
    if (o) {
      S.addr = o.a;
      S.bal = typeof o.b === "number" ? o.b : null;
      S.at = 0;
      // optimistic for a holder seen in the last day (no lock flicker); the RPC answer below decides
      if (S.bal != null && S.bal >= C.min && Date.now() - (o.t || 0) < DAY) { S.st = "ok"; setOk(true); } else setOk(false);
      check();
    } else setOk(false);
    if (self.nxWallet && self.nxWallet.address) setAddr(self.nxWallet.address);
    document.addEventListener("visibilitychange", function () {
      if (!document.hidden && S.addr && Date.now() - S.at > 10 * 60 * 1000) check();
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else setTimeout(start, 0);
})();
