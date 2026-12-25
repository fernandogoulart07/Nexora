// ---- On a phone Mandy comes along (25/12/2026, the owner: "No telefone a Mandy não aparece enquanto está olhando os casos"): when the page leaves her behind she becomes a small round portrait in the corner,
// and what she says comes out next to it. The same box, the same canvas: only its place changes (.near in mandy_files.css), so she never stops in the middle of a gesture or of a word. It is the same for every
// case, also the ones to come, for the previews and for the office.
const nxMfPhone = matchMedia("(max-width: 860px)");
function nxMfNear() {
  nxMf.nr && nxMf.nr.disconnect();
  nxMf.nr = null;
  const m = document.querySelector("#nxmf .nxmf-m");
  if (!m) return;
  let g = m.parentNode;
  if (!g.classList.contains("nxmf-gap")) { g = document.createElement("div"); g.className = "nxmf-gap"; m.before(g); g.append(m); }
  const set = on => {
    if (m.classList.contains("near") === on) return;
    g.style.height = on ? g.offsetHeight + "px" : "";                    // where she was keeps its size: nothing jumps
    m.classList.toggle("near", on);
    m.classList.remove("lin");
    document.getElementById("nxmf").classList.toggle("hasnear", on);
    nxMn.box && nxMnAt();
  };
  if (!nxMfPhone.matches) return set(false);
  nxMf.nr = new IntersectionObserver(E => { const e = E[E.length - 1]; set(!e.isIntersecting && e.boundingClientRect.top < 0); }, {root: document.querySelector("#nxmf .nxmf-body"), rootMargin: "-64px 0px 0px 0px", threshold: 0});
  nxMf.nr.observe(g);
}
nxMfPhone.addEventListener && nxMfPhone.addEventListener("change", () => nxMf.on && nxMfNear());
// her words stay a little after the voice, then only she stays in the corner
function nxMfNearSay(on) {
  const m = document.querySelector("#nxmf .nxmf-m.near");
  clearTimeout(nxMf.li);
  if (!m) return;
  m.classList.toggle("lin", !on);
  on || (nxMf.li = setTimeout(() => m.classList.remove("lin"), 2600));
}
// The names on the board: fifty of them on a phone lay on top of each other. Each one goes below its bubble, above it or at a side, the first place that covers no other name and no bubble; with no room for both
// lines, only the end of the address; with no room for that either, the name waits until the bubble is touched (its page has everything)
function nxMfNames(box, P, hub, W, H) {
  const N = [...box.querySelectorAll(".nd")], put = [], dot = [...P.map(p => [p.x, p.y, p.rr + 1.5]), hub];
  const hit = (x, y, w, h, own) => x < 2 || x + w > W - 2 || y < 2 || y + h > H - 2 || put.some(b => x < b[0] + b[2] + 3 && b[0] < x + w + 3 && y < b[1] + b[3] + 1 && b[1] < y + h + 1)
    || dot.some((d, i) => { if (i === own) return false; const u = d[0] - Math.max(x, Math.min(d[0], x + w)), v = d[1] - Math.max(y, Math.min(d[1], y + h)); return u * u + v * v < d[2] * d[2]; });
  const M = N.map(n => [".l1", ".l2"].map(s => { const t = n.querySelector(s); return t ? [t, t.getComputedTextLength()] : null; }));
  if (!M.length || !M[0][0] || !M[0][0][1]) return;                        // not on the screen yet: as they were
  N.map((n, i) => i).sort((a, b) => (P[b].big ? 1 : 0) - (P[a].big ? 1 : 0) || a - b).forEach(i => {
    const p = P[i], [A, B] = M[i], n = N[i];
    for (const both of [1, 0]) {
      const L = both ? [A, B].filter(Boolean) : [B || A], w = Math.max(...L.map(x => x[1])), h = 10.5 * L.length + 1, r = p.rr + 3, out = p.x < hub[0] ? -1 : 1;
      const at = [[p.x - w / 2, p.y + r], [p.x - w / 2, p.y - r - h], out < 0 ? [p.x - r - w, p.y - h / 2] : [p.x + r, p.y - h / 2], out < 0 ? [p.x + r, p.y - h / 2] : [p.x - r - w, p.y - h / 2]].find(q => !hit(q[0], q[1], w, h, i));
      if (!at) continue;
      put.push([at[0], at[1], w, h]);
      L.forEach((x, j) => { x[0].setAttribute("x", (at[0] + w / 2).toFixed(1)); x[0].setAttribute("y", (at[1] + 9 + j * 10.5).toFixed(1)); });
      both || !B || n.classList.add("nm1");
      return;
    }
    n.classList.add("nm0");
  });
}
