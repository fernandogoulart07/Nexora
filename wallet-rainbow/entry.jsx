import React, { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { getDefaultConfig, RainbowKitProvider, darkTheme, useConnectModal, useAccountModal, useChainModal } from '@rainbow-me/rainbowkit';
import { base as baseWallet, coinbaseWallet, metaMaskWallet, rainbowWallet, trustWallet, okxWallet, rabbyWallet, phantomWallet, injectedWallet, walletConnectWallet } from '@rainbow-me/rainbowkit/wallets';
import { WagmiProvider, useAccount, useConnections, useDisconnect, http } from 'wagmi';
import { base as baseChain, robinhood as robinhoodChain } from 'wagmi/chains';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import '@rainbow-me/rainbowkit/styles.css';

const PROJECT_ID = '1eceed1ce72005e2bcda00ddceb06048';
// the site writes lang="pt-BR" in Portuguese (scripts/i18n_site.py)
const lang = () => /^pt/i.test(document.documentElement.lang || '') ? 'pt' : 'en';
const baseAppUrl = () => 'https://go.cb-w.com/dapp?cb_url=' + encodeURIComponent(location.origin + location.pathname);
// 'Browser Wallet' without any wallet extension waited forever on "Confirm connection in the extension": shown only when one exists
const hasInjected = typeof window !== 'undefined' && !!window.ethereum;
const config = getDefaultConfig({
  appName: 'NEXORA', appDescription: 'AI Wallet Intelligence',
  appUrl: location.origin, appIcon: location.origin + '/og.jpg',
  projectId: PROJECT_ID,
  wallets: [
    { groupName: 'Recommended', wallets: [baseWallet, coinbaseWallet, metaMaskWallet, rainbowWallet] },
    { groupName: 'Other wallets', wallets: [trustWallet, okxWallet, rabbyWallet, phantomWallet, ...(hasInjected ? [injectedWallet] : []), walletConnectWallet] }
  ],
  // 22/12/2026 (the owner: "não consigo abrir a wallets no pc"): only Base was listed. A wallet extension sitting on Robinhood
  // Chain (where $NEXORA lives) or any other network came back connected on a network RainbowKit did not know, and then it
  // offers no account window and no connect window: every click ended in "Não foi possível abrir a carteira".
  chains: [baseChain, robinhoodChain],
  transports: { [baseChain.id]: http('https://mainnet.base.org'), [robinhoodChain.id]: http('https://rpc.mainnet.chain.robinhood.com') },
  ssr: false,
});
const queryClient = new QueryClient({ defaultOptions: { queries: { retry: 1 } } });
const theme = darkTheme({ accentColor: '#4f6dff', accentColorForeground: 'white', borderRadius:'small', fontStack:'system', overlayBlur:'small' });
function WalletHelp({Text}) {
  return <Text>{lang() === 'pt' ? 'Se a Base Wallet não abrir:' : 'If Base Wallet does not open:'} <a href={baseAppUrl()} style={{ color:'#9fb1ff', textDecoration:'underline' }}>{lang() === 'pt' ? 'Abrir no app Base' : 'Open in Base app'}</a></Text>;
}
// 'nx_wc' = this browser had a wallet connected: the loader brings this bundle in on the next visit so wagmi reconnects by
// itself (the person does not connect again every time). Cleared when the person disconnects or the reconnect fails.
const WC = 'nx_wc';
const remember = on => { try { on ? localStorage.setItem(WC, '1') : localStorage.removeItem(WC); } catch (e) {} };
function Bridge() {
  const { openConnectModal, connectModalOpen } = useConnectModal();
  const { openAccountModal, accountModalOpen } = useAccountModal();
  const { openChainModal, chainModalOpen } = useChainModal();
  const { address, isConnected, status } = useAccount();
  const seen = useRef(false);
  // The page (premium.js) follows the connected wallet: window.nxWallet + the nx-wallet event. Only 'disconnected' means
  // the person left; 'connecting' / 'reconnecting' keep what the page had.
  useEffect(() => {
    const detail = { address: isConnected && address ? address.toLowerCase() : null, status };
    window.nxWallet = detail;
    window.dispatchEvent(new CustomEvent('nx-wallet', { detail }));
    // wagmi starts as 'disconnected' for a moment before reconnecting: forget only after something else was seen
    if (isConnected && address) { seen.current = true; remember(true); }
    else if (status !== 'disconnected') seen.current = true;
    else if (seen.current) remember(false);
  }, [address, isConnected, status]);
  // Disconnect means the wallet leaves: after a reconnect wagmi can hold the same account through two connectors (MetaMask and
  // the generic browser wallet reach the same provider), and RainbowKit's DISCONNECT drops only the current one, so the
  // account came right back. When a connection goes away, the other connections of the same account go too.
  const connections = useConnections();
  const { disconnect } = useDisconnect();
  const prev = useRef([]);
  useEffect(() => {
    const acc = c => String((c.accounts && c.accounts[0]) || '').toLowerCase();
    const now = connections.map(c => ({ uid: c.connector.uid, acc: acc(c) }));
    const gone = prev.current.filter(p => p.acc && !now.some(n => n.uid === p.uid));
    prev.current = now;
    for (const g of gone) for (const c of connections) if (acc(c) === g.acc) disconnect({ connector: c.connector });
  }, [connections, disconnect]);
  // the page knows when the wallet window opens and closes (premium.js: Mandy talks only after it closes)
  useEffect(() => {
    const open = !!(connectModalOpen || accountModalOpen || chainModalOpen);
    window.nxWalletModal = open;
    document.documentElement.classList.toggle('nx-wm', open);   // the site's drawn cursor hides; the normal arrow shows in the window
    window.dispatchEvent(new CustomEvent('nx-wallet-modal', { detail: { open } }));
  }, [connectModalOpen, accountModalOpen, chainModalOpen]);
  useEffect(() => {
    const sync = () => {
      for (const b of document.querySelectorAll('[data-nx-rainbow]')) {
        const label = isConnected && address ? address.slice(0,6)+'…'+address.slice(-4) : lang()==='pt' ? 'Conectar carteira' : 'Connect wallet';
        b.title = label; b.setAttribute('aria-label', label);
        b.setAttribute('data-connected', isConnected ? 'true' : 'false');
      }
    };
    sync();
    const observer = new MutationObserver(sync);
    observer.observe(document.documentElement, {attributes:true,attributeFilter:['lang']});
    const open = () => {
      // connected on a network the site does not list: the network window (switch to Base or Robinhood Chain, or disconnect)
      const fn = isConnected ? (openAccountModal || openChainModal) : openConnectModal;
      if (fn) { fn(); return true; }
      // a connection that never settles (a locked extension that does not answer the reconnect): drop it; the connect window
      // opens as soon as RainbowKit offers it (the pending click below)
      if (isConnected) { try { disconnect(); } catch (e) {} window.nxRainbowPending = true; return true; }
      return false;
    };
    window.nxRainbowOpen = open;
    // A click that requested loading the lazy bundle is honored after mount.
    if (window.nxRainbowPending && open()) window.nxRainbowPending = false;
    return () => {
      observer.disconnect();
      if (window.nxRainbowOpen === open) delete window.nxRainbowOpen;
    };
  }, [isConnected, address, openConnectModal, openAccountModal, openChainModal, disconnect]);
  return null;
}
// 21/12/2026 (the owner: "os botões de conectar a wallet simplesmente não funcionam"): a wallet without the browser
// extension shows a QR code, and the QR library threw (cuer 0.0.3 asked qr >= 0.6 for border 0). With no boundary React
// unmounted the whole wallet tree: the window vanished and every connect button stayed dead until a reload. cuer is now
// pinned to 0.0.4 (package.json overrides); this boundary makes sure any other error only closes the window and remounts.
class Guard extends React.Component {
  constructor(p) { super(p); this.state = { n: 0, dead: false }; this.errs = []; }
  static getDerivedStateFromError() { return { dead: true }; }
  componentDidCatch(error) {
    console.warn('NEXORA wallet: recovered from an error', error);
    window.nxWalletModal = false;
    document.documentElement.classList.remove('nx-wm');
    window.dispatchEvent(new CustomEvent('nx-wallet-modal', { detail: { open: false } }));
    const now = Date.now();
    this.errs = this.errs.filter(t => now - t < 15000).concat(now);
    if (this.errs.length > 3) { window.nxWalletBroken = true; return; }    // keeps failing: the loader shows its fallback
    setTimeout(() => this.setState(s => ({ n: s.n + 1, dead: false })), 60);
  }
  render() { return this.state.dead ? null : <React.Fragment key={this.state.n}>{this.props.children}</React.Fragment>; }
}
// the wallet window follows the site's language, also when it changes with the window loaded
function App() {
  const [lg, setLg] = useState(lang());
  useEffect(() => {
    const observer = new MutationObserver(() => setLg(lang()));
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    return () => observer.disconnect();
  }, []);
  return <WagmiProvider config={config}>
    <QueryClientProvider client={queryClient}>
      <RainbowKitProvider theme={theme} initialChain={baseChain} modalSize="compact" appInfo={{ appName:'NEXORA', disclaimer:WalletHelp }} locale={lg === 'pt' ? 'pt-BR' : 'en-US'}>
        <Bridge />
      </RainbowKitProvider>
    </QueryClientProvider>
  </WagmiProvider>;
}
const mount = document.getElementById('nx-rainbow-root');
if (!mount) throw Error('Missing NEXORA RainbowKit host');
createRoot(mount).render(<Guard><App /></Guard>);
