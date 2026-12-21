import React, { useEffect } from 'react';
import { createRoot } from 'react-dom/client';
import { getDefaultConfig, RainbowKitProvider, darkTheme, useConnectModal, useAccountModal } from '@rainbow-me/rainbowkit';
import { base as baseWallet, coinbaseWallet, metaMaskWallet, rainbowWallet, trustWallet, okxWallet, rabbyWallet, phantomWallet, injectedWallet, walletConnectWallet } from '@rainbow-me/rainbowkit/wallets';
import { WagmiProvider, useAccount, http } from 'wagmi';
import { base as baseChain } from 'wagmi/chains';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import '@rainbow-me/rainbowkit/styles.css';

const PROJECT_ID = '1eceed1ce72005e2bcda00ddceb06048';
const lang = () => document.documentElement.lang === 'pt' ? 'pt' : 'en';
const baseAppUrl = () => 'https://go.cb-w.com/dapp?cb_url=' + encodeURIComponent(location.origin + location.pathname);
const config = getDefaultConfig({
  appName: 'NEXORA', appDescription: 'AI Wallet Intelligence',
  appUrl: location.origin, appIcon: location.origin + '/og.jpg',
  projectId: PROJECT_ID,
  wallets: [
    { groupName: 'Recommended', wallets: [baseWallet, coinbaseWallet, metaMaskWallet, rainbowWallet] },
    { groupName: 'Other wallets', wallets: [trustWallet, okxWallet, rabbyWallet, phantomWallet, injectedWallet, walletConnectWallet] }
  ],
  chains: [baseChain],
  transports: { [baseChain.id]: http('https://mainnet.base.org') },
  ssr: false,
});
const queryClient = new QueryClient({ defaultOptions: { queries: { retry: 1 } } });
const theme = darkTheme({ accentColor: '#4f6dff', accentColorForeground: 'white', borderRadius:'small', fontStack:'system', overlayBlur:'small' });
function WalletHelp({Text}) {
  return <Text>{lang() === 'pt' ? 'Se a Base Wallet não abrir:' : 'If Base Wallet does not open:'} <a href={baseAppUrl()} style={{ color:'#9fb1ff', textDecoration:'underline' }}>{lang() === 'pt' ? 'Abrir no app Base' : 'Open in Base app'}</a></Text>;
}
function Bridge() {
  const { openConnectModal } = useConnectModal();
  const { openAccountModal } = useAccountModal();
  const { address, isConnected, status } = useAccount();
  // The page (premium.js) follows the connected wallet: window.nxWallet + the nx-wallet event. Only 'disconnected' means
  // the person left; 'connecting' / 'reconnecting' keep what the page had.
  useEffect(() => {
    const detail = { address: isConnected && address ? address.toLowerCase() : null, status };
    window.nxWallet = detail;
    window.dispatchEvent(new CustomEvent('nx-wallet', { detail }));
  }, [address, isConnected, status]);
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
      const fn = isConnected ? openAccountModal : openConnectModal;
      if (!fn) return false;
      fn();
      return true;
    };
    window.nxRainbowOpen = open;
    // A click that requested loading the lazy bundle is honored after mount.
    if (window.nxRainbowPending && open()) window.nxRainbowPending = false;
    return () => {
      observer.disconnect();
      if (window.nxRainbowOpen === open) delete window.nxRainbowOpen;
    };
  }, [isConnected, address, openConnectModal, openAccountModal]);
  return null;
}
const mount = document.getElementById('nx-rainbow-root');
if (!mount) throw Error('Missing NEXORA RainbowKit host');
createRoot(mount).render(<WagmiProvider config={config}>
  <QueryClientProvider client={queryClient}>
    <RainbowKitProvider theme={theme} initialChain={baseChain} modalSize="compact" appInfo={{ appName:'NEXORA', disclaimer:WalletHelp }} locale={lang()==='pt' ? 'pt-BR' : 'en-US'}>
      <Bridge />
    </RainbowKitProvider>
  </QueryClientProvider>
</WagmiProvider>);
