/* NEXORA · o som volta depois de sair do site (21/12/2026, pedido do dono: "às vezes o site fica sem áudio quando saiu
   dele… na verdade sempre acontece").
   Causa: ao sair do site (outro app, outra aba, a janela da carteira), o iPhone põe o som da página no estado "interrupted"
   (às vezes "suspended"). Na volta o site recomeçava a música, mas ninguém acordava o som: os efeitos e a voz só acordavam
   o estado "suspended" e a música não acordava nada. Resultado: tudo mudo até recarregar.
   Aqui: na volta (visibilitychange, pageshow, focus) o som é acordado na hora e de novo logo depois; se o aparelho só deixar
   no toque, o 1º toque / tecla depois da volta acorda (com uma amostra muda, que no iPhone devolve o som à página) e a música
   recomeça onde o site a teria recomeçado. No iPhone o 1º toque depois da volta sempre faz isso (às vezes o estado diz
   "running" e mesmo assim não sai som). Uma ligação, um Siri ou outro app pegando o som com a página aberta: mesmo caminho.
   Roda dentro do bloco principal do site (inserido antes de function P): usa we, xe, Tt e d() na hora da chamada.
   Testes: nxAwDbg(). */
;(function () {
  "use strict";
  var IOS = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var EV = ["pointerdown", "touchend", "keydown", "click"];
  var OPT = { capture: true, passive: true };
  var S = { armed: false, hooked: null, hiddenAt: 0, wakes: 0, taps: 0, music: 0 };

  function ctx() { try { return we.ctx || null; } catch (e) { return null; } }
  // the music comes back only where the site itself would have started it (sound on, music on, intro over, page visible)
  function music() {
    try {
      if (!document.hidden && !Tt && we.on && xe.on && !xe.run) { d(); S.music++; }
    } catch (e) {}
  }
  function running(c) { return !!c && c.state === "running"; }
  // a phone call, Siri or another app taking the sound with the page open: the next touch wakes it up
  function hook(c) {
    if (!c || S.hooked === c || !c.addEventListener) return;
    S.hooked = c;
    try {
      c.addEventListener("statechange", function () {
        if (document.hidden) return;
        if (c.state === "running") { music(); return; }
        if (c.state !== "closed") { arm(); wake(); }
      });
    } catch (e) {}
  }
  function wake() {
    var c = ctx();
    if (!c || document.hidden) return;
    hook(c);
    S.wakes++;
    if (running(c)) { music(); return; }
    if (c.state === "closed") return;
    arm();                                   // if the browser only gives the sound back on a touch, the next touch does it
    try {
      var p = c.resume();
      if (p && p.then) p.then(function () { if (running(c)) { music(); if (!IOS) disarm(); } }, function () {});
    } catch (e) {}
  }
  function tap() {
    var c = ctx();
    S.taps++;
    if (c && c.state !== "closed") {
      try { c.resume(); } catch (e) {}
      try {                                  // a silent sample inside the touch: the iPhone hands the sound back to the page
        var b = c.createBuffer(1, 1, 22050), s = c.createBufferSource();
        s.buffer = b; s.connect(c.destination); s.start(0);
      } catch (e) {}
    }
    setTimeout(function () {
      var c2 = ctx();
      if (!c2 || running(c2)) { music(); disarm(); }
    }, 150);
  }
  function arm() {
    if (S.armed) return;
    S.armed = true;
    EV.forEach(function (t) { addEventListener(t, tap, OPT); });
  }
  function disarm() {
    if (!S.armed) return;
    S.armed = false;
    EV.forEach(function (t) { removeEventListener(t, tap, OPT); });
  }
  function back() {
    // now and again a moment later (the iPhone gives the sound back late)
    wake();
    setTimeout(wake, 350);
    setTimeout(wake, 1200);
    if (IOS && ctx()) arm();                 // on the iPhone the 1st touch after coming back unlocks the sound for sure
  }
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) { S.hiddenAt = Date.now(); return; }
    back();
  });
  addEventListener("pageshow", function (e) { if (e.persisted) back(); });
  addEventListener("focus", function () { if (S.hiddenAt) wake(); });

  self.nxAwDbg = function () {
    var c = ctx(), x = {};
    try { x = { run: xe.run, musicOn: xe.on, soundOn: we.on, intro: Tt }; } catch (e) {}
    return { state: c ? c.state : "none", armed: S.armed, wakes: S.wakes, taps: S.taps, restarts: S.music,
      run: x.run, musicOn: x.musicOn, soundOn: x.soundOn, intro: x.intro, ios: IOS };
  };
  // tests only: stop the sound the way the iPhone does when the page goes away
  self.nxAwTestSuspend = function () { var c = ctx(); return c ? c.suspend().then(function () { return c.state; }) : Promise.resolve("none"); };
})();
