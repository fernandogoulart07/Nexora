import { createAppKit } from '@reown/appkit'
import { base } from '@reown/appkit/networks'
import { WagmiAdapter } from '@reown/appkit-adapter-wagmi'
// NEXORA (Fase W): AppKit da Reown, o mesmo tipo de janela de wallets de apps como a Virtuals (todas as wallets EVM + QR)
window.nxAKInit = (c) => {
  const networks = [base]
  const wagmiAdapter = new WagmiAdapter({ projectId: c.projectId, networks })
  return createAppKit({
    adapters: [wagmiAdapter], networks, defaultNetwork: base, projectId: c.projectId,
    metadata: { name: 'NEXORA', description: 'AI Wallet Intelligence', url: location.origin, icons: [location.origin + '/og.jpg'] },
    themeMode: 'dark',
    themeVariables: { '--w3m-accent': '#4f6dff', '--w3m-color-mix': '#030409', '--w3m-color-mix-strength': 30, '--w3m-border-radius-master': '2px', '--w3m-z-index': 9400, '--w3m-font-family': "'Barlow Condensed','Arial Narrow',sans-serif" },
    features: { analytics: false, email: false, socials: false, swaps: false, onramp: false, send: false, history: false },
    allWallets: 'SHOW', enableWalletConnect: true, enableInjected: true, enableEIP6963: true, enableCoinbase: true
  })
}
