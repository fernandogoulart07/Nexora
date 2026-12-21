(() => {
  const buttons = [...document.querySelectorAll('[data-nx-rainbow]')];
  let loading = null;
  // the site writes lang="pt-BR" in Portuguese
  const isPT = () => /^pt/i.test(document.documentElement.lang || '');
  const baseApp = () => 'https://go.cb-w.com/dapp?cb_url=' + encodeURIComponent(location.origin + location.pathname);
  function busy(on) {
    buttons.forEach(b => { b.toggleAttribute('data-loading', on); b.setAttribute('aria-busy', String(on)); });
  }
  function load() {
    if (loading) return loading;
    const link = document.createElement('link');
    link.rel = 'stylesheet'; link.href = '/wallet-ui/wallet.css';
    const css = new Promise((resolve, reject) => {
      link.onload = resolve; link.onerror = () => reject(Error('Wallet styles failed to load'));
    });
    document.head.appendChild(link);
    loading = Promise.all([css, import('/wallet-ui/wallet.js')]).catch(error => {
      link.remove(); loading = null; throw error;
    });
    return loading;
  }
  function fallback() {
    if (document.getElementById('nx-rainbow-fallback')) return;
    const d = document.createElement('dialog');
    d.id = 'nx-rainbow-fallback';
    const title = document.createElement('h2');
    title.textContent = isPT() ? 'Não foi possível abrir a carteira' : 'Could not open wallet';
    const a = document.createElement('a');
    a.href = baseApp(); a.textContent = isPT() ? 'Abrir Nexora no app Base' : 'Open NEXORA in Base app';
    const close = document.createElement('button');
    close.type = 'button'; close.textContent = isPT() ? 'Fechar' : 'Close';
    close.onclick = () => d.close(); d.addEventListener('close', () => d.remove());
    d.append(title, a, close); document.body.append(d); d.showModal();
  }
  async function open() {
    if (window.nxRainbowOpen?.()) return;
    window.nxRainbowPending = true; busy(true);
    try { await load(); }
    catch (error) { window.nxRainbowPending = false; console.warn('RainbowKit failed to load', error); fallback(); return; }
    finally { busy(false); }
    // never a silent click: loaded but the window did not open (the wallet code broke) → the fallback says so
    setTimeout(() => {
      if (!window.nxRainbowPending) return;
      if (window.nxRainbowOpen?.()) { window.nxRainbowPending = false; return; }
      window.nxRainbowPending = false; fallback();
    }, window.nxWalletBroken ? 0 : 4000);
  }
  // premium.js opens the same wallet window (connect, or the account window when already connected)
  window.nxWalletConnect = open;
  for (const b of buttons) b.addEventListener('click', open);

  // 21/12/2026 (the owner: "mantenha a wallet conectada, porque sempre que eu entro no site tem que conectar a wallet"):
  // this bundle used to load only on a click, so wagmi never reconnected on a new visit. When this browser had a wallet
  // connected (nx_wc from the bridge, wagmi's own record, or the premium check of the last visit), it loads by itself once
  // the page is idle and wagmi reconnects without asking (no window, no signature).
  const had = () => {
    try {
      const ls = localStorage;
      return ls.getItem('nx_wc') === '1' || /"current":"[^"]+"/.test(ls.getItem('wagmi.store') || '') || !!ls.getItem('nx_prem');
    } catch (e) { return false; }
  };
  window.nxWalletLoad = () => load().catch(error => console.warn('RainbowKit failed to load', error));
  if (had()) {
    const go = () => (window.requestIdleCallback ? requestIdleCallback(window.nxWalletLoad, { timeout: 2500 }) : setTimeout(window.nxWalletLoad, 800));
    if (document.readyState === 'complete') go(); else addEventListener('load', go, { once: true });
  }
})();
