// Display-only Dex Screener adapter. Never changes risk, wallet history or scores.
const ADDRESS = /^0x[0-9a-f]{40}$/i;
const CHAINS = new Set(['robinhood', 'base']);
const TTL = 10000;
const finite = (v, positive = false) => {
  if (typeof v !== 'number' && (typeof v !== 'string' || !v.trim())) return null;
  const n = Number(v);
  return Number.isFinite(n) && (!positive || n > 0) ? n : null;
};
const nonnegative = v => { const n = finite(v); return n !== null && n >= 0 ? n : null; };
const keyOf = (chain, address) => chain + ':' + address.toLowerCase();

// The other side of the pool (ETH, USDG…): the liquidity without the token itself, what sellers can really be paid with.
function poolMoney(p) {
  const q = nonnegative(p.liquidity?.quote), usd = finite(p.priceUsd, true), native = finite(p.priceNative, true);
  return q === null || usd === null || native === null ? null : Math.round(q * usd / native * 100) / 100;
}

function selectQuote(pairs, chain, address, queriedAt, preferredPool = null) {
  // priceUsd applies to baseToken, never mistakenly price a quoteToken or clone.
  const candidates = pairs.filter(p => p && p.chainId === chain &&
    p.baseToken?.address?.toLowerCase() === address.toLowerCase() &&
    (!preferredPool || p.pairAddress?.toLowerCase() === preferredPool.toLowerCase()) &&
    finite(p.priceUsd, true) !== null && finite(p.liquidity?.usd, true) !== null)
    .sort((a,b) => Number(b.liquidity.usd) - Number(a.liquidity.usd));
  const p = candidates[0];
  if (!p) return null;
  return { chain, address, source: 'dexscreener', queriedAt, pairAddress: typeof p.pairAddress === 'string' ? p.pairAddress.toLowerCase() : null,
    priceUsd: finite(p.priceUsd,true), marketCap: nonnegative(p.marketCap),
    fdv: nonnegative(p.fdv), liquidityUsd: nonnegative(p.liquidity?.usd), poolMoneyUsd: poolMoney(p),
    volume24h: nonnegative(p.volume?.h24), change24h: finite(p.priceChange?.h24),
    buys5m: nonnegative(p.txns?.m5?.buys), sells5m: nonnegative(p.txns?.m5?.sells),
    change1h: finite(p.priceChange?.h1), buys1h: nonnegative(p.txns?.h1?.buys), sells1h: nonnegative(p.txns?.h1?.sells),
    change6h: finite(p.priceChange?.h6), volume1h: nonnegative(p.volume?.h1), pairCreatedAt: finite(p.pairCreatedAt, true),
    // the rest of the market part of the hard gate (scripts/radar/token_gate.market_reasons), checked again live by the page
    volume6h: nonnegative(p.volume?.h6), buys6h: nonnegative(p.txns?.h6?.buys), sells6h: nonnegative(p.txns?.h6?.sells),
    buys24h: nonnegative(p.txns?.h24?.buys), sells24h: nonnegative(p.txns?.h24?.sells),
    change5m: finite(p.priceChange?.m5) };
}

// The 24 h volume the filter asks today, by the strength of the market of the chain (scripts/radar/token_gate.market_standard
// → std of the state files): 0 = no volume, 1 = fine, 2 = high. Only the level goes to the page, never the numbers (owner,
// 23/12/2026). Same constants as token_gate.py (tested).
const RULE = {MIN_VOLUME_24H: 1000, MAX_VOLUME_24H: 5000, HIGH_VOLUME_24H: 20000, VOLUME_6H_SHARE: .2};
function marketRule(state) {
  const s = (state && state.std) || {}, ok = v => typeof v === 'number' && Number.isFinite(v) && v > 0;
  return {low: ok(s.low) ? Math.min(RULE.MAX_VOLUME_24H, Math.max(RULE.MIN_VOLUME_24H, s.low)) : RULE.MIN_VOLUME_24H,
    high: ok(s.high) ? Math.max(RULE.MAX_VOLUME_24H, s.high) : RULE.HIGH_VOLUME_24H};
}
function volumeLevel(v24, rule) {
  const {low, high} = rule || marketRule(null);
  if (!Number.isFinite(v24)) return null;
  return v24 < low ? 0 : v24 >= high ? 2 : 1;
}
const noVolume6h = (v6, rule) => Number.isFinite(v6) && v6 < RULE.VOLUME_6H_SHARE * (rule || marketRule(null)).low;

function createMarketFeed(tokens, fetcher = (...args) => fetch(...args), now = Date.now) {
  const byChain = {}, preferred = new Map();
  for (const {chain,address,pool} of tokens) {
    if (!CHAINS.has(chain) || !ADDRESS.test(address)) continue;
    const group = byChain[chain] ||= new Set();
    group.add(address.toLowerCase());
    if (typeof pool === 'string' && /^0x(?:[0-9a-f]{40}|[0-9a-f]{64})$/i.test(pool)) preferred.set(keyOf(chain,address),pool.toLowerCase());
  }
  let cached, expires = 0, pending;
  async function read() {
    const quotes = {}, status = {};
    const jobs = [];
    for (const [chain,set] of Object.entries(byChain)) {
      const addresses = [...set].sort();
      for (let i=0; i<addresses.length; i+=30) {
        const batch = addresses.slice(i,i+30);
        jobs.push((async () => {
          try {
            const r = await fetcher('https://api.dexscreener.com/tokens/v1/' + chain + '/' + batch.join(','), {
              headers: {Accept:'application/json'}, redirect:'error', signal:AbortSignal.timeout(5000)
            });
            if (!r.ok) throw Error('HTTP ' + r.status);
            const pairs = await r.json();
            if (!Array.isArray(pairs)) throw Error('Invalid pairs');
            const queriedAt = now();
            for (const address of batch) {
              const key = keyOf(chain,address);
              const quote = selectQuote(pairs,chain,address,queriedAt,preferred.get(key));
              if (quote) quotes[key] = quote;
              status[key] = quote ? 'available' : 'unavailable';
            }
          } catch (err) {
            console.warn('[market] provider unavailable:', chain, err?.message);
            for (const address of batch) status[keyOf(chain,address)] = 'provider_error';
          }
        })());
      }
    }
    await Promise.all(jobs);
    return {source:'dexscreener', queriedAt:now(), quotes, status};
  }
  return async function get() {
    if (cached && now() < expires) return cached;
    if (!pending) pending = read().then(value => {
      cached = value;
      // Cache errors longer to back off after an upstream rate limit.
      expires = now() + (Object.values(value.status).includes('provider_error') ? 30000 : TTL);
      return value;
    }).finally(() => { pending = null; });
    return pending;
  };
}
module.exports = {createMarketFeed, selectQuote, RULE, marketRule, volumeLevel, noVolume6h};
