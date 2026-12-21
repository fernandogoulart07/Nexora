const tokens = require('./_market_tokens.json');
const {createMarketFeed} = require('./_market_data.cjs');
const {createStateReader} = require('./_state.cjs');
const getMarket = createMarketFeed(tokens);

// Tokens that entered the live top 10 after the last build (scripts/radar/top10.py → radar/top10.json) are quoted too:
// the allowlist grows only with tokens the radar scanned clean, never with a query.
const readState = createStateReader(60000);
const known = new Set(tokens.map(t => String(t.address).toLowerCase()));
let extraFeed = null, extraSig = '';
async function extraMarket() {
  let top = null;
  try { top = await readState('top10.json'); } catch { return null; }
  const list = (top && Array.isArray(top.list) ? top.list : []).filter(x => x && /^0x[0-9a-f]{40}$/.test(x.token) && !known.has(x.token))
    .slice(0, 30).map(x => ({chain: 'robinhood', address: x.token, pool: typeof x.pool === 'string' ? x.pool : null}));
  if (!list.length) return null;
  const sig = list.map(x => x.address + ':' + x.pool).join(',');
  if (sig !== extraSig) { extraSig = sig; extraFeed = createMarketFeed(list); }
  return extraFeed();
}

// Same-origin, fixed allowlist; no arbitrary queries or exposed upstream proxy.
module.exports = async function handler(req,res) {
  if (req.method !== 'GET') {
    res.setHeader('Allow','GET'); return res.status(405).json({error:'method_not_allowed'});
  }
  const queryKeys = Object.keys(req.query || {});
  if (queryKeys.some(key => key !== '_vercel_share')) {
    return res.status(400).json({error:'unexpected_query'});
  }
  try {
    const [base, extra] = await Promise.all([getMarket(), extraMarket().catch(() => null)]);
    const data = extra ? {...base, quotes: {...extra.quotes, ...base.quotes}, status: {...extra.status, ...base.status}} : base;
    const errors = Object.values(data.status).includes('provider_error');
    res.setHeader('Cache-Control',queryKeys.length ? 'no-store' : 'public, max-age=0, must-revalidate');
    res.setHeader('Vercel-CDN-Cache-Control',queryKeys.length ? 'no-store' : 'public, s-maxage=' + (errors ? 30 : 10) + ', stale-while-revalidate=10');
    return res.status(200).json(data);
  } catch (error) {
    console.error('[market] feed error',error?.message);
    res.setHeader('Cache-Control','no-store');
    return res.status(503).json({error:'market_unavailable'});
  }
};
