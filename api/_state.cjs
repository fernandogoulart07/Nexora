// Files of the radar state branch (written by the GitHub Actions jobs of scripts/radar/), read from raw GitHub with a
// short cache. Everybody reads the site's branch; a Vercel preview (the test site) reads the same live lists and falls back to
// nexora-radar-state-preview for a file the site does not write yet (24/12/2026: the preview branch is written only when a test
// branch is pushed, so the test site showed lists days old). FIRST = files a test branch writes for its own test site.
const STATE_BRANCH = 'nexora-radar-state', PREVIEW_BRANCH = 'nexora-radar-state-preview';
const FIRST = new Set(['wallets.json']);
const branches = (file, env = process.env.VERCEL_ENV) => env !== 'preview' ? [STATE_BRANCH] : FIRST.has(file) ? [PREVIEW_BRANCH, STATE_BRANCH] : [STATE_BRANCH, PREVIEW_BRANCH];
// The GitHub repository, in one place: it was renamed on 24/12/2026, and an old name must not stay in use (whoever registers it could serve other data).
const REPO = 'nexoraMandy/Nexora';
const ROOT = 'https://raw.githubusercontent.com/' + REPO + '/';
const BASE = ROOT + STATE_BRANCH + '/radar/';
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
        let r;
        for (const branch of branches(file)) {
          r = await fetcher(ROOT + branch + '/radar/' + file + '?t=' + Math.floor(now() / ttl), {headers: {Accept: 'application/json'},
            cache: 'no-store', redirect: 'error', signal: AbortSignal.timeout(5000)});
          if (r.status !== 404) break;
        }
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

module.exports = {createStateReader, branches, STATE_BRANCH, REPO, BASE};
