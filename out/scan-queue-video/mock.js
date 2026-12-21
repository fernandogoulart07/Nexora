// /api/scan de mentira, só na gravação, dentro da página (sem rede: o quadro gravado não depende de tempo de resposta).
// A fila anda pelo tempo do vídeo (window.__VT, posto pelo fx a cada quadro) e pelo roteiro (window.__QCFG: instantes e as
// análises com os resultados REAIS de data.js). As análises rodando aceleram (timelapse): o relógio de cada análise segue os
// pontos `knots` [[t do vídeo, segundos reais]] e termina no tempo real dela (HRGL 9:14, OVRD 4:29, carteira 8:56, OFFICENOUN 0:19).
// Enquanto roda, ?id= devolve também `live` (os fatos já lidos, no formato do worker: api/_scan_token.cjs live()), montado só
// com os números reais da análise (job.liveData) e aparecendo pela etapa em que a análise está no instante t (r.live).
(() => {
  const STAGE = {
    token: {meta: 'reading the contract', market: 'reading the market: liquidity, volume and price', contract: 'checking the contract: honeypot, taxes and owner',
      trades: 'checking who really buys and sells', dev: 'finding the dev and what they did with the token', deep: "following the dev's ETH before and after the launch", finish: 'wrapping up the result'},
    wallet: {kind: 'checking the address', window: 'marking the last 30 days', discover: 'reading 30 days of trades', outgoing: 'reading the sales', receipts: 'reading the transactions',
      pools: 'identifying the pools', meta: 'reading the tokens', prices: 'hourly ETH price', market: 'pricing the tokens', finish: 'wrapping up the result'},
  };
  const AVG = {token: 300, wallet: 540};
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
  const num = v => new Intl.NumberFormat('en-US', {maximumFractionDigits: 0}).format(v);
  const mins = s => s < 60 ? 'under 1 min' : '~' + Math.round(s / 60) + ' min';
  const Q = {};
  // runs: {job, t0, t1, knots [[t, s]...], stages [[t, stage]...], deepFrom, deepOf, live {meta, market, contract, trades, mint, devDone, deepEnd}}
  Q.elapsed = (r, t) => {
    const K = r.knots; if (t <= K[0][0]) return K[0][1];
    for (let i = 1; i < K.length; i++) if (t <= K[i][0]) return K[i - 1][1] + (K[i][1] - K[i - 1][1]) * seg(t, K[i - 1][0], K[i][0]);
    return K[K.length - 1][1];
  };
  const stageAt = (r, t) => { let st = r.stages[0][1]; for (const [ts, s] of r.stages) if (t >= ts) st = s; return st; };
  // blocos lidos da janela do dev: pelos pontos reais do log da análise (deepByEl: [[segundos da análise, blocos]]) ou, sem eles, subindo até o fim da etapa
  const deepBlocks = (r, t) => {
    if (r.deepByEl) { const e = Q.elapsed(r, t), K = r.deepByEl; if (e <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (e <= K[i][0]) return Math.round(K[i - 1][1] + (K[i][1] - K[i - 1][1]) * seg(e, K[i - 1][0], K[i][0])); return K[K.length - 1][1]; }
    const a = r.stages.find(x => x[1] === 'deep')[0], b = r.stages.find(x => x[1] === 'finish')[0]; return Math.round(r.deepFrom + (r.deepOf - r.deepFrom) * Math.pow(seg(t, a, b), .9)); };
  // fatos já lidos no instante t (só números reais de liveData)
  Q.live = (r, t, st) => {
    const L = r.live, D = r.job.liveData; if (!L || !D) return undefined;
    const o = {at: st};
    if (t >= L.meta) o.meta = D.meta;
    if (t >= L.market) o.market = {flags: [], ...D.market};
    if (t >= L.contract) o.contract = {flags: [], ...D.contract};
    if (t >= L.trades) o.trades = {flags: [], ...D.trades};
    if (t >= L.mint) { o.dev = {address: D.dev.address, launchBlock: D.dev.launchBlock, done: t >= L.devDone};
      if (t >= L.devDone) Object.assign(o.dev, {status: D.dev.status, burns: D.dev.burns, group: D.dev.group, flags: D.dev.flags || []}); }
    if (t >= L.devDone) { const fin = t >= L.deepEnd;
      o.deep = {phase: 'scan', scanned: Math.min(r.deepOf, deepBlocks(r, t)), of: r.deepOf, found: null, status: fin ? D.deep.status : null, linked: fin ? D.deep.linked : null,
        holdPct: fin ? D.deep.holdPct : null, sold: null, soldVia: fin ? D.deep.soldVia || [] : [], reused: D.deep.reused, hours: D.deep.hours}; }
    return o;
  };
  const strip = j => { const {liveData, ...o} = j; return o; };
  Q.view = (r, t) => {
    const el = Q.elapsed(r, t), st = stageAt(r, t);
    const det = {};
    if (st === 'deep') { det.blocks = deepBlocks(r, t); det.of = r.deepOf; det.phase = 'scan'; }
    if (st === 'discover') { const a = r.stages.find(x => x[1] === 'discover')[0], i = r.stages.findIndex(x => x[1] === 'discover'), b = r.stages[i + 1][0]; det.days = Math.round(300 * seg(t, a, b)) / 10; }
    const progress = Math.min(.99, .02 + .97 * el / r.job.realSec);
    return {...strip(r.job), result: undefined, status: 'running', stage: st, progress, detail: det, etaSec: Math.max(0, r.job.realSec - el), startedAt: Date.now() - el * 1000, elapsed: el,
      live: Q.live(r, t, st)};
  };
  Q.stageText = (j) => {
    let s = STAGE[j.kind][j.stage] || 'starting'; const d = j.detail || {};
    if (j.kind === 'token' && j.stage === 'deep' && d.of) s += ' · blocks ' + num(d.blocks) + ' / ' + num(d.of);
    if (j.kind === 'wallet' && j.stage === 'discover' && d.days != null) s += ' · ' + d.days.toFixed(1).replace(/\.0$/, '') + ' of 30 days';
    return s;
  };
  Q.mins = mins;
  // relógio da história: o vídeo anda 1:1, mais o tempo real comprimido em cada análise (o que o relógio dela andou além do vídeo)
  Q.story = t => { let s = t; for (const r of __QCFG.runs) { const b = Math.min(t, r.t1); if (b > r.t0) s += (Q.elapsed(r, b) - Q.elapsed(r, r.t0)) - (b - r.t0); } return s; };
  // estado da fila no instante t
  Q.snap = t => {
    const C = __QCFG, J = C.jobs, now = Date.now(), S = Q.story(t);
    const run = C.runs.find(r => t >= r.t0 && t < r.t1);
    const running = run ? Q.view(run, t) : null;
    // quem espera: em ordem de chegada, sem quem já rodou ou está rodando
    const wait = C.waits.filter(w => t >= (w.at === 'post' ? (window.__QPOSTED ?? 1e9) : w.at) && !C.runs.some(r => r.job.id === w.id && t >= r.t0));
    let ahead = running ? running.etaSec : 0;
    const waiting = wait.map((w, i) => { const j = strip(J[w.id]); const o = {...j, result: undefined, status: 'queued', position: i + 1, startsInSec: ahead, etaSec: ahead + AVG[j.kind]}; ahead += AVG[j.kind]; return o; });
    const recent = C.done.filter(d => t >= d.at).map(d => ({...strip(J[d.id]), status: 'done', doneAt: now - (S - Q.story(d.at)) * 1000}))
      .sort((a, b) => b.doneAt - a.doneAt);
    return {enabled: true, running, waiting, recent};
  };
  window.__Q = Q;
  window.__MOCK = (path, opt) => {
    const t = window.__VT || 0, s = Q.snap(t);
    if ((opt.method || 'GET') === 'POST') {
      const b = JSON.parse(opt.body || '{}'), C = __QCFG; window.__QPOSTED = t;
      const s2 = Q.snap(t + 1e-3), j = s2.waiting.find(x => x.id === C.post);
      return {ok: true, reused: false, asked: b.kind || null, job: j};
    }
    const m = /id=([^&]+)/.exec(path);
    if (m) { const id = decodeURIComponent(m[1]); const j = [s.running, ...s.waiting, ...s.recent].filter(Boolean).find(x => x.id === id); return j ? {ok: true, job: j} : {error: 'not_found'}; }
    return {...s, running: s.running ? {...s.running, live: undefined} : null};   // a lista não leva os fatos (como o pub(job, false) do servidor)
  };
})();
