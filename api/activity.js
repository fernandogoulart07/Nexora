// Live feed of the watched Robinhood wallets (written every minute by .github/workflows/radar-wallets.yml
// on the state branch). Observation only: events are swaps the wallets signed, never approvals or signals.
const STATE_BRANCH = process.env.VERCEL_ENV === 'preview' ? 'nexora-radar-state-preview' : 'nexora-radar-state';
const URL = 'https://raw.githubusercontent.com/fernandogoulart07/Nexora/' + STATE_BRANCH + '/radar/activity.json';
const ADDR = /^0x[0-9a-f]{40}$/, TX = /^0x[0-9a-f]{64}$/;
let cached = null, expires = 0, pending = null;
const num = v => typeof v === 'number' && Number.isFinite(v) ? v : null;

function clean(d) {
  if (!d || d.version !== 1 || !Array.isArray(d.events)) throw Error('invalid activity');
  const sym = s => typeof s === 'string' ? s.replace(/[^\w .$#-]/g, '').slice(0, 20) : '?';
  const events = d.events.filter(e => e && ADDR.test(e.wallet) && ADDR.test(e.token) && TX.test(e.tx) && num(e.at) &&
    (e.side === 'buy' || e.side === 'sell')).slice(0, 150).map(e => ({
    at: e.at, tx: e.tx, wallet: e.wallet, score: num(e.score), side: e.side, token: e.token, symbol: sym(e.symbol),
    usd: num(e.usd), firstBuy: e.firstBuy === true,
  }));
  const convergence = (Array.isArray(d.convergence) ? d.convergence : []).filter(c => c && ADDR.test(c.token)).slice(0, 20).map(c => ({
    token: c.token, symbol: sym(c.symbol), buyers: num(c.buyers), sellers: num(c.sellers), usd: num(c.usd), lastAt: num(c.lastAt),
    status: 'QUARANTINE',
  }));
  const market = {};
  for (const [k, m] of Object.entries(d.market || {})) {
    if (!ADDR.test(k) || !m) continue;
    market[k] = {fdv: num(m.fdv), mcap: num(m.mcap), liq: num(m.liq), price: num(Number(m.price)),
      url: typeof m.url === 'string' && m.url.startsWith('https://dexscreener.com/') ? m.url : null, created: num(m.created)};
  }
  // Tokens whose dev side wallet sold (scripts/radar/watch.py, deep_dev.py): out of the radar for good.
  const veto = (Array.isArray(d.veto) ? d.veto : []).filter(v => v && ADDR.test(v.token) && ADDR.test(v.wallet) && TX.test(v.tx))
    .slice(0, 200).map(v => ({token: v.token, symbol: sym(v.symbol), wallet: v.wallet, tx: v.tx, at: num(v.at)}));
  const updated = Date.parse(d.updatedAt);
  return {version: 1, chain: 'robinhood', updatedAt: Number.isFinite(updated) ? d.updatedAt : null, lastBlock: num(d.lastBlock),
    watched: num(d.watched), stale: !Number.isFinite(updated) || Date.now() - updated > 20 * 60e3, events, convergence, market, veto,
    note: 'Observation only. Not approved, not a buy signal.'};
}

async function read() {
  if (cached && Date.now() < expires) return cached;
  if (!pending) pending = (async () => {
    try {
      const r = await fetch(URL + '?minute=' + Math.floor(Date.now() / 30000), {headers: {Accept: 'application/json'}, cache: 'no-store',
        redirect: 'error', signal: AbortSignal.timeout(5000)});
      if (!r.ok) throw Error('HTTP ' + r.status);
      cached = clean(await r.json());
    } catch (e) {
      console.warn('[activity] unavailable', e.message);
      if (!cached) throw e;
      cached = {...cached, stale: true};
    }
    expires = Date.now() + 30000;
    return cached;
  })().finally(() => { pending = null; });
  return pending;
}

module.exports = async (req, res) => {
  if (req.method !== 'GET') { res.setHeader('Allow', 'GET'); return res.status(405).json({error: 'method_not_allowed'}); }
  if (Object.keys(req.query || {}).some(k => k !== '_vercel_share')) return res.status(400).json({error: 'unexpected_query'});
  try {
    const data = await read();
    res.setHeader('Cache-Control', 'public, max-age=0, must-revalidate');
    res.setHeader('Vercel-CDN-Cache-Control', Object.keys(req.query || {}).length ? 'no-store' : 'public, s-maxage=20, stale-while-revalidate=20');
    return res.status(200).json(data);
  } catch (e) {
    res.setHeader('Cache-Control', 'no-store');
    return res.status(503).json({error: 'activity_unavailable'});
  }
};
