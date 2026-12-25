// ---- The band (25/12/2026, the owner: "a musica do site tambem eu queria colcoar essa do video que é mais completa e menos repetitiva"): the music of the films on the site, with free
// recordings of real instruments (out/mandy-files-music/suite.py). It is written in 17 pieces of eight bars that can follow each other in many orders: seven minutes before a piece comes
// back, and then the order is another one. A piece is one small file (~170 KB), brought while the one before it plays; nothing is downloaded until somebody listens.
// It is a station like the others (a bar of the engine of radio.py = a bar of the band): JAZZ LOUNGE in the radio, and the music of MANDY FILES. Until the first piece is here, or if
// it cannot come (saving data, no network), the music made in the browser plays, as before.
const nxBd = {D: /*BAND*/, buf: new Map(), src: [], q: [], n: 0, base: null, last: -1, st: null, w: 0, fmt: "", gain: null, no: 0};
// the order of one round: a way in, the tune, a chorus for each player, the dark bridge in the middle, the tune again
function nxBdRound() {
  const n = nxBd.n++, two = (a, b) => n % 2 ? [b, a] : [a, b], [i, i2] = two("i1", "i2"), [a, z] = two("a1", "a4"), [b, b2] = two("b1", "b2"), S = [["s1", "s2"], ["p1", "p2"], ["t1"], ["v1"], ["c1"], ["d1"]];
  for (let k = S.length - 1; k > 0; k--) { const j = Math.random() * (k + 1) | 0; [S[k], S[j]] = [S[j], S[k]]; }
  return [i, a, "a2", b, "a3", ...S.slice(0, 3).flat(), "k1", ...S.slice(3).flat(), i2, z, b2];
}
const nxBdNext = () => { nxBd.q.length || (nxBd.q = nxBdRound()); return nxBd.q[0]; };
const nxBdSave = () => { const c = navigator.connection || {}; return c.saveData || /2g/.test(c.effectiveType || ""); };
// one piece, decoded: {b: the sound, at: the second of its first beat} (the click at the start of the file says where the beat is, whatever the decoder adds before it)
function nxBdGet(k) {
  let p = nxBd.buf.get(k);
  if (p) return p;
  if (!nxBd.fmt) nxBd.fmt = document.createElement("audio").canPlayType('audio/webm; codecs="opus"') ? "webm" : "mp3";
  const one = f => fetch(nxBd.D.f[k][f]).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }).then(a => new Promise((ok, no) => we.ctx.decodeAudioData(a, ok, no)));
  p = {b: null, at: 0};
  nxBd.buf.set(k, p);
  one(nxBd.fmt).catch(e => { if (nxBd.fmt === "mp3") throw e; nxBd.fmt = "mp3"; return one("mp3"); }).then(b => {
    const x = b.getChannelData(0), n = b.sampleRate * .3 | 0;
    let m = 0, i = 0;
    for (let j = 0; j < n; j++) { const v = Math.abs(x[j]); if (v > m) { m = v; i = j; } }
    p.at = i / b.sampleRate + nxBd.D.pre;
    p.b = b;
  }).catch(() => { nxBd.buf.delete(k); nxBd.no = performance.now() + 3e4; });      // no network: not again for half a minute
  return p;
}
function nxBdStop() {
  clearInterval(nxBd.w); nxBd.w = 0; nxBd.base = null;
  const c = we.ctx, g = nxBd.gain;
  if (nxBd.src.length && performance.now() - nxBd.t1 < 1500) nxBd.q.unshift(nxBd.now);      // it had only just begun: it will begin again
  if (g && c) { g.gain.cancelScheduledValues(c.currentTime); g.gain.setTargetAtTime(0, c.currentTime, .06); setTimeout(() => { try { g.disconnect(); } catch (e) {} }, 500); }
  nxBd.src.forEach(s => { try { s.stop(c.currentTime + .4); } catch (e) {} });
  nxBd.src = []; nxBd.gain = null;
}
// off: from which second after its first beat (below 0: the breath before it)
function nxBdPlay(p, t, off = -.02) {
  const c = we.ctx, s = c.createBufferSource();
  if (!nxBd.gain) { nxBd.gain = c.createGain(); nxBd.gain.gain.value = nxBd.D.g; nxBd.gain.connect(xe.g); }
  s.buffer = p.b;
  s.connect(nxBd.gain);
  s.start(Math.max(t + (off === -.02 ? off : 0), c.currentTime), Math.max(0, p.at + off));
  s.onended = () => { nxBd.src = nxBd.src.filter(x => x !== s); };
  nxBd.src.push(s);
  nxBd.t1 = performance.now();
  if (!nxBd.w) nxBd.w = setInterval(() => (!xe.run || (NXR.alt || NXR.st[NXR.i]) !== nxBd.st) && nxBdStop(), 90);      // another station, or silence: the band stops with it
}
// a station of the band that begins with a given piece, at its second `off`, at the instant t (the opening of MANDY FILES: the music is already where the film is). false = the piece is not here yet
function nxBdFrom(st, k, off, t) {
  const m = nxBd, p = nxBdGet(k), E = m.D.e;
  if (!p.b) return false;
  nxBdStop();
  const q = nxBdRound(), i = q.indexOf(k);
  q[i] = q[0]; q.shift();
  m.q = q; m.st = st; m.now = k; m.base = 0; m.old = null;
  const s = Math.max(1, Math.ceil(off / E));
  xe.step = s; xe.t = t + s * E - off; m.last = s - 1;
  nxBdPlay(p, t, off);
  nxBdGet(nxBdNext());
  return true;
}
// a station that is played by the band; old: the one made in the browser, for when the band is not here
function nxBdStation(o, old) {
  const st = {...o, e: nxBd.D.e, sw: 1, f: (s, t) => {
    const m = nxBd, N = nxBd.D.steps;
    if (m.st !== st || s < m.last) { m.base === null || nxBdStop(); m.st = st; m.base = null; m.t0 = t; m.old = null; }
    m.last = s;
    if (nxBdSave()) return old.f(s, t);
    const k = m.base === null ? 0 : (s - m.base) % N;
    if (k === 0) {
      const n = nxBdNext(), p = performance.now() < m.no ? {} : nxBdGet(n);
      if (p.b && (m.old === null || (s - m.old) % 16 === 0)) { m.base = s; m.old = null; m.q.shift(); m.now = n; nxBdPlay(p, t); }
      else {                                                              // not here yet: a moment of silence at the beginning, then the other music, for whole bars
        if (m.base !== null) { m.base = null; m.t0 = t - 9; }
        if (m.old === null && t - m.t0 > 2.6) m.old = s;
        if (m.old !== null) return old.f(s - m.old, t);
      }
    } else if (k === 2) {
      performance.now() < m.no || nxBdGet(nxBdNext());                                                 // the next one, while this one plays; two are kept
      for (const n of m.buf.keys()) if (m.buf.size > 3 && n !== m.now && n !== m.q[0]) m.buf.delete(n);
    }
  }};
  return st;
}
/*STATION*/
self.nxBdDbg = f => f ? f({we, xe, NXR, nxBd, nxRSet, Ht}) : ({now: nxBd.now, next: nxBd.q.slice(0, 4), left: nxBd.q.length, got: [...nxBd.buf.keys()], playing: nxBd.src.length, base: nxBd.base, last: nxBd.last, old: nxBd.old, fmt: nxBd.fmt, run: xe.run});
