const tokens = require('./_market_tokens.json');
const {createMarketFeed, marketRule, volumeLevel, noVolume6h} = require('./_market_data.cjs');
const {createStateReader} = require('./_state.cjs');
const getMarket = createMarketFeed(tokens);

// Tokens that entered the live lists after the last build (scripts/radar/top10.py → radar/top10.json, base_live.py → radar/base.json) are quoted too:
// the allowlist grows only with tokens the radar scanned clean, never with a query.
const readState = createStateReader(60000);
const known = new Set(tokens.map(t => String(t.address).toLowerCase()));
let extraFeed = null, extraSig = '';
async function extraMarket() {
  const fresh = async (file, chain) => {
    let top = null;
    try { top = await readState(file); } catch { return []; }
    // the list, and the accepted tokens still in the process (FASE 2)
    const all = [...(top && Array.isArray(top.list) ? top.list : []), ...(top && Array.isArray(top.phase2) ? top.phase2 : [])];
    return all.filter((x, i) => x && all.findIndex(y => y && y.token === x.token) === i).filter(x => x && /^0x[0-9a-f]{40}$/.test(x.token) && !known.has(x.token))
    .slice(0, 60).map(x => ({chain, address: x.token, pool: typeof x.pool === 'string' ? x.pool : null}));
  };
  const list = (await Promise.all([fresh('top10.json', 'robinhood'), fresh('base.json', 'base')])).flat();
  if (!list.length) return null;
  const sig = list.map(x => x.address + ':' + x.pool).join(',');
  if (sig !== extraSig) { extraSig = sig; extraFeed = createMarketFeed(list); }
  return extraFeed();
}

// Each quote says if the token has the volume that the market of its chain asks for today.
async function withStandard(data) {
  const rule = async file => marketRule(await readState(file).catch(() => null));
  const [robinhood, base] = await Promise.all([rule('top10.json'), rule('base.json')]);
  const by = {robinhood, base};
  return {...data, quotes: Object.fromEntries(Object.entries(data.quotes).map(([k, q]) => [k, {...q, volumeLevel: volumeLevel(q.volume24h, by[q.chain]), noVolume6h: noVolume6h(q.volume6h, by[q.chain])}]))};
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
    const data = await withStandard(extra ? {...base, quotes: {...extra.quotes, ...base.quotes}, status: {...extra.status, ...base.status}} : base);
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
