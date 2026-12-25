/* NEXORA · the card of a scan (25/12/2026, the owner said ok to "um cartão com o nome do token, o resultado e o motivo, com botão para
   postar no X e o link do site"). Drawn in a canvas in the browser from the finished analysis of a token: nothing is sent anywhere.
   It says only what the analysis found (NXSC.verdict and NXSC.why of scan_queue.js). An analysis that could not be checked has no
   card. Prefix nxcd / NXCD. */
(function () {
  "use strict";
  var W = 1200, H = 675, done = {};
  var pt = function () { return !!(window.NXI && NXI.lang === "pt"); };
  var T = function (p, e) { return pt() ? p : e; };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var LINK = "https://nexorapons.app/scan";
  var COL = { no: "#ff5a6e", watch: "#ffbe6e", ok: "#4fd99a" }, POSE = { no: 11, watch: 8, ok: 12 };
  // the heaviest reason first: what a buyer has to know before anything else
  var HEAVY = ["HONEYPOT", "CANNOT_SELL_ALL", "CANNOT_BUY", "LINKED_TO_RUG", "DEV_REMOVED_LIQUIDITY", "DEV_SOLD", "DEV_SIDE_WALLET_SOLD", "DEV_SIBLING_SOLD", "DEV_CONTROLS_LIQUIDITY", "POOL_MONEY_LOW",
    "TRANSFER_PAUSABLE", "BLACKLIST", "MINTABLE_BY_OWNER", "OWNER_CAN_CHANGE_BALANCE", "CREATOR_MADE_HONEYPOTS"];

  // only from the full result (the lists carry a short one, without the checks)
  function able(j) { return !!(j && j.kind === "token" && j.status === "done" && j.result && j.result.checks && !j.result.unchecked && !(j.result.passed !== true && !window.NXSC.why(j.result).length)); }
  function name(j) { return j.symbol ? "$" + String(j.symbol).replace(/^\$/, "").slice(0, 24) : j.address.slice(0, 6) + "…" + j.address.slice(-4); }
  function lines(j) {
    var r = j.result;
    if (!r.passed) {
      return NXSC.why(r).sort(function (a, b) { var x = HEAVY.indexOf(a[0]), y = HEAVY.indexOf(b[0]); return (x < 0 ? 99 : x) - (y < 0 ? 99 : y); }).map(function (x) { return x[1]; });
    }
    var out = [];
    if (r.dev && r.dev.status === "CLEAN") out.push(T("O dev nunca vendeu.", "The dev never sold."));
    if (r.deep) out.push(r.deep.linked ? T("Das " + r.deep.linked + " carteiras ligadas ao dev, nenhuma vendeu.", "Of the " + r.deep.linked + " wallets linked to the dev, none sold.") : T("Nenhuma carteira ligada ao dev foi achada.", "No wallet linked to the dev was found."));
    out.push(T("Passar no filtro não é sinal de compra.", "Passing the filter is not a buy signal."));
    return out;
  }
  function checks(j) {       // [name, ok | no | skip]
    var c = (j.result && j.result.checks) || {}, st = function (a) { return !Array.isArray(a) ? "skip" : !a.length ? "ok" : a.every(NXSC.unread) ? "skip" : "no"; };
    return [[T("MERCADO", "MARKET"), st(c.market)], [T("CONTRATO", "CONTRACT"), st(c.contract)], [T("NEGOCIAÇÃO", "TRADING"), st(c.trades)], ["DEV", st(c.dev)], [T("LATERAIS", "SIDE WALLETS"), j.result.deep ? st(c.deep) : "skip"]];
  }
  function post(j) {
    var free = self.nxPrFree && nxPrFree() || (self.NXPRC && NXPRC.promo && Date.now() < NXPRC.promo.until);
    var v = NXSC.verdict("token", j.result)[1].split(" · ")[0], L = lines(j), why = j.result.passed ? L[0] + (L.length > 1 ? " " + L[L.length - 1] : "") : L[0];
    return T("Passei " + name(j) + " no scan da @nexora_Pons: " + v + ".\n\n" + why + "\n\n" + (free ? "Analise o seu token de graça até 3 de janeiro:" : "Analise o seu token:"),
      "I ran " + name(j) + " through the @nexora_Pons scan: " + v + ".\n\n" + why + "\n\n" + (free ? "Scan your token for free until January 3:" : "Scan your token:"));
  }

  var img = function (src) { return new Promise(function (ok, no) { var m = new Image(); m.onload = function () { ok(m); }; m.onerror = no; m.src = src; }); };
  function wrap(g, s, w) {
    var L = [], l = "";
    s.split(/\s+/).forEach(function (x) { var n = l ? l + " " + x : x; if (l && g.measureText(n).width > w) { L.push(l); l = x; } else l = n; });
    if (l) L.push(l);
    return L;
  }
  function draw(j) {
    var key = [j.id, T("p", "e"), NXSC.verdict("token", j.result)[1]].join("|");
    if (done[key]) return done[key];
    var css = NXSC.verdict("token", j.result)[0], col = COL[css] || "#8fa3ff";
    var A = function (s, w) { return (w || 500) + " " + s + "px 'Barlow Condensed', 'Arial Narrow', sans-serif"; }, B = function (s, w) { return (w || 400) + " " + s + "px 'IBM Plex Mono', Menlo, monospace"; };
    var bust = self.NXPRC && NXPRC.B && NXPRC.B.webp[POSE[css]];
    return done[key] = Promise.all([bust ? img(bust).catch(function () { return null; }) : null, document.fonts.load(A(60)), document.fonts.load(B(20))]).then(function (x) {
      var cv = document.createElement("canvas"), g = cv.getContext("2d"), m = x[0], q, i;
      cv.width = W; cv.height = H;
      g.fillStyle = "#050818"; g.fillRect(0, 0, W, H);
      q = g.createRadialGradient(930, 250, 20, 930, 300, 620); q.addColorStop(0, "rgba(62,92,255,.55)"); q.addColorStop(.5, "rgba(30,44,140,.25)"); q.addColorStop(1, "rgba(5,8,24,0)");
      g.fillStyle = q; g.fillRect(0, 0, W, H);
      g.strokeStyle = "rgba(143,163,255,.07)"; g.lineWidth = 1;
      for (i = 0; i < W; i += 48) { g.beginPath(); g.moveTo(i + .5, 0); g.lineTo(i + .5, H); g.stroke(); }
      for (i = 0; i < H; i += 48) { g.beginPath(); g.moveTo(0, i + .5); g.lineTo(W, i + .5); g.stroke(); }
      if (m) {
        // Mandy on the right, going into the dark at the bottom; her pointing hand reaches the text column
        var s = document.createElement("canvas"), k = s.getContext("2d"), mw = css === "no" ? 1010 : 1060, mh = mw * m.naturalHeight / m.naturalWidth;
        s.width = W; s.height = H;
        k.drawImage(m, (css === "no" ? 985 : 975) - mw * (css === "no" ? .5 : .5), 60, mw, mh);
        k.globalCompositeOperation = "destination-in";
        q = k.createLinearGradient(0, 400, 0, 590); q.addColorStop(0, "#000"); q.addColorStop(1, "rgba(0,0,0,0)");
        k.fillStyle = q; k.fillRect(0, 0, W, H);
        g.drawImage(s, 0, 0);
      }
      g.fillStyle = col; g.fillRect(0, 0, 10, H);
      g.textBaseline = "alphabetic"; g.textAlign = "left";
      var X = 58, CW = 640, TW = 590;       // TW: the sentences stop before her sleeve
      g.fillStyle = "#f2f5ff"; g.font = A(34, 500); if ("letterSpacing" in g) g.letterSpacing = "9px"; g.fillText("NEXORA SCAN", X, 74); if ("letterSpacing" in g) g.letterSpacing = "0px";
      g.fillStyle = "#93a1cc"; g.font = B(17);
      g.fillText("Robinhood Chain · " + j.address.slice(0, 8) + "…" + j.address.slice(-6) + " · " + new Date(j.doneAt).toISOString().slice(0, 16).replace("T", " ") + " UTC", X, 106);
      // the token, as big as it fits
      var n = name(j), f = 128;
      do { f -= 4; g.font = A(f, 500); } while (f > 44 && g.measureText(n).width > CW);
      g.fillStyle = "#fff"; g.fillText(n, X - 3, 128 + f * .86);
      var y = 128 + f * .86 + 34;
      // the verdict
      var v = NXSC.verdict("token", j.result)[1]; g.font = A(38, 600); f = 38;
      while (f > 24 && g.measureText(v).width > CW - 44) { f -= 2; g.font = A(f, 600); }
      var vw = g.measureText(v).width + 44;
      g.fillStyle = col; g.fillRect(X, y, vw, 58); g.fillStyle = "#0a0d1c"; g.textBaseline = "middle"; g.fillText(v, X + 22, y + 31); g.textBaseline = "alphabetic";
      y += 58 + 42;
      // why, in full sentences: what fits above the checks
      var L = lines(j), end = 520, shown = 0;
      g.font = B(24);
      L.some(function (t) {
        var w = wrap(g, t, TW).slice(0, 4);
        if (shown && y + (w.length - 1) * 33 > end) return true;
        g.fillStyle = col; g.fillRect(X, y - 13, 9, 9);
        g.fillStyle = shown ? "#c4cfef" : "#fff";
        w.forEach(function (l, a) { g.fillText(l, X + 28, y + a * 33); });
        y += w.length * 33 + 12; shown++;
        return shown >= 3;
      });
      if (L.length > shown && y < end + 14) { g.fillStyle = "#93a1cc"; g.font = B(18); g.fillText(T("e mais " + (L.length - shown), "and " + (L.length - shown) + " more"), X + 28, y); }
      // the five checks
      var C = checks(j), cw = 1084 / 5;
      C.forEach(function (c, a) {
        var cx = X + a * cw, cc = c[1] === "ok" ? "#4fd99a" : c[1] === "no" ? "#ff5a6e" : "#5b678f";
        g.fillStyle = "rgba(8,12,34,.88)"; g.fillRect(cx, 556, cw - 10, 46); g.fillStyle = cc; g.fillRect(cx, 556, cw - 10, 3);
        g.font = B(20, 500); g.fillText(c[1] === "ok" ? "✓" : c[1] === "no" ? "✕" : "–", cx + 13, 586);
        g.fillStyle = c[1] === "skip" ? "#7f8bb2" : "#e8eeff"; g.font = A(22, 500); g.fillText(c[0], cx + 40, 587);
      });
      g.fillStyle = "#ffd6a6"; g.font = B(20, 500); g.fillText("nexorapons.app/scan", X, 644);
      g.fillStyle = "#93a1cc"; g.font = B(15); g.textAlign = "right"; g.fillText(T("Análise automática da blockchain. Não é recomendação de investimento.", "Automatic on-chain check. Not financial advice."), W - 58, 643); g.textAlign = "left";
      var blob = function (t) { return new Promise(function (ok, no) { cv.toBlob(function (b) { b ? ok(b) : no(new Error("card")); }, t, .92); }); };
      return Promise.all([blob("image/png"), blob("image/jpeg")]).then(function (b) {
        return { png: b[0], jpg: b[1], url: URL.createObjectURL(b[1]), name: "nexora-scan-" + (j.symbol || j.address.slice(0, 8)).replace(/[^\w-]+/g, "").slice(0, 24) + ".jpg" };
      });
    }).catch(function (e) { delete done[key]; throw e; });
  }

  var NXCD = window.NXCD = { draw: draw, post: post, lines: lines, able: able };
  var phone = function (c) {
    try { var f = new File([c.jpg], c.name, { type: "image/jpeg" }); return navigator.canShare && navigator.canShare({ files: [f] }) && matchMedia("(pointer:coarse)").matches ? f : null; } catch (e) { return null; }
  };
  NXCD.box = function (j) {
    if (!able(j)) return "";
    return '<section class="nxcd" data-cd="' + esc(j.id) + '"><div class="nxcd-im"><span>' + T("Montando o cartão…", "Drawing the card…") + '</span></div><div class="nxcd-bt"><button type="button" class="go" data-cda="x">' + T("POSTAR NO X ›", "POST ON X ›") +
      '</button><button type="button" data-cda="save">' + T("SALVAR A IMAGEM", "SAVE THE IMAGE") + "</button></div></section>";
  };
  // the screen of the result was drawn: put the card in it
  NXCD.fill = function (root, j) {
    var s = root.querySelector(".nxcd"), b = s && s.querySelector(".nxcd-im");
    if (!s || !able(j)) return;
    s._j = j;
    draw(j).then(function (c) {
      if (!b.isConnected) return;
      s._c = c;
      b.innerHTML = '<img alt="' + esc(name(j) + ": " + NXSC.verdict("token", j.result)[1] + ". " + lines(j)[0]) + '" src="' + c.url + '" width="' + W + '" height="' + H + '">';
      if (phone(c)) s.querySelector('[data-cda="save"]').textContent = T("COMPARTILHAR", "SHARE");
    }, function () { b.remove(); });
  };
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-cda]"), s = b && b.closest(".nxcd"), j = s && s._j, c = s && s._c;
    if (!j) return;
    if (b.getAttribute("data-cda") === "save") {
      if (!c) return;
      var f = phone(c);
      if (f) return void navigator.share({ files: [f], text: post(j) + " " + LINK }).catch(function () {});
      var a = document.createElement("a"); a.href = c.url; a.download = c.name; a.click();
      return;
    }
    // X does not take an image by link: on a computer the card goes to the clipboard, ready to paste in the post
    var go = "https://x.com/intent/post?text=" + encodeURIComponent(post(j)) + "&url=" + encodeURIComponent(LINK);
    var copy = c && matchMedia("(pointer:fine)").matches && typeof ClipboardItem !== "undefined" && navigator.clipboard && navigator.clipboard.write
      ? navigator.clipboard.write([new ClipboardItem({ "image/png": c.png })]).then(function () { return true; }, function () { return false; }) : Promise.resolve(false);
    copy.then(function (ok) {
      window.open(go, "_blank", "noopener");
      if (ok && typeof nxToast === "function") nxToast(T("CARTÃO COPIADO · COLE NO POST (CTRL+V)", "CARD COPIED · PASTE IT IN THE POST (CTRL+V)"));
    });
  });
})();
