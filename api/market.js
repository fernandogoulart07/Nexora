const tokens = require('./_market_tokens.json');
const {createMarketFeed} = require('./_market_data.cjs');
const getMarket = createMarketFeed(tokens);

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
    const data = await getMarket();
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
