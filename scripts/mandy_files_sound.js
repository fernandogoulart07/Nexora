// ---- MANDY FILES, the sound (22/12/2026): a slow jazz of its own and the noises of the office (typewriter, stamp, cards, lantern,
// projector). Everything is generated in the browser by the engine of the site radio, no files: original music, no rights to clear.
// The jazz takes the place of the station only while the page is open (NXR.alt, scripts/radio.py) and follows MUSIC and SOUND of
// the site; the MUSIC button of the page turns only this one off (nx_mfm).
const nxMfSn = {on: (() => { try { return localStorage.getItem("nx_mfm") !== "0"; } catch (e) { return true; } })()};

// one noise with a soft start, on the effects bus (or on the music bus)
function nxMfNz(t, d, g, type, f, q, a, out, f2) {
  const c = we.ctx, s = c.createBufferSource(), F = c.createBiquadFilter(), G = c.createGain();
  s.buffer = we.nb; s.loop = true;
  F.type = type; F.Q.value = q || .8; F.frequency.setValueAtTime(f, t);
  f2 && F.frequency.exponentialRampToValueAtTime(f2, t + d);
  G.gain.setValueAtTime(1e-4, t);
  G.gain.exponentialRampToValueAtTime(g, t + (a || .002));
  G.gain.exponentialRampToValueAtTime(1e-4, t + d);
  s.connect(F).connect(G).connect(out || we.m);
  s.start(t, Math.random() * 1.4);
  s.stop(t + d + .05);
}

// the muted trumpet: a saw behind the mute, a small scoop into the note and a late vibrato
function nxMfHorn(m, t, d, g) {
  const c = we.ctx, o = c.createOscillator(), F = c.createBiquadFilter(), L = c.createBiquadFilter(), G = c.createGain(), v = c.createOscillator(), V = c.createGain(), f = nxF(m);
  o.type = "sawtooth";
  o.frequency.setValueAtTime(f * .962, t); o.frequency.exponentialRampToValueAtTime(f, t + .1);
  v.frequency.value = 5.1; V.gain.setValueAtTime(0, t + .28); V.gain.linearRampToValueAtTime(17, t + .8);
  v.connect(V).connect(o.detune);
  F.type = "bandpass"; F.Q.value = 1.1; F.frequency.setValueAtTime(620, t); F.frequency.exponentialRampToValueAtTime(1500, t + .2); F.frequency.exponentialRampToValueAtTime(1150, t + d);
  L.type = "lowpass"; L.frequency.value = 2700;
  G.gain.setValueAtTime(1e-4, t); G.gain.exponentialRampToValueAtTime(g, t + .07); G.gain.setValueAtTime(g, t + Math.max(.08, d * .55)); G.gain.exponentialRampToValueAtTime(1e-4, t + d + .12);
  o.connect(F).connect(L).connect(G);
  G.connect(xe.bus); G.connect(xe.rv);
  o.start(t); v.start(t); o.stop(t + d + .2); v.stop(t + d + .2);
}

// D minor, 76 to the minute, 16 bars: chord of the piano, steps of the double bass, and the tune in [step, note, length]
const nxMfJazz = (() => {
  const E = 60 / 76 / 4, B = [
    [[53, 57, 60, 64], [38, 45, 48, 45], [[4, 69, 3], [8, 72, 5], [14, 71, 2]]], [[53, 57, 59, 64], [38, 41, 45, 44], [[0, 69, 9]]],
    [[53, 57, 58, 62], [43, 46, 50, 46], [[4, 67, 3], [8, 70, 5], [14, 69, 2]]], [[52, 57, 58, 62], [36, 40, 43, 40], [[0, 64, 8], [10, 62, 2], [12, 60, 3]]],
    [[52, 55, 57, 60], [41, 45, 48, 47], [[0, 60, 2], [2, 64, 2], [4, 69, 9]]], [[50, 53, 57, 60], [46, 45, 43, 41], [[2, 65, 2], [4, 62, 4], [8, 60, 6]]],
    [[50, 55, 58, 62], [40, 43, 46, 43], [[4, 58, 3], [8, 62, 3], [12, 67, 3]]], [[49, 55, 58, 64], [45, 43, 40, 37], [[0, 64, 11]]],
    [[53, 57, 60, 64], [38, 41, 45, 41], []], [[54, 57, 60, 63], [38, 42, 45, 48], [[4, 66, 3], [8, 69, 3], [12, 75, 3]]],
    [[53, 57, 58, 62], [43, 50, 46, 43], [[0, 74, 7], [10, 70, 2], [12, 67, 3]]], [[53, 55, 58, 61], [46, 43, 41, 43], [[0, 65, 10]]],
    [[53, 57, 62, 64], [45, 41, 38, 41], [[0, 64, 2], [2, 65, 2], [4, 69, 8]]], [[50, 56, 60, 64], [46, 44, 41, 46], [[0, 68, 5], [8, 64, 5]]],
    [[50, 55, 58, 61], [40, 43, 45, 49], [[0, 62, 5], [8, 61, 6]]], [[53, 57, 59, 64], [38, 45, 38, 37], [[0, 62, 11]]]];
  const vib = (m, t, d, g) => { nxTone("sine", nxF(m), t, d, g, {a: .004, rv: 1}); nxTone("sine", nxF(m) * 4, t, .12, g * .22, {a: .002}); };
  return {n: "MANDY FILES", e: E, sw: 1, f: (s, t0) => {
    const bar = s >> 4, b = s % 16, [C, W, M] = B[bar % 16], turn = (bar >> 4) % 3, q = b >> 2;
    const t = b % 4 === 2 ? t0 + E * .66 : t0, late = Math.random() * .012;      // the second half of the beat comes late: swing
    if (b % 4 === 0) {
      const f = nxF(W[q]);
      nxTone("triangle", f * (Math.random() < .2 ? .94 : 1), t + late, .62, .15, {a: .012, lp: 640, lp2: 170, to: f, tt: .05});
      nxTone("sine", f, t + late, .5, .06, {a: .01});
      nxMfNz(t, .26, .011, "bandpass", 3100, .5, .1, xe.bus, 4300);                // the brush goes round the snare
      q % 2 && nxMfNz(t, .11, .03, "bandpass", 2300, .6, .003, xe.bus);
      nxMfNz(t, .34, .0075, "highpass", 7600, .7, .002, xe.bus);
    }
    if (b % 4 === 2) q % 2 ? nxMfNz(t, .24, .006, "highpass", 7600, .7, .002, xe.bus) : nxMfNz(t, .16, .006, "bandpass", 3600, .5, .05, xe.bus);
    const comp = (d, g) => C.forEach((m, i) => nxTone("triangle", nxF(m), t + .012 * i + late, d, g, {a: .006, lp: 1500, lp2: 420, rv: 1}));
    if (b === 0) comp(2.1, .027);
    else if ((b === 6 && bar % 2) || (b === 10 && bar % 4 === 2)) comp(.32, .021);
    if (turn === 0) { for (const [k, m, l] of M) if (k === b) nxMfHorn(m, t + late, l * E, .15); }
    else if (turn === 2) { for (const [k, m, l] of M) if (k === b) vib(m + 12, t + late, Math.max(.9, l * E), .034); }
    else if (b % 4 === 2 && Math.random() < .3) vib(C[Math.random() * 4 | 0] + 24, t, 1, .02);
    Math.random() < .3 && nxMfNz(t0 + Math.random() * E, .008, .012, "highpass", 2600, .6, .001, xe.bus);      // the old record
  }};
})();
// 25/12/2026: the band of the films plays here (scripts/band.js); the jazz above is for when it cannot come
const nxMfBand = () => nxMfSn.band = nxMfSn.band || (typeof nxBdStation === "function" ? nxBdStation({n: "MANDY FILES"}, nxMfJazz) : nxMfJazz);
const nxMfHush = {n: "", e: .5, sw: 1, f() {}};
const nxMfPlays = () => !!(we.on && xe.on && nxMfSn.on);
// what the engine plays: the jazz, nothing, or (null) the station the visitor had
function nxMfTune(alt) {
  if ((NXR.alt || null) === alt) return;
  NXR.alt = alt;
  const c = we.ctx;
  if (!c || !xe.run || !xe.g) return;
  xe.g.gain.cancelScheduledValues(c.currentTime);
  xe.g.gain.setTargetAtTime(1e-4, c.currentTime, .12);
  setTimeout(() => { if (!xe.run) return; xe.step = 0; xe.t = c.currentTime + .08; xe.g.gain.setTargetAtTime(Ht.spk ? .2 : .55, c.currentTime, .7); }, 380);
}
function nxMfMusic(tap) {
  if (tap) {
    if (nxMfPlays()) nxMfSn.on = false;
    else {
      nxMfSn.on = true;
      const s = !we.on && document.getElementById("snd"), m = !xe.on && document.getElementById("mus");
      s && s.click(); m && m.click();
    }
    try { localStorage.setItem("nx_mfm", nxMfSn.on ? "1" : "0"); } catch (e) {}
    nxMfSn.on ? nxMfReact("mus", "groove") : nxMnDo("sigh");
  }
  nxMf.on && nxMi.hold || nxMfTune(nxMf.on ? (nxMfSn.on ? nxMfBand() : nxMfHush) : null);      // (hold: the opening starts the band, on its first beat)
  const b = document.querySelector("#nxmf [data-mfmus]"), on = nxMfPlays();
  if (b) { b.innerHTML = `♪ <span>${nxV3T("MUSIC", "MÚSICA")}: ${on ? nxV3T("ON", "SIM") : nxV3T("OFF", "NÃO")}</span>`; b.setAttribute("aria-pressed", String(on)); }
}

// the noises of the office; a name that is not here is a sound of the site
const nxMfNoises = {
  key(t, v = 1) { nxMfNz(t, .016, .12 * v, "bandpass", 2500 + Math.random() * 1200, 1.3, .001); nxMfNz(t + .004, .035, .13 * v, "lowpass", 620, .8, .001); },
  bell(t) { [[2093, .022, .9], [4190, .008, .5]].forEach(([f, g, d]) => nxTone("sine", f, t, d, g, {out: we.m, a: .002})); },
  stamp(t) { nxTone("sine", 120, t, .34, .4, {out: we.m, to: 40, tt: .2, a: .002}); nxMfNz(t, .13, .26, "lowpass", 760, .8, .002); nxMfNz(t, .05, .07, "bandpass", 1900, .7, .001); nxTone("triangle", 158, t + .01, .12, .07, {out: we.m, a: .002}); },
  card(t) { nxMfNz(t, .085, .13, "bandpass", 1500, .7, .012, null, 4200); nxMfNz(t + .07, .03, .14, "lowpass", 900, .8, .001); },
  paper(t) { nxMfNz(t, .2, .032, "highpass", 1900, .7, .05); nxMfNz(t + .17, .16, .026, "highpass", 2600, .7, .04); },
  torch(t) { nxMfNz(t, .014, .2, "bandpass", 2900, 1.4, .001); nxMfNz(t + .05, .016, .16, "bandpass", 1900, 1.4, .001); },
  tock(t, v) { nxMfNz(t, .022, .17, "bandpass", v ? 2100 : 1500, 3, .001); nxTone("sine", v ? 980 : 740, t, .04, .035, {out: we.m, a: .001}); },
  sting(t) { [26, 38, 41, 44].forEach((m, i) => nxTone("triangle", nxF(m), t + i * .008, 2.1, i ? .075 : .16, {out: we.m, a: .004, lp: 1400, lp2: 200})); nxMfNz(t, 1.3, .03, "highpass", 4200, .6, .003); },
  // her hands (mandy_files_act.js)
  snap(t, v = 1) { nxMfNz(t, .012, .30 * v, "bandpass", 2100, 1.6, .001); nxMfNz(t + .006, .05, .14 * v, "bandpass", 1250, 2.2, .001); },
  clap(t, v = 1) { nxMfNz(t, .05, .20 * v, "bandpass", 1050, .8, .002); nxMfNz(t + .008, .10, .07 * v, "lowpass", 700, .7, .003); },
  coin(t) { [[3150, .020, .55], [4720, .012, .40], [7050, .005, .25]].forEach(([f, g, d]) => nxTone("sine", f, t, d, g, {out: we.m, a: .001})); },
  catch(t) { nxMfNz(t, .035, .09, "lowpass", 900, .8, .002); nxTone("sine", 2900, t, .06, .006, {out: we.m, a: .001}); },
  cup(t) { [[1870, .010, .22], [3320, .006, .14]].forEach(([f, g, d]) => nxTone("sine", f, t, d, g, {out: we.m, a: .002})); },
  tick(t, v = 1) { nxMfNz(t, .010, .05 * v, "bandpass", 3400, 4, .001); },
  flap(t) { nxMfNz(t, .06, .045, "bandpass", 1700, .8, .010, null, 3600); },
  found(t) { [62, 65, 69, 73, 76].forEach((m, i) => nxTone("sine", nxF(m + 12), t + i * .085, 1.3, .03, {out: we.m, a: .003})); },
  note(t, k) { const m = [74, 77, 81, 76, 79, 84, 77, 81][(k || 0) % 8], f = nxF(m); nxTone("sine", f, t, 1.1, .05, {out: we.m, a: .002}); nxTone("sine", f * 2.76, t, .28, .014, {out: we.m, a: .001}); nxMfNz(t, .01, .03, "bandpass", 5200, 2, .001); },
  door(t) { nxMfNz(t, .03, .2, "bandpass", 1500, 1.4, .001); nxTone("sawtooth", 210, t + .06, .5, .02, {out: we.m, to: 330, tt: .45, lp: 900, a: .06}); nxMfNz(t + .5, .16, .12, "lowpass", 420, .8, .004); },
  fire(t) { nxMfNz(t, 2.9, .14, "lowpass", 420, .6, .35, null, 900); for (let i = 0; i < 22; i++) nxMfNz(t + .3 + i * .12 + Math.random() * .08, .012, .05 + Math.random() * .06, "bandpass", 1800 + Math.random() * 2600, 1.6, .001); },
  reel(t) { for (let i = 0; i < 26; i++) nxMfNz(t + i * .062, .02, .02 + .012 * (i % 2), "bandpass", i % 2 ? 1300 : 900, 1.2, .002); nxTone("sawtooth", 49, t, 1.6, .02, {out: we.m, lp: 160, a: .1}); },
};
function nxMfFx(k, v) {
  try {
    if (!nxMfNoises[k]) return i(k);
    if (!we.ctx || !we.on || !we.nb) return;
    if (/^(suspended|interrupted)$/.test(we.ctx.state)) we.ctx.resume();
    nxMfNoises[k](we.ctx.currentTime + .01, v);
  } catch (e) {}
}
// a text written by the typewriter (the whole text is there for a screen reader); a tap finishes it
function nxMfType(p, done) {
  const s = p.textContent, A = document.createElement("span"), Z = document.createElement("span"), t0 = performance.now(), cps = Math.max(48, s.length / 6.5);
  let k = 0, last = 0;
  p.setAttribute("aria-label", s); p.setAttribute("role", "text");
  A.setAttribute("aria-hidden", "true"); Z.setAttribute("aria-hidden", "true");
  A.className = "tw"; Z.className = "tz"; Z.textContent = s;
  p.replaceChildren(A, Z);
  const end = () => { k = s.length; A.textContent = s; Z.textContent = ""; A.className = ""; p.closest(".nxmf-paper").onclick = null; };
  p.closest(".nxmf-paper").onclick = e => { if (k < s.length && !e.target.closest("a,button")) end(); };
  const loop = now => {
    if (!p.isConnected || k >= s.length) return;
    k = Math.min(s.length, (now - t0) / 1000 * cps | 0);
    A.textContent = s.slice(0, k); Z.textContent = s.slice(k);
    if (now - last > 78 && s[k] !== " ") { last = now; nxMfFx("key", NXDVM.sp && NXDVM.sp.talking ? .3 : .8); }
    k < s.length ? requestAnimationFrame(loop) : (end(), nxMfFx("bell"), done && done());
  };
  requestAnimationFrame(loop);
}
