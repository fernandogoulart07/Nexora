/* NEXORA · FILA DO SCAN (Fase AG). Real analysis of a pasted token or wallet (Robinhood Chain), one at a time, in order.
   The terminal of Mandy and the box on the home page call nxScanLookup(query, show, fallback): the address goes to
   /api/scan, Mandy says it is being analysed and where it is in the queue, and "VER NA FILA ›" opens this overlay.
   Without the server queue (no storage) it hands back to the old lookup. Prefix nxsc / NXSC. */
(function () {
  "use strict";
  var API = "/api/scan";
  var ADDR = /^0x[0-9a-fA-F]{40}$/;
  var NXSC = window.NXSC = { open: false, skip: 0, enabled: null, snap: null, full: {}, st: {}, sel: null, timer: 0, watch: 0, opener: null };
  var pt = function () { return !!(window.NXI && NXI.lang === "pt"); };
  var T = function (p, e) { return pt() ? p : e; };
  var esc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  };
  var short = function (a) { return a ? a.slice(0, 6) + "…" + a.slice(-4) : ""; };
  var num = function (v, d) {
    if (v == null || !isFinite(v)) return "—";
    return new Intl.NumberFormat(pt() ? "pt-BR" : "en-US", { maximumFractionDigits: d == null ? 0 : d }).format(v);
  };
  var usd = function (v) {
    if (v == null || !isFinite(v)) return "—";
    var a = Math.abs(v), s = v < 0 ? "−" : "";
    var c = a >= 1e6 ? num(a / 1e6, a >= 1e7 ? 1 : 2) + (pt() ? " mi" : "M") : a >= 1e4 ? num(a / 1e3, 1) + (pt() ? " mil" : "K") : num(a, a < 10 ? 2 : 0);
    return s + "US$ " + c;
  };
  var mins = function (sec) {
    if (sec == null) return "—";
    if (sec < 60) return T("menos de 1 min", "under 1 min");
    var m = Math.round(sec / 60);
    return "~" + m + " min";
  };
  var ago = function (ms) {
    var s = Math.max(0, (Date.now() - ms) / 1000);
    if (s < 60) return T("agora", "just now");
    if (s < 3600) return T("há " + Math.round(s / 60) + " min", Math.round(s / 60) + " min ago");
    if (s < 86400) return T("há " + Math.round(s / 3600) + " h", Math.round(s / 3600) + " h ago");
    return T("há " + Math.round(s / 86400) + " d", Math.round(s / 86400) + " d ago");
  };

  // ------------------------------------------------------------- own jobs (this browser)
  function mine() { try { return JSON.parse(localStorage.getItem("nx_scan") || "[]"); } catch (e) { return []; } }
  function remember(job) {
    var list = mine().filter(function (j) { return j.id !== job.id; });
    list.unshift({ id: job.id, kind: job.kind, address: job.address, at: Date.now(), seen: job.status === "done" ? 1 : 0 });
    try { localStorage.setItem("nx_scan", JSON.stringify(list.slice(0, 12))); } catch (e) {}
  }
  function isMine(id) { return mine().some(function (j) { return j.id === id; }); }
  function markSeen(id) {
    var list = mine();
    list.forEach(function (j) { if (j.id === id) j.seen = 1; });
    try { localStorage.setItem("nx_scan", JSON.stringify(list)); } catch (e) {}
  }

  function api(path, opt) {
    return fetch(API + (path || ""), Object.assign({ cache: "no-store", signal: AbortSignal.timeout(15000) }, opt || {}))
      .then(function (r) { return r.json().catch(function () { return { error: "unavailable" }; }); })
      .catch(function () { return { error: "network" }; });
  }
  function submit(address, kind) {
    return api("", { method: "POST", headers: { "Content-Type": "text/plain;charset=UTF-8" }, body: JSON.stringify({ address: address, kind: kind, holder: self.nxPrHolder ? nxPrHolder() : null }) });
  }

  // ------------------------------------------------------------- labels
  var STAGE = {
    token: {
      meta: ["lendo o contrato", "reading the contract"],
      market: ["lendo o mercado: liquidez, volume e preço", "reading the market: liquidity, volume and price"],
      contract: ["checando o contrato: honeypot, taxas e dono", "checking the contract: honeypot, taxes and owner"],
      trades: ["conferindo quem compra e vende de verdade", "checking who really buys and sells"],
      dev: ["achando o dev e o que ele fez com o token", "finding the dev and what they did with the token"],
      deep: ["seguindo o ETH do dev antes e depois do lançamento", "following the dev's ETH before and after the launch"],
      finish: ["fechando o resultado", "wrapping up the result"],
    },
    wallet: {
      kind: ["conferindo o endereço", "checking the address"],
      window: ["marcando os últimos 30 dias", "marking the last 30 days"],
      discover: ["lendo 30 dias de operações", "reading 30 days of trades"],
      outgoing: ["lendo as vendas", "reading the sales"],
      receipts: ["lendo as transações", "reading the transactions"],
      pools: ["identificando as pools", "identifying the pools"],
      meta: ["lendo os tokens", "reading the tokens"],
      prices: ["preço do ETH hora a hora", "hourly ETH price"],
      market: ["cotando os tokens", "pricing the tokens"],
      finish: ["fechando o resultado", "wrapping up the result"],
    },
  };
  function stageText(j) {
    var st = (STAGE[j.kind] || {})[j.stage];
    var s = st ? T(st[0], st[1]) : j.status === "running" ? T("começando", "starting") : T("na fila", "queued");
    var d = j.detail;
    if (d && j.kind === "token" && d.of && j.stage === "deep") {
      s += d.phase === "backfill" ? " · " + T("completando as carteiras achadas no caminho", "filling in the wallets found on the way")
        : " · " + T("blocos ", "blocks ") + num(d.blocks) + " / " + num(d.of);
    }
    if (d && j.kind === "wallet" && d.days != null && j.stage === "discover") s += " · " + num(d.days, 1) + T(" de 30 dias", " of 30 days");
    return s;
  }
  var REASON = {
    NO_PAIR: ["sem par de negociação na Robinhood", "no trading pair on Robinhood"],
    NO_PRICE: ["sem preço", "no price"], NO_VALUATION: ["sem valor de mercado", "no market value"],
    LIQUIDITY_BELOW_MIN: ["liquidez abaixo do mínimo", "liquidity below the minimum"],
    LIQUIDITY_TO_VALUATION_LOW: ["liquidez pequena para o valor do token", "liquidity too small for the token's value"],
    VALUATION_BELOW_MIN: ["valor de mercado baixo demais", "market value too low"],
    VALUATION_ABOVE_MAX: ["valor de mercado acima do teto da NEXORA", "market value above the NEXORA ceiling"],
    VOLUME_24H_LOW: ["volume de 24h baixo", "low 24h volume"], VOLUME_6H_LOW: ["volume de 6h baixo", "low 6h volume"],
    NO_BUYS_LAST_60_MIN: ["nenhuma compra na última hora", "no buys in the last hour"],
    LOW_ACTIVITY_6H: ["pouca atividade em 6h", "little activity in 6h"], WASH_TRADING: ["robô de volume", "volume bot"],
    PRICE_COLLAPSE: ["queda forte de preço", "sharp price drop"], DRAWDOWN_ABOVE_MAX: ["longe demais do topo", "too far below its high"],
    HONEYPOT_HOLD_OPEN: ["suspeita de honeypot em revisão", "honeypot suspicion under review"],
    GOPLUS_NO_DATA: ["contrato sem verificação de segurança", "contract without a security check"],
    HONEYPOT: ["honeypot", "honeypot"], CANNOT_BUY: ["não dá para comprar", "cannot buy"], CANNOT_SELL_ALL: ["não dá para vender tudo", "cannot sell everything"],
    OWNER_CAN_CHANGE_BALANCE: ["dono pode mudar saldos", "owner can change balances"], HIDDEN_OWNER: ["dono escondido", "hidden owner"],
    CAN_TAKE_BACK_OWNERSHIP: ["dono pode retomar o contrato", "owner can take the contract back"], SELF_DESTRUCT: ["contrato pode se destruir", "contract can self-destruct"],
    TRANSFER_PAUSABLE: ["transferências podem ser pausadas", "transfers can be paused"], BLACKLIST: ["lista negra", "blacklist"], WHITELIST: ["lista branca", "whitelist"],
    TAX_MODIFIABLE: ["taxa ajustável", "adjustable tax"], PERSONAL_TAX_MODIFIABLE: ["taxa por carteira", "per-wallet tax"],
    TRADING_COOLDOWN: ["tempo de espera entre negociações", "trading cooldown"], UPGRADEABLE_PROXY: ["contrato que pode ser trocado", "upgradeable contract"],
    CREATOR_MADE_HONEYPOTS: ["criador já fez honeypots", "creator made honeypots before"],
    BUY_TAX_HIGH: ["taxa de compra alta", "high buy tax"], SELL_TAX_HIGH: ["taxa de venda alta", "high sell tax"], TRANSFER_TAX_HIGH: ["taxa de transferência alta", "high transfer tax"],
    MINTABLE_BY_OWNER: ["dono pode criar mais tokens", "owner can mint more tokens"],
    TRADES_UNAVAILABLE: ["negociações indisponíveis", "trades unavailable"], NO_TRADES_LAST_60_MIN: ["nenhuma negociação na última hora", "no trades in the last hour"],
    FEW_INDEPENDENT_SELLERS: ["poucos vendedores de verdade", "few real sellers"], FEW_TRADERS: ["poucas carteiras negociando", "few wallets trading"],
    DEV_SOLD: ["o dev vendeu", "the dev sold"], DEV_UNKNOWN: ["não deu para achar o dev", "the dev could not be found"],
    DEV_SHARED_DEPLOYER: ["lançado por robô de lançamento (dev desconhecido)", "launched by a launch bot (dev unknown)"],
    DEV_CLUSTER_TOO_WIDE: ["grupo do dev grande demais para checar", "dev group too large to check"],
    DEV_CONTROLS_LIQUIDITY: ["o dev controla a liquidez (pode puxar)", "the dev controls the liquidity (can pull it)"],
    DEV_CHECK_FAILED: ["checagem do dev não terminou", "dev check did not finish"],
    DEV_SIDE_WALLET_SOLD: ["uma carteira abastecida pelo dev vendeu", "a wallet the dev funded sold"],
    DEV_SIBLING_SOLD: ["uma carteira ligada ao financiador do dev vendeu", "a wallet linked to the dev's funder sold"],
    DEEP_TOO_WIDE: ["carteiras ligadas ao dev demais para liberar", "too many wallets linked to the dev to clear"],
    DEEP_INCOMPLETE: ["análise das carteiras do dev incompleta", "dev wallet check incomplete"],
    SCAN_TIMEOUT: ["a análise passou do tempo", "the analysis ran out of time"], SCAN_FAILED: ["a análise falhou", "the analysis failed"],
    SCAN_INCOMPLETE: ["dados insuficientes da rede", "not enough data from the network"],
    CONTRACT: ["é um contrato, não uma carteira", "it is a contract, not a wallet"], BOT_HIGH_FREQUENCY: ["robô (operações demais)", "bot (too many trades)"],
    SHARED_FUNDING_GROUP: ["grupo com o mesmo financiador", "group with the same funder"], SYNCHRONIZED_ENTRIES: ["entradas sincronizadas com outras carteiras", "entries synced with other wallets"],
    NET_LOSS_LOW_WIN_RATE: ["prejuízo com acerto baixo", "net loss with a low hit rate"], HEAVY_LOSSES: ["perdas pesadas", "heavy losses"],
  };
  function reason(code) { var r = REASON[code]; return r ? T(r[0], r[1]) : T("outra checagem", "another check"); }

  // verdict chip: [css, text]
  function verdict(kind, r) {
    if (!r) return ["q", T("NA FILA", "QUEUED")];
    if (kind === "wallet") {
      if (r.verdict === "REJECTED") return ["no", T("REPROVADA", "REJECTED")];
      if (r.status === "WATCHLIST") return ["watch", T("EM OBSERVAÇÃO", "WATCHLIST")];
      return ["q", T("SEM DADOS SUFICIENTES", "NOT ENOUGH DATA")];
    }
    if (r.verdict === "REJECTED") return ["no", T("REPROVADO", "REJECTED")];
    if (r.passed) return ["ok", T("PASSOU NO FILTRO · QUARENTENA", "PASSED THE FILTER · QUARANTINE")];
    return ["watch", T("FORA DO FILTRO", "OUTSIDE THE FILTER")];
  }
  function label(j) {
    if (j.kind === "token") return j.symbol ? "$" + esc(String(j.symbol).replace(/^\$/, "")) : short(j.address);
    return isMine(j.id) ? short(j.address) : short(j.address);
  }
  function kindTag(k) { return '<span class="nxsc-k ' + k + '">' + (k === "token" ? "TOKEN" : T("CARTEIRA", "WALLET")) + "</span>"; }

  // ------------------------------------------------------------- Mandy's replies
  function message(job, asked, reused) {
    var tok = job.kind === "token";
    var pre = "";
    if (self.nxqtSay) {
      // (21/12/2026) a recordable line first (scripts/scan_lines.py), the numbers after it; the voice says only the line
      var g = job.status === "done" ? "done" : reused ? "inq" : tok ? "q_t" : "q_w";
      var q = nxqtSay(g);
      var mis = asked === "token" && !tok ? T("Esse endereço é uma carteira, não um token. ", "That address is a wallet, not a token. ")
        : asked === "wallet" && tok ? T("Esse endereço é um token, não uma carteira. ", "That address is a token, not a wallet. ") : "";
      var det;
      if (job.status === "done" && job.result) det = T("Resultado: ", "Result: ") + verdict(job.kind, job.result)[1] + ".";
      else if (job.status === "running" || !job.position) det = T("Analisando agora · resultado em ", "Analysing now · result in ") + mins(job.etaSec) + ".";
      else det = T("Posição " + job.position + " · começa em " + mins(job.startsInSec) + " · resultado em " + mins(job.etaSec) + ".",
        "Position " + job.position + " · starts in " + mins(job.startsInSec) + " · result in " + mins(job.etaSec) + ".");
      return { text: mis + q.text + " " + det, say: q.say };
    }
    if (asked === "token" && !tok) pre = T("Esse endereço é uma carteira, não um token. ", "That address is a wallet, not a token. ");
    if (asked === "wallet" && tok) pre = T("Esse endereço é um token, não uma carteira. ", "That address is a token, not a wallet. ");
    if (job.status === "done" && job.result) {
      var v = verdict(job.kind, job.result)[1];
      return pre + T((tok ? "Esse token" : "Essa carteira") + " foi " + (tok ? "analisado " : "analisada ") + ago(job.doneAt) + ": " + v + ". O resultado completo está na fila.",
        (tok ? "This token" : "This wallet") + " was analysed " + ago(job.doneAt) + ": " + v + ". The full result is in the queue.");
    }
    var what = tok ? T("O token está sendo analisado.", "The token is being analysed.") : T("A carteira está sendo analisada.", "The wallet is being analysed.");
    var how = tok ? T(" Eu confiro o mercado, o contrato, quem vende de verdade, o dev e as carteiras que ele abasteceu.",
      " I check the market, the contract, who really sells, the dev and the wallets they funded.")
      : T(" Eu leio os últimos 30 dias de operações e calculo a nota NEXORA.", " I read the last 30 days of trades and work out the NEXORA score.");
    if (job.position === 0 || !job.position || !job.startsInSec) {
      return pre + what + T(" Começou agora; o resultado sai em " + mins(job.etaSec) + ".", " It started now; the result comes in " + mins(job.etaSec) + ".") + how;
    }
    var p = job.position;
    return pre + what + T(" Entrou na fila na posição " + p + ". Começa em " + mins(job.startsInSec) + "; o resultado sai em " + mins(job.etaSec) + ".",
      " It is number " + p + " in the queue. It starts in " + mins(job.startsInSec) + "; the result comes in " + mins(job.etaSec) + ".") + how;
  }

  window.nxScanActs = function (n) {
    var job = n && n.job;
    if (!job) return [];
    var A = [{ html: '<button type="button" class="mt-act-b go" data-scanq="' + esc(job.id) + '">' + T("VER NA FILA ›", "SEE THE QUEUE ›") + "</button>" }];
    if (self.nxqtCard) A.unshift({ html: nxqtCard(job) });      // the live card of this analysis, inside the terminal
    if (job.kind === "token") A.push({ href: "https://dexscreener.com/robinhood/" + job.address, l: "DEXSCREENER ↗" });
    else A.push({ href: "https://debank.com/profile/" + job.address, l: "DEBANK ↗" });
    A.push({ href: "https://robinhoodchain.blockscout.com/address/" + job.address, l: "BLOCKSCOUT ↗" });
    return A;
  };

  // query: from nxMandyAssetQuery; show(text, ctx) writes Mandy's answer; fallback() runs the old lookup.
  window.nxScanLookup = function (query, show, fallback) {
    if (NXSC.skip || !query || !ADDR.test(query.reference || "")) return false;
    if (query.chain && query.chain !== "unknown" && query.chain !== "robinhood") return false;
    if (NXSC.enabled === false) return false;
    var asked = query.kind === "token" || query.kind === "wallet" ? query.kind : null;
    var again = function () { window.nxScanLookup(query, show, fallback); };
    var premium = function () {
      show(T("Colocar na fila do scan é premium: precisa de 250 mil $NEXORA na carteira conectada.",
        "Putting it in the scan queue is premium: you need 250,000 $NEXORA in the connected wallet."), { k: "scan", job: null });
    };
    // PREMIUM (21/12/2026): putting a token or a wallet in the queue needs the $NEXORA balance (scripts/premium.js)
    if (self.nxPrGate && nxPrGate("queue", null, again)) { premium(); return true; }
    submit(query.reference.toLowerCase(), asked).then(function (r) {
      if (r && r.error === "premium_required") { premium(); return self.nxPrDenied && nxPrDenied("queue", again); }
      if (!r || r.enabled === false) { NXSC.enabled = false; return fallback(); }
      if (r.error === "network" || r.error === "unavailable" || r.error === "no_activity" || r.error === "bad_address") return fallback();
      NXSC.enabled = true;
      if (r.error === "not_a_token") {
        return show(T("Esse endereço é um contrato da Robinhood Chain, mas não é um token nem uma carteira. Não há o que analisar nele.",
          "That address is a Robinhood Chain contract, but it is neither a token nor a wallet. There is nothing to analyse there."),
          { k: "lookup", results: [] });
      }
      if (r.error === "rate_limited") {
        return show(T("Você já mandou várias análises nesta última hora. Espere um pouco e mande de novo; as que você mandou continuam na fila.",
          "You sent several analyses in the last hour. Wait a little and send it again; the ones you sent are still in the queue."), { k: "scan", job: null });
      }
      if (r.error === "queue_full") {
        return show(T("A fila está cheia agora. Tente de novo em alguns minutos.", "The queue is full right now. Try again in a few minutes."), { k: "scan", job: null });
      }
      if (!r.ok || !r.job) return fallback();
      remember(r.job);
      NXSC.st[r.job.id] = { job: r.job, at: Date.now() };
      watch();
      var msg = message(r.job, asked, r.reused);
      if (typeof msg === "string") msg = { text: msg, say: "" };
      show(msg.text, { k: "scan", job: r.job, sayAs: msg.say });
      if (window.NXTV && NXTV.fresh) NXTV.fresh(r.job.id);
    });
    return true;
  };

  NXSC.verdict = verdict; NXSC.stage = stageText; NXSC.label = label; NXSC.mine = isMine;

  // ------------------------------------------------------------- watching own jobs (toast when done)
  function watch() {
    clearTimeout(NXSC.watch);
    var pending = mine().filter(function (j) { return !j.seen && Date.now() - j.at < 6 * 3600 * 1000; }).slice(0, 3);
    if (!pending.length) return;
    NXSC.watch = setTimeout(function () {
      if (document.hidden) return watch();
      Promise.all(pending.map(function (j) { return api("?id=" + j.id); })).then(function (res) {
        res.forEach(function (r) {
          if (!r || !r.job) return;
          var was = NXSC.st[r.job.id] && NXSC.st[r.job.id].job.status;
          NXSC.st[r.job.id] = { job: r.job, at: Date.now() };     // the live card in the terminal follows this
          // started or finished: the TVs and the terminal panel ask again now, not at their next look
          if (was && was !== r.job.status && window.NXTV && NXTV.fresh) NXTV.fresh(r.job.id + "-" + r.job.status);
          if (r.job.status === "done") {
            NXSC.full[r.job.id] = r.job;
            markSeen(r.job.id);
            toast(r.job);
          }
        });
        watch();
      });
    }, NXSC.open || document.documentElement.classList.contains("mt-on") ? 6000 : 9000);
  }

  function toast(job) {
    // inside Mandy's terminal the live card of this analysis already shows the result (scripts/scan_term.js)
    if (document.documentElement.classList.contains("mt-on") && document.querySelector('.nxqt-job[data-qt="' + String(job.id).replace(/["\\]/g, "") + '"]')) return;
    var el = document.getElementById("nxsc-toast");
    if (!el) {
      el = document.createElement("button");
      el.id = "nxsc-toast";
      el.type = "button";
      el.setAttribute("data-noi18n", "");
      document.body.appendChild(el);
      el.addEventListener("click", function () { el.classList.remove("on"); openQ(el.dataset.id); });
    }
    var v = verdict(job.kind, job.result);
    el.dataset.id = job.id;
    el.className = "on " + v[0];
    el.innerHTML = '<i class="d"></i><span>' + T("ANÁLISE PRONTA", "ANALYSIS READY") + " · <b>" + label(job) + "</b> · " + esc(v[1]) + '</span><em>' + T("VER ›", "SEE ›") + "</em>";
    clearTimeout(el._t);
    el._t = setTimeout(function () { el.classList.remove("on"); }, 14000);
    if (NXSC.open) render();
  }

  // ------------------------------------------------------------- the overlay
  function el() {
    var o = document.getElementById("nxsc");
    if (o) return o;
    o = document.createElement("div");
    o.id = "nxsc";
    o.setAttribute("data-noi18n", "");
    o.setAttribute("role", "dialog");
    o.setAttribute("aria-modal", "true");
    o.setAttribute("aria-labelledby", "nxsc-t");
    o.hidden = true;
    document.body.appendChild(o);
    o.addEventListener("click", function (e) {
      if (e.target === o) return closeQ();
      var b = e.target.closest("[data-a]");
      if (!b) return;
      var a = b.getAttribute("data-a");
      if (a === "x") closeQ();
      else if (a === "back") { NXSC.sel = null; render(); }
      else if (a === "open") { NXSC.focus = null; NXSC.sel = b.getAttribute("data-id"); render(); loadFull(NXSC.sel); }
      else if (a === "copy") { try { navigator.clipboard.writeText(b.getAttribute("data-v")); b.textContent = T("COPIADO", "COPIED"); } catch (x) {} }
    });
    o.addEventListener("submit", function (e) {
      e.preventDefault();
      var inp = o.querySelector(".nxsc-in input"), v = (inp.value || "").trim();
      var msg = o.querySelector(".nxsc-msg");
      if (!ADDR.test(v)) { msg.textContent = T("Cole um endereço 0x… de 42 caracteres (token ou carteira da Robinhood Chain).", "Paste a 42-character 0x… address (a Robinhood Chain token or wallet)."); return; }
      var resend = function () { var f = o.querySelector(".nxsc-in"); if (f) { o.querySelector(".nxsc-in input").value = v; f.requestSubmit ? f.requestSubmit() : f.dispatchEvent(new Event("submit", { cancelable: true })); } };
      var premiumMsg = T("Colocar na fila é premium: conecte uma carteira com 250 mil $NEXORA.", "Putting it in the queue is premium: connect a wallet with 250,000 $NEXORA.");
      if (self.nxPrGate && nxPrGate("queue", null, resend)) { msg.textContent = premiumMsg; return; }
      msg.textContent = T("Mandando para a fila…", "Sending to the queue…");
      submit(v.toLowerCase(), null).then(function (r) {
        if (r && r.error === "premium_required") { msg.textContent = premiumMsg; self.nxPrDenied && nxPrDenied("queue", resend); }
        else if (r && r.ok && r.job) {
          remember(r.job); watch(); inp.value = "";
          var m = message(r.job, null, r.reused);
          msg.textContent = typeof m === "string" ? m : m.text;
          refresh();
        } else if (r && r.enabled === false) msg.textContent = T("A fila do scan ainda não está ligada neste site.", "The scan queue is not switched on for this site yet.");
        else if (r && r.error === "not_a_token") msg.textContent = T("É um contrato, mas não é um token nem uma carteira.", "It is a contract, but neither a token nor a wallet.");
        else if (r && r.error === "no_activity") msg.textContent = T("Esse endereço não tem nenhuma atividade na Robinhood Chain.", "That address has no activity on Robinhood Chain.");
        else if (r && r.error === "rate_limited") msg.textContent = T("Você já mandou várias análises nesta hora. Espere um pouco.", "You sent several analyses this hour. Wait a little.");
        else if (r && r.error === "queue_full") msg.textContent = T("A fila está cheia agora. Tente de novo em alguns minutos.", "The queue is full right now. Try again in a few minutes.");
        else msg.textContent = T("A fila não respondeu agora. Tente de novo em instantes.", "The queue did not answer. Try again in a moment.");
      });
    });
    return o;
  }

  // id: a job to show. A finished job opens its result; one still waiting or running is highlighted in the queue.
  function openQ(id) {
    var o = el();
    var f = id && NXSC.full[id];
    if (!NXSC.open) NXSC.opener = document.activeElement;
    NXSC.open = true;
    NXSC.sel = f && f.status === "done" ? id : null;
    NXSC.focus = NXSC.sel ? null : id || null;
    NXSC.scrolled = false;
    o.hidden = false;
    requestAnimationFrame(function () { o.classList.add("on"); });
    render();
    refresh();
    if (NXSC.sel) loadFull(NXSC.sel);
    var first = o.querySelector(NXSC.sel ? "[data-a=back]" : ".nxsc-x");
    first && setTimeout(function () { first.focus({ preventScroll: true }); }, 60);
  }
  function closeQ() {
    var o = document.getElementById("nxsc");
    if (!o || !NXSC.open) return;
    NXSC.open = false;
    clearTimeout(NXSC.timer);
    o.classList.remove("on");
    setTimeout(function () { if (!NXSC.open) o.hidden = true; }, 220);
    try { if (location.hash === "#fila" || location.hash === "#queue") history.replaceState(null, "", location.pathname + location.search); } catch (e) {}
    if (NXSC.opener && NXSC.opener.focus) try { NXSC.opener.focus(); } catch (e) {}
  }
  NXSC.openQ = openQ;
  NXSC.closeQ = closeQ;

  function refresh() {
    clearTimeout(NXSC.timer);
    if (!NXSC.open) return;
    api("").then(function (s) {
      if (s && s.enabled === false) NXSC.enabled = false;
      else if (s && !s.error) { NXSC.enabled = true; NXSC.snap = s; }
      render();
      if (NXSC.sel && !NXSC.full[NXSC.sel]) loadFull(NXSC.sel);
      NXSC.timer = setTimeout(refresh, document.hidden ? 15000 : 5000);
    });
  }
  function loadFull(id) {
    var f = NXSC.full[id];
    if (f && f.status === "done") return;
    api("?id=" + encodeURIComponent(id)).then(function (r) {
      if (r && r.job) { NXSC.full[id] = r.job; if (NXSC.open && NXSC.sel === id) render(); }
    });
  }

  function bar(p) { return '<div class="nxsc-bar"><i style="width:' + Math.round(Math.max(3, Math.min(100, 100 * (p || 0)))) + '%"></i></div>'; }
  function item(j, extra) {
    var me = isMine(j.id) ? '<span class="nxsc-me">' + T("SUA", "YOURS") + "</span>" : "";
    return '<li class="nxsc-it' + (isMine(j.id) ? " me" : "") + (j.id === NXSC.focus ? " hl" : "") + '"><button type="button" data-a="open" data-id="' + esc(j.id) + '">' +
      kindTag(j.kind) + "<b>" + label(j) + "</b>" + me + '<span class="nxsc-sp"></span>' + (extra || "") + "</button></li>";
  }

  function render() {
    var o = el();
    var s = NXSC.snap;
    var head = '<header class="nxsc-h"><div><b id="nxsc-t">' + T("FILA DO SCAN", "SCAN QUEUE") + "</b><small>" +
      T("Um por vez, por ordem de chegada · cada análise leva até ~10 min", "One at a time, first come first served · each analysis takes up to ~10 min") +
      '</small></div><button type="button" class="nxsc-x" data-a="x" aria-label="' + T("Fechar", "Close") + '">✕</button></header>';
    if (NXSC.sel) { o.innerHTML = '<div class="nxsc-box">' + head + detail(NXSC.sel) + foot() + "</div>"; return; }
    var form = '<form class="nxsc-in"><input type="text" inputmode="text" autocomplete="off" spellcheck="false" maxlength="42" aria-label="' +
      T("Endereço do token ou da carteira", "Token or wallet address") + '" placeholder="' + T("Cole o contrato do token ou a carteira (Robinhood)", "Paste a token contract or a wallet (Robinhood)") +
      '"><button type="submit">' + T("ANALISAR", "ANALYSE") + '</button></form><p class="nxsc-msg" aria-live="polite"></p>';
    var body = "";
    if (NXSC.enabled === false) {
      body = '<p class="nxsc-empty">' + T("A fila do scan ainda não está ligada neste site (falta o armazenamento da fila na Vercel).", "The scan queue is not switched on for this site yet (the queue storage on Vercel is missing).") + "</p>";
    } else if (!s) {
      body = '<p class="nxsc-empty">' + T("Carregando a fila…", "Loading the queue…") + "</p>";
    } else {
      var r = s.running;
      body += '<section class="nxsc-now"><h4>' + T("ANALISANDO AGORA", "ANALYSING NOW") + "</h4>";
      if (r) {
        body += '<button type="button" class="nxsc-cur' + (isMine(r.id) ? " me" : "") + (r.id === NXSC.focus ? " hl" : "") + '" data-a="open" data-id="' + esc(r.id) + '"><div class="nxsc-row">' + kindTag(r.kind) + "<b>" + label(r) + "</b>" +
          (isMine(r.id) ? '<span class="nxsc-me">' + T("SUA", "YOURS") + "</span>" : "") + '<span class="nxsc-sp"></span><span class="nxsc-eta">' + T("falta ", "") + mins(r.etaSec) + T("", " left") + "</span></div>" +
          bar(r.progress) + '<div class="nxsc-st"><i class="nxsc-pulse"></i>' + esc(stageText(r)) + "</div></button>";
      } else body += '<p class="nxsc-empty">' + T("Nada rodando agora. Cole um endereço acima.", "Nothing running now. Paste an address above.") + "</p>";
      body += "</section>";
      body += '<section class="nxsc-wait"><h4>' + T("NA FILA", "WAITING") + " · " + s.waiting.length + "</h4>";
      body += s.waiting.length ? "<ol>" + s.waiting.map(function (j) {
        return item(j, '<span class="nxsc-pos">#' + j.position + '</span><span class="nxsc-eta">' + T("começa em ", "starts in ") + mins(j.startsInSec) + "</span>");
      }).join("") + "</ol>" : '<p class="nxsc-empty">' + T("Ninguém esperando.", "Nobody waiting.") + "</p>";
      body += "</section>";
      var own = mine().map(function (m) { return NXSC.full[m.id]; }).filter(function (j) { return j && j.status === "done"; });
      var recent = s.recent.slice(0, 15);
      var res = function (j) {
        var v = verdict(j.kind, j.result);
        return item(j, '<span class="nxsc-v ' + v[0] + '">' + esc(v[1]) + '</span><span class="nxsc-eta">' + ago(j.doneAt) + "</span>");
      };
      if (own.length) body += '<section class="nxsc-done"><h4>' + T("SUAS ANÁLISES", "YOUR ANALYSES") + "</h4><ul>" + own.map(res).join("") + "</ul></section>";
      body += '<section class="nxsc-done"><h4>' + T("ÚLTIMOS RESULTADOS", "LATEST RESULTS") + "</h4>" +
        (recent.length ? "<ul>" + recent.map(res).join("") + "</ul>" : '<p class="nxsc-empty">' + T("Ainda nenhum resultado.", "No results yet.") + "</p>") + "</section>";
    }
    var keep = o.querySelector(".nxsc-in input"), val = keep ? keep.value : "", focused = keep && document.activeElement === keep;
    var msgOld = o.querySelector(".nxsc-msg"), msg = msgOld ? msgOld.textContent : "";
    o.innerHTML = '<div class="nxsc-box">' + head + form + '<div class="nxsc-body">' + body + "</div>" + foot() + "</div>";
    var inp = o.querySelector(".nxsc-in input");
    if (inp) { inp.value = val; if (focused) inp.focus(); }
    var m = o.querySelector(".nxsc-msg");
    if (m) m.textContent = msg;
    var hl = o.querySelector(".hl");
    if (hl && !NXSC.scrolled) { NXSC.scrolled = true; try { hl.scrollIntoView({ block: "center" }); } catch (e) {} }
  }
  function foot() {
    return '<footer class="nxsc-f">' + T("Não é recomendação de compra. Nenhum token ou carteira é aprovado automaticamente: o melhor resultado possível é QUARENTENA.",
      "Not a buy recommendation. No token or wallet is approved automatically: the best possible result is QUARANTINE.") + "</footer>";
  }

  function checks(title, list, okText) {
    var bad = (list || []).filter(Boolean);
    return '<li class="' + (bad.length ? "no" : "ok") + '"><b>' + (bad.length ? "✕" : "✓") + " " + esc(title) + "</b><span>" +
      (bad.length ? bad.map(reason).map(esc).join(" · ") : esc(okText)) + "</span></li>";
  }
  function stat(k, v) { return "<div><small>" + esc(k) + "</small><b>" + v + "</b></div>"; }

  function detail(id) {
    var j = NXSC.full[id] || (NXSC.snap && [NXSC.snap.running].concat(NXSC.snap.waiting, NXSC.snap.recent).filter(Boolean).find(function (x) { return x.id === id; }));
    var back = '<button type="button" class="nxsc-back" data-a="back">‹ ' + T("VOLTAR À FILA", "BACK TO THE QUEUE") + "</button>";
    if (!j) return '<div class="nxsc-body">' + back + '<p class="nxsc-empty">' + T("Carregando…", "Loading…") + "</p></div>";
    var top = '<div class="nxsc-dh">' + kindTag(j.kind) + "<b>" + label(j) + '</b><button type="button" class="nxsc-cp" data-a="copy" data-v="' + esc(j.address) + '">' + esc(short(j.address)) + " ⧉</button>" +
      '<span class="nxsc-sp"></span>' + (j.kind === "token" ? '<a href="https://dexscreener.com/robinhood/' + esc(j.address) + '" target="_blank" rel="noopener noreferrer">DEXSCREENER ↗</a>'
        : '<a href="https://debank.com/profile/' + esc(j.address) + '" target="_blank" rel="noopener noreferrer">DEBANK ↗</a>') +
      '<a href="https://robinhoodchain.blockscout.com/address/' + esc(j.address) + '" target="_blank" rel="noopener noreferrer">BLOCKSCOUT ↗</a></div>';
    if (j.status !== "done") {
      var wait = j.status === "running" ? bar(j.progress) + '<div class="nxsc-st"><i class="nxsc-pulse"></i>' + esc(stageText(j)) + "</div>"
        : '<p class="nxsc-empty">' + T("Na fila", "Queued") + (j.position ? " · #" + j.position : "") + (j.startsInSec != null ? " · " + T("começa em ", "starts in ") + mins(j.startsInSec) : "") + "</p>";
      return '<div class="nxsc-body">' + back + top + wait + "</div>";
    }
    var r = j.result || {};
    var v = verdict(j.kind, r);
    var out = '<div class="nxsc-body">' + back + top + '<div class="nxsc-big ' + v[0] + '">' + esc(v[1]) + "<small>" + ago(j.doneAt) + "</small></div>";
    if (j.kind === "token") {
      var c = r.checks || {}, m = r.market || {}, d = r.dev || {}, dp = r.deep;
      out += '<ul class="nxsc-ck">' +
        checks(T("Mercado", "Market"), c.market, T("liquidez, volume, compras e preço dentro do filtro", "liquidity, volume, buys and price inside the filter")) +
        checks(T("Contrato", "Contract"), c.contract, T("sem honeypot, taxa alta ou poder do dono", "no honeypot, high tax or owner powers")) +
        checks(T("Negociação", "Trading"), c.trades, T("vendedores de verdade e negociação na última hora", "real sellers and trades in the last hour")) +
        checks("Dev", c.dev, T("o dev nunca vendeu", "the dev never sold")) +
        (dp ? checks(T("Carteiras laterais do dev", "Dev side wallets"), c.deep, T((dp.linked || 0) + " carteiras ligadas ao dev, nenhuma vendeu", (dp.linked || 0) + " wallets linked to the dev, none sold"))
          : '<li class="skip"><b>– ' + T("Carteiras laterais do dev", "Dev side wallets") + "</b><span>" + T("não checadas: o token já falhou antes", "not checked: the token failed earlier") + "</span></li>") +
        "</ul>";
      out += '<div class="nxsc-grid">' + stat("FDV", usd(m.fdv)) + stat(T("Liquidez", "Liquidity"), usd(m.liquidity)) + stat(T("Volume 24h", "24h volume"), usd(m.volume24h)) +
        stat(T("Compras / vendas 1h", "Buys / sells 1h"), num(m.buys1h) + " / " + num(m.sells1h)) + stat(T("Queda desde o topo", "Below the high"), m.drawdownPct != null ? num(m.drawdownPct, 1) + "%" : "—") +
        stat(T("Vendedores reais 24h", "Real sellers 24h"), num(r.sellers24h)) + stat("Holders", num(r.contract && r.contract.holders)) +
        stat(T("Taxa compra / venda", "Buy / sell tax"), r.contract && r.contract.tax ? r.contract.tax.map(function (t) { return t == null ? "—" : num(100 * t, 1) + "%"; }).join(" / ") : "—") + "</div>";
      if (d.address) {
        out += '<p class="nxsc-dev">Dev: <a href="https://debank.com/profile/' + esc(d.address) + '" target="_blank" rel="noopener noreferrer">' + esc(short(d.address)) + " ↗</a> · " +
          (d.status === "SOLD" ? T("VENDEU", "SOLD") : d.status === "CLEAN" ? T("nunca vendeu", "never sold") : esc(d.status || "—")) +
          (d.burns ? " · " + T("queimou ", "burned ") + d.burns + "×" : "") + (dp && dp.holdPct != null ? " · " + T("grupo do dev segura ", "dev group holds ") + num(dp.holdPct, 2) + T("% da oferta", "% of supply") : "") + "</p>";
      }
    } else {
      var st = r.stats || {}, cov = r.coverage || {};
      out += '<div class="nxsc-grid">' + stat("NEXORA SCORE", r.score != null ? num(r.score, 1) : "—") + stat(T("Posições fechadas", "Closed positions"), num(st.closed)) +
        stat(T("Acerto", "Hit rate"), st.winRate != null ? num(100 * st.winRate) + "%" : "—") + stat(T("2× ou mais", "2× or more"), num(st.x2)) +
        stat(T("Resultado realizado", "Realized result"), usd(st.realizedPnlUsd)) + stat(T("Em carteira", "Holding"), usd(st.openValueUsd)) +
        stat(T("Operações 7 dias", "Trades 7 days"), num(st.trades7d)) + stat(T("Dias lidos", "Days read"), num(cov.days, 1) + " / " + (cov.fullDays || 30)) + "</div>";
      if ((r.reasons || []).length) out += '<ul class="nxsc-ck">' + checks(T("Filtros da carteira", "Wallet filters"), r.reasons, "") + "</ul>";
      if (r.onMap) out += '<p class="nxsc-note">' + T("Essa carteira já está no mapa da NEXORA (#" + r.onMap + ").", "This wallet is already on the NEXORA map (#" + r.onMap + ").") + "</p>";
      else if (r.candidate) out += '<p class="nxsc-note">' + T("Pode entrar no mapa numa próxima atualização: ainda precisa da checagem de independência.", "It may join the map in a future update: it still needs the independence check.") + "</p>";
      if (cov.complete === false) out += '<p class="nxsc-note">' + T("Li " + num(cov.days, 1) + " dos 30 dias no tempo da análise (carteira com muitas operações).", "I read " + num(cov.days, 1) + " of the 30 days within the analysis time (a very active wallet).") + "</p>";
      var ps = r.positions || [];
      if (ps.length) {
        out += '<div class="nxsc-tb"><table><thead><tr><th>Token</th><th>' + T("Compra", "Bought") + "</th><th>" + T("Venda", "Sold") + "</th><th>" + T("Resultado", "Result") + "</th><th>×</th></tr></thead><tbody>" +
          ps.map(function (p) {
            return "<tr><td>$" + esc(String(p.sym || "?").replace(/^\$/, "")) + "</td><td>" + usd(p.buyUsd) + "</td><td>" + usd(p.sellUsd) + "</td><td>" + (p.realizedUsd != null ? usd(p.realizedUsd) : "—") +
              "</td><td>" + (p.multiple != null ? num(p.multiple, 2) + "×" : p.closed ? "—" : T("aberta", "open")) + "</td></tr>";
          }).join("") + "</tbody></table></div>";
      }
    }
    return out + "</div>";
  }

  // ------------------------------------------------------------- wiring
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-scanq]");
    if (!b) return;
    e.preventDefault();
    e.stopPropagation();
    openQ(b.getAttribute("data-scanq") || null);
  }, true);
  document.addEventListener("keydown", function (e) {
    if (!NXSC.open) return;
    if (e.key === "Escape") {
      e.preventDefault();
      e.stopPropagation();
      if (NXSC.sel) { NXSC.sel = null; render(); } else closeQ();
    } else if (e.key === "Tab") {
      var f = Array.prototype.filter.call(document.querySelectorAll("#nxsc button, #nxsc input, #nxsc a"), function (x) { return x.offsetParent !== null; });
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  }, true);
  function fromHash() { if (location.hash === "#fila" || location.hash === "#queue") openQ(); }
  window.addEventListener("hashchange", fromHash);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { fromHash(); watch(); });
  else { fromHash(); watch(); }
})();
