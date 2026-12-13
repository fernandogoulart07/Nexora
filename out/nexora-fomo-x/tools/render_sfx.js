// Renderiza os efeitos sonoros reais do site (site_sfx.js, extraído do index.html por extract_sfx.py) num OfflineAudioContext
// com o mesmo master do site (ganho .85 → compressor), um arquivo por efeito: audio/sfx/NOME.f32 (estéreo intercalado, 48 kHz).
// Uso: node render_sfx.js tick blip swell chime rev ...
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
const NAMES = process.argv.slice(2), OUT = path.join(__dirname, '..', 'audio', 'sfx'); fs.mkdirSync(OUT, {recursive: true});
const DUR = {swell: 6, chime: 4.5, pulse: 2.6, hum: 6, rise: 4};
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); await p.setContent('<html><body></body></html>');
  await p.addScriptTag({content: 'window.we={};' + fs.readFileSync(path.join(__dirname, 'site_sfx.js'), 'utf8')});
  for (const name of NAMES) {
    const d = DUR[name] || 1.5;
    const b64 = await p.evaluate(async ([name, d]) => {
      let seed = 11 >>> 0; Math.random = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
      const SR = 48000, c = new OfflineAudioContext(2, Math.ceil(d * SR), SR);
      we.ctx = c; we.on = true; we.hum = null;
      const comp = c.createDynamicsCompressor(); we.m = c.createGain(); we.m.gain.value = .85; we.m.connect(comp).connect(c.destination);
      const n = 2 * SR, nb = c.createBuffer(1, n, SR), q = nb.getChannelData(0); for (let i = 0; i < n; i++) q[i] = 2 * Math.random() - 1; we.nb = nb;
      ve[name]();
      const buf = await c.startRendering(), L = buf.getChannelData(0), R = buf.getChannelData(1), o = new Float32Array(L.length * 2);
      for (let k = 0; k < L.length; k++) { o[2 * k] = L[k]; o[2 * k + 1] = R[k]; }
      let s = ''; const u = new Uint8Array(o.buffer); for (let k = 0; k < u.length; k += 0x8000) s += String.fromCharCode.apply(null, u.subarray(k, k + 0x8000));
      return btoa(s);
    }, [name, d]);
    const buf = Buffer.from(b64, 'base64'); fs.writeFileSync(path.join(OUT, name + '.f32'), buf);
    const f = new Float32Array(buf.buffer, buf.byteOffset, buf.length / 4); let pk = 0, ss = 0; for (const v of f) { pk = Math.max(pk, Math.abs(v)); ss += v * v; }
    console.log(name.padEnd(7), d + ' s', 'pico', pk.toFixed(4), 'rms', Math.sqrt(ss / f.length).toFixed(5));
  }
  await b.close();
})();
