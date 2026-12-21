(() => {
  const buttons = [...document.querySelectorAll('[data-nx-rainbow]')];
  let loading = null;
  const isPT = () => document.documentElement.lang === 'pt';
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
    catch (error) { window.nxRainbowPending = false; console.warn('RainbowKit failed to load', error); fallback(); }
    finally { busy(false); }
  }
  // premium.js opens the same wallet window (connect, or the account window when already connected)
  window.nxWalletConnect = open;
  for (const b of buttons) b.addEventListener('click', open);
})();
