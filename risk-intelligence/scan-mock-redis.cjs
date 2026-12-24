'use strict';
// Small in-memory stand-in for the Upstash Redis REST API, for the scan tests (only the commands api/_scan_queue.cjs uses).
const http = require('node:http');

function createMockRedis() {
  const data = new Map();   // key -> {v, exp}
  const live = k => {
    const e = data.get(k);
    if (!e) return null;
    if (e.exp && e.exp <= Date.now()) { data.delete(k); return null; }
    return e;
  };
  const list = k => { const e = live(k); return e ? e.v : []; };
  let commands = 0;
  function run(args) {
    commands++;
    const [c0, ...a] = args;
    const c = String(c0).toUpperCase();
    switch (c) {
      case 'GET': { const e = live(a[0]); return e && typeof e.v === 'string' ? e.v : null; }
      case 'MGET': return a.map(k => { const e = live(k); return e && typeof e.v === 'string' ? e.v : null; });
      case 'SET': {
        const [k, v, ...opt] = a;
        let exp = 0, nx = false;
        for (let i = 0; i < opt.length; i++) {
          const o = String(opt[i]).toUpperCase();
          if (o === 'EX') exp = Date.now() + 1000 * Number(opt[++i]);
          else if (o === 'PX') exp = Date.now() + Number(opt[++i]);
          else if (o === 'NX') nx = true;
        }
        if (nx && live(k)) return null;
        data.set(k, { v: String(v), exp });
        return 'OK';
      }
      case 'DEL': { let n = 0; for (const k of a) if (data.delete(k)) n++; return n; }
      case 'INCR': { const e = live(a[0]); const n = (e ? Number(e.v) : 0) + 1; data.set(a[0], { v: String(n), exp: e ? e.exp : 0 }); return n; }
      case 'EXPIRE': { const e = live(a[0]); if (!e) return 0; e.exp = Date.now() + 1000 * Number(a[1]); return 1; }
      case 'RPUSH': case 'LPUSH': {
        const e = live(a[0]) || { v: [], exp: 0 };
        for (const v of a.slice(1)) c === 'RPUSH' ? e.v.push(String(v)) : e.v.unshift(String(v));
        data.set(a[0], e);
        return e.v.length;
      }
      case 'LPOP': { const e = live(a[0]); if (!e || !e.v.length) return null; return e.v.shift(); }
      case 'LLEN': return list(a[0]).length;
      case 'LRANGE': {
        const l = list(a[0]);
        const s = Number(a[1]), e = Number(a[2]);
        return l.slice(s, e < 0 ? l.length + e + 1 : e + 1);
      }
      case 'LTRIM': {
        const ent = live(a[0]);
        if (!ent) return 'OK';
        const s = Number(a[1]), e = Number(a[2]);
        ent.v = ent.v.slice(s, e < 0 ? ent.v.length + e + 1 : e + 1);
        return 'OK';
      }
      case 'HSET': {
        const e = live(a[0]) || { v: {}, exp: 0 };
        for (let i = 1; i < a.length; i += 2) e.v[a[i]] = String(a[i + 1]);
        data.set(a[0], e);
        return 1;
      }
      case 'HSETNX': { const e = live(a[0]) || { v: {}, exp: 0 }; data.set(a[0], e); if (a[1] in e.v) return 0; e.v[a[1]] = String(a[2]); return 1; }
      case 'HGET': { const e = live(a[0]); return e && a[1] in e.v ? e.v[a[1]] : null; }
      case 'HDEL': { const e = live(a[0]); let n = 0; for (const f of a.slice(1)) if (e && f in e.v) { delete e.v[f]; n++; } return n; }
      case 'HGETALL': { const e = live(a[0]); return e ? Object.entries(e.v).flat() : []; }
      default: throw new Error('ERR unknown command ' + c);
    }
  }
  const server = http.createServer((req, res) => {
    let body = '';
    req.on('data', d => { body += d; });
    req.on('end', () => {
      if (req.headers.authorization !== 'Bearer test-token') { res.writeHead(401); return res.end('{"error":"unauthorized"}'); }
      let payload;
      try { payload = JSON.parse(body); } catch { res.writeHead(400); return res.end('{"error":"bad json"}'); }
      res.setHeader('content-type', 'application/json');
      if (req.url.startsWith('/pipeline')) {
        return res.end(JSON.stringify(payload.map(cmd => { try { return { result: run(cmd) }; } catch (e) { return { error: e.message }; } })));
      }
      try { res.end(JSON.stringify({ result: run(payload) })); } catch (e) { res.writeHead(400); res.end(JSON.stringify({ error: e.message })); }
    });
  });
  return {
    data, run, server,
    get commands() { return commands; },
    listen: () => new Promise(r => server.listen(0, '127.0.0.1', () => r('http://127.0.0.1:' + server.address().port))),
    close: () => new Promise(r => server.close(r)),
  };
}

module.exports = { createMockRedis };
