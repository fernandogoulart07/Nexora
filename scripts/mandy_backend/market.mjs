export const NETWORKS = {
  robinhood: 'https://rpc.mainnet.chain.robinhood.com',
  base: 'https://mainnet.base.org',
  elysium: 'https://rpc.elysium.kinetiq.xyz',
};
export const ADDRESS = /^0x[0-9a-f]{40}$/i;
export const normalized = (text) => text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\s+/g, ' ').trim();

export async function fetchJson(url, options, deadline, provider, allowNotFound = false) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), deadline);
  try {
    const res = await fetch(url, { ...options, signal: controller.signal });
    if (allowNotFound && res.status === 404) return null;
    if (!res.ok) throw new Error(provider + '_' + res.status);
    return await res.json();
  } finally {
    clearTimeout(timeout);
  }
}

async function dexTokens(search, deadline) {
  const direct = ADDRESS.test(search.reference) && search.chain !== 'unknown';
  const url = direct ? new URL(`https://api.dexscreener.com/token-pairs/v1/${search.chain}/${search.reference}`)
    : new URL('https://api.dexscreener.com/latest/dex/search');
  if (!direct) url.searchParams.set('q', search.reference);
  const data = await fetchJson(url.toString(), { redirect: 'error',
    headers: { Accept: 'application/json' } }, deadline, 'dex');
  const pairs = Array.isArray(data) ? data : data.pairs;
  return (pairs || []).map((pool) => ({
    chain: pool.chainId, pair: pool.pairAddress, address: pool.baseToken?.address,
    name: pool.baseToken?.name, symbol: pool.baseToken?.symbol, liquidity: pool.liquidity?.usd, source: 'dexscreener',
    volume24: pool.volume?.h24, buys24h: pool.txns?.h24?.buys, fdv: pool.fdv ?? pool.marketCap,
  }));
}

async function geckoTokens(search, deadline) {
  const exact = ADDRESS.test(search.reference) && search.chain !== 'unknown';
  const base = 'https://api.geckoterminal.com/api/v2';
  const url = exact ? new URL(`${base}/networks/${search.chain}/tokens/${search.reference}/pools`)
    : new URL(base + '/search/pools');
  url.searchParams.set('include', 'base_token');
  if (!exact) {
    url.searchParams.set('query', search.reference);
    if (search.chain !== 'unknown') url.searchParams.set('network', search.chain);
  }
  const data = await fetchJson(url.toString(), { redirect: 'error',
    headers: { Accept: 'application/json;version=20230203' } }, deadline, 'gecko', exact);
  if (!data) return [];
  const metadata = new Map((data.included || []).map((entry) => [entry.id, entry.attributes]));
  return (data.data || []).map((pool) => {
    const [chain] = String(pool.id).split('_', 1);
    const id = pool.relationships?.base_token?.data?.id || '';
    const asset = metadata.get(id);
    return { chain, pair: pool.attributes?.address, address: asset?.address || id.split('_').at(-1),
      name: asset?.name, symbol: asset?.symbol, liquidity: pool.attributes?.reserve_in_usd, source: 'geckoterminal' };
  });
}

const num = (v) => (Number.isFinite(Number(v)) && v !== null && v !== '' ? Number(v) : null);

function matchingTokens(search, candidates) {
  const matches = candidates.filter((pool) => Object.hasOwn(NETWORKS, pool.chain)
    && (search.chain === 'unknown' || pool.chain === search.chain)
    && ADDRESS.test(pool.address || '') && ADDRESS.test(pool.pair || '')
    && [pool.address, pool.name, pool.symbol].some((part) => typeof part === 'string' && normalized(part) === search.reference));
  matches.sort((a, b) => (Number(b.liquidity) || 0) - (Number(a.liquidity) || 0));
  const unique = new Map();
  for (const pool of matches) {
    const address = pool.address.toLowerCase();
    const key = `${pool.chain}/${address}`;
    if (!unique.has(key)) unique.set(key, {
      kind: 'token', chain: pool.chain, address, pair: pool.pair.toLowerCase(), source: pool.source,
      symbol: String(pool.symbol || '').replace(/[^a-z0-9._-]/gi, '').slice(0, 24),
      liquidity: num(pool.liquidity), volume24: num(pool.volume24), buys24h: num(pool.buys24h), fdv: num(pool.fdv),
    });
    if (unique.size === 4) break;
  }
  return [...unique.values()];
}

async function tokens(search, deadline) {
  try {
    return matchingTokens(search, await dexTokens(search, deadline));
  } catch {
    return matchingTokens(search, await geckoTokens(search, deadline));
  }
}

async function wallets(search, deadline) {
  const chains = search.chain === 'unknown' ? Object.keys(NETWORKS) : [search.chain];
  return Promise.all(chains.map(async (chain) => {
    let active = null;
    try {
      const { result } = await fetchJson(NETWORKS[chain], {
        method: 'POST', headers: { 'content-type': 'application/json' }, redirect: 'error',
        body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_getTransactionCount', params: [search.reference, 'latest'] }),
      }, deadline, 'rpc');
      if (typeof result === 'string' && /^0x[0-9a-f]+$/i.test(result)) active = BigInt(result) > 0n;
    } catch {}
    return { kind: 'wallet', chain, address: search.reference, active };
  }));
}

export async function lookupMarket(search, deadline = 4300) {
  if (search.kind === 'wallet') {
    const results = await wallets(search, deadline);
    const outcome = results.some((item) => item.active === true) ? 'activity_found'
      : results.some((item) => item.active === false) ? 'activity_unconfirmed' : 'unavailable';
    return { results, outcome };
  }
  const results = await tokens(search, deadline);
  return { results, outcome: results.length === 1 ? 'match' : results.length > 1 ? 'ambiguous' : 'not_found' };
}
