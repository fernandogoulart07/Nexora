// Files of the radar state branch (written by the GitHub Actions jobs of scripts/radar/), read from raw GitHub with a
// short cache. Main reads nexora-radar-state; Vercel previews read nexora-radar-state-preview.
const STATE_BRANCH = process.env.VERCEL_ENV === 'preview' ? 'nexora-radar-state-preview' : 'nexora-radar-state';
// The GitHub repository, in one place: it was renamed on 24/12/2026, and an old name must not stay in use (whoever registers it could serve other data).
const REPO = 'nexoraMandy/Nexora';
const BASE = 'https://raw.githubusercontent.com/' + REPO + '/' + STATE_BRANCH + '/radar/';
const FILE = /^[a-z0-9_]+\.json$|^dvb?\/0x[0-9a-f]{40}\.json$/;

function createStateReader(ttl = 30000, fetcher = (...a) => fetch(...a), now = Date.now) {
  const cache = new Map();
  return async function read(file) {
    if (!FILE.test(file)) throw Error('bad state file');
    const hit = cache.get(file);
    if (hit && now() < hit.expires) return hit.value;
    if (hit && hit.pending) return hit.pending;
    const pending = (async () => {
      try {
        const r = await fetcher(BASE + file + '?t=' + Math.floor(now() / ttl), {headers: {Accept: 'application/json'},
          cache: 'no-store', redirect: 'error', signal: AbortSignal.timeout(5000)});
        if (r.status === 404) {
          cache.set(file, {value: null, expires: now() + ttl});
          return null;
        }
        if (!r.ok) throw Error('HTTP ' + r.status);
        const value = await r.json();
        cache.set(file, {value, expires: now() + ttl});
        if (cache.size > 80) cache.delete(cache.keys().next().value);
        return value;
      } catch (e) {
        if (hit) { cache.set(file, {value: hit.value, expires: now() + ttl}); return hit.value; }
        cache.delete(file);
        throw e;
      }
    })();
    cache.set(file, {...(hit || {}), pending, expires: 0});
    return pending;
  };
}

module.exports = {createStateReader, STATE_BRANCH, REPO, BASE};
