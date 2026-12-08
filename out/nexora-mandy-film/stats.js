// node stats.js → o que a cena desenha nos instantes de checagem (mapa, origem, pódio)
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1920, height: 1080}});
  await p.goto('http://localhost:8150/film.html'); await p.evaluate(() => init());
  const out = {};
  for (const t of [9.5, 18.8, 19.5]) { await p.evaluate(t => prep(t).then(() => R(t)), t); out['map@' + t] = await p.evaluate(() => window.__stats); }
  out.origin = await p.evaluate(() => ({arrivals: TL.E.arrivals.length, arrivalsBy: Math.max(...TL.E.arrivals), recipients: M.origin.length,
    sender: M.raw.sender_short, sameAmount: new Set(M.origin.map(o => o.amount_tokens)).size === 1, hashes: M.origin.map(o => o.hash_short)}));
  out.podium = await p.evaluate(() => M.podium.map(p => `${p.pos} ${p.sym} ${p.score} (${p.held} held)`));
  out.mant3l = await p.evaluate(() => M.mant3l);
  out.checks = await p.evaluate(() => M.checks.filter(c => c.ok).length + '/' + M.checks.length);
  console.log(JSON.stringify(out, null, 1)); await b.close();
})();
