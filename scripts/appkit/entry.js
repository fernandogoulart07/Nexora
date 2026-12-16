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
    // carteiras em destaque no topo da lista (IDs do catálogo da Reown): MetaMask, OKX, Trust, Coinbase/Base, Rainbow
    featuredWalletIds: [
      'c57ca95b47569778a828d19178114f4db188b89b763c899ba0be274e97267d96',
      '971e689d0a5be527bac79629b4ee9b925e82208e5168b733496a09c0faed0709',
      '4622a2b2d6af1c9844944291e5e7351a6aa24cd7b23099efac1b2fd875da31a0',
      'fd20dc426fb37566d803205b19bbc1d4096b248ac04548e3cfb6b3a38bd033aa',
      '1ae92b26df02f0abca6304df07debccd18262fdf5fe82daa81593582dac9a369'
    ],
    allWallets: 'SHOW', enableWalletConnect: true, enableInjected: true, enableEIP6963: true, enableCoinbase: true
  })
}
