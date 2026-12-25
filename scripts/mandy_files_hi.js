// What Mandy says on the first page of MANDY FILES (25/12/2026, the owner: "na pagina inicial crie variacoes de falas para varios contextos").
// The lines: LINES in mandy_files_lines.py (hi_*, from_*, wait, see_*, nofind, unlock). Here: which one, and when. She says one thing when the
// page opens; after that only what the visitor does brings another, each at most once in a visit. Never over another line.
const nxMfDaysOff = 3, NXMF_WAIT = 26e3;
// a group with nothing recorded is only written: with the voice on she would move her lips without a sound, so another one takes its place
function nxMfHas(k) {
  const M = nxMf.d && nxMf.d.L && (nxMf.d.L[nxV3T("en", "pt")] || nxMf.d.L.en), l = M && M[k];
  return !!l && !!l.length && (!(nxDvMOn() && nxDvMVoiceOn()) || l.some(x => x[1]));
}
// {now, last: when the page was seen for the last time (0 = never, 1 = before we wrote the hour down), from, fresh, key, met} -> [group, weight] in order of chance; a weight of 9 or more is said for sure
function nxMfHiPick({now, last, from, fresh, key, met}) {
  const h = now.getHours(), d = now.getDate(), m = now.getMonth(), w = now.getDay();
  if (from) return [[from, 9]];
  if (met) return [["again", 1]];
  if (!last) return [["hello", 9]];
  const day = m === 11 && d >= 24 && d <= 26 ? "hi_xmas" : m === 11 && d === 31 || !m && d <= 2 ? "hi_year" : "", off = last > 1 && now - last > nxMfDaysOff * 864e5;
  return [...(day && !(last > now - 6 * 36e5) ? [[day, 9]] : []), ...(off ? [["hi_long", 9]] : []), ...(fresh ? [["hi_fresh", 4]] : []),
    [h < 5 ? "hi_dawn" : h < 12 ? "hi_morn" : h < 18 ? "hi_noon" : "hi_eve", 4], ["again", 2], ...(w % 6 ? [] : [["hi_week", 1.5]]), ...(self.NXPRC ? [[key ? "hi_key" : "hi_free", 1]] : [])];
}
// the case that was just left: solved now, left in the middle, seen only in the preview
function nxMfFrom() {
  const w = nxMf.was, d = nxMf.done;
  nxMf.was = null;
  if (!w) return "";
  if (w.peek) return nxMfLocked(w.c) ? "from_peek" : "";
  if (d[w.c.id] === 1 && w.st !== 1) { const r = nxMfRank(); return r.full ? "from_all" : r.all - r.n === 1 ? "from_last" : "from_won"; }
  return !d[w.c.id] ? "from_half" : "";
}
const nxMfWas = c => { nxMf.was = c ? {c, peek: nxMf.peek, st: nxMf.done[c.id]} : null; };      // nxMfRender, on every page
function nxMfHi() {
  let last = 0;
  const now = new Date(), from = nxMfFrom();
  try { last = +localStorage.getItem("nx_mfv") || 0; localStorage.setItem("nx_mfv", String(+now)); } catch (e) {}
  const L = nxMfHiPick({now, last, from: nxMfHas(from) && from, met: nxMf.met, key: !!self.nxPrOk && nxPrOk(), fresh: nxMf.d.cases.some(c => nxMfFresh(c) && !nxMf.done[c.id])}).filter(x => nxMfHas(x[0])), sure = L.find(x => x[1] >= 9);
  nxMf.met = 1;
  if (!L.length) return last ? "again" : "hello";
  let r = Math.random() * L.reduce((s, x) => s + x[1], 0);
  return sure ? sure[0] : (L.find(x => (r -= x[1]) <= 0) || L[0])[0];
}
// said once in a visit, and only when she is quiet and the first page is what is on the screen
const nxMfDesk = () => nxMf.on && nxMf.d && !nxMf.id && !document.hidden && !nxMf.pos && !(self.NXPR && NXPR.open);
function nxMfOnce(k) {
  const S = nxMf.once = nxMf.once || {};
  if (S[k] || !nxMfDesk() || nxMf.due || NXDVM.sp || nxMn.asleep || !nxMfHas(k)) return false;
  S[k] = 1;
  nxMfSay(k);
  return true;
}
// what the visitor reads down the desk, and what they do not do: twenty-six seconds without a touch
function nxMfHiOn() {
  nxMf.hio && nxMf.hio.disconnect();
  nxMf.hio = null;
  clearTimeout(nxMf.wt);
  if (nxMf.id || nxMf.arc) return;
  const P = ["open", "watch"].map(k => [k, document.getElementById("nxmf-h-" + k)]).filter(x => x[1] && !(nxMf.once || {})["see_" + x[0]]);
  if (P.length) {
    nxMf.hio = new IntersectionObserver(E => E.forEach(e => { e.isIntersecting && nxMf.touch && nxMfOnce("see_" + P.find(x => x[1] === e.target)[0]) && nxMf.hio.unobserve(e.target); }), {rootMargin: "-20% 0px -45% 0px"});
    P.forEach(x => nxMf.hio.observe(x[1]));
  }
  nxMfWaitOn();
}
function nxMfWaitOn() {
  clearTimeout(nxMf.wt);
  if (!nxMf.on || nxMf.id || nxMf.arc || (nxMf.once || {}).wait) return;
  nxMf.wt = setTimeout(() => nxMfOnce("wait") || nxMfWaitOn(), NXMF_WAIT);
}
["pointermove", "pointerdown", "keydown", "wheel", "touchstart"].forEach(t => addEventListener(t, () => { if (!nxMf.on || nxMf.id) return; nxMf.touch = 1; const n = performance.now(); if (n - (nxMf.wa || 0) > 1e3) { nxMf.wa = n; nxMfWaitOn(); } }, {passive: true, capture: true}));
