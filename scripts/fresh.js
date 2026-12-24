// The page notices that it is old (24/12/2026). A tab opened before a publication keeps the old site in memory (and a phone
// may bring the old page back from its cache): the menu still had a page that no longer exists, and its files were gone.
// The deploy writes the version in <meta name="nx-v"> and in /v.json (wallet-rainbow/deploy.mjs). Different = there is a newer
// site: the page reloads itself when it opens or when the person comes back to the tab; with a window open, or while the
// person is using the page, a small bar offers it instead. In the repository there is no meta: nothing runs.
(() => {
  const meta = document.querySelector('meta[name="nx-v"]'), mine = meta && meta.content;
  if (!mine) return;
  const EVERY = 10 * 60e3, GAP = 30e3, KEY = "nx_vr";
  let last = 0, bar = null, no = "", t0 = performance.now(), touched = false;
  for (const ev of ["pointerdown", "keydown"]) addEventListener(ev, () => { touched = true; }, { passive: true, capture: true });
  // a window over the page, the film, the radio, the tour, or something being typed: never thrown away
  const busy = () => {
    const c = document.documentElement.classList, a = document.activeElement;
    if (["mt-on", "fm-on", "nxmf-on", "nxdv-lock", "nxpr-lock", "nx-wm"].some(k => c.contains(k))) return true;
    if (a && /^(INPUT|TEXTAREA)$/.test(a.tagName) && a.value) return true;
    try { return !!(typeof nxOvl === "function" && nxOvl() || self.NXRT && NXRT.mode || self.NXSC && NXSC.open || document.querySelector(".talk")); } catch (e) { return false; }
  };
  const tried = v => { try { return sessionStorage.getItem(KEY) === v; } catch (e) { return true; } };
  const reload = v => { try { sessionStorage.setItem(KEY, v); } catch (e) {} location.reload(); };
  function offer(v) {
    if (bar || no === v) return;
    let pt = false;
    try { pt = localStorage.getItem("nx_lang") === "pt"; } catch (e) {}
    bar = document.createElement("div");
    bar.id = "nxnew";
    bar.setAttribute("role", "status");
    bar.innerHTML = `<span>${pt ? "O site foi atualizado" : "The site was updated"}</span><button type="button" data-y>${pt ? "ATUALIZAR" : "REFRESH"}</button><button type="button" data-n aria-label="${pt ? "Fechar" : "Close"}">✕</button>`;
    bar.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.hasAttribute("data-y")) return reload(v);
      no = v; bar.remove(); bar = null;
    });
    document.body.appendChild(bar);
  }
  // quiet = nothing is lost by reloading now (the page is opening, or the person is just back)
  async function check(quiet) {
    if (performance.now() - last < GAP && last) return;
    last = performance.now();
    let v;
    try {
      const r = await fetch("/v.json", { cache: "no-store" });
      v = r.ok && (await r.json()).v;
    } catch (e) { return; }
    if (typeof v !== "string" || !v || v === mine) return;
    // one automatic reload per version: if the old page still comes, the bar is there and nothing loops
    quiet && !tried(v) && !busy() ? reload(v) : offer(v);
  }
  const opening = () => !touched || performance.now() - t0 < 8e3;
  check(opening());
  document.addEventListener("visibilitychange", () => { document.visibilityState === "visible" && check(true); });
  addEventListener("pageshow", e => { e.persisted && check(true); });
  setInterval(() => { document.visibilityState === "visible" && check(false); }, EVERY);
})();
