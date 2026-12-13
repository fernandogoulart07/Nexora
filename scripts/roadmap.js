document.addEventListener("DOMContentLoaded", () => {
  const dialog = document.getElementById("nxroadmap");
  const trigger = document.querySelector(".mi.rm");
  const close = dialog.querySelector(".rd-close");
  const portrait = dialog.querySelector("picture");
  const answer = dialog.querySelector(".rd-answer");
  const questions = dialog.querySelector(".rd-questions");
  const listen = dialog.querySelector(".rd-listen");
  const link = dialog.querySelector(".rd-link");
  const audio = dialog.querySelector("audio");
  const routes = {
    wallets: '[data-menu="wallets"]',
    tokens: '[data-menu="tokens"]',
    terminal: "#mtopen",
    cabals: '[data-menu="cabals"]',
    fomo: '[data-menu="fomo"]',
  };
  let copy = NXROADMAP.en;
  let selected = null;
  let speaking = false;

  function setSpeaking(on) {
    if (speaking === on) return;
    speaking = on;
    dialog.classList.toggle("rd-talking", on);
    listen.textContent = on ? copy.ui.stop : copy.ui.listen;
    h(on);
  }

  function stopVoice() {
    audio.pause();
    setSpeaking(false);
  }

  function currentReply() {
    return selected || copy.intro;
  }

  function playVoice() {
    const source = currentReply().audio;
    if (!source) return;
    Sp.stop();
    if (audio.getAttribute("src") === source) audio.currentTime = 0;
    else audio.src = source;
    audio.play().catch(() => { if (audio.paused) setSpeaking(false); });
  }

  function showReply(autoplay) {
    stopVoice();
    const reply = currentReply();
    answer.textContent = reply.text;
    listen.hidden = !reply.audio;
    listen.textContent = copy.ui.listen;
    link.hidden = !selected;
    link.textContent = selected?.action || "";
    questions.querySelectorAll("button").forEach(button => {
      button.setAttribute("aria-pressed", String(button.value === selected?.id));
    });
    if (autoplay && Oe.voice) playVoice();
  }

  function updateLanguage() {
    const topic = selected?.id;
    copy = NXROADMAP[NXI.lang] || NXROADMAP.en;
    selected = copy.topics.find(item => item.id === topic) || null;
    close.setAttribute("aria-label", copy.ui.close);
    questions.setAttribute("aria-label", copy.ui.questions);
    questions.replaceChildren(...copy.topics.map(item => {
      const button = document.createElement("button");
      button.type = "button";
      button.value = item.id;
      button.textContent = item.question;
      return button;
    }));
    showReply(false);
  }

  const language = new MutationObserver(updateLanguage);

  function open(autoplay) {
    if (dialog.open) return;
    if (Ht.open) Ht.hide();
    if (!portrait.querySelector("img").hasAttribute("src")) {
      if (NXROADMAP.portrait.avif) portrait.querySelector("source").srcset = NXROADMAP.portrait.avif;
      portrait.querySelector("img").src = NXROADMAP.portrait.webp;
    }
    selected = null;
    updateLanguage();
    dialog.showModal();
    language.observe(document.documentElement, {attributes: true, attributeFilter: ["lang"]});
    if (autoplay && Oe.voice) playVoice();
  }

  trigger.addEventListener("click", () => open(true));
  close.addEventListener("click", () => dialog.close());
  dialog.addEventListener("keydown", event => event.stopPropagation());
  dialog.addEventListener("close", () => {
    stopVoice();
    language.disconnect();
    if (location.hash === "#roadmap") history.replaceState(null, "", location.pathname + location.search);
  });
  audio.addEventListener("playing", () => { if (dialog.open && !audio.paused) setSpeaking(true); });
  for (const event of ["pause", "ended", "error"]) {
    audio.addEventListener(event, () => { if (audio.paused || audio.ended || audio.error) setSpeaking(false); });
  }
  listen.addEventListener("click", () => audio.paused || audio.ended ? playVoice() : stopVoice());
  questions.addEventListener("click", event => {
    const button = event.target.closest("button");
    if (!button) return;
    selected = copy.topics.find(item => item.id === button.value);
    showReply(true);
  });
  link.addEventListener("click", () => {
    const id = selected.id;
    stopVoice();
    dialog.close();
    if (id === "radio") return nxfmOpen();
    const target = document.querySelector(routes[id]);
    target.focus({preventScroll: true});
    target.click();
  });

  const intro = new MutationObserver(openFromHash);
  function openFromHash() {
    if (location.hash === "#roadmap" && Tt) {
      intro.observe(document.documentElement, {attributes: true, attributeFilter: ["class"]});
      return;
    }
    intro.disconnect();
    if (location.hash === "#roadmap") open(false);
  }
  addEventListener("hashchange", openFromHash);
  openFromHash();
});
