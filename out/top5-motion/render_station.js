// Renderiza uma estação da rádio do site (radio_engine.js, extraído do scripts/radio.py; NEXORA FM = fm_engine.js, extraído
// do index.html) num OfflineAudioContext com o mesmo encadeamento do site (bus → passa-baixa 5,2 kHz → ganho .55 → master .85 →
// compressor; delay 3·Ee com realimentação .38; reverb de 3 s). A 1ª nota cai em 0,05 s.
// BPM=120 (variável de ambiente) troca só o andamento da estação (Ee = 60/BPM/4); o resto é o motor do site.
// Uso: node render_station.js "DEEP HOUSE" SEGUNDOS saida.f32 [PARA]  (estéreo intercalado, 48 kHz; PARA = última nota agendada,
// como no site, onde a troca de estação para o agendador e só sobram as caudas de eco e reverb)
const {chromium} = require('playwright'); const fs = require('fs');
const NAME = process.argv[2], DUR = +process.argv[3] || 20, OUT = process.argv[4], STOP = +process.argv[5] || DUR - 3;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setContent('<html><body></body></html>');
  await p.evaluate(DUR => {
    let seed = 7 >>> 0; Math.random = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const SR = 48000, c = new OfflineAudioContext(2, Math.ceil(DUR * SR), SR);
    window.we = {ctx: c, on: true}; window.xe = {};
    const n = 2 * SR, nb = c.createBuffer(1, n, SR), d = nb.getChannelData(0); for (let i = 0; i < n; i++) d[i] = 2 * Math.random() - 1; we.nb = nb;
    const comp = c.createDynamicsCompressor(); we.m = c.createGain(); we.m.gain.value = .85; we.m.connect(comp).connect(c.destination);
    xe.g = c.createGain(); xe.g.gain.value = .55; xe.g.connect(we.m);
    const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 5200; lp.connect(xe.g);
    xe.bus = c.createGain(); xe.bus.connect(lp);
    xe.dl = c.createDelay(1); xe.dl.delayTime.value = 3 * (60 / 66 / 4);
    const fb = c.createGain(); fb.gain.value = .38; const fl = c.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = 2200;
    xe.dl.connect(fl).connect(fb).connect(xe.dl); fl.connect(lp);
    const s = 3 * SR | 0, ib = c.createBuffer(2, s, SR);
    for (let ch = 0; ch < 2; ch++) { const q = ib.getChannelData(ch); for (let i = 0; i < s; i++) q[i] = (2 * Math.random() - 1) * (1 - i / s) ** 3; }
    xe.rv = c.createConvolver(); xe.rv.buffer = ib; const rg = c.createGain(); rg.gain.value = .5; xe.rv.connect(rg).connect(lp);
  }, DUR);
  await p.addScriptTag({content: fs.readFileSync(__dirname + '/../nexora-cinco/w80-radio/radio_engine.js', 'utf8') + '\n' + fs.readFileSync(__dirname + '/../nexora-cinco/w80-radio/fm_engine.js', 'utf8') + '\nwindow.__fm=r;window.__Ee=Ee;'});
  const info = await p.evaluate(async ([NAME, DUR, STOP, BPM]) => {
    const S = NXR.st.find(x => x.n === NAME); if (!S) throw new Error('estação ' + NAME);
    const f = S.f || __fm, T = BPM ? 60 / BPM / 4 : (S.e || __Ee), W = S.sw || 1.1; let t = .05, step = 0;
    while (t < STOP) { f(step, t); step++; t += T * (step % 2 ? W : 2 - W); }
    window.__buf = await we.ctx.startRendering();
    return {steps: step, T, W, beat: 4 * T, bar: 16 * T};
  }, [NAME, DUR, STOP, +process.env.BPM || 0]);
  console.log(NAME, JSON.stringify(info));
  const fd = fs.openSync(OUT, 'w'), SR = 48000, total = Math.ceil(DUR * SR);
  for (let i = 0; i < total; i += SR * 5) {
    const b64 = await p.evaluate(([i, n]) => {
      const L = __buf.getChannelData(0).subarray(i, i + n), R = __buf.getChannelData(1).subarray(i, i + n), o = new Float32Array(L.length * 2);
      for (let k = 0; k < L.length; k++) { o[2 * k] = L[k]; o[2 * k + 1] = R[k]; }
      let s = ''; const u = new Uint8Array(o.buffer); for (let k = 0; k < u.length; k += 0x8000) s += String.fromCharCode.apply(null, u.subarray(k, k + 0x8000));
      return btoa(s);
    }, [i, SR * 5]);
    fs.writeSync(fd, Buffer.from(b64, 'base64'));
  }
  fs.closeSync(fd); await b.close();
})();
